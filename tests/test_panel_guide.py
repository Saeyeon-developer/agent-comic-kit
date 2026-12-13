"""Run with python -m unittest discover -s tests (Pillow required)."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SKILL = Path(__file__).resolve().parents[1] / ".agents" / "skills" / "build-scroll-webtoon"
SCRIPT = SKILL / "scripts" / "panel_guide.py"
spec = importlib.util.spec_from_file_location("panel_guide", SCRIPT)
guide = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guide)


class GuideTests(unittest.TestCase):
    def test_example_has_inset_diagonal_and_pause(self):
        plan = json.loads((SKILL / "assets" / "discovery.json").read_text(encoding="utf8"))
        page = guide.render(plan)
        self.assertEqual(page.size, (800, 1600))
        with Image.open(SKILL / "assets" / "discovery.png") as example:
            self.assertEqual(example.size, page.size)
            self.assertEqual(example.tobytes(), page.tobytes())
        self.assertEqual(page.getpixel((496, 340)), 0)   # inset
        self.assertEqual(page.getpixel((512, 340)), 255)
        # The diagonal moves right as the reader scrolls down.
        for y, x in [(600, 216), (900, 341)]:
            strip = page.crop((x, y, x + 34, y + 1)).tobytes()
            self.assertEqual(strip.count(b"\xff\x00"), 2)
        self.assertEqual(page.crop((0, 964, 800, 1148)).getextrema(), (255, 255))

    def test_overlapping_frames_and_open_space(self):
        first = {"box": [2, 2, 60, 50]}
        second = {"box": [42, 30, 98, 64]}
        plan = {"size": [101, 201], "panels": [first, second, {"open": [0, 66, 100, 100]}]}
        page = guide.render(plan)
        self.assertEqual(page.getpixel((60, 40)), 0)
        self.assertEqual(page.getpixel((60, 80)), 255)
        self.assertEqual(page.getpixel((42, 80)), 0)
        self.assertEqual(page.crop((0, 130, 101, 201)).getextrema(), (255, 255))

    def test_bad_plans_fail_with_context(self):
        for shape in ({"box": [1, 2, 3]}, {"open": [0, 10, 101, 80]},
                      {"box": [0, 90, 100, 10]}, {"box": [True, 10, 100, 20]},
                      {"box": [0, 0, 100, 100], "extra": 1},
                      {"polygon": [0, 0, 100, 100, 100, 0, 0, 100]},
                      {"polygon": [0, 0, 50, 50, 100, 100]}):
            with self.subTest(shape=shape):
                with self.assertRaisesRegex(ValueError, "panel 1"):
                    guide.render({"panels": [shape]})
        for plan in ({}, {"panels": []}, {"size": [0, 100], "panels": [{"box": [1, 2, 3, 4]}]}):
            with self.assertRaises(ValueError):
                guide.render(plan)

    def test_six_panels_are_advisory_and_existing_file_is_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            output = Path(tmp) / "nested" / "guide.png"
            panels = [{"box": [2, y, 98, y+12]} for y in range(2, 90, 16)]
            plan.write_text(json.dumps({"panels": panels}), encoding="utf-8-sig")
            cmd = [sys.executable, str(SCRIPT), str(plan), str(output)]
            run = subprocess.run(cmd, capture_output=True, text=True, check=True)
            self.assertIn("6 panels", run.stdout)
            self.assertIn("Consider splitting", run.stdout)
            with Image.open(output) as png:
                self.assertEqual(png.format, "PNG")
                self.assertEqual(png.size, (800, 1760))
                for _, y, _, _ in (p["box"] for p in panels):
                    self.assertEqual(png.getpixel((400, round(y * 1759 / 100))), 0)
            prior = output.read_bytes()
            plan.write_text(json.dumps({"panels": panels[:1]}), encoding="utf8")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), prior)


if __name__ == "__main__":
    unittest.main()
