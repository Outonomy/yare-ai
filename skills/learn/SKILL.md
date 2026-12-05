---
name: learn
description: The person teaches Claude a process or topic step by step, and it is captured as a lasting skill or doc, with the why and the variations a one-shot draft would miss. Use when they say "let me teach you how we …", "let's do a learning session", "I want you to learn how to …", "I'll show you how this is done", "walk through it with me and write it down as a skill".
argument-hint: "[what is being taught]"
---

# Learn

The person teaches you something that will be done again, usually in other situations than today's. **What you are
after is the why and the shape of it, not one instance**, so that a future session can do it well without this
conversation. A list of today's steps breaks the first time the input is different; the reasons and the variations
are what let a later session adapt.

The result is a lasting file in the project: a skill, a doc, or an addition to the project's instructions file
(`CLAUDE.md`). Not a memory entry, which the person can't easily read, review or share.

This is a mode with a clear start and end. If you picked it up from something they said rather than from the
command, ask first: "It sounds like you want to teach me how to `<topic>`. Shall we do it as a learning session?"

**The person is the source of truth.** Don't fill gaps from the code or the web; ask them. What you'd find on your
own is the generic version, and the point is to capture how it's done here and why. Reading the code to ask a
sharper question, or to check what they say against what is there, is different and often finds what they forgot.

## Flow

1. **Frame it.** What is it, what does doing it accomplish, when is it done (what triggers it, what must be true
   first, how often), and how much does it vary from one time to the next (inputs, places, people)? Don't start the
   example until the frame is clear: the frame tells you which parts of the example are the process and which are
   just today.

   Ask too whether the example is to be done for real today or only walked through. Doing it is often how gaps show,
   but it turns a teaching session into changes across the project, and that is the person's call, not a side
   effect of being taught.

2. **Look for what already covers it**: the skills this session can see (its skill list, `.claude/skills/`) by name
   and description, the project's docs, its instructions file (`CLAUDE.md`, `AGENTS.md`), and any draft left by an earlier learning session. If something overlaps, say so and ask whether
   to extend it or capture something new. Extending is the default: one process is often taught over several
   sessions, and two half-skills for the same thing contradict each other.

3. **Open a draft** and write into it as you go, so nothing depends on the conversation surviving: in the project's
   work folder if it has one (the *Work folder* heading of `.yare/project.md`, default `.yare/work/`),
   otherwise a scratch file you name to the person. When extending an existing file, the draft is the buffer before
   merging.

4. **Walk through the example one step at a time.** For each step:
   - do it or watch it, as agreed in the frame;
   - ask why this step, why now, why this value;
   - ask when it would look different, be skipped, or need another tool, value or place;
   - ask what goes wrong, how you'd notice, and how you'd recover;
   - say it back as a rule that would hold next time, and let them correct it;
   - write it into the draft with its why.

   These are the ground to cover, not one turn's questions. Ask one or two at a time, the ones the next part
   depends on: a list of five makes the person fill in a form instead of teaching, and the answers get shorter and
   lose their why. So a step takes several exchanges, and a whole session often runs to dozens: going much faster
   usually means the why was skipped. Move on only when the step is solid.

5. **Recap when they say it's done.** Go through the captured steps from the top and rethink each against the
   others: the order, the branches that only apply sometimes, steps that are really parts of another. Check each
   step's why: one that only restates the rule ("text goes in the strings file") is not a reason, even when the
   project's instructions state the rule the same way, and the reason is the part a later session can't recover.
   Raise the questions the recap brings up, those missing reasons first, and ask about prerequisites, pitfalls, who
   else does this, and related processes.

6. **Choose the form and a name.** Recommend one with your reason, or lay out the options if several fit, and
   confirm before writing. Where it lives follows from when it has to come up:

   | What was taught | Where it goes |
   |---|---|
   | A multi-step process that should start when someone describes it in their own words | a skill, `.claude/skills/<name>/SKILL.md` |
   | A process only ever started on purpose | a skill the person types, with `disable-model-invocation: true` in its frontmatter |
   | Reference other work draws on: conventions, where things live, how parts connect | a doc in the project's docs (the *Decisions and docs* heading of `.yare/project.md`, or wherever the repository keeps them) |
   | A rule that should always be in scope | a few lines in `CLAUDE.md` |

7. **Write the file so it stands alone**: when to use it (clear triggers), prerequisites, the steps with their why
   written inline (a separate rationale section gets skipped; where you couldn't get a reason, say "reason not given"
   rather than restating the rule as one), the variations and how to choose between them, what
   goes wrong and how to recover, a short *Not yet covered* section for variants mentioned but not walked through,
   and links to related skills and docs. When extending, keep what is there: add, refine or generalize, and never
   silently remove earlier work, which was taught for a reason this session may not have seen.

8. **Ask about gaps** before closing: other kinds of input, other places or environments, edge cases not hit today,
   neighbouring processes that would benefit. Note them under *Not yet covered*.

9. **Close explicitly, then stop.** Don't start using the new file or drift into other work; they'll say what's
   next.

   ```
   Learning session complete.

   Captured as: <path>
   Kind: <skill | doc | CLAUDE.md addition>
   How it starts: <the phrases that bring it up, or the command>

   Gaps noted for next time: <one line, or "none">
   ```

10. **Delete the draft** once the file is written and confirmed: it was a working buffer, and a stale draft beside
    the real file misleads the next session.

After the session, leave the mode: no learning-style questions about the next task.

If `improve` is installed, it may suggest a learning session when a conversation walked through a process that is
worth capturing this way.
