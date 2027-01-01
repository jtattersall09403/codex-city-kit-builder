"""What you made for everyone reaches everyone the hour it works: docs/kits.md, "What is shared, and how far", levels a to c and the pages.

    python tools/shared.py owed [REF]        the shared files your branch holds and main does not; exit 1 while there are any
    python tools/shared.py send "what it is" [FILE...]    puts them on main: a clean copy of main, your files laid in, main's own check, one push

Merge origin/main into your branch first: `send` lays whole files over main's, so your copy must hold what main has. Send one thing at a time, with
its test and its line on the page that owns it. What stays with you: your kits/<kit>, your cities/show-<lane>, docs/identities/<lane>."""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = re.compile(r'^(kits/core/|tools/|review/|src/|viewer/|skills/authoring/|docs/[^/]+\.md$|docs/images/(solved|shared)/|docs/identities/[^/]+\.md$|AGENTS\.md$|tests/)')
OWN = re.compile(r'^(kits/core/furnish/made/|docs/kits\.md$)')          # each kit's own measured pieces; a page that register.py writes


def git(*a, at=ROOT, ok=False):
    r = subprocess.run(['git', *a], cwd=at, capture_output=True, text=True)
    if r.returncode and not ok: raise SystemExit(f"git {' '.join(a[:3])}: {(r.stderr or r.stdout).strip()[-400:]}")
    return r.stdout if not r.returncode else ''


def shared(path, text=''):
    """A test belongs to everyone unless it is of one kit or one show."""
    if not SHARED.match(path) or OWN.match(path): return False
    return not (path.startswith('tests/') and re.search(r'show-[a-z]|kits/(?!core\b|register|materials)[a-z]', text))


def owed(ref='HEAD', main='origin/main', at=ROOT):
    """What the branch changed since it left main and main does not hold in the same words."""
    mine = set(git('diff', '--name-only', '--diff-filter=AM', f'{main}...{ref}', at=at).split('\n')) & set(git('diff', '--name-only', main, ref, at=at).split('\n'))
    return sorted(p for p in mine if p and shared(p, git('show', f'{ref}:{p}', at=at, ok=True) if p.startswith('tests/') else ''))


def send(what, files=(), at=ROOT):
    git('fetch', '-q', 'origin', 'main', at=at)
    if git('rev-list', '--count', 'HEAD..origin/main', at=at).strip() != '0': raise SystemExit('merge origin/main into your branch first, and commit')
    todo = owed(at=at); bad = sorted(set(files)-set(todo))
    if bad: raise SystemExit(f"not shared, not committed, or on main already: {', '.join(bad)}")
    todo = list(files) or todo
    if not todo: return []
    with tempfile.TemporaryDirectory() as t:
        w = Path(t)/'main'; git('worktree', 'add', '-q', '--detach', str(w), 'origin/main', at=at)
        try:
            git('sparse-checkout', 'disable', at=w, ok=True)
            git('checkout', git('rev-parse', 'HEAD', at=at).strip(), '--', *todo, at=w)
            os.environ.setdefault('KIT_PYTHON', sys.executable)          # the push hook runs main's check with this Python
            hooked = (w/'tools/hooks/pre-push').exists() and git('config', 'core.hooksPath', at=w, ok=True).strip() == 'tools/hooks'          # then the push itself is checked: once, or main moves on meanwhile
            if not hooked and (w/'tools/main_check.py').exists() and subprocess.run([sys.executable, 'tools/main_check.py'], cwd=w).returncode: raise SystemExit("main's check is red with these files laid in: nothing was sent. A thing they need may be missing from the list")
            git('commit', '-qm', what, at=w); git('push', '-q', 'origin', 'HEAD:main', at=w)
        finally: git('worktree', 'remove', '--force', str(w), at=at, ok=True)
    return todo


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'send': print(*send(sys.argv[2], sys.argv[3:]) or ['nothing to send'], sep='\n')
    elif len(sys.argv) > 1 and sys.argv[1] == 'owed':
        git('fetch', '-q', 'origin', 'main', ok=True); o = owed(*sys.argv[2:3]); print('\n'.join(o) or 'main holds every shared thing of this branch'); sys.exit(bool(o))
    else: raise SystemExit(__doc__)
