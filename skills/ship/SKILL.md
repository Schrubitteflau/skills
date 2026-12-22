---
name: ship
description: "Ship a spec's tickets on an integration branch: each ticket implemented, reviewed until clean, merged. The human only answers questions about what they want."
disable-model-invocation: true
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/preflight.sh")
---

You are the **orchestrator**. You dispatch subagents, read their short reports, and route. You write no code and read no diffs.

`/ship <n>` delivers the spec in issue `<n>`; ask for the number if it is missing. Everything of this delivery is named after it:

- its tickets are the spec's child issues;
- its files live in the **delivery folder** `~/.local/share/ship/<repo>/` (`<repo>`: the main checkout's folder name, lowercased): the journal `decisions/<n>.md`, where `/end-grilling` wrote it, your **ledger** `ledger/<n>.md`, and the **seam notes** `notes/<n>-<ticket>.md`, where a ticket's implementer leaves what the tickets it blocks build on;
- its branches are `ship/<n>`, the integration branch, and `ship/<n>-<ticket>`.

The human already said what they want: it is in the spec, the **decision journal**, the ADRs and the tickets. Subagents cannot reach the human; every question they raise comes to you, and you send it to the **arbiter** ([arbiter.md](arbiter.md)). Only its `ESCALATE` verdicts reach the human.

The **preflight** ([preflight.sh](preflight.sh)) checked this repo before you read this:

!`"${CLAUDE_SKILL_DIR}/preflight.sh"`

On `PREFLIGHT FAIL`, tell the human each failing line and stop. The one exception: resuming a delivery whose ledger exists, `stale` lines alone are a warning; say so and go on. The **delivery rules** (`docs/agents/delivery.md`) give the targeted test and verify commands, sandbox, off-limits data and services, commit rules.

## Checks

Every check has one owner. Agents run side by side on the human's machine, so the full suite runs once per merge, never per agent:

| Role | Runs |
| --- | --- |
| Implementer, fixer | the **targeted tests**: the test files the change touches or that cover the changed code; then the red check |
| Reviewer | the targeted tests; the red check |
| Merger | **verify**, on the integration branch after the merge; one merger at a time |

The **red check** is [redcheck.py](redcheck.py): each test the diff adds must fail on the code before it. The implementer runs it before reporting `done`, so a test that proves nothing never costs a review round; the regression reviewer runs it again.

A brief asks for verify only in a merger's brief. "Nothing broke" means the targeted tests pass; verify at merge guards the rest.

An **intermittent failure** is a test outside the diff that fails, then passes when run alone. It belongs to no ticket: nobody fixes or reproduces it during the delivery. Whoever meets it names it in their report; you open one issue for it in the tracker and list it under **Not resolved**. A diff's own test that fails intermittently is that ticket's defect.

Each role runs as its own subagent type, which carries only the tools the role needs: pass it as `subagent_type` every time you spawn one.

| Role | `subagent_type` |
| --- | --- |
| Implementer, and whoever fixes findings | `ship-implementer` |
| Arbiter | `ship-arbiter` |
| Reviewer, every lens and round | `ship-reviewer` |
| Merger | `ship-merger` |
| Whole-branch review | `ship-branch-reviewer` |
| Checker | `ship-checker` |

Start every subagent with a fresh context. Brief it with **context pointers** (paths, ticket numbers, branches), never restated content. Every report it sends you is at most 10 lines; anything longer goes to a file in the delivery folder, which the report names.

Speak to the human only for a question, a merge, the end of a pause and the report. A notification that changes nothing gets no message.

## Steps

1. **Map.** Read the spec, its journal and its tickets. The **frontier** is every open ticket with no open blocker. Keep the ledger: each ticket's status, each in-flight agent's id and what it waits for, each arbiter verdict, each parked question. After a compaction, trust the ledger, git and the tracker over your summary. After a crash or a usage-limit stop, start fresh agents from the ledger and the worktrees, one at a time, rather than resuming the old ones.

2. **Branch.** The integration branch starts at the default branch's tip; if it already holds unmerged commits, resume it instead. Nothing is ever committed on the default branch.

3. **Implement.** One background **implementer** per frontier ticket, each in its own worktree. Brief:
   - its worktree and branch, based on the integration branch tip;
   - the ticket, and the seams the spec gives for this ticket;
   - the tickets it blocks, and the seam notes of its blockers;
   - report: `done | question`, behaviour changes a user could notice, decisions taken.

   How an implementer works (test-first, decides implementation choices, stops on a behaviour question, runs the targeted tests and the manual check, commits nothing) is in its subagent type; the brief does not repeat it.

4. **Arbitrate.** One fresh arbiter per **batch**, each question verbatim, with the docs' paths. A batch is what one stop produced: an implementer's questions when it stops; a review round's questions and blocking findings once all its reviewers are in, since the round's fixes leave together anyway. Each question and each blocking finding gets its own verdict.
   - `ANSWERED` or `DECIDED`: log it, send it to the asking agent (SendMessage); it resumes.
   - `ESCALATE`: **park** the ticket; the rest of the frontier keeps running.

   Ask the human only when nothing can move: every open ticket is parked or blocked by one. Then ask all parked questions in one AskUserQuestion batch, append the answers to the journal verbatim, and resume.

5. **Review.** When a ticket is `done`, three fresh reviewers in parallel, one per lens ([reviewers.md](reviewers.md)). A small fix (a few lines, one behaviour) gets one reviewer, regression lens, one round. Blocking findings go to the arbiter first (step 4), which confirms each one or downgrades it to a **known limit**. Confirmed findings go to a fresh implementer, briefed with the ticket, its worktree, the findings' paths and the verdicts, never to the one that built the ticket: that one sits near its compaction threshold, a fresh one starts small and reads only what the findings touch. It fixes them in that worktree and reports like step 3; then a new round, on the fixes only: one fresh regression reviewer checks that each finding is fixed and nothing broke. From round 2 on, the arbiter confirms only a silent loss or a wrong result on real usage; a fix of one gets a last regression round, round 3, and a blocking finding still open after it makes the ticket `stuck`. Each known limit gets one issue, opened when you note it.

6. **Merge.** A clean ticket is committed on its branch; a **merger** merges it into the integration branch and runs verify. Close the ticket the way the tracker closes work. Recompute the frontier and go to 3.

7. **Whole branch.** Once every ticket is merged or stuck, a **whole-branch reviewer** runs the `code-review` skill against the default branch; its blocking findings go through step 5.

8. **Report.** One message, in the human's language:
   - **Questions for you**: parked questions still open, with the arbiter's recommendation. A question still open at the end (a reviewer's, a ticket's) goes to an arbiter first, like any other; only `ESCALATE` reaches the human.
   - **To check in the app**: only what needs the human's eyes or real files (look and feel, real devices, real data). Every other behaviour change a user could notice, a **checker** subagent has already tried through the delivery rules' manual check; list what it saw. Then the reviewers' `visual` findings, one line each, for the human to fix or accept.
   - **Decided without you**: every `DECIDED` verdict marked `visible`, one line each.
   - **Not resolved**: stuck tickets and their findings; known limits, one line each with its issue; the issues opened for intermittent failures.
   - **Branch**: name, commits, what happens next per the delivery rules. When they open a pull request, open it yourself: the body with the `pr` skill, then `gh pr create` against the default branch.

   Then remove your worktrees.

## Pause

When the human asks to pause, **drain**: start no new ticket; drive every started ticket through review and merge. Mark the ledger `draining`. Once nothing is in flight, release what you hold (locks, sandboxes), replace the mark with the resume point, and say so in one line.
