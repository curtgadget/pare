# Independent check · Pare 0.14.0

**Ready for build approval after seven fixes to the plan.** Code-truth, Build-ready and Smaller ran independently on gpt-6.3-astra. Each rechecked its blocker fixes once and reported ready.

## Fixed

- **All three** — Exclude run folders from the archive. Check staged files and source installs for machine paths and private IDs.
- **Code-truth and Build-ready** — Carry the chosen finish into both generated handoffs. Keep legacy output and deployment warnings intact.
- **Build-ready and Smaller** — Count approved sessions together so a helper’s response appears only once.
- **Build-ready** — Keep progress and findings received before an interruption. Mark the rest unknown.
- **Code-truth and Build-ready** — Verify the real branch run separately so a skipped or interrupted tester cannot block the caller from checking the result.
- **Code-truth** — Save the exact dependencies and confirm both parallel changes reached the integration checkout before phase 4.
- **Smaller** — Let independent phases start together on shorter routes and hold the closing merge for its siblings.

## Your call

No unresolved product choices. Approval to build is still pending.

## Not doing

No findings deferred. Installed-host access, event formats, denial behavior and candidate digests require a future build and explicit permission. Both host checks stay in Shipping as release holds.
