import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_page", ROOT / "scripts/build_page.py")
pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pages)


class PageTests(unittest.TestCase):
    def test_examples_render_on_both_surfaces_without_external_pare_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("decisions", "preview", "look"):
                for surface in ("default", "chatgpt"):
                    out = Path(tmp) / f"{name}-{surface}.html"
                    self.assertEqual(pages.main([str(ROOT / f"examples/{name}.json"), str(out), "--surface", surface]), 0)
                    html = out.read_text()
                    self.assertNotIn("/*PARE_", html)
                    self.assertNotIn('<script src=', html)
                    self.assertEqual("<!doctype html>" in html, surface == "default")

    def test_claude_and_chatgpt_share_identical_pare_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("decisions", "preview", "look"):
                source = str(ROOT / f"examples/{name}.json")
                claude, chatgpt = Path(tmp) / "claude.html", Path(tmp) / "chatgpt.html"
                self.assertEqual(pages.main([source, str(claude), "--fragment"]), 0)
                self.assertEqual(pages.main([source, str(chatgpt), "--surface", "chatgpt"]), 0)
                self.assertEqual(claude.read_text(), chatgpt.read_text())

    def test_look_option_may_name_a_picture_shown_above_the_page(self):
        data = json.loads((ROOT / "examples/look.json").read_text())
        options = data["decisions"][0]["options"]
        for letter, option in zip("ABC", options):
            del option["visual"]
            option["picture"] = letter
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "input.json", Path(tmp) / "out.html"
            source.write_text(json.dumps(data))
            self.assertEqual(pages.main([str(source), str(out), "--fragment"]), 0)
            self.assertIn('"picture": "A"', out.read_text())
            del options[1]["picture"]
            source.write_text(json.dumps(data))
            self.assertEqual(pages.main([str(source), str(out), "--fragment"]), 1)

    def test_revision_identity_changes_and_json_cannot_end_script(self):
        data = json.loads((ROOT / "examples/preview.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "input.json", Path(tmp) / "out.html"
            data["title"] = "</script><script>window.injected=true</script>"
            source.write_text(json.dumps(data))
            pages.main([str(source), str(out), "--surface", "chatgpt"])
            html = out.read_text()
            self.assertNotIn(data["title"], html)
            self.assertIn("<\\/script>", html)
            old = html.split('"_pare_page_key": "')[1].split('"')[0]
            data["summary"] = "Revised product direction"
            source.write_text(json.dumps(data))
            pages.main([str(source), str(out), "--surface", "chatgpt"])
            self.assertNotIn(old, out.read_text())

    def test_invalid_handoff_does_not_render(self):
        errors, _, _ = pages.check({"title": "Run", "handoff": {"phase": 0}})
        self.assertTrue(errors)

    def test_archive_includes_shared_renderer_and_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, str(ROOT / "scripts/pack.py"), "--target", "openai", "--output", tmp], check=True)
            with zipfile.ZipFile(Path(tmp) / "pare-openai.zip") as archive:
                for name in ("templates/page.js", "templates/page.html", "scripts/run_state.py", "shared/codex.md"):
                    self.assertIn(name, archive.namelist())
                self.assertIsNone(archive.testzip())


if __name__ == "__main__":
    unittest.main()
