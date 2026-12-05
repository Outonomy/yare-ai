# The journal

`journal.md` is the headline log of one stream: what a fresh session reads first to carry on. One line per event,
with a link or a path rather than the detail; anything longer than a line goes in a file the line points to.
Write it at each decision, not at the end.

```markdown
# <topic>

Started: YYYY-MM-DD
Status: active | done
Stream: <the milestone, label or ticket list this covers>
Owner sees before it goes ahead: <from the project file, or as agreed at the start>

## Now

<Two or three lines, rewritten (not appended) at each decision: where the stream stands, what is running, what
waits on the owner.>

## Builders

| Task | Ticket | Change | Status |
|---|---|---|---|
| <name> | <link> | <link, or none yet> | briefed / building / in review / handed over / merged / stopped |

## Log

- YYYY-MM-DD HH:MM <headline: what happened, with a link or a path>
```

Lines that work:

- `10:05 Batch 2 settled with the owner: batch-2.md`
- `11:40 Builder for "Settle up rounds to the cent" returned no result: reported, not retried yet`
- `14:12 Review of the Add expense dialog change answered; one finding raised to the owner: tasks/add-expense/result.md`
