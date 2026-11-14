---
name: plan
description: Pare stage 3 of 5. Writes a short build plan in phases from brief.md, saying what each phase changes, which files it touches, what it relies on in the existing code, and how to tell it is done. Use inside a Pare run, or alone when the user has a settled design and wants a phased build plan.
---

# Plan: short enough to read, exact enough to build from

Pare root: `${CLAUDE_PLUGIN_ROOT}`. If that is a placeholder and not a real
folder, the Pare root is the folder two levels above this skill's folder.
Paths written `<Pare root>/...` start there.

A plan fails in two ways. Too thin, and the builder has to make decisions. Too
long, and nobody can hold it in their head, including the reviewers. Aim
between the two: every decision made, and no prose that repeats the brief.

1. Read `<Pare root>/shared/rules.md` if you have not this session.
   Read `brief.md` and `reading-list.md`.

2. Read the code the plan will touch. Every statement about how the code works
   today must come from reading it, and carries its path and line. Most real
   blockers are a plan that assumed something about existing code that turned
   out to be false.

3. Cut the work into phases. Each phase fits one sitting and one pull request,
   leaves the product working, and can be verified by itself. Put the riskiest
   assumption first. If something has to be tried on a real device or with
   real data before the rest makes sense, that trial is phase 0.

4. Write `plan.md`:

   ```
   # Plan: <name>
   Brief: ./brief.md

   ## Phases at a glance
   | # | What people get | Depends on |

   ## Phase N: <name>
   - Changes: what will be different, in plain words. Five bullets at most.
   - Files: each file touched, marked new, changed or deleted, and why.
   - Relies on: each fact about existing code this phase depends on,
     with path:line.
   - Tests: the cases to add or change, by name.
   - Done when: checks someone can actually perform, including one in the
     running product.
   - Start prompt: one line that begins this phase in a fresh session,
     for example "Build phase 2 of docs/pare/<name>/plan.md".

   ## Risks we accepted
   Five lines at most.
   ```

5. Put no code in the plan. Names, shapes of data and rules are fine.

6. Compare the plan with `brief.md`. Every decision should appear in some
   phase, and nothing under "Turned down" or "Not doing" should have crept
   back in. Fix quietly. Raise only a real conflict.

7. Show the "Phases at a glance" table in chat, as a small picture if you can,
   and go on to Check. Do not ask for approval section by section. The person
   approved the decisions, and the check is about to test the plan harder than
   a skim would.
