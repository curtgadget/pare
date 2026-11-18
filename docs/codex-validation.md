# ChatGPT / Codex compatibility checks

## Observed Therabasics run — November 17, 2026

The journal-prompts run (#837) supplied five chats: planning in “Check Applama
MCP access”, “Build journal prompts phase 1”, “Journal prompts — phase 2”,
“Build journal prompts phase 3”, and “Build journal prompts phase 4”. These
are one run, not five independent trials. The fourth phase was still in
progress when the observations below were collected.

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

Evidence: [planning issue](https://github.com/curtgadget/therabasics/issues/837),
[phase 1](https://github.com/curtgadget/therabasics/pull/859),
[phase 2](https://github.com/curtgadget/therabasics/pull/868),
[phase 3](https://github.com/curtgadget/therabasics/pull/869), and the checked-in
run's `check.md`. Do not label a complete end-to-end run proven from this
partial record.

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
duplicate-dispatch prevention, page generation, identical Claude/ChatGPT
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
