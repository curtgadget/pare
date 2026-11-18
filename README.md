# Pare

Design before you build, without the paperwork.

Pare is a small set of agent skills that takes a piece of work from idea to a
checked build plan while spending as little of your attention, and as few
tokens, as it can. It is for people who want a recommendation and a picture,
not a 60-page design document and 140 questions.

You answer on one page. Every decision arrives with a recommended answer
already selected and a reason beside it, so you change only what you disagree
with.

<img src="docs/images/decision-page.png" width="700" alt="A Pare decision page: two decisions, each with a recommended option already selected and a one-line reason, a list of small choices made for you, and one button to send your answers.">

## Start here

One command starts everything. Type `/pare:start` and say what you want, in a
sentence or as a link to an issue:

```
/pare:start rethink the first-run setup; too many people quit on screen three
```

1. It looks, then shows you the decision page. Change what you disagree with
   and send. The first small choice listed is how big Pare thinks the job
   is, which sets how many reviewers read the plan. Reopen it if you
   disagree.
2. It plans, has the plan checked, and shows you the preview page. Press "Go
   ahead and build", or "Change this first" and say what.
3. It hands you a one-line prompt for each phase, such as
   `Build phase 1 of docs/pare/first-run/plan.md`. Start each phase in a fresh
   session. Where the tool can start sessions itself, a finished phase offers
   to start the next one.

For a small job it tells you to skip Pare and just build. Not installed yet?
See [Install](#install).

## How it works

`/pare:start` runs six stages in order. Each stage is its own skill, so you
can also run one alone, skip one, or replace one.

| | Command | What you get |
| --- | --- | --- |
| **Start here** | `/pare:start` | Sizes the job and runs the six stages below, in order. This is the one to type. |
| 1. Look | `/pare:look` | One picture of how things are today, with the problems marked on it |
| 2. Decide | `/pare:decide` | The decision page above. The small choices are made for you and listed, so you can object. |
| 3. Plan | `/pare:plan` | A short build plan in phases, with the exact words people will see and how the phases ship |
| 4. Check | `/pare:check` | Fresh reviewers, who have not seen the conversation, read the plan against the code once. Clear-cut fixes are applied. Only real judgment calls come back to you. |
| 5. Preview | `/pare:preview` | One page showing what will change, before anything is built |
| 6. Build | `/pare:build` | One phase per fresh session, verified against its "done when" list |
| Any time | `/pare:status` | Which phases are built, open, merged or waiting, and what to merge next. Asking "where are we?" works too. |

Status is looked up from your code host each time, so it cannot be out of
date.

It stops for you twice: at the decision page, and at the preview page. The
preview shows today and after side by side, then the phases:

<img src="docs/images/preview-what-changes.png" width="700" alt="A Pare preview page: a summary, a button saying one question needs your answer, today and after paired row by row with problems marked and each step tagged changed, moved or removed, and the build listed as three phases.">

It ends with the one part of the page drawn to stand out: anything still yours
to decide, and the go-ahead.

<img src="docs/images/preview-go-ahead.png" width="700" alt="The end of a Pare preview page: one question left by the reviewers with a recommended answer selected, a one-line recap, a ticked box to save the plan files, and two buttons, Go ahead and build, and Change this first.">

When the work is judged by how it looks, such as a redesign, the look is the
first question and every option is a picture. Pare then builds one real
screen and stops a third time for your reaction, before it builds the rest.

<img src="docs/images/look-decision.png" width="700" alt="A Pare decision about a look: three directions for a home screen, each shown as a wide picture of the real first screen, with the recommended one selected and a reason under it.">

In a terminal the pages open in your web browser, and the button copies
your answers for you to paste back. On a remote machine with no browser, Pare
asks the same questions as a short numbered list.

To try the pages without installing anything, open
[`examples/decisions.html`](examples/decisions.html),
[`examples/look.html`](examples/look.html) and
[`examples/preview.html`](examples/preview.html) in a browser.

## What happened when we used it

Pare's first real run was a four-phase feature in a web and phone app: an
interactive walkthrough for a complex editor.

- **46 minutes** from `/pare:start` to the go-ahead. About half of that was
  the person reading the two pages.
- **Three messages typed.** One was the decision page's answers and one was
  "go ahead".
- **One reviewer, four real faults**, one of which would have wiped a user's
  work. Three more things it could not confirm also turned out to be real.
- **The plan survived the build.** The builders hit 12 places where it was
  wrong or incomplete, fixed and recorded each one, and needed the person
  once.

For scale, here is the design stage of that first run beside the design stage of a
similar feature in the same codebase, done earlier with the heavier process
Pare grew out of (see [Where it comes from](#where-it-comes-from)).

| Design stage | Heavier process | Pare |
| --- | --- | --- |
| Working time | 7.3 hours | 0.5 hours |
| Times stopped to decide | 45 prompts | 2 pages |
| Reviewer runs | 28 | 1 |
| Words written to files | 39,000 | 5,900 |
| Tokens | 16 times as many | 1 |

This is one run of each, on different features, so read it as a direction and
not a benchmark. The build stages are not compared.

The second run was bigger: reworking a library of several hundred guided
exercises in a phone and web app. It became two designs, because the build
turned up a question large enough for a run of its own, started from inside
the first.

- **42 and 21 minutes** to the go-ahead, three messages typed each time.
- **Three reviewers found a fault that mattered.** Draft wording would have
  gone live to real users the next time the server restarted.
- **16 phases built in about eight hours**, each in a fresh session on a
  cheaper model. The builders recorded 15 places where the plan was off.
- **Planning was about a sixth of the tokens** for the planned work.

The third run, a five-phase feature for a folding phone, was the smoothest:
43 minutes to the go-ahead, about 14 messages for the whole build, and a
trial step on a simulator that proved the plan's own fix wrong before anyone
built it.

The fourth run failed, and it is the most useful one here. It was a
redesign of a personal site. Pare asked eleven questions. The only one about
the look came last, in words, and the answer Pare had pre-selected was to
let a design tool choose at random. Five phases were built before the person
saw a single screen, and they hated it. The reviewers had passed the plan,
correctly: it could be built. Nobody had asked the only question that
mattered in a way that could be answered.

Six more runs followed in two days, five in Claude and one in ChatGPT. The
look-first path, written after that failure, ran three times. Twice the
pictures were made from real material, and it worked: one person overrode
Pare's pick after seeing them. Once the look was a painted one and the
pictures were line sketches, and it did not: the real look was found later,
in a design tool, after two phases had been built. That run was planned
three times.

The second run also showed where Pare was thin. The person typed about 80 messages during
the build, and some 35 of them only moved the work along: merge this, it is
merged, start the next phase. Pare had chosen how the work would ship as a
small detail, and the person reversed it six phases later. The second design
ran its reviewers on the cheaper model without saying so. Each of those is
now a rule below.

## The rules, and what is behind them

All of them are in [`shared/rules.md`](shared/rules.md). Each one comes from
something we measured or something that went wrong.

| Rule | Where it comes from |
| --- | --- |
| Every question comes with a recommended answer and a reason | Asked one at a time with no recommendation, 134 of 144 prompts were answered with the first option, usually within a minute |
| Decisions are batched on one page | Every single prompt makes the model re-read the whole conversation |
| Small choices are made for you and listed | Most of those 144 prompts had one sensible answer |
| Picture first, plain words, short turns | The person nearly gave up twice on walls of text |
| Fresh reviewers run once | Re-checking one plan found 12, then 19, then 22 problems. More passes find more; they do not converge. |
| Reviewers' hunches get followed up | Three of seven fixes in the first run came from things a reviewer could not confirm |
| Options are checked against the code before they are offered | One option on the first decision page could not be built as described |
| The words people will see are decided in the plan | Wording took 17 rounds of approval under the old process, and a cheaper model reproduced the plan's wording exactly |
| The plan says how phases ship | Phases stacked on each other's branches hid a failing check until late |
| A chat reply that skips the page takes the recommended answers, and says so | The app's own "go ahead" button bypassed the page's question |
| How the work reaches people is always the person's decision | Pare picked an update route as a small choice. Six phases later the person reversed it, after work had gone into making that route possible. |
| The size of the job is on the decision page | Told to announce it in chat, the model skipped it in three runs out of three |
| Reviewers' model is named in every call | A design started from a build session ran its reviewers on the builder's cheaper model |
| A phase that waits on someone says where their answer is written down | A review form whose starting value read "approved" could not tell an answer from silence |
| Handing a phase on is the start prompt, not a retelling | Seventeen hand-over notes averaged 390 words each, retelling the plan from memory |
| Work done many times over gets a recipe, not phases | Converting the rest of the library ran in one ever-growing session and cost almost as much as all 16 phases |
| A choice about a look is shown as pictures, and comes first | A redesign's direction was question 11 of 11, described in words. It was accepted on trust in five minutes and hated five phases later. |
| Pare never hands a decision to chance or to another tool | Its pre-selected answer to that question was to let a design tool draw the look at random |
| Work judged by looking stops after one real screen | The reviewers could say the plan was buildable. Only the person could say whether they liked it, and nobody showed them. |
| A release step must have been done here before, or be marked untried | A plan told the person to check a test update that no phone was set up to receive |
| Where a run stands is looked up, never saved | "What phases are left?" and "what order do I merge these?" were asked in every run of three or more phases. Each session's own idea of the run was a copy, and the copies were stale. |
| A painted or illustrated look is chosen from a real mock-up | A look chosen from line sketches was rebuilt twice after the person made a real mock-up elsewhere. Where the pictures were real frames and real art, the same page worked. |
| Look-first plans end with a tuning phase | Six rounds of reactions fed into one finished phase's session cost more than any phase, and collided with the two phases still building |
| A job is large only if it touches data, money, sign-in or something hard to undo | Eight runs in a row were sized large, including a two-phase tidy-up, so the size meant nothing |
| Pictures from a build go in the chat or the pull request | Screenshots saved into run folders put 45 MB into one repository's main branch |
| A build note is only for what a later phase needs | One plan grew to 9,400 words and 38 notes, and every fresh session read all of it |
| Changing direction either amends the run or replaces it | "Should we replan here, or start fresh?" had no answer, and one feature ended up with three run folders |
| The plan suggests a model for each phase | Left unset, build sessions ran on the planning model at about twice the cost, until the person asked by hand |
| Once the build is done, keep the brief and any durable run ledger | Two runs left 26 files and half a megabyte behind, half of it pages that could be rebuilt, and a finished plan reads as current to whoever finds it |

## Install

Pare includes eight skills plus shared rules, reviewers and page templates.
Install the whole plugin so those files stay together.

### ChatGPT desktop and Codex

Use a local project chat with file access and Python 3 available. Pare reads
your project and runs a small Python script to build its decision pages. Its
manifest requires a local executor, so use a local session rather than a
cloud-only chat. Check Python first with `python3 --version`.

**With the Codex command line**, add the marketplace and install Pare:

```sh
codex plugin marketplace add curtgadget/pare
codex plugin add pare@pare
```

These are Codex's plugin commands; see the
[command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli#codex-plugin).
If your CLI does not recognise `plugin`, update it before continuing.
For a private repository, Git on your machine needs access to it.

If `codex` is not on your PATH and you use ChatGPT desktop on macOS, its
bundled CLI is another option. With ChatGPT installed in `/Applications`,
the same commands are:

```sh
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add curtgadget/pare
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add pare@pare
```

**Or upload a plugin archive in ChatGPT desktop**, if your app offers
archive uploads. Clone the repository and
build the archive with Python 3:

```sh
git clone https://github.com/curtgadget/pare.git
cd pare
python3 scripts/pack.py --target openai --output /tmp/pare-pack
```

In ChatGPT, open **Plugins → Add → Upload plugin archive** and select
`/tmp/pare-pack/pare-openai.zip`. Upload the generated plugin archive,
which contains the manifests and supporting files.

After installing, open a new local project chat. Pick `pare:start` from the
available skills, or ask for Pare by name:

> Use Pare to plan a better first-run setup for this project.

For a CLI installation, check that Pare is installed and enabled with:

```sh
codex plugin list --marketplace pare --json
```

The `installed` array should include `pare@pare` with `enabled: true`.
If you used the bundled command above, use that same full path here.

**Updating an existing install:** refresh the marketplace, then install the
current Pare package and check its reported version:

```sh
codex plugin marketplace upgrade pare
codex plugin add pare@pare
codex plugin list --marketplace pare --json
```

For an archive install, update your repository checkout, rebuild
`pare-openai.zip` and upload the new archive. Open a new local project chat
after either update so the new skills load. An existing chat may still be
using the previous version.

**What you will see:** Pare keeps the same card layout and recommendation
badges across Claude and ChatGPT. Where the app provides inline HTML and a
chat submission bridge, answer on the page; the host may ask you to confirm
sending the answer. In a terminal, open the generated page in a browser and
paste the answers back. With no browser, Pare uses a numbered list in chat.
The full plugin includes the templates and scripts these pages need.

### Claude Code

```sh
claude plugin marketplace add curtgadget/pare
claude plugin install pare@pare
```

Start a new session afterwards so the commands load.

### OpenCode and compatibility

See [the harness guide](docs/harnesses.md) for OpenCode installation,
platform details and dated test evidence. ChatGPT/Codex has been used for
planning, decision and preview submissions, and multiple build phases. A
complete end-to-end run of the workflow added in 0.8.0 is still unproven; individual
page and automated checks do not establish that on their own.

## While a run is going

[Start here](#start-here) covers beginning a run. This is what happens after.

Each piece of work gets its own folder, `docs/pare/<short-name>/` by default.
While the build is going it holds the plan and the notes a fresh session
needs. When the last phase is built, Pare closes the run: it adds the outcome
to `brief.md`, the record of what was decided and what was turned down, and
removes the temporary planning files, which are by then out of date. In
ChatGPT/Codex, `run.json` is also kept so release holds and monitoring
obligations survive closing the plan. Everything removed is still in version
control history. To pick a run up again, run `/pare:start` on the
same work. To see where it stands, run `/pare:status`.

Any stage also works alone. `/pare:decide` is useful whenever several
decisions need your answer at once, and `/pare:check` will read any plan.

If you change your mind once the build has started, say so. Pare either
amends the run in place, when what is built still stands, or closes it as
"replaced by" and starts a new one that keeps your earlier answers.

## ChatGPT and Codex runs

Here Pare also keeps a small `run.json` beside the plan, so a fresh chat can
check phase pull requests, branches, tested commits and release holds
against current facts. Ready for review, allowed to merge and ready to
release are kept apart: a finished pull request can be ready for review
while its release is held. This record has not yet been through a whole run.
`/pare:status` works here as everywhere, and where the record and the code
host disagree, the code host is right.

Decision and preview pages share the original Pare design with Claude.
ChatGPT adds saved-choice restoration and submission through its chat bridge,
with a copy fallback if submission is unavailable. A **Start phase N in a fresh chat** action sends
a request back to the current chat. The agent creates the new chat only after
your explicit request, carrying the plan location and chosen build model.
The originating chat can continue monitoring an authorized deployment.

See [the Codex workflow](shared/codex.md) for ledger commands and recovery,
and [compatibility checks](docs/codex-validation.md) for what is tested.

## Which model to use where

Planning is a small part of a run's cost and most of its judgment. Building is
most of the cost and, with a clear plan, the least judgment. In the first run
planning was about a tenth of the tokens, and in the second about a sixth.

| Stage | Model | Why |
| --- | --- | --- |
| Look | Any capable model | It gathers and draws |
| Decide, Plan | The strongest you have | What to recommend, and being right about the existing code |
| Check | The strongest you have, for the reviewers | They are the safety net |
| Build | The plan suggests one for each phase | The strongest where a phase sets a look or carries the riskiest assumption, a cheaper one where the plan leaves little to judge |

We tested this once. A mid-tier model built a phase from an existing plan as
well as the strongest model did. Given the planning, it followed every step of
the process, but its plan drew about three times as many reviewer findings.
The reviewers caught them, which is why they stay on the strongest model
whatever the session runs on. [`docs/harnesses.md`](docs/harnesses.md) has the
detail.

The second run did the same thing for real: 16 phases built on a mid-tier
model from plans checked by reviewers. One catch: a session started by another
session usually inherits its model, so a design started from inside a build
runs on the builder's model unless you choose otherwise.

Later runs showed the other side. Phases that set a look, built on the
strongest model, cost between two and ten times what mechanical phases cost
on a mid-tier one, and nobody had chosen that. So the plan now suggests a
model for each phase, and the preview page shows them where you can change
them. `Pare build model` still sets one model for everything.

## When not to use it

- **Small jobs.** If it fits one sitting and involves no choice a user would
  notice, just build it. `/pare:start` will say so.
- **Emergencies.** Fix first, design after.
- **A video, an illustration, a piece of music.** Pare now handles work
  judged by looking when it is a product screen or a site: it shows
  directions as pictures and stops after one real screen. For work that is
  only a look, with nothing to plan or check behind it, make rough versions
  and react to them.
- **Harnesses without subagents.** The check needs a reviewer that has not
  seen the conversation. Without one, Pare skips the check and says so.

## Settings

Optional. Put one line per setting in `.pare/config.md` at the project root,
or in the project's `CLAUDE.md` or `AGENTS.md`, or in the message that starts
the run.

```
Pare folder: docs/design
Pare reviewers: code-truth, build-ready, smaller, release-safety
Pare reviewer reading: docs/SAFETY.md, docs/copy-rules.md
Pare reviewer model: opus
Pare build model: sonnet
Pare surface: file
Pare plan view: text
Pare keep: all
Pare budgets: reviewers 2; plan words per phase 400
```

The full list and the defaults are in [`shared/rules.md`](shared/rules.md).
Prefer text to pages? `Pare plan view: text` summarises the plan in the chat
with the same go-ahead question.

## Making it yours

Pare is meant to be taken apart.

- **Add a reviewer.** Write a subagent that follows
  [`shared/reviewer-contract.md`](shared/reviewer-contract.md) and add its
  name to `Pare reviewers`. A project-level agent works; it does not have to
  live in this plugin.
- **Replace a stage.** Each stage reads and writes plain files in the run
  folder (listed in `shared/rules.md`). Any skill that leaves the same files
  behind can stand in for it.
- **Change the pages.** The decision page and the preview page are one
  self-contained file, [`templates/page.html`](templates/page.html), filled
  from a small JSON file by [`scripts/build_page.py`](scripts/build_page.py).
  Pass `--template` to use your own.
- **Run somewhere else.** What differs between harnesses (how a page is shown,
  how answers come back) is kept in
  [`shared/surfaces.md`](shared/surfaces.md).

## Layout

```
.claude-plugin/   Claude Code plugin and marketplace manifests
.codex-plugin/    ChatGPT and Codex manifest (.agents/plugins/ is its catalog)
plugin.json       the portable manifest
adapters/         installers for harnesses with no plugin format (OpenCode)
docs/             how Pare runs in each harness, and this page's images
skills/           start, look, decide, plan, check, preview, build, status
agents/           the three built-in reviewers
shared/           house rules, reviewer contract, surfaces, the ChatGPT guide
templates/        the page behind the decision page and the preview page
scripts/          build_page.py, pack.py, screenshots.py (Python standard library only)
examples/         sample data for the pages, and the pages built from it
```

## Working on Pare

```
python3 scripts/build_page.py examples/decisions.json examples/decisions.html
python3 scripts/build_page.py examples/preview.json examples/preview.html
python3 scripts/build_page.py examples/look.json examples/look.html
python3 scripts/screenshots.py
claude plugin validate .
```

`screenshots.py` remakes the images on this page from the example data, and
needs Chrome or Chromium. An installed copy of Pare is a snapshot: after
changing files here, raise the version in the three manifests and run
`claude plugin update pare@pare`.

## Where it comes from

Pare grew out of using Google's
[Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model)
(EGM), which builds on Dave Rensin's article "Elephants, Goldfish, and the New
Golden Age of Software Engineering". It is the "heavier process" in the
comparison above. Pare contains no text from EGM. It keeps these ideas from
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

Version 0.9.2.

- **Proven in Claude Code:** nine runs on real work, more than 50 phases,
  on three models. All three reviewers. A trial phase before the build.
  The wording section, the shipping line and the release route as a
  decision. The look as the first decision, in pictures, and the stop after
  the first real screen. Handing a phase on. Closing a run. A run started
  from inside another.
- **Observed in ChatGPT/Codex:** one run of four phases, with three fresh
  reviewers and both pages answered in the chat, before the saved record
  existed. See [validation details](docs/codex-validation.md).
- **Loads and runs one stage:** OpenCode.
- **Not yet proven:** `/pare:status`. Asking for a real mock-up before
  planning a painted look. The tuning phase and its list. A model suggested
  per phase. Amending or replacing a run. The saved record in ChatGPT.
  Medium jobs with two reviewers, which the old sizing words never chose.
  A whole run in a terminal.

What goes wrong on each real run is fed back in here.

## Licence

Apache 2.0. See [`LICENSE`](LICENSE).
