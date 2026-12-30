# Pare in depth

The [README](../README.md) covers what Pare is, how to install it and the
basic workflow. This page has the rest: what the pages look like, how a run
goes after it starts, models, settings, changing Pare, and where it stands.

## The pages

It stops for you twice: at the decision page, and at the preview page.

The decision page opens with Today, the picture the look showed you a few
minutes earlier: the steps in order, and under each one its numbered
problems, worst first, each with its evidence and where it is dealt with (a
question, a choice made for you, or not in this run). A box under it is for
saying the picture is wrong; Pare corrects it and asks again only the
questions the correction touches. Then come the questions.

The preview shows today and after side by side, then the phases:

<img src="images/preview-what-changes.png" width="700" alt="A Pare preview page: a summary, a button saying one question needs your answer, today and after paired row by row with problems marked and each step tagged changed, moved or removed, and the build listed as three phases.">

It ends with the one part of the page drawn to stand out: anything still yours
to decide, and the go-ahead.

<img src="images/preview-go-ahead.png" width="700" alt="The end of a Pare preview page: one question left by the reviewers with a recommended answer selected, a one-line recap, a ticked box to save the plan files, and two buttons, Go ahead and build, and Change this first.">

When the work is judged by how it looks, such as a redesign, the look is the
first question and every option is a picture. Pare then builds one real
screen and stops a third time for your reaction, before it builds the rest.

<img src="images/look-decision.png" width="700" alt="A Pare decision about a look: three directions for a home screen, each shown as a wide picture of the real first screen, with the recommended one selected and a reason under it.">

This is how the page looks in ChatGPT and in a browser. In Claude the
pictures arrive in the chat just above the page, each marked with a letter,
and the options name them.

In a terminal the pages open in your web browser, and the button copies
your answers for you to paste back. On a remote machine with no browser, Pare
asks the same questions as a short numbered list.

To try the pages without installing anything, open
[`examples/today.html`](../examples/today.html),
[`examples/decisions.html`](../examples/decisions.html),
[`examples/look.html`](../examples/look.html) and
[`examples/preview.html`](../examples/preview.html) in a browser.

## While a run is going

Each piece of work gets its own folder, `docs/pare/<short-name>/` by default.
While the build is going it holds the plan and the notes a fresh session
needs. The finish selected on the decision page determines what happens after
the required phase checks. When the last phase is built, Pare closes the run by
adding the outcome
to `brief.md`, the record of what was decided and what was turned down, and
removes the temporary planning files, which are by then out of date. In
ChatGPT and Codex the run's record, `run.json`, is kept as well. Everything
removed is still in version control history. To pick a run up again, run `/pare:start` on the
same work. To see where it stands, run `/pare:status`.

Any stage also works alone. `/pare:decide` is useful whenever several
decisions need your answer at once, `/pare:check` will read any plan, and
`/pare:trial` runs one fresh-eyes walkthrough cold on any runnable build.

If you change your mind once the build has started, say so. Pare either
amends the run in place, when what is built still stands, or closes it as
"replaced by" and starts a new one that keeps your earlier answers.

## Reuse verification steps

Pare looks for one reliable way to run each product. Look checks the
package and repository root for project guides, scripts and existing
`verify` or `run-<name>` skills. Plan points to the file directly, so
Claude Code and Codex can use the same steps. For example, two phases
in one repository might use different entries.

| Product | Verify | Done when |
| --- | --- | --- |
| CLI | `tools/cli/.claude/skills/run-cli/SKILL.md` | An empty search returns zero results and exits successfully |
| Web | `apps/web/VERIFY.md` | Removing the last filter restores the full list |

When a run discovers a missing step or proves a correction, the closing
PR updates the project's instructions. If no suitable source exists,
Pare can add `VERIFY.md` beside the product. It keeps only proven steps
such as where to start, how to tell the app is ready and one action with
its expected result. Secrets and machine-specific paths stay out.

Documentation-only runs leave setup files alone. The walkthrough caller
handles setup within the time allowance. The cold tester receives a working
starting point and necessary inputs inline and never reads the guide.
Skipping a walkthrough leaves mandatory phase checks in place.

## Choose how to finish

The decision page offers three choices. Preview repeats the chosen scope and
which devices and paths it leaves out.

| Choice | What happens |
| --- | --- |
| Focused walkthrough and fixes | A fresh tester tries one user goal, its riskiest edge and any named extras. Pare verifies blockers and major findings, then fixes what it can reproduce along with known fixes. This is the usual pick for runnable flows and visual work. |
| Known fixes only | Pare applies fixes already verified. The fresh-eyes walkthrough is omitted. |
| Finish after phase checks | Pare closes after the required phase checks. This is the usual pick for internal work. |

The suggested allowance is five minutes for a browser or CLI and twenty for
a simulator. Setup and every device use the same clock. Fixes and required
checks have their own time. Say “skip the walkthrough” before or during the
attempt. Pare stops scheduling optional steps, preserves observations already
made and records the remaining coverage. An interrupted attempt is incomplete.
Required checks, visual approval and deployment evidence still apply.

Use `Pare trial model` to choose a tester independently from plan review and
building. Pare tries that setting first, then `Pare reviewer model`, then the
strongest model it can identify, then the model in the current session. Set
effort separately in the harness.

## Phase code review

Check reviews the plan. During Build, Pare looks for regressions in the
actual pull request while remote checks run. It reuses an independent
project review covering the current diff, waiting if one is underway.
Otherwise `Pare code review: auto` chooses the first matching row.

| Change | Review |
| --- | --- |
| Stored data, money, sign-in, permissions or something hard to undo | Thorough, even for one line |
| Documentation alone or a mechanical edit with no behavior change | Skip and say why |
| Other implementation | Lightweight |

Both passes use one fresh reader. The builder confirms findings, fixes
regressions in scope, reruns checks and gets the edits checked separately.
Read the PR for the evidence and anything still open. A confirmed regression
introduced here holds the merge offer. Pare reports any review gaps.

Set `Pare code review: off` to skip Pare's optional pass. Project reviews,
checks, the selected finish and your say over merges still apply.

## Merging while checks run

If the only thing left is running checks, the session coordinating your
run can offer to wait for them.

> Merge #42 when checks pass, then start phase 3. This merge deploys to
> production. Any push cancels approval.

The offer identifies the repository, target branch, exact commit and merge
method. Your yes covers that offer once. You can cancel while waiting.
Checks include ordinary CI even when the project requires none. If Pare
confirms no checks are configured, it says so and offers to merge now.
Missing results leave the merge on hold.

The same session watches and rechecks the PR, review, approvals and
deployment evidence before acting. A push, changed target, failed check,
new hold or interruption ends the wait. Pare never transfers permission
to another session. If your project requires a queue or the host cannot
enforce the approved commit, merge it yourself and tell Pare when it lands.
If you merge it yourself during the wait, Pare confirms that the approved
commit landed, waits for the remaining checks, then starts the named phases.
Unless they all pass, it starts nothing and asks you.

Only a confirmed merge starts the named phases that are still ready.
Terminals give you their start prompts. If the Claude desktop app refuses to
start one, Pare says so and gives you a button. A separate release needs its
own approval.

## Measure a run locally

Usage counting is off by default. In Codex or Claude Code, explicitly approve
the named local sessions and exact ranges for this run before Pare reads them.
Include child sessions only if you approve them as well. Plan approval and
saved settings grant no read permission. When the host already provides totals
for the exact work, Pare can use them without reading session files. Declined,
missing, unsupported or incomplete sources leave coverage unknown or partial.

To locate approved Codex turns, the reader scans the named file. It counts
only matching usage events. Unrelated content and other turns do not change
the totals. If a broken record cannot be attributed to a turn, coverage may
be partial. For Claude Code, the reader decodes only approved line ranges.
An explicitly unfinished message stays partial until its final update appears
within those ranges.

After the last merge, Pare looks up how long each pull request was open. The
fuller run summary adds elapsed time, waits, submitted decisions and verified
outcomes, but only if the coordinating session recorded them. It keeps them in
its conversation, so a long run usually ends without them. Available token
figures show input excluding cache reads plus output, with cache reads
reported separately. The opt-in reader works
locally with the approved ranges. If local storage is available, the coordinator
keeps only aggregates and coverage in an owner-only file under `~/.pare/usage/`,
outside the project.
Ask the coordinator to delete the aggregate for this run, or remove its single
file using the private run key. This leaves the host's session files alone.

### Measure review overhead

Compare the first few matched four-phase runs with optional review on
and off, using the same starting code, tasks, models, effort, tools and
required project reviews. Alternate which runs first. Use the whole
private summary, including reviewer work and fixes. Compare verified
defects alongside these targets.

| Measure | Target per pair |
| --- | --- |
| Elapsed seconds with review minus seconds without | Under 300 seconds |
| Increase in total input excluding cache reads plus output, divided by the total without review | Under 10% |

Elapsed time counts overlapping work once. Adding up review durations
would count time already spent waiting for CI. Keep cache reads separate.
Mark each comparison unknown without a matched baseline or complete data
for that measure, including a zero token baseline. Never skip required
work to meet a target.

### Compare Pare with direct work

Measure paired runs for a bounded fix, a feature spanning screens and a task
spanning repositories. In each pair, start from identical snapshots with the
same model, effort, devices, permissions and required checks. Start each arm in
a clean session and alternate which arm goes first across pairs. Give reviewers
the outcomes and acceptance criteria without telling them which method was used.
Score the results blind, including follow-up fixes over the next seven days.

Compare elapsed time, waits, user interventions, unique verified defects,
rework and uncached input plus output tokens. Record missing coverage, including
unavailable token counts. Report medians and slow-end times by workload when
the sample supports them. Unmatched observations cannot establish savings.

## Deployment checks

A migration can pass in a local database where the tester owns every
table, then fail on a managed database where the deployment account has
fewer permissions. A signing job can work on a developer's laptop and fail
on the build server for the same reason.

For those changes, look in the preview for what holds release. The plan
names the operation, target, account and artifact, and says what would
prove the operation works there. A result from a different account leaves
release on hold. You can still build and review the work. If merging
deploys it, the merge waits too.

Pare uses existing evidence where possible. It never automatically runs a
production probe. If a project calls for an authorized rollback-only check,
record the starting state, expected result, conditions for stopping and
how to confirm the original state after rollback. An inconclusive result
leaves the hold in place.

In ChatGPT and Codex the [run record](../shared/codex.md#deployment-evidence)
also checks that the evidence matches each declared requirement. Other
tools follow the same rule through the plan and pull request.

## Which model to use where

Planning is a small part of a run's cost and most of its judgment. Building is
most of the cost and, with a clear plan, the least judgment. In the first run
planning was about a tenth of the tokens, and in the second about a sixth.

| Stage | Model | Why |
| --- | --- | --- |
| Look | Any capable model | It gathers and draws |
| Decide, Plan | The strongest you have | What to recommend, and being right about the existing code |
| Check | The strongest you have, for the reviewers | They are the safety net |
| Trial | The strongest you have | One cold pass over the assembled product before tuning |
| Build | The plan suggests one for each phase | The strongest where a phase sets a look or carries the riskiest assumption, a cheaper one where the plan leaves little to judge |

Every phase names a tier: strongest, middle or cheapest. Where the tool has
one family of models, Pare adds the name. Where you have models from several
providers, as in OpenCode, there is no order Pare can read off a list, so it
asks once and you can save the answer as `Pare models`.
The runs behind this table are in
[`docs/runs.md`](runs.md#which-model-to-use-where).

## ChatGPT and Codex runs

Here Pare also keeps a small `run.json` beside the plan, so a fresh chat can
check phase pull requests, branches, tested commits and release holds
against current facts. Ready for review, allowed to merge and ready to
release are kept apart: a finished pull request can be ready for review
while its release is held. `/pare:status` works here as everywhere, and where
the record and the code host disagree, the code host is right.

Decision and preview pages share the original Pare design with Claude.
ChatGPT adds saved-choice restoration and submission through its chat bridge,
with a copy fallback if submission is unavailable. Pressing **Go ahead and
build** on the preview page, or reporting a confirmed merge, immediately
starts each newly unblocked phase in a fresh chat carrying the plan location
and chosen build model; the **Start phase N in a fresh chat** handoff card is
used only when `create_thread` is unavailable or a phase was not just
unblocked by a go-ahead or merge. The originating chat can continue
monitoring an authorized deployment.

See [the Codex workflow](../shared/codex.md) for ledger commands and recovery,
and [compatibility checks](codex-validation.md) for what is tested.

## How Pare differs from similar tools

Several tools now plan before building, and many of Pare's ideas are shared.
[Spec Kit](https://github.com/github/spec-kit) recommends an answer to each
question it asks. [Superpowers](https://github.com/obra/superpowers) makes
small calls itself and has one fresh reader check a design.
[gstack](https://github.com/garrytan/gstack) decides most questions by fixed
principles and saves matters of taste for the end. Superpowers and gstack
both show design options as pictures. Spec Kit marks work that can run in
parallel.

What Pare does that we have not found elsewhere, as of November 2026:

| | Pare | Others |
| --- | --- | --- |
| Answering | Every decision on one page in the chat, recommended answers already selected, one button sends them all | One question at a time, or a list in text; pictures in a separate browser tab |
| Before building | A picture of how things work today with the problems marked, then a page of today beside after, with the phases | Design options or a written plan; nothing shows today beside after |
| Afterwards | Only the brief is kept; the plan is removed once built | [Spec Kit](https://github.com/github/spec-kit) and [OpenSpec](https://github.com/Fission-AI/OpenSpec) keep specs as the lasting record by design |
| Size | About 21,300 words across all roles. A builder reads about 4,000 plus the Codex guide where applicable. | Single planning skills of 5,000 to 8,000 words in some tools |

Every rule in Pare also comes with the failure on a real run that caused it
([`docs/runs.md`](runs.md)).

Choose something else if you want:

- **A lasting spec** that records how the system works: Spec Kit or OpenSpec.
- **Test-first building** and a mature way of running many tasks:
  Superpowers.
- **Separate reviews** from a product, design and engineering point of
  view: gstack.
- **A team process** with many roles: [BMAD](https://github.com/bmad-code-org/BMAD-METHOD).

Pare is for one or two people who want to decide quickly, looking at
pictures, in the chat, and keep little paperwork afterwards. It has been
proven by one person on three projects; the tools above have many users.

## Settings

Optional. Put one line per setting in `.pare/config.md` at the project root,
or in the project's `CLAUDE.md` or `AGENTS.md`, or in the message that starts
the run.

```text
Pare folder: docs/design
Pare reviewers: code-truth, build-ready, smaller, release-safety
Pare reviewer reading: docs/SAFETY.md, docs/copy-rules.md
Pare reviewer model: opus
Pare code review: auto
Pare build model: sonnet
Pare models: strongest <provider/model>; middle <provider/model>; cheapest <provider/model>
Pare surface: file
Pare plan view: text
Pare keep: all
Pare budgets: reviewers 2; plan words per phase 400
```

`release-safety` stands for a reviewer of your own (see
[Making it yours](#making-it-yours)). The three built in are `code-truth`,
`build-ready` and `smaller`.

The full list and the defaults are in [`shared/rules.md`](../shared/rules.md).
Prefer text to pages? `Pare plan view: text` summarises the plan in the chat
with the same go-ahead question.

## Making it yours

Pare is meant to be taken apart.

- **Add a reviewer.** Write a subagent that follows
  [`shared/reviewer-contract.md`](../shared/reviewer-contract.md) and add its
  name to `Pare reviewers`. A project-level agent works; it does not have to
  live in this plugin.
- **Replace a stage.** Each stage reads and writes plain files in the run
  folder (listed in `shared/rules.md`). Any skill that leaves the same files
  behind can stand in for it.
- **Change the pages.** The decision page and the preview page share one
  template, [`templates/page.html`](../templates/page.html), and one script,
  [`templates/page.js`](../templates/page.js).
  [`scripts/build_page.py`](../scripts/build_page.py) fills them from a small
  JSON file into a single self-contained page. Pass `--template` to use your
  own; it must contain the `/*PARE_DATA*/` marker.
- **Run somewhere else.** What differs between harnesses (how a page is shown,
  how answers come back) is kept in
  [`shared/surfaces.md`](../shared/surfaces.md).

## Layout

```text
.claude-plugin/   Claude Code plugin and marketplace manifests
.codex-plugin/    ChatGPT and Codex manifest (.agents/plugins/ is its catalog)
plugin.json       the portable manifest
adapters/         installers for harnesses with no plugin format (OpenCode)
docs/             this guide, the run history, each harness, and the README's images
skills/           start, look, decide, plan, check, preview, build, status, trial
agents/           the three built-in reviewers
shared/           house rules, reviewer and trial contracts, surfaces, the ChatGPT guide
templates/        the page behind the decision page and the preview page
scripts/          build_page.py, pack.py, run_state.py, screenshots.py (Python standard library only), recording.cjs
examples/         sample data for the pages, and the pages built from it
tests/            checks for the pages, the saved record and the browser behaviour
```

## Working on Pare

```sh
python3 scripts/build_page.py examples/today.json examples/today.html
python3 scripts/build_page.py examples/decisions.json examples/decisions.html
python3 scripts/build_page.py examples/preview.json examples/preview.html
python3 scripts/build_page.py examples/look.json examples/look.html
python3 scripts/screenshots.py
python3 -m unittest discover -s tests
node --check templates/page.js
claude plugin validate .
```

`screenshots.py` remakes the README's images from the example data, and
needs Chrome or Chromium. The browser checks in `tests/browser.cjs` need
Playwright; [`docs/codex-validation.md`](codex-validation.md) has the
commands. `node scripts/recording.cjs` remakes the README's recording from
the same example data; it needs Playwright, found the same way, and `ffmpeg`.
An installed copy of Pare is a snapshot: after
changing files here, raise the version in the three manifests and run
`claude plugin update pare@pare`.

## Where it comes from

Pare grew out of using Google's
[Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model)
(EGM), which builds on Dave Rensin's article "Elephants, Goldfish, and the New
Golden Age of Software Engineering". It is the "heavier process" in the
comparison in [the run history](runs.md#the-first-run). Pare contains no text from EGM. It keeps these ideas from
it:

- reviewers that start with no memory of the conversation
- a design settled before code is written
- plain language, and critique before praise
- a written record of what was turned down and why
- a cap on how often anything is re-reviewed

And it changes these:

- it recommends an answer every time, where EGM forbids ranking options
- it batches decisions on one visual page, where EGM asks one per turn
- it runs two or three reviewers once, where a full EGM review runs about ten
  across five stages
- it writes a short brief and a short plan, with word budgets
- it shows the finished plan as a picture before anything is built
- it stops for the person twice, not after every stage

EGM is the better fit for a team that reviews design documents together. Pare
is for one or two people who need to get to a good plan quickly.

## Status

See the [release notes](../CHANGELOG.md) and
[compatibility record](harnesses.md#0150-trial-build).

What is proven where is one table, with one word for each tool:
[What has been tested](harnesses.md#what-has-been-tested). **Proven** means
several whole runs with a person, from start to the last merged phase, on
real work; **ran once**, one such run; **loads**, the tool lists Pare's
skills and built a page, and nobody has finished a run in it.

- **Proven in the Claude desktop app:** about twenty-eight runs on real
  work, more than 120 phases, on four models. Medium jobs with two
  reviewers and large ones with three. A trial phase before the build. The
  wording section, the shipping line and the release route as a decision.
  The look as the first decision, in pictures, and the stop after the first
  real screen. Pictures sent into the chat with the page under them: every
  page in five runs answered from the page. A model suggested per phase,
  and phases marked to run side by side. The tuning phase. Handing a phase
  on. Closing a run. A run started from inside another.
- **Proven in ChatGPT desktop:** two full runs on real work — a four-phase
  phone feature (November 2026) and a seven-phase web/video feature (December
  2026, 0.12.0) exercising the maintained `build_page.py` widgets, `run.json`
  across 52 revisions, fresh reviewers, and Phase 7 closeout. See
  [validation details](codex-validation.md).
- **Proven in Antigravity:** two full runs on real work on Gemini models — a
  two-phase phone feature (November 2026) and a four-phase look-first
  redesign (December 2026, 0.12.0) with the new `today.json` decision page,
  "Click to open" artifact cards, parallel Phases 2 & 3, and a Phase 4 cold
  fresh-eyes trial that caught and fixed three real majors.
- **Loads in Claude Code in a terminal:** a dry run with nobody there went
  from `/pare:start` to an accepted go-ahead on 29 November 2026. Nothing
  was built.
- **Loads in Codex CLI and OpenCode:** Codex CLI ran the decide stage once,
  unattended, up to the built page. OpenCode built a full two-phase run on
  Pare itself (`blind-review`) and ran a standalone live `pare-trial` on a
  phone app (6/6 real bugs reproduced).
- **Checked by a tool:** NVIDIA's SkillEvaluator loads every skill in six
  agent tools and passes each skill's security scan. One live trial was too
  small to measure anything.
- **Not yet proven on a real run:** the session where the plan was agreed
  handing every phase on when each one reports back. Two of the four runs
  after 0.9.10 started every phase from a button there, and one of them
  also merged from there; in the other two, 12 of 14 starts were typed.
  The rules 0.10.0 adds for this are not yet tried on a real run:
  repeated batches handed on from a recipe, a phase waiting on a look or
  a yes still ending with something to press, and handing on in a
  terminal. A model stepped down when one has
  run out. A skill stopping when the shared rules are missing. A dropped
  phase in the ChatGPT record. `/pare:status`, used twice. The
  `Pare models` setting. Amending or replacing a run. A whole run in a
  terminal. The note box under Today (0.11.0) when the picture is wrong.

What goes wrong on each real run is fed back in here; see
[Contributing](../README.md#contributing) to report yours.
