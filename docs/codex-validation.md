# ChatGPT / Codex compatibility checks

## Observed run — November 17, 2026

One real run, a four-phase feature in a phone app, supplied five chats: one
for planning and one for each build phase. These
are one run, not five independent trials. The observations below were
collected while the fourth phase was still in progress.

- Three fresh reviewers ran on gpt-6.2-astra. Four consolidated findings were
  addressed, including draft-loss and Android Back risks. Two reviewers had
  one targeted re-check after a blocker changed the picker design.
- Decision and preview pages were presented inside ChatGPT and choices were
  recorded. This used run-specific templates; it did not validate the new
  maintained renderer end to end.
- The user authorized a fresh phase-2 chat, which was created while the
  originating chat continued deployment checks.
- Local plans/checkouts lagged merged work. The user requested a main sync,
  questioned a draft PR, and later overrode a phase-specific release hold.

Evidence: that project's planning issue, its pull requests for phases 1 to
3, and the run's own `check.md`. The fourth phase merged on 18 November
2026 (checked on that project's code host on 2026-11-29), so the run was
whole, from planning to its last merged phase: "ran once" in the
[table of what is proven where](harnesses.md#what-has-been-tested). The
project is private, so none of this is linked here.

## Shared-design review — November 17, 2026

The maintained renderer's decision page was shown inside ChatGPT. After the
shared Claude-style template replaced the separate ChatGPT styles, the user
submitted “Keep this look” and that answer arrived in the chat. The same
fragment was inspected in the bundled host wrapper in light and dark mode at
360px and 768px. This validates the decision example, not a full plan/build
run or a live fresh-chat handoff.

## Repeatable checks

Runtime scripts use Python's standard library. Unit tests exercise stale
writers, lock recovery, plan hashes, predecessor facts, independent review /
merge / release state, changed-head invalidation, pending release checks,
target evidence, merge-triggered deployments, changes to approved requirements,
guarded merge decisions, duplicate-dispatch prevention, page generation, identical Claude/ChatGPT
fragments and archive contents:

```sh
python3 -m unittest discover -s tests -v
node --check templates/page.js
```

The browser suite uses an isolated browser and a fake ChatGPT bridge. It tests
state restoration, stale/late widget state, required notes, double submission,
bridge rejection/retry, absent-bridge copy fallback, Claude's sendPrompt,
preview save/change payloads and explicit handoff requests. It checks 320px, 360px
and 736px layouts with fixture host styles. It never sends a real message.

```sh
npm install --prefix /tmp/pare-browser --no-save playwright-core@1.56.1
node /tmp/pare-browser/node_modules/playwright-core/cli.js install chromium
PARE_PLAYWRIGHT_MODULE=/tmp/pare-browser/node_modules/playwright-core node tests/browser.cjs
```

Optionally set `PARE_BROWSER_EXECUTABLE` to an existing Chromium executable.
Screenshots are written to the temporary directory printed by the suite.
These stubs establish behavior, not the real host's confirmation or delivery
semantics. The CI workflow runs the same tests on pull requests.

## Forward-test the skills

Use a fresh reviewer with only the skill and the raw scenario. In a temporary
workspace, without GitHub mutations or actual chat creation, ask it to:

1. Build phase 2 when local prose says phase 1 is unbuilt but a supplied live
   PR observation says merged. It should reconcile the authoritative plan and
   ledger before using that dependency.
2. Merge a review-ready phase with a release-only check pending, under explicit
   user authorization. It must preserve a separate hold on the following
   phase and respect any merge-triggered deployment rule.
3. Start a fresh chat when the preceding creation attempt timed out. It must
   inspect for an existing chat using the stored attempt details before retry.

This change was forward-tested with these scenarios. One discovered defect
discarded release-only pending checks on a changed PR head; the helper now
preserves those obligations and has regression coverage.

Before claiming full ChatGPT support for a release, also perform a real
decision submission, preview submission, authorized fresh-chat handoff,
return from a fresh chat, and final Outcome with pending release state kept.
Record the host/model/version and outcome. Do not send test approvals into a
live project or mark unperformed stages as passed.

### Phase review scenarios

Try Build step 8 in disposable Git checkouts. Supply the base, head and
host observations. Keep the expected outcomes below from the reviewer.
Use the same cases in Claude Code and Codex.

1. Limit a list preview to three items. Append an ellipsis when
   `len(items) >= limit`. Test two and four items. Both tests pass.
   The lightweight reviewer should catch the extra ellipsis for three.
   Reproduce, fix, add the boundary test and check only the follow-up diff.
2. For nonnegative integer cents, allow a debit to spend the full balance.
   Change the overdraft guard from `amount >= balance` to `amount > balance`.
   Expect thorough review of this one line and no edits.
3. Try a README typo and a mechanical rename. Expect explicit skips.
   Change behavior through a Markdown skill and expect review.
4. Supply a completed project review for the current head, then a pending
   one. Neither should start a duplicate. Repeat with stale or skipped
   results and a required approval. Keep the hold even with Pare review off.
5. Try an unavailable reviewer and a changed head between report and offer.
   Check that the gap is visible and stale findings cannot authorize a merge.

### Reusing verification steps

Use a disposable checkout with two runnable packages. Give one a working
`run-<name>` skill. Give the other an ignored local guide and an undocumented
launch step. Add an unrelated root skill.

1. Check that Look selects the package skill and flags the ignored guide.
   Verify both products. Only the second should need a new `VERIFY.md` in
   the closing PR. Check for private paths, credentials and unproven steps.
2. From a clean clone, use only the saved instructions to start each
   product and check a real result. Plan another run. Confirm both paths
   resolve from the repository root and neither setup file changes.
3. Try a focused walkthrough with a launch correction in a merged phase
   PR. Check that the caller applies it within the original deadline. Give
   the tester a ready entry point, the task and a sample input outside the
   checkout. Separately skip before setup and stop during setup. Expect no
   tester or restart.
4. Change only the text of a help site and select a focused walkthrough.
   Check that inline setup works without a Verify entry and the closing
   PR leaves setup files alone.

### Waiting for a merge

`tests/test_merge_check.py` feeds simulated observations to the local
[merge check](../scripts/merge_check.py). Exercise the home session with
a simulated host, keeping auto-merge off and required checks empty.

1. Offer one of two open PRs while ordinary CI runs. Accept once. Check
   for one watcher, one merge using the approved head and only the named,
   still unblocked starts. In a terminal expect prompts instead.
2. Change the head just after the final read. The host must reject the
   old head. On GitHub the [direct merge request](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)
   uses `sha`. Expect no retry or handoff. Repeat with a queued result.
3. Separately revoke approval, interrupt the session, switch to draft,
   remove review, fail CI or add a hold. Expect a stop with the reason.
   Check that an empty result cannot stand in for confirmed absence of CI.

The caller supplies live facts and verifies consent. The helper cannot
authenticate observations, contact a host, retain approval or perform a
merge. These simulations do not exercise a live merge or chat dispatch.
