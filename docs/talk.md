# talk

Talk something through with the agent in short turns, one idea at a time, instead of getting a report you can only
accept or reject whole.

<img src="media/talk.svg" width="560" alt="An agent chat. The agent's reply about recurring expenses is a wall of text that keeps scrolling. The person says it's too long and types /yare:talk, and the wall folds away. Then short turns: the agent says the order it means to take, gives one view at a time with a question, holds its view and asks what the person wants to prevent, and the person answers in a word or two.">

## When it's useful

- You're torn between two designs and want a second mind on the problem, not a list of pros and cons.
- You want a walkthrough of a change or a feature that you can steer as it goes.
- You left comments on something and want to go through them one by one.

## Try it

```
/yare:talk I keep going back and forth on recurring expenses. Let's talk it through.
```

```
I'm torn between a monthly reminder and adding the rent automatically. Can we talk it through before I decide?
```

```
ok, that's it. Write where we landed into the ticket.
```

Typing `/yare:talk` is the sure way to start it.

## What it does

- It says first what it means to cover, and in what order.
- It takes one idea a turn and hands the turn back with a question.
- It weighs both sides of an "A or B?", and changes its view for a reason, not a tone.
- It keeps notes of what you decide, and works from them when you end the talk.

## What it doesn't

- It changes nothing during the talk: no edits, commits or long-running tools.
- It doesn't speak; if its answers are read aloud, it keeps each turn to a few plain sentences.

Needs nothing beyond what every piece needs; see [requirements](requirements.md). The full text is in [`skills/talk/`](../skills/talk/SKILL.md).
