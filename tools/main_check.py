"""What a commit passes before it goes to `main`: the tests, and one place built as real game files.

    python tools/main_check.py [COMMIT] [WHAT MAIN IS NOW]      the hook tools/hooks/pre-push runs this for every push to main
    python tools/main_check.py on                               switches the hook on in this clone (the tools do it by themselves)

It runs in a checkout of its own of that very commit, so nothing of yours is touched, and a file you forgot to commit is missed
here and not by everybody else. The place is the dressing kit, because it writes its models through the same writer as every
city: each shape once, and no sheets, since painting takes ten minutes and the tests paint small ones. A push that changes words and pictures alone is let through. nifly has to be built, since a test that is skipped proves nothing.
"""
import os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PLACE = 'cities/dressing/build.py'
LIVE = re.compile(r'from lite|import lite|from sheets|core/furnish|\blite\.')
TOOLS = {f'test_{n}.py' for n in ('register', 'handover', 'export', 'solved', 'furnished', 'studied', 'loose', 'closeup', 'ownlook', 'scores', 'shared', 'main_check')}
# Shapes a test makes once: each file's name holds the sum of all the code that makes it, so an old one is never taken for a new one.
KEPT = ('work/ts',)
WORDS = ('.md', '.jpg', '.png', '.webp')


def git(*a, **k): return subprocess.run(['git', '-C', str(ROOT), *a], capture_output=True, text=True, **k)


def on():
    """The hook is switched on wherever a tool of the kit runs. A clone that has hooks of its own is left as it is."""
    try:
        if not git('config', 'core.hooksPath').stdout.strip(): git('config', 'core.hooksPath', 'tools/hooks')
    except OSError: pass


def words_only(names): return bool(names) and all(n.endswith(WORDS) for n in names)


def carry(a, b):
    """What was made for one checkout serves the next: half a minute less for every push."""
    for k in KEPT:
        for f in (a/k).glob('*-*.pkl'):
            if not (b/k/f.name).exists(): (b/k).mkdir(parents=True, exist_ok=True); shutil.copy2(f, b/k/f.name)


def living(tree):
    """The tests of what sessions build with today: the light kit, the sheets, the furnishing and the tools. The rest are of finished cities whose
    work files are not in the repository, and do not start in a fresh checkout."""
    return sorted(str(f.relative_to(tree)) for f in (tree/'tests').glob('test_*.py') if f.name in TOOLS or LIVE.search(f.read_text()))


def main(sha='HEAD', old=''):
    names = git('diff', '--name-only', old, sha).stdout.split('\n')[:-1] if old.strip('0') else []
    if old.strip('0') and git('merge-base', '--is-ancestor', old, sha).returncode:
        print('main: it has moved on: git fetch, git merge origin/main, push again'); return 1
    if words_only(names): print('main: words and pictures alone, nothing to run'); return 0
    ny = Path(os.environ.get('NIFLY') or ROOT/'work/scratch/nifly')
    if not (ny/'build/libnifly.a').exists():
        print(f'main: nifly is not built in {ny}, so no model can be written: run targets/skyrim-se/compile.sh once, then push again'); return 1
    with tempfile.TemporaryDirectory(prefix='main-check-') as d:
        tree = Path(d)/'kit'; got = git('worktree', 'add', '-q', '--detach', str(tree), sha)
        if got.returncode: print(got.stderr); return 1
        try:
            carry(ROOT, tree)
            env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')} | dict(NIFLY=str(ny.resolve()))
            for what, cmd in (('one place build', [PLACE, '--no-sheets', '--one-make']), ('the tests', ['-m', 'pytest', '-q', '-p', 'no:cacheprovider', *living(tree)])):
                t = time.time(); r = subprocess.run([sys.executable, *cmd], cwd=tree, env=env, capture_output=True, text=True); out = (r.stdout+r.stderr).strip()
                print(f'main: {what}: {"passed" if not r.returncode else "FAILED"}, {time.time()-t:.0f} s', flush=True)
                if r.returncode: print(out[-3500:]+'\nmain: not pushed. Cure it, commit, push again.'); return 1
            carry(tree, ROOT)
        finally: git('worktree', 'remove', '--force', str(tree))
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['on']: on(); sys.exit(0)
    sys.exit(main(*sys.argv[1:3]))
