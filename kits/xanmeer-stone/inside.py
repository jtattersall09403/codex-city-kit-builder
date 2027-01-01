"""The rooms of a xanmeer: walls, stepped vaults, ledges, passages. A wall looks towards -y, as outside; its room lies before it.

`chamber(...)` lays a whole square room out of these and says where everything stands; a hall, a store, a home and a tomb are calls of it.
`kind` of a wall: 'old' (great dry blocks), 'sleeper' (red clay in the joints), 'rock' (cut in the living hill).
"""
import math
import random

import numpy as np

import xanlook as look
from lite import parts
from lite.mesh import Face, Mesh
from outside import DOOR, _hole
from stones import SLAB, U, block, course, cuts, noise, rot, sweep, weather

WALL = dict(old='XanInner', sleeper='XanRed', rock='XanRock')
TRIM = dict(old='XanTrim', sleeper='XanPaint', rock='XanTrim')


def soot(m, foot=0., damp=.7):
    """Indoors no rain falls: the foot is worn dark by damp and feet, the rest stays dry."""
    for k, rows in m.parts.items():
        if k in ('XanGlow', 'XanMetal'): continue
        for i, (P, UV, C, N) in enumerate(rows): p = P.reshape(-1, 3); d = np.clip((p[:, 2]-foot)/damp, 0, 1); c = (1+.10*noise(p, .6))*(.72+.28*d); rows[i] = (P, UV, np.clip(C*(c[:, None]*np.array([1, .985, .95])).reshape(P.shape), 0, 1), N)
    return m


def wall(L=4*U, h=3.66, kind='old', doors=(), niches=(), windows=(), bays=(), band='fret', head=None, plinth=True, holes=(), seed=1, thick=.5):
    """doors: (x[, wide, high, sill]); niches: (x, sill, wide, high, deep); windows: (x, sill, wide, high), lit from outside; holes: (x, sill, wide, high), left open with plain edges.
    band: a carved course at height `head` (default under the ceiling), None for none. bays: x of flat pilasters."""
    m = Mesh(); R = random.Random(f'wall{L:.2f}{h}{kind}{doors}{niches}{seed}'); f = Face((0, 0, 0), (L, 0, 0), (0, 0, h), (L, 0, h)); f.u0 = R.uniform(0, 4); H = []; who = 'sleeper' if kind == 'sleeper' else 'old'; open_ = []
    for q in doors: x, w, hh, z = (*q, *(None,)*4)[:4]; w, hh, z = w or DOOR[0], hh or DOOR[1], z or 0.; H.append(_hole(m, f, x, z, w, hh, .035, thick, R, who, lintel='glyph' if kind != 'rock' else None)); open_.append((x-w/2, x+w/2, z, z+hh))
    for q in holes: x, z, w, hh = q; H.append(_hole(m, f, x, z, w, hh, .0, thick, R, who, lintel=None)); open_.append((x-w/2, x+w/2, z, z+hh))
    for x, z, w, hh in windows: H.append(_hole(m, f, x, z, w, hh, .05, .34, R, who, 'XanGlow', False))
    for x, z, w, hh, deep in niches:
        lean = .03; H.append(_hole(m, f, x, z, w, hh, lean, deep, R, who, None, False)); t = w/2-lean*hh; B = [f.at(x-w/2, z, -deep), f.at(x+w/2, z, -deep), f.at(x+t, z+hh, -deep), f.at(x-t, z+hh, -deep)]; m.quad(WALL[kind], *B, None, .62); open_.append((x-w/2, x+w/2, z, z+hh)); m.solid((x, deep+.06, z+hh/2), (w+.2, .12, hh+.2))
    if kind == 'rock': _rock(m, f, H, R)
    else: parts.walled(m, f, WALL[kind], H, cuts=(.8, h*.55), tint=lambda P: (1+.06*noise(P, .9))[:, None]*np.ones(3))
    gaps = sorted((a-.42, b+.42) for a, b, z, _ in open_ if z < .3)
    if plinth and kind != 'rock':
        s = 0.
        for a, b in [*gaps, (L, 0)]:
            if a-s > .25: course(m, (s, 0), (a, 0), 0, .34, .10, .2, R, 1.3, .035, 'kd', .008)
            s = b
    if band and kind != 'rock':
        z = (h-.10 if head is None else head)-look.BAND[band][2]*1.1; t = look.BAND[band][2]*1.1; sweep(m, [(0, 0), (L, 0)], [(0, z-.10, .07, z-.10, SLAB, .5), (.07, z-.10, .07, z, SLAB, None), (.07, z, .03, z, SLAB, .9), (.03, z, .03, z+t, TRIM[kind], band), (.03, z+t, .08, z+t, SLAB, .5), (.08, z+t, .08, z+t+.09, SLAB, None), (.08, z+t+.09, 0, z+t+.09, SLAB, 1.)])
    for x in bays: n = max(2, round(h/.8)); [block(m, (x, -.04, .0+h*i/n), (.62, .22, h/n-.006), None, .035, 'kd', R=R) for i in range(n)]
    xs = sorted({0., L, *[v for o in open_ for v in o[:2]]})
    for a, b in zip(xs, xs[1:]):
        if b-a < .02: continue
        z = 0.
        for o in sorted((o for o in open_ if o[0] < (a+b)/2 < o[1]), key=lambda o: o[2]):
            if o[2]-z > .02: m.solid(((a+b)/2, thick/2, (z+o[2])/2), (b-a, thick, o[2]-z))
            z = o[3]
        if h-z > .02: m.solid(((a+b)/2, thick/2, (z+h)/2), (b-a, thick, h-z))
    return soot(m)


def _rock(m, f, H, R):
    """A face cut with picks: it swells and dips, but is true at its ends, its foot, its head and round its openings."""
    import shapely as sh
    from shapely.geometry import Polygon
    n, k = max(2, round(f.L/.45)), max(2, round(f.H/.45)); S, T = np.meshgrid(np.linspace(0, f.L, n+1), np.linspace(0, f.H, k+1)); g = np.random.default_rng(R.randrange(9999)); D = g.uniform(-.11, .15, S.shape); D[:, [0, -1]] = 0; D[[0, -1]] = 0; O = sh.union_all([Polygon(o).buffer(.30, join_style='mitre') for o in H]) if H else Polygon()
    keep = ~sh.contains_xy(O.buffer(.25), S.ravel(), T.ravel()).reshape(S.shape) if H else np.ones(S.shape, bool); D = D*keep
    for i in range(k):
        for j in range(n):
            c = Polygon([(S[i, j], T[i, j]), (S[i, j+1], T[i, j+1]), (S[i+1, j+1], T[i+1, j+1]), (S[i+1, j], T[i+1, j])])
            if H and O.intersects(c):
                for q in sh.get_parts(c.difference(sh.union_all([Polygon(o) for o in H]))):
                    if q.geom_type == 'Polygon' and q.area > 1e-4: p = np.array(sh.orient_polygons(q).exterior.coords)[:-1]; z = lambda s, t: ((1-(s-S[i, j])/(S[i, j+1]-S[i, j]))*(1-(t-T[i, j])/(T[i+1, j]-T[i, j]))*D[i, j]+(s-S[i, j])/(S[i, j+1]-S[i, j])*(1-(t-T[i, j])/(T[i+1, j]-T[i, j]))*D[i, j+1]+(s-S[i, j])/(S[i, j+1]-S[i, j])*(t-T[i, j])/(T[i+1, j]-T[i, j])*D[i+1, j+1]+(1-(s-S[i, j])/(S[i, j+1]-S[i, j]))*(t-T[i, j])/(T[i+1, j]-T[i, j])*D[i+1, j]); m.poly('XanRock', [f.at(s, t, z(s, t)) for s, t in p], p/4)
                continue
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; P = [f.at(S[a], T[a], D[a]) for a in q]; uv = [(S[a]/4, T[a]/4) for a in q]; t = R.uniform(.92, 1.04)
            for a in ((0, 1, 2), (0, 2, 3)): m.tris('XanRock', [P[v] for v in a], [uv[v] for v in a], t)


def ceiling(w, d, kind='old', beams=0, seed=1):
    """A flat roof of long slabs, a corner at the origin, seen from below. beams: stone beams across it."""
    m = Mesh(); R = random.Random(f'ceiling{w}{d}{seed}'); c = cuts(R, w+.5, 1.1); c = [v-.25 for v in c]; e0, e1 = -.25, d+.25
    for a, b in zip(c, c[1:]): z = -R.uniform(0, .016); o = R.random(); t = R.uniform(.62, .80); m.quad(SLAB, (a, e0, z), (a, e1, z), (b, e1, z), (b, e0, z), [(0, a/4+o), (d/4, a/4+o), (d/4, b/4+o), (0, b/4+o)], t); [m.quad(SLAB, *(q if g else q[::-1]), None, .62) for g in (0, 1) for q in ([(b, e0, -.04), (b, e0, .06), (b, e1, .06), (b, e1, -.04)],)]
    m.quad(SLAB, (-.25, e0, .05), (-.25, e1, .05), (w+.25, e1, .05), (w+.25, e0, .05), None, .50)      # dim over the joints: no day comes through them
    for i in range(beams): x = w*(i+1)/(beams+1); block(m, (x, d/2, -.30), (.42, d, .32), None, .035, 'uk', R=R, tone=.8)
    m.solid((w/2, d/2, .2), (w, d, .4)); return m


def chamber(name, w, d, h=3.66, kind='old', z=0., n=(), e=(), s=(), wst=(), roof='flat', band='fret', beams=0, seed=1, floor=True, vaulted=None):
    """A square room of w by d, its south-west corner at the origin, as placings: [(key, function, arguments, at, yaw)]. n, e, s, wst: dicts for each wall, in the words of `wall` with x read from its left as you face it. roof: 'flat', 'vault' (along x), 'none'."""
    out = []; W = dict(n=((0, d), 0., w, n), e=((w, d), -math.pi/2, d, e), s=((w, 0), math.pi, w, s), w=((0, 0), math.pi/2, d, wst)); v = dict(rise=h*.55, steps=4, gap=1.4); v.update(vaulted or {}); spring = h if roof == 'flat' else h
    for k, (at, yaw, L, q) in W.items(): q = dict(q or {}); out.append((f'{name}Wall{k.upper()}', wall, dict(L=L, h=h, kind=kind, band=q.pop('band', band), seed=seed+ord(k), **q), (*at, z), yaw))
    if floor:
        from outside import paving
        out.append((f'{name}Floor', paving, dict(w=w, d=d, seed=seed), (0, 0, z), 0.))
    if roof == 'flat': out.append((f'{name}Roof', ceiling, dict(w=w, d=d, kind=kind, beams=beams, seed=seed), (0, 0, z+h), 0.))
    if roof == 'vault':
        from halls import gable, vault
        out += [(f'{name}Vault', vault, dict(L=round(w+.36, 4), span=d, spring=0, kind=kind, seed=seed, **v), (-.18, 0, z+h), 0.), (f'{name}GableE', gable, dict(span=d, spring=0, kind=kind, **v), (w, d, z+h), -math.pi/2), (f'{name}GableW', gable, dict(span=d, spring=0, kind=kind, **v), (0, 0, z+h), math.pi/2)]
    return out


PIECES = {f.__name__: f for f in (wall, ceiling)}
