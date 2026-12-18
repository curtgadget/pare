# Running Pare in ChatGPT or Codex

Read this before any Pare stage in ChatGPT or Codex. The stages and the
project's own rules are unchanged. What differs here: a saved record of the
run, three separate states for a pull request, and how a fresh chat is
started.

Find out which tools this chat really has. A command name from Claude, or a
tool an earlier chat used, does not show that you have it now.

## What changes at each stage

| Stage | Here, also |
| --- | --- |
| Start | Picking up a run: bring the record up to date before trusting the run folder. A stale folder does not show that a merged phase is unbuilt. |
| Plan | In "Shipping", keep apart: work accepted, ready for review, may merge, may release. Give each hold the condition that clears it. Create the record once the plan has settled. |
| Preview | On go-ahead ("Go ahead and build"), check the record against the approved plan and immediately start phase 1 (and any parallel `Depends on: none` phases) via `create_thread` when available; fall back to the handoff card only when `create_thread` is unavailable. Go-ahead authorizes starting phase 1 only, never merging or releasing. |
| Build | Before: bring the record up to date. After: save the phase's facts, the commit tested, the checks still to run and who is watching any rollout. A finished build is not a finished release. |

## The record

`run.json` sits beside `plan.md`. The plan says what to build; the record
says where the building stands. Do not repeat phase status in the brief.
Product decisions stay in `brief.md`. A later change of instruction also goes
in the record's `decisions` list, with the phases it covers and the message
it came from.

Create it once, with the real number of phases, repository and base branch:

```sh
python3 <Pare root>/scripts/run_state.py init <run>/run.json --phases 4 --repository owner/repo --base-ref main
```

Add `--build-model <model>` when one is set. Pare names no model itself.
With none set, name the model a new chat would inherit before the first
hand-over. Never swap in a cheaper one silently.

**Before building or handing on**, read the record, the plan, the checkout
you are really in (repository, branch, commit; fetch if needed) and the live
state of this phase's pull request and the one before it. A stale local plan
does not outrank the plan on the base branch or a later instruction from the
person. Check the current `base_ref` and confirm every required merge is in
the target checkout. A prerequisite's merge commit in the prompt does not
replace this check, especially when several siblings can merge in either
order. Settle any difference before editing. An older run with no record is
not blocked: create one and fill in what you observe.

The script does not sign in, query the code host or start a chat. Fetch the
facts yourself and pass them in. Do not take them from a chat summary.

```json
{"observed_at": "2026-11-17T22:00:00Z",
 "phases": [{"id": 1, "pr": {"url": "https://github.com/owner/repo/pull/10",
   "state": "merged", "draft": false,
   "head": "<head commit>", "merge_commit": "<merge commit>"}}]}
```

```sh
python3 <Pare root>/scripts/run_state.py reconcile <run>/run.json observations.json --expected-revision 0
python3 <Pare root>/scripts/run_state.py save <run>/run.json updated.json --expected-revision 1
python3 <Pare root>/scripts/run_state.py validate <run>/run.json
```

- `reconcile` records what merged, drops checks run on a different commit and
  keeps release holds. It grants no permission.
- `save` is for every other change: edit a copy of the current file. Pass the
  revision you read. If the write is refused, read again and settle the
  difference; do not guess a number.
- `save --refresh-plan` records a deliberate plan change, once its decisions
  are recorded. It clears the old plan commit if the content changed. Set
  `plan_commit` only to a commit you have checked holds those exact bytes.
- The record travels with each phase's changes, never in a pull request of
  documents alone. Across worktrees, take the newest record from the pull
  request or base branch before copying: the revision check guards one file,
  not branches that have drifted.

At the end of a phase, or on a meaningful change, record its `branch`,
`worktree`, `chat` (`id`, `host_id`), pull request and checks.
`checks.commit` is the code that was tested. Write pending items exactly;
never turn an unchecked one into a pass. No secrets, transcripts or patient
data.

## Review, merge and release are three things

- `implementation`: `not_started`, `building`, `verified` against the
  phase's "Done when", or `dropped`. Checks that can only run at release stay
  pending in `checks`.
- `review`: `not_open`, `draft`, `ready`, `approved`. Draft means the review
  material is unfinished, not "do not merge". When the work and its evidence
  are ready, open it or mark it ready, if that is within what the person
  asked, and say in it what release checking remains.
- `merge.status`: `unknown`, `held`, `eligible`, `merged`, with a reason.
  Eligible is not permission to merge. Look at the final commit first.
- `release.status`: `unknown`, `held`, `ready`, `released`, with a target and
  a reason. Merged does not prove deployed, built or rolled out.

A phase the person drops after it was planned or built stays in the record:
set `implementation` to `dropped` and `dropped_reason` to why, in a line,
and add the decision to `decisions` with its source. Do not delete it or
renumber the others; its pull request and checks are the history. A dropped
phase cannot be eligible, merged, ready or released, and gets no hand-over.
`validate` refuses a phase that still depends on it: remove the dependency
if the work stands without it, or drop that phase too. Mark the phase
"Dropped" in `plan.md` the same way (see the build skill) and save with
`--refresh-plan`. `reconcile` still records its pull request, which may merge
with the dropped work taken out, but never changes its state.

Take holds from the approved "Shipping" line. Never invent one because some
other check is pending. Report what will clear a hold, with the evidence.
Where merging deploys by itself, follow the project's rule in judging whether
a merge is eligible.

A later, explicit instruction from the person can lift a hold. Say what
follows, record its scope and source in `decisions`, and change the brief,
the plan and the affected states together. Leave to merge phase 3 does not
release phase 4. Do not ask again for leave already given, and do not read
consent into a page's saved defaults or another agent's message.

## Deployment evidence

Only for phases with deployment requirements in "Shipping", add
`capabilities` and `deploys_on_merge` to the phase's `release` when setting
up the record. Check them against the approved plan before handing on.
Give each required operation a unique name. Start with `evidence` absent,
use an empty string for any unknown target, identity or artifact, and hold
release. Hold merge too if merging deploys.

For example, after an authorized check, a release record might read

```json
{
  "status": "ready",
  "target": "managed-prod",
  "reason": "The operator passed the provider check for this migration.",
  "deploys_on_merge": true,
  "capabilities": [{
    "name": "apply migration",
    "identity": "migration-operator",
    "artifact": "abc123",
    "evidence": {
      "name": "apply migration",
      "identity": "migration-operator",
      "artifact": "abc123",
      "target": "managed-prod",
      "verified": true,
      "ref": "provider/checks/72"
    }
  }]
}
```

Copy the observed values from the result. By default `artifact` is the
full tested commit (abbreviated here). For readiness it must match
`checks.commit` and the PR head when known. For a separately versioned
artifact, put `"artifact_kind": "build"` in both the requirement and
evidence and use its immutable build ID or digest. Cite a result someone
can check without putting secrets in the record. The script checks the
match. It cannot verify the source or discover requirements the plan omitted.

Every entry needs positive matching evidence for `ready` or `released`.
When merging deploys, mark release ready before marking merge eligible.
A failed check uses `verified: false`. Missing or stale proof stays held.
On a changed head, `reconcile` clears proof tied to the old commit for
unreleased work. Update any separately versioned artifacts that changed
and keep unaffected evidence.

Fill in a blank target or identity when known. Once recorded, changing or
clearing either requires an approved change to "Shipping" and
`save --refresh-plan`. The same applies to changing the artifact kind
(omitted means `commit`), removing a requirement or relaxing the merge
condition. The commit or build ID can advance with fresh evidence.

If merging deploys and the host shows a merge without confirmed release
readiness, `reconcile` records a warning in the merge reason. Every handoff
in the run shows the warning until readiness is confirmed, even when the
new phase has no direct dependency on the affected phase.
Report the discrepancy and check the rollout. The merge alone does not
establish what actually deployed.

## Starting the next chat

Only after bringing the record up to date. When the approved plan has a
`Finish:` line as the next nonblank line after `Brief:`, both direct and fallback
prompts carry that line verbatim after the hash check. A saved answer grants
no consent to dispatch. On a later scope change, forward the instruction to
the owner as in `handing-on.md`. Update the brief, plan and scoped decision,
then use `save --refresh-plan` deliberately. Keep phase IDs, proof
requirements, monitoring and warnings.

- When the person presses **"Go ahead and build"** on the preview page, or
  reports a merge (**"Phase N merged"**, **"merged"**) that you confirm on
  the code host, that message authorizes starting every newly unblocked phase
  in a fresh chat immediately via `create_thread`—do not stop for a separate
  handoff card. Run `scripts/run_state.py handoff <run>/run.json --phase N`
  to generate the exact prompt, then call `create_thread` directly.
- Use the handoff page (`--page`) only when `create_thread` is unavailable,
  or when phases are ready without a fresh go-ahead or merge report from the
  person:

```sh
python3 <Pare root>/scripts/run_state.py handoff <run>/run.json --phase 2 --page <scratch>/handoff.json
python3 <Pare root>/scripts/build_page.py <scratch>/handoff.json <scratch>/handoff.html --surface chatgpt
```

Show that fallback page with the visualize skill (its button sends a request
back to this chat; it creates, merges and releases nothing). With no page and
no `create_thread`, give the prompt to paste in text. Do not keep offering
after a start. A reviewer subagent is never the person's build chat.
Starting a chat never authorizes merging, releasing, or external delivery.

Before creating it:

- The new chat must be able to read the exact approved plan and the record.
  If they are only local, copy the run files into its checkout, leave other
  files alone, and check the plan's hash there. A path on this machine may
  not exist on another.
- Put the target path in the prompt. Use the recorded model. If it is not
  offered, say so and get a choice.
- Record `handoff.status: dispatching`, `authorization` (which message), a
  unique `attempt_id`, `requested_at`, `target_host` and `target_path`, and
  put the attempt id in the prompt so an uncertain start can be found.

On success, record the chat's id and host, its worktree and
`handoff.status: started`, and give the link the tool requires. On an unclear
failure, list chats before retrying, so a timeout does not start a phase
twice. Reset to `none` only once you know no chat exists. If the person
started the phase by hand, record that chat and carry on in it.

The script waits for a phase's dependencies to merge. If the person chooses
to stack, update "Shipping" with the cost, record their say-so, and write the
hand-over by hand from the checked earlier branch. Do not delete dependencies
to get round the script.

## Watching and closing

Keep the private summary in the home as “Private run summary” in
`shared/rules.md` describes. Use a private host channel for observations
and authorized read keys. Never place counts, keys or source references
in `run.json`, a handoff page or a chat prompt. Lost continuity means
partial coverage. At closure report gaps even if counting was declined.

Record each rollout or long check in `monitoring`: `owner_chat`, `target`,
`status`, `pending`. The chat that started it keeps it unless the person
moves it. Another phase may build meanwhile if its dependencies allow. Two
chats never poll one job, and one deployment gets no recurring automation.
Check the current owner before starting a wait. On transfer stop the old
watcher, save the new owner against the latest revision, then resume.
Keep independent work moving. Revalidate changed heads and target evidence
as above even when an unrelated capture can be reused.

Follow a chat with `wait_threads` and its cursor, not by re-reading
transcripts. Follow a deployment through the service's own status. Speak when
something changes, fails or needs the person; if the host wants regular
updates, one short line. Leave to watch a chat is not leave to instruct it.

At the last phase, keep `run.json` when the other working files go. Carry
pending release work and its watcher into the record and the brief's
"Outcome". An Outcome does not mean a held release shipped. `save` and
`reconcile` still work after closing; plan checks and hand-overs are for open
runs only.
