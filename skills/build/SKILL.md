---
name: build
description: Pare stage 5 of 5. Builds one phase of a Pare plan.md in a fresh session, verifies it against that phase's "done when" list, and reports briefly. Use when the user says "build phase N of <path>/plan.md" or asks to build from a Pare plan.
---

# Build: one phase, one fresh session

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

Long sessions cost more than they appear to, because every turn re-reads
everything before it. A phase built in a fresh session that reads only the
brief and the plan costs a fraction of the same phase built at the end of a
long design conversation. It also proves the plan can stand on its own.

1. If this session already holds a long design conversation or an earlier
   phase, say so and suggest starting this phase fresh with its start prompt,
   in a new session or after clearing the context. Carry on here only if the
   person prefers that.

2. Read `<Pare root>/shared/rules.md`, `brief.md`, the "Phases at a
   glance" table and this phase's section of `plan.md`. Follow the project's
   own rules for branches, tests and deploys.

3. Build the phase and write the tests it names.

4. When the plan turns out to be wrong, for example a "Relies on" fact is
   false:

   - If the fix is obvious and stays inside this phase, make it, and add one
     line to the phase in `plan.md`: "Changed while building: <what>, because
     <why>".
   - If it changes what people get, another phase, or a decision in
     `brief.md`, stop and ask, with your pick.

5. Decide small questions yourself as they come up. Collect the rest and ask
   them together at the end of the phase, unless one blocks you.

6. Verify every "Done when" line for real: run it and look at it. Report each
   as passed, failed or could not check. Never round up.

7. Report in under 100 words: what works now, the "done when" results,
   anything you changed in the plan, and the next phase's start prompt. Then
   stop. The next phase starts fresh.
