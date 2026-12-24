import importlib.util
import json
from pathlib import Path
import shutil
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
            for name in ("decisions", "preview", "look", "today", "finish"):
                for surface in ("default", "chatgpt"):
                    out = Path(tmp) / f"{name}-{surface}.html"
                    self.assertEqual(pages.main([str(ROOT / f"examples/{name}.json"), str(out), "--surface", surface]), 0)
                    html = out.read_text()
                    self.assertNotIn("/*PARE_", html)
                    self.assertNotIn('<script src=', html)
                    self.assertEqual("<!doctype html>" in html, surface == "default")

    def test_finish_reuses_an_ordinary_decision_after_the_look(self):
        finish = json.loads((ROOT / "examples/finish.json").read_text())["decisions"][0]
        look = json.loads((ROOT / "examples/look.json").read_text())
        look["decisions"].append(finish)
        self.assertEqual(finish["id"], "finish")
        self.assertFalse(finish.get("look", False))
        self.assertEqual([option["id"] for option in finish["options"]], ["focused", "fixes", "checks"])
        errors, warnings, _ = pages.check(look)
        self.assertEqual((errors, warnings), ([], []))

    def test_claude_and_chatgpt_share_identical_pare_fragments(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("decisions", "preview", "look", "today", "finish"):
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

    def decision_page_with_today(self):
        data = json.loads((ROOT / "examples/decisions.json").read_text())
        data["today"] = json.loads((ROOT / "examples/today.json").read_text())
        return data

    def test_today_problem_needs_what_and_evidence(self):
        for key in ("what", "evidence"):
            data = json.loads((ROOT / "examples/today.json").read_text())
            data["problems"][0][key] = " "
            errors, _, _ = pages.check(data)
            self.assertTrue(any(key in e for e in errors), errors)
            page = self.decision_page_with_today()
            del page["today"]["problems"][1][key]
            errors, _, _ = pages.check(page)
            self.assertTrue(any(key in e for e in errors), errors)

    def test_today_steps_and_numbers_must_hold_together(self):
        data = json.loads((ROOT / "examples/today.json").read_text())
        self.assertEqual(pages.check(data)[0], [])
        data["problems"][0]["step"] = "nowhere"
        self.assertTrue(any("names no step" in e for e in pages.check(data)[0]))
        data = json.loads((ROOT / "examples/today.json").read_text())
        data["problems"][0]["n"], data["problems"][1]["n"] = 2, 1
        self.assertTrue(any("in order" in e for e in pages.check(data)[0]))
        data = json.loads((ROOT / "examples/today.json").read_text())
        del data["problems"][2]["checked"]
        self.assertTrue(any("checked" in e for e in pages.check(data)[0]))

    def test_every_problem_is_accounted_for(self):
        page = self.decision_page_with_today()
        self.assertEqual(pages.check(page)[0], [])
        page["notInRun"] = []
        errors, _, _ = pages.check(page)
        self.assertEqual(errors, [errors[0]])
        self.assertIn("problem 3", errors[0])
        page["decided"][1]["answers"] = [3]
        self.assertEqual(pages.check(page)[0], [], "a decided item can account for a problem")

    def test_answers_must_name_a_problem(self):
        page = self.decision_page_with_today()
        page["decisions"][2]["answers"] = [4]
        self.assertTrue(any("answers 4" in e for e in pages.check(page)[0]))
        page = self.decision_page_with_today()
        page["notInRun"][0]["problem"] = 9
        self.assertTrue(any("problem 9" in e for e in pages.check(page)[0]))
        page = json.loads((ROOT / "examples/decisions.json").read_text())
        del page["today"], page["notInRun"]
        self.assertTrue(pages.check(page)[0], "answers with no today name nothing")

    def test_today_path_is_read_beside_the_data_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "run"
            folder.mkdir()
            data = json.loads((ROOT / "examples/decisions.json").read_text())
            (folder / "decisions.json").write_text(json.dumps(data))
            (folder / "today.json").write_text((ROOT / "examples/today.json").read_text())
            out = Path(tmp) / "elsewhere" / "page.html"
            self.assertEqual(pages.main([str(folder / "decisions.json"), str(out), "--fragment"]), 0)
            html = out.read_text()
            self.assertIn("Most people quit setup on this screen.", html)
            self.assertNotIn('"today": "today.json"', html)
            first = html.split('"_pare_page_key": "')[1].split('"')[0]
            record = json.loads((folder / "today.json").read_text())
            record["problems"][0]["what"] = "Most people quit here."
            (folder / "today.json").write_text(json.dumps(record))
            self.assertEqual(pages.main([str(folder / "decisions.json"), str(out), "--fragment"]), 0)
            self.assertNotIn(first, out.read_text(), "a changed picture is a new page")

    def test_missing_today_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "decisions.json", Path(tmp) / "page.html"
            source.write_text((ROOT / "examples/decisions.json").read_text())
            self.assertEqual(pages.main([str(source), str(out)]), 1)
            self.assertFalse(out.exists())

    def test_today_budget_warns(self):
        data = json.loads((ROOT / "examples/today.json").read_text())
        self.assertEqual(pages.check(data)[1], [])
        data["steps"] += [{"id": f"s{i}", "label": f"Step {i}"} for i in range(4)]
        data["problems"] += [{"n": n, "step": "goal", "what": "Wrong.", "evidence": "Seen.", "checked": True} for n in range(4, 9)]
        data["problems"][0]["evidence"] += " It has been this way since the first release, and nobody has measured it since."
        errors, warnings, _ = pages.check(data)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 3, warnings)

    def test_decision_page_without_today_still_builds(self):
        data = json.loads((ROOT / "examples/decisions.json").read_text())
        del data["today"], data["notInRun"]
        for d in data["decisions"]:
            d.pop("answers", None)
        errors, _, described = pages.check(data)
        self.assertEqual(errors, [])
        self.assertNotIn("today", described)
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp) / "input.json", Path(tmp) / "out.html"
            source.write_text(json.dumps(data))
            self.assertEqual(pages.main([str(source), str(out), "--fragment"]), 0)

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

    def test_candidate_manifest_versions_agree(self):
        manifests = ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
        versions = [json.loads((ROOT / name).read_text())["version"] for name in manifests]
        self.assertEqual(versions, [versions[0]] * len(manifests))
        self.assertTrue(versions[0])

    def test_project_runs_are_excluded_from_archive_and_opencode_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "source"
            for folder in ("adapters", "agents", "examples", "scripts", "shared", "skills", "templates",
                           ".claude-plugin", ".codex-plugin"):
                shutil.copytree(ROOT / folder, root / folder)
            for name in ("plugin.json", "LICENSE", "README.md"):
                shutil.copy2(ROOT / name, root / name)
            run = root / "docs/pare/synthetic-run/nested"
            run.mkdir(parents=True)
            (run.parent / "run.json").write_text('{"private": "synthetic-ledger-sentinel"}')
            (run / "private-path.txt").write_text("/synthetic/local/session.jsonl")
            shutil.copy2(ROOT / "docs/guide.md", root / "docs/guide.md")

            subprocess.run([sys.executable, str(root / "scripts/pack.py"), "--target", "openai",
                            "--output", tmp], check=True)
            extracted = Path(tmp) / "extracted"
            with zipfile.ZipFile(Path(tmp) / "pare-openai.zip") as archive:
                archive.extractall(extracted)
            self.assertTrue((extracted / "docs/guide.md").is_file())
            self.assertFalse((extracted / "docs/pare").exists())

            config = Path(tmp) / "opencode"
            subprocess.run([sys.executable, str(root / "adapters/opencode/install.py"),
                            "--config-dir", str(config)], check=True)
            self.assertFalse(list(config.rglob("run.json")))
            self.assertFalse(list(config.rglob("private-path.txt")))
            bundle = config / "skills/pare-start/pare"
            for relative in ("scripts/usage.py", "scripts/run_state.py", "shared/codex.md",
                             "shared/rules.md", "shared/trial-contract.md", "shared/reviewer-contract.md",
                             "shared/coordinator.md", "shared/code-review.md",
                             "scripts/merge_check.py", "shared/handing-on.md"):
                for runtime in (extracted, bundle):
                    self.assertEqual((runtime / relative).read_bytes(), (root / relative).read_bytes())

    def test_trial_contract_and_skill_packaged_and_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack_dir = Path(tmp) / "pack"
            config_dir = Path(tmp) / "opencode"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts/pack.py"), "--target", "openai", "--output", str(pack_dir)],
                check=True,
            )
            with zipfile.ZipFile(pack_dir / "pare-openai.zip") as archive:
                for name in ("shared/trial-contract.md", "skills/trial/SKILL.md"):
                    self.assertIn(name, archive.namelist())
                self.assertIsNone(archive.testzip())

            subprocess.run(
                [sys.executable, str(ROOT / "adapters/opencode/install.py"), "--config-dir", str(config_dir)],
                check=True,
            )
            bundle = (config_dir / "skills" / "pare-start" / "pare").resolve()
            skill_file = config_dir / "skills" / "pare-trial" / "SKILL.md"
            contract_file = bundle / "shared" / "trial-contract.md"
            self.assertTrue(skill_file.is_file())
            self.assertTrue(contract_file.is_file())
            skill_text = skill_file.read_text(encoding="utf-8")
            self.assertNotIn("${CLAUDE_PLUGIN_ROOT}", skill_text)
            self.assertIn(str(bundle), skill_text)
            agents = sorted(p.name for p in (config_dir / "agents").iterdir())
            self.assertEqual(agents, ["pare-build-ready.md", "pare-code-truth.md", "pare-smaller.md"])


if __name__ == "__main__":
    unittest.main()
