# skills

Personal Claude Code skills, installable with [`npx skills`](https://github.com/vercel-labs/skills).

| Skill | Description |
| --- | --- |
| `end-grilling` | Ends a grilling session: writes every decision the human made, in their own words, to the decision journal (outside the repo). |
| `challenge-tickets` | Challenges a `/to-tickets` draft with three reviewers on different models, until every ticket fits one implementer's context. |
| `ship` | Ships a spec's tickets on an integration branch: each ticket implemented, reviewed until clean, then merged. |
| `setup-ship` | Prepares a repo for the other two, or checks that it still is: delivery rules up to date and true, no spec, journal or skill committed. |
| `ask-ship` | Tells you where a delivery stands in the flow and which skill comes next. |
| `clean-notes` | Cleans up raw notes from a webinar, video or meeting: fixes the writing, turns text-only slides into text, files the images worth keeping. Not part of the flow. |
| `clean-dictation` | Turns a note dictated or written as spoken into a structured report that keeps every fact, grilling you on anything unclear. Not part of the flow. |

## Why these skills

They complement [Matt Pocock's](https://github.com/mattpocock/skills), which already cover grilling, the spec and the tickets. What was missing was unattended delivery: left alone, an implementing agent comes back with questions the human already answered during the grilling, or that are implementation details.

- **`end-grilling`** keeps those answers. The spec says what was decided; the **decision journal** also keeps how it was said, what was rejected and why, and what was pushed out of scope.
- **`ship`** delivers the spec on its own. When an agent asks a question, an **arbiter** answers it from the journal and the spec, in the human's place. Only the questions nothing settles reach the human.

## The flow

```mermaid
flowchart TD
    G["/grill-with-docs<br/>you decide"] --> S["/to-spec<br/>the spec becomes an issue"]
    S --> E["/end-grilling<br/>decision journal"]
    E --> T["/to-tickets<br/>tickets as sub-issues"]
    T --> C["/challenge-tickets<br/>tickets that fit"]
    C --> T
    T --> SHIP

    subgraph SHIP["/ship + the spec's issue number: one orchestrator, many subagents"]
        direction TB
        I["Implementer<br/>one per ticket, in its own worktree, with TDD"]
        A{"Arbiter<br/>reads the journal and the spec"}
        R["Reviewers<br/>regression · edge cases · spec"]
        M["Merge into the integration branch"]
        I -- "a question" --> A
        A -- "ANSWERED / DECIDED" --> I
        I -- "done" --> R
        R -- "reproduced defect" --> I
        R -- "clean" --> M
        M -- "next ticket" --> I
    end

    A -- "ESCALATE" --> H["You<br/>only when nothing else can move"]
    H --> A
    SHIP --> RV["/code-review of the whole branch"]
    RV --> RP["Report: check in the app, decided without you, unresolved"]
```

`/grill-with-docs`, `/to-spec`, `/to-tickets`, `/tdd` and `/code-review` are Matt Pocock's skills; `/end-grilling` and `/ship` are this repo's. `/setup-ship` is not part of the flow: it prepares the repo, when `/ship` asks for it. No agent moves you along the flow: you run each step, and `/ask-ship` tells you where you stand when you lose track.

## How they work

### `end-grilling`

Run it at the end of the grilling, after `/to-spec`.

1. It rereads the conversation (or a past session, extracted by `extract-turns.py`).
2. It writes one entry per decision: what was asked, the answer verbatim, what it commits the feature to, the spec section it belongs to.
3. It shows the decisions missing from the spec and the contradictions, and fixes the spec if you accept.

The journal is never rewritten: a decision that overrides another is appended, and the earlier one is marked as superseded.

### `challenge-tickets`

Run it while `/to-tickets` quizzes you on its draft, before you approve it; what you type after the command (a ticket cap, what must be usable first) reaches every reviewer verbatim.

It reads its slicing rules from `/to-tickets` itself, so it follows them as they evolve, and gives their size bound a measure: a ticket fits when one `/ship` implementer builds it without being compacted. The measure, taken from about 120 `/ship` tickets, is in the skill file. Both sides cost: an earlier version aimed at the fewest tickets, and its merged tickets compacted, re-read their files and drew most blocking findings; reviewers that size slices for a weaker agent split too far, and each ticket pays a fixed `/ship` ceremony (three reviewers, arbiters, a merger). Three reviewers run, each on its own model (on Claude Code: Fable, Opus, Sonnet): one proposes its own breakdown without seeing the draft, one checks coverage and blocking edges, one checks each ticket's size estimate against the code and what would stall an unattended `/ship`. The result goes back to `/to-tickets`'s quiz and publish.

Skill file: `SKILL.md`.

### `ship`

Run it with the spec's issue number: `/ship 47`. Everything else follows from it: the tickets are the sub-issues of #47, the journal is `decisions/47.md`, the integration branch is `ship/47`, the ticket branches are `ship/47-<ticket>`.

The orchestrator writes no code and reads no diff: it hands out work and routes reports.

| Role | What it does |
| --- | --- |
| Implementer | One per ticket, in its own worktree, with `/tdd`. It makes implementation choices on its own and lists them. |
| Arbiter | Answers questions the way the human already did. It escalates a question only if it can be asked without mentioning code, if the answer would be noticeable, and if nothing already said settles it. |
| Reviewers | Three per ticket, one per lens: regression, edge cases, spec compliance. A defect blocks only once reproduced, and once the arbiter confirms its input is real. Two rounds, a third only for a silent loss or a wrong result. |
| Merger | Merges the clean ticket into the integration branch and runs verify, the delivery's only full-suite run. |
| Whole-branch reviewer | Runs `/code-review` on the integration branch once every ticket is merged. |
| Checker | Tries whatever changed the way the user meets it, through the delivery rules' manual check. |

Each role runs as its own Claude Code [subagent](https://code.claude.com/docs/en/sub-agents) type, `ship-<role>` (the table in `SKILL.md` names them), with only the tools that role uses and no MCP tool. A delivery starts dozens of subagents, and a general-purpose one carries Claude Code's full system prompt and every tool definition of the session that starts it, MCP servers and desktop-app tools included. Measured on the Claude desktop app (2026-12-03): each general-purpose subagent of one 45-subagent delivery started at about 38k tokens; the `ship-*` types start at 9k (arbiter) to 15k (implementer, `tdd` preloaded; `codebase-design`, preloaded since, adds about 1.5k; `find-docs`, preloaded into the implementer and the reviewer, about 2k).

Each type also pins its reasoning effort, so a delivery costs the same whatever effort the session that starts it runs at. `medium` delivered Percorso's first spec (2026-12-11, 56 subagents) with no compaction, no blocking finding left for the whole-branch review and every checker behaviour passing, and stays on the roles that execute: implementer, merger, checker, and the branch reviewer, which only runs `code-review` and hands the review itself to `ship-reviewer`s. `high` goes where the work is judgement: the reviewers, which already spent the largest share of their output thinking (41%, against 33% for implementers) in a smaller context, and find more when they reason differently from the implementer they check; and the arbiter, the cheapest role (about 3% of that delivery's output) and the one whose wrong call is the least visible, since it decides in the human's place.

Every check has one owner (the Checks section of `SKILL.md`): implementers and reviewers run the targeted tests of what they change, and only the merger runs the full suite, once per merge. Measured on 13 deliveries (2026-12-12): every agent ran the full suite, up to 16 of them side by side on an 8-core laptop, at load averages of 30 to 94. Tests with fixed timeouts then failed under that load; reviewers reported them, fixers chased them, and in 5 deliveries agents spun busy loops on every core to reproduce them. A test that fails only under load is now an **intermittent failure**: it gets an issue, outside the delivery, and a test a ticket adds waits on a condition, never on a duration. A CPU cap for agents (a systemd slice) and a cap on parallel agents were set aside: they would hide the load the pipeline makes rather than stop making it.

Nothing is ever committed on the main branch. At the end, a single message: the questions still open, what you need to check with your own eyes, what was decided without you, what is unresolved.

Skill files: `SKILL.md` (the orchestrator), `arbiter.md`, `reviewers.md`, `preflight.sh`, `redcheck.py` (the red check: each test a diff adds must fail on the code before it).

### `setup-ship`

Run it when `/ship` or `/ask-ship` sends you there, or after a change in the project's tooling. `/ship` starts with a **preflight** (`ship/preflight.sh`): a script that checks the repo before the orchestrator reads anything, and stops a new delivery whose `delivery.md` carries an older **rules version** than `setup-ship/rules-version`. Bump that number when a change alters what `delivery.md` must hold or how it is checked: each repo then goes through `/setup-ship` on its next delivery, not all at once. It follows the approach of `/setup-matt-pocock-skills`: explore, check, show, confirm, write.

| Check | What it catches |
| --- | --- |
| Shape | A template section that is missing, a leftover from an older template (journal path, branch naming, where specs live) |
| Standing | A line specific to a single delivery: a spec number, a branch name |
| True | A path that no longer exists, a command missing from the project's scripts and from the machine, a cited file that is gone |
| Clean tree | A committed spec, journal or third-party skill |
| Pointer | The missing "Delivery" entry in `CLAUDE.md` or `AGENTS.md` |

It first checks that your local copy is up to date with the remote, so it doesn't fix a file already fixed elsewhere. It checks that a command exists without running it: a full verification can take several minutes. It shows its findings and fixes, writes only after you agree, and commits nothing.

It is the one that writes `docs/agents/delivery.md` in a new repo, from `delivery-template.md`, and stamps its first line with the rules version it was checked against.

Skill files: `SKILL.md` (the four steps), `checks.md` (the checks), `delivery-template.md` (the template), `rules-version` (the rules version).

### `ask-ship`

Run it any time, with or without the spec's issue number. It checks the artifact each step leaves (delivery rules, spec, journal, sub-issues, integration branch), names the first one missing and the command that writes it, and runs nothing. Outside what `/ship` is for, it sends you to `/ask-matt`.

Skill file: `SKILL.md`, which holds the flow as a table of steps and the artifact each leaves.

### `clean-notes`

Not part of the flow. Run it on notes taken live, with the files or folder to clean: `/clean-notes notes/`. The notes keep their content, order and language; the agent acts as a copy editor, not an author.

- Slides that are mostly text are transcribed into the note and their images go to the trash, so the notes stay light and searchable. Images whose visual matters are kept, renamed after their content, given an alt text, and moved to a `screenshots/` folder beside the note.
- What your notes repeat from a slide is said once, in the slide: a note keeps only what it adds. Every cut is listed in the report.
- It asks one grouped round of questions before editing, only about what changes the structure.
- It checks no facts and runs no research: passages it cannot make sense of are listed in its report, for you to look into.

Skill file: `SKILL.md`.

### `clean-dictation`

Not part of the flow. Run it on a note you dictated or wrote the way you talk, an appointment, a meeting, a call: `/clean-dictation note.md`. Where `clean-notes` keeps the notes' order as a copy editor, this one acts as a scribe: it reorders by topic and rewrites speech as writing, without losing or adding a fact.

- It reads the neighbouring notes first and follows their format, and reads the documents the note refers to.
- It grills you on every unclear, contradictory or forgotten fact before writing; what stays unsure is marked as to be confirmed.
- It keeps apart what the other party said, what you felt, and the leads it raises itself.
- A subagent audits the result against a verbatim copy of the note and your answers.

Skill file: `SKILL.md`.

## What they expect from a project

- **A spec published as an issue**, and its tickets as sub-issues (`/to-spec`, `/to-tickets`).
- **`docs/agents/delivery.md`**: the project's delivery rules (verify command, sandbox, off-limits data and services, commit style). `/setup-ship` writes it and keeps it up to date. This file names no spec, ticket or branch: it holds for every delivery and is not rewritten from one spec to the next.
- **The `ship-*` subagents**, one per role, linked into `~/.claude/agents/` (see [Installation](#installation)). The preflight stops a delivery when one is missing.
- **Matt Pocock's skills, all of them, at the version listed under [Compatibility](#compatibility)**, and `/setup-matt-pocock-skills` run once in the repo.
- **Context7's `find-docs` skill**, preloaded into the implementer and the reviewers so they code and judge against a library's current docs: `npx skills add upstash/context7 -g --skill find-docs`.

## Where things live

| What | Where | Why |
| --- | --- | --- |
| Spec, tickets | The issue tracker | Dated, closed once delivered, out of the agents' context |
| Decision journal | `~/.local/share/ship/<repo>/decisions/<n>.md`, `<n>` being the spec's issue number | Only `ship` reads it, for one delivery; a single copy, readable from every worktree |
| `ship` ledger (ticket status, verdicts) | `~/.local/share/ship/<repo>/ledger/<n>.md` | To resume after a compaction or a crash; `/tmp` is emptied at boot |
| Seam notes | `~/.local/share/ship/<repo>/notes/<n>-<ticket>.md` | Written by the ticket that creates an interface, read by the tickets it blocks; an exploration agent before the first ticket was set aside, its notes would describe code the delivery changes |
| A delivery's branches | `ship/<n>` and `ship/<n>-<ticket>` | Named after the spec, so nothing to choose |
| Delivery rules, glossary, ADRs | The repo | They describe the present or explain a lasting choice |

None of these locations is configured per project: the same convention applies everywhere.

## When not to use them

- **A small change, a single ticket.** `ship` starts one implementer and up to three reviewers per ticket: far more expensive than the change itself. Do it directly, or with `/implement`.
- **No grilling, so no journal.** The arbiter would have nothing to answer in your place: it would decide blindly or escalate everything.
- **A need that is still fuzzy.** `ship` executes a spec, it doesn't search for the path. To explore: `/prototype` or `/wayfinder`.
- **What can only be judged by eye**: how a page looks, a real phone, real data. `ship` files it under "check in the app", it doesn't validate it.
- **A project with no verify command and no sandbox.** Reviewers block only on a reproduced defect; with no way to run the product safely, they reproduce nothing.
- **If you want to review each diff as it lands.** The principle is the opposite: you review the integration branch at the end.
- **As a team, or from a cloud session.** The journal and the ledger live on your machine: a colleague or a remote session doesn't have them.

## Compatibility

These skills call Matt Pocock's, which evolve too. Rather than tracking which of his skills each one needs, each release is tested against one version of his whole set:

| This repo | Matt Pocock's skills |
| --- | --- |
| main | v1.3.2 + 56 commits ([`7dd7987`](https://github.com/mattpocock/skills/commit/7dd7987c1ed67ba8703b93955830fc755546ec21)) |

Install his main skills at that version:

```bash
npx skills add https://github.com/mattpocock/skills/tree/7dd7987c1ed67ba8703b93955830fc755546ec21 -g
```

When asked which skills to install, select the **Mattpocock Skills** group; the **Other** group is not needed.

Flusso's spec #2 delivery (2026-12-12) ran on skills identical to `7dd7987` for every skill the flow calls; from `793bb19`, those changed only in wording, plus a mock-drift check in `tdd`. A newer version of his will probably work, but it is not tested.

## Installation

```bash
# All skills, user-level
npx skills add Schrubitteflau/skills -g

# A single skill
npx skills add Schrubitteflau/skills -g --skill ship
```

`ship` also needs its subagents, which `npx skills` does not install: link each file of the installed `ship/agents/` into `~/.claude/agents/`, so that every `npx skills update` updates them with the skill.

```bash
mkdir -p ~/.claude/agents
ln -sf ~/.agents/skills/ship/agents/ship-*.md ~/.claude/agents/
```

A file of your own with the same `name` in a project's `.claude/agents/` takes precedence, to change a role's tools for that project.

Update:

```bash
npx skills update -g
```

## Editing a skill

This repo is the source of truth. Edit here, push, then run `npx skills update -g`. Don't edit anything in `~/.claude/skills/` or `~/.agents/skills/`: the next update would overwrite it.

## Adding a skill

Create `skills/<name>/SKILL.md` (frontmatter `name` + `description`) with its supporting files next to it.
