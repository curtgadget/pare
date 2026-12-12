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

2. Gather the inline trial inputs: launch/setup steps, one concrete user goal,
   and exclusions.

   - Inside a Pare run (called from tuning): read `## Trial brief` in `plan.md`
     for the launch/setup steps and user goal, and copy the items under
     `Turned down` and `Not doing` from `brief.md` inline as exclusions.
   - Standalone: build the launch/setup steps, user goal, and any exclusions
     from the person's prompt. If the repository already has a recent
     `brief.md` for that feature in the Pare folder, copy its `Turned down` and
     `Not doing` items inline as exclusions so intentional trade-offs are not
     reported as bugs. Ask only if the goal or how to launch the product is
     missing and cannot be seen from the prompt.

   Start the app or local dev server yourself before spawning the tester (when
   the product needs one) and confirm which browser, simulator, or CLI driver
   works in this session. Pass the live URL, booted device, and working command
   in the launch steps so the tester does not stall guessing how to open a
   browser or start the server. When writing interaction steps for a simulator
   or browser, prefer fast interaction tools or batched step examples over
   single-tap cold-start CLI commands (such as one-action Maestro runs per
   tap). If a secondary device, viewport, or posture cannot be driven here
   (such as a folded simulator posture), note that upfront in the launch steps
   so the tester records it under `Could not run` instead of retrying.

   Pass all three inline in the tester's prompt. Never pass paths to `plan.md`,
   `brief.md`, source files, or git diffs.

3. Check whether a cold trial can run in this environment.

   - If the harness cannot spawn subagents, report `Verdict: could not run`
     with why (no subagent support) and stop. Trying the product yourself in
     this context is not a fresh-eyes trial.
   - If the launch steps clearly require a runtime unavailable here (such as a
     physical device, missing credentials, or a browser/simulator the harness
     lacks), report `Verdict: could not run` with why and stop.

4. Spawn one fresh general-purpose subagent. Do not use any of the read-only
   reviewers under `agents/` (`pare:code-truth`, `pare:build-ready`,
   `pare:smaller`), because the tester needs shell or browser tools to launch
   and drive the running product.

   Give it only:

   - the full path to `<Pare root>/shared/trial-contract.md`, telling it to
     read and follow that contract before doing anything else
   - the inline launch/setup steps, concrete user goal, and exclusions from
     step 2

   Give it nothing from this conversation: no summary of what was built, no
   persona, and no hint of what you expect it to find. If the subagent tool has
   a setting for inheriting the conversation, turn it off (in Codex,
   `fork_context: false` or `fork_turns: "none"`).

   Name the model in the call: `Pare reviewer model` if set, otherwise the
   strongest model from `Pare models` or a single-family harness. In a
   multi-provider harness where neither `Pare reviewer model` nor `Pare models`
   is set, stay on this session's provider and model rather than guessing a
   model from another provider. If the harness does not let you pick a model,
   note that in your report.

   When launching a live UI or simulator trial that may take several minutes,
   say so in one line so the wait does not look hung. If the tester makes no
   progress or hangs on a browser or permission prompt for several minutes
   (roughly 5–10 minutes or 2–3 failed waits with no activity), interrupt it
   rather than polling indefinitely and record `Verdict: could not run` with
   why. Never re-run a timed-out trial, and never count an interrupted trial or
   your own verification as a cold trial pass.

   Run the trial once. Never re-run it in a loop.

5. When the tester returns, verify before you believe.

   - If it returned `Verdict: could not run`, check whether the stated blocker
     is real; do not invent findings or inspect code as a substitute.
   - For every reported finding, reproduce it yourself against the running
     product before accepting it. Testers can misread output or stumble on
     something outside scope. Note when a reproduced issue depends on local
     development flags or missing keys rather than production defaults, so fix
     priority is clear.
   - Drop false alarms, duplicates, and anything excluded by `Turned down` or
     `Not doing`. Follow up any item on the `Could not run` line yourself if
     this environment can actually run it.
   - Keep anything the person flagged outside the trial in a separate short
     "Also flagged by you" note rather than blending it into the tester's
     numbered findings or 7-finding cap.

6. Write no file in the run folder. A trial leaves no saved report behind.

7. Report the verified result:

   - Inside a tuning phase: hand the verified blockers and majors (or the plain
     `could not run` reason) directly to tuning so clear bugs are fixed
     alongside the tuning list.
   - Standalone: report the verdict and each verified finding (at most 7, worst
     first, with steps to reproduce and observed evidence)—or the plain
     `could not run` reason—in chat without editing code. When issues are
     found, end with one recommended next move: offer to fix them directly if
     all are clear-cut bugs, or recommend starting `pare:start` (or
     `pare:decide`) seeded from any findings that involve product or UX
     choices, splitting out mechanical bug fixes if cleaner.
