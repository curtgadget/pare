# Reading list: launch

Files worth reading for this run, and why. Later stages and reviewers work
from this list.

## What a stranger reads first

- `README.md`: the first page. Install commands (they name
  `curtgadget/pare`, which only resolves once the repository is public), the
  headline comparison (line 53), "Contributing" (line 174).
- `docs/harnesses.md`: lines 22 to 48, "What has been tested". Dated
  2026-11-14 and out of step with the guide's status.
- `docs/guide.md`: lines 197 to 214 ("Working on Pare") and 244 on
  ("Status": version, what is proven where).
- `docs/runs.md`: the run history and the table of rules with the failure
  behind each. New rules from this run land here.

## The rules the newest runs strained

- `shared/handing-on.md`: how the session where the plan was agreed starts
  each next phase. Speaks of phases only, not recipe batches, and leaves the
  merge offer out when a phase waits on someone's yes.
- `skills/build/SKILL.md`: steps 8 to 10, the stop for the person's look and
  the report. The look is answered in the phase's session; the next phase
  starts from another.
- `skills/preview/SKILL.md`: lines 80 to 95, the first offer and "this
  session is now the run's home".
- `skills/plan/SKILL.md`: line 26 (things that must be tried on a real
  device), lines 100 to 106 (recipes), and the "Shipping" line.
- `skills/status/SKILL.md`: how a run's standing is looked up live.
- `shared/rules.md`: house rules and budgets.

## What ships

- `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`:
  the version (0.9.10) lives in all three.
- `.claude-plugin/marketplace.json`: what `claude plugin marketplace add`
  reads.
- `.github/workflows/compatibility.yml`: the checks that run on every push.
- `.gitignore`: `.claude/` and `.impeccable/` are kept out.

## Evidence outside the repository

- The transcripts of the four runs since 0.9.10, under
  `~/.claude/projects/`. They are private: nothing public names their
  product, features or people. `look.md` numbers them 1 to 4 and holds the
  figures taken from them.
