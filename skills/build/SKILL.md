---
name: build
description: Pare stage 6 of 6. Builds, verifies and reviews one phase in a fresh session. Use when the user says "build phase N of path/to/plan.md" or asks to build from a Pare plan.
---

# Build: one phase, one fresh session

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a
placeholder, use the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it. In ChatGPT or
Codex, read `<Pare root>/shared/codex.md` first.

1. If this session already holds a long design conversation or an earlier
   phase, say so and suggest starting this phase fresh with its start prompt,
   in a new session or after clearing the context. Carry on here only if the
   person prefers that.

2. Read `<Pare root>/shared/rules.md`, `brief.md`, the approved plan
   header, "Phases at a glance" and this phase in `plan.md`. Treat
   `Pare code review` in the header as the run message's setting.
   For tuning also read `## Trial brief` if present. Read the tuning list for any
   closing route. The project's own rules for branches, tests and deploys apply.

3. Before writing anything, find out where the phase before this one
   stands: merged, open, or not started. Follow the plan's "Shipping" line.
   If it expects the earlier phase to be merged and it is not, say so and
   ask whether to wait or to build on top of it, with the cost of each. Do
   not stack quietly.

   If this session is on a different model from the one the phase suggests,
   say so in one line and carry on. If the phase stalls or its checks keep
   failing on a cheaper model, stop and say it should restart one step up.

4. Build the phase and write the tests it names. Use the plan's "Wording"
   for any text people will see, and build to the picture the phase names,
   if it names one. Before any optional setup, read the approved finish scope
   and any newer scoped instruction from the home. For an older plan with no
   `Finish:` line, follow its existing instructions.

   Follow “Private run summary” from invocation. Include model, known
   effort, submitted decisions and requested versus achieved coverage.
   Separate trial, code review, fixes and required checks.

   With “Known fixes only” or “Finish after phase checks”, start no tester
   or walkthrough clock. Keep known blockers, required verification, and
   first-look approval on both routes. The closing implementation PR may
   open alongside its peers. At closure, verify the peers' disposition live,
   bring in their merged work, repeat affected and required checks, and
   finish in that PR. Keep the closing merge waiting for siblings even
   though they could all start independently. For known fixes, process the
   verified list. For phase checks, record optional leftovers with reasons.

   For tuning with a `## Trial brief`, unless skipped, run one cold trial
   before editing code.
   Invoke `pare:trial` (`pare-trial` where skills carry no plugin prefix), or
   follow `<Pare root>/skills/trial/SKILL.md` directly. Fix verified blockers
   and majors alongside the tuning list in this PR. Ask with your pick if a
   fix changes product behavior or reopens a brief decision. For
   `Verdict: could not run`, note why and continue with known fixes. With
   nothing to fix, still close the run in this PR.

   Honor “skip the walkthrough” at the trial owner. If the session receiving
   it is elsewhere, follow the forwarding instructions in
   `shared/handing-on.md`. Before setup say “Walkthrough skipped.” During
   the attempt follow the Trial stop procedure. Record “Walkthrough
   incomplete · {reason}. Checked {covered}. Still untested · {remaining}.”
   Keep observations, verified findings, known fixes, closure and mandatory
   checks. Record skipped or incomplete coverage in Outcome.

   Commit on the phase's own branch, push it and open the pull request
   without asking. The go-ahead on the plan was the yes for all three, and
   the project's own rules for them still apply. Only the merge waits for
   the person. Put this line in the pull request's description, so the run
   can be found later: `Pare: <run name>, phase N`. Mark phase review
   pending until step 8 reports its outcome.

5. When the plan turns out to be wrong, for example a "Relies on" fact is
   false:

   - If the fix is obvious and stays inside this phase, make it. If a later
     phase needs to know about it (a fact that turned out false, a decision
     that moved, a name another phase will look for), add one line to the
     phase in `plan.md`: "Changed while building: <what>, because <why>".
     Write no other notes there, since every fresh session reads them all.
     How you built it belongs in the pull request.
   - If it changes what people get, another phase, or a decision in
     `brief.md`, stop and ask, with your pick. When the answer changes later
     phases, rewrite those phases in `plan.md` now, in this phase's change,
     or the next fresh session builds the old plan.
   - If the person drops a phase, keep it in `plan.md` rather than deleting
     it or renumbering the rest: start its row in "Phases at a glance" and
     its section with "Dropped: <why>", and fix the "Depends on" of any
     phase that named it. In ChatGPT or Codex, record it in `run.json` too
     (see `codex.md`).

6. Decide small questions yourself as they come up. Collect the rest and ask
   them together at the end of the phase, unless one blocks you.

7. Use the phase's Verify entry for setup when present. Read the named
   file directly in any harness. Check commands against project rules and
   permissions. If stale or missing, prove a fallback or report the gap.
   Exercise every "Done when" and report passed, failed or could not check.
   For visual changes show the real screen in chat or the PR. Never commit
   captures or save them in the run folder.

   Pass newly proven setup steps to the closing phase in the phase PR.
   Share only portable instructions. Reference approved test access by
   name. Never record secrets, personal paths or unverified commands.

   Assign one watcher per long check and continue independent work. After
   edits rerun affected checks, the riskiest relevant edge and all required
   checks. Reuse a passing optional result or capture only for unchanged
   inputs, target, configuration, operation and coverage. Include dependencies,
   role and artifact when comparing inputs. If equivalence is uncertain,
   check again. Keep independent reproduction of findings. Avoid a second
   screenshot catalogue for unchanged siblings. Follow Shipping for proof
   on the current head regardless of earlier captures or measurements.

   When the phase reads data that something else records, exercise the
   real path that records it at least once: go through the screen or step
   as a person would, under the settings most people have, and see the data
   arrive. Rows written straight into the database or test fixtures show
   the reader works, not that the data will ever be there. If the real path
   cannot be run here, report that line as could not check and say why.

   For each deployment requirement in "Shipping", cite the result for the
   actual target, role, operation and artifact in the pull request. If any
   of those change, recheck the affected evidence. Missing or failed proof
   keeps release on hold, and merge too when it deploys. Say what would
   clear the hold. Never start a production probe automatically. Even a
   rollback-only check needs authorization covering that specific action.

   A look is answered once, by the session that hands on. When a "Done
   when" line is the person's own look or yes and another session started
   this one, do not ask them: report the line as waiting on them. If the
   person started this session themselves, show the picture and ask here.

   If this is phase 1 of work judged by looking, nothing follows it until
   the person has reacted. If they do not like it, the direction has
   changed: what they said goes back to the look question in Decide. Do not
   go on to phase 2 and do not patch the look phase by phase.

   For reactions to earlier phases, address blockers and required checks
   immediately. Keep the run's tuning list up to date and tell the person
   where the item will be handled.

   - With “Focused walkthrough and fixes”, collect verified issues for
     tuning even if the walkthrough is skipped. A small fix in a file
     already being changed can be made now.
   - With “Known fixes only”, add verified in-scope fixes to the list for
     the closing implementation PR. If this is that PR, handle them here.
   - With “Finish after phase checks”, record optional items as deferred
     with reasons in the list and Outcome.

   Offer separate work for new scope. On older plans without a finish
   choice, follow their existing tuning instructions.

   **In the closing PR**, skip setup edits for documentation-only runs.
   Use only steps still proven for the combined product, including those
   reported by merged phases. Keep one source per product outside the run
   folder. Correct proven errors or add missing reusable steps to the
   existing guide or skill. Link scripts by path.
   Create `VERIFY.md` beside the product only when no suitable source exists
   and the run proved useful steps. Flag ignored paths and never force-add.
   Include relevant prerequisites, working directory, launch, readiness,
   driver, a real action and expected result. Never restart a walkthrough.

8. **Review the phase diff.** After the builder's checks pass, push the
   implementation. Review while remote CI runs. Check the PR's actual
   base branch, merge base and head on the host.

   - Reuse a completed independent project review of that diff. Wait for
     one in progress without starting another. A skipped, stale or missing
     result proves nothing. With `Pare code review: off`, skip only Pare's
     pass. Keep project requirements on every route.
   - With `auto` and no project review covering the change, use a thorough
     pass for stored data, money, authentication, permissions or anything
     hard to reverse, even one line.
     Otherwise skip documentation-only or purely mechanical edits and
     use a lightweight pass for everything else. Judge behavior, including
     executable instructions, regardless of file extension.
   - For either pass, dispatch one fresh read-only subagent without
     conversation history (Codex `fork_turns: "none"` or equivalent).
     Pick a type that can run `git diff`. If none can, save the full diff
     outside the repository and give its path. Save a new one for every
     follow-up.
     Tell it to follow `<Pare root>/shared/code-review.md`. Give only
     depth, checkout, base and head commits, intent and required project rules
     (including `Pare reviewer reading`). Leave effort to the user.
     If unavailable, say so. Never substitute self-review or the tester.

   Verify each finding. Fix confirmed in-scope regressions. Follow step 5
   for decisions and step 7 for unrelated items and retesting. Hold the
   merge offer for any open regression introduced here.

   Keep `plan.md` until review decisions are settled. Only then apply
   “Closing a run” in the closing phase. Include finish, coverage
   gaps, fixes, deferrals with reasons and pending release work with its
   watcher in Outcome. Keep the Codex ledger and deployment holds.

   Push fixes and closure together. For a reviewed change, have the same
   reviewer check the follow-up diff once, including cleanup. Supply both
   targets, merge bases and heads. On retarget, changed merge base or
   rewritten history, review the whole current diff instead. Revalidate
   project requirements on the final head. Mark unread edits incomplete.
   End the closing summary after these checks.

   In the PR record base branch, merge base, head, review source and
   outcome, fixes, open items and reasons for deferrals or dismissals.
   Distinguish completed,
   skipped (why), off, pending, incomplete and unavailable. Never call an
   unread diff clean. Include one review line in the report.

9. Report in under 100 words. Open with one line that the session handing
   the run on can act on without reading further: where this phase stands
   (its pull request, and open, merged or held, and on what) and which
   phases its merge lets start. Then what works now, the "done when"
   results, anything you changed in the plan, and the next phase's start
   prompt, or that the run is closed. If the phase has pictures, say where
   they are: their paths, or the pull request. If a line waits on the
   person's look or yes and another session started this one, say that
   session will ask. Then stop. The next phase starts fresh.

10. Handing on. One session hands a run's phases on: its home, usually
    the session where the plan was agreed. A phase started from another
    phase nests inside it, and the run turns into a chain the person
    cannot read.

    If another session started this one and is told when your turn ends,
    that session is the home and your report is the hand-over. Offer no
    merge and start no phase here. If the person asks you for the next
    phase, say in one line that it starts from the home session, name that
    session, and pass their words to it. Hand on yourself only when there
    is no home to report to.

    If the person started this session themselves, it is the home for the
    phases that follow. Read `<Pare root>/shared/handing-on.md` and hand on
    as it describes.
