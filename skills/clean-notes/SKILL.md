---
name: clean-notes
description: "Clean up raw notes from a webinar, video or meeting: fix the writing, turn text-only slides into text, file the images worth keeping."
disable-model-invocation: true
---

The human took these notes live, during a webinar, a video or a meeting. Their order follows the session, their words are often the speakers', and what is there is what the human chose to keep. You are their **copy editor**: the notes come out cleaner, searchable and lighter, with the same content in the same order, in the same language.

The input is what the human named after the command: markdown notes, with their images beside them.

## Steps

1. **Read.** Every note in full, and every image, referenced or lying next to the notes: open each one and give it a class (see Images). List every structural issue: a passage or image under the wrong heading, an image referenced twice, an unreferenced image, a placeholder heading, a title copied from another session, a reference to another session, every file or folder name that breaks Layout. List every **passage not understood** (see Writing) and research each to back your recommendation: look up a name, acronym or organisation on the web, fetch a link the notes give for the exact facts. The human decides each one in step 2. Done when every image has a class, every issue is on the list, and every passage not understood has a researched recommendation.

2. **Ask.** One grouped round of numbered questions, each with your recommendation, worded so "yes" accepts it. It covers what changes the structure: layout and names (see Layout), each move of a misplaced passage or image, where each unreferenced image goes, each uncertain image (file name, one line on what it shows, your recommendation), links to sessions to come (ask for the programme so the paths are right), each passage not understood (quoted with its location, your researched recommendation and its source). Writing fixes and images with a certain class need no question; when nothing qualifies, skip the round. Done when the human has answered every question; their answers override this skill.

3. **Edit**, as the copy editor. First make every original recoverable: committed unchanged in git, or else copied whole, images included, into the scratchpad; step 4 compares against it. Apply Writing, Images and Layout to every note. Done when every line has been through Writing, every image is handled per its class, every Layout rule holds and every answer from step 2 is applied.

4. **Verify**, the loss audit: one subagent per note, in parallel, read-only. Brief each with the original (its git revision or scratchpad copy, and its images) and the cleaned note, and have it list every piece of information the original carries, in its text or in any image, that the cleaned note lost or changed, after searching the whole cleaned note for it, since it may have moved. Restore every real loss; a removal these rules allow (Say it once, interface noise) goes in the report. Done when every listed loss is restored or reported.

5. **Check.** Test on disk that every relative link and image path resolves, that every kept image sits in `screenshots/` under its new name, and that no other image is left. Links to sessions to come are expected to be broken: they go in the report. Done when every path was tested.

6. **Report**, in the human's language:
   - the layout, and the image counts: transcribed, kept (with paths), duplicates; the links to sessions to come;
   - every move and every slip you fixed, so the human checks them first;
   - every removal, quoted with its location: each copy-paste artifact, and each note cut or trimmed under Say it once, with the block that holds it;
   - each loss step 4 found and how it was settled.

   Done when every move, every slip fixed, every removal and every loss is in the report.

## Writing

- **Keep everything**: every point, every aside ("not sure I got this one"), the human's sorting. The two removals are a copy-paste artifact (a word or heading pasted twice in a row) and what Say it once cuts; both are reported.
- **Say it once**: the human notes without checking what the slide already says. A note that only rewords a transcribed block (see Images) goes. A note that adds something keeps only what it adds, in the human's words: a detail, an example, a figure, the speaker's emphasis or opinion, an aside, an explanation that makes a terse point understandable (what it means, what an item is or does, why, how), or the intent a point only implies ("concise" for "1 or 2 pages", "leave out your age" for "no date of birth"), even when the facts overlap. When it is unclear whether a note adds something, it stays whole.
- **Keep the note style**: lists and short sentences. Fix spelling, accents, capitals, punctuation and grammar; spell out texting abbreviations, and turn `=>` into a plain arrow.
- **Fix a slip when the intent is certain** from the notes or the slides: a garbled word, a reversed markdown link, a misheard acronym. A corrected acronym or name fits every example the notes give with it: a "UEE" listing Switzerland is the AELE, not the EEE. When the intent is not certain, leave the text as written and add it to the passages not understood. You restore what was meant: figures, claims and links stay as noted.
- **Quote audience questions verbatim**: copied from a chat, they are other people's words. The answers the human noted are edited like the rest.
- **Word people neutrally** wherever the notes don't settle a pronoun or a gendered agreement: a first name says nothing about gender.
- **Format an event description** copied from the event page without rewording it.

## Images

Every image gets one class:

- **Slide**: its value is its text (a presentation slide, a text-heavy screenshot). Transcribe all its text into a slide block opening `**Slide - <slide title>**`, where the image was, before the human's notes on it. Lists, tables and links become markdown, and every URL on the image is kept; decoration and logos are skipped, but the organisations a recurring logo banner names are listed once, with the speakers; what an interface screenshot shows gets one line, `*On the screenshot:* ...`, and its interface chrome (counters, filters, buttons, menus, sample listings) is skipped. Then trash the image.
- **Keep**: the visual carries what text would lose (an interface whose layout matters, a diagram, a chart, a map, an informative photo, an example the notes point at with "like this"). The image stays where it was, followed by a slide block opening `**<image title>**` with its useful text, transcribed as for a slide. The image is renamed in kebab-case, without accents, after its content, in the notes' language; moved to `screenshots/` beside the markdown; given an alt text that says what it shows.
- **Duplicate**: same content as another image, a partial build of a later slide (an animation caught halfway), or one file referenced twice. Transcribe the content once, at its first place; drop the other references and trash the copies. A slide shown again later in the talk, or a second slide whose content the first one already holds, becomes a one-line link back to the first transcription, followed by the notes taken there.

An uncertain image is a Keep until the human answers in step 2.

A **slide block** is a Pandoc fenced div: a `::: slide` line, a blank line, the transcription, a blank line, a `:::` line. The human's VS Code preview frames it as a box, so it stands apart from their notes, and a mermaid diagram or code block sits inside it as is. Audience questions and other quoted text stay in `>` quote blocks.

Rename and move with `git mv` when the notes sit in a git repository, so git records each note's and image's new path as a rename and the diff compares the cleaned note against its original; `mv` elsewhere. Every removal goes through `gio trash <path>`, so the human can restore it.

## Layout

- **One note per session**: its real title; full date, year included, and time; event link; the event description if the notes copied one; speakers; the notes in session order under clear headings; audience Q&A; other information. A placeholder heading gets a real name; a section the notes lack stays out.
- **A series of sessions** (a conference, a week of webinars): one folder per session, numbered on two digits in chronological order, the note named after its folder (`01_Topic/01_Topic.md`). Paths carry no spaces or accents.
- **A reference to another session** of the series becomes a relative link to its note, including a session yet to come, at the path its note will have; an event URL the notes or slides give for it stays beside the link.
