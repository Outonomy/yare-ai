#!/bin/bash
# away.sh: a UserPromptSubmit hook, and a SessionStart hook on resume or fork.
#
# The model never sees a clock, so it can't tell a reply two minutes after its last message from one the next
# morning. Someone coming back after a while has read, at most, the session's last message; what they type next
# may lean on context they no longer have in mind, and a reply written as if they never left loses them. This hook
# tells the session how long the person was away, so it writes for someone returning.
#
# Two ways in:
# - On SessionStart with source "resume" or "fork", Claude Code gives seconds_since_last_response. That needs no
#   transcript, so it is used whenever it is there.
# - A session left open gets no such event. On each message (UserPromptSubmit) the hook finds, in the transcript,
#   when the person last typed into this session, and speaks when that was longer ago than the threshold.
# It says nothing twice for one return.
#
# Option: away_minutes (CLAUDE_PLUGIN_OPTION_AWAY_MINUTES), how long since the person's last message counts as
# away; default 30. Most replies in a live exchange come within a few minutes; a false "you are back" costs more
# than a missed one, since the session would recap to someone who is still in the thread, so the threshold sits
# well above the usual pause.
# State: one small file per session under $CLAUDE_PLUGIN_DATA (a temporary folder when that is unset).
#
# LIMIT: the transcript's format is internal to Claude Code and can change with any release. Interactive sessions
# mark who typed each message; sessions run through the Agent SDK or `claude -p` don't, and there the hook guesses
# from what is left (see typed_at), erring toward silence. If the transcript can't be read, stdin isn't what is
# expected, or python3 is not installed, the hook prints nothing and exits 0. It never blocks your message.

command -v python3 >/dev/null 2>&1 || exit 0

read -r -d '' PY <<'EOF'
import json, os, re, sys, time
from datetime import datetime

try:
    AWAY = float(os.environ.get("CLAUDE_PLUGIN_OPTION_AWAY_MINUTES") or 30) * 60
except ValueError:
    AWAY = 30 * 60
hook = json.load(sys.stdin)
event = hook.get("hook_event_name")
session = re.sub(r"[^A-Za-z0-9_-]", "", str(hook.get("session_id") or ""))
if not session:
    sys.exit(0)
now = time.time()

data = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(os.environ.get("TMPDIR") or "/tmp", "yare")
state_dir = os.path.join(data, "sessions")
state_file = os.path.join(state_dir, session + ".away.json")
try:
    with open(state_file) as f:
        state = json.load(f)
except Exception:
    state = {}

def save():
    os.makedirs(state_dir, exist_ok=True)
    with open(state_file, "w") as f:
        json.dump(state, f)

def say(gap, since):
    if gap < 2 * 3600:
        ago = f"{round(gap / 60)} minutes"
    elif gap < 36 * 3600:
        ago = f"{gap / 3600:.0f} hours"
    else:
        ago = f"{gap / 86400:.0f} days"
    when = datetime.fromtimestamp(now - gap).strftime("%a %H:%M" if gap > 20 * 3600 else "%H:%M")
    text = (f"The {since} was {ago} ago ({when}). The person has been away from this session since, and is "
            "most likely coming back from other work without this conversation in mind. They have read, at most, "
            "your last message. What they say now may lean on context they no longer hold: give them what they "
            "need of it (where things stand, what a name or a number refers to) without retelling the rest. A "
            "return often starts a conversation: answer what they ask, and hand the turn back.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))

if event == "SessionStart":
    gap = hook.get("seconds_since_last_response")
    if hook.get("source") in ("resume", "fork") and isinstance(gap, (int, float)) and gap > AWAY:
        state["noted"] = now
        save()
        say(gap, "last response in this session")
    sys.exit(0)

if event != "UserPromptSubmit":
    sys.exit(0)
# A notification Claude Code itself sends is not the person coming back.
if (hook.get("prompt") or "").lstrip().startswith("<task-notification>"):
    sys.exit(0)
transcript = hook.get("transcript_path") or ""
if not os.path.isfile(transcript):
    sys.exit(0)

def epoch(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()

def typed_at(raw):
    """When the person typed this entry (sent, or queued while a turn ran), else None.

    Interactive sessions mark a typed message with origin.kind "human". Sessions run through the Agent SDK or
    `claude -p` carry no origin at all; there any user entry that is not meta, not a tool result and not a
    tag-wrapped notice counts as typed. Counting too much can only make the last message look more recent, so the
    guess errs toward saying nothing."""
    if b'"user"' not in raw and b'"queued_command"' not in raw:
        return None
    try:
        d = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(d, dict):
        return None
    if d.get("type") == "user":
        origin = d.get("origin")
        if d.get("isMeta") or (isinstance(origin, dict) and origin.get("kind") != "human"):
            return None
        c = (d.get("message") or {}).get("content")
        items = c if isinstance(c, list) else []
        if any(isinstance(x, dict) and x.get("type") == "tool_result" for x in items):
            return None
        if origin is None:
            text = c if isinstance(c, str) else next(
                (x.get("text") or "" for x in items if isinstance(x, dict) and x.get("type") == "text"), "")
            if not isinstance(text, str) or not text.strip() or text.lstrip().startswith("<"):
                return None
    elif d.get("type") == "attachment":
        a = d.get("attachment") or {}
        origin = a.get("origin")
        if a.get("type") != "queued_command" or (isinstance(origin, dict) and origin.get("kind") != "human"):
            return None
    else:
        return None
    return epoch(d["timestamp"]) if d.get("timestamp") else None

# Read from the end: the last typed message is near it, and a transcript can be very large. The message being
# sent may already be written, so anything from the last 20 seconds is skipped.
last = None
with open(transcript, "rb") as f:
    pos = f.seek(0, os.SEEK_END)
    tail, done = b"", 0
    while pos > 0 and last is None and done < 64 << 20:
        step = min(1 << 20, pos)
        pos -= step
        f.seek(pos)
        chunk = f.read(step) + tail
        done += step
        lines = chunk.split(b"\n")
        tail = lines.pop(0) if pos > 0 else b""
        for raw in reversed(lines):
            t = typed_at(raw)
            if t is not None and t < now - 20:
                last = t
                break

if last is None or now - last <= AWAY:
    sys.exit(0)
if state.get("noted", 0) > last:  # already said, when the session was resumed
    sys.exit(0)
state["noted"] = now
save()
say(now - last, "person's previous message in this session")
EOF

python3 -I -c "
import sys
try:
    exec(compile(sys.argv[1], 'away', 'exec'))
except SystemExit:
    raise
except Exception:
    pass
" "$PY" 2>/dev/null
exit 0
