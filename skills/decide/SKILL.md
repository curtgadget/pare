---
name: decide
description: Pare stage 2 of 6. Turns the open questions into one interactive decision page with a recommended answer already selected for each, collects all the answers in one go, and records them in brief.md. Use inside a Pare run, or alone whenever several decisions need the user's answer at once.
---

# Decide: one page, your picks marked

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

Asked one at a time with no recommendation, people click the first option.
Asked on one page with your pick selected and a reason beside it, they read
the reasons and change the ones they disagree with. The second way is faster
and gets better answers.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. Work out the direction you would take, from the picture and the person's
   goal. Then try to break it before showing it: what is the strongest reason
   not to do this, what smaller version gets most of the value, what already
   exists that does the job. Keep what survives.

3. Sort every open choice into two piles.

   - **Decided for you**: one sensible answer, or cheap to change later. You
     decide. One line each: what, and why.
   - **Their call**: a reasonable person could go either way, and being wrong
     costs something.

   If "their call" is over budget, the direction is not settled enough.
   Decide more yourself, or split the work in two.

   Two things have a fixed place:

   - **The size of the job** is always the first "decided for you" item:
     the size, why, and what follows from it ("Large: three reviewers will
     read the plan once"). Inside a Pare run, Start has chosen it.
   - **How the work reaches the people who use it** is always their call when
     there is more than one route: a release that is being held, an update
     channel, a switch. It looks like a detail, and it reorders the build.

4. Write each "their call" decision.

   - The question, in words a non-specialist would use, about what people will
     see or what it will cost. Ask about internals only when the internals are
     the cost.
   - Two or three options. Each has a label of a few words and one line saying
     what it means, including its price.
   - Your pick and a one-line reason.
   - `previously`, if this reopens something already decided.
   - A small visual per option when the choice is about how something looks or
     flows: a before and after, a tiny mock-up, a three-box flow.

   Before an option goes on the page, check the fact it rests on, in the code
   or the running product. An option that cannot be built as described wastes
   the person's decision and comes back later as a correction. If you cannot
   check it, write "not checked" on that option.

   If two decisions depend on each other, say so in the second one's context
   ("this depends on your answer to the one above"), or merge them. Otherwise
   the person finds the clash for you.

5. Build the page. Write `decisions.json` in the run folder, following
   `<Pare root>/examples/decisions.json`, then build and show it as
   `<Pare root>/shared/surfaces.md` describes. In chat say only how
   many decisions there are, that your picks are already selected, and that
   they need to change only what they disagree with.

6. Stop and wait for the answers.

7. Apply the answers. Read every note. If the person replies in chat without
   using the page ("all your picks", "go ahead"), take your pick for anything
   they did not answer, and say which picks you took. Anything under "Reopen"
   becomes an ordinary question in chat, with your pick. If a note changes the direction,
   say what changed in a sentence. Do not issue a second full page for it.

8. Write `brief.md`, within budget:

   ```
   # <name>

   ## What and why
   Three to five sentences.

   ## Decisions
   | Decision | Answer | Decided by |

   ## Turned down
   Each option not taken and one line on why. Later stages and reviewers
   read this so they do not propose it again.

   ## Not doing
   What is out of scope.

   ## How we will know it worked
   ```

A later round, for example after the check, uses `decisions-2.json` and adds
its rows to the same `brief.md`.
