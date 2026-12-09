---
name: clean-dictation
description: "Turn a note dictated or written as spoken (an appointment, a meeting, a call, an idea) into a structured report that keeps every fact, grilling the human on anything unclear."
disable-model-invocation: true
---

The human told what happened out loud, or wrote it the way they talk: the order follows their memory, facts come back twice, words are misheard, details hide in asides. You are their **scribe**: you set their account down in writing, clear, ordered by topic and concise, holding every fact they gave and none they did not. Write in the note's language.

The input is what the human named after the command: a note, sometimes with documents or media it refers to.

## Steps

1. **Read.** First copy the note verbatim to the scratchpad: step 5 compares against it. Then read, in full:
   - the **neighbours**: notes in the same folder, notes that link to this one, notes it links to. Take their format (header, links, dated follow-up sections, how documents and media are cited) as the target, and their facts as context;
   - every document or media file the note or the human points at, reached the way the environment's instructions say. A document whose facts the note retells (an exam report, a letter) is read for itself, not only through the human's summary.

   Then list every **open fact**: a passage unclear or ambiguous, a misheard word, a timing or quantity that contradicts itself, a statement a document contradicts, a name the human could not remember (a body part, a technical term, a person), and every passage that belongs to another note (another event, another appointment). Done when every neighbour and document is read and every open fact is on the list with a researched recommendation: the candidates, and how the human can check.

2. **Grill**, through the `grilling` skill, on the open facts and on the target structure (headings, which sections become notes of their own, links between them). The human's answers are facts with the same weight as the dictation, and new facts they bring are open facts too. Done when every open fact is settled by the human or marked in the note as to be confirmed (`_à confirmer_` in French), and the human has accepted the structure.

3. **Write.** Rewrite the note, and create the split-off notes with links both ways, following the neighbours' format:
   - spoken turns become written sentences; facts gather under their topic, whatever order they came in; each fact is said once;
   - every fact keeps its **source**: what the other party said or did, what the human felt or thinks, what a document states. A lead you raise yourself goes under the next steps, marked as yours;
   - approximations stay approximations ("5-10 minutes", "about"), and a name appears only once the human confirmed it;
   - a document's own text (a report's findings, a prescription) is quoted verbatim, without the human's identifiers; media are copied next to the note, never moved, and embedded where they belong.

   Before overwriting a note the human wrote, have their go-ahead. Done when every fact on the scratchpad copy and in the human's answers has a place.

4. **Link.** Add the links the structure calls for in the neighbours: one line each, at the place the link belongs, nothing else in them changed. Done when every note this run created or rewrote is reachable from the notes it follows from.

5. **Audit** for loss: one fresh subagent, read-only, briefed with the scratchpad copy, the human's answers verbatim, the documents, and the written notes. It lists every fact lost or distorted (quoting the source and what the note says, after searching every written note, since a fact may have moved) and every statement in the notes no source supports or that sounds surer than its source. Settle each finding with the human. Done when every finding is fixed or confirmed as intended.

6. **Report**, in the human's language: the notes written and linked, the facts marked as to be confirmed, the leads you raised, the audit's findings and how each was settled.
