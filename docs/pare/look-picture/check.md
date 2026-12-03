# Check: the picture of today

Reviewers: `code-truth` and `build-ready`, run once in parallel on Opus 5.5
at extra high effort. Fable 5.2, the strongest model here, was at its usage
limit until 2026-12-04, so Opus 5.5 stood in, as Ian asked for any task
needing the strongest model. `build-ready` said it had left findings out,
so it was sent back once over the whole plan.

Verdict: ready after fixes. Every finding was checked against the cited
file and held. One thing is Ian's call.

## Fixed

- The guide's pictures could not be remade: `screenshots.py` builds the
  decision shot from a copy in a temporary folder, where `today.json` is
  missing, and stops. It is now in phase 1's files. (code-truth, build-ready)
- The README recording clicked its first decision without scrolling, in a
  600 px window that Today now fills. `recording.cjs` is in phase 1's files,
  and its answer text is checked. (code-truth, build-ready)
- Preview cannot take `today` as a path: its builder wants a list of steps.
  Phase 2 now copies the steps, joining several problems on one step.
  (code-truth, build-ready)
- Picture A would be minutes back up the chat by the time the page appeared.
  Decide now sends it again with any option pictures; a look decision's
  options letter from B. (code-truth, build-ready)
- Phase 3 had a phase session merging into `main`, tagging and publishing,
  which the build stage forbids. Those steps moved to the session that hands
  the phases on, on Ian's yes there. (build-ready)
- The widget check named nobody to press the button. A builder now shows the
  fragment and puts the browser checks' screenshot in the pull request;
  sending from a widget is first done in Ian's run. (build-ready)
- The today page would have carried a note box that sends nothing. It now
  has none, and its browser check says so. (build-ready)
- Changing the run-folder table would have left `look.md` behind when runs
  close. The row now names both. (build-ready)
- The release check read the local folder, not the release. It now installs
  in an empty `CLAUDE_CONFIG_DIR`, as for 0.10.0. (build-ready)
- Phase 3's close could only reach the branch through a merge it may not
  make. It now commits straight onto the branch, and the verdict row is
  pushed there first. (build-ready, re-check)
- The unattended run's request could be sized small and skip the look. It
  is now a medium job with real choices, re-run if sized small.
  (build-ready, re-check)
- Whether a new session reads Pare from the checkout (the guide says an
  installed copy is a snapshot) is now checked before Ian's run; the
  unattended run must show skills read from the worktree. (both, could not
  check; `claude plugin list` here says "Read from: /Users/curtgadget/dev/pare")

## Your call

- Who merges each phase into the held branch `pare/look-picture`. The
  hand-on rules say a merge into anything but the main branch is not the
  home session's to make (`shared/handing-on.md:70-76`). (build-ready)

## Not doing

- Checking hand drawings or screenshots. They stay rare, and a row of steps
  carries the key either way.
