# The picture of today

## What and why

The look stage's picture of how things work today is undersold. It appears
once, mid-turn, and the decision page lands under it about five minutes
later. Its numbered marks have no explanations: the lines meant to explain
them were written in 0 of 30 looks between 14 November and 2 December, and
nothing checks the picture. So the work is: the look records today as data
(steps, and each numbered problem with what is wrong and its evidence); the
decision page opens with a "Today" section drawn from that record, each
problem explained beside its step and accounted for by a decision, a choice
made for you, or "not in this run"; a note box lets the person say the
picture is wrong; and the same picture still appears in the chat when the
look finishes. The evidence is in `look.md`.

## Decisions

| Decision | Answer | Decided by |
| --- | --- | --- |
| Where the picture is put in front of the person | On the decision page, and in the chat as soon as the look is ready | Ian, 2026-12-03, on Pare's pick |
| What the picture is made of | Steps drawn by the page, each problem explained beside its step; a hand drawing or screenshots go above the page only when a row of steps cannot carry the subject | Ian, on Pare's pick |
| How problems tie to decisions | Every problem is accounted for: each decision names the problem it answers, Today says where each problem is dealt with, and the builder refuses a page that leaves one out | Ian, on Pare's pick |
| How the person says the picture is wrong | A note box under Today, sent with the answers; the record is corrected and only the decisions the correction touches are asked again | Ian, on Pare's pick |
| How this reaches people | Held on one branch until Ian has done a run with it, then released before the announcement | Ian, on Pare's pick |
| Who merges each phase into `pare/look-picture` | The session that hands the phases on, on Ian's yes there; the hand-on rule against merging into a branch other than `main` is set aside for this branch only | Ian, 2026-12-03, on the preview page, on Pare's pick |
| Ian's run on the branch | Good. A look-first run on real work in the desktop app, with Pare read from the branch: the picture of today showed in the chat when the look finished, the decision page opened with Today, picture A was sent again just above it, and the chat line named the worst problem. The decision page still refers to a picture above it for screenshots and option pictures, which Ian finds acceptable. Nothing to fix before release | Ian, 2026-12-03 |
| Size | Medium: two reviewers read the plan once | Pare |
| The look's record | One data file, `today.json`: steps, and numbered problems with what is wrong, evidence, and checked or not. Replaces `look.md`. Named so it is not confused with `examples/look.json`, the example of a decision about a visual style | Pare |
| The chat line with the decision page | Names the worst problem | Pare |
| Budget | Today holds at most 8 steps and 7 problems, each explained in about 25 words; the builder warns past that | Pare |
| Version | 0.11.0 | Pare |
| README recording and guide pictures | Remade from the new example page, still 20 to 40 seconds and under 4 MB | Pare |
| Preview page | Keeps its design; takes its "today" steps from the same record | Pare |
| Screenshots | Still sent into the chat above the page, lettered; Today names the picture and carries its key | Pare |

## Turned down

- **A third stop after the look.** A third answer in every run, against the
  house rule of two, and the decision page could only start after it.
- **Only better framing in the chat.** The look is already told to write
  its lines under the picture, and did so in 0 of 30 runs.
- **On the decision page only, with nothing early.** Leaves the person
  nothing to read during the five-minute wait.
- **A hand drawing every time, with a checked key.** A screenshot cannot be
  checked, and the drawing costs the same effort as today.
- **Problems linked to decisions only where it helps, or not at all.** A
  problem the look found could be dropped without anyone seeing it.
- **A box that must be ticked to say the picture is right.** A box that is
  always ticked is a stop for a yes.
- **Merging to main phase by phase, or releasing after the announcement.**
  The first would change Pare under this week's testers part-built; the
  second would launch with the picture still undersold.

## Not doing

- Changing how decisions themselves look or are answered.
- Changing the preview page's design.
- A picture for the build stage or for phase reports.
- Checking hand drawings or screenshots beyond what Today says about them.

## How we will know it worked

- On Ian's next run, the decision page opens with Today, every numbered
  problem has its line and its evidence, and each one says where it is dealt
  with.
- The builder refuses a decision page whose Today has a problem with no
  explanation, no evidence, or nowhere it is dealt with.
- The picture also appeared in the chat when the look finished, before the
  page.
- The note under Today comes back in the answer text when something is typed
  in it.

## Outcome

2026-12-03. The look now records today as `today.json`, which the page
builder draws and checks. The look shows that picture as soon as it is
ready, and the decision page opens with it: each numbered problem sits
under its step with its evidence, says where it is dealt with, and a page
that leaves one out is refused. A note box under it lets the person say the
picture is wrong. Built in curtgadget/pare#8 (the page) and #9 (the
stages), held on `pare/look-picture`, and brought to `main` as 0.11.0 by
the pull request from that branch.

Changed during the build:

- The changelog entry was headed "0.11.0 (unreleased)" in phase 2, since
  the release date is only known at the tag. The session that hands on
  sets it then.
- Sending answers from the chat widget was first tried for real in Ian's
  own run, not in phase 1, because a build session cannot see or press its
  own widget.
- Ian's run found the decision page still refers to a picture above it for
  screenshots and option pictures. He judged that acceptable; nothing was
  changed for it.

Waiting outside the run: the merge into `main`, the `v0.11.0` tag and the
release, on Ian's yes; then Ian's Pare folder goes back to `main`.
