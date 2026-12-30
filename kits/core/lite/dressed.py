"""How dressed a street or an outdoor space looks to someone who walks through it, and where it is bare.

    python kits/core/lite/dressed.py cities/<city>            every street and space of the place, and which of them fall short
    python kits/core/lite/dressed.py cities/<city> --out F    the same, written to F as json

A place says what stands in it in `cities/<city>/dressing.py`, by one function:

    def measured():
        return dict(solid=T, dressing=D, streets=[(id, [(x, y), ...], width)], spaces=[(id, [(x, y), ...])])

T and D are triangles in metres (N x 3 x 3), as they are drawn, with what stands within 40 m. Never boxes and never collision. D is
the dressing: every plant and tree; what is set down and under 4.5 m across (casks, crates, baskets, benches, tables, stalls, carts,
racks, nets, jars, tools, food); and street fittings under 9 m (lamps, signs, banners, awnings, shutters, moss, rope). T is everything
else: walls, roofs, ground, paving, stairs, bridges, wells, rock, water, rugs, statues. Where dressing is joined into a larger model,
part it before you hand it over, or the street reads bare.

The measure is the one our side takes in the game's own five walled cities. A street is cut into lengths of about 28 m, each its width and
2 m on both sides; a space is its outline. A person stands on every point of a 2 m grid, 1.6 m to the eye, and looks round in 36 looks
of seven bearings. A look's share is the part of what is seen within 14 m that is dressing. `dressed` is the middle share, `blank` is the part
of all looks with next to none. BARS has the figure of the middle one of those cities: a place meets both.

What fills a look is growth: in those cities nine tenths of the dressing in view is plants. Put them at the feet of walls and piers and
up them, in few and full groups; pots and small goods hardly move the figure."""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

BARS = dict(street=(.102, .28), space=(.058, .33))      # at least this much dressed, at most this part of the looks blank
EYE, FAR, GRID, LENGTH, SIDE, NONE = 1.6, 14., 2., 28., 2., .01
BEARINGS = np.arange(36)*math.tau/36
PITCHES = np.radians([-33, -24, -17, -12, -8, -4, 2, 8, 15, 23])
LOW = 5                     # the first five pitches count even where they meet nothing
WIDE = 7                    # bearings in one look


class Scene:
    def __init__(self, solid, dressing):
        from embreex import rtcore_scene as rs
        from embreex.mesh_construction import TriangleMesh
        solid, dressing = (np.asarray(t, 'f4').reshape(-1, 3, 3) for t in (solid, dressing))
        self.n = len(solid)
        self.s = rs.EmbreeScene()
        TriangleMesh(self.s, np.concatenate([solid, dressing]))

    def hit(self, o, d):
        """(distance, whether it is dressing) of the first thing each ray meets."""
        r = self.s.run(np.ascontiguousarray(o, 'f4'), np.ascontiguousarray(d, 'f4'), query='INTERSECT', output=1)
        k = r['primID']
        return np.where(k < 0, np.inf, r['tfar']), k >= self.n


def inside(poly, P):
    """Which points lie in an outline."""
    x, y = P[:, 0], P[:, 1]
    on = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(poly, [*poly[1:], poly[0]]):
        if ay != by:
            on ^= ((ay > y) != (by > y)) & (x < (bx-ax)*(y-ay)/(by-ay)+ax)
    return on


def lengths(line, width):
    """A street as pieces of about LENGTH metres: [(from, the points it covers)], covering its width and SIDE on both sides."""
    L = np.asarray(line, float)[:, :2]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    n = max(1, round(s[-1]/LENGTH))
    r = width/2+SIDE
    lo, hi = L.min(0)-r, L.max(0)+r
    G = np.stack(np.meshgrid(np.arange(lo[0]+GRID/2, hi[0], GRID), np.arange(lo[1]+GRID/2, hi[1], GRID)), -1).reshape(-1, 2)
    a, b = L[:-1], L[1:]-L[:-1]
    t = (((G[:, None]-a)*b).sum(-1)/np.maximum((b*b).sum(-1), 1e-9)).clip(0, 1)
    d = np.linalg.norm(G[:, None]-a-b*t[..., None], axis=-1)
    j = d.argmin(1)
    i = np.arange(len(G))
    along = s[j]+t[i, j]*np.hypot(*b[j].T)
    on = d[i, j] <= r
    cut = np.minimum((along/s[-1]*n).astype(int), n-1)
    return [(k*s[-1]/n, G[on & (cut == k)]) for k in range(n)]


def grid(poly):
    P = np.asarray(poly, float)
    lo, hi = P.min(0), P.max(0)
    G = np.stack(np.meshgrid(np.arange(lo[0]+GRID/2, hi[0], GRID), np.arange(lo[1]+GRID/2, hi[1], GRID)), -1).reshape(-1, 2)
    return G[inside([tuple(p) for p in P], G)]


def stands(scene, P, top):
    """The points dropped to what a person would stand on there. top: the height to drop from, over every floor and under every roof."""
    P = np.asarray(P, float).reshape(-1, 2)
    o = np.c_[P, np.broadcast_to(top(P) if callable(top) else top, len(P))]
    t, _ = scene.hit(o, np.tile([0, 0, -1.], (len(P), 1)))
    ok = np.isfinite(t)
    return (o-np.c_[np.zeros((len(P), 2)), np.where(ok, t, 0)])[ok]


def looks(scene, S):
    """The share of dressing in every look from every stand: stands x 36, nan where nothing at all is near."""
    b, p = np.meshgrid(BEARINGS, PITCHES, indexing='ij')
    D = np.stack([np.sin(b)*np.cos(p), np.cos(b)*np.cos(p), np.sin(p)], -1).reshape(-1, 3)
    o = np.repeat(S+(0, 0, EYE), len(D), 0)
    t, own = scene.hit(o, np.tile(D, (len(S), 1)))
    near = (t <= FAR).reshape(len(S), 36, 10)
    own = own.reshape(near.shape) & near
    w = np.cos(PITCHES)
    count = ((near | (np.arange(10) < LOW))*w).sum(-1)
    good = (own*w).sum(-1)
    turn = lambda a: sum(np.roll(a, k, 1) for k in range(-(WIDE//2), WIDE//2+1))
    return turn(good)/np.maximum(turn(count), 1e-9)


def read(q):
    return dict(dressed=round(float(np.median(q)), 4), blank=round(float((q < NONE).mean()), 4), stands=len(q))


def astray(place, far=60.):
    """The part of the dressing that lies further than `far` metres from every street and space: more than a little is a mistake of units or of origin."""
    D = np.asarray(place['dressing'], float).reshape(-1, 3, 3).mean(1)[:, :2]
    P = np.concatenate([np.asarray(q[1], float)[:, :2] for q in (*place.get('streets', []), *place.get('spaces', []))])
    lo, hi = P.min(0)-far, P.max(0)+far
    return float(((D < lo) | (D > hi)).any(1).mean()) if len(D) else 0.


def measure(place):
    """Every street length and space of a place: rows of kind, id, dressed, blank, stands, and whether both bars are met."""
    if astray(place) > .2:
        raise SystemExit(f'{astray(place):.0%} of the dressing lies far from every street and space: is it in metres, from the same middle as the rest?')
    s = Scene(place['solid'], place['dressing'])
    top = place.get('top', 1e3)
    out = []
    for i, line, width in place.get('streets', []):
        cut = lengths(line, width)
        out += [dict(kind='street', id=i if len(cut) == 1 else f'{i} {k+1} of {len(cut)}', **read(looks(s, stands(s, P, top)))) for k, (_, P) in enumerate(cut) if len(P)]
    out += [dict(kind='space', id=i, **read(looks(s, stands(s, grid(poly), top)))) for i, poly in place.get('spaces', [])]
    for r in out:
        least, most = BARS[r['kind']]
        r['ok'] = bool(r['dressed'] >= least and r['blank'] <= most)
    return out


def load(city):
    f = Path(city)/'dressing.py'
    if not f.exists():
        raise SystemExit(f'{f} is not there: it says what stands in the place (see the top of this file)')
    sys.path[:0] = [str(f.parent.resolve()), str(Path(__file__).resolve().parents[1])]
    q = importlib.util.spec_from_file_location('dressing', f)
    m = importlib.util.module_from_spec(q)
    q.loader.exec_module(m)
    return m.measured()


def show(rows):
    for r in rows:
        least, most = BARS[r['kind']]
        print(f"{r['kind']:6} {r['id']:28} dressed {r['dressed']*100:5.1f} (at least {least*100:.1f})   blank {r['blank']*100:5.1f} (at most {most*100:.0f})   {r['stands']:3} stands   {'' if r['ok'] else 'SHORT'}")
    print(sum(not r['ok'] for r in rows), 'of', len(rows), 'short of the bar')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('-'):
        raise SystemExit(__doc__)
    rows = measure(load(a[0]))
    show(rows)
    if '--out' in a:
        Path(a[a.index('--out')+1]).write_text(json.dumps(rows, indent=1)+'\n')
    raise SystemExit(any(not r['ok'] for r in rows))
