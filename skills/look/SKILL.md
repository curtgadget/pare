---
name: look
description: Pare stage 1 of 6. Looks at how the thing works today (screens, flow, code, numbers) and shows it as one picture with the problems marked on it. Use inside a Pare run, or alone when the user wants to see or map how something currently works before changing it.
---

# Look: see it before discussing it

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it.

Before any proposal, show the thing as it is today, so the conversation
starts from something both of you can point at.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. Gather narrowly. Use the cheapest source that shows the real thing:

   - **A flow people use**: walk it and capture the screens, with a simulator,
     a browser or screenshots the project already has. If you cannot run it,
     read the screen files and draw the flow from them.
   - **A system or data change**: the handful of files on the path, drawn as
     boxes and arrows.
   - **"Is this working?"**: the numbers the project already collects.
   - **A look**: what there is to build to. A mock-up, a design file,
     reference art, the brand's own material.

   In `reading-list.md`, list useful files and visual references with
   one line on why. For each runnable product in scope, check its package
   and the repository root for setup docs (including `VERIFY.md`), scripts
   and `verify` or `run-<name>` skills in `.claude/skills` or `.agents/skills`.
   List one authoritative tracked source per product by repo-relative
   path. Prefer a matching package guide over generic root instructions.
   Flag ignored or local-only guides without copying private content.

   When the work relies on data the product already records ("the evening
   check-in already asks for energy"), find the screen or step that records
   it and trace when it is shown: feature flags, settings, permissions or
   connected devices, plan or entitlement, branches that skip it (a backdated
   entry, an early exit). State who actually produces the data and, if the
   project's numbers show it, roughly how many people that is. "The check-in asks it, but only after Health
   sleep sync, which most people have off" is a problem to mark, not a
   detail.

3. Write the record of today as `today.json` in the run folder, following
   `<Pare root>/examples/today.json`. The page draws the picture from it, so
   the record is the picture.

   - **title**: what this is a picture of.
   - **steps**: the steps or parts in order, each `{id, label, note}` with a
     few words in the label. At most 8: group them if there are more.
   - **problems**: every problem you found, worst first, numbered 1, 2, 3.
     Each names the `step` where it happens, says `what` is wrong and gives
     its `evidence` (a file and line, a number, a screen), about 25 words
     for both together. `checked` is true only for what you saw yourself;
     a suspicion is `false`, and the page marks it "Not checked." At most 7:
     keep the worst.
   - **picture**: `"A"`, only when a row of steps cannot carry the subject,
     such as a flow with branches or loops, or a screen whose layout is the
     problem. Then also make that drawing or those screenshots, with the
     letter A drawn in a corner. Leave it out otherwise.

   If you found no look to build to, that is a problem in the record: Decide
   will need it.

4. Build the record as a today page and show it as soon as it is ready (see
   `<Pare root>/shared/surfaces.md`). If it has a picture A, send that first
   and the page under it. In chat say one line: "Here is how it works today,
   with the problems numbered worst first. The decision page will open with
   it." Say it before Decide starts, even when Decide follows in the same
   turn: it is what the person reads while the page is made, and with no
   line a picture opened in a browser arrives unexplained. The builder refuses a problem with no `what` or no `evidence`: fix
   the record, not the page.

5. Do not propose solutions here and do not ask anything. Go on to Decide.

If you feel the pull to explore the whole codebase, stop. The goal is a
picture the person can verify in a minute, not a survey.
