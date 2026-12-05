---
name: improve
description: A retrospective on the current conversation, so the next session doing similar work goes faster. Reads the conversation for what slowed it down or went wrong, proposes a short list of improvements (a skill, a line in the project's instructions, a doc, a setting, a ticket), and changes nothing until the person picks. Use when they say "what could we improve from this session", "retro this conversation", "what should we capture from this", "how could this have gone faster", "what did we learn here".
argument-hint: "[optional focus, e.g. the long search for where config is loaded]"
---

# Improve

A retrospective on this conversation, so the next session doing similar work goes faster and gets it right sooner.
It ends with a short list of suggestions, and changes nothing until the person picks which to act on: they know which
frictions matter to them and which were one-offs, and a change to their instructions or skills is theirs to make.

A focus typed after the command (say, "the long search for where config is loaded") is a lens on top of the general
review: weight findings toward it, without limiting the review to it.

## What to look for

Read the whole conversation for what slowed things down, confused, or took extra back-and-forth. Look also at the
code, data and behaviour the session met: the system itself, not only the interaction. A serious review of a long
session almost always finds something.

**In the interaction**

- **Misunderstandings and corrections**: an instruction misread, a wrong assumption, the person re-explaining what
  they meant.
- **Errors and loops**: failed commands, wrong flags, an investigation that went in circles, something rediscovered
  that should have been written down.
- **Search friction**: many files read to find context that should have been easy to find.
- **Missing context**: the person supplying stable facts (a convention, domain knowledge, a process), or a generic
  approach used because the right one wasn't written anywhere.

**In the code and system, met along the way**

- Two implementations of one idea, outdated patterns, modules drifting apart.
- Bugs or half-done work: partial implementations, leftover TODOs, code that works by accident.
- Missing or stale documentation: a README gap, a wrong comment, an outdated example.
- Naming or an interface that breaks the project's conventions.
- Workarounds for problems that now have proper solutions.

**Bigger changes**, when the session showed something systemic:

- **A new skill** for a workflow that will recur.
- **A teaching session**, when the session walked through a repeatable process ad hoc, or the person knew a process
  well and you kept asking about it. Suggest one when the *why* and the *variations* matter more than the literal
  steps, because a question-and-answer pass gets what a one-shot draft would miss. If `learn` is installed, suggest
  running it; otherwise suggest the person walk you through the process step by step while you write it down.
- **A tool integration** (an MCP server, a script) for manual steps repeated many times.
- **A change of convention or layout**, when the session showed one costing time across many sessions.
- **A larger refactor**, as its own piece of work rather than a small ticket.

## Which to suggest

Only what is likely to recur, or systemic enough to matter. Friction specific to this one task is skipped; a
recurring pattern, a gap in what's written about a stable part of the system, or a code issue worth tracking goes in.

A few good suggestions beat many mediocre ones: a long list buries the ones worth doing, and the person stops
reading. An empty list is a fine outcome after a serious review.

Name your own mistakes plainly. A wrong assumption you made, or a step you skipped, is usually the most useful
finding, because it is exactly what the next session would repeat.

## The kinds of improvement

| Improvement | Good for |
|---|---|
| A new skill | A recurring multi-step workflow |
| A change to an existing skill | A skill that ran but had a gap or a wrong assumption |
| A line in the project's instructions file (`CLAUDE.md`) | A convention or rule that should always be in scope |
| A doc in the repository | Where things live, how parts connect, a domain fact |
| A setting | Permissions, hooks, tool behaviour |
| A tool integration | Repeated manual steps a tool could do |
| A ticket | A code issue or real product work found on the way |

Where each one lives is the project's own. If `.yare/project.md` exists, read it: its *Decisions and docs* and
*Tracker* headings say where docs and tickets go. Otherwise use what the repository plainly shows, and where it
doesn't, ask.

## The suggestions

A short numbered list. For each, a line on **what** the improvement is, **why** (the friction it addresses), and
**how** (a new file, a section of a doc, a ticket). Say when one might be a one-off, and when a change to an existing
skill rests on this one conversation alone, so the person can weigh it. Make no changes yet.

```
1. Add a ticket: the Settle up total rounds each share before summing, so it can be off by a cent
   — found while checking the Add expense fix; a test with three-way splits would show it
   — a ticket in the tracker with the files and the cause

2. Add a section to docs/architecture.md on where currency formatting lives
   — we searched for it twice and read the same four files both times

3. Add to CLAUDE.md: run the test suite with the in-memory database flag
   — the tests failed twice against the real one before we found the flag
```

If there is nothing: "I don't see any improvements worth capturing from this conversation."

## After they pick

1. **Make only the changes they chose.** This is work about the work: don't go back to the conversation's task.
2. **Changing an existing skill** needs more care than writing a new one, because a skill edited from one
   conversation tends to get fitted to that conversation's failure, and then fails on the next one. So before you
   change it:
   - read the skill whole, and read its history in git (`git log -p` on its file) for what earlier changes were for;
   - write the change so it still serves those earlier purposes;
   - prefer rewriting or removing a line to appending one, because a skill that only grows ends up with rules that
     contradict each other and none that stands out.
3. **Tickets** carry everything the conversation knows: the files, the cause, what the fix would look like. A
   one-line ticket gets rediscovered from scratch later.
4. **Commit** the changes if the project commits such files, following its own git conventions, and report what was
   done in a few lines.
