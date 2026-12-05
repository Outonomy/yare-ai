"""Write deck.json from a short Python script, so the words are all a session has to write.

    import sys; sys.path.insert(0, '<the folder holding this file>')
    from deckgen import Deck, table
    d = Deck(__file__, 'Tally: settling up, before we build', 'What is ready to build, and what needs your call.')
    d.slide(section='Ready to build', title='…', tickets=[7], mock='settle-after', caption='…', points=['…'], say='…')
    d.slide(section='Discuss: rounding', title='…', html=table(['Option', 'Cost'], [['A', 'small']]))
    d.save()

A slide may carry decided='…': the owner's answer, shown in a green box, so the page stays a true record after a
round of comments. The script lives in the deck folder as deck.py, beside the deck.json it writes. `mock='<id>'` puts
pictures/<id>.png (rendered by mocks.py from mock/<id>.html) first among the slide's pictures.

Links: `prs` and `tickets` become links when the deck knows where they live. Pass pr_url and ticket_url as
templates with {n} (for any tracker: 'https://tracker.example/TAL-{n}'), or repo='owner/name' for GitHub. With
neither, the GitHub repository of the deck folder's `origin` remote is used if there is one; otherwise the numbers
are shown without links.

save() keeps the number of every slide whose title is unchanged, so a rerun after the first publish renumbers
nothing (build.py --freeze writes the numbers).
"""
import json
import pathlib
import re
import subprocess

TD = 'padding:8px 14px;border-bottom:1px solid #d9d9d4;text-align:left;vertical-align:top'
TH = 'padding:8px 14px;border-bottom:2px solid #9a9a94;text-align:left;font-weight:600'


def table(head, rows):
    """An HTML table with literal styles, readable on the page in either theme and in a 1920x1080 frame.

    Keep it to about four columns: a wider table shrinks its text below what a phone or a video frame shows.
    """
    h = ''.join(f'<th style="{TH}">{c}</th>' for c in head)
    r = ''.join('<tr>' + ''.join(f'<td style="{TD}">{c}</td>' for c in row) + '</tr>' for row in rows)
    return ('<table style="border-collapse:collapse;width:100%;font:21px -apple-system,system-ui,sans-serif;'
            f'color:#1d2433"><tr>{h}</tr>{r}</table>')


def github_repo(folder):
    """'owner/name' of the GitHub repository whose `origin` the folder is in, or None."""
    try:
        url = subprocess.run(['git', '-C', str(folder), 'remote', 'get-url', 'origin'],
                             capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$', url)
    return m.group(1) if m else None


def link_templates(folder, repo=None, pr_url=None, ticket_url=None):
    """{'pr': template, 'ticket': template} for the deck, from what was given or what the folder's git remote says."""
    repo = repo or (None if pr_url and ticket_url else github_repo(folder))
    if repo:
        pr_url = pr_url or f'https://github.com/{repo}/pull/{{n}}'
        ticket_url = ticket_url or f'https://github.com/{repo}/issues/{{n}}'
    return {k: v for k, v in (('pr', pr_url), ('ticket', ticket_url)) if v}


class Deck:
    def __init__(self, here, title, subtitle='', repo=None, pr_url=None, ticket_url=None, answer='page', status='',
                 video=None):
        """answer: 'page' when the page is published where comments can be left on it, 'message' anywhere else (a
        file, a plain web server), so they answer by slide number in a message. video: the deck's video, a file
        path from the deck folder ('review.mp4', copied beside the page) or an address; the page links it under the
        title. status: a line shown at the top, for what the page is now ("Decisions of 5 Dec marked on their
        slides", "Replaced by the next deck")."""
        if answer not in ('page', 'message'):
            raise ValueError("answer is 'page' or 'message'")
        p = pathlib.Path(here).resolve()
        self.dir = p.parent if p.is_file() else p
        self.deck = {'title': title, 'subtitle': subtitle, 'answer': answer,
                     'links': link_templates(self.dir, repo, pr_url, ticket_url), 'slides': []}
        if status:
            self.deck['status'] = status
        if video:
            self.deck['video'] = str(video)

    def slide(self, **k):
        if 'title' not in k:
            raise ValueError('every slide needs a title')
        if 'mock' in k:
            k['images'] = [{'src': f"pictures/{k.pop('mock')}.png"}] + k.get('images', [])
        self.deck['slides'].append(k)
        return k

    def save(self):
        f = self.dir / 'deck.json'
        titles = [s['title'] for s in self.deck['slides']]
        twice = sorted({t for t in titles if titles.count(t) > 1})
        if twice:  # numbers are kept by title, so two slides with one title would share a number
            raise SystemExit('error: two slides share a title, so their numbers could not be kept apart: ' + '; '.join(twice))
        if f.exists():
            old = json.loads(f.read_text())
            frozen = {s['title']: s['n'] for s in old['slides'] if 'n' in s}
            for s in self.deck['slides']:
                if s['title'] in frozen and 'n' not in s:
                    s['n'] = frozen[s['title']]
            used = set(map(str, old.get('used', []))) | set(map(str, frozen.values()))
            if used:   # numbers of deleted slides stay taken, so build.py never gives them to new ones
                self.deck['used'] = sorted(used)
        f.write_text(json.dumps(self.deck, indent=1, ensure_ascii=False) + '\n')
        print(f'{len(self.deck["slides"])} slides → {f}')


if __name__ == '__main__':   # imported, not run: say how to use it
    print(__doc__)
