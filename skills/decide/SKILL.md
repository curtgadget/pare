---
name: decide
description: Pare stage 2 of 6. Turns the open questions into one interactive decision page with a recommended answer already selected for each, collects all the answers in one go, and records them in brief.md. Use inside a Pare run, or alone whenever several decisions need the user's answer at once.
---

# Decide: one page, your picks marked

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it.

Asked on one page, with your pick selected and a reason beside it, people
read the reasons and change only the answers they disagree with.

1. Read `<Pare root>/shared/rules.md` if you have not this session.

2. Work out the direction you would take, from the picture and the person's
   goal. Then try to break it before showing it: what is the strongest reason
   not to do this, what smaller version gets most of the value, what already
   exists that does the job. Keep what survives.

3. Sort every open choice into "decided for you" and "their call", as the
   house rules draw the line. Give each decided item one line: what, and
   why. If "their call" is over budget, the direction is not settled enough.
   Decide more yourself, or split the work in two.

   Two things have a fixed place:

   - **The size of the job** is always the first "decided for you" item:
     the size, why, and what follows from it ("Large: three reviewers will
     read the plan once"). Inside a Pare run, Start has chosen it.
   - **The look**, when the work is judged by looking, is always the first
     "their call" decision, marked `"look": true` in `decisions.json`. Its
     options are two or three directions, each a picture of the first screen
     made from the person's real content: their photo, their headline, their
     product. Build each as a rough page and capture it, or draw it, and
     embed it in the option's `visual`, or where the page cannot carry
     images, show it above the page as `shared/surfaces.md` describes.
     Recommend one and say why. A
     direction you cannot picture is not offered. The page carries its
     pictures inside itself, so keep each one small: drawn as SVG, or an
     image about 800 pixels wide. `<Pare root>/examples/look.json` shows the
     shape, and the page builder refuses a look decision with a missing
     picture.

     A sketch can choose a layout, not a finish. When the look depends on
     artwork, such as painting, illustration, photography or motion, use
     real mock-ups: the ones Look found, or ones the person makes now. If
     there are none, stop before building the page and ask for them. Say
     what you need (the first screen in each direction, at the quality of
     the finished thing), name any tool this session has that could make
     them, and wait. This is not an extra stop: it is the decision page
     waiting for its pictures. Save the ones they choose from in the run
     folder's `mockups/`, since the plan names the picture each phase builds
     to.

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
   the person's decision. If you cannot check it, write "not checked" on that
   option.

   Order the decisions by how much each shapes the result, the biggest
   first. A question at the bottom of a long page is answered on trust.

   If two decisions depend on each other, say so in the second one's context
   ("this depends on your answer to the one above"), or merge them.

5. Build the page. Write `decisions.json` in the run folder, following
   `<Pare root>/examples/decisions.json`, then build and show it as
   `<Pare root>/shared/surfaces.md` describes. In chat say only how many
   decisions there are, that your picks are already selected, and that they
   need to change only what they disagree with.

6. Stop and wait for the answers.

7. Apply the answers. Read every note. If the person replies in chat without
   using the page ("all your picks", "go ahead"), take your pick for anything
   they did not answer, and say which picks you took. Anything under "Reopen"
   becomes an ordinary question in chat, with your pick. If a note changes
   the direction, say what changed in a sentence. Do not issue a second full
   page for it.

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
