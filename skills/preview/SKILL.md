---
name: preview
description: Pare stage 5 of 6. Shows the finished plan as one visual page before anything is built, with today and after side by side, the phases, what the reviewers found, and any judgment calls left, then waits for a go-ahead. Use inside a Pare run, or alone when the user wants to see what a plan.md will change before agreeing to build it.
---

# Preview: see the build before agreeing to it

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it. In ChatGPT or
Codex, read `<Pare root>/shared/codex.md` first.

The plan file is for the builder. The person deciding needs to see what will
be different, in how many steps, and what is still open. This stage shows
them that as a picture, and asks once.

1. Read `<Pare root>/shared/rules.md` if you have not this session. Read
   `plan.md`, `brief.md`, and `check.md` if there is one.

2. Look for the `Pare plan view` setting. The default is `page`. If it is
   `text`, or no page can be shown, skip to step 6.

3. Write `preview.json` in the run folder, following
   `<Pare root>/examples/preview.json`.

   - **summary**: what will be different once this is built, in one or two
     sentences a user of the product would understand.
   - **change**: the difference in a few words, such as "Setup goes from five
     screens to two."
   - **today** and **after**: the same steps in the same order, because the
     page pairs them row by row. Copy today from the look's record,
     `today.json`: each step's `label` and `note`, and as its `problem` the
     numbered problems on that step, joined ("1 · what; 3 · what"). In a
     run begun before 0.11.0, take them from `look.md`. In after, mark
     each step `new`, `changed`, `moved`, `removed` or `same`. Use small visuals where the change is about how
     something looks. For work judged by looking, the first "after" step
     carries the picture of the direction the person chose.
   - **phases**: one entry per phase of `plan.md`: its name, what people get
     from it, a rough size, the model the plan suggests for it (`model`,
     on every phase), and the top "Done when" checks. The page shows the
     first three. If "Shipping" holds release or merge for target evidence,
     include what clears the hold in the phase's visible `gets` text. When the
     plan has a `Finish:` line, use the same scope in the closing phase's
     existing `gets` text. Start with “Finish · {choice}”. Include scope, what
     is left out, tester model and total allowance when applicable, or say
     there is no tester or walkthrough on the shorter routes. Keep this
     description visible alongside required checks and deployment conditions.
   - **wording**: the plan's "Wording" table, as it is.
   - **save**: one line saying what saving the plan files means here, for
     example "Also commit the plan files on this branch, so a fresh build
     session can see them". The page shows it as a ticked box beside the
     go-ahead. Leave it out if the files are already saved where a fresh
     session will find them.
   - **check**: the verdict, what was fixed, what is not being done and why,
     and each "your call" item as a decision with your pick. If no fresh
     reviewer read the plan, set it to `null`; the page will say so.
   - **risks**: the plan's "Risks we accepted".

   The page is a view of `plan.md`, `brief.md` and `check.md`, never a second
   source. If you find yourself writing something that is not in those
   files, fix the files first.

4. Build and show the page as `<Pare root>/shared/surfaces.md` describes. In
   chat say one line: that the plan is ready to look at, and that nothing is
   built until they say so.

5. Stop and wait for the answer.

6. Without a page, give the same things in chat, briefly and in this order:
   the summary, the "Phases at a glance" table with the same finish description
   and deployment holds, the check's counts, then each "your call" item with
   your pick. Ask whether to go ahead. A saved finish answer does not approve
   the plan on either surface.

7. Act on the answer.

   - **Go ahead**: apply the answers to any "your call" items in `plan.md`,
     and record them in the Decisions table of `brief.md`. If the go-ahead
     came as a chat reply and not from the page, take your pick for any
     "your call" item left unanswered, and say so. If a note changed a
     phase's suggested model, change it in `plan.md`. The page has shown the
     suggestions, so do not ask about models again.

     "Save plan files: yes" is the person's go-ahead to save them as the box
     described, following the project's rules. Save them on the branch
     phase 1 will build on, so they travel with its pull request and not
     one of their own. On "no", or with no box, say in one line that a
     fresh session started somewhere else may not see the plan.

     The design ends here: building starts in a fresh session, on the model
     the plan suggests for phase 1, or on the `Pare build model` if the
     project sets one.

     **"Go ahead and build" is the person's go-ahead to start building**—do
     not stop for a second yes when your harness can open a real or watchable
     session (Claude desktop, ChatGPT/Codex with `create_thread`,
     Antigravity). After saving the plan files (if ticked), immediately start
     phase 1—and any other phase with `Depends on: none` marked `Alongside`—in
     fresh sessions, and report in one line what started. A session started
     from here may be cut from the main branch whatever branch you name, so
     its brief names the branch that holds the plan files and says to bring it
     in if `plan.md` is not there. Never start a phase twice.

     In a terminal harness (or anywhere your harness cannot open a visible
     session—only a hidden background helper that the person cannot open or
     talk to), do **not** silently spawn a background helper: hand over the
     phase 1 start prompt to paste into a fresh session, and offer a helper
     only as an explicit option (calling it a helper, never a session).

     This session is the home for the phases it starts. When one reports
     back, hand on as `<Pare root>/shared/handing-on.md` describes. Read it
     now. A phase the person starts themselves, by pasting the start
     prompt, does not report here: say that that session hands on next,
     and promise nothing from this one.

   - **Change first**: read the note, change `plan.md`, and `brief.md` if a
     decision moved. For a finish change, update the closing instructions and
     `Finish:` line, record the scoped decision and refresh the plan hash
     deliberately before generating another handoff. Keep required proof,
     monitoring and warnings. For an active run follow `shared/handing-on.md`.
     If the change alters how a phase works, the check stage's one targeted
     re-check applies. Then rebuild the page and show it
     again. A note that only changes which models phases run on is not a
     reason for a second round: change them in `plan.md`, say so in one
     line, and treat it as a go-ahead.
