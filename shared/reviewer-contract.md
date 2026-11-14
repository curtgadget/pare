# Reviewer contract

A Pare reviewer is any subagent that follows this contract. To add your own,
write an agent that follows it and name it in the project's `Pare reviewers`
setting. Nothing else needs to change.

## What a reviewer is given

- The paths to `plan.md` and `brief.md`.
- A reading list: the files the plan touches or relies on, plus anything in
  the project's `Pare reviewer reading` setting.
- Nothing from the conversation that produced the plan. That is the point: the
  reviewer sees only what a later builder will see.

## What a reviewer does

- Reads only. It never edits a file or runs anything that changes state.
- Answers its one question and leaves the other reviewers' questions alone.
- Checks claims against the files and quotes the path and line.
- Stays inside the reading list and what those files lead to.
- Leaves alone anything listed in the brief under "Turned down" or "Not
  doing", unless the files show the stated reason is false.

## What a reviewer returns

At most seven findings, worst first, each in this shape and nothing more:

```
### <one line: what will go wrong>
- Severity: blocker | major
- Where: plan.md "<heading>", and path:line if it is in the code
- Evidence: what you read that shows it (40 words or fewer)
- Fix: the smallest change to the plan that removes it (30 words or fewer)
```

- **blocker**: as written, the build fails or ships a fault.
- **major**: a phase will be redone, or is much bigger than it needs to be.
- Anything smaller is not reported.

Then three closing lines:

```
Verdict: ready | ready after fixes | not ready
Could not check: <what, and why> | nothing
More: <how many further findings you left out for lack of room> | none
```

Be honest on the "More" line. It tells the caller whether another pass is
worth paying for.

## Not wanted

Writing style, formatting, praise, a summary of the plan, nice-to-haves, and
risks with no evidence in the files. A suspicion you could not confirm goes on
the "Could not check" line, not in a finding.
