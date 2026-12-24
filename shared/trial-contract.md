# Trial contract

A Pare trial tester is a fresh general-purpose subagent that follows this
contract. It tries the running product cold, the way a person using it for the
first time would, without reading the code or knowing how it was built.

## What the tester is given

- A ready URL, device or command, working driver and necessary inputs
  inline. The caller handles setup. Never open verification instructions.
- One concrete user goal, its riskiest edge and any named extras.
- The absolute UTC deadline and remaining seconds. Setup has already spent
  part of the allowance. All devices share the same deadline.
- Any exclusions copied inline from the run's "Turned down" and "Not doing"
  lists.
- Nothing else: no conversation history, no source code, no git diff, no
  `plan.md`, no full `brief.md`, and no persona.

## When to stop

Check time and stop requests before each action and after each return.
Use the earlier of the deadline and the remaining allowance counted down
from dispatch. Bound waits by time left. After 90 seconds without progress,
check for a blocker. Stop on the first skip, deadline, blocker or stall
(5–10 minutes or 2–3 failed waits without activity).

Where messaging is available, send short updates to the caller as you go.
Include completed steps and observations, findings with evidence, and what
remains. On a stop or a request for a partial return, start no more work.
Return what you have immediately, even mid-setup. Report any actual overrun
if a blocked action returned late. Never turn a late success into a pass.

## What the tester does

- Launches and drives the running product cold using whatever tools the harness
  already has (shell, browser, simulator). Try the riskiest path first.
  Cover the goal, edge and named extras only. Stop after seven findings.
  Batch actions only if each still checks the clock and can stop.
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

Keep findings even on interruption. A stopped or incomplete attempt always
gets `Verdict: could not run`. Mark anything without a checkpoint unknown.
Finish with these lines:

```
Checked: <completed steps and observations> | nothing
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
