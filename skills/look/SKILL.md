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
     reference art, the brand's own material. If there is nothing, say so
     under the picture. Decide will need it.

   As you go, write `reading-list.md` in the run folder: each file worth
   reading, including anything found for a look, and one line on why. Later
   stages and the reviewers work from this list, which keeps them cheap.

   When the work relies on data the product already records ("the evening
   check-in already asks for energy"), find the screen or step that records
   it and trace when it is shown: feature flags, settings, permissions or
   connected devices, plan or entitlement, branches that skip it (a backdated
   entry, an early exit). State who actually produces the data and, if the
   project's numbers show it, roughly how many people that is. "The check-in asks it, but only after Health
   sleep sync, which most people have off" is a problem to mark, not a
   detail.

3. Draw one picture of today. Show the steps or parts in order, each a small
   box with a few words, or the real screenshot. Mark every problem you found
   on the step where it happens, and number the marks.

4. Show the picture (see `<Pare root>/shared/surfaces.md`). Then save the
   record as `look.md` in the run folder: the steps in order and the numbered
   problems, in words. Write `look.html` only when a file is how the person
   sees the picture, not as a second copy of one already shown in the chat.

5. Under it, write at most five lines: the numbered problems, worst first,
   each with its evidence (a file and line, a number, a screen). Separate what
   you checked from what you suspect, and mark suspicions "not checked".

6. Do not propose solutions here and do not ask anything. Go on to Decide.

If you feel the pull to explore the whole codebase, stop. The goal is a
picture the person can verify in a minute, not a survey.
