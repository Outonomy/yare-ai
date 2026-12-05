---
name: deck-demo
description: A review deck of finished work, the changes or pull requests and what changed on screen, with a narrated video, for the owner to judge as the person using the product would. Use on "demo what you built", "show me the changes", "a review deck of the PRs", "walk me through it in slides", "present this for review", "make a demo video".
---

# Deck: a demo of finished work

**Invoke the `deck` skill first**, which comes with this one: its rules, fresh reader and scripts hold, and invoking
it fills in its own paths. If you read its files instead, its folder is `${CLAUDE_SKILL_DIR}/../deck`; use that
wherever they say `${CLAUDE_SKILL_DIR}`. This adds what a demo is: the real build, shown so the owner can judge it as
the person using it would, and decide what is merged and what is fixed. It is not marketing: it shows what changed,
what it looks like, what was decided and what still looks off.

**Start from the screenshots.** Capture them from the real build, a folder per change (`112-settle-up/`, files
`01-…png` in the order shown), then let `scaffold.py` write a first `deck.py`, a slide per picture, and write the
words into it:

```bash
python3 "${CLAUDE_SKILL_DIR}/../deck/scaffold.py" <deck> <picture folder>...
```

**Show the end state.** When changes build on one another, capture every screen with all of them applied, from a
detached checkout in the deck's scratch folder (`git worktree add --detach <deck>/scratch/end <top of the stack>`;
changes that don't stack are merged into it there, never on a real branch), removed with `git worktree remove` when
the review closes. Keep the screenshot script in the deck folder, so a later round retakes them the same way. A
screen from the middle of the stack shows a state that never ships. A change still waiting on the owner's call is
shown as that decision, today and after, not as settled.

## The order: topic by topic

1. **Opening**: what is being shown, and what the owner is asked.
2. **A section per topic** (an area of the product, a flow), in the order a user would meet it: what changed, with
   as many pictures as the situation needs.
3. **Each topic ends with its own decisions and what still looks wrong**, right after the pictures they are
   about. In a block at the front they are judged before the owner has seen what they are about.
4. **Every decision**, each with your recommendation.

**The first demo of a feature shows every screen it built**, each state that matters, because the owner has seen
none of them. **A later round shows what changed** since the last deck, each with the comment it answers.

## Every item carries

- **A change**: the situation, what the person does, what happens now; *Done*; its pull request linked; real
  screenshots.
- **A decision**: what was asked for and the problem behind it, what was built instead and why, the options in a
  line each, a picture of how it looks now, your recommendation.
- **What still looks wrong**, as the slide's `note`, never tidied away: it is often the thing most worth a comment.
- **New wording on screen**, quoted, and read as a user would read it.
- **Where the built screen departs from what was agreed** before building, a line saying how and why, in the
  product's terms, never who did it: "Settle up keeps the old list behind Show every debt, since a housemate checking
  the arithmetic needs it", not "the builder kept the old list".
- **A review finding that was declined** is a decision on its topic's slide, with both positions (the reviewer's
  and the builder's) and your recommendation. A finding declined quietly is one the owner never got to weigh.
  Findings that were fixed are already in the pictures, and no slide counts them.

## The video's story

Per topic: **how it was** (the Before alone, with its problem), **what was wrong with it**, **what changed** (the
pair, zoomed together on each detail). The decisions close it, each lit as it is spoken. `deck`'s
`example-story.py` is a demo of exactly this shape.

## What comes back

The review table (`deck`'s `reading-back.md`): **Build** rows go to whoever builds the fix, as the problem to fix
wherever it holds; **Check** rows you read and answer; **Discuss** rows are talked through one at a time. A change
the owner didn't comment on is not approved by silence, and merging is theirs to do, not yours.
