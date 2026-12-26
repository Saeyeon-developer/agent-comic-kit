"""Render the frame geometry of one webtoon segment as a blank PNG."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw


def vertices(panel):
    if not isinstance(panel, dict) or set(panel) not in ({"box"}, {"polygon"}, {"open"}):
        raise ValueError("use exactly one of box, polygon or open")
    shape, numbers = next(iter(panel.items()))
    if not isinstance(numbers, list) or not all(
        type(n) in (int, float) and 0 <= n <= 100 for n in numbers
    ):
        raise ValueError("expected a flat list of percentages in [0, 100]")
    if shape != "polygon":
        if len(numbers) != 4:
            raise ValueError("expected left, top, right, bottom")
        left, top, right, bottom = numbers
        if left >= right or top >= bottom:
            raise ValueError("box must have positive width and height")
        return [(left, top), (right, top), (right, bottom), (left, bottom)]

    if len(numbers) < 6 or len(numbers) % 2:
        raise ValueError("expected at least three x,y pairs")
    points = list(zip(numbers[::2], numbers[1::2]))
    # Every other vertex must lie strictly on one side of each edge.
    signs = set()
    for i, (x, y) in enumerate(points):
        u, v = points[(i + 1) % len(points)]
        for j, (a, b) in enumerate(points):
            if j not in (i, (i + 1) % len(points)):
                cross = (u - x) * (b - y) - (v - y) * (a - x)
                signs.add((cross > 0) - (cross < 0))
    if 0 in signs or len(signs) != 1:
        raise ValueError("use a convex polygon in perimeter order without repeated points")
    return points


def validate_size(size):
    if not isinstance(size, list) or len(size) != 2 or not all(
        type(n) is int and 64 <= n <= 4096 for n in size
    ):
        raise ValueError("size must be [width, height] in pixels, each 64 to 4096")


def render(plan):
    if not isinstance(plan, dict) or set(plan) - {"size", "panels"}:
        raise ValueError("expected an object with panels and optional size")
    size = plan.get("size", [800, 1760])
    validate_size(size)
    panels = plan.get("panels")
    if not isinstance(panels, list) or not panels:
        raise ValueError("expected a nonempty panels list")
    width, height = size
    image = Image.new("L", (width, height), 255)
    draw = ImageDraw.Draw(image)
    for i, panel in enumerate(panels, 1):
        try:
            points = vertices(panel)
        except ValueError as exc:
            raise ValueError(f"panel {i}: {exc}") from exc
        if "open" in panel:
            continue
        pixels = [(round(x * (width - 1) / 100), round(y * (height - 1) / 100))
                  for x, y in points]
        if len(set(pixels)) != len(points):
            raise ValueError(f"panel {i}: points coincide at this resolution")
        # Later frames cover earlier lines, including at overlapping corners.
        draw.polygon(pixels, fill=255, outline=0, width=max(1, round(width / 300)))
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("output must be a PNG")
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
        image = render(plan)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as stream:
            image.save(stream, format="PNG")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    count = len(plan["panels"])
    print(f"{args.output} ({image.width}x{image.height}, {count} panels)")
    if count > 5:
        print("Consider splitting at a pause unless the single page is intentional.")
    for i, panel in enumerate(plan["panels"], 1):
        kind, coords = next(iter(panel.items()))
        print(f"{i}. {kind} {coords}%")


if __name__ == "__main__":
    main()
