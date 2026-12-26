"""Prepare, resume or revise a vertical webtoon with an image-capable agent."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops

from storyboard import array, build_prompt, check_image, fields, guide_image, load_plan, segment_id, string

REVIEW = Path(__file__).resolve().parents[1] / "assets" / "review.html"


def prepare(plan_path, folder):
    """Publish only a complete production folder. Never replace an existing project."""
    if folder.exists():
        raise ValueError(f"{folder} exists, use next or prepare in a fresh folder")
    plan = load_plan(plan_path)
    folder.parent.mkdir(parents=True, exist_ok=True)
    jobs = []
    with TemporaryDirectory(dir=folder.parent) as scratch:
        work = Path(scratch) / "_work"
        work.mkdir()
        for segment in plan["segments"]:
            name = segment["id"]
            refs = [(path, f"{character} sheet, match identity, proportions, clothing and props.")
                    for path, character in plan["characters"]]
            guide = guide_image(plan, segment)
            if guide is not None:
                filename = f"{name}.guide.png"
                guide.save(work / filename)
                refs.append((f"_work/{filename}", "current layout only. Preserve borders, overlaps and gaps."))
            elif "template" in segment:
                refs.append((segment["template"], "current layout. Preserve the supplied composition. Omit notes."))
            previous = jobs[-1]["output"] if jobs else plan.get("previous")
            if previous:
                refs.append((previous, "previous finished segment for continuity of cast, "
                             "props, place and light. Do not repeat its layout or events."))
            prompt = build_prompt(plan, segment, refs)
            (work / f"{name}.txt").write_text(prompt, encoding="utf-8")
            jobs.append({"id": name, "output": f"{name}.png",
                         "references": [path for path, _ in refs]})
            if len(segment["panels"]) > 5:
                print(f"{name}: consider splitting {len(segment['panels'])} panels at a pause.")
        (work / "queue.json").write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")
        # Local review files never include the paths of private references.
        data = {key: plan[key] for key in ("title", "size", "direction")}
        data["segments"] = [{key: s[key] for key in ("id", "panels", "scene") if key in s}
                            for s in plan["segments"]]
        payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
        html = REVIEW.read_text(encoding="utf-8").replace("__EPISODE_JSON__", payload)
        (work / "review.html").write_text(html, encoding="utf-8")
        folder.mkdir()
        work.rename(folder / "_work")
    print(f"Prepared {len(jobs)} segments in {folder}. Run next to get the first image request.")


def load_queue(work):
    jobs = json.loads((work / "queue.json").read_text(encoding="utf-8"))
    if not array(jobs, "queue"):
        raise ValueError("empty queue")
    seen = set()
    for i, job in enumerate(jobs, 1):
        fields(job, "id output references", f"queue item {i}")
        name = segment_id(job.get("id"), seen, i)
        if job.get("output") != f"{name}.png":
            raise ValueError(f"queue item {i}: expected output {name}.png")
        for path in array(job.get("references"), f"queue item {i} references"):
            string(path, f"queue item {i} reference")
    return jobs


def request(folder, target=None, change=None):
    """Return the exact prompt and ordered paths to pass to the image tool."""
    work = folder / "_work"
    jobs = load_queue(work)
    for job in jobs:
        name = job["id"]
        output = folder / job["output"]
        if output.is_symlink():
            raise ValueError(f"expected a regular file at {output}")
        if target is None:
            if output.exists():
                check_image(output, finished=True)
                continue
        elif target != name:
            continue
        prompt = string((work / f"{name}.txt").read_text(encoding="utf-8"), f"{name} prompt")
        paths = [folder / path for path in job["references"]]
        for path in paths:
            check_image(path)
        if target is not None:
            if not change or not change.strip():
                raise ValueError("describe the requested change")
            check_image(output, finished=True)
            paths.append(output)
            prompt = (f"EDIT Image {len(paths)} only. Change only this: {change}\n"
                      "Preserve everything else including framing, character design, lettering "
                      "and unaffected actions. The original brief below is context. "
                      "The requested change takes priority.\n\n" + prompt)
            revision = 1
            output = work / f"{name}.rev-{revision:02}.png"
            while output.exists() or output.is_symlink():
                revision += 1
                output = work / f"{name}.rev-{revision:02}.png"
        return {"segment": name, "prompt": prompt,
                "referenced_image_paths": [str(p.resolve()) for p in paths],
                "output": str(output.resolve())}
    if target is not None:
        raise ValueError(f"unknown segment {target}")
    return {"complete": len(jobs), "review": str((work / "review.html").resolve())}


def measure(path):
    """Measure uninterrupted near-white runs, following docs/webtoon-direction.md."""
    with Image.open(path) as image:
        width, height = image.size
        red, green, blue = image.convert("RGB").split()
    darkest = ImageChops.darker(ImageChops.darker(red, green), blue)
    white = darkest.point([int(n > 240) for n in range(256)]).tobytes()
    runs = []
    start = None
    for y in range(height + 1):
        count = white.count(b"\x01", y * width, (y + 1) * width)
        if count > 0.99 * width:
            if start is None:
                start = y
        elif start is not None:
            pixels = round((y - start) * 360 / width)
            if pixels:
                runs.append({"from_pct": round(start * 100 / height, 2),
                             "to_pct": round(y * 100 / height, 2), "px_at_360": pixels})
            start = None
    return {"file": path.name, "size": [width, height], "height_at_360": round(height * 360 / width),
            "near_white_runs": runs}


def main():
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("prepare", help="create a new production folder from a JSON storyboard")
    start.add_argument("plan", type=Path)
    start.add_argument("folder", type=Path)
    resume = commands.add_parser("next", help="get the first unfinished image request as JSON")
    resume.add_argument("folder", type=Path)
    edit = commands.add_parser("revise", help="get a non-destructive edit request as JSON")
    edit.add_argument("folder", type=Path)
    edit.add_argument("segment")
    edit.add_argument("change")
    check = commands.add_parser("measure", help="measure near-white row runs at 360px reading width")
    check.add_argument("images", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.plan, args.folder)
        elif args.command == "measure":
            print(json.dumps([measure(p) for p in args.images], ensure_ascii=False, indent=2))
        else:
            job = request(args.folder, getattr(args, "segment", None), getattr(args, "change", None))
            print(json.dumps(job, ensure_ascii=False, indent=2))
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
