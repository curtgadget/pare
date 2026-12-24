---
name: trial
description: Runs one fresh-eyes trial of the running product cold, with no code context, before tuning or on its own.
---

# Trial: fresh eyes on the running product

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it.

The builder who wired each phase knows every corner of the code and steps
around rough edges without noticing. One cold run through the live product,
with no code context and no memory of the build, catches broken seams before
the work ships.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. If the person says “skip the walkthrough” before setup, report
   “Walkthrough skipped.” List what was left out and stop without starting a
   clock or tester. Required checks and known fixes still stand.

   Otherwise start one clock before any optional setup, including gathering
   inputs. Use the person's override in minutes or the primary task's default
   (browser or CLI 5 minutes, simulator 20 minutes). Record the start and an
   absolute UTC deadline. Time left is the deadline minus now. Never reset it
   for the tester, a retry or another device. Only the person can extend it.

   **From now through the final return**, check for a skip and check time before
   each action and after each return. Bound every wait by time left, including
   setup and cancellation. Follow step 5 immediately on a stop, even in setup.

3. Check driver access first. Confirm the harness can spawn a fresh subagent
   and has the browser, simulator or CLI and credentials the goal needs.
   If a required driver or fresh tester is missing, stop as incomplete with
   the reason. Identify unavailable extras up front so nobody retries them.

   Gather one goal, its riskiest edge, named extras and exclusions. Try the
   riskiest path first.

   - In tuning, read `## Trial brief` in `plan.md`. Resolve the named
     product's Verify entry yourself or use inline launch steps. Before
     launch, check relevant merged phase PRs for proven setup corrections.
   - Standalone, use the prompt, including exclusions, and the matching
     project setup guide if available. Leave it unchanged.
     Ask only for a missing goal or launch method.
   - Copy `Turned down` and `Not doing` from the run's `brief.md` inline
     as exclusions. For standalone use only a recent, matching brief if present.

   Respect project permissions. Start any server or device yourself.
   Confirm readiness and a working driver within the same deadline or
   stop as incomplete. Avoid cold starts per tap. Include unavailable
   extras under “Left out · {scope}”.

4. Pick the first available tester model in this order:

   1. `Pare trial model`
   2. `Pare reviewer model`
   3. The strongest from `Pare models` or a single-family harness
   4. This session's model (also when providers have no clear order)

   Check availability before dispatch. Name the model in the call if supported.
   Leave plan reviewers and effort unchanged. Report the actual selection and
   any fallback: “{requested} is unavailable. The tester used {actual}.”
   If the host forces inheritance or hides the model, say so. Never guess.

   Tell the person before dispatch:

   > {model} · {minutes} min total, including setup and all devices
   > Say “skip the walkthrough” to stop. Required checks still run.

   Spawn one fresh general-purpose subagent with driver tools, never a
   read-only reviewer. Turn off conversation inheritance (in Codex,
   `fork_context: false` or `fork_turns: "none"`). Give it only:

   - The full path to `<Pare root>/shared/trial-contract.md` with instructions
     to read and follow it first.
   - The live URL, booted device or working command and driver inline,
     necessary non-secret inputs, goal, edge, named extras and exclusions.
     Prepare any input files outside the checkout. No setup file,
     credentials, hints, plan, source, diffs or history.
   - The absolute UTC deadline and remaining seconds at dispatch, inline.
     Ask for short coverage and finding updates as it goes where supported.

5. Watch setup and the attempt. After 90 seconds without progress, check for
   a blocker such as a permission prompt. Stop at the first skip, deadline,
   confirmed blocker or stall (5–10 minutes or 2–3 failed waits without
   activity). A progress update never extends the deadline.

   - Stop dispatching. If time remains, request a partial return with no
     more testing. Interrupt safely when supported. Never wait past the
     deadline. If cancellation is pending, say “Stop requested. Waiting for
     the current action to return.” If a host blocks past the deadline, report
     the actual overrun on return. Discard any late pass.
   - Every stop after starting, including setup failure, means
     `Verdict: could not run`. Report “Walkthrough incomplete · {reason}.
     Checked {covered}. Still untested · {remaining}.” Keep completed
     observations and all findings received. Mark work without a checkpoint
     unknown. Never infer a clean result from silence.
   - Run once. No second tester, substitute walkthrough or restart.

6. Verify findings separately, even after a stop. Fixes and mandatory checks
   are outside the walkthrough clock.

   - For `Verdict: could not run`, check the stated blocker where possible
     without resuming the walkthrough. Keep the cold verdict unchanged.
     Never substitute a code inspection for observed behavior.
   - For every reported finding, reproduce it yourself against the running
     product before accepting it. Testers can misread output or stumble on
     something outside scope. Note when a reproduced issue depends on local
     development flags or missing keys rather than production defaults, so fix
     priority is clear.
   - Drop false alarms, duplicates, and anything excluded by `Turned down` or
     `Not doing`.
   - Keep anything the person flagged outside the trial in a separate short
     "Also flagged by you" note rather than blending it into the tester's
     numbered findings or 7-finding cap.

7. Write no file in the run folder. A trial leaves no saved report behind.

8. Report coverage, omissions, verdict and verified findings together:

   - Inside a tuning phase: pass these to tuning so verified bugs are fixed
     alongside the tuning list, even if the walkthrough was incomplete.
   - Standalone: report the verdict and each verified finding (at most 7, worst
     first, with steps to reproduce and observed evidence) in chat without
     editing code. When issues are found, recommend one next move. Offer to
     fix clear-cut bugs. For product or UX choices, suggest `pare:start`
     or `pare:decide` with those findings as a starting point.
