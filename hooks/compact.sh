#!/bin/bash
# compact.sh: a PreCompact hook, and a SessionStart hook on source "compact".
#
# A compaction summary is written in one pass, and what it drops first is what exists only in the conversation:
# why a decision was made, whether it was settled or only assumed, the corrections the person gave on how to work.
# Afterwards the person goes on talking as if nothing was lost.
# - Before a compaction (typed /compact or automatic), this adds to the summary's instructions what it must keep.
#   Anything typed after /compact still applies beside it. Claude Code also shows this text to the person right
#   after /compact, so it is written to be read by them too, and kept short.
# - After it, the session is told to bring its notes up to date from the summary, since the summary is now the only
#   copy and the next compaction will summarise it again. A session can't write its notes during the compaction,
#   so it writes them right after.
#
# Which notes: the journal of the work in progress, when there is one. That is a journal.md one level inside the
# project's work folder (the "Work folder" heading of .yare/project.md; .yare/work/ when unset) that
# this session has read or written. When there is none, the session is only told to check the summary against
# notes it already keeps; the hook never has it create a file nobody asked for.
#
# LIMIT: two things here are Claude Code's own behaviour and can change with any release: that a PreCompact
# hook's plain output is added to the summary's instructions, and the transcript format, read to find the
# journal. If the transcript can't be read the hook still gives its instructions, without a journal path. If the
# input can't be read or python3 is not installed, it prints nothing and exits 0. It never blocks a compaction.

command -v python3 >/dev/null 2>&1 || exit 0

read -r -d '' PY <<'EOF'
import json, os, re, sys

hook = json.load(sys.stdin)
event = hook.get("hook_event_name")
root = os.environ.get("CLAUDE_PROJECT_DIR") or hook.get("cwd") or os.getcwd()

def work_folder():
    """The project's work folder, from .yare/project.md, else the default."""
    folder = ".yare/work"
    try:
        with open(os.path.join(root, ".yare", "project.md"), encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"^#+\s*Work folder\s*\n(.*?)(?=^#|\Z)", text, re.M | re.S | re.I)
        if m:
            body = m.group(1)
            p = re.search(r"`([^`]+)`", body) or re.search(r"(\S+/)", body)
            if p:
                folder = p.group(1).strip()
    except Exception:
        pass
    folder = os.path.expanduser(folder)
    return os.path.realpath(folder if os.path.isabs(folder) else os.path.join(root, folder))

def journals():
    """Journals in the work folder this session has read or written, most recently named first."""
    work = work_folder()
    path = hook.get("transcript_path") or ""
    if not os.path.isdir(work) or not os.path.isfile(path):
        return []
    found = {}
    pat = re.compile(rb"([^\s\"'`<>()\[\]\\]*journal\.md)")
    try:
        with open(path, "rb") as f:
            for n, raw in enumerate(f):
                if b"journal.md" not in raw:
                    continue
                for m in pat.finditer(raw):
                    p = m.group(1).decode("utf-8", "replace")
                    p = os.path.realpath(p if os.path.isabs(p) else os.path.join(root, p))
                    if os.path.dirname(os.path.dirname(p)) == work and os.path.isfile(p):
                        found[p] = n
    except Exception:
        return []
    return sorted(found, key=found.get, reverse=True)[:3]

found = journals()
if found:
    where = "- the journal of this work, by its full path: " + found[0] + "."
else:
    where = "- the path of any notes this work already keeps (a plan, a notes file the person asked for)."

if event == "PreCompact":
    print("""Yare AI asks the summary to keep, ahead of anything else:
- the goal of the work, and who it is for;
- each decision with its reason, and whether it was agreed or is still the session's own assumption;
- what is open, and on whom it waits;
- each correction on how to talk or to work, in its own words where short;
- what comes next, and anything still running, with how to check on it;
""" + where + """
How things were found can go.""")
elif event == "SessionStart" and hook.get("source") == "compact":
    head = ("This session was just compacted. What it has of the earlier conversation is the summary above, written "
            "in one pass; it is now the only copy of anything the conversation held that isn't on disk, and the next "
            "compaction will summarise it again. ")
    if found:
        text = head + (f"Before you go on, read the journal of this work, {found[0]}. Where the summary holds a "
                       "decision, its reason, an open point or a correction from the person that the journal lacks, "
                       "add it there, in the journal's own form. Then continue where you were. This is "
                       "housekeeping: do it without a message about it.")
    else:
        text = head + ("This work keeps no journal, and you should not create a notes file for this. If the work "
                       "already keeps notes the person knows of (a plan, a task list, a notes file they asked for), "
                       "check the summary against them and add what they lack. Otherwise carry on; where the summary "
                       "leaves a decision you need unclear, ask rather than guess.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))
EOF

python3 -I -c "
import sys
try:
    exec(compile(sys.argv[1], 'compact', 'exec'))
except SystemExit:
    raise
except Exception:
    pass
" "$PY" 2>/dev/null
exit 0
