# What happened when we used Pare

Every real run of Pare, what went wrong, and the rule each failure produced.

## Reviewing the built change

The [0.14.0 integration PR](https://github.com/curtgadget/pare/pull/24)
passed its tests and focused walkthrough. Independent review then found
four issues in token counting, finish handoff and routing known fixes.
The [run record](pare/run-efficiency/brief.md#outcome) documents the fixes
and recheck. This prompted [phase code review](guide.md#phase-code-review).
That single review gives us no measurement of typical per-phase overhead.

## Feedback from an adapted review

In [issue #16](https://github.com/curtgadget/pare/issues/16), a local
database owner could perform an operation that the production account
couldn't. After the failure, the same agent used adapted Pare reviewer
instructions to investigate and implement the fix. The reporter never ran
the published plugin. We track this separately from Pare runs and fresh
reviews. It prompted the [deployment checks](guide.md#deployment-checks)
in 0.13.0.

## The first run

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
Pare grew out of (see [Where it comes from](guide.md#where-it-comes-from)).

| Design stage | Heavier process | Pare |
| --- | --- | --- |
| Working time | 7.3 hours | 0.5 hours |
| Times stopped to decide | 45 prompts | 2 pages |
| Reviewer runs | 28 | 1 |
| Words written to files | 39,000 | 5,900 |
| Tokens | 16 times as many | 1 |

This is one run of each, on different features, so read it as a direction and
not a benchmark. The build stages are not compared.

## The fourth run

The fourth run failed, and it is the most useful one here. It was a
redesign of a personal site. Pare asked eleven questions. The only one about
the look came last, in words, and the answer Pare had pre-selected was to
let a design tool choose at random. Five phases were built before the person
saw a single screen, and they hated it. The reviewers had passed the plan,
correctly: it could be built. Nobody had asked the only question that
mattered in a way that could be answered.

## The other runs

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

Six more runs followed the fourth in two days, five in Claude and one in ChatGPT. The
look-first path, written after the fourth run failed, ran three times. Twice the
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

Ten runs between 21 and 23 November, 38 phases in Claude, were read back
for how one phase led to the next. The person still typed "merged, start
the next" twenty times, and each new phase started under whichever session
they typed it into: eleven times the one where the plan was agreed, nine
times a phase. Sessions ended up nested five deep. The button that merges a
phase and starts what follows was offered in two phases. In most of the
others someone else had to approve the work first, so the offer was left
out and nothing was left to press. All the while, the session where the
plan was agreed was being told each time a phase reported. It answered with
a status paragraph, forty times, and offered nothing.

The four runs after 0.9.10 were all in the Claude desktop app, by one
person, on a phone app and its site. The design half held. All eight pages,
four decision and four preview, showed in the chat and were answered from
the page, and the reviewers ran on the strongest model every time. Start to
go-ahead took 32, 35 and 66 minutes in three of them, the longest with the
look reworked twice. In the other the page was ready in 43 minutes and the
go-ahead came 48 minutes later.

The build half still leaked. Of 23 times a next phase or batch started, 12
were typed by hand. Two runs started every phase from a button, 5 and 4
times. The run with repeated batches was typed all 10 times, 7 of them
"merge N, start the next" for a batch: a batch is not a phase, so the rules
for handing on did not apply. In that run, five reports from phases waiting
on the person's look or on someone's yes drew paragraphs and a table, and
nothing to press. In three of the four the look was answered in the phase's
own session while the next phase started from another, so the person
answered twice or the answer was relayed. Release steps broke in two. A
tester build took four tries (the wrong checkout, an archive over the upload
limit, the order of a project file, a build number the phone already had),
and its checklist did not say how the build reaches the phone. An
over-the-air update was refused for a file limit that an earlier run had
pushed the app over. Each of these is now a rule below.

In three of the four, the session where the plan was agreed also ran out of
room, after about 3.7, 6 and 16 hours, and carried on from a summary. It
holds the design, every phase report, the checks after each deploy and then
the release. So far that is a cost and not a failure, and it has no rule
yet.

## Which model to use where

The table in [the guide](guide.md#which-model-to-use-where) comes from these runs.

We tested this once. A mid-tier model built a phase from an existing plan as
well as the strongest model did. Given the planning, it followed every step of
the process, but its plan drew about three times as many reviewer findings.
The reviewers caught them, which is why they stay on the strongest model
whatever the session runs on. [`harnesses.md`](harnesses.md) has the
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

## The rules, and what is behind them

The ones every stage follows are in [`shared/rules.md`](../shared/rules.md).
The rest are in the skill for the stage they govern. Each one comes from
something we measured or something that went wrong.

| Rule | Where it comes from |
| --- | --- |
| [Reuse verification steps per product](guide.md#reuse-verification-steps) | One device build took four tries. Another run lost 30 minutes to a browser the tester could not use. Preserve the setup that worked and check it again in the current environment. |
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
| In Claude, pictures go into the chat and the page goes under them | Of 22 pages in 11 design runs, six showed in the chat. A rule sent the rest to a web browser because their pictures were large, by four different routes, and the person had to ask for the page again in several runs. The first fix, sending the page as a file, failed its own test: it arrived as a small card that showed nothing until clicked. |
| A page is the last thing shown, with a line or two under it | Pages were followed by long closing messages, and what the person saw on returning was the text and a button |
| A waiting page never has a button that answers for you | Twice the person pressed "All your picks" under a page they had not yet seen, then had to stop the run and answer properly |
| A plan that relies on data already recorded traces who records it | A view was planned on "the evening check-in already asks for energy". The step that asks it only runs with Health sleep sync on, and never on a backdated check-in, so most people would have seen an empty view. Look and the code-truth reviewer both took the claim on trust. |
| A phase that reads recorded data is checked through the real path that records it | That view's tests passed on rows written straight into the database, so nothing showed that the data would never arrive |
| A dropped phase stays in the record, with its reason | When that phase was dropped in review, the ledger had no state for it. The phase was deleted and the rest renumbered, and its history went with it. |
| The plan marks phases that can run side by side, and sessions offer them | In three runs the person asked five times what else could start while a phase waited on a merge or a deploy, and was running phases in parallel by hand |
| A model that has run out is stepped down, not asked about | Twice the preview's "Change this first" was used only to say the strongest model had hit its usage limit, which cost a second round of the page each time |
| [One approval can cover running checks, one unchanged PR and the named next phases](guide.md#merging-while-checks-run) | In two runs, ten of the person's sixteen messages were "merged, start the next". The home session can keep watching when only CI remains. |
| One session hands a run's phases on, and a phase never starts the next | In ten runs each next phase started under whichever session the person typed "merged, start the next" into, eleven times the one where the plan was agreed and nine times a phase. Sessions ended up nested five deep. |
| The session that hands on acts on every phase's report | It was told forty times that a phase had reported, and offered nothing. The person came back and typed. |
| Where the merge cannot be offered, the phases it would start are offered anyway | The merge button was offered in 2 of 38 phases. Most of the rest waited on someone else's yes, so the offer was left out and nothing was left to press. |
| With nothing to offer, a report gets one line | Those forty reports drew about 4,800 words of status, retelling what the phase had just said |
| The first phase is offered once, with a brief that says where the plan is | In six of ten runs the offer was made twice within seconds. The first relied on the new session being cut from the plan's branch, and the app cuts it from the main branch. Once the person had already taken the first. |
| A phase commits, pushes and opens its pull request without asking | Four phases stopped to ask, and the person asked back why |
| Outside Claude Code, reviewers are general helpers told to read the reviewer file | In Antigravity, helpers built from the reviewer files' headers crashed, because those headers name Claude Code's tools |
| In Antigravity, Pare opens the page in the built-in browser itself | The page arrived as a card; the person found it easy to miss and had to click it to see anything |
| A skill stops if Pare's shared rules are missing | In a test sandbox that held only the skill's own folder, the agent looked for the rules, hid the error, and wrote the plan without them, never saying so |
| Once the build is done, keep the brief and any durable run ledger | Two runs left 26 files and half a megabyte behind, half of it pages that could be rebuilt, and a finished plan reads as current to whoever finds it |
| Repeated batches are handed on like phases, from the recipe | In the run with repeated batches, all 7 batch starts were typed as "merge N, start the next". A batch was not a phase, so the rules for handing on did not apply and nothing was offered. |
| A phase that waits on a look or a yes still ends with something to press, a button before a card | In one run, 5 reports from waiting phases drew paragraphs and a table and no offer. Across the four runs after 0.9.10, 12 of 23 starts were typed. A card for a new session cannot be seen from a phone; a button can. |
| A look is answered once, in the session that hands on | In 3 of those 4 runs the look was answered in the phase's own session and the next phase started from another, so the person answered twice or the answer was relayed |
| A plan says how a test build reaches a real device, and which release routes a change has not been tried against | Release steps broke in 2 of those 4 runs. A tester build took four tries, and the person had to ask "is this a simulator walk or my real device?". An over-the-air update was refused for a file limit that an earlier run had pushed the app over. |
| An offer to start a phase says when it starts a helper, and a session promises to hand on only for the phases it starts | In a dry run in a terminal with nobody there, the session offered to start phase 1 "as a separate session" and promised to act when it reported back. There it could only start a helper inside itself, which the person cannot open, and a phase started by pasting the start prompt never reports back to it. |
| The look's picture is a record the page draws, and it opens the decision page with every numbered problem explained and accounted for | In 30 looks between 14 November and 2 December, the lines meant to explain the picture's numbered marks were written in none. The decision page arrived under the picture a median of about 5 minutes later, and nothing checked the picture. |
| Standalone `pare:trial` ends with one recommended next move, batches UI actions, and stays on the session's provider when no reviewer model is set | The first live standalone trial on a phone app found 6/6 real bugs with zero code leakage, but took 68 minutes (296 tool calls, one Maestro invocation per tap), hit an `invalid x-api-key` error guessing a model from another provider, blended a user-flagged requirement into the tester's list, and ended with no suggested next step. |
| The caller starts the app and names the working browser or simulator driver before spawning the cold tester, and stops a hung tester after several minutes without rounding it up to a pass | On a seven-phase Codex run, the cold tester started the dev server itself, tried an unavailable browser tool, and hung for 30 minutes on Chrome while the parent polled `wait_agent` 23 times (even though the parent already had working Chromium). On a four-phase Antigravity run where the parent booted the simulator first, the cold tester read zero repo files and caught 3 real majors in 39 minutes. |
| `run_state.py validate` accepts a closed run whose `plan.md` was removed once `brief.md` has an `## Outcome` | On the seven-phase Codex run, removing `plan.md` at closeout made `run_state.py validate` fail with `No such file or directory`, forcing a temporary checkout of `plan.md` from git history just to validate `run.json`. |
| "Go ahead and build" and a confirmed merge start the next unblocked phase(s) immediately in harnesses that can open a visible session; terminal harnesses still hand over the start prompt | On the four-phase Antigravity run and seven-phase Codex run, the person had to confirm a second time after go-ahead and after every merge (3 extra turns in Antigravity, 5+ handoff cards in Codex) even though "Go ahead and build" and "Phase N merged" already meant start what comes next. |
| In the Claude desktop app, the wait for checks stays in the turn that got the yes | Two yeses covered a merge and the next phase. The first wait ran in the background. The merge went through, but the app refused to start the phase from the wake-up, and it waited 30 minutes for a second yes. The second wait stayed in the turn and the phase started. |
| A pull request the person merged themselves is confirmed, not treated as closed | Across three runs and the start of a fourth, the person merged 20 of 21 pull requests. One landed seconds before the approved merge, and the checker called it "closed or draft". In another run, Pare called a merged pull request unmerged in three messages. |
| A reviewer must be able to run Git, or be given the diff | One phase picked a reviewer type with no shell. It could not read the diff, the review was partial, and the home session sent it back. Of the 21 phases, 16 had a Pare review and five used the project's own. |
| Closing times are looked up on the code host, not remembered | None of the 106 sessions that loaded the summary rule ran the script that makes the summary. Four home sessions noted a start time, and all four lost it when their conversation was summarized. Three later runs recorded no times at all. |
