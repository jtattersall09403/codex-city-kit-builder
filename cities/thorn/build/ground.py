"""City ground: one height field in local metres (east, north, up from water).

Streets, courts and floors all read G(x, y). It is solved once on a one metre grid from the plan's
fixed levels (aprons, courts, gates, the ascent) and relaxes smoothly between them, so a street is a
ramp or a stepped run and never a cliff. Outside the curtain it is the surveyed relief.
"""
import json, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.ndimage import map_coordinates

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE))
STEP = 1.0
X0, Y0, X1, Y1 = -172., -166., -6., -12.
STAIR = dict(x=(-65.8, -56.2), y=(-100., -60.), low=2.4, high=19.2)
QUAY_Z = 1.6; HALL = (-12.6, -117.2, .6, -107.2)
QUAY = [(-13., -97.), (-14.6, -106.), (-20., -120.5), (-13., -124.), (4., -124.), (9.4, -118.), (9.4, -101.), (6., -97.)]
LEVELS = dict(GrainYard=2.4, Hearing=19.2, Market=2.4, Cistern=2.4, WeighYard=2.4, WaterGate=2.4, ShrineCourt=9.,
              SmithYard=2.7, NineCourt=3.0, GrainBend=2.4,
              StepsWest=6.6, StepsEast=6.6, CourtWest=15., CourtEast=15.)


@lru_cache(1)
def district():
    """The block plan, with the approved overview's waterfront: the carved hall stands outside the
    curtain on its own low quay south of the bridge, and its old plot is the grain yard."""
    d = json.loads((SITE/'blocks/district.json').read_text()); box = lambda *b: json.loads(sh.to_geojson(sh.box(*b)))
    hall = d['plots']['StoneMarket']; d['spaces']['GrainYard'] = dict(d['spaces']['WeighYard'], footprint=hall['footprint'])
    d['spaces']['StoneQuay'] = dict(d['spaces']['Bridge'], footprint=json.loads(sh.to_geojson(Polygon(QUAY))))
    hall['footprint'] = box(*HALL); hall['z'] = QUAY_Z+.15; return d


@lru_cache(1)
def relief():
    from terrain.revision.relief import solve
    return solve()


def stairs(y):
    from terrain.revision.relief import stairs as f
    return f(y)


@lru_cache(2)
def field(wide=0.):
    """wide: metres the ascent's height reaches past its cheeks. The lots were published with .8 more, so plan.py still asks for that."""
    d = district()
    xs = np.arange(X0, X1+.1, STEP); ys = np.arange(Y0, Y1+.1, STEP)
    X, Y = np.meshgrid(xs, ys); n = X.size
    target = np.zeros(n); weight = np.zeros(n)
    def pin(mask, z, w):
        m = mask.ravel(); target[m] = z if np.isscalar(z) else z.ravel()[m]; weight[m] = w
    city = sh.union_all([shape(p['footprint']) for p in d['plots'].values()] +
                        [shape(s['footprint']) for k, s in d['spaces'].items()] + [shape(d['wall'])])
    main = max(sh.get_parts(sh.box(-200, -170, -12.9, 0) & city.buffer(.05)), key=lambda p: p.area)
    for p in d['plots'].values():
        g = shape(p['footprint'])
        if g.centroid.x < -13:
            pin(sh.contains_xy(g, X, Y), p['z'], .03)
    r = relief()
    outside = ~sh.contains_xy(main.buffer(-1.0), X, Y)
    raw = r(X.ravel(), Y.ravel()).reshape(X.shape)
    # The curtain retains: its inner foot is free of the river bank beyond it.
    pin(outside, np.maximum(raw, 2.0), 0)
    for k, z in LEVELS.items():
        pin(sh.contains_xy(shape(d['spaces'][k]['footprint']), X, Y), z, 50.)
    if not wide:          # a level lane stays level to the wall: the grid's next node out, under the house, is held at the lane's height too
        ways = sh.union_all([shape(q['footprint']) for q in d['spaces'].values()])
        for k, z in LEVELS.items(): pin(sh.contains_xy(shape(d['spaces'][k]['footprint']).buffer(1.45), X, Y) & ~sh.contains_xy(ways, X, Y), z, 50.)
    s = STAIR
    pin((X >= s['x'][0]+.3-wide) & (X <= s['x'][1]-.3+wide) & (Y >= s['y'][0]) & (Y <= s['y'][1]), stairs(Y), 50.)
    pin(sh.contains_xy(sh.box(-80, -60, -44, -36), X, Y), 19.2, 50.)
    for (gx, gy), z in [((-162, -59.76), 4.02), ((-73.17, -154.8), None), ((-13, -94), 2.4), ((-108, -90), 2.4)]:
        z = float(r(gx, gy)) if z is None else z
        pin(np.hypot(X-gx, Y-gy) < 4, max(z, 2.0), 50.)
    ny, nx = X.shape; idx = np.arange(n).reshape(ny, nx)
    a = np.concatenate([idx[:, :-1].ravel(), idx[:-1].ravel()]); b = np.concatenate([idx[:, 1:].ravel(), idx[1:].ravel()])
    inside = sh.contains_xy(main.buffer(1.), X, Y).ravel()
    k = np.where(inside[a] & inside[b], 1., .02)
    L = coo_matrix((np.r_[k, k, -k, -k], (np.r_[a, b, a, b], np.r_[a, b, b, a])), (n, n)).tocsr()
    z = spsolve((L + diags(weight + 1e-6)).tocsc(), (weight + 0)*target + 1e-6*2.4)
    return xs, ys, z.reshape(X.shape), main


def lots(x, y): return G(x, y, .8)


FILL = [((-80.4, -51., -78.8, -40.9), 19.19)]          # a gutter .6 m deep at the foot of a house, level with its lane now: it read as a hole beside the paving


def G(x, y, wide=0.):
    """Finished street level."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    xs, ys, z, main = field(wide)
    out = map_coordinates(z, [((y-Y0)/STEP).ravel(), ((x-X0)/STEP).ravel()], order=1, mode='nearest').reshape(x.shape)
    inside = sh.contains_xy(main, x, y)
    r = relief()
    natural = np.full(x.shape, 2.4)
    ok = (x > r.east[0]) & (x < r.east[-1]) & (y > r.north[-1]) & (y < r.north[0])
    if ok.any(): natural[ok] = r(x[ok], y[ok])
    island = (x > -13)
    out = np.where(inside, out, np.where(island & False, 2.4, natural))
    for (a, b, c, d), h in FILL: q = (x > a) & (x < c) & (y > b) & (y < d); out = np.where(q, np.maximum(out, h), out)
    return out


if __name__ == '__main__':
    import time; t = time.time()
    xs, ys, z, main = field(); print('solved', round(time.time()-t, 1), 's', z.min(), z.max())
    gy, gx = np.gradient(z, STEP); slope = np.hypot(gx, gy)
    d = district()
    for k, s in d['spaces'].items():
        g = shape(s['footprint'])
        if g.centroid.x > -13: continue
        m = sh.contains_xy(g.buffer(-.4), *np.meshgrid(xs, ys))
        if m.any(): print(f'{k:14s} z {z[m].min():5.1f}..{z[m].max():5.1f}  slope p50 {np.median(slope[m]):.2f} max {slope[m].max():.2f}')
    r = relief(); print('relief window', r.east[0], r.east[-1], r.north[-1], r.north[0])
