# Check: Fresh-eyes trial before tuning

Reviewers: `code-truth`, `build-ready`
Model: session model (`google/gemini-4-neon`, OpenCode; no `Pare models` or `Pare reviewer model` configured)
Verdict: Ready — all 6 findings fixed; targeted `build-ready` re-check of Phase 1 returned ready.

## Fixed

- **Inline trial brief and exclusions instead of passing `plan.md`/`brief.md` paths** (`build-ready`, blocker): `skills/trial/SKILL.md` now extracts `## Trial brief` and only `Turned down` / `Not doing` from `brief.md` inline so the cold tester never receives `plan.md` or full `brief.md` paths, and `## Trial brief` omits any `brief.md` link.
- **Invoke `pare:trial` / `pare-trial` by skill name in `skills/build/SKILL.md`** (`code-truth`, `build-ready`, blocker): OpenCode's `install.py` omits `skills/` from `BUNDLE`, so Phase 2 now follows `skills/start/SKILL.md:63-66` (invoke by skill name, fall back to `<Pare root>/skills/trial/SKILL.md` only when skill invocation is unavailable).
- **Require `${CLAUDE_PLUGIN_ROOT}` `<Pare root>` preamble in `skills/trial/SKILL.md` and test the rewrite** (`code-truth`, `build-ready`, blocker): Phase 1 now cites `skills/check/SKILL.md:8-11` and `adapters/opencode/install.py:26,89`, requires the preamble, and asserts path substitution in `test_trial_contract_and_skill_packaged_and_installed`.
- **Update `skills/build/SKILL.md` step 2 to read `## Trial brief` and the tuning list** (`code-truth`, major): Step 2 previously read only `"Phases at a glance"` and the phase's own section; Phase 2 now expands step 2 for tuning phases.
- **Specify standalone `pare:trial` behavior and no run-folder file** (`build-ready`, major): Phase 1 now states `skills/trial/SKILL.md` writes no run-folder file and, when standalone, reports verified findings (or `could not run`) in chat and stops without editing code.
- **Clarify temp outputs and make Phase 1's dry-run CLI-only** (`build-ready`, major): Changed the contract rule to "never modifies repository files" (allowing temp outputs) and made Phase 1's dry-run a CLI-only check running `scripts/build_page.py` on `examples/today.json` into a temp path.

## Your call

None.

## Not doing

None.
