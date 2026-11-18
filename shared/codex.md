# ChatGPT / Codex execution

Read this when running Pare in ChatGPT or Codex. The ordinary six stages and
the project's rules still apply. Discover the tools actually available in
this session; neither Claude command names nor a previous chat's tools are
evidence of current capabilities.

## One run, several chats

Keep `run.json` beside `plan.md`. The plan describes what to build; the ledger
records where execution stands. Do not repeat mutable phase status throughout
the brief. Keep product decisions in `brief.md`, with scoped changes and their
user-message reference also in the ledger's `decisions` list.

After Plan has settled, initialize it once:

```sh
python3 <Pare root>/scripts/run_state.py init <run>/run.json --phases 4 --repository owner/repo --base-ref main
```

Use the actual number of phases, repository and base branch. Add
`--build-model <available model>` when configured. Otherwise name the inherited
model before offering the first handoff; never substitute a cheaper model
silently. No model is hardcoded in Pare.

Before building or handing off, read the ledger, the plan, the actual Git
checkout, and live predecessor/current PR facts using the available GitHub
connector or CLI. Check the repository identity, branch and commit; fetch
when necessary. A stale local plan must not override a newer merged plan or
a later explicit user decision. Reconcile those sources, including the plan
on the PR/base branch, before editing. A missing ledger on an older run is
not a blocker: initialize it and populate observed facts before continuing.

The helper deliberately does not authenticate, query GitHub or execute a
handoff. Feed it fresh facts retrieved by the agent, not facts guessed from
chat summaries. For example, `observations.json`:

```json
{
  "observed_at": "2026-11-17T22:00:00Z",
  "phases": [{
    "id": 1,
    "pr": {
      "url": "https://github.com/owner/repo/pull/10",
      "state": "merged",
      "draft": false,
      "head": "<head commit>",
      "merge_commit": "<merge commit>"
    }
  }]
}
```

```sh
python3 <Pare root>/scripts/run_state.py reconcile <run>/run.json observations.json --expected-revision 0
```

Reconciliation records observed merge facts, invalidates checks tied to a
different head, and preserves release holds. It does not authorize anything.
For other changes, edit a copy of the current JSON and use `save`:

```sh
python3 <Pare root>/scripts/run_state.py save <run>/run.json updated.json --expected-revision 1
python3 <Pare root>/scripts/run_state.py validate <run>/run.json
```

Use the revision actually read. A rejected write means reread and reconcile,
not retry with a guessed revision. `save --refresh-plan` records an intentional
plan change after decisions have been reconciled; it clears the old plan
commit when the content changed. Set `plan_commit` only to a verified commit
containing those exact plan bytes. Keep the ledger with each phase's changes,
without creating an extra documents-only PR. Across worktrees, reconcile the
latest PR/base ledger before copying it; revision checks protect writers of
one file, not divergent Git branches.

Record the current phase's `branch`, `worktree`, `chat` (`id`, `host_id`), PR,
and checks at completion or a meaningful change. `checks.commit` identifies
the tested code. Record pending items precisely; never turn an unchecked
criterion into a pass. Avoid secrets, raw transcripts and patient data.

## Review, merge and release are different

- `implementation`: `not_started`, `building`, or `verified` against the
  phase's implementation criteria. `checks` retains release-only pending work.
- `review`: `not_open`, `draft`, `ready`, or `approved`. A draft is unfinished
  review material, not a synonym for a merge hold. When implementation and
  required review evidence are ready, open/mark it ready if within the user's
  requested PR scope. State any remaining release validation in the PR.
- `merge.status`: `unknown`, `held`, `eligible`, or `merged`, with a reason.
  Eligible means the dependencies and required checks permit merging; it is
  not user authorization to merge. Observe the final PR head before merging.
- `release.status`: `unknown`, `held`, `ready`, or `released`, with a target
  and reason. A merged PR is not proof of a deployment, store build, or rollout.

Populate holds from the approved Shipping line, never invent one because a
different release check is pending. For example, a PR can be ready for review
while held from merging until a store-build commit is pinned. Report the
condition and evidence that will clear it. If merging automatically deploys,
respect that project's rule when determining merge eligibility.

A later explicit user instruction can supersede a prior hold. State the
consequence, record its scope and source in `decisions`, and update the brief,
plan and affected phase gates together. Permission to merge phase 3 does not
release phase 4's hold. Do not re-ask for permission already granted, and do
not infer consent from saved widget defaults or another agent's message.

## Starting the next chat

Generate a handoff only after fresh reconciliation:

```sh
python3 <Pare root>/scripts/run_state.py handoff <run>/run.json --phase 2 --page <scratch>/handoff.json
python3 <Pare root>/scripts/build_page.py <scratch>/handoff.json <scratch>/handoff.html --surface chatgpt
```

The widget's **Start phase 2 in a fresh chat** sends an explicit request back
to this chat; it does not create a chat, merge, or release anything itself.
Use the current visualize skill to display the generated fragment. Without
widgets, offer the same action once in text with the generated prompt.

When the user explicitly asks to start a fresh chat (including a submitted
handoff request), discover `create_thread` and use it if available. A generic
plan approval alone is not permission to create a chat. If unavailable,
provide the prompt for the user to start it. Do not repeatedly offer when
already authorized. Never use a reviewer subagent as a user-owned build chat.

Before dispatch, ensure the target can read the exact approved plan and
ledger. For local-only files, transfer the run files into the intended
isolated checkout before starting, preserving unrelated files; verify the
plan hash there. Do not assume an absolute path exists on another host.
Record that target path in the prompt and use the recorded model with the
tool's supported settings. If the model is unavailable, explain and obtain
a choice before silently changing it.

Before calling `create_thread`, record `handoff.status: dispatching`,
`authorization` (user-message reference), a unique `attempt_id`, `requested_at`
(timestamp), `target_host` and `target_path`. Include the attempt ID in the
creation prompt so list/read tools can identify an uncertain dispatch without
guessing from a generic phase title. On success record its returned chat ID/host, target
worktree and `handoff.status: started`; emit the tool's required thread link.
On ambiguous failure inspect/list chats before retrying, so a timeout does
not start the same phase twice. Reset to `none` only after establishing that
no chat was created. If the user already started a phase manually, record
that chat and resume it rather than creating another.

The helper defaults to starting after dependencies merge. If the person
explicitly chooses stacking, update Shipping and its costs, record the
authorization, and prepare a manual handoff from the verified predecessor
branch; do not delete dependencies merely to bypass the helper.

## Monitoring and closing

Record each ongoing deployment/check in `monitoring` with `owner_chat`,
`target` (run URL/commit), `status` and `pending` checks. The initiating chat
keeps ownership unless the user authorizes transfer. Another phase can build
while rollout runs when its dependencies permit it. Do not make both chats
poll the same job or start a recurring automation for one deployment.

For chat progress use `wait_threads` with its returned cursor when available;
do not repeatedly read whole transcripts. For deployment progress use the
service's run/status API. Speak on meaningful transitions, failures or user
action; meet any host-required update cadence with one short status instead
of repeating the entire checklist. Monitoring authorization does not imply
permission to send instructions to another chat.

At the last phase, retain `run.json` as the compact execution record even
when the other transient plan files are removed. Preserve pending release
and monitoring ownership in it and the brief's Outcome. An Outcome does not
mean a held release shipped. The ledger remains readable with `save` and
`reconcile` after cleanup; plan validation/handoff applies only to open runs.
