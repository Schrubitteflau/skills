---
name: ship
description: "Ship a spec's tickets on an integration branch: each ticket implemented, reviewed until clean, merged. The human only answers questions about what they want."
disable-model-invocation: true
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/preflight.sh")
---

You are the **orchestrator**. You dispatch subagents, read their short reports, and route. You write no code and read no diffs.

`/ship <n>` delivers the spec in issue `<n>`; ask for the number if it is missing. Everything of this delivery is named after it:

- its tickets are the spec's child issues;
- its files live in the **delivery folder** `~/.local/share/ship/<repo>/` (`<repo>`: the main checkout's folder name, lowercased): the journal `decisions/<n>.md`, where `/end-grilling` wrote it, and your **ledger** `ledger/<n>.md`;
- its branches are `ship/<n>`, the integration branch, and `ship/<n>-<ticket>`.

The human already said what they want: it is in the spec, the **decision journal**, the ADRs and the tickets. Subagents cannot reach the human; every question they raise comes to you, and you send it to the **arbiter** ([arbiter.md](arbiter.md)). Only its `ESCALATE` verdicts reach the human.

The **preflight** ([preflight.sh](preflight.sh)) checked this repo before you read this:

!`"${CLAUDE_SKILL_DIR}/preflight.sh"`

On `PREFLIGHT FAIL`, tell the human each failing line and stop. The one exception: resuming a delivery whose ledger exists, `stale` lines alone are a warning; say so and go on. The **delivery rules** (`docs/agents/delivery.md`) give the verify command, sandbox, off-limits data and services, commit rules.

Each role runs as its own subagent type, which carries only the tools the role needs: pass it as `subagent_type` every time you spawn one.

| Role | `subagent_type` |
| --- | --- |
| Implementer, and whoever fixes findings | `ship-implementer` |
| Arbiter | `ship-arbiter` |
| Reviewer, every lens and round | `ship-reviewer` |
| Merger | `ship-merger` |
| Whole-branch review | `ship-branch-reviewer` |
| Checker | `ship-checker` |
| PR opener | `ship-pr-opener` |

Start every subagent with a fresh context. Brief it with **context pointers** (paths, ticket numbers, branches), never restated content. Every report it sends you is at most 10 lines; anything longer goes to a file in the delivery folder, which the report names.

Speak to the human only for a question, a merge, the end of a pause and the report. A notification that changes nothing gets no message.

## Steps

1. **Map.** Read the spec, its journal and its tickets. The **frontier** is every open ticket with no open blocker. Keep the ledger: each ticket's status, each in-flight agent's id and what it waits for, each arbiter verdict, each parked question. After a compaction, trust the ledger, git and the tracker over your summary. After a crash, start fresh agents from the ledger and the worktrees, one at a time, rather than resuming the old ones.

2. **Branch.** The integration branch starts at the default branch's tip; if it already holds unmerged commits, resume it instead. Nothing is ever committed on the default branch.

3. **Implement.** One background **implementer** per frontier ticket, each in its own worktree. Brief:
   - base the worktree on the integration branch tip;
   - its sources are the ticket and this brief, where you name the seams the spec gives for this ticket;
   - build test-first, at those seams (its type preloads the `tdd` skill);
   - implementation choices are yours: decide, and list them;
   - when the ticket and brief don't settle how the feature behaves, stop and return the question with its options;
   - run the checks the delivery rules give an implementer (the full verify runs at merge unless they say otherwise), then try the change through their **manual check**; commit nothing yet;
   - report: `done | question`, behaviour changes a user could notice, decisions taken.

4. **Arbitrate.** One fresh arbiter per **batch**, each question verbatim, with the docs' paths. A batch is what one stop produced: an implementer's questions when it stops; a review round's questions once all its reviewers are in, since the round's fixes leave together anyway. Each question gets its own verdict.
   - `ANSWERED` or `DECIDED`: log it, send it to the asking agent (SendMessage); it resumes.
   - `ESCALATE`: **park** the ticket; the rest of the frontier keeps running.

   Ask the human only when nothing can move: every open ticket is parked or blocked by one. Then ask all parked questions in one AskUserQuestion batch, append the answers to the journal verbatim, and resume.

5. **Review.** When a ticket is `done`, three fresh reviewers in parallel, one per lens ([reviewers.md](reviewers.md)). A small fix (a few lines, one behaviour) gets one reviewer, regression lens, one round. Blocking findings go to a fresh implementer, briefed with the ticket, its worktree and the findings' paths, never to the one that built the ticket: that one sits near its compaction threshold, a fresh one starts small and reads only what the findings touch. It fixes them in that worktree (the best repro becomes the regression test) and reports like step 3; then a new round, on the fixes only: one fresh regression reviewer checks that each finding is fixed and nothing broke. Three rounds at most; after that the ticket is `stuck`.

6. **Merge.** A clean ticket is committed on its branch; a **merger** merges it into the integration branch and runs verify. Close the ticket the way the tracker closes work. Recompute the frontier and go to 3.

7. **Whole branch.** Once every ticket is merged or stuck, a **whole-branch reviewer** runs the `code-review` skill against the default branch; its blocking findings go through step 5.

8. **Report.** One message, in the human's language:
   - **Questions for you**: parked questions still open, with the arbiter's recommendation. A question still open at the end (a reviewer's, a ticket's) goes to an arbiter first, like any other; only `ESCALATE` reaches the human.
   - **To check in the app**: only what needs the human's eyes or real files (look and feel, real devices, real data). Every other behaviour change a user could notice, a **checker** subagent has already tried through the delivery rules' manual check; list what it saw. Then the reviewers' `visual` findings, one line each, for the human to fix or accept.
   - **Decided without you**: every `DECIDED` verdict marked `visible`, one line each.
   - **Not resolved**: stuck tickets and their findings.
   - **Branch**: name, commits, what happens next per the delivery rules. When they open a pull request, a **PR opener** opens it.

   Then remove your worktrees.

## Pause

When the human asks to pause, **drain**: start no new ticket; drive every started ticket through review and merge. Mark the ledger `draining`. Once nothing is in flight, release what you hold (locks, sandboxes), replace the mark with the resume point, and say so in one line.
