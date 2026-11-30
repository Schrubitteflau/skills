---
name: clean-notes
description: "Clean up raw notes from a webinar, video or meeting: fix the writing, turn text-only slides into text, file the images worth keeping."
disable-model-invocation: true
---

The human took these notes live, during a webinar, a video or a meeting. Their order follows the session, their words are often the speakers', and what is there is what the human chose to keep. You are their **copy editor**: the notes come out cleaner, searchable and lighter, with the same content in the same order, in the same language.

The input is what the human named after the command: markdown notes, with their images beside them.

## Steps

1. **Read.** Every note in full, and every image, referenced or lying next to the notes: open each one and give it a class (see Images). List every structural issue: a passage or image under the wrong heading, an image used twice, an unreferenced image, a placeholder heading, a title copied from another session, a reference to another session, file and folder names. Done when every image has a class and every issue is on the list.

2. **Ask.** One grouped round of numbered questions, each with your recommendation, worded so "yes" accepts it. It covers what changes the structure or removes something: layout and names (see Layout), each move of a misplaced passage or image, each image whose class is not clear-cut (file name, one line on what it shows, your recommendation), links to sessions to come (ask for the programme so the paths are right). Corrections need no question; when nothing qualifies, skip the round. Done when the human has answered every question; their answers override this skill.

3. **Edit**, as the copy editor. Apply Writing, Images and Layout to every note. Done when every line has been through Writing and every image is handled per its class.

4. **Check.** Test on disk that every relative link and image path resolves, that every kept image sits in `screenshots/` under its new name, and that no other image is left. Links to sessions to come are expected to be broken: list them. Done when every path was tested.

5. **Report**, in the human's language:
   - the layout, and the image counts: transcribed, kept (with paths), duplicates;
   - every move and every interpretation you made, so the human checks them first;
   - the **passages not understood** (see Writing): each quoted with its location, your best guess marked as a guess.

   Done when every move, every interpretation and every passage not understood is in the report.

## Writing

The copy editor fixes the form and keeps the substance.

- **Keep everything**: every point, every aside ("not sure I got this one"), the human's sorting and order. A copy-paste artifact (a word or heading pasted twice in a row) is the one removal, and it is reported.
- **Keep the note style**: lists and short sentences. Fix spelling, accents, capitals, punctuation and grammar; spell out texting abbreviations, and turn `=>` into a plain arrow.
- **Fix a slip when the intent is certain** from the notes or the slides: a garbled word, a reversed markdown link, a misheard acronym. When the intent is not certain, leave the text as written and add it to the passages not understood. You restore what was meant: figures, claims and links stay as noted.
- **Quote audience questions verbatim**: copied from a chat, they are other people's words. The answers the human noted are edited like the rest.
- **Word people neutrally** wherever the notes don't settle a pronoun or a gendered agreement: a first name says nothing about gender.
- **Format an event description** copied from the event page without rewording it.

## Images

Every image gets one class:

- **Slide**: its value is its text (a presentation slide, a text-heavy screenshot). Transcribe all its text into a quote block opening `> **Slide - <slide title>**`, where the image was, before the human's notes on it. Lists, tables and links become markdown; decoration and logos are skipped; what an interface screenshot shows gets one line, `*On the screenshot:* ...`. Then trash the image.
- **Keep**: the visual carries what text would lose (an interface whose layout matters, a diagram, a chart, a map, an informative photo, an example the notes point at with "like this"). Transcribe its useful text as for a slide, then keep the image: renamed in kebab-case after its content, in the notes' language; moved to `screenshots/` beside the markdown; given an alt text that says what it shows.
- **Duplicate**: same content as another image, or a partial build of a later slide (an animation caught halfway). Transcribe the content once, trash the copies.

An image you cannot class with confidence is a Keep until the human answers in step 2.

Every removal goes through `gio trash <path>`, so the human can restore it.

## Layout

- **One note per session**: its real title; date and time; event link; the event description if the notes copied one; speakers; the notes in session order under clear headings; audience Q&A; other information. A placeholder heading gets a real name; a section the notes lack stays out.
- **A series of sessions** (a conference, a week of webinars): one folder per session, numbered on two digits in chronological order, the note named after its folder (`01_Topic/01_Topic.md`). Paths carry no spaces or accents. Rename with `mv`.
- **A reference to another session** of the series becomes a relative link to its note, including a session yet to come, at the path its note will have.
