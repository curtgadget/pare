# Plan: Fresh-eyes trial before tuning
Brief: ./brief.md
Shipping: One pull request per phase into integration branch `pare/blind-review` (cut from `main`), each opened once the previous phase merges into `pare/blind-review`. Plan files (`docs/pare/blind-review/`) travel with phase 1's pull request. Held on `pare/blind-review` until tried on one real user-facing feature run, then merged to `main` and tagged `v0.12.0` on the person's yes (same release route used for 0.11.0 in `docs/pare/look-picture/brief.md:25-26,81-83`, with validation commands from `docs/guide.md:208-216`). No tuning list for this run itself (not a runnable user-facing app).

## Phases at a glance
| # | What people get | Depends on | Alongside | Model |
| --- | --- | --- | --- | --- |
| 1 | The cold trial contract (`shared/trial-contract.md`) and standalone `trial` skill (`pare:trial` / `pare-trial`), tested for packaging and OpenCode install | none | none | strongest |
| 2 | Decide, Plan, Build, house rules, docs, and manifests wired so runnable user-facing runs get a trial-and-tuning phase by default (opt-out under Decided for you) | 1 | none | middle |

## Phase 1: Trial contract and standalone trial skill
- Changes:
  - Write `shared/trial-contract.md` mirroring `shared/reviewer-contract.md`: what the cold tester receives (inline launch/setup steps, concrete user goal, and `Turned down` / `Not doing` exclusions; no conversation history, no source code, no git diff, no `plan.md`, no full `brief.md`, no persona), what it does (launches and drives the running product cold, never reads source code, never modifies repository files—temp outputs outside the repo are allowed), output shape (up to 7 blockers/majors worst first with steps to reproduce and evidence, plus `Verdict`, `Could not run`, `More`), and "Not wanted".
  - Write `skills/trial/SKILL.md` (`name: trial`) with the standard `${CLAUDE_PLUGIN_ROOT}` `<Pare root>` preamble (and missing-rules stop from `skills/check/SKILL.md:8-11`) to spawn one fresh general-purpose subagent (`fork_context: false` / `fork_turns: "none"`) on `Pare reviewer model` or the strongest available model, passing the full path to `<Pare root>/shared/trial-contract.md` plus inline launch steps, user goal, and exclusions extracted from `## Trial brief` and `brief.md`'s `Turned down` / `Not doing` (or built from the person's prompt when standalone)—never passing paths to `plan.md` or `brief.md`.
  - Instruct `skills/trial/SKILL.md` to verify every reported finding against the running product before believing it, drop false alarms and out-of-scope items, write no file in the run folder, handle missing subagents or unlaunchable environments with a plain `could not run` report, never re-run in a loop, and—when invoked standalone—report verified findings (or `could not run`) in chat and stop without editing code.
  - Add `test_trial_contract_and_skill_packaged_and_installed` in `tests/test_pages.py` verifying `scripts/pack.py` includes `shared/trial-contract.md` and `skills/trial/SKILL.md`, and `adapters/opencode/install.py` installs `skills/pare-trial/SKILL.md` (with `${CLAUDE_PLUGIN_ROOT}` rewritten to the bundle path) and `skills/pare-start/pare/shared/trial-contract.md` without adding any file under `agents/`.
- Files:
  - `shared/trial-contract.md` (new) — Contract for the cold product tester.
  - `skills/trial/SKILL.md` (new) — Standalone and tuning-called `trial` skill.
  - `tests/test_pages.py` (changed) — Add packaging and OpenCode installer test for `trial`.
- Relies on:
  - `shared/reviewer-contract.md:1-55` — Existing Pare contract structure (findings cap of 7, severity levels, closing lines, "Not wanted").
  - `skills/check/SKILL.md:8-11,25-57` — Standard `${CLAUDE_PLUGIN_ROOT}` `<Pare root>` preamble and cross-harness pattern for spawning fresh subagents (`fork_context: false` / `fork_turns: "none"`), naming `Pare reviewer model` or strongest, and verifying findings before acting.
  - `adapters/opencode/install.py:26-29,45-46,50,83-100` — Rewrites `${CLAUDE_PLUGIN_ROOT}` to `skills/pare-start/pare`, installs every `skills/*/SKILL.md` as `pare-<name>`, copies `shared/` into the bundle, and forces `edit/bash/webfetch: deny` on every `agents/*.md`.
  - `scripts/pack.py:17-23` — Automatically bundles all files under `skills/` and `shared/` into `pare-openai.zip`.
  - `scripts/build_page.py:4` — CLI taking `DATA_JSON OUT_HTML` (writes HTML to a caller-supplied path).
  - `shared/rules.md:106-116,133-136` — Run folder file table and closeout removal rules (files not listed stay behind).
  - `tests/test_pages.py:170-177` — Existing `test_archive_includes_shared_renderer_and_ledger` packaging test.
- Tests:
  - `PageTests.test_trial_contract_and_skill_packaged_and_installed` in `tests/test_pages.py`.
- Done when:
  - `python3 -m unittest discover -s tests` passes, including `test_trial_contract_and_skill_packaged_and_installed`.
  - `python3 adapters/opencode/install.py --config-dir <tempdir>` succeeds and writes `skills/pare-trial/SKILL.md` (with no `${CLAUDE_PLUGIN_ROOT}` left) and `skills/pare-start/pare/shared/trial-contract.md` with only the three read-only reviewers in `agents/`.
  - `claude plugin validate .` passes (if `claude` CLI is installed; otherwise note could not check).
  - Running a standalone CLI dry-run of `skills/trial/SKILL.md` with the goal "build a today page from `examples/today.json` into a temp HTML path using `scripts/build_page.py` and confirm it exits 0 with a summary" spawns one fresh subagent with no code reading and returns structured findings or a clean verdict within the 7-finding cap.
- Model: strongest — sets the contract wording and subagent isolation rules that prevent blind-tester noise and code leakage.
- Start prompt: Build phase 1 of docs/pare/blind-review/plan.md

## Phase 2: Wire trial-and-tuning into Decide, Plan, Build, rules, docs, and 0.12.0 manifests
- Changes:
  - Update `skills/decide/SKILL.md` so Pare decides whether a run gets a final trial-and-tuning phase—on by default for look-first runs and any run with a runnable user-facing flow (screens, CLI, interactive flows launchable locally), off for pure backend, docs, or refactors—and records the call under "Decided for you" so the person can opt out or reopen to opt in.
  - Update `skills/plan/SKILL.md` to add a final Tuning phase whenever `brief.md` chooses trial-and-tuning (not only look-first), add an optional `## Trial brief` section holding launch/setup steps and the concrete user goal (no persona, no `brief.md` path link—`trial` extracts `Turned down` / `Not doing` from `brief.md` inline), and note that the Tuning phase starts by running one fresh-eyes trial before working through the tuning list.
  - Update `skills/build/SKILL.md` step 2 so tuning phases read `## Trial brief` and the tuning list alongside `brief.md` and the phase section; and update the build/tuning steps so a tuning phase with `## Trial brief` invokes `pare:trial` (`pare-trial` where skills carry no plugin prefix, falling back to `<Pare root>/skills/trial/SKILL.md` only when skill invocation is unavailable) once first, merges verified blockers/majors with the tuning list, fixes clear-cut bugs in the tuning PR, stops to ask only when a fix changes product behavior or reopens a decision in `brief.md`, and still closes the run (`brief.md` Outcome + removing working files) in the phase's PR when both lists are empty or the trial could not run.
  - Update `shared/rules.md` (Budgets table: 1 fresh trial, once, strongest model, up to 7 findings, no re-run) and `skills/start/SKILL.md` (mention `pare:trial` beside `pare:status` as a standalone skill).
  - Update `README.md`, `docs/guide.md`, `docs/harnesses.md`, `CHANGELOG.md` (`## 0.12.0 (unreleased)`), and bump version from `0.11.1` to `0.12.0` in `plugin.json`, `.claude-plugin/plugin.json`, and `.codex-plugin/plugin.json`.
- Files:
  - `skills/decide/SKILL.md` (changed) — Add trial-and-tuning opt-in rule under "Decided for you".
  - `skills/plan/SKILL.md` (changed) — Broaden tuning phase beyond look-first and add `## Trial brief`.
  - `skills/build/SKILL.md` (changed) — Read `## Trial brief` and tuning list in step 2; invoke `pare:trial` / `pare-trial` first in tuning, triage clear bugs vs trade-offs, and handle clean/could-not-run closeout.
  - `shared/rules.md` (changed) — Add fresh-eyes trial budget row and mention `pare:trial`.
  - `skills/start/SKILL.md` (changed) — Mention `pare:trial` beside `pare:status`.
  - `README.md`, `docs/guide.md`, `docs/harnesses.md` (changed) — Document `trial` skill, broadened tuning phase, and version `0.12.0`.
  - `CHANGELOG.md` (changed) — Add `## 0.12.0 (unreleased)` entry.
  - `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` (changed) — Bump version to `0.12.0`.
- Relies on:
  - `skills/decide/SKILL.md:24-34` — Fixed "Decided for you" list (`size` first) where trial-and-tuning belongs.
  - `skills/plan/SKILL.md:29-37,41-73,130-135` — Existing tuning phase rule (currently look-first only), `plan.md` template, and tuning list rules.
  - `skills/build/SKILL.md:24-26,38-46,70-101` — Step 2 reading scope, build steps, PR marker (`Pare: <run name>, phase N`), verification rules, tuning list notes (lines 93-98), and closing the run (lines 100-101).
  - `skills/start/SKILL.md:14-20,63-66` — Stages overview, `pare:status` sentence, and cross-harness skill invocation pattern (`pare:<name>` / `pare-<name>`, falling back to `<Pare root>/skills/<stage>/SKILL.md`).
  - `adapters/opencode/install.py:27-28,89-92` — `BUNDLE` excludes `skills/`, so OpenCode invokes `pare-trial` by skill name rather than reading `<Pare root>/skills/trial/SKILL.md`.
  - `shared/rules.md:69-81,124-139` — Budgets table and "Closing a run" rules.
  - `skills/status/SKILL.md:65-66` — Already reports tuning list item counts for any run that has one; no edit needed.
  - `README.md:128-151`, `docs/guide.md:47-60,189-204,256-259`, `docs/harnesses.md:7-16,135-156` — Workflow, layout, version, and harness tables.
  - `CHANGELOG.md:1-11` — Newest-first changelog format.
  - `plugin.json:4`, `.claude-plugin/plugin.json:4`, `.codex-plugin/plugin.json:3` — Currently `"0.11.1"`; `scripts/pack.py:17,40-43` fails if the three versions differ.
- Tests:
  - Existing suite in `tests/` (`test_pages.py` including Phase 1's test and `test_run_state.py`), plus `scripts/pack.py --target openai` verifying all three manifests match at `0.12.0`.
- Done when:
  - `python3 -m unittest discover -s tests` and `node --check templates/page.js` pass.
  - `python3 scripts/pack.py --target openai --output <tempdir>` succeeds and reports version `0.12.0` with `shared/trial-contract.md` and `skills/trial/SKILL.md` inside the archive.
  - `claude plugin validate .` passes (if `claude` CLI is installed; otherwise note could not check).
  - Reading `skills/decide/SKILL.md`, `skills/plan/SKILL.md`, `skills/build/SKILL.md`, and `skills/trial/SKILL.md` end-to-end confirms every cross-reference (`## Trial brief`, `shared/trial-contract.md`, tuning list, and run closing) agrees without contradicting `shared/rules.md`.
- Model: middle — mechanical wiring across markdown skills, docs, and manifests once Phase 1 settles the contract.
- Start prompt: Build phase 2 of docs/pare/blind-review/plan.md

## Wording
| Where | Words |
| --- | --- |
| `skills/decide/SKILL.md` ("Decided for you" example) | "End with a fresh-eyes trial and tuning phase." / "Skip the fresh-eyes trial and tuning phase." |
| `skills/plan/SKILL.md` (new section heading) | `## Trial brief` |
| `skills/trial/SKILL.md` (frontmatter description) | `Runs one fresh-eyes trial of the running product cold, with no code context, before tuning or on its own.` |
| `shared/trial-contract.md` (closing lines) | `Verdict: clean \| issues found \| could not run` / `Could not run: <what, and why> \| nothing` / `More: <count> \| none` |

## Risks we accepted
- A general-purpose subagent is told not to read source code or git diffs by contract (`shared/trial-contract.md`), not by tool-level filesystem denial, because it needs bash/browser tools to launch and interact with the app.
- Harnesses without browser/simulator access (or apps requiring a physical device) will report "could not run" and fall back to the existing tuning list rather than running a cold walkthrough.
- Holding on `pare/blind-review` requires updating `docs/pare/blind-review/brief.md` Outcome when phase 2 closes while release to `main` and `v0.12.0` stays pending until tried on one real feature run.
