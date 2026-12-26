"""Production workflow tests. No image service or credentials required."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "build-scroll-webtoon"
SCRIPT = SKILL / "scripts" / "episode.py"


class EpisodeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.plan = self.root / "콘티.json"
        self.folder = self.root / "episode"
        self.work = self.folder / "_work"
        self.segment = {"rows": [2, 1], "panels": [
            {"action": "Fork"}, {"action": "Bite"}, {"action": "Smile"}]}
        self.story = {"title": "한 입", "size": [101, 201], "segments": [self.segment]}

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                                capture_output=True, encoding="utf-8", errors="replace", cwd=ROOT)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr

    def prepare(self, ok=True):
        self.plan.write_text(json.dumps(self.story, ensure_ascii=False), encoding="utf-8-sig")
        return self.cli("prepare", self.plan, self.folder, ok=ok)

    def job(self):
        return json.loads(self.cli("next", self.folder))

    def test_left_and_right_preserve_story_and_dialogue_order(self):
        self.segment["panels"][2]["dialogue"] = [
            {"speaker": "가", "text": "“진짜?”\n와!", "placement": "above her head"},
            {"speaker": "나", "text": "응!"}]
        for direction, start, end in [(None, "left", "right"), ("rtl", "right", "left")]:
            with self.subTest(direction=direction):
                if direction:
                    self.story["direction"] = direction
                    self.folder = self.root / direction
                self.prepare()
                prompt = self.job()["prompt"]
                self.assertIn(f"{start} to {end} for both panels and balloons", prompt)
                first, second = ("4", "51") if not direction else ("51", "4")
                self.assertIn(f"1. Row 1, {start}. box [{first},", prompt)
                self.assertIn(f"2. Row 1, {end}. box [{second},", prompt)
                self.assertLess(prompt.index("Fork"), prompt.index("Bite"))
                self.assertLess(prompt.index("Bite"), prompt.index("Smile"))
                self.assertIn("가 (above her head)", prompt)
                self.assertIn("«“진짜?”\n와!»", prompt)
                self.assertLess(prompt.index("진짜"), prompt.index("응!"))
                self.assertNotIn("name: base-webtoon-style", prompt)
                self.assertIn("# Base Art Style", prompt)

    def test_example_and_resume_validate_actual_files(self):
        self.cli("prepare", ROOT / "docs" / "moon-mail" / "episode.json", self.folder)
        first = self.job()
        self.assertEqual(first["segment"], "01")
        self.assertIn("달님, 편지 왔어요!", first["prompt"])
        self.assertEqual([Path(p).name for p in first["referenced_image_paths"]],
                         ["byeol.png", "01.guide.png"])
        Path(first["output"]).write_bytes(b"broken")
        self.assertIn("cannot read", self.cli("next", self.folder, ok=False))
        Image.new("RGB", (100, 220)).save(first["output"])
        second = self.job()
        self.assertIn("Image 3: previous", second["prompt"])
        self.assertIn("borderless [0, 62, 100, 100]", second["prompt"])
        self.assertEqual(second["referenced_image_paths"][-1], first["output"])
        Image.new("RGB", (100, 220)).save(second["output"])
        done = self.job()
        self.assertEqual(done["complete"], 2)
        self.assertTrue(Path(done["review"]).is_file())

    def test_continuation_keeps_named_sheets_and_updates_previous(self):
        for file in ("a.png", "b.png", "last.png"):
            Image.new("RGB", (100, 220)).save(self.root / file)
        self.story.update(characters=["a.png", {"name": "빈", "path": "b.png"}],
                          previous="last.png", segments=[self.segment, self.segment])
        self.prepare()
        first = self.job()
        self.assertIn("Image 2: 빈 sheet", first["prompt"])
        self.assertIn("Image 4: previous", first["prompt"])
        self.assertEqual([Path(p).name for p in first["referenced_image_paths"]],
                         ["a.png", "b.png", "01.guide.png", "last.png"])
        Image.new("RGB", (100, 220)).save(first["output"])
        self.assertEqual([Path(p).name for p in self.job()["referenced_image_paths"]],
                         ["a.png", "b.png", "02.guide.png", "01.png"])

    def test_template_never_redrawn_and_revision_is_non_destructive(self):
        source = self.root / "layout.png"
        Image.new("L", (100, 220)).save(source)
        self.story.update(style="My style.\n색연필.", direction="rtl")
        self.segment.pop("rows")
        self.segment.update(template=source.name, id="04-1")
        self.prepare()
        first = self.job()
        self.assertEqual(first["referenced_image_paths"], [str(source)])
        self.assertNotIn("Base Art", first["prompt"])
        self.assertIn("My style.\n색연필.", first["prompt"])
        self.assertFalse(list(self.work.glob("*.guide.png")))
        output = Path(first["output"])
        output.write_bytes(source.read_bytes())
        args = ("revise", self.folder, "04-1", "Keep the fork visible")
        edit = json.loads(self.cli(*args))
        self.assertEqual(edit["referenced_image_paths"], [str(source), str(output)])
        self.assertIn("EDIT Image 2", edit["prompt"])
        self.assertIn(args[-1], edit["prompt"])
        self.assertEqual(Path(edit["output"]), self.work / "04-1.rev-01.png")
        Path(edit["output"]).write_bytes(source.read_bytes())
        self.assertNotEqual(json.loads(self.cli(*args))["output"], edit["output"])
        self.assertEqual(output.read_bytes(), source.read_bytes())
        self.assertIn("unknown segment", self.cli("revise", self.folder, "01", "x", ok=False))

    def test_borderless_text_only_and_html_is_inert(self):
        unsafe = "</script><script>alert(1)</script>"
        self.story["segments"] = [{"panels": [{
            "frame": {"open": [0, 0, 100, 100]}, "action": unsafe,
            "dialogue": [{"kind": "caption", "text": "밤."}, {"kind": "sfx", "text": "쿵!"}]
        }]}]
        self.prepare()
        first = self.job()
        self.assertEqual(first["referenced_image_paths"], [])
        self.assertNotIn("Image 1:", first["prompt"])
        self.assertIn("Sound effect", first["prompt"])
        self.assertIn("«밤.»", first["prompt"])
        html = (self.work / "review.html").read_text(encoding="utf-8")
        self.assertNotIn(unsafe, html)
        self.assertNotIn("__EPISODE_JSON__", html)
        payload = html.split('type="application/json">')[1].split("</script>")[0]
        self.assertEqual(json.loads(payload)["segments"][0]["panels"][0]["action"], unsafe)

    def test_explicit_geometry_stays_fixed_and_layer_is_separate_from_reading_order(self):
        self.story["direction"] = "rtl"
        self.story["segments"] = [{"panels": [
            {"action": "First", "frame": {"box": [42, 30, 98, 64]}, "layer": 1},
            {"action": "Next", "frame": {"polygon": [2, 2, 60, 2, 60, 50, 2, 50]}}
        ]}]
        self.prepare()
        prompt = self.job()["prompt"]
        self.assertIn("1. box [42, 30, 98, 64]%. First", prompt)
        with Image.open(self.work / "01.guide.png") as guide:
            self.assertEqual(guide.getpixel((60, 80)), 255)
            self.assertEqual(guide.getpixel((42, 80)), 0)

    def test_errors_do_not_leave_half_prepared_episode(self):
        cases = [
            ({"direction": "vertical"}, "direction"),
            ({"size": [3, 40]}, "size"),
            ({"characters": ["missing.png"]}, "cannot read"),
            ({"segments": [self.segment, dict(self.segment, id="01")]}, "unique numeric"),
            ({"segments": [dict(self.segment, id="../01")]}, "unique numeric"),
            ({"segments": [dict(self.segment, rows=[True, 2])]}, "rows"),
            ({"segments": [dict(self.segment, rows=[2])]}, "rows"),
            ({"segments": [dict(self.segment, template="x.png")]}, "template"),
            ({"segments": [{"panels": [{"action": "x", "dialogue": [{"text": "y"}]}]}]}, "speaker"),
            ({"segments": [self.segment, {"panels": [{"action": "x", "frame": {"open": []}}]}]}, "segment 02"),
            ({"segments": [{"panels": [{"action": "x", "dialog": []}]}]}, "unknown fields"),
        ]
        original = self.story
        for patch, message in cases:
            with self.subTest(patch=patch):
                self.story = dict(original, **patch)
                self.assertIn(message, self.prepare(ok=False))
                self.assertFalse(self.folder.exists())

    def test_advisory_and_existing_folder_safety(self):
        self.story["segments"] = [{"panels": [{"action": "rain"}] * 6}]
        self.assertIn("consider splitting", self.prepare())
        original = self.work / "01.txt"
        original.write_text("keep", encoding="utf-8")
        self.assertIn("exists", self.prepare(ok=False))
        self.assertEqual(original.read_text(encoding="utf-8"), "keep")
        (self.work / "01.guide.png").unlink()
        self.assertIn("cannot read", self.cli("next", self.folder, ok=False))

    def test_corrupt_queue_does_not_suggest_an_unrelated_output(self):
        self.prepare()
        queue = self.work / "queue.json"
        original = json.loads(queue.read_text(encoding="utf-8"))[0]
        for jobs in ([], [None], [original, original], [dict(original, id="../x")],
                     [dict(original, output="../other.png")], [dict(original, references=None)]):
            with self.subTest(jobs=jobs):
                queue.write_text(json.dumps(jobs), encoding="utf-8")
                self.cli("next", self.folder, ok=False)

    def test_near_white_threshold_and_end_of_page(self):
        page = Image.new("RGB", (200, 400), "black")
        page.paste((241, 241, 241), (0, 100, 200, 150))
        page.paste((240, 255, 255), (0, 120, 2, 140))
        page.paste((255, 255, 255), (0, 390, 199, 400))
        page.save(self.root / "page.png")
        report, = json.loads(self.cli("measure", self.root / "page.png"))
        self.assertEqual(report["height_at_360"], 720)
        self.assertEqual(report["near_white_runs"], [
            {"from_pct": 25.0, "to_pct": 30.0, "px_at_360": 36},
            {"from_pct": 35.0, "to_pct": 37.5, "px_at_360": 18},
            {"from_pct": 97.5, "to_pct": 100.0, "px_at_360": 18},
        ])


if __name__ == "__main__":
    unittest.main()
