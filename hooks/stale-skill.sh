#!/bin/bash
# stale-skill.sh: a UserPromptSubmit hook.
#
# A long session works from the copy of a skill it loaded hours ago. When that skill's files change on disk
# (you edited it, pulled a new version, updated the plugin), the session keeps following the old copy without
# knowing. This hook tells it, at your next message, which skill changed and which files. Invoking a skill again
# renders its current text, so what needs a fresh read is a skill the session is in the middle of following, or a
# file of it read earlier; the notice asks for that and nothing more.
#
# How it knows: it reads the session transcript for the skills the session loaded ("Base directory for this
# skill: <folder>", the text a skill load adds) and for skill files it read in full or wrote itself. A file
# counts as changed when it was modified after the session last loaded the skill, read that file in full or
# wrote it. A skill is any folder holding a SKILL.md, wherever Claude Code loads it from: a project's
# .claude/skills/, your own skills folder, or a plugin. Each change is reported once.
#
# Option: skill_check_minutes (CLAUDE_PLUGIN_OPTION_SKILL_CHECK_MINUTES), how often at most it checks in one
# session; default 15. 0 checks at every message.
# State: one small file per session under $CLAUDE_PLUGIN_DATA (a temporary folder when that is unset).
#
# LIMIT: the transcript's format is internal to Claude Code and can change with any release. If a field this
# reads is missing or renamed, the transcript can't be read, or python3 is not installed, the hook prints nothing
# and exits 0. It never blocks your message; at worst it stops noticing changes.

command -v python3 >/dev/null 2>&1 || exit 0

read -r -d '' PY <<'EOF'
import json, os, re, sys, time
from datetime import datetime

def option(name, default):
    try:
        return float(os.environ.get("CLAUDE_PLUGIN_OPTION_" + name) or default)
    except ValueError:
        return default

EVERY = max(0.0, option("SKILL_CHECK_MINUTES", 15)) * 60
hook = json.load(sys.stdin)
session = re.sub(r"[^A-Za-z0-9_-]", "", str(hook.get("session_id") or ""))
transcript = hook.get("transcript_path") or ""
if not session or not os.path.isfile(transcript):
    sys.exit(0)

data = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(os.environ.get("TMPDIR") or "/tmp", "yare")
state_dir = os.path.join(data, "sessions")
os.makedirs(state_dir, exist_ok=True)
state_file = os.path.join(state_dir, session + ".stale-skill.json")
try:
    with open(state_file) as f:
        state = json.load(f)
except Exception:
    state = {}
now = time.time()
if now - state.get("last", 0) < EVERY:
    sys.exit(0)
state["last"] = now
reported = state.setdefault("reported", {})

def epoch(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()

# A skill is the nearest folder above a file that holds a SKILL.md (looking a few levels up).
_skill_cache = {}
def skill_of(path):
    if not path or not isinstance(path, str):
        return None
    d = os.path.dirname(os.path.realpath(path))
    for _ in range(5):
        if d in _skill_cache:
            return _skill_cache[d]
        if os.path.isfile(os.path.join(d, "SKILL.md")):
            _skill_cache[d] = d
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return None

loads = {}  # skill folder -> last load, or last full read of its SKILL.md
seen = {}   # file -> last full read or own write
known = {}  # skill folder -> last time any file of it was read; used when it was never loaded
MARK = re.compile(r"Base directory for this skill: (\S+)")
with open(transcript, "rb") as f:
    for raw in f:
        if b"Base directory for this skill" not in raw and b"SKILL.md" not in raw and b"skills" not in raw:
            continue
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        # Only entries of the session's own turns. A compaction re-attaches skills as first loaded, so a
        # re-attachment is not a fresh read.
        if not isinstance(d, dict) or d.get("type") != "user" or not d.get("timestamp"):
            continue
        t = epoch(d["timestamp"])
        content = (d.get("message") or {}).get("content")
        items = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
        for it in items if isinstance(items, list) else []:
            if isinstance(it, dict) and it.get("type") == "text":
                m = MARK.match(it.get("text") or "")
                if m and os.path.isfile(os.path.join(m.group(1), "SKILL.md")):
                    s = os.path.realpath(m.group(1))
                    loads[s] = max(loads.get(s, 0), t)
        r = d.get("toolUseResult")
        if not isinstance(r, dict):
            continue
        if isinstance(r.get("file"), dict):  # a Read
            fi = r["file"]
            path = fi.get("filePath")
            try:
                full = int(fi.get("startLine", 1)) <= 1 and int(fi.get("numLines", 0)) >= int(fi.get("totalLines", 1))
            except (TypeError, ValueError):
                full = False
            is_read = True
        else:  # a Write or an Edit
            path, full, is_read = r.get("filePath"), "structuredPatch" in r, False
        s = skill_of(path)
        if not s:
            continue
        known[s] = max(known.get(s, 0), t)
        if full:
            p = os.path.realpath(path)
            seen[p] = max(seen.get(p, 0), t)
            if is_read and os.path.basename(p) == "SKILL.md":
                loads[s] = max(loads.get(s, 0), t)

lines = []
for s in sorted(set(loads) | set(known)):
    base = loads.get(s) or known[s]
    changed, newest = [], 0
    for dirpath, dirs, files in os.walk(s):
        dirs[:] = [x for x in dirs if not x.startswith(".") and x not in ("__pycache__", "node_modules")]
        for name in files:
            if name.startswith(".") or name.endswith(".pyc"):
                continue
            p = os.path.join(dirpath, name)
            try:
                mt = os.stat(p).st_mtime
            except OSError:
                continue
            if mt > max(base, seen.get(os.path.realpath(p), 0)):
                changed.append(os.path.relpath(p, s))
                newest = max(newest, mt)
    if not changed or newest <= reported.get(s, 0):
        continue
    reported[s] = newest
    names = ", ".join(sorted(changed)[:4]) + (", and more" if len(changed) > 4 else "")
    lines.append(f"The skill {os.path.basename(s)} ({s}) changed on disk since this session last read it: {names}.")

with open(state_file, "w") as f:
    json.dump(state, f)

# Remove this plugin's state files for sessions untouched for a month.
for name in os.listdir(state_dir):
    p = os.path.join(state_dir, name)
    try:
        if name.endswith(".json") and now - os.stat(p).st_mtime > 30 * 86400:
            os.remove(p)
    except OSError:
        pass

if lines:
    lines.append("The copy in this conversation is the old one. If you are in the middle of following this skill, or "
                 "will rely on a file of it you read earlier, read the changed files from disk before your next step "
                 "that does. Otherwise there is nothing to do now: invoking the skill again loads its current text. "
                 "Work already finished stays as it is; if the change would alter it, say how and ask first.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": "\n".join(lines)}}))
EOF

python3 -I -c "
import sys
try:
    exec(compile(sys.argv[1], 'stale-skill', 'exec'))
except SystemExit:
    raise
except Exception:
    pass
" "$PY" 2>/dev/null
exit 0
