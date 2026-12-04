# Plan: the picture of today
Brief: ./brief.md
Shipping: one integration branch, `pare/look-picture`, cut from `main`.
Each phase opens its pull request into that branch once the phase before
has merged there; nothing reaches `main` until phase 3, after Ian's own run.
The checks in `.github/workflows/compatibility.yml` run on every pull
request whatever its base (`on: pull_request` with no branch filter), so
nothing is lost by stacking. The plan files are committed onto
`pare/look-picture` when the plan is agreed, so every phase finds them
there. The session that hands the phases on merges each phase into
`pare/look-picture` on Ian's yes there, offering "Merge it and start phase
N" as it would for `main`. Ian chose this on the preview page, setting
aside for this branch only `shared/handing-on.md:70-76`, which says a merge
into anything but the main branch is not that session's to make. The merge
into `main`, the tag and the release are made the same way, on his yes.

## Phases at a glance
| # | What people get | Depends on | Alongside | Model |
| --- | --- | --- | --- | --- |
| 1 | The decision page can open with Today: every numbered problem explained beside its step, and where it is dealt with | none | none | strongest (Fable 5.2; Opus 5.5 at extra high effort while Fable is at its usage limit) |
| 2 | Look and Decide produce it: the picture in the chat when the look is ready, and again at the top of the page | 1 | none | middle (Opus 5.5) |
| 3 | The run closed on the branch and a pull request into `main`, after Ian's own run | 2, and Ian's run | none | cheapest (Haiku 5.5) |

## The record: `today.json`

Written by the look into the run folder. Phase 1 builds to it; phase 2
teaches the stages to write and use it.

- `title`: what this is a picture of.
- `steps`: in order, each `{id, label, note?}`. At most 8.
- `problems`: worst first, each `{n, step, what, evidence, checked}`. `n`
  runs 1, 2, 3 in order; `step` names a step's `id`; `checked` is true or
  false. At most 7; `what` and `evidence` together about 25 words.
- `picture`: optional letter of a hand drawing or screenshots sent above
  the page, when a row of steps cannot carry the subject. Always `A`: a
  look decision on the same page then letters its options from `B`.

On a decision page: `"today": "today.json"` (a path beside the data file,
or the object itself); `answers: [n, ...]` on any decision or "decided for
you" item; `notInRun: [{problem, why}]` at the top level.

## Phase 1: Today on the page

- Changes:
  - The page builder knows a fourth kind, a today page (data with `steps`,
    and no `decisions`, `phases` or `handoff`): the heading, its line, the
    steps and problems, and nothing else. No note box, no dealt-with
    lines, no buttons.
  - On a decision page it reads `today` from the path beside the data file
    and embeds it, so the built page needs no other file.
  - It refuses: a problem with no `what` or `evidence`, a `step` or an
    `answers` number that names nothing, numbers out of order, and a
    problem that no decision, decided item or `notInRun` entry accounts
    for. It warns past 8 steps, 7 problems, or 30 words in one problem.
  - The decision page opens with Today, then the decisions: each problem
    under its step with its number, its evidence, "Not checked." when it
    was not, and where it is dealt with. Each decision that answers one
    says so. A note box ends Today on the decision page only, and its text
    comes back with the answers.
  - The examples, the guide's pictures and the README's recording are
    remade from the new example page.
- Files:
  - `scripts/build_page.py` changed: today page kind, `today` resolved and
    checked, `answers` and `notInRun` checked.
  - `templates/page.js` changed: one Today drawing for both kinds, with the
    note box and dealt-with lines on the decision page only; decision
    chips; the note's answer line and its place in the saved widget state.
  - `templates/page.html` changed: styles for the problem number and
    dealt-with line.
  - `examples/today.json` new: the reading-list app's five setup steps,
    three problems, on the steps `examples/preview.json` marks.
  - `examples/decisions.json` changed: `today`, `answers`, one `notInRun`.
  - `examples/today.html` new; `examples/decisions.html`,
    `examples/preview.html`, `examples/look.html` rebuilt.
  - `docs/pare/look-picture/today.json` new: this run's own look, from
    `look.md`, as a real case.
  - `tests/test_pages.py`, `tests/browser.cjs` changed.
  - `scripts/screenshots.py` changed: the decision shot is built from a
    trimmed copy in a temporary folder, so copy `examples/today.json`
    beside it, and keep decisions that still account for every problem.
  - `scripts/recording.cjs` changed: hold a frame on Today, then bring the
    first decision into view before its click.
  - `docs/images/*.png` and `docs/images/decision-page.gif` remade.
- Relies on:
  - The kind is chosen by which keys the data has: `scripts/build_page.py:215`
    (handoff) and `:229` (phases, else a decision page).
  - The data is read from the source path, so its folder is known:
    `scripts/build_page.py:247`.
  - The page key hashes the data after checking: `scripts/build_page.py:271`;
    embed `today` before it, so a changed picture is a new page.
  - The script draws nothing unless the data has decisions, phases or a
    handoff: `templates/page.js:15`.
  - The preview's today strip and its `.p-problem` style:
    `templates/page.js:70-97`, `templates/page.html:44`.
  - Decision cards and the per-card note: `templates/page.js:146-172`; the
    answer text is composed at `:275-301`; widget state at `:246-262`.
  - The recording finds decisions as `fieldset` elements
    (`scripts/recording.cjs:131`), so Today must not be one; its window is
    600 px tall (`:26`) and it clicks the first decision without scrolling
    (`:134`).
  - The decision screenshot builds a trimmed copy with the first two
    decisions in a temporary folder, and stops on a failed build:
    `scripts/screenshots.py:69, 93-97`.
  - Every example is built on both surfaces: `tests/test_pages.py:19, 30`;
    overflow is checked at three widths: `tests/browser.cjs:98-106`.
- Tests:
  - `test_pages.py`: `today` joins the example loops;
    `test_today_problem_needs_what_and_evidence`;
    `test_every_problem_is_accounted_for`;
    `test_answers_must_name_a_problem`;
    `test_today_path_is_read_beside_the_data_file`;
    `test_missing_today_file_is_an_error`;
    `test_today_budget_warns`;
    `test_decision_page_without_today_still_builds`.
  - `browser.cjs`: text in the Today note comes back as a `Today note:`
    line through both chat bridges, and no such line when it is empty;
    the today page has no button and no text box; the decision page with
    Today and the today page do not overflow at 320, 360 and 736.
- Done when:
  - The full test suite, `node --check templates/page.js` and the browser
    checks pass.
  - `docs/pare/look-picture/today.json` builds as a today page and, with
    this run's `decisions.json` given `answers`, as a decision page,
    without warnings.
  - The example decision page, built with `--fragment`, is accepted as a
    widget in the builder's own desktop-app chat, and the browser checks'
    screenshot of it at 736 px, opening with Today, goes in the pull
    request. A builder cannot see its own widget render, and sending from
    one is first done for real in Ian's run before phase 3.
  - The recording is 20 to 40 seconds and under 4 MB, and its answer text
    shows two changed picks and the typed note.
- Model: strongest (Fable 5.2): it carries the riskiest assumption, that a
  row of steps can carry a real look on a page people answer. While Fable
  is at its usage limit (until 2026-12-04), Opus 5.5 at extra high effort.
- Start prompt: Build phase 1 of docs/pare/look-picture/plan.md

## Phase 2: the stages use it

- Changes:
  - The look writes `today.json` in place of `look.md`, builds it as a
    today page and shows it as soon as it is ready, with one line. A hand
    drawing or screenshots go above only when a row of steps cannot carry
    the subject, as picture A. The "five lines under it" step goes.
  - Decide points `today` at the record, gives each decision and decided
    item its `answers`, lists the rest under `notInRun`, and its chat line
    names the worst problem. If the look sent a picture A, Decide sends it
    again just before the page, in the one call that sends any option
    pictures (B onwards). A Today note is read first: the record is
    corrected and only the decisions it touches are asked again, in chat.
  - Preview copies the record's steps into `preview.json`'s `today` list,
    each step's `problem` the numbered problems on it, joined
    ("1 · what; 3 · what"). No path, and no builder change.
  - The docs say the picture opens the decision page; a new rule in
    `docs/runs.md`; version 0.11.0.
- Files:
  - `skills/look/SKILL.md`, `skills/decide/SKILL.md`,
    `skills/preview/SKILL.md` changed.
  - `shared/surfaces.md` changed: "Pictures", "Pages with pictures",
    "Building the page" (the today page), "What comes back" (the
    `Today note:` line).
  - `shared/rules.md` changed: the run folder table's row becomes
    "`today.json` (`look.md` in runs begun before 0.11.0)", still Removed.
  - `docs/runs.md` changed: one rule row.
  - `README.md` changed: lines 41-44 and 131; "Public beta (0.10)".
  - `docs/guide.md` changed: "The pages", the examples list, "Working on
    Pare", "Status".
  - `CHANGELOG.md` changed; `plugin.json`, `.claude-plugin/plugin.json`,
    `.codex-plugin/plugin.json` to 0.11.0.
- Relies on:
  - The look's steps 3 to 6: `skills/look/SKILL.md:43-56`.
  - Decide's page and its answers: `skills/decide/SKILL.md:81-94`.
  - Preview's today strip: `skills/preview/SKILL.md:31-36`; the builder
    wants `today` there as a list of `{label, note, problem}`:
    `scripts/build_page.py:132-145`.
  - Pictures above a page in Claude: `shared/surfaces.md:104-116`; the
    look's picture: `:130-134`; the answer text: `:136-157`.
  - The run folder table and the closing step that removes only what it
    marks: `shared/rules.md:110, 133-136`.
  - A decision page with no `today` still builds (phase 1), so runs begun
    on 0.10.0 with a `look.md` carry on.
- Tests: none new; phase 1's suite still passes.
- Done when:
  - An unattended run goes from `/pare:start` to a built decision page in a
    throwaway git project made for it (a three-step HTML signup flow; the
    request "rethink the signup flow; half of people abandon it on step
    two. This is a medium job."; any question Start asks answered "yes to
    all"). A run Start sizes as small has not tested anything: change the
    request and run again. Pare is loaded from
    this branch's worktree: `claude -p --plugin-dir <worktree>`, under
    `env -i HOME="$HOME" USER="$USER" PATH="$PATH"`, with
    `--permission-prompts none` and `--settings` holding
    `"disableAllHooks": true` and `"enabledPlugins": {"pare@pare": false}`.
    The transcript shows the stages' skills read from the worktree; the
    run folder holds `today.json` and no `look.md`; the today page was
    built before the decision page; the decision page opens with Today
    with every problem accounted for.
  - No changed file names a private product, feature or person.
- Model: middle (Opus 5.5): the data shape and the words are fixed here.
- Start prompt: Build phase 2 of docs/pare/look-picture/plan.md

## Phase 3: close the run, and the pull request into `main`

- Waiting on: Ian's own run on real work with this branch checked out in
  `/Users/curtgadget/dev/pare`, in a new desktop-app session. Before it,
  the session that hands the phases on checks that a new session reads
  Pare from that folder: `claude plugin list` says "Read from:
  /Users/curtgadget/dev/pare", and the look skill it loads names
  `today.json`. If not, it says so and nothing waits on a run that would
  not test the branch. It writes Ian's verdict as a row in `brief.md`'s
  Decisions, "Ian's run on the branch", and commits and pushes it onto
  `pare/look-picture` before starting this phase. No row means no
  verdict: stop and say what it waits on. Anything his run turns up is
  fixed on the branch first.
- Changes:
  - Close the run with a commit straight onto `pare/look-picture`, not a
    pull request into it: an outcome in `brief.md`, the files the rules
    mark "Removed" removed, `look.md` with them.
  - Open the pull request from `pare/look-picture` into `main`, and report.
    This phase merges nothing and tags nothing.
  - Changed while building phase 2: `CHANGELOG.md` heads the entry
    "0.11.0 (unreleased)", because the release date is not known until the
    merge. The session that hands on sets the date when it tags.
- Files: `docs/pare/look-picture/` (outcome added, planning files removed).
- Relies on: the closing steps in `shared/rules.md:124-148`.
- Done when: the pull request into `main` is open with its checks passing,
  and `docs/pare/look-picture/` holds only `brief.md`.
- After it, in the session that hands the phases on, on Ian's yes there:
  merge into `main`, tag `v0.11.0` and publish the release from the
  changelog entry, as for 0.10.0 (`docs/pare/launch/brief.md`, "Done after
  the last merge", steps 2 and 4). Done when: in an empty
  `CLAUDE_CONFIG_DIR`, the README's two install commands install 0.11.0
  and `claude plugin details pare` lists eight skills.
- Model: cheapest (Haiku 5.5): every step is written down.
- Start prompt: Build phase 3 of docs/pare/look-picture/plan.md

## Wording
| Where | Words |
| --- | --- |
| Today, heading | Today |
| Today, under the heading | How it works now, with the problems numbered worst first. |
| Today, when a picture is above | Picture A, above this page |
| A problem's evidence | Evidence: <evidence> |
| A problem not checked | Not checked. |
| Where a problem is dealt with (decision page) | Answered by question 2 · Answered by questions 1 and 3 · Decided for you, below · Not in this run: <why> |
| On a decision that answers problems | Answers problem 1 · Answers problems 1 and 3 |
| Note box label (decision page) | Anything wrong or missing in this picture? |
| Note box placeholder | For example: step 3 only runs for people who turned on sync |
| Answer text line | Today note: <what they typed> |
| Look, chat line with the picture | Here is how it works today, with the problems numbered worst first. The decision page will open with it. |
| Decide, chat line under the page | The decision page is just above: <N> decisions, my picks selected. The worst problem it starts from: <problem 1>. |

## Risks we accepted
- A subject with branches or loops fits a row of steps badly; it then gets
  a lettered drawing above the page, which nothing checks.
- The unattended run is in a terminal; sending from the chat widget is
  first tried in Ian's own run.
- While the branch is checked out in his Pare folder, every Pare run on
  that Mac uses it.
- The decision page grows taller by up to 8 steps and 7 problems.
- `docs/guide.md:214-216` says an installed copy is a snapshot, while
  `claude plugin list` reads this one from the folder; phase 3 checks
  which before Ian's run.
