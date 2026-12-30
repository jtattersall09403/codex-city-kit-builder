"""The rooms of a xanmeer: walls, stepped vaults, ledges, passages. A wall looks towards -y, as outside; its room lies before it.

`chamber(...)` lays a whole square room out of these and says where everything stands; a hall, a store, a home and a tomb are calls of it.
`kind` of a wall: 'old' (great dry blocks), 'sleeper' (red clay in the joints), 'rock' (cut in the living hill).
"""
import math
import random

import numpy as np

import look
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
    n, k = max(2, round(f.L/.7)), max(2, round(f.H/.7)); S, T = np.meshgrid(np.linspace(0, f.L, n+1), np.linspace(0, f.H, k+1)); g = np.random.default_rng(R.randrange(9999)); D = g.uniform(-.16, .20, S.shape); D[:, [0, -1]] = 0; D[[0, -1]] = 0; O = sh.union_all([Polygon(o).buffer(.30, join_style='mitre') for o in H]) if H else Polygon()
    keep = ~sh.contains_xy(O.buffer(.25), S.ravel(), T.ravel()).reshape(S.shape) if H else np.ones(S.shape, bool); D = D*keep
    for i in range(k):
        for j in range(n):
            c = Polygon([(S[i, j], T[i, j]), (S[i, j+1], T[i, j+1]), (S[i+1, j+1], T[i+1, j+1]), (S[i+1, j], T[i+1, j])])
            if H and O.intersects(c):
                for q in sh.get_parts(c.difference(sh.union_all([Polygon(o) for o in H]))):
                    if q.geom_type == 'Polygon' and q.area > 1e-4: p = np.array(sh.orient_polygons(q).exterior.coords)[:-1]; z = lambda s, t: ((1-(s-S[i, j])/(S[i, j+1]-S[i, j]))*(1-(t-T[i, j])/(T[i+1, j]-T[i, j]))*D[i, j]+(s-S[i, j])/(S[i, j+1]-S[i, j])*(1-(t-T[i, j])/(T[i+1, j]-T[i, j]))*D[i, j+1]+(s-S[i, j])/(S[i, j+1]-S[i, j])*(t-T[i, j])/(T[i+1, j]-T[i, j])*D[i+1, j+1]+(1-(s-S[i, j])/(S[i, j+1]-S[i, j]))*(t-T[i, j])/(T[i+1, j]-T[i, j])*D[i+1, j]); m.poly('XanRock', [f.at(s, t, z(s, t)) for s, t in p], p/4)
                continue
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; P = [f.at(S[a], T[a], D[a]) for a in q]; uv = [(S[a]/4, T[a]/4) for a in q]; t = R.uniform(.82, 1.05)
            for a in ((0, 1, 2), (0, 2, 3)): m.tris('XanRock', [P[v] for v in a], [uv[v] for v in a], t)


def vault(L=4*U, span=8*U, spring=4.88, rise=4.2, steps=6, gap=1.6, kind='old', seed=1, open_=False):
    """A roof of courses that step inwards till one slab closes them, over a room `span` deep: it runs along x, its walls at y 0 (this side) and y span. gap: the slot left at the top, closed with capstones unless `open_`: then it is a light well."""
    m = Mesh(); R = random.Random(f'vault{L}{span}{seed}'); run = (span-gap)/2/steps; up = rise/steps; mat = WALL[kind]
    for side in (0, 1):
        for i in range(steps):
            a, b = i*run, (i+1)*run; z = spring+i*up; Y = (lambda y: y) if side == 0 else (lambda y: span-y); t = .92-.05*i
            n = max(1, round(L/1.9))
            for j in range(n):
                x0, x1 = L*j/n, L*(j+1)/n; o = R.random(); q = [(x0, Y(a), z), (x1, Y(a), z), (x1, Y(b), z), (x0, Y(b), z)]; q = q if side else q[::-1]; q = q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] < 0 else q[::-1]; m.quad(mat, *q, None, t*.72)
            course(m, *(((L, b), (0, b)) if side == 0 else ((0, Y(b)), (L, Y(b)))), z, min(.40, up*.6), 0., .34, R, 1.5, .035, 'k', .012, tone=t)
            f0 = z+min(.40, up*.6); e = .03; q = [(0, Y(b-e), f0), (L, Y(b-e), f0), (L, Y(b-e), z+up+.02), (0, Y(b-e), z+up+.02)]; g = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1]; m.quad(mat, *(q if g*(1 if side == 0 else -1) > 0 else q[::-1]), None, t*.84)
    z = spring+rise; c = cuts(R, L, 1.4)
    if open_: [m.quad(mat, *(q if g else q[::-1]), None, .7) for g, y in ((0, span/2-gap/2), (1, span/2+gap/2)) for q in ([(0, y, z), (L, y, z), (L, y, z+1.6), (0, y, z+1.6)],)]; [m.quad(mat, *(q if g else q[::-1]), None, .7) for g, x in ((1, 0), (0, L)) for q in ([(x, span/2-gap/2, z), (x, span/2+gap/2, z), (x, span/2+gap/2, z+1.6), (x, span/2-gap/2, z+1.6)],)]; return m
    for a, b in zip(c, c[1:]): block(m, ((a+b)/2, span/2, z-R.uniform(0, .03)), (b-a-.012, gap+.5, .3), None, .03, 'uk', R=R, tone=.7)
    return m


def gable(span=8*U, spring=4.88, rise=4.2, steps=6, gap=1.6, kind='old', seed=1):
    """The wall that closes an end of a vault, above the springing. It stands on a `wall` and looks towards -y."""
    m = Mesh(); run = (span-gap)/2/steps; up = rise/steps
    for i in range(steps):
        a = i*run+run; z = spring+i*up; x0, x1 = a-.12, span-a+.12; k = max(1, round((x1-x0)/2.4)); [m.quad(WALL[kind], (x0+(x1-x0)*j/k, 0, z), (x0+(x1-x0)*(j+1)/k, 0, z), (x0+(x1-x0)*(j+1)/k, 0, z+up+.04), (x0+(x1-x0)*j/k, 0, z+up+.04), None, .90-.05*i) for j in range(k)]
    m.solid((span/2, .25, spring+rise/2), (span, .5, rise)); return m


def ceiling(w, d, kind='old', beams=0, seed=1):
    """A flat roof of long slabs, a corner at the origin, seen from below. beams: stone beams across it."""
    m = Mesh(); R = random.Random(f'ceiling{w}{d}{seed}'); c = cuts(R, w+.5, 1.1); c = [v-.25 for v in c]; e0, e1 = -.25, d+.25
    for a, b in zip(c, c[1:]): z = -R.uniform(0, .03); o = R.random(); t = R.uniform(.62, .80); m.quad(SLAB, (a, e0, z), (a, e1, z), (b, e1, z), (b, e0, z), [(0, a/4+o), (d/4, a/4+o), (d/4, b/4+o), (0, b/4+o)], t); [m.quad(SLAB, *(q if g else q[::-1]), None, .3) for g in (0, 1) for q in ([(b, e0, -.04), (b, e0, .06), (b, e1, .06), (b, e1, -.04)],)]
    for i in range(beams): x = w*(i+1)/(beams+1); block(m, (x, d/2, -.30), (.42, d, .32), None, .035, 'uk', R=R, tone=.8)
    m.solid((w/2, d/2, .2), (w, d, .4)); return m


def passage(L=2*U, w=1.6, h=2.6, drop=0., kind='old', ends=(False, False), seed=1):
    """A way through the stone along +y, its floor's middle at the origin, its last courses stepping in. drop: it goes down by that much, in steps. ends: a wall across its near or far end."""
    m = Mesh(); R = random.Random(f'passage{L}{w}{drop}{seed}'); mat = WALL[kind]; n = max(1, round(abs(drop)/.2)) if drop else 0; s = -drop/L if drop else 0.; Z = lambda y: s*y
    if n:
        for i in range(n):
            y0, y1 = L*i/n, L*(i+1)/n; z0, z1 = (-drop*i/n, -drop*(i+1)/n); a, b = (z0, z1) if drop > 0 else (z1, z0); o = R.random(); z = max(z0, z1) if drop < 0 else z0
            m.quad(SLAB, (-w/2, y0, z), (w/2, y0, z), (w/2, y1, z), (-w/2, y1, z), None, R.uniform(.85, 1.)); m.quad(SLAB, *([(w/2, y1, z), (w/2, y1, z-abs(drop)/n), (-w/2, y1, z-abs(drop)/n), (-w/2, y1, z)] if drop > 0 else [(-w/2, y0, z-abs(drop)/n), (w/2, y0, z-abs(drop)/n), (w/2, y0, z), (-w/2, y0, z)]), None, .6)
        a = math.atan2(-drop, L); D = math.hypot(L, drop); m.hull(np.array([(x, y, Z(y)-t) for x in (-w/2, w/2) for y in (0, L) for t in (.02, .5)])); m.steps = [(0, L*(i+.5)/n, (-drop*i/n if drop > 0 else -drop*(i+1)/n)-.2, w, L/n, .4, 0.) for i in range(n)]
    else: k = max(1, round(L/U)); [m.quad('XanFlag', (-w/2, L*i/k, 0), (w/2, L*i/k, 0), (w/2, L*(i+1)/k, 0), (-w/2, L*(i+1)/k, 0), None, R.uniform(.82, .95)) for i in range(k)]; m.solid((0, L/2, -.2), (w, L, .4))
    prof = [(w/2, -.05), (w/2, h-.75), (w/2-.20, h-.75), (w/2-.20, h-.38), (w/2-.42, h-.38), (w/2-.42, h)]
    for g in (-1, 1):
        for (a, z0), (b, z1) in zip(prof, prof[1:]):
            k = max(1, round(L/1.9))
            for i in range(k):
                y0, y1 = L*i/k, L*(i+1)/k; q = [(g*a, y0, z0+Z(y0)), (g*a, y1, z0+Z(y1)), (g*b, y1, z1+Z(y1)), (g*b, y0, z1+Z(y0))]; q = q if g < 0 else q[::-1]; nz = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); inward = nz[0]*-g if a == b else -nz[2]; q = q if inward > 0 else q[::-1]; m.quad(mat, *q, None, (.92 if a == b else .55)*(1-.12*(z0 > 1)))
        if drop: m.hull(np.array([(g*(w/2+t), y, Z(y)+z) for t in (0, .4) for y in (0, L) for z in (-.4, h)]))
        else: m.solid((g*(w/2+.2), L/2, h/2), (.4, L, h))
        if drop: [m.steps.append((g*(w/2+.2), L*(i+.5)/n, Z(L*(i+.5)/n)+h/2, .4, L/n, h+.4, 0.)) for i in range(n)]
    m.quad(mat, (-w/2+.42, 0, h+Z(0)), (-w/2+.42, L, h+Z(L)), (w/2-.42, L, h+Z(L)), (w/2-.42, 0, h+Z(0)), None, .5)
    m.hull(np.array([(x, y, h+Z(y)+t) for x in (-w/2, w/2) for y in (0, L) for t in (0, .3)]))
    for far, y in enumerate((0, L)):
        if ends[far]: q = [(-w/2, y, Z(y)), (w/2, y, Z(y)), (w/2, y, h+Z(y)), (-w/2, y, h+Z(y))]; m.quad(mat, *(q if far else q[::-1]), None, .8); m.solid((0, y+(.2 if far else -.2), h/2+Z(y)), (w, .4, h))
    return soot(m, -99)


def shaft_floor(w=4*U, d=4*U, hole=1.7, thick=.55, state='fallen', stair=None, seed=1):
    """The floor of a room over another, a corner at the origin, with a trap in its middle. state: 'shut' (the slab in place), 'fallen' (gone), 'ragged' (more of the floor went with it), 'hung' (the slab hangs by one side), 'none'.
    stair: (x0, y0, x1, y1) left open for a stair down."""
    import shapely as sh
    from shapely.geometry import Polygon
    m = Mesh(); R = random.Random(f'shaft{w}{d}{state}{seed}'); g = hole/2*(1.35 if state == 'ragged' else 1.); c = np.array([w/2, d/2]); n = 4 if state != 'ragged' else 13; a = np.linspace(0, math.tau, n, endpoint=False)+math.pi/4; H = []
    if state not in ('shut', 'none'): H.append((c+np.stack([np.cos(a), np.sin(a)], 1)*(g*math.sqrt(2) if n == 4 else np.array([g*R.uniform(.85, 1.3) for _ in a])[:, None]), n > 4))
    if stair: x0, y0, x1, y1 = stair; H.append((np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), False))
    whole = Polygon([(0, 0), (w, 0), (w, d), (0, d)]).difference(sh.union_all([Polygon(q) for q, _ in H])) if H else Polygon([(0, 0), (w, 0), (w, d), (0, d)])
    for part in sh.get_parts(whole):
        part = sh.orient_polygons(part); q = np.array(part.exterior.coords)[:-1]; I = [np.array(r.coords)[:-1] for r in part.interiors]; m.poly('XanFlag', [(*p, 0) for p in q], None, .95, [[(*p, 0) for p in r] for r in I]); m.poly(SLAB, [(*p, -thick) for p in q][::-1], None, .5, [[(*p, -thick) for p in r[::-1]] for r in I])
    for o, rough in H:
        for i in range(len(o)): p, q = o[i], o[(i+1) % len(o)]; m.quad('XanRock' if rough else SLAB, (*p, 0), (*q, 0), (*q, -thick), (*p, -thick), None, .6)
    xs, ys = sorted({0, w, *[float(np.clip(v, 0, w)) for o, _ in H for v in (o[:, 0].min(), o[:, 0].max())]}), sorted({0, d, *[float(np.clip(v, 0, d)) for o, _ in H for v in (o[:, 1].min(), o[:, 1].max())]})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            if min(x1-x0, y1-y0) > .02 and not any(o[:, 0].min() < (x0+x1)/2 < o[:, 0].max() and o[:, 1].min() < (y0+y1)/2 < o[:, 1].max() for o, _ in H): m.solid(((x0+x1)/2, (y0+y1)/2, -thick/2), (x1-x0, y1-y0, thick))
    if state in ('shut', 'fallen', 'hung'):
        for i in range(4): A = i*math.pi/2; e = (hole/2+.16); v = np.array([math.cos(A), math.sin(A)])*e; block(m, (*(c+v), -.05), (.30, hole+(.62 if i % 2 == 0 else .02), .14), rot(A), .02, 'd', R=R)       # the raised rim
    if state == 'hung': block(m, (w/2+hole/2-.12, d/2, -thick-hole+.1), (.24, hole-.1, hole-.1), rot(0, .10), .03, '', R=R, rough=.1)
    return m


def chamber(name, w, d, h=3.66, kind='old', z=0., n=(), e=(), s=(), wst=(), roof='flat', band='fret', beams=0, seed=1, floor=True, vaulted=None):
    """A square room of w by d, its south-west corner at the origin, as placings: [(key, function, arguments, at, yaw)]. n, e, s, wst: dicts for each wall, in the words of `wall` with x read from its left as you face it. roof: 'flat', 'vault' (along x), 'none'."""
    out = []; W = dict(n=((0, d), 0., w, n), e=((w, d), -math.pi/2, d, e), s=((w, 0), math.pi, w, s), w=((0, 0), math.pi/2, d, wst)); v = dict(rise=h*.55, steps=4, gap=1.4); v.update(vaulted or {}); spring = h if roof == 'flat' else h
    for k, (at, yaw, L, q) in W.items(): q = dict(q or {}); out.append((f'{name}Wall{k.upper()}', wall, dict(L=L, h=h, kind=kind, band=q.pop('band', band), seed=seed+ord(k), **q), (*at, z), yaw))
    if floor:
        from outside import paving
        out.append((f'{name}Floor', paving, dict(w=w, d=d, seed=seed), (0, 0, z), 0.))
    if roof == 'flat': out.append((f'{name}Roof', ceiling, dict(w=w, d=d, kind=kind, beams=beams, seed=seed), (0, 0, z+h), 0.))
    if roof == 'vault': out += [(f'{name}Vault', vault, dict(L=w, span=d, spring=0, kind=kind, seed=seed, **v), (0, 0, z+h), 0.), (f'{name}GableE', gable, dict(span=d, spring=0, kind=kind, **v), (w, d, z+h), -math.pi/2), (f'{name}GableW', gable, dict(span=d, spring=0, kind=kind, **v), (0, 0, z+h), math.pi/2)]
    return out


PIECES = {f.__name__: f for f in (wall, vault, gable, ceiling, passage, shaft_floor)}
