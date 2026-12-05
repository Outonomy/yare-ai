---
name: hi
description: Catch the person up when they come back to a session after being away. Started only by its command (`/yare:hi`), typed on coming back, optionally with a question to answer first.
argument-hint: "[a question to answer first]"
disable-model-invocation: true
---

# hi

The person is back in this session after being away: in other work, a meeting, overnight. They have read your last
message at most, and it didn't carry them back in. If they asked something with this (`$ARGUMENTS`), answer that
first.

They arrive from other work without this conversation in mind, and they act on what is in front of them. A
catch-up that retells the session gets skimmed, and the one thing that needed them is lost in it; one that names
things they can't place gets a question back instead of a decision. So write for that moment.

Check where things really stand before you write, rather than going by memory: if this work keeps a journal (a
`journal.md` in its folder inside the project's work folder, `.yare/work/` unless `.yare/project.md` says
otherwise), read its *Now* first; then look at the work itself, which may have moved while they were away.

## What goes in

- **Where it stands**, against what they last asked for: what is done, what is under way, what is stuck and on what.
- **What needs them.** Start with the one that matters most, with what it takes to decide it: the choice, what each
  side costs, what you would pick and why. The others come after it, one at a time; if there are several, say how
  many and take the next once this one is settled. A decision squeezed into a few words in a list gives them
  nothing to decide with.
- **What you would do next**, so a "yes" is enough to set it going. A step that is theirs alone (merging,
  publishing, spending, or what `.yare/project.md` lists under *Seen before it goes ahead*) is asked as its
  own yes, never folded into the answer to another question.

## What stays out

Test each line against that moment, not against a length. It belongs if they need it to decide, to act, or to see
where things stand, however much that is. It doesn't if it is how something was found, an identifier or a hash
they won't use, a step they know is coming, or what a file, a pull request or a document already holds: link that
instead. A link reads as something to open and act on, so one that isn't theirs to act on yet stays out, rather
than going in with a warning.

## Say what each thing is

Every name and number gets what it refers to, the first time: the ticket's number together with what it is about
("the rounding error on the Settle up screen"), never the number alone; "the Add expense dialog change", not "the
second PR". They have been elsewhere and won't remember which is which.

## Before sending

Read it as them: coming from other work without your context, about to act on what is in front of them. For each
line, would they know what it is, and what would they do with it? A name they can't place, a link they shouldn't
follow yet, a call in a few words: each fails that read. Fix it, then send, and hand the turn back: a return often
starts a conversation.
