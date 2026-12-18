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

2. Work out the direction you would take, from the look's record of today
   (`today.json` in the run folder) and the person's goal. Then try to
   break it before showing it: what is the strongest reason not to do
   this, what smaller version gets most of the value, what already exists
   that does the job. Keep what survives.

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

   In a Pare run, include one ordinary decision with `id: finish` and the
   question “How should this run finish?” Keep it within the twelve decisions,
   after the first-look choice when there is one. The example at
   `<Pare root>/examples/finish.json` uses these three options.

   - `focused` · **Focused walkthrough and fixes.** Try one task and its
     riskiest edge, then fix verified issues and known problems. Show the
     total allowance, including setup and all devices, and what it leaves out.
   - `fixes` · **Known fixes only.** Work through the list we have and skip the
     walkthrough. State the known scope and that fixes and required checks
     still take time.
   - `checks` · **Finish after phase checks.** Keep required checks and leave
     optional polish for later. Name what will be deferred.

   Recommend `focused` for visual work or a runnable user-facing flow, and
   `checks` for internal work. Keep “Something else” and notes available. In
   the focused option, invite the person to name extra devices or screens in
   the note. They share the same allowance (default five minutes for browser
   or CLI, twenty for simulator). A later change uses the same choice and
   goes through the existing change route.

   When there is no page, present the same IDs, choices, costs and pick in
   chat, with the copyable answer `finish = <id>` and a note for extras. Use
   the existing file fallback when it is available. The first-look choice
   here still requires approval of the first built screen at the usual gate.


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

5. Account for every problem in the record. Each numbered problem is dealt
   with in one of three places: a decision that chooses how to deal with it,
   a "decided for you" item that already does, or "not in this run" with one
   line on why. Give each decision and decided item that deals with problems
   `"answers": [n, ...]`, and list the rest at the top level as
   `"notInRun": [{"problem": n, "why": "..."}]`. A problem dropped without a
   word is a problem the person never hears about again, so the page builder
   refuses a page that leaves one out.

6. Build the page. Write `decisions.json` in the run folder, following
   `<Pare root>/examples/decisions.json`, with `"today": "today.json"`, so
   the page opens with the picture of today. Then build and show it as
   `<Pare root>/shared/surfaces.md` describes. If the record has a picture
   A, send it again just before the page, in the one call that also sends
   any option pictures, which then start at B. In chat say only: "The
   decision page is just above: <N> decisions, my picks selected. The worst
   problem it starts from: <problem 1>." Where the page opens in a browser
   instead, say "open in your browser" for "just above", with its path and
   what its button does, and nothing more.

   In a run begun before 0.11.0 the look left `look.md` and no
   `today.json`. Leave `today`, `answers` and `notInRun` out; the page
   builds without them.

7. Stop and wait for the answers.

8. Apply the answers. Read the `Today note:` line first, if there is one:
   it says the picture is wrong. Correct `today.json`, and the `answers` and
   `notInRun` it moves. Then ask again, in chat with your pick, only the
   decisions the correction touches, and say in a line which those are. Do
   not issue a second page for it.

   Then read every other note. If the person replies in chat without
   using the page ("all your picks", "go ahead"), take your pick for anything
   they did not answer, and say which picks you took. Anything under "Reopen"
   becomes an ordinary question in chat, with your pick. If a note changes
   the direction, say what changed in a sentence. Do not issue a second full
   page for it.

   An actual reply or submitted answer is needed. A selected recommendation,
   restored widget state or saved decision file carries no approval. Apply a
   reply accepting the picks to the current page's recommendations. For
   “Something else”, settle the requested scope before planning.

9. Write `brief.md`, within budget. Record the submitted finish ID and label,
   who chose it and the agreed scope, including any named extras. Keep required
   checks, known blockers, first-look approval and deployment conditions on
   every route.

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
