# Check: launch plan

Three reviewers with no memory of the conversation read the plan once, on
Fable 5.2, the strongest model this harness offers: code-truth, build-ready
and smaller. All three said "ready after fixes". Build-ready returned a full
list and said it had left three findings out, so it read the whole revised
plan once more.

## Fixed

1. **Private run names would have gone public through the history**
   (code-truth, build-ready). `look.md` and `reading-list.md` named the four
   runs. Both now number them, and the plan carries a rule and a check for
   every pull request, since deleting a file later hides nothing.
2. **The new table would have called the ChatGPT run whole when the record
   said it was not seen to finish** (build-ready, code-truth). Looked up: its
   fourth phase merged on 18 November. Phase 3 now brings the record up to
   date, so "ran once" is true and written down.
3. **The dry run's job was one Pare is told to turn away as small**
   (code-truth, build-ready). The first message now asks for a real choice
   and says "medium"; a "small" sizing is a finding, not a pass.
4. **A fault the dry run found but did not fix stopped nothing**
   (build-ready). It now holds phase 5 until Ian answers, and the run must
   reach the preview page.
5. **Phase 1 wrote a row into a table phase 3 then replaced, and nobody
   chose the terminal row's word** (smaller, build-ready). The word is
   "loads", written by phase 3 from one line phase 1 leaves in the plan.
6. **README claims were checked in the phase before the README was
   rewritten** (smaller). That check moved to phase 4.
7. **Batches handed on after a run closes had nothing to be looked up
   from** (build-ready, code-truth). The recipe now holds the batch order,
   the line each batch's pull request carries, and a start prompt that ends
   "report and start nothing".
8. **The session handing this run on would never have read phase 2's new
   text** (code-truth). Phase 4 now depends on phase 2, and phase 2's report
   tells that session to pull and read `shared/handing-on.md` again.
9. **Phase 5's steps after its merge had no session to do them**
   (build-ready). They are now a list done by the session that hands on,
   each on Ian's yes, and copied into the brief's outcome because the plan
   is removed at close.
10. **"Each version is named in a commit subject" was false**
    (build-ready, code-truth). The changelog now follows the version in
    `plugin.json` at each commit.
11. **The bug form lacked its name and description, and its only check
    ran after merge** (build-ready). Both are in "Wording"; the file is
    parsed in phase 3 and looked at once public.
12. **Nobody but a stranger could perform "someone reading only the
    README's first screen"** (build-ready). Ian's look in phase 4 now
    covers the README's first screen, and the README's order is stated.

Followed up from "could not check":

- The dry run's tool list lacked the tool that runs a skill, and `mkdir`.
  Added, with what to do when a tool is refused.
- Whether `--plugin-dir` wins over the installed copy is unknown. The dry
  run must show which folder its skills loaded from.
- The install record points at a 0.9.10 snapshot, while this session's
  skills loaded from the main checkout. The plan no longer leans on either.
- A one-minute recording would not fit a 4 MB image. It is now 20 to 40
  seconds, and the preview part is cut if it still does not fit.
- `playwright-core` is not installed in this repository. Phase 4 installs
  it into a temporary folder as `docs/codex-validation.md` already does.
- The stale local worktree is clean, and both `codex/...` pull requests are
  merged (checked 2026-11-29).
- "All in the Claude desktop app" was not true of all twenty-five runs: one
  was in ChatGPT and one in Antigravity. The wording now says "nearly all".

From build-ready's one re-read of the revised plan (all seven of its
earlier findings fixed):

- A fault the dry run leaves unfixed, and Ian's answer to it, were written
  nowhere phases 3 and 5 could read. Phase 1 now writes a line under each,
  and the session that hands on adds the answer.
- The plan named no other route if `--plugin-dir` loses to the installed
  copy. It now does, and failing that the phase stops and reports.
- The release title lived only in the plan, which phase 5 deletes. It is
  now in the list copied into the brief's outcome.
- Numbering the new runs 1 to 4 in `docs/runs.md` would sit beside that
  file's own "fourth run". The public docs tell them apart by kind.
- `look.md` now says what phase 2 cites it for.
- The bug form is parsed with `ruby -ryaml`; Python's standard library has
  no YAML parser.

## Your call

1. **How long the recording is** (build-ready). Ian chose "about a minute"
   on the decision page; the plan had quietly changed it to 20 to 40
   seconds. Pick: 20 to 40 seconds, because a README can only play an image
   and a minute is unlikely to fit one (estimated, not measured).
2. **Old commits name the app the runs were on** (build-ready's "could not
   check", followed up). Three commits from 17 November name it in a heading
   and a table row and link to its private issue tracker. Ian chose to
   publish the history as it is knowing about the links, not about the
   name. Pick: publish as it is; the app is public and no person is named.

## Not doing

- **Define "whole run" as start to a checked plan, as the old table did**
  (code-truth's alternative fix). The stricter meaning, to the last merged
  phase, is what a stranger would take the word to mean.
- **Check whether "Merged, start phases 3 and 4" adds anything over the
  present offer** (smaller, could not check). It does: in run 3 the present
  offer was a card and was typed over; in run 1 the same words as a button
  were pressed four times.
