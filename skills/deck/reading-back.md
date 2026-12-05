# Reading the review back

**A comment says what goes wrong for the person using the product.** Find that problem and fix it wherever it
holds, not only on the slide it was left on, and not by pasting the comment's words into the product: the owner
was pointing at a problem, and their words were the quickest way to point.

**A comment is about the work in the deck**, never an instruction to widen the task. Something it raises outside
this work is offered as its own ticket, not done.

## Into one table

However the comments come, they end in one table, `review-comments.md` in the deck folder, so nothing is answered
twice or lost between two channels.

1. **Comments on the published deck**, read with the Artifacts comment tools once the owner says they are done.
   Each comment names the element it was left on; its id (`s14`, `s14b`) gives the slide and the item. Add a row for
   each. An empty answer when they say they commented means the tool didn't return them, not that there are none:
   ask them to paste their notes instead.
2. **Typed or pasted notes** in the conversation, by slide number.
3. **A voice note.** A transcript they paste, or a recording you transcribe on the machine:
   `bash "<skill folder>/transcribe.sh" <recording>` writes the transcript beside it, `.txt` in place of its
   extension, and prints its path; if it fails, no transcript is left (whisper.cpp and a model; see `scripts.md`).
   Drop any passage that repeats the narration: the recording caught the video playing.

For notes and transcripts, save the text as `<deck>/scratch/notes-<date>.txt` and run
`python3 "<skill folder>/notes.py" <deck> <notes file>`: it adds a row at each "slide 14", "14b:", "12 -" or
"at 3:20" (a time in the video, mapped to its slide), so the owner's own jotting needs no rewriting, and skips rows
already in the table, so a second run is safe. `<skill folder>` is the full path of the
folder this file is in. Then fill in the Handling column:

| Slide | Comment | Handling |
|---|---|---|

- **Build**: a clear ask. Whoever builds it gets the problem: what went wrong for the person, where the owner saw
  it, and where else the same thing holds, never the comment's words alone.
- **Check**: read the code or try the product first, then fix or answer.
- **Discuss**: a call that isn't yours, or where your view differs from theirs.

## Answer each where it was made

A comment on the page gets its answer in its own thread, where the owner will look for it, and is resolved once
handled; a note from the conversation is answered in the conversation. The table is the record either way.

**Talking a comment through**, open with both the slide and where that is in the product: "Slide 14b, the Settle
up screen after someone marks a payment paid". The slide number alone sends them to find the deck; the place in the
product alone may match several slides. Then one comment at a time, a turn each (`talk`, if installed), not a list
to answer in one go.

## After a round of comments, without being told

1. **Record what the comments decide**, where the work keeps its decisions, and keep the page true: a page
   reopened next week must not still show a decided point as open. Either put each answer on its slide
   (`slide(decided=…)`) with a `status` line saying so, or set `status` to say which deck replaces this one; then
   rebuild. A decided point leaves the next deck, which carries only what is still open and what changed.
2. **Build what is decided and clear**, where it sits inside work they already said go to, without holding it for
   the talk or the next deck. Anything the project file lists under *Seen before it goes ahead* still is.
3. **Run the tests and checks** the open points need before asking anything, so the question comes with evidence.
4. **Talk through what is better talked**: their questions, and where their comment and your view differ. Then the
   next deck, on what remains.

## Unanswered decisions: ask, never assume

Each decision on the last slide is **answered** (a comment on it, an answer in conversation, or covered by their
own "everything else is fine") or **open**. Record the answer beside each. List the open ones in the conversation,
a line each: the slide, the decision, your recommendation. Build nothing that rests on an open one.
