"""Validate a scroll storyboard and build each segment's GPT Image prompt."""
import json
import re
from pathlib import Path

from PIL import Image

import panel_guide


def fields(obj, allowed, where):
    if not isinstance(obj, dict):
        raise ValueError(f"{where}: expected an object")
    extra = set(obj) - set(allowed.split())
    if extra:
        raise ValueError(f"{where}: unknown fields {sorted(extra)}")


def string(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}: expected nonempty text")
    return value


def array(value, where):
    if not isinstance(value, list):
        raise ValueError(f"{where}: expected a list")
    return value


def segment_id(value, seen, index):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:-[0-9]+)*", value) or value in seen:
        raise ValueError(f"segment {index}: use unique numeric IDs such as 01 or 02-1")
    seen.add(value)
    return value


def base_style():
    path = Path(__file__).resolve().parents[2] / "base-webtoon-style" / "SKILL.md"
    parts = path.read_text(encoding="utf-8-sig").split("---\n", 2)
    if len(parts) != 3 or not parts[2].strip():
        raise ValueError(f"missing style body in {path}")
    return parts[2].strip()


def check_image(path, finished=False):
    try:
        with Image.open(path) as image:
            if finished and image.format != "PNG":
                raise ValueError("expected PNG artwork")
            image.load()
    except (OSError, Image.DecompressionBombError, ValueError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc


def auto_frames(rows, direction):
    """Assign physical slots in story order. Only synthesized slots can move."""
    height = (96 - 3 * (len(rows) - 1)) / len(rows)
    if height <= 0:
        raise ValueError("too many rows for automatic spacing, specify frames")
    frames = []
    for index, count in enumerate(rows):
        top = 2 + index * (height + 3)
        slots = [(4, 96)] if count == 1 else [(4, 49), (51, 96)]
        if direction == "rtl":
            slots.reverse()
        for left, right in slots:
            frames.append({"box": [left, round(top, 3), right, round(top + height, 3)]})
    return frames


def layout(segment, direction):
    panels = segment["panels"]
    if "template" in segment:
        if "rows" in segment or any("frame" in p for p in panels):
            raise ValueError("use the supplied template alone, describe positions in actions")
        return
    if any("frame" in panel for panel in panels):
        if "rows" in segment or not all("frame" in p for p in panels):
            raise ValueError("set a frame for every panel or use rows")
        return
    rows = array(segment.get("rows", [1] * len(panels)), "rows")
    if any(type(n) is not int or n not in (1, 2) for n in rows) or sum(rows) != len(panels):
        raise ValueError("rows must contain 1 or 2 and sum to the panel count")
    for panel, frame in zip(panels, auto_frames(rows, direction)):
        panel["frame"] = frame


def validate_segment(segment, direction):
    fields(segment, "id scene template rows panels", "segment")
    if "scene" in segment:
        string(segment["scene"], "scene")
    panels = array(segment.get("panels"), "panels")
    if not panels:
        raise ValueError("empty panels")
    for i, panel in enumerate(panels, 1):
        key = f"panel {i}"
        fields(panel, "action dialogue frame layer", key)
        string(panel.get("action"), f"{key} action")
        if "layer" in panel and ("frame" not in panel or type(panel["layer"]) is not int):
            raise ValueError(f"{key}: layer requires an explicit frame and integer layer")
        for j, line in enumerate(array(panel.get("dialogue", []), f"{key} dialogue"), 1):
            where = f"{key} line {j}"
            fields(line, "kind speaker text placement", where)
            kind = line.get("kind", "balloon")
            if kind not in ("balloon", "caption", "sfx", "label"):
                raise ValueError(f"{where}: use balloon, caption, sfx or label")
            string(line.get("text"), f"{where} text")
            if kind == "balloon" or "speaker" in line:
                string(line.get("speaker"), f"{where} speaker")
            if "placement" in line:
                string(line["placement"], f"{where} placement")
    layout(segment, direction)


def load_plan(path):
    """Resolve local references relative to the storyboard, never the caller's cwd."""
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    fields(plan, "title size style characters previous continuity direction segments", "episode")
    string(plan.get("title"), "title")
    for name in ("style", "continuity"):
        if name in plan:
            string(plan[name], name)
    if "style" not in plan:
        plan["style"] = base_style()
    direction = plan.setdefault("direction", "ltr")
    if direction not in ("ltr", "rtl"):
        raise ValueError("direction must be ltr or rtl")
    plan.setdefault("size", [800, 1760])
    panel_guide.validate_size(plan["size"])

    def reference(value):
        file = (path.parent / string(value, "reference path")).resolve()
        check_image(file)
        return str(file)

    characters = []
    for item in array(plan.get("characters", []), "characters"):
        if isinstance(item, str):
            characters.append((reference(item), "character"))
        else:
            fields(item, "name path", "character")
            characters.append((reference(item.get("path")), string(item.get("name"), "character name")))
    plan["characters"] = characters
    if "previous" in plan:
        plan["previous"] = reference(plan["previous"])
    seen = set()
    if not array(plan.get("segments"), "segments"):
        raise ValueError("empty segments")
    for i, segment in enumerate(plan["segments"], 1):
        if not isinstance(segment, dict):
            raise ValueError(f"segment {i}: expected an object")
        name = segment_id(segment.setdefault("id", f"{i:02}"), seen, i)
        try:
            validate_segment(segment, direction)
            if "template" in segment:
                segment["template"] = reference(segment["template"])
        except ValueError as exc:
            raise ValueError(f"segment {name}: {exc}") from exc
    return plan


def guide_image(plan, segment):
    if "template" in segment:
        return None
    ordered = sorted(segment["panels"], key=lambda panel: panel.get("layer", 0))
    frames = [panel["frame"] for panel in ordered]
    try:
        guide = panel_guide.render({"size": plan["size"], "panels": frames})
    except ValueError as exc:
        raise ValueError(f"segment {segment['id']} (drawing order): {exc}") from exc
    return guide if any("open" not in frame for frame in frames) else None


def build_prompt(plan, segment, references):
    width, height = plan["size"]
    order = "left to right" if plan["direction"] == "ltr" else "right to left"
    panels = segment["panels"]
    blocks = [
        f"Draw one finished vertical-scroll webtoon image, {width}:{height} aspect. "
        f"Panel count: {len(panels)}. Read top to bottom, {order} for both panels "
        "and balloons within each row. Keep normal lettering and object orientation."
    ]
    if references:
        blocks.append("\n".join(f"Image {i}: {role}" for i, (_, role) in enumerate(references, 1)))
    blocks.append(plan["style"])
    if "continuity" in plan:
        blocks.append("Continuity\n" + plan["continuity"])
    if "scene" in segment:
        blocks.append("Scene\n" + segment["scene"])
    if "template" not in segment:
        blocks.append("Frame coordinates are percentages from the upper left. Boxes and borderless "
                      "areas use [left, top, right, bottom]. Keep unassigned gaps blank white.")
    slots = []
    for row, count in enumerate(segment.get("rows", []), 1):
        sides = ["left", "right"] if plan["direction"] == "ltr" else ["right", "left"]
        for side in (sides if count == 2 else ["full width"]):
            slots.append(f"Row {row}, {side}.")
    for i, panel in enumerate(panels, 1):
        label = f"{i}."
        if slots:
            label += f" {slots[i-1]}"
        if "frame" in panel:
            shape, coords = next(iter(panel["frame"].items()))
            label += f" {'borderless' if shape == 'open' else shape} {coords}%."
        lines = [f"{label} {panel['action']}"]
        for line in panel.get("dialogue", []):
            placement = f" ({line['placement']})" if "placement" in line else ""
            kind = line.get("kind", "balloon")
            role = {"balloon": "Balloon", "caption": "Caption", "sfx": "Sound effect", "label": "Label"}[kind]
            speaker = f" for {line['speaker']}" if "speaker" in line else ""
            lines.append(f"{role}{speaker}{placement}, exact text between delimiters: «{line['text']}»")
        if not panel.get("dialogue"):
            lines.append("Silent.")
        blocks.append("\n".join(lines))
    blocks.append("Only render explicitly specified lettering, verbatim. Omit outer delimiters and speaker labels. "
                  "Large legible text. Keep balloons and tails fully visible, pointing to their speakers. "
                  "No panel numbers, planning marks, signatures or other text.")
    return "\n\n".join(blocks) + "\n"
