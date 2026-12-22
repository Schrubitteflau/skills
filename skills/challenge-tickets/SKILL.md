---
name: challenge-tickets
description: "Challenge a to-tickets draft with three independent reviewers on different models, until every ticket fits one implementer's context."
disable-model-invocation: true
---

Run it while the `to-tickets` skill quizzes the human on its draft. The words after the command are the human's **constraints** (a ticket cap, what must be usable first); every brief carries them verbatim.

The **slicing rules** are those of the `to-tickets` skill: you and every reviewer read them in its skill file and apply them as they stand. This skill gives their size bound a measure, the **fit**:

- **Fit.** A ticket fits when one implementer, under the `ship` skill, builds it without its context being compacted (review fixes go to a fresh implementer). Measured on about 120 `/ship` tickets across seven repos (2026-12), the work that fits is **400 to 1,200 changed lines, tests included, touching at most 12 to 15 existing files, in one area of the code, reworking at most one existing file over ~800 lines**. Changed lines and touched files predict compaction; the length of the ticket's text and its count of criteria do not. Every large existing file the ticket must change is read whole, often many times: count it first.
- **Over.** Above the band, the implementer is compacted and re-reads what it lost: a ticket twice the band costs three to five times the tokens, takes every review round and carries most of the blocking findings. Split it.
- **Under.** Each ticket costs a fixed **ceremony** under `ship`: three reviewers, the arbiters, a merger, merge conflicts with its neighbours; about 40k output tokens and 10 to 25 minutes, whatever its size. Below ~300 changed lines the ceremony outweighs the work: merge it with a neighbour, as long as the result still fits. Merging two tickets that each fit into one that does not saves no ceremony: review grows with size.

The target is every ticket inside the fit, in as few tickets as that allows.

## Steps

1. **Draft.** Write the draft as `breakdown-v1.md` in your scratch space, in the format `to-tickets` quizzes with, adding to each ticket its **estimate**: the existing files it changes (with their line counts, read from the code), the files it adds, and its changed lines. Gather the paths the reviewers read: the spec, the decision journal where the `ship` skill keeps it (when it exists), `docs/adr/`, `docs/agents/delivery.md`, the code when there is some, and the installed skill files of `to-tickets` and `ship`. Done when the file, every estimate and the path list exist.

2. **Review.** Three fresh subagents at once, read-only, each on its own model: three different models when the harness offers them, otherwise three reasoning efforts. Brief each with **context pointers**: the paths above, the constraints verbatim, this skill's fit, over and under lines, and its **lens**:

   | Lens | Reviewer | Reads the draft | Returns |
   |---|---|---|---|
   | **Blind** | a model unlike yours, high effort | no, so it starts unanchored | its own breakdown from the spec and the code alone, each ticket with its estimate; the ticket that gives the human a first real use |
   | **Coverage** | the strongest model, high effort | yes | every user story and implementation decision owned by exactly one ticket (orphans, doubles); every slicing rule checked ticket by ticket; anything against the journal or the ADRs |
   | **Delivery** | a faster model, high effort | yes, and the `ship` skill's files | each estimate checked against the code (a file it misses, a large file it undercounts) and each ticket placed over, inside or under the fit; what stalls an unattended `ship`: tickets editing the same files in parallel, steps only the human can do (accounts, paid calls, real data, another repo), criteria a reviewer cannot check by running something; questions the spec leaves open |

   On Claude Code: Blind on `fable`, Coverage on `opus`, Delivery on `sonnet`.

   Every lens also lists its **splits** (a ticket over the fit, cut into tickets that each fit and keep the slicing rules) and its **merges** (tickets under the fit that become one that still fits). Each report: English, its findings, splits, merges and, for Blind, its breakdown, without restating the inputs. Done when all three reports are in.

3. **Synthesis.** Start from the proposal whose tickets all sit inside the fit, Delivery's estimates winning over the others where they differ. A ticket left over or under the fit names what it buys: a slicing rule that requires it (a wide refactor's batch, a prefactor), or a `ship` need (two tickets editing the same files in parallel, serialized; a spike whose outcome reshapes what follows). `ship` works every open sub-issue of the spec: a step only the human can do becomes the part an agent finishes plus what it names as left for the human, or it leaves this breakdown. Write `breakdown-v2.md`, the final numbered table with each ticket's estimate: the one source the publish reads. Done when every finding is taken or rejected with a reason.

4. **Quiz.** Hand the result to the quiz of `to-tickets`: the count before and after, and each lens's count; each ticket's estimate and where it sits against the fit; what changed and which lens caught it; rejected findings, one line each; open questions in one batch, each with your recommendation; then the table. Append each answer to the journal in the entry format of the `end-grilling` skill, and update the table. When the human asks for another round, run the same lenses on the new table, each model on a lens it has not had, each reporting only what remains. Done when the human approves.

5. **Publish.** `to-tickets` publishes from the approved table. Done when the published issues match the table one to one.
