---
name: deck-design
description: A review deck on a software design or an architecture, proposed or as it stands, with a narrated video, so the owner settles the technical shape before code is written on it. Use on "a design deck", "an architecture review", "present the design as slides", "show me how this is built", "walk me through the architecture in a deck".
---

# Deck: a design or an architecture

**Invoke the `deck` skill first**, which comes with this one: its rules, fresh reader and scripts hold, and invoking
it fills in its own paths. If you read its files instead, its folder is `${CLAUDE_SKILL_DIR}/../deck`; use that
wherever they say `${CLAUDE_SKILL_DIR}`. This adds what a design deck is: the technical shape put to the owner as
diagrams and decisions, each with its options and costs, so it is settled before code is written on it.

## The order: a proposal

1. **The problem**: what it is for, in the words of the person using the product, why now, and the constraints.
2. **How it works today**: a diagram of the parts involved, and what it can't do.
3. **The design**: components and data flow, a diagram each; a sequence where timing matters.
4. **Each decision in it**, a slide or more: the question, the options with their costs, your recommendation and
   why.
5. **Risks**, what you would test first, and how it rolls out or migrates.
6. **Every decision**, each with your recommendation.

**Before a proposal goes out, it has been reviewed** by someone who didn't write it: with `review`'s design review if
it is installed, otherwise a fresh sub-agent given the design and what it is for, asked for findings by severity: what
fails, what it can't do that it must, what a simpler design would do as well. Each point raised to the owner is a
decision on the design's slide, with both positions and your recommendation; points that were fixed are already in the
design, and no slide counts them.

## The order: how it stands

1. **The map**: the components and what talks to what, in one diagram.
2. **A flow per slide**, traced through the parts, with the files that hold it in small print.
3. **Where it hurts**, as `note`: what is fragile, duplicated or unclear.
4. **Questions** it raises, each with options and a recommendation, then every decision.

## Every item carries

- **A diagram** (`deck`'s `visuals.md`) and plain words a newcomer to the code can follow.
- **What a part does before its code name.** A name from the code reads as plain English to someone who hasn't
  seen it, and means something else: explain it the first time, or use the product's word.
- **A source for any claim that decides between options**, one the owner can open: a benchmark you ran, the
  library's documentation, the line of code. A design chosen on an unbacked claim is chosen on trust.
- **The end state.** Where the design lands in several steps, draw where it ends up, then the steps; a diagram of a
  middle step gets judged as the destination.

## The video's story

**The problem** in the user's words, **how it works today** on the diagram, **the design** built up a part at a
time (zoom and mark each part as it is named), then each decision: the options, the costs, the recommendation.

## What comes back

Answered decisions go where the project keeps its decisions (the project file's *Decisions and docs*: a design
doc, a decision record), by the project's usual route. Open ones are asked (`deck`'s `reading-back.md`).
