# Fresh-eyes trial before tuning

## What and why

Today Pare verifies each build phase against its own "Done when" list, so nobody tries the assembled feature end-to-end cold after all phases merge. Only look-first plans get a tuning phase, and plans carry no launch recipe or task goal for a context-free tester. This change adds a fresh-eyes product trial as the first step of the tuning phase (and as a standalone `trial` skill), broadens tuning to any run with a runnable user-facing flow, and lets Pare opt a run in under "Decided for you" on the decision page so the person can opt out without adding a stop.

## Decisions

| Decision | Answer | Decided by |
| --- | --- | --- |
| Where the fresh-eyes trial sits | First step of the tuning phase: spawn one fresh tester, verify findings, fix them with the tuning list in one PR (or close if clean) | User, 2026-12-11, on Pare's pick |
| What happens to trial findings | Verify, fix clear bugs automatically in the tuning PR, ask only on real trade-offs or reopened decisions | User, 2026-12-11, on Pare's pick |
| Which runs get trial-and-tuning by default | Any run with a runnable user-facing flow (look-first plus screens, CLI, or interactive flows launchable locally); listed under Decided for you for opt-out | User, 2026-12-11, on Pare's pick |
| Standalone skill | Yes: add a `trial` skill (`pare:trial` / `pare-trial`) sharing the same contract | User, 2026-12-11, on Pare's pick |
| How this reaches people | Hold on one branch (`pare/blind-review`) until tried on a real run, then merge to `main` and release 0.12.0 | User, 2026-12-11, on Pare's pick |
| Size | Medium: two reviewers (`code-truth`, `build-ready`) read the plan once | Pare |
| What the tester tests and receives | Running product cold, given only a `Trial brief` (launch steps, concrete user goal, and `brief.md`'s "Not doing" / "Turned down" list); no persona, no source code or diffs | Pare (confirmed in chat) |
| How the tester runs across harnesses | Fresh general-purpose subagent (`fork_context: false`) reading `shared/trial-contract.md`, not a file in `agents/` (keeps `agents/` read-only for OpenCode's installer) | Pare |
| Spending caps | Run once on the strongest model (`Pare reviewer model` or strongest available), at most 7 findings (blockers and majors only, with steps to reproduce), no re-run loop | Pare |
| When a harness cannot run it | Report "could not run" with why (no subagents, no browser/simulator/device) and carry on with the rest of tuning | Pare |

## Turned down

- **Separate stage before tuning.** Adds orchestration to `handing-on.md` and `run_state.py` and splits post-merge checking into two sessions.
- **Numbered phase with no PR.** Forces `status`, `handing-on`, and `run_state.py` to support a new non-PR phase state.
- **Mandatory yes/no stop on the trial report (or mid-build opt-in prompt).** Breaks Pare's two-stop discipline.
- **Report-only trial.** Forces an extra session to fix bugs that were just reproduced.
- **Look-first runs only.** Leaves regular multi-phase user-facing features with no end-to-end cold walkthrough.
- **Every medium and large run.** Creates "could not run" noise on migrations, libraries, and internal refactors.
- **Persona-based testing.** Produces subjective roleplay rather than reproducible defects.
- **Code/diff review by the blind agent.** Misses broken runtime flows and cross-phase UI/CLI seams.
- **Putting the tester in `agents/`.** OpenCode's installer locks every `agents/*.md` file to `bash: deny`.
- **Merging each phase straight to `main`.** Leaves testers installing from `main` with half-wired instructions between phases.

## Not doing

- Re-running the trial in a loop after fixes.
- Adding a new `run_state.py` phase state or changing `templates/page.html` / `templates/page.js`.
- Automated UI/browser drivers or harness-specific simulator wrappers inside Pare; the tester uses whatever tools the harness already has.
- Replacing per-phase "Done when" checks or look-first phase 1 reactions.

## How we will know it worked

- `shared/trial-contract.md` and `skills/trial/SKILL.md` exist, install cleanly via `adapters/opencode/install.py`, and pass `scripts/pack.py`, `python3 -m unittest discover -s tests`, and `claude plugin validate .` (where available).
- On a real user-facing feature run on `pare/blind-review`, Decide lists trial-and-tuning under "Decided for you", Plan writes `## Trial brief` and a final Tuning phase, and Tuning runs one fresh-eyes trial, verifies findings, fixes clear bugs (or closes cleanly), and closes the run without adding a stop.
- Running `pare:trial` standalone on a branch executes the same contract and returns at most 7 verified findings or a clear "could not run" reason.

## Outcome

2026-12-11. Added the cold trial contract (`shared/trial-contract.md`) and standalone `trial` skill (`skills/trial/SKILL.md`), broadened the final tuning phase to any run with a runnable user-facing flow (opted in under "decided for you" on the decision page with a `## Trial brief` in the plan), and wired Decide, Plan, Build, Start, house rules, docs, changelog (`0.12.0 (unreleased)`), and all three manifests (`0.12.0`). Built on `pare/blind-review` in curtgadget/pare#12 (phase 1, `9e57ee8`) and curtgadget/pare#13 (phase 2, `950db6d`), which closed this run.

Follow-up after first standalone live trial (2026-12-11, TheraBasics Vision Board Guide on iOS simulator): 6 of 6 cold findings reproduced with zero repo files read, confirming black-box isolation. Tightened `shared/trial-contract.md`, `skills/trial/SKILL.md`, `skills/check/SKILL.md`, and `docs/runs.md` to batch UI actions and cap exploration, stay on the session's provider when no reviewer model is set, pull exclusions from existing feature `brief.md`s, keep user-flagged items separate from the 7-finding cap, note local-dev flag triggers, and always end standalone `pare:trial` with a recommended next move.

Follow-up after two full `0.12.0` runs (2026-12-11–12):
- Antigravity (`therabasics/docs/pare/toolkit-layout-1156`, 4 phases, PRs #1217–#1221): full look-first run through `today.json`, `decisions.json`, `preview.json`, parallel Phases 2 & 3, and a Phase 4 cold trial (39 min, zero repo files read) that caught and fixed three real major bugs.
- ChatGPT / Codex (`futave-apps/docs/pare/social-overhaul`, 7 phases, PRs #1144–#1151): full run through maintained widgets and `run.json` (52 revisions). The Phase 7 cold tester hung for 30 min on an unavailable browser tool (`cua.getApp('Google Chrome')`), and `run_state.py validate` failed after `plan.md` was removed at closeout.
- Applied fixes: `skills/trial/SKILL.md` now has the caller start the app/server and name the working driver before spawning (and note unavailable secondary devices upfront), plus a ~5–10 min stall timeout that marks `could not run` without re-running or rounding up to a pass; `scripts/run_state.py validate` now passes on closed runs (`brief.md` has `## Outcome`) without `plan.md`, covered by unit tests in `tests/test_run_state.py`; updated `docs/runs.md`, `docs/harnesses.md`, and `docs/guide.md`.

Waiting outside the run: merge `pare/blind-review` to `main`, date `0.12.0` in `CHANGELOG.md`, and tag `v0.12.0` on the person's yes.
