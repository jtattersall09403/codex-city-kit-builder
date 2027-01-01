"""The made models and sheets of a hand-over, sent on a branch of their own so that nobody builds them twice.

    python tools/export.py push <name> [folder]             after the last build of a hand-over, before its comment
    python tools/export.py take <name> <commit> [folder]    on the side that takes it in: the same files, checked by hash

<name> is the city, or city-rooms for a batch of rooms made elsewhere; folder is cities/<name>/draft/Data unless given.
`push` puts the folder on the branch export/<name>, on top of what stood there, with manifest.json: the commit it was
made at, and each file's size and sha256. Only our own things go: models and sheets under a folder Argonia, and records;
the build's working files are left behind. It refuses a tree with uncommitted work, since the commit must say what made the files, a
build that stopped or is still writing (`lite/whole.py`), a sheet whose glow or relief was not painted, and an export over the cost of docs/cost.md: a model over its kind, or the place over what a view may hold. The branch is never merged.
"""
from __future__ import annotations
import argparse, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/'tools')); import main_check; main_check.on()         # no push to main without its check
KINDS = {'.nif', '.dds', '.json', '.jsonl', '.npz', '.txt'}


def git(at, *a, ok=False):
    r = subprocess.run(['git', '-C', str(at), *a], capture_output=True, text=True)
    if r.returncode and not ok: raise SystemExit(f"git {a[0]}: {r.stderr.strip()}")
    return None if r.returncode else r.stdout.strip()


def files(folder: Path) -> dict:
    """Every file of the folder with its size and hash; one that is not ours to send stops it."""
    got = {}
    for f in sorted(p for p in folder.rglob('*') if p.is_file()):
        name = f.relative_to(folder).as_posix()
        if f.suffix.lower() not in KINDS: continue                              # working files of the build stay where they are
        if f.suffix.lower() in ('.nif', '.dds') and '/argonia/' not in f'/{name}'.lower(): raise SystemExit(f'{name} is not a model or sheet of ours: nothing is sent')
        got[name] = dict(bytes=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    if not any(n.endswith('.nif') for n in got): raise SystemExit(f'no model in {folder}: build first')
    return got


def half(folder: Path) -> list:
    """The sheets that a model names and nobody painted, where the same sheet's other files are here: a bed of embers sent without its _g has no light of its own, and no game can draw it."""
    low = lambda s: s.lower().replace('\\', '/'); have = {low(f.relative_to(folder).as_posix()) for f in folder.rglob('*.dds')}
    want = {low(m.decode('latin1')) for f in folder.rglob('*.nif') for m in re.findall(rb'textures\\argonia\\[\w\\ .-]+?\.dds', f.read_bytes(), re.I)}
    return sorted(w for w in want-have if re.sub(r'_[a-z]\.dds$', '.dds', w) in have)


def branch(url: str, name: str, at: Path, *, replace=False) -> bool:
    """A small repository of its own at `at`, with the branch's last state in it if there is one."""
    git(at, 'init', '-q', '-b', f'export/{name}'); git(at, 'remote', 'add', 'origin', url)
    # Push supplies a complete replacement tree. Only the parent and its
    # trees are needed to skip unchanged blobs, never check out old Data.
    flags = ['--filter=blob:none'] if replace else []
    if git(at, 'fetch', '-q', '--depth', '1', *flags, 'origin', f'export/{name}', ok=True) is None: return False
    if replace:
        git(at, 'update-ref', 'HEAD', 'FETCH_HEAD')
    else:
        git(at, 'reset', '-q', '--hard', 'FETCH_HEAD')
    return True


def dear(name: str, folder: Path) -> list:
    """What the export breaks of docs/cost.md, counted from the cost.json the shared nif.write left beside it."""
    d = folder.parent
    if not (d/'cost.json').is_file(): return [f'no cost.json in {d}: export with the shared nif.write of main, which counts each model']
    sys.path.append(str(ROOT/'kits/core')); from lite import cost
    if (d/'refs.jsonl').is_file() or (d/'refs').is_dir(): return cost.faults(name, d)
    P = json.loads((d/'cost.json').read_text()); return cost.models(P, None, {k for k, r in P.items() if r.get('big')})


def push(name: str, folder: Path, root: Path = ROOT) -> str:
    if git(root, 'status', '--porcelain', '--untracked-files=no'): raise SystemExit('uncommitted work: commit it, build, then push the export')
    sys.path.append(str(ROOT/'kits/core')); from lite import whole
    if why := whole.unfinished(folder.parent): raise SystemExit(f'nothing is sent: {why}')
    made, got = git(root, 'rev-parse', 'HEAD'), files(folder)
    if gone := half(folder): raise SystemExit(f"nothing is sent: models name {', '.join(gone)}, which the paint command did not make beside the sheet's other files")
    if bad := dear(name, folder): raise SystemExit('Over the cost, nothing is sent (docs/cost.md):\n' + '\n'.join(bad))
    with tempfile.TemporaryDirectory() as t:
        at = Path(t); branch(git(root, 'remote', 'get-url', 'origin'), name, at, replace=True)
        for k in ('user.name', 'user.email'): git(at, 'config', k, git(root, 'config', k, ok=True) or 'kit builder')
        [((at/'Data'/f).parent.mkdir(parents=True, exist_ok=True), shutil.copyfile(folder/f, at/'Data'/f)) for f in got]
        (at/'manifest.json').write_text(json.dumps(dict(made_at=made, files=got), indent=1) + '\n')
        git(at, 'add', '-A', '-f'); git(at, 'commit', '-q', '-m', f'{name}: export of {made[:8]}'); git(at, 'push', '-q', 'origin', f'HEAD:refs/heads/export/{name}')
    n = sum(f.endswith('.nif') for f in got)
    return f"export/{name}: {n} models, {len(got) - n} other files, {sum(f['bytes'] for f in got.values()) / 1e6:.0f} MB, made at {made[:8]}"


def take(name: str, commit: str, folder: Path, root: Path = ROOT) -> str:
    with tempfile.TemporaryDirectory() as t:
        at = Path(t)
        if not branch(git(root, 'remote', 'get-url', 'origin'), name, at): raise SystemExit(f'export/{name} is not pushed')
        said = json.loads((at/'manifest.json').read_text())
        if not said['made_at'].startswith(commit): raise SystemExit(f"export/{name} was made at {said['made_at'][:8]}, not at {commit}")
        if files(at/'Data') != said['files']: raise SystemExit(f'export/{name}: the files are not those its manifest lists')
        shutil.rmtree(folder, ignore_errors=True); shutil.copytree(at/'Data', folder)
    return f"{folder}: {sum(f.endswith('.nif') for f in said['files'])} models and {len(said['files'])} files in all, each by its hash"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = ap.add_subparsers(dest='do', required=True)
    p = s.add_parser('push'); p.add_argument('name'); p.add_argument('folder', nargs='?', type=Path)
    p = s.add_parser('take'); p.add_argument('name'); p.add_argument('commit'); p.add_argument('folder', nargs='?', type=Path)
    a = ap.parse_args(); folder = a.folder or ROOT/'cities'/a.name/'draft'/'Data'
    print(push(a.name, folder) if a.do == 'push' else take(a.name, a.commit, folder))


if __name__ == '__main__': sys.exit(main())
