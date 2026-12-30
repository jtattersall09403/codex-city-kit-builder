"""The other kits' parts this scene is built from, read at one commit of each lane's branch into work/show-water. A part that has reached main is read there."""
import subprocess
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; WORK = ROOT/'work/show-water'
FROM = {'xan': ('fccb06322295173a0c2237e8558670a71b23be65', 'kits/id-xanmeer', ('kits/xanmeer-stone', 'kits/xanmeer-ruin', 'kits/drowned-xanmeer', 'cities/show-xanmeer')),
        'sap': ('c7a3f0c613c5afea04768cd08bb6b6b6e2ee414c', 'kits/id-root-canopy', ('kits/root-and-sap', 'kits/canopy', 'kits/spore-tree'))}

EXTRA = {'xan': ('kits/core/sheets/stone.py',), 'sap': ('kits/core/lite/strand.py', 'kits/core/sheets/root.py')}          # shared files that are on that lane's branch alone until it lands


def lend(name, f):
    """A shared module of a lane's branch, under its own name, where main has none yet."""
    from importlib import import_module, util
    try: import_module(name)
    except ModuleNotFoundError: spec = util.spec_from_file_location(name, WORK/'sap/extra'/f); m = util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); setattr(import_module(name.split('.')[0]), name.split('.')[1], m)


def fetch():
    for n, (sha, branch, folders) in FROM.items():
        d = WORK/n; mark = d/'.at'
        if mark.is_file() and mark.read_text() == sha: continue
        git = ['git', '-C', str(ROOT)]
        if subprocess.run([*git, 'cat-file', '-e', sha], capture_output=True).returncode: subprocess.run([*git, 'fetch', '-q', 'origin', branch], check=True)
        d.mkdir(parents=True, exist_ok=True); a = subprocess.run([*git, 'archive', sha, *folders], check=True, capture_output=True).stdout; subprocess.run(['tar', '-x', '-C', str(d), '--exclude=*/draft/*', '--exclude=*/progress/*'], input=a, check=True)
        core = d/'kits/core'
        if not core.is_symlink(): core.symlink_to(ROOT/'kits/core')
        for f in EXTRA.get(n, ()): (d/'extra'/Path(f).name).parent.mkdir(exist_ok=True); (d/'extra'/Path(f).name).write_bytes(subprocess.run([*git, 'show', f'{sha}:{f}'], check=True, capture_output=True).stdout)
        mark.write_text(sha)
    sys.path[:0] = [str(HERE), str(WORK/'xan/cities/show-xanmeer'), str(WORK/'sap/kits/root-and-sap')]


fetch()
import place                                                     # noqa: E402,F401
lend('lite.strand', 'strand.py'); lend('sheets.root', 'root.py')
import rootkit as rk                                             # noqa: E402,F401
sys.path.insert(0, str(HERE))
