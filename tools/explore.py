"""Packs the review scenes of a city for the owner's page, and draws their pictures.

    python tools/explore.py <city> [--scenes a,b] [--pictures [--views a:1,a:3]] [--walk] [--all] [--folder DIR] [--library DIR] [--out DIR]

It reads cities/<city>/scenes.json, draft/ and draft/Data, and writes work/explore/<city>/<scene>/ and pictures/ (--out: a folder instead). docs/explorer.md
says what scenes.json holds and what each complaint means. --walk opens every door both ways in a browser and says where one falls
or sticks. --all takes the scenes not marked for review too. It ends with 1 when something is wrong.
"""
import argparse, contextlib, importlib.util, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT/'viewer/explorer'))


def one(a):
    import pack
    name, folder, S, out = a; t = time.time(); C = pack.City(name, folder); pack.scene(C, S, out); return S['id'], list(dict.fromkeys(C.wrong)), time.time()-t


def driver() -> dict:
    """The environment the browser runs in, with the playwright inside Python's own for a machine whose node has none."""
    s = importlib.util.find_spec('playwright'); return dict(os.environ, **({'PW_DRIVER': str(Path(s.origin).parent/'driver/package')} if s else {}))


@contextlib.contextmanager
def turn():
    """One drawing at a time on a machine: a browser without a graphics card takes every core, and two side by side run out of time and tell of faults that are none."""
    try: import fcntl
    except ImportError: yield; return
    with open(Path(tempfile.gettempdir())/'explorer-browser.lock', 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); yield


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('city'); ap.add_argument('--scenes', default=''); ap.add_argument('--folder', type=Path); ap.add_argument('--out', type=Path); ap.add_argument('--library', type=Path, help='a folder of models to draw the held things with, for a private page (docs/explorer.md)')
    ap.add_argument('--views', default='', help='with --pictures: only these, scene:number,scene:number, counted from 1')
    for k in ('--pictures', '--walk', '--all', '--drawn'): ap.add_argument(k, action='store_true', help='with --pictures: the packs are there already' if k == '--drawn' else None)
    a = ap.parse_args(); os.environ.update({'EXPLORER_LIBRARY': str(a.library.resolve())} if a.library else {}); at = a.folder or ROOT/'cities'/a.city; f = at/'scenes.json'; want = [s for s in a.scenes.split(',') if s]
    if not f.is_file(): raise SystemExit(f'{f} is not there: docs/explorer.md says what it holds')
    try: rows = json.loads(f.read_text())['scenes']
    except (ValueError, KeyError) as e: raise SystemExit(f'{f}: {e!r}')
    S = [s for s in rows if (s['id'] in want if want else a.all or s.get('review'))]; bad = []
    if not S: raise SystemExit('no scene to pack: none has "review": true' if not want else f'no scene called {a.scenes}: there are {[s["id"] for s in rows]}')
    for s in S: bad += [f"{s['id']}: scenes.json gives no `{k}`" for k in ('title', 'centre', 'radius', 'start', 'views') if k not in s]
    if bad: raise SystemExit('\n'.join(bad))
    mid = lambda s: [c+a for c, a in zip(s['centre'], s.get('at') or (0, 0))]
    bad += [f"{a_['id']} and {b['id']} lie on one another: each scene's `centre` is in the city's metres, or give each its `at`" for i, a_ in enumerate(S) for b in S[:i] if sum((p-q)**2 for p, q in zip(mid(a_), mid(b))) < 100]
    out = (a.out or ROOT/'work/explore'/a.city).resolve(); out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT/'kits/core')); from lite import whole; old = whole.unfinished(at/'draft')
    if old: raise SystemExit(old)
    if not a.drawn:
        with ProcessPoolExecutor(min(2, len(S))) as ex:
            for i, w, t in ex.map(one, [(a.city, a.folder, s, out) for s in S]): print(f'{i}: packed in {t:.0f} s'); bad += [f'{i}: {q}' for q in w]
    if a.pictures or a.walk:
        run = lambda ids: subprocess.run(['node', str(ROOT/'viewer/explorer/shoot.js'), str(out), ','.join(ids), *(['pictures'] if a.pictures else []), *(['walk'] if a.walk else []), *(['='+a.views] if a.views else [])], env=driver()).returncode; ids = [s['id'] for s in S]; n = 2 if (os.cpu_count() or 1) > 4 else 1; run_ = [q for q in (ids[k::n] for k in range(n)) if q]      # a browser without a graphics card takes every core
        with turn(), ThreadPoolExecutor(2) as ex: bad += ['the browser found faults: see above'] if any(ex.map(run, run_)) else []
    for q in bad: print('WRONG', q)
    print(f"{len(bad)} faults" if bad else 'nothing wrong'); return bool(bad)


if __name__ == '__main__': sys.exit(main())
