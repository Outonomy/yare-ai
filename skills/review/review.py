#!/usr/bin/env python3
"""Run an independent review as its own headless Claude Code session. See SKILL.md beside this file.

  review.py code   <checkout> [--base REF] [--pr N] [--ticket N] [--context FILE] [--agreed FILE]
                   [--with-description]
  review.py design <checkout> <doc.md> [--ticket N] [--context FILE] [--agreed FILE]
  review.py ask    <review.md> "<question>"
  review.py gate   <review.md>

code, design and ask take --dry-run, which prints the command it would run, and the prompt, without running it.
Needs the `claude` CLI and git; `gh` only for --pr and --ticket.
"""
import argparse, hashlib, json, os, re, shlex, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The reviewer's Bash is allowed these git commands. Claude Code also lets through, without asking, shell commands it
# judges read-only (cat, ls, grep and the like). Anything that writes, builds or runs tests is refused.
GIT_READ = ['git diff', 'git show', 'git log', 'git grep', 'git blame', 'git status', 'git ls-files',
            'git rev-parse', 'git merge-base']
# Variables that mark a process as running inside another Claude Code session. Removed so the reviewer starts as a
# session of its own rather than a child of the builder's. They are internal to Claude Code and may change.
PARENT_VARS = ['CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_SESSION_ID', 'CLAUDE_CODE_CHILD_SESSION',
               'CLAUDE_CODE_SESSION_ATTENDED', 'CLAUDE_PID', 'CLAUDE_EFFORT', 'CLAUDE_JOB_DIR']
ANSWER = '- Answer: '
# A finding runs from its heading to the next finding or section, whatever blank lines it holds.
FINDING = r'### \d+\..*?(?=\n### \d+\.|\n## |\Z)'
FOLLOW_UP = '\n## Follow-up'
NOT_SIGNED_IN = re.compile(r'not logged in|please run /login|invalid api key', re.I)


def die(msg):
    print(f'review: {msg}', file=sys.stderr)
    sys.exit(2)


def run(*args, cwd=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------- what the change is for ----------

def gh_json(cwd, *args):
    out = run('gh', *args, cwd=cwd)
    if not out:
        die(f"gh {' '.join(args[:3])} failed; is gh installed and signed in? --context FILE works without it")
    return json.loads(out)


def intent(cwd, a, pr=None):
    parts = []
    tickets = list(a.ticket or [])
    if pr:
        tickets += [i['number'] for i in pr.get('closingIssuesReferences', []) if i['number'] not in tickets]
    for t in tickets:
        j = gh_json(cwd, 'issue', 'view', str(t), '--json', 'title,body')
        parts.append(f"Ticket {t}: {j.get('title', '')}\n\n{j.get('body', '')}")
    for f in a.context or []:
        parts.append(Path(f).read_text().strip())
    for f in a.agreed or []:
        parts.append(f'Already settled with the owner ({f}). Work that follows it was asked for:\n\n'
                     + Path(f).read_text().strip())
    # In a second worktree the project file may live only in the main checkout, which the reviewer can't reach.
    common = run('git', 'rev-parse', '--git-common-dir', cwd=cwd)
    main = (Path(cwd) / common).resolve().parent if common else Path(cwd)
    project = main / '.yare' / 'project.md'
    if main != Path(cwd).resolve() and not (Path(cwd) / '.yare' / 'project.md').exists() and project.is_file():
        parts.append(f'The project file (.yare/project.md, from {main}):\n\n' + project.read_text().strip())
    if pr and a.with_description:
        parts.append("The builder's own description of the change (their claim, to check against the code):\n\n"
                     f"{pr.get('title', '')}\n\n{pr.get('body', '')}")
    return '\n\n---\n\n'.join(parts) or 'None given.'


def default_base(cwd, pr):
    # The pull request's base, else the remote's default branch, else a local default branch: many repositories
    # have no remote at all.
    exists = lambda r: r and run('git', 'rev-parse', '--verify', '--quiet', r + '^{commit}', cwd=cwd)
    names = [pr['baseRefName']] if pr and pr.get('baseRefName') else []
    candidates = [f'origin/{n}' for n in names] + names + [
        run('git', 'symbolic-ref', '--short', 'refs/remotes/origin/HEAD', cwd=cwd),
        run('git', 'config', 'init.defaultBranch', cwd=cwd), 'main', 'master', 'trunk']
    ref = next((c for c in candidates if exists(c)), None)
    if not ref:
        die('no base branch found (no origin/HEAD, main or master); give --base <branch>')
    base = run('git', 'merge-base', ref, 'HEAD', cwd=cwd)
    if not base:
        die(f'no merge base between {ref} and HEAD; give --base')
    return base


def fill(template, **slots):
    text = (HERE / template).read_text()
    m = re.search(r'```\n(.*?)\n```', text, re.S)
    text = m.group(1) if m else text
    for k, v in slots.items():
        text = text.replace('{' + k + '}', v)
    return text


# ---------- the reviewer session ----------

def claude_cmd(spec, resume=None):
    cmd = ['claude', '-p', '--output-format', 'json', '--restricted', '--strict-mcp-config',
           '--tools', ','.join(spec['tools']), '--permission-mode', 'dontAsk',
           '--settings', json.dumps({'permissions': {'allow': spec['allow']}})]
    if spec.get('model'):
        cmd += ['--model', spec['model']]
    if spec.get('effort'):
        cmd += ['--effort', spec['effort']]
    for d in spec.get('add_dirs', []):
        cmd += ['--add-dir', d]
    if resume:
        cmd += ['--resume', resume]
    return cmd


def call(spec, prompt, dry_run, resume=None):
    cmd = claude_cmd(spec, resume)
    if dry_run:
        print(f"cd {shlex.quote(spec['cwd'])} && {shlex.join(cmd)} <<'PROMPT'\n{prompt}\nPROMPT")
        sys.exit(0)
    env = {k: v for k, v in os.environ.items() if k not in PARENT_VARS}
    t0 = time.time()
    try:
        p = subprocess.run(cmd, input=prompt, cwd=spec['cwd'], env=env, capture_output=True, text=True,
                           timeout=spec['timeout'] * 60)
    except FileNotFoundError:
        die('no `claude` command on PATH. Install Claude Code\'s command-line tool, or review with a fresh sub-agent '
            '(SKILL.md, *Without the launcher*).')
    except subprocess.TimeoutExpired:
        return {'is_error': True, 'result': f"no reply within {spec['timeout']} minutes", '_secs': spec['timeout'] * 60}
    try:
        res = json.loads(p.stdout)
    except ValueError:
        res = {'is_error': True, 'result': p.stdout[-2000:]}
    res['_stderr'] = p.stderr[-2000:]
    res['_secs'] = round(time.time() - t0)
    return res


def failure(res):
    text = f"{res.get('result') or ''}\n{res.get('_stderr') or ''}"
    if NOT_SIGNED_IN.search(text):
        return ("**The review failed: the reviewer's `claude` is not signed in.** It runs as a separate process and "
                'needs a sign-in it can reach: Claude Code signed in on this machine (run `claude` in a terminal and '
                'sign in), or an API key in the environment. A session that signs in through a token in its own '
                'environment may not pass that token to the commands it runs. Sign in, or run this script from a '
                "terminal, or review with a fresh sub-agent instead (SKILL.md, *Without the launcher*). Running it "
                'again as it is will fail the same way.')
    return '**The review failed:** it came back empty or without findings. Read why below before running it again; ' \
           'never fill it in.'


def write_review(out, spec, res):
    body = (res.get('result') or '').strip()
    ok = not res.get('is_error') and '## Findings' in body
    head = [f"# {spec['kind']} review: {spec['label']}", '',
            f"{round(res.get('_secs', 0) / 60, 1)} min · model {spec.get('model') or 'as configured'} · "
            f"session `{res.get('session_id')}`"] + (
            [f"Follow-up: `python3 {HERE / 'review.py'} ask {out} \"…\"`"] if ok else []) + ['']
    if ok:
        start = body.find('Checked against:')
        body = body[start if 0 <= start < body.index('## Findings') else body.index('## Findings'):]
        body = re.sub(FINDING, lambda m: with_answer(m.group(0)), body, flags=re.S)
        out.write_text('\n'.join(head) + '\n' + body.rstrip() + '\n')
    else:
        out.write_text('\n'.join(head + [
            failure(res), '', '```', (res.get('result') or '')[-1500:], (res.get('_stderr') or '')[-800:], '```', '']))
    spec['session'] = res.get('session_id')
    Path(str(out) + '.json').write_text(json.dumps(spec, indent=1))
    return ok


def with_answer(block):
    """Put an empty answer line after the finding's last bullet, so a remark after it stays outside."""
    lines = block.rstrip().split('\n')
    last = max([i for i, l in enumerate(lines) if l.startswith('- ')] or [0])
    while last + 1 < len(lines) and lines[last + 1][:1] in (' ', '\t') and lines[last + 1].strip():
        last += 1
    return '\n'.join(lines[:last + 1] + [ANSWER] + lines[last + 1:]) + block[len(block.rstrip()):]


def findings(text):
    """The review's own findings. Follow-ups come after them and never add to or change them."""
    return re.findall(FINDING, text.split(FOLLOW_UP)[0], re.S)


def summary(out):
    fs = findings(out.read_text())
    sev = [m.group(1) for f in fs if (m := re.search(r'Severity:\s*(\w+)', f))]
    counts = ', '.join(f'{sev.count(s)} {s}' for s in ('Blocker', 'High', 'Medium', 'Nit') if sev.count(s))
    return f'{out}: {len(fs)} findings' + (f' ({counts})' if counts else '')


def base_spec(kind, cwd, a):
    return dict(kind=kind, cwd=str(cwd), model=a.model, effort=a.effort, timeout=a.timeout,
                tools=['Read', 'Glob', 'Grep', 'Bash'], allow=[f'Bash({g}:*)' for g in GIT_READ], add_dirs=[])


def out_path(a, kind):
    return Path(a.out or f'review-{kind}.md').resolve()


def finish(spec, prompt, a):
    out = out_path(a, spec['kind'])
    res = call(spec, prompt, a.dry_run)
    ok = write_review(out, spec, res)
    print(summary(out) if ok else f'{out}: the review FAILED. ' + failure(res).replace('**', ''))
    return 0 if ok else 1


# ---------- commands ----------

def cmd_code(a):
    cwd = Path(a.checkout).resolve()
    pr = gh_json(cwd, 'pr', 'view', str(a.pr), '--json', 'title,body,baseRefName,closingIssuesReferences') if a.pr else None
    base = a.base and (run('git', 'merge-base', a.base, 'HEAD', cwd=cwd) or die(f'no merge base with --base {a.base}'))
    base = base or default_base(cwd, pr)
    # The reviewer sees only what is committed between the base and HEAD. Reviewing anything else would pass work it
    # never saw, so stop instead.
    # Only what the review itself writes is let through: its own file and the one beside it, and the work folder.
    top = Path(run('git', 'rev-parse', '--show-toplevel', cwd=cwd) or cwd).resolve()
    out = out_path(a, 'code')
    own = {str(f.relative_to(top)) for f in (out, Path(str(out) + '.json')) if top in f.parents}
    dirty = [l for l in run('git', 'status', '--porcelain', '--untracked-files=all', cwd=cwd).split('\n')
             if l and l.split(None, 1)[-1].strip('"') not in own and not re.search(r'\s"?\.yare/', l)]
    if dirty:
        paths = [l.split(None, 1)[-1] for l in dirty]
        die(f'not committed in {cwd}: ' + ', '.join(paths[:5]) + (f' and {len(paths) - 5} more' if len(paths) > 5 else '')
            + '. The review covers only committed work, so it would pass changes it never saw. Commit the change on '
            'its own branch; a file that is not part of it, commit separately or leave out of git (.git/info/exclude '
            'ignores it without a commit).')
    n = run('git', 'diff', '--shortstat', f'{base}...HEAD', cwd=cwd)
    if not n:
        die(f'nothing to review: HEAD has no changes against the base ({base[:12]}). Commit the change on its own '
            'branch, or, if it was committed straight onto this branch, pass --base <the commit before it>.')
    spec = base_spec('code', cwd, a)
    spec.update(label=f'{cwd.name} ({n.strip()})', base=base, head=run('git', 'rev-parse', 'HEAD', cwd=cwd))
    return finish(spec, fill('code.md', base=base, intent=intent(cwd, a, pr)), a)


def cmd_design(a):
    cwd, doc = Path(a.checkout).resolve(), Path(a.doc).resolve()
    if not doc.is_file():
        die(f'no such design document: {doc}')
    spec = base_spec('design', cwd, a)
    spec['tools'] += ['WebSearch', 'WebFetch']
    spec['allow'] += ['WebSearch', 'WebFetch']
    if cwd not in doc.parents:
        spec['add_dirs'].append(str(doc.parent))
    spec.update(label=doc.name, doc=str(doc), doc_sha=sha(doc))
    return finish(spec, fill('design.md', doc=str(doc), intent=intent(cwd, a)), a)


def cmd_ask(a):
    out = Path(a.review).resolve()
    side = Path(str(out) + '.json')
    if not side.exists():
        die(f'{side} is missing; ask needs the file the review run wrote beside the review')
    spec = json.loads(side.read_text())
    if not spec.get('session'):
        die('that review has no session to continue; it failed, so run it again')
    notes = []
    # The reviewer remembers what it read. Tell it what moved, so it reads again rather than answering from memory.
    if spec['kind'] == 'design' and Path(spec['doc']).exists() and sha(spec['doc']) != spec['doc_sha']:
        notes.append(f"The design at {spec['doc']} has been revised since you last read it. Read it again before "
                     'you answer, and judge the current text.')
        spec['doc_sha'] = sha(spec['doc'])
    if spec['kind'] == 'code':
        head = run('git', 'rev-parse', 'HEAD', cwd=spec['cwd'])
        if head and head != spec.get('head'):
            notes.append(f"The checkout has moved since you last looked: it was {spec.get('head', '')[:12]} and is "
                         f"now {head[:12]}. The change is now `git diff {spec['base']} HEAD`; what moved is "
                         f"`git diff {spec.get('head', '')[:12]} HEAD`. Look at the code again before you answer.")
            spec['head'] = head
    notes.append('This is a follow-up about your review, not a new review: answer in plain prose, without headings, '
                 'and leave your findings as they are. If you are asked about a fix, say whether it does what its '
                 'finding asked and whether it broke anything it touches. Anything else you notice, put at the end, '
                 "one line each, under 'Noticed besides:'.")
    question = '\n\n'.join(notes + [a.question])
    res = call(spec, question, a.dry_run, resume=spec['session'])
    answer = (res.get('result') or '').strip()
    if res.get('is_error') or not answer:
        why = failure(res).replace('**', '') if NOT_SIGNED_IN.search(answer + res.get('_stderr', '')) else ''
        print(f"review: no answer came back. {why or answer[-500:] + ' ' + res.get('_stderr', '')[-300:]}".strip(),
              file=sys.stderr)
        return 1
    # Quoted, so nothing in a reply (a heading, a numbered finding) can read as a finding of the review.
    quoted = '\n'.join('> ' + l if l.strip() else '>' for l in answer.split('\n'))
    with out.open('a') as f:
        f.write(f"{FOLLOW_UP}, {time.strftime('%Y-%m-%d %H:%M')}\n\n**Asked:** {a.question}\n\n{quoted}\n")
    side.write_text(json.dumps(spec, indent=1))
    print(answer)
    return 0


def cmd_gate(a):
    """The serious findings and their answers: what someone other than the builder reads before handover."""
    out = Path(a.review).resolve()
    text = out.read_text()
    if '**The review failed:**' in text:
        print(f'{out}: the review failed; there is nothing to gate. Run it again.')
        return 1
    lines = text.split('\n')
    print(lines[0])
    checked = next((l for l in lines if l.startswith('Checked against:')), 'Checked against: (not stated)')
    print(checked)
    print()
    shown = unanswered = 0
    for f in findings(text):
        sev = (re.search(r'Severity:\s*(\w+)', f) or [None, ''])[1]
        ans = re.search(r'^- Answer:[ \t]*(.*)$', f, re.M)
        answer = ans.group(1).strip() if ans else ''
        if not answer:
            unanswered += 1
        if (sev in ('Blocker', 'High') or re.search(r'open choice', f, re.I)
                or re.match(r'\**declined', answer, re.I) or not answer):
            print(f.strip())
            print()
            shown += 1
    print(f'{shown} shown: every Blocker and High, every open choice, every decline and every finding without an '
          f'answer. {unanswered} without an answer.')
    return 1 if unanswered else 0


def main():
    p = argparse.ArgumentParser(description='An independent review in a separate, read-only Claude Code session. '
                                'See SKILL.md beside this file. Each command lists its own '
                                'options: review.py <command> --help')
    sub = p.add_subparsers(dest='cmd', required=True)

    def common(s):
        s.add_argument('--ticket', action='append', help='a GitHub issue number saying what it is for (needs gh); '
                       'may be repeated')
        s.add_argument('--agreed', action='append', metavar='FILE',
                       help='a file of decisions already settled with the owner; checked against, may be repeated')
        s.add_argument('--context', action='append', metavar='FILE',
                       help='a file saying what it is for: the ticket or request, pasted; may be repeated')
        s.add_argument('--model', help="the reviewer's model; default: whatever Claude Code is configured to use")
        s.add_argument('--effort', help="the reviewer's effort level; default: Claude Code's own")
        s.add_argument('--timeout', type=int, default=30, help='minutes to wait for the review (default 30)')
        s.add_argument('--out', help='the review file (default review-code.md or review-design.md here)')
        s.add_argument('--dry-run', action='store_true', help='print the command and prompt; run nothing')

    c = sub.add_parser('code', help='review a change in a checkout against its base')
    c.add_argument('checkout', help='the checkout with the change at HEAD')
    c.add_argument('--base', help='the commit or branch the change is compared with (default: the merge base '
                   "with the pull request's base, else origin/HEAD, else a local main or master)")
    c.add_argument('--pr', help='a GitHub pull request number: its base and the tickets it closes (needs gh)')
    c.add_argument('--with-description', action='store_true',
                   help="also give the reviewer the pull request's description, labelled as the builder's claim")
    common(c)
    d = sub.add_parser('design', help='review a design document before it is built')
    d.add_argument('checkout', help="the project's checkout the design lands in")
    d.add_argument('doc', help='the design document')
    common(d)
    k = sub.add_parser('ask', help='a follow-up question to the same reviewer, e.g. to look at a fix again')
    k.add_argument('review', help='the review file')
    k.add_argument('question')
    k.add_argument('--dry-run', action='store_true', help='print the command and prompt; run nothing')
    g = sub.add_parser('gate', help='print the serious findings and their answers, for whoever reads them')
    g.add_argument('review', help='the review file')

    a = p.parse_args()
    sys.exit({'code': cmd_code, 'design': cmd_design, 'ask': cmd_ask, 'gate': cmd_gate}[a.cmd](a))


if __name__ == '__main__':
    main()
