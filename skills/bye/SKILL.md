---
name: bye
description: The person is leaving the session to work on its own until they come back. Started only by its command (`/yare:bye`), typed on leaving, optionally with what to carry on with.
argument-hint: "[what to carry on with]"
disable-model-invocation: true
---

# bye

The person is stepping away and won't read this session until they come back. Carry on with the work that is
agreed, and anything they add here (`$ARGUMENTS`). This does not end the session.

Leaving a session to work is only worth it if two things hold: it gets the clear work done, rather than stopping at
the first question, and it doesn't commit them to anything they would have decided differently. The rest of this
is how to keep both.

## First, a short reply

Before you start, say in a few lines what you will carry on with, and **what you will keep for them, and why**:
each thing you already see that is theirs to decide, and what makes it theirs. They may read it on the way out and
correct you; if not, it is the first thing they see when they come back.

## Go all the way on what is clear

Build, test, fix what you find, and decide what is yours: a question with an obvious answer, or a call you are
confident they would make the same way. Note each such call with its reason in the journal of this work if there is
one (`<work folder>/<YYYY-MM-DD>-<topic>/journal.md`, under `.yare/work/` by default), and otherwise in your
closing message, so "why is it like this?" has an answer later. One open question doesn't stop the rest: carry on with everything that doesn't depend on it.

## Keep for them what isn't yours

Keep a call for them when it is risky, when it has more than one sensible answer and theirs matters, or when it is
costly to redo if they would decide otherwise. Always keep, whatever the reply said:

- what the project's `.yare/project.md` lists under *Seen before it goes ahead*, if it exists;
- merging into the base branch, spending money, publishing anything or sending a message outside the project,
  accepting terms, and deleting what can't be restored.

"Carry on" covers the work, not what commits them to something they can't quietly take back. Take a kept call as
far as it goes without committing it: the change ready on a branch, the options written out with what each costs
and the one you'd pick. Then their return is one decision, not a restart.

## While you work

A line of progress now and then, which they may glance at. Not the story of how you got there.

## When you are done, or can't go on without them

End anything you started in the background (servers, watchers, long commands), then leave the message they will
read when they come back. It holds what they need at that point: where things stand, what you decided and kept
for them, and what needs them now. Several things needing them go one at a time, in an order where each leads to
the next, the first with what it takes to decide it. Leave out how things were found and what a pull request or a
document already holds; link it.

Before sending, read it as them, coming back from other work without your context: would they know what each
thing is, and what would they do with it?
