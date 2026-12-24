---
name: plan
description: Pare stage 3 of 6. Writes a short build plan in phases from brief.md, saying what each phase changes, which files it touches, what it relies on in the existing code, and how to tell it is done. Use inside a Pare run, or alone when the user has a settled design and wants a phased build plan.
---

# Plan: short enough to read, exact enough to build from

Pare root, written `<Pare root>` below: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, it is the folder two levels above this skill's folder. If
`<Pare root>/shared/rules.md` is not there, Pare is only partly installed:
stop and tell the person so, and do not carry on without it. In ChatGPT or
Codex, read `<Pare root>/shared/codex.md` first.

Aim for every decision made, and no prose that repeats the brief. Too thin,
and the builder has to decide. Too long, and nobody can hold it.

1. Read `<Pare root>/shared/rules.md` if you have not this session.
   Read `brief.md` and `reading-list.md`.

2. Read the code the plan will touch. Every statement about how the code works
   today must come from reading it, and carries its path and line. Most real
   blockers are a false assumption about existing code.

3. Cut the work into phases. Each phase fits one sitting and one pull request,
   leaves the product working, and can be verified by itself. Put the riskiest
   assumption first. If something has to be tried on a real device or with
   real data before the rest makes sense, that trial is phase 0.

   When the work is judged by looking, the riskiest assumption is that the
   person will like it. Phase 1 builds one real screen in the direction they
   chose, and its "Done when" ends with "shown to the person, and they said
   to carry on". Every later phase depends on it.

   Use the submitted finish choice in `brief.md`. For an older brief or plan
   without this choice, honor its existing instructions.

   - `focused` ends with a Tuning phase that depends on every other phase.
     It runs one cold attempt on the assembled product in a fresh session,
     then addresses verified trial findings and known items together and
     closes the run. Give it one user goal, its riskiest edge and only named
     extras. Plan one shared allowance, including setup and all devices.
   - `fixes` works through verified known items without running a walkthrough.
   - `checks` finishes after required verification and lists deferred optional
     polish with reasons.

   For `fixes` and `checks`, name one implementation phase with no dependents
   as the closing phase in Shipping. It can start with its independent peers.
   Hold its merge until the other work has merged or been explicitly dropped.
   Bring the merged work into the closing branch, handle remaining items and
   close in that implementation PR. Do not add a spare phase or PR. Both routes
   keep known blockers, required tests, first-look approval and deployment
   conditions. Neither starts a tester or a walkthrough clock.

4. Write `plan.md`:

   ```
   # Plan: <name>
   Brief: ./brief.md
   Finish: <one line summarizing the submitted finish, when present>
   Pictures: ./mockups, if the build follows pictures. Leave out otherwise.
   Shipping: how the phases reach the main branch.

   ## Phases at a glance
   | # | What people get | Depends on | Alongside | Model |

   ## Phase N: <name>
   - Changes: what will be different, in plain words. Five bullets at most.
   - Files: each file touched, marked new, changed or deleted, and why.
   - Relies on: each fact about existing code this phase depends on,
     with path:line.
   - Tests: the cases to add or change, by name.
   - Verify: name each relevant product and its repo-relative setup path
     from the reading list (including SKILL.md for a skill). If none fits,
     give known safe steps inline and flag gaps. Omit credentials, personal
     paths and guesses. Leave this out for documentation-only work.
   - Done when: checks someone can actually perform, including one in the
     running product. Give this phase's action, edge case and expected
     result. Name the check, not today's count. A check on the person's
     phone or other device names the command that puts the build on it,
     the checkout that command runs from, and what the person will see.
   - Builds to: the picture this phase follows, if there is one.
   - Model: the model you suggest for this phase, and why in a few words.
   - Start prompt: one line that begins this phase in a fresh session,
     for example "Build phase 2 of docs/pare/<name>/plan.md".

   ## Trial brief
   Only for a focused walkthrough. Point to the tuning phase's Verify
   entry or give safe setup steps inline if omitted. Give one goal, its
   riskiest edge, named extras, tester model, shared allowance and
   omissions. No persona or link to `brief.md`.
   Trial copies exclusions inline. Omit this section on both shorter routes.

   ## Wording
   | Where | Words |
   Every piece of text people will see, exactly as it will appear. Leave the
   section out if the work adds none.

   ## Risks we accepted
   Five lines at most.
   ```

   **Finish.** Use one optional `Finish:` line as the next nonblank line
   after `Brief:`.
   Start with the chosen label. Include scope and what is skipped. For a
   walkthrough include the planned tester model, total minutes covering setup
   and all devices, and named extras. For either shorter route say that there
   is no walkthrough, tester or time allowance. When scope changes later,
   update the brief, this line and the affected phase instructions together.

   **Shipping.** Follow the project's own rules. Where it has none, the
   default is one pull request per phase, each opened once the phases it
   depends on have merged. Phases that depend on nothing still open and touch
   none of the same files can be built at the same time: list them in the
   "Alongside" column (for example "3, 4"), and write "none" where a phase
   must wait. A phase that adds a database change, or that the project says
   merges alone, is never alongside another. If phases will be stacked on each other's branches, say what
   that costs here, for example checks that only run on pull requests into
   the main branch. The plan files travel with the first phase's pull
   request, not one of their own: where every merge deploys, a pull request
   of documents alone still costs a deploy.

   If the starting message sets `Pare code review`, copy that setting
   (`auto` or `off`) into the plan header after Shipping. A fresh builder
   cannot see the original message.

   Every release step you write must be one this project has done before.
   Cite the release document or the command. A step nobody has done here,
   such as a test channel or a staged rollout, is marked "not done here
   before" and listed under "Risks we accepted", so the person sees it on
   the preview page. In the same way, a phase that adds to what ships with
   an app (bundled files, native code, a build target) names each release
   route it has not been tried against, as "not tried since this change".

   When a change needs a permission or feature that can differ between
   test and deployment, compare who runs it in each place before choosing
   the tests. In "Shipping", name the phase, target, actual account or
   role, required operation and the build or artifact it applies to. Say
   what evidence on that target would prove it and who can obtain it.
   Include the relevant test setup and deployment files in the reading list.

   Hold release until that evidence matches. Hold merge too if merging
   deploys. Keep these conditions separate from "Done when" so a builder
   can finish and submit the work for review. For example, a migration
   tested as the local owner still needs evidence that the managed
   operator can perform it. Omit this check where no such dependency exists.

   **Wording.** Write the words once, here, following the project's copy
   rules, so the preview page can show them and the builder does not invent
   them.

   **Waiting on someone.** If a phase needs an answer from a person who will
   not be in the build session (a reviewer, a client, a colleague), say who,
   where their answer will be written down, and what the builder does until
   it is there. A form whose starting value already reads as "yes" cannot
   tell an answer from silence, so say how the builder tells the two apart.

   **Repeating work.** When most of the work is one step done many times,
   such as hundreds of items to convert, do not make each batch a phase. Plan
   the machinery, one batch small enough to learn from, and a last phase that
   writes the recipe down: the steps, the checks, the batches in order, the
   line each batch's pull request carries (`Pare batch: <recipe name>,
   <batch>`), and a start prompt for one batch that ends "report and start
   nothing". Each later batch then starts in a fresh session from the
   recipe, handed on as `<Pare root>/shared/handing-on.md` describes. The
   recipe outlives the run, so it is a project document, not one of Pare's
   files.

   **Model.** Every phase gets one, in the glance table and in its own
   section. Suggest the cheapest that will do the phase well. A phase that
   sets a look, or carries the plan's riskiest assumption, earns the
   strongest. A phase where the plan leaves little to judge does not.

   Write a tier, always: strongest, middle or cheapest. Add the model's name
   when you know which one that is, as in "middle (<name>)". You know it
   from the project's `Pare models` setting, or from the harness when it
   offers one family whose order is plain. Models from several providers
   have no order you can read off a list, and a guess from their names is
   worse than none. Then write the tier alone, and say so once when you
   show the plan: ask which model is their strongest and which their
   cheapest, and offer to save the answer as `Pare models`.

   **The tuning list.** Keep it where every session can see it without
   waiting for a merge: one issue on the project's tracker, titled
   "Tuning: <run name>", with a line for each reaction saying what is wrong,
   where it was seen and which phase built it. Where there is no tracker,
   use a "Tuning list" section at the end of `plan.md`. Say in "Shipping"
   which of the two this run uses. Keep the list for known fixes and deferred
   items even without a walkthrough. Give every declined item a reason.

5. Put no code in the plan. Names, shapes of data and rules are fine.

6. Compare the plan with `brief.md`. Every decision should appear in some
   phase, and nothing under "Turned down" or "Not doing" should have crept
   back in. Fix quietly. Raise only a real conflict.

7. Go on to Check without presenting the plan. Preview shows it to the
   person once the check has settled it. If you are running alone, outside a
   Pare run, show the "Phases at a glance" table and stop.
