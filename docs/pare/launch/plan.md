# Plan: getting Pare ready to go public

Brief: ./brief.md
Shipping: one pull request per phase into `main`, each opened once the
phases it depends on have merged. The plan files travel with phase 1's pull
request. The session where this plan was agreed hands the phases on. After
each merge it pulls the main checkout, and after phase 2 merges it reads
`shared/handing-on.md` again from that checkout by path, because Ian's
install record points at a 0.9.10 snapshot even though this session's
skills loaded from the checkout. The steps that change anything outside the
repository's files come after phase 5 merges, are done by the session that
hands on, and each waits for Ian's yes: see "After phase 5 merges".

Private runs are never named. Nothing a phase adds may name the product,
features or people of the runs in `look.md`. In this folder they are "run
1" to "run 4"; in the public docs they are "the four runs after 0.9.10",
told apart by kind ("the run with repeated batches"), because
`docs/runs.md` already has a "fourth run" that is a different one. The
session that hands on checks each pull request for names before offering
its merge, since the history is published whole.

## Phases at a glance

| # | What people get | Depends on | Alongside | Model |
| --- | --- | --- | --- | --- |
| 1 | A first run in a terminal that has been walked through with nobody there, and its crashes fixed | none | none | strongest (Fable 5.2) |
| 2 | The three lessons from the last four runs, in Pare's instructions | 1 | 3 | strongest (Fable 5.2) |
| 3 | Docs that say honestly what is proven where, a changelog and a bug form | 1 | 2 | middle (Opus 5.5) |
| 4 | A README a stranger can follow, a short recording, a draft announcement | 2, 3 | none | strongest (Fable 5.2) |
| 5 | Version 0.10.0 and the run closed, ready to tag and make public | 4, and no fault from phase 1 left unanswered | none | middle (Opus 5.5) |

## Phase 1: a terminal dry run

- Changes:
  - Pare is run from start to the preview page in Claude Code in a
    terminal, with nobody there, in a throwaway project.
  - A fault on that path is fixed in the instructions where the fix is a
    line or two. Anything bigger is reported with its evidence and written
    as one line under phase 3 and under phase 5 in this file ("Changed
    while building: the dry run found ..."). It holds phase 5: the session
    that hands on asks Ian whether to fix it first or ship with it named in
    the table, and writes his answer beside those lines before phase 5
    starts.
  - What the dry run did goes in this phase's pull request, and one line
    goes under phase 3 in this file ("Changed while building: the terminal
    row reads ..."), so phase 3 can write the table's terminal row.
- How: make a small git project in the scratch folder: a to-do page of
  three or four files with a list, an add box and saved items. Run
  `claude -p` there with `--plugin-dir` pointing at this branch's checkout,
  `--permission-mode acceptEdits`, and `--allowedTools` listing Skill, Read,
  Write, Edit, Glob, Grep, Agent and Bash limited to `python3`, `git`,
  `open`, `ls`, `mkdir` and `mktemp`. Never use a flag that skips permission
  checks, and change none of Ian's settings files. If a tool is refused, add
  that one tool, run again and name it in the report: a refusal is not a
  fault in Pare. If the installed copy of Pare answers in place of this
  branch's, pass `--settings` for that one command with the installed copy
  switched off; if that does not work either, stop and report it as a fault.
  First message: `/pare:start Treat this as a medium job.
  Let people mark an item done. Decide with me whether finished items are
  hidden, greyed out or moved to their own list, and whether they can be
  brought back; people lose track of what is left.` If start sizes it small
  anyway, that is a finding: restart with the request made larger, do not
  count it as a pass. Continue the same session with `--continue`. If start
  asks its questions, paste "yes to all". Then paste answers in the shape
  `shared/surfaces.md` gives: every pick for the decision page, then
  "go ahead" for the preview page. Stop there. Do not build.
- Files:
  - `skills/*/SKILL.md`, `shared/surfaces.md` changed only if the dry run
    shows a fault.
  - `docs/pare/launch/*` new: this run's files, committed here.
  - `docs/pare/launch/plan.md` changed: the line for phase 3, and a line
    under phases 3 and 5 for each fault left unfixed.
- Relies on:
  - In a terminal the page is a file opened with the system's command, and
    answers are pasted back: `shared/surfaces.md:49-62`.
  - The pasted answer's shape: `shared/surfaces.md:138-157`.
  - `claude` 2.1.314 has `-p`, `--continue`, `--plugin-dir`,
    `--permission-mode` and `--allowedTools` (read from `claude --help` on
    2026-11-29). Whether a skill runs from `-p`, and whether `--plugin-dir`
    wins over the installed copy, are not checked: finding out is part of
    the phase.
  - A small job is turned away: `skills/start/SKILL.md:36-39`.
  - Reviewers are named subagents in Claude Code: `docs/harnesses.md:14`.
- Tests: none added. The unit tests still pass.
- Done when:
  - The transcript shows Pare's skills loaded from this branch's folder,
    not the installed copy.
  - The run reached the preview page and the go-ahead was accepted. If it
    could not, the report says where it stopped and why, and that is a
    fault that holds phase 5.
  - A decision page file and a preview page file exist in a temporary
    folder and open in a browser; the report carries a picture of each.
  - The reviewers ran with no conversation history, on the model the
    report names.
  - Each fault is listed as fixed here, or reported with its evidence.
  - No file in `docs/pare/launch` names a private product, feature or
    person.
- Model: strongest. This is the plan's riskiest assumption, and judging
  what counts as a fault takes reading a whole run.
- Start prompt: `Build phase 1 of docs/pare/launch/plan.md`

## Phase 2: the three lessons

- Changes:
  - **Repeated batches are handed on like phases**, also after the run is
    closed. The session that hands on does not look a closed run up from
    `plan.md`, which is gone: it reads the recipe and the code host. So the
    recipe a plan asks for now also holds the batches in order, the line
    each batch's pull request carries (`Pare batch: <recipe name>, <batch>`),
    and a start prompt that ends "report and start nothing". Each time a
    batch reports, the offer is "merge it and start the next batch".
  - **A waiting phase still ends with something to press.** When a phase
    waits on the person's own look or yes, the session that hands on shows
    the picture and asks, with the merge and the next phases behind the
    yes. When it waits on a merge done elsewhere or on someone else's yes,
    it ends with "Merged, start phases 3 and 4" and checks the merge before
    starting anything. A button at the end of the turn is used before a
    card: a card cannot be seen from a phone.
  - **A look is answered once.** A phase that another session started does
    not ask the person for the look. Its report says where its pictures are
    (their paths, or the pull request) and that the session which started
    it will ask.
  - **A plan says how a test build reaches a real device.** A "Done when"
    line that needs the person's own phone names the command, the checkout
    it runs from, and what the person will see. A phase that adds to what
    ships with an app (bundled files, native code, a build target) names
    each release route it has not been tried against, as "not tried since
    this change".
  - `docs/runs.md` gains the four runs, one rule row for each change above
    with its number, and one paragraph recording the long-lived session
    running out of room as a cost with no rule yet.
- Files:
  - `shared/handing-on.md` changed: cases 1 and 2, "Merging from here", a
    new short section on batches.
  - `skills/build/SKILL.md` changed: step 7's look stop and step 9's report.
  - `skills/plan/SKILL.md` changed: "Repeating work", the release-step
    paragraph, and "Done when".
  - `docs/runs.md` changed.
  - `skills/status/SKILL.md` not changed: a closed run still reads as
    closed. Batches are the recipe's business.
  - `skills/preview/SKILL.md` changed: step 7's offer to start phase 1 and
    its "run's home" lines. See "Changed while building" below.
- Relies on:
  - The three cases the hand-on works through, and "offer the phases it
    would start now, marked after #12 merges": `shared/handing-on.md:14-23`.
  - The merge offer is left out when a phase waits on someone's yes:
    `shared/handing-on.md:46-50`.
  - The home looks a run up "as the status stage does":
    `shared/handing-on.md:8-9`. Status stops at a brief with an outcome,
    and closing removes `plan.md`: `shared/rules.md:112`, `:124-148`.
  - A look-first phase 1 stops in its own session for the person's
    reaction: `skills/build/SKILL.md:83-86`.
  - A phase with a home offers no merge and starts nothing:
    `skills/build/SKILL.md:106-116`.
  - A recipe has steps, checks and a start prompt for one batch, and no
    list of batches: `skills/plan/SKILL.md:101-107`.
  - Release steps must have been done here before:
    `skills/plan/SKILL.md:85-89`.
  - In runs 1 and 2 the session that hands on did show each phase's
    pictures, from files the phase's report named: `look.md`, under the
    table of runs.
  - The offer to start phase 1, and "This session is now the run's home.
    When a phase reports back": `skills/preview/SKILL.md:85-93`.
  - A session the person started themselves is the home for the phases
    that follow: `skills/build/SKILL.md:118-120`.
- Tests: none; these files are instructions. `claude plugin validate .`
  passes.
- Done when:
  - Each of the four changes can be pointed to in the files above, and no
    sentence elsewhere in `skills/`, `shared/` or `docs/` contradicts it
    (search for "card", "after #", "look" and "batch").
  - `shared/handing-on.md` is no longer than 800 words, and
    `skills/build/SKILL.md` and `skills/plan/SKILL.md` each grow by fewer
    than 120 words.
  - Every number in the new `docs/runs.md` text matches `look.md`, and the
    runs are told apart by kind, not named or numbered.
  - The report's first line tells the session that hands on to pull `main`
    and read `shared/handing-on.md` again once this merges.
  - A dry run made as phase 1's second one was (`claude -p` in a throwaway
    project, `--plugin-dir` at this branch, `--permission-prompts none`,
    `--settings '{"disableAllHooks": true}'`, the allowed tools phase 1
    lists, started with `env -i` and only `HOME`, `USER` and `PATH` so it
    is signed in, each page's own answer text pasted back with
    `--continue`) reaches the go-ahead, and its closing
    message neither calls a helper a session nor promises a report from a
    phase the person starts themselves.
- Model: strongest. The instructions are the product, and a loose sentence
  here costs a whole run later.
- Start prompt: `Build phase 2 of docs/pare/launch/plan.md`
- Changed while building: this phase also fixes the fault phase 1's dry run
  found, because Ian said on 2026-11-29 "fix the hand-on fault first, in
  phase 2". In `skills/preview/SKILL.md` step 7, an offer to start phase 1
  says so when what it starts is a helper inside this session, which the
  person cannot open or talk to. And the session promises to hand on only
  for phases it starts: of a phase the person starts themselves, by pasting
  the start prompt, it says that session hands on next, as
  `skills/build/SKILL.md` step 10 already has it. Ian was asked about that
  choice of home the same day and said "keep it as the build stage has it",
  so only the promise changes.

## Phase 3: honest docs, a changelog, a bug form

- Changes:
  - One table of what is proven where replaces the one dated 14 November.
    Each tool gets one word, defined above the table, and a short note.
  - The record of the ChatGPT run is brought up to date: its fourth phase
    merged on 18 November 2026 (checked on that project's code host on
    2026-11-29), so that run was whole. The sentence forbidding the label
    is replaced by that fact. No link, since the project is private.
  - The guide's "Status" uses the same words and points at the table.
  - `CHANGELOG.md`: one entry for each version a commit carries, newest
    first, two lines each at most.
  - A bug form with four questions.
- Files:
  - `docs/harnesses.md` changed: "What has been tested", lines 22 to 48.
  - `docs/codex-validation.md` changed: lines 5 to 8 and 21 to 24.
  - `docs/guide.md` changed: "Status", line 244 on.
  - `CHANGELOG.md` new.
  - `.github/ISSUE_TEMPLATE/bug.yml` new.
- Relies on:
  - The table's last-checked line and its rows: `docs/harnesses.md:22-48`.
  - "The fourth phase was still in progress" and "Do not label a complete
    end-to-end run proven from this partial record":
    `docs/codex-validation.md:7-8`, `:22-24`.
  - Status lists "twenty-five runs" under "Proven in Claude Code" and "A
    whole run in a terminal" under not yet proven: `docs/guide.md:248-272`.
  - `git log -- plugin.json` gives the version each commit carried. 0.8.0
    came in with pull request 2; 0.9.4 and 0.9.8 have no commit of their
    own and get no entry; the licence change sits under 0.9.7.
  - `.github` holds only `workflows/` today.
- Tests: none added. The unit tests still pass.
- Done when:
  - The table has one row per tool: Claude desktop app "proven"; Claude
    Code in a terminal "loads", with the date of phase 1's dry run and how
    far it got; ChatGPT desktop "ran once"; Antigravity "ran once"; Codex
    CLI "loads"; OpenCode "loads".
  - No sentence in `docs/guide.md`, `docs/harnesses.md` or
    `docs/codex-validation.md` claims more for a tool than its row.
  - The bug form file parses (`ruby -ryaml`, which this machine has) and
    has the name, description and four questions from "Wording". How it shows on the "New issue" page
    is looked at once the repository is public.
- Model: middle. The words are in "Wording" below; little is left to judge.
- Start prompt: `Build phase 3 of docs/pare/launch/plan.md`
- Changed while building: the terminal row reads "loads", with this note:
  on 2026-11-29 a dry run in Claude Code 2.1.314 (`claude -p`, a throwaway
  to-do project, a medium job), with nobody able to answer a permission
  prompt, went from `/pare:start` through the decision page, a two-phase
  plan, two fresh reviewers and the preview page to an accepted go-ahead in
  three turns, with each page's own answer text pasted back. Nothing was
  built. Making a temporary folder outside the project needs an approval
  there; with nobody to give one, the pages were built into a folder inside
  the project that git ignores, and the run said so.
- Changed while building: the dry run found one fault, twice, and left it
  unfixed, because the fix decides who hands phases on in a terminal. At
  the go-ahead the session offered to start phase 1 itself without saying
  that this would be a helper inside it, which the person cannot open or
  talk to, and it promised to hand on "when the phase reports back". A phase the
  person starts by pasting the start prompt into a terminal of their own
  never reports back to it, and by `skills/build/SKILL.md` step 10 counts
  itself the home. Ian's answer, 2026-11-29: fix it first, in phase 2. So
  the terminal row does not name it.

## Phase 4: README, recording, announcement

- Changes:
  - The README's order: title, the opening paragraph, the beta line, the
    recording, the numbers line, contents, how it works, installation, then
    the rest as now. The one-against-one comparison moves into "How it
    works" as an example.
  - The Claude Code install section says which is proven.
  - A recording of 20 to 40 seconds, made by a script so it can be remade:
    the example decision page opens, two options are changed, a note is
    typed, "Send my answers" is pressed and the answer text appears; then
    the example preview page scrolls to its go-ahead. If it cannot be kept
    under 4 MB, the preview part is cut.
  - A draft announcement of 150 to 250 words for Ian to post: first person,
    plain, no claims beyond the table, written after reading `docs/runs.md`
    for how he writes.
- Files:
  - `README.md` changed.
  - `scripts/recording.cjs` new: drives the example pages and records them.
  - `docs/images/decision-page.gif` new, under 4 MB.
  - `docs/guide.md` changed: one line under "Working on Pare".
  - `docs/pare/launch/announcement.md` new. It is Ian's file and is left
    alone when the run closes.
- Relies on:
  - The headline comparison: `README.md:53-55`.
  - The first image and its alt text: `README.md:8`.
  - The example pages build from `examples/decisions.json` and
    `examples/preview.json`: `docs/guide.md:199-201`.
  - The browser test drives these pages with `playwright-core`, loaded from
    `PARE_PLAYWRIGHT_MODULE`: `tests/browser.cjs:7`. It is not installed in
    this repository; `docs/codex-validation.md:53-55` installs version
    1.56.1 into a temporary folder, and this phase does the same.
  - `ffmpeg` is on the PATH at `/opt/homebrew/bin/ffmpeg` (checked
    2026-11-29).
- Tests: none added. `node --check scripts/recording.cjs` passes.
- Done when:
  - Running the script twice gives a recording both times.
  - The README renders on GitHub with the recording playing and every link
    working (looked at on the branch's page).
  - No sentence in the README claims more for a tool than its row in the
    table phase 3 wrote.
  - Ian has seen the README's first screen and the recording and read the
    announcement, and said to carry on. The session that hands on shows
    them and asks; this phase does not ask, and reports where each is.
- Model: strongest. This phase sets what a stranger sees first.
- Start prompt: `Build phase 4 of docs/pare/launch/plan.md`

## Phase 5: 0.10.0, and the run closed

- Changes:
  - The version is 0.10.0 in the three manifests and the guide, with its
    changelog entry.
  - This run is closed in this pull request. The outcome in `brief.md`
    carries the list under "After phase 5 merges" word for word as "Still
    to do", since `plan.md` is removed here.
- Files:
  - `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`
    changed: version.
  - `docs/guide.md`, `CHANGELOG.md` changed.
  - `docs/pare/launch/brief.md` changed; the run's other files deleted, but
    not `announcement.md`.
- Relies on:
  - The version lives in `plugin.json:4`, `.claude-plugin/plugin.json:4`,
    `.codex-plugin/plugin.json:3` and `docs/guide.md:246`, and
    `scripts/pack.py:17` reads all three manifests.
  - Closing a run: `shared/rules.md:124-148`.
- Tests: the unit tests and `claude plugin validate .` pass at 0.10.0.
- Done when:
  - The three manifests agree on 0.10.0.
  - The run folder holds `brief.md` with its outcome and "Still to do"
    list, `announcement.md`, and nothing else.
  - Any fault phase 1 left unfixed is in the outcome with Ian's answer,
    copied from the lines under this phase.
- Model: middle. Every step is named.
- Start prompt: `Build phase 5 of docs/pare/launch/plan.md`
- Changed while building: the dry run found one fault, in both of its runs,
  and left it unfixed. In a terminal, at the go-ahead, the session where the plan was agreed
  offers to start phase 1 itself without saying this is a helper the person
  cannot open or talk to, and promises to hand on when the phase reports
  back; a phase the person starts by pasting the start prompt never reports
  to it and counts itself the home (`skills/preview/SKILL.md` step 7
  against `skills/build/SKILL.md` step 10). Evidence is in phase 1's pull
  request. This held phase 5 until Ian said: fix it first, or ship with it
  named in the table. Ian's answer, 2026-11-29: "fix the hand-on fault
  first, in phase 2". It is now in phase 2's changes, which phase 5 already
  waits on through phase 4.

## After phase 5 merges

Done by the session that hands on, in this order, each on Ian's yes:

1. Delete the two merged branches on GitHub
   (`codex/readme-chatgpt-codex-install`, `codex/chatgpt-workflow-support`)
   and the local branch `claude/dazzling-curran-29e353` with its worktree,
   which was clean and held nothing `main` lacks on 2026-11-29.
2. Tag `v0.10.0` on `main` and publish a GitHub release titled "Pare
   0.10.0, a public beta", with the changelog entry.
3. Make the repository public. Ian does this in GitHub's settings, or says
   yes to it here.
4. With `CLAUDE_CONFIG_DIR` set to an empty temporary folder, run the
   README's two Claude Code install commands and `claude plugin details
   pare`; it should list eight skills. Open the "New issue" page and look
   at the bug form.
5. The quiet week: Ian's whole run in a terminal on real work, and two or
   three people asked to try it, one of them in OpenCode. The table is
   updated as each finishes. The announcement waits for one outside run.

## Wording

| Where | Words |
| --- | --- |
| README, opening paragraph | The present one, unchanged. |
| README, beta line | **Public beta (0.10).** Pare has been shaped by about twenty-five real runs, all by one person and nearly all in the Claude desktop app. If your first run goes wrong, that is the most useful thing you can tell us. |
| README, recording's alt text | A Pare decision page being answered: two picks are changed, a note is typed, and one button sends every answer back to the chat. |
| README, numbers | On the last four jobs, getting from an idea to a checked plan took 32 to 66 minutes, and each needed two answers from the person: one decision page and one go-ahead. |
| README, comparison, in "How it works" | For scale: on its first real job the design took 46 minutes, against 7.3 hours for a similar feature with the heavier process Pare grew out of. One run of each, so read it as a direction. |
| README, Claude Code install | Proven in the Claude desktop app, where the pages show inside the chat. In a terminal the pages open in your browser and you paste your answers back; nobody has finished a whole run that way yet. |
| Table, above it | **Proven**: several whole runs with a person, from start to the last merged phase, on real work. **Ran once**: one such run. **Loads**: the tool lists Pare's skills and built a page; nobody has finished a run in it. |
| Bug form, name | Something went wrong on a run |
| Bug form, description | Tell us what you asked for and what Pare did. Runs that go wrong are how Pare gets better. |
| Bug form, question 1 | What did you ask Pare for? |
| Bug form, question 2 | What did it do? |
| Bug form, question 3 | Which tool were you in? (Claude desktop app, Claude Code in a terminal, ChatGPT, Codex, OpenCode, Antigravity, other) |
| Bug form, question 4 | Which version of Pare? (`plugin.json` says) |
| Release title | Pare 0.10.0, a public beta |

## Risks we accepted

- The three lessons are untried text until the next real run in the desktop
  app; this run's own phases 4 and 5 are their first test.
- Not done here before: a tag and a GitHub release; making the repository
  public; installing from the public repository into a clean settings
  folder; recording a page with Playwright; running a skill from
  `claude -p`.
- The terminal path is proven only as far as a dry run with nobody there
  when the repository goes public. Ian's whole run follows in the quiet
  week.
- Old commits link to issues in a private repository. The links will not
  open for strangers.
- "Nearly all in the Claude desktop app" rests on the run history and the
  four newest runs, not on a re-read of all twenty-five.
