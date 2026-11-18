---
name: preview
description: Pare stage 5 of 6. Shows the finished plan as one visual page before anything is built, with today and after side by side, the phases, what the reviewers found, and any judgment calls left, then waits for a go-ahead. Use inside a Pare run, or alone when the user wants to see what a plan.md will change before agreeing to build it.
---

# Preview: see the build before agreeing to it

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

In ChatGPT/Codex, also read `<Pare root>/shared/codex.md` for the run ledger,
PR/release states and authorized fresh-chat handoffs. Keep those details in
that adapter rather than recreating a workflow in each chat.

Agreeing to a build is the biggest commitment in a run. A plan file is
written for the builder, who needs every detail. The person deciding needs
something else: what will be different, in how many steps, and what is still
open. This stage gives them that as a picture, and asks once.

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
   - **today** and **after**: the same steps in the same order. The page pairs
     them row by row, so the two lists must line up. Reuse the Look stage's
     picture for today, with its problems. In after, mark each step `new`,
     `changed`, `moved`, `removed` or `same`. Use small visuals where the
     change is about how something looks. For work judged by looking, the
     first "after" step carries the picture of the direction the person
     chose, so what they agree to build is what they picked.
   - **phases**: one entry per phase of `plan.md`: its name, what people get
     from it, a rough size, and the top "Done when" checks. The page shows the
     first three and tucks the checks behind a click, because they are for
     the builder more than for the person deciding.
   - **wording**: the plan's "Wording" table, as it is. The page tucks it
     behind a click so the person can read the words before agreeing.
   - **save**: one line saying what saving the plan files means here, for
     example "Also commit the plan files on this branch, so a fresh build
     session can see them". The page shows it as a ticked box beside the
     go-ahead. Leave it out if the files are already saved where a fresh
     session will find them.
   - **check**: the verdict, what was fixed, what is not being done and why,
     and each "your call" item as a decision with your pick. If no fresh
     reviewer read the plan, set it to `null`; the page will say so.
   - **risks**: the plan's "Risks we accepted".

   Everything on the page comes from `plan.md`, `brief.md` and `check.md`. The
   page is a view of the plan, never a second source. If you find yourself
   writing something that is not in those files, fix the files first.

4. Build and show the page as `<Pare root>/shared/surfaces.md` describes. The
   built page is a throwaway; only `preview.json` stays in the run folder. In
   chat say one line: that the plan is ready to
   look at, and that nothing is built until they say so.

5. Stop and wait for the answer.

6. Without a page, give the same things in chat, briefly and in this order:
   the summary, the "Phases at a glance" table, the check's counts, then each
   "your call" item with your pick. Ask whether to go ahead.

7. Act on the answer.

   - **Go ahead**: apply the answers to any "your call" items in `plan.md`,
     and record them in the Decisions table of `brief.md`. If the go-ahead
     came as a chat reply and not from the page, take your pick for any
     "your call" item left unanswered, and say so. If the answer
     says "Save plan files: yes", that is the person's go-ahead to save them
     as the box described, so do it, following the project's rules. Save them
     on the branch phase 1 will build on, so they travel with its pull
     request; do not open a pull request for the plan files alone. If it
     says "no", or there was no box, say in one line that a fresh session
     started somewhere else may not see the plan. Give the phase 1 start
     prompt and end the run. Building starts in a fresh session, and a clear
     plan is what a cheaper model needs. If `Pare build model` is set, say
     that the build will use it, and start any build session on it. If it is
     not set, say which model a session started from here would run on, and
     that a cheaper one is fine, so the person can choose before the first
     phase and not after.

     In ChatGPT/Codex, update and validate the ledger against the approved
     plan. Offer the generated fresh-chat handoff action once. If the person
     has already explicitly requested a new chat, perform that authorized
     handoff now using `shared/codex.md`; do not stop at a copy-paste prompt.
     Preview approval itself is not authorization to create a chat.
   - **Change first**: read the note, change `plan.md`, and `brief.md` if a
     decision moved. If the change alters how a phase works, the check
     stage's one targeted re-check applies. Then rebuild the page and show it
     again.
