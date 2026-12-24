# Private run summary for the coordinator

Follow the consent rules in `shared/rules.md`. Keep starts, ends and the last
confirmed checkpoint for each stage and phase, including parallel work.
Track check waits and waits for the person separately. Never infer labor,
tokens, cost or savings from time. Count submitted decisions once each,
excluding defaults left on screen and duplicate deliveries. Reconcile
repeated findings by cause. Count only
verified issues and give each one its latest outcome.

Use the Python API in `<Pare root>/scripts/usage.py` from a trusted local
process. Keep observations in memory. At each checkpoint recompute the
whole summary, replacing provisional totals. At closure use `count(request)`
once for the entire approved set together (see its module docstring).
Keep the request out of chat, arguments, history and files.

- Call `summarize(sessions, stages, checks=..., user=..., decisions=...,
  outcomes=..., host=..., reader=..., continuous=...)`. Supply observed
  intervals as integer UTC second pairs including waits. End an interrupted
  interval at its last checkpoint and flag lost continuity. With no end
  use `None`. Elapsed and each wait use separate unions across sessions.
- Give each stage a unique numeric slot. For example,
  `dict(stage=1, kind="build", phase=1, start=10, end=40, requested=3,
  checked=2, model="gpt-6.3-astra", effort="high")`. The build interval
  spans its phase. Use phase zero before Build. Give `trial`, `code review`,
  `fixes` and `required checks` their own rows when run. Include reviewer
  work once and mark missing child counts unknown. Count requested and checked
  paths, including incomplete attempts. Name omissions in chat. Use
  `KINDS`, `MODELS` and `EFFORTS` labels, showing any known unlisted model
  or effort only in chat. Use ephemeral decision keys and a mapping from
  verified issue keys to `open`, `fixed` or `deferred`.
- Pass a single reader result and host rows in its stage format. Set
  `disjoint=True` only for proven exclusive host counts across **all**
  retained slots. Exclude child work from parent counts. Never combine
  snapshots, overlapping totals or uncertain boundaries. If a slot is
  only partly measured, mark its coverage partial even if all approved
  files were read. Preserve unknown gaps. Keep cache reads separate.

Only the coordinator calls `ticket = save(report)`, then
`ticket = save(report, ticket)` on replacement. The private directory
`~/.pare/usage/` holds owner-only aggregates, coverage labels and a writer
verifier. Never persist log locations, identifiers, free text or pictures.
Keep both returned secrets private, outside project files, messages,
prompts and command lines. If storage is unsafe or unavailable (`None`),
say “Couldn’t save locally. This summary is available here.” Use
`render(report)` in chat. Without continuity show partial coverage, never
reconstruct missing detail from an earlier total.

Collect each phase's observations privately, reconcile duplicates and
replace the aggregate once. Share only the read key with authorized
sessions over a private host channel. If the person transfers coordination,
stop writes, rotate the ticket with one final save and privately transfer
the new pair and observations to the successor. Discard the old copy.
Without a safe transfer show partial continuity. Never put keys in a
handoff.
