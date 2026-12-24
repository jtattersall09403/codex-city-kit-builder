"""What a picture of the rocks stands in: a person of 1.8 m, ground, water, and the way to have Blender draw it."""
import os, pickle, subprocess, sys
from math import cos, pi, radians, sin
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [p for p in (str(ROOT / 'kits/core'), str(Path(__file__).resolve().parent)) if p not in sys.path]
from lite.mesh import Mesh
from lite.rock import _noise

WORK = ROOT / 'work/rk'
MAPS = WORK / 'maps'
BLENDER = os.environ.get('BLENDER', str(ROOT / 'work/scratch/blender/blender'))
SKINS = dict(mesa=(1., (.5, .45, .36), 20, .25), soil=(1., (.1, .08, .05), 10, .1), figure=(1., (.10, .035, .02), 20, .2), skin=(1., (.06, .09, .05), 20, .2), ground=(1., (.10, .13, .04), 10, .1), water=(1., (.02, .035, .03), 80, .5), far=(1., (.2, .25, .2), 10, .1))


def person():
    """A walker 1.8 m tall in a cloak, to measure by. Never exported."""
    m = Mesh(); f = 'figure'
    m.lathe(f, (0, 0, 0), [(.21, .12), (.25, .5), (.20, .95), (.23, 1.25), (.20, 1.42), (.07, 1.52)], 12, squash=.65); m.lathe('skin', (0, -.01, 1.48), [(.05, 0), (.095, .08), (.11, .18), (.085, .28), (.01, .33)], 10, squash=1.15)
    for x in (-.1, .1): m.lathe('skin', (x, -.02, 0), [(.07, 0), (.06, .14)], 8)
    m.lathe('skin', (.34, -.12, 0), [(.018, 0), (.016, 1.9)], 6); return m.merged()


def ground(height, x0, x1, y0, y1, step=1., mat='ground', col=None):
    """Land for a picture: height(x, y) in metres."""
    m = Mesh(); X, Y = np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step)); Z = height(X, Y); P = np.stack((X, Y, Z), -1); c = .8 + .25 * _noise(P, 5, 9., 4)
    m.grid(mat, P, np.stack((X, Y), -1) / 4., np.clip(c, .3, 1.2) if col is None else col(X, Y, Z)); return m.merged()


def solid(parts):
    """Turf, stone and wood on the shared sheet are solid, and are lit so, as the game does; only its leaves and blades are cut out."""
    if 'cover' not in parts: return parts
    v = 1 - np.asarray(parts['cover'][1])[..., 1].mean(1); k = (v < .605) | (v > .852); return {**{m: r for m, r in parts.items() if m != 'cover'}, **{m: [a[q] for a in parts['cover']] for m, q in (('cover', ~k), ('covered', k)) if q.any()}}


def draw(name, pieces, refs, views, out=None, **more):
    for n in ('.png', '_n.png'):
        if not (MAPS / f'covered{n}').exists(): (MAPS / f'covered{n}').symlink_to(f'cover{n}')
    WORK.mkdir(parents=True, exist_ok=True); f = WORK / f'{name}.pkl'; out = Path(out or WORK / 'shots'); out.mkdir(parents=True, exist_ok=True); used = {r[0] for r in refs}
    f.write_bytes(pickle.dumps(dict(pieces={k: {q: [(a.shape, a.astype('f4').tobytes()) for a in r] for q, r in solid(v.merged() if isinstance(v, Mesh) else v).items()} for k, v in pieces.items() if k in used}, refs=[(k, tuple(map(float, a)), float(t), float(z)) for k, a, t, z in refs], views=[{k: tuple(map(float, v)) if k in ('eye', 'aim') else float(v) if k in ('lens', 'exposure') else v for k, v in w.items()} for w in views], maps=str(MAPS), skins={**SKINS, **more.pop('skins', {})}, cutout=more.pop('cutout', ('cover',)), **more)))
    r = subprocess.run([BLENDER, '-b', '-P', str(Path(__file__).with_name('look.py')), '--', str(f), str(out)], capture_output=True, text=True)
    if r.returncode or 'Traceback' in r.stdout + r.stderr: raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])
    print('\n'.join(x for x in r.stdout.splitlines() if x.startswith('shot'))); return out
