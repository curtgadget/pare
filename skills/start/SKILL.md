---
name: start
description: Start a Pare run, a short design-before-build process. See the thing, decide on one page, plan short, check once with fresh eyes, preview the result, build in phases. Use when the user wants to design, plan, brainstorm, evaluate or rethink a feature or flow that is bigger than one sitting, or asks for Pare by name. Not for bug fixes or small changes.
---

# Pare: start a run

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it. In ChatGPT or
Codex, read `<Pare root>/shared/codex.md` first.

Pare takes a piece of work from idea to a build plan while spending as little
of the person's attention as it can. Its six stages run in this order: Look,
Decide, Plan, Check, Preview, Build. Each is its own skill (`pare:look`,
`pare:decide`, `pare:plan`, `pare:check`, `pare:preview`, `pare:build`), so
any one can be used alone, skipped or replaced.
`pare:status` and `pare:trial` are not stages. `pare:status` shows where a
run stands, looked up live, whenever the person asks what is built, what is
left or what to merge next. `pare:trial` runs one fresh-eyes trial of the
running product cold, with no code context, before tuning or on its own.

## Steps

1. Read `<Pare root>/shared/rules.md` and follow it for the whole run. It
   holds the house rules, the budgets, the settings and the layout of the run
   folder. Use the time Pare was invoked as the first start. For a new run
   this session coordinates the private run summary. For a resumed run,
   reconnect to its coordinator before collecting anything. Mark any lost
   interval partial and never search for old sessions.

2. Find the project's settings, choose a short name for this piece of work and
   create the run folder.

3. Size the job. Say the size and the run folder in one line as you begin,
   and pass both to Decide, which puts the size on the decision page. If you
   know this session is on a cheaper model than the harness offers, say so
   in the same line: planning is where the strongest model pays for itself.

   - **Small**: fits one sitting, touches a few files, involves no choice a
     user of the product would notice. Do not run Pare. Say so and do the
     work, using plan mode if the harness has it. If it changes how
     something looks, show the person the result when it is built.
   - **Medium**: a feature with real choices. Most work is this.
   - **Large**: it touches stored data, money or sign-in, or something that
     cannot easily be taken back once people have it, or the project marks
     it as risky. Neither the number of phases nor going out in a release
     makes a job large.

   Medium and large jobs run all six stages. The size sets how many
   reviewers Check uses. Check for scoped host totals. If missing, include
   the optional count offer from the house rules with the next ordinary
   question. Continue with counting off if unanswered.

   Then ask what the person will judge the result by. If the honest answer
   is "how it looks", as with a redesign, a visual style or a brand mark,
   a medium or large job is a look-first run. A plan and its reviewers can
   say whether a thing can be built, not whether the person will like it.
   So the look goes in front of them twice before most of the work is spent:
   as the first decision, in pictures, and as one real screen at the end of
   phase 1. Look, Decide, Plan, Check and Build each say their part. The
   check still runs. Say plainly that it covers whether the plan can be
   built, not whether the result will be liked.

4. If something essential is unknown, ask up to three questions in one
   message, each with your best guess, so the person can answer "yes to all".
   Then stop asking and start looking. The picture raises better questions.

5. Run the stages in order by invoking each stage's skill. Where skills carry
   no plugin prefix, the names are `pare-look`, `pare-decide` and so on. If
   your harness cannot invoke skills, read
   `<Pare root>/skills/<stage>/SKILL.md` and follow it.

6. Between stages, say in a sentence or two what was produced and what comes
   next, then carry on. The run stops for the person only where the house
   rules say. After the go-ahead on the preview page, hand over the phase 1
   start prompt from `plan.md` and stop designing. Building starts in a
   fresh session. The preview stage says which session hands the phases
   on.

## Changing direction

There are two cases. If the person asks which this is, answer in one line
with your pick.

- **The built work stands and some answers have moved.** Stay in this run.
  Record the new answers in `brief.md` beside the ones they replace, rewrite
  the phases they touch in `plan.md`, and send only those phases back past
  one reviewer if how they work has changed. Use a decision page only if
  more than two things are open.
- **The direction itself has changed:** a different look, a different shape,
  a much larger job. Close this run as replaced (see "Closing a run" in the
  rules), then start a new one. The new run lists the old run's answers
  under "decided for you", and its Look starts from what is now built.

Never leave two open runs for one piece of work.

## A run started from inside another

When a build turns up a question big enough to need its own design, give it
its own run folder and its own session, and:

- Start that session on the strongest model the harness offers. A session
  started by another usually inherits its model, and a build session is often
  on a cheaper one.
- Hand it what the person has already decided. Those go under "decided for
  you", not back on the page as questions.
- Record in its `brief.md` which run it came from and what the two share:
  files, pull requests, a release.

## Picking up a run

If the run folder already exists, read what is in it. If `brief.md` has an
"Outcome" section, the run is closed: say so, say what was built, and stop.
Otherwise continue from the first stage whose file is missing, and say which
stage you are resuming. If the plan is already being built, do not trust the
folder for where the phases stand: look that up as the `pare:status` skill
does. If every phase is built but the run was never closed, close it as the
rules describe.
