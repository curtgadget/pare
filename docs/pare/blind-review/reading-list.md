# Reading list: blind-review

- `shared/rules.md` — House rules, budgets, settings, run folder files, and closing rules.
- `skills/start/SKILL.md` — Stages list, sizing, look-first check, and how stages chain.
- `skills/decide/SKILL.md` — How "decided for you" items work and how `brief.md` records decisions and "Not doing".
- `skills/plan/SKILL.md` — Where the tuning phase and tuning list are defined (lines 29–37, 41–73, 130–135).
- `skills/build/SKILL.md` — How phases verify "Done when", open PRs (`Pare: <run name>, phase N`), handle tuning items, and close runs.
- `skills/check/SKILL.md` — How Pare launches fresh-eyes subagents across harnesses with no conversation history.
- `skills/status/SKILL.md` — How run progress is looked up from PRs and how the tuning list is reported.
- `shared/handing-on.md` — How the home session merges a phase PR and offers the next phase.
- `shared/reviewer-contract.md` — The read-only plan reviewer contract (findings cap, format, "Not wanted").
- `shared/codex.md` — ChatGPT/Codex `run.json` phase lifecycle and handoff rules.
- `scripts/run_state.py` — Validation and handoff script assuming numbered PR-backed phases.
- `adapters/opencode/install.py` — Installer that wraps `skills/` and injects read-only permissions onto every `agents/*.md`.
- `scripts/pack.py` — Packager for OpenAI archive; checks manifest versions and bundles folders.
- `tests/test_pages.py` — Existing packaging and page tests (`test_archive_includes_shared_renderer_and_ledger`).
- `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` — Three plugin manifests carrying the version field.
- `CHANGELOG.md`, `README.md`, `docs/guide.md`, `docs/harnesses.md` — Changelog and user-facing workflow and harness documentation.
- `docs/pare/look-picture/brief.md` — Precedent for holding phases on a feature branch before merging to `main` and tagging.
