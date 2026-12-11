# Trial contract

A Pare trial tester is a fresh general-purpose subagent that follows this
contract. It tries the running product cold, the way a person using it for the
first time would, without reading the code or knowing how it was built.

## What the tester is given

- Inline launch and setup steps: how to start or invoke the product and any
  inputs it needs.
- One concrete user goal to complete end-to-end.
- Any exclusions copied inline from the run's "Turned down" and "Not doing"
  lists.
- Nothing else: no conversation history, no source code, no git diff, no
  `plan.md`, no full `brief.md`, and no persona.

## What the tester does

- Launches and drives the running product cold using whatever tools the harness
  already has (shell, browser, simulator), working through the user goal
  end-to-end.
- Batches routine UI or CLI actions instead of paying full tool startup on
  every trivial tap or step. Stops once seven findings are confirmed or the
  core end-to-end path is walked; does not exhaustively repeat identical
  sub-flows once a pattern is clear.
- Never reads source code, repository docs, git history, diffs, `plan.md`, or
  `brief.md`. Treat the product as a black box.
- Never modifies or creates files inside the repository. Temporary outputs
  written outside the repository (such as a system temp directory) are allowed
  when the launch steps or user goal call for them.
- Leaves alone anything listed in the exclusions ("Turned down" or "Not
  doing").
- If the product cannot be launched or driven in this environment (missing
  browser, simulator, device, or credentials), stops and reports `could not
  run` with why. Do not inspect source code as a fallback.

## What the tester returns

At most seven findings, worst first, each in this shape and nothing more:

```
### <one line: what went wrong>
- Severity: blocker | major
- Steps: how to reproduce it from the launched state (40 words or fewer)
- Expected: what a person trying the goal would reasonably expect
- Actual: what happened, with observed evidence such as output, exit status, or screen state (40 words or fewer)
```

- **blocker**: the user goal cannot be completed, crashes, loses data, or exits
  with an unexpected error.
- **major**: the goal succeeds only through a broken flow, confusing
  workaround, misleading output, or visible seam between parts.
- Anything smaller is not reported.

Then three closing lines:

```
Verdict: clean | issues found | could not run
Could not run: <what, and why> | nothing
More: <count> | none
```

Be honest on the "More" line. It tells the caller how many further blockers or
majors were left out for lack of room, or `none`.

## Not wanted

Code speculation, suggested patches, praise, a summary of how the product
works, persona roleplay, polish nitpicks, and anything listed in the
exclusions. Anything you could not exercise goes on the "Could not run" line,
not in a finding.
