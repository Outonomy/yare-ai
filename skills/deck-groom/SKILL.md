---
name: deck-groom
description: A grooming deck, a batch of tickets reviewed with the owner before any of it is built, so they settle what each should do in one sitting and the build works from their answers. Use on "groom these tickets", "a grooming deck", "walk me through the batch before you build", "review deck before we build", "what do you plan to build, in slides", or when a batch of tickets is about to be built and has open choices.
---

# Deck: grooming a batch before it is built

**Invoke the `deck` skill first**, which comes with this one: its rules, fresh reader and scripts hold, and invoking
it fills in its own paths. If you read its files instead, its folder is `${CLAUDE_SKILL_DIR}/../deck`; use that
wherever they say `${CLAUDE_SKILL_DIR}`. This adds what a grooming deck is.

**To groom** a batch of tickets is to settle, with the owner, what each should do before any of it is built. The
deck holds all of that batch, each item with your recommendation, and well enough that it can be built from the
answer it gets. `coordinate`, when it is installed, offers one before its builders start; this works just as well
for anyone with a batch of tickets and a person to settle them with.

**Groom only what is understood.** A ticket whose real question is what the product should do (for whom, what it
is for, whether at all) isn't ready for a deck of screens: screens drawn on an open question get judged as screens,
and the question stays open under them. Take that question to the owner first, talked through and written down,
then groom.

**A ticket is a problem, not a spec.** Where several turn out to be one thing (adding an expense, editing one and
importing one all need the same split rules), groom them as one and say so; where one shouldn't exist, say that.
A name that only a ticket or an earlier note used is a working label, free to change; renaming something the
product already shows its users is a decision.

## The order

1. **Opening**: the batch in a line, how many items are ready and how many have an open choice, how to answer
   (true of how the deck is delivered: `deck`'s *Publishing*).
2. **Ready to build**, a slide per ticket (or a close pair): where in the product and in what situation, what
   changes, a picture of it, and what you would do as *Proposed* lines.
3. **To discuss**, a section per open choice, as many slides as it needs: what it is, how it works today (a
   screenshot), each question with its options in a line each, your recommendation and why. Tickets that share a
   design (one filter bar, one settings page) are one topic, judged as a whole: what each control means and
   whether today's design is still right, not only the line a ticket touched.
4. **Order of work**: a dependency graph, so the owner sees what waits on what.
5. **Every decision**, each with your recommendation.

## A feature that crosses several parts of a system

**Groom it by feature, not by ticket**: one deck per feature or group of related features, because a contract
between parts is judged by what it is for, which no single ticket shows. Inside a feature the order is fixed:

1. What the person sees, as pictures on each surface (web, app, email).
2. Each part's contract, the ones others depend on first, each carrying what the user sees from it.
3. Each surface's screens.

Close with an index by part: what changes in each and the order they ship in. Foundations with no user of their
own (a convention, a shared table, monitoring) get a short section of their own.

## Every item carries

**First, the why, drafted by you** from the product's docs and its tickets: who this helps, what they get, how it
fits the rest. Marked *Proposed*, for the owner to correct, never asked of them blank: a blank question costs them
the writing, a draft costs them a glance. If they keep correcting it the same way, the docs are missing something
about who the product is for; say so.

Then what it is in the user's words, how it works today, what changes, the questions, the options, your
recommendation, and its tickets linked.

- **New or changed screens are rough pictures**: the frames of each situation, with the same example data
  throughout, and under each choice what happens next. They settle the shape and the flow, not the wording: a go
  settles what an item does, not every word in its pictures.
- **A choice** shows today and the alternative as pictures, including leaving it for later and what that costs.
- **A design question** raised in review is a decision, with both positions and your recommendation.

## The video's story

Per topic: **how it works today** (a screenshot), **the problem**, **what was considered**, **the options** (a
list, each lit as it is spoken), **the recommendation**. Ready tickets get a beat or two each: where, and what
changes in the picture.

## What comes back

- Each decision with its answer, written where the batch's work is kept, so whoever builds it works from the answer
  and not from the deck. A ticket whose scope changed says so on the ticket.
- **Open decisions are asked** before building (`deck`'s `reading-back.md`). A ready ticket the owner didn't comment
  on is not approved by silence; their own "everything else is fine" approves it.
