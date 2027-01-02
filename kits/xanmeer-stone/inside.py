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


def wall(L=4*U, h=3.66, kind='old', doors=(), niches=(), windows=(), bays=(), band='fret', head=None, plinth=True, holes=(), seed=1, thick=.5, bed=0.):
    """doors: (x[, wide, high, sill]); niches: (x, sill, wide, high, deep[, lean: how far its jambs close in by the metre]); windows: (x, sill, wide, high), lit from outside; holes: (x, sill, wide, high), left open with plain edges.
    band: a carved course at height `head` (default under the ceiling), None for none. bays: x of flat pilasters."""
    m = Mesh(); R = random.Random(f'wall{L:.2f}{h}{kind}{doors}{niches}{seed}'); f = Face((0, 0, 0), (L, 0, 0), (0, 0, h), (L, 0, h)); f.u0 = R.uniform(0, 4); H = []; who = 'sleeper' if kind == 'sleeper' else 'old'; open_ = []
    for q in doors: x, w, hh, z = (*q, *(None,)*4)[:4]; w, hh, z = w or DOOR[0], hh or DOOR[1], z or 0.; H.append(_hole(m, f, x, z, w, hh, .035, thick, R, who, lintel='glyph' if kind != 'rock' else None)); open_.append((x-w/2, x+w/2, z, z+hh))
    for q in holes: x, z, w, hh = q; H.append(_hole(m, f, x, z, w, hh, .0, thick, R, who, lintel=None)); open_.append((x-w/2, x+w/2, z, z+hh))
    for x, z, w, hh in windows: H.append(_hole(m, f, x, z, w, hh, .012, .34, R, who, 'XanGlow', False))
    for x, z, w, hh, deep, *lean_ in niches:
        if kind == 'rock': H.append(_hollow(m, f, x, z, w, hh, deep, R)); open_.append((x-w/2, x+w/2, z, z+hh)); m.solid((x, deep+.06, z+hh/2), (w+.2, .12, hh+.2)); continue
        lean = lean_[0] if lean_ else .03; H.append(_hole(m, f, x, z, w, hh, lean, deep, R, who, None, False)); t = w/2-lean*hh; B = [f.at(x-w/2, z, -deep), f.at(x+w/2, z, -deep), f.at(x+t, z+hh, -deep), f.at(x-t, z+hh, -deep)]; m.quad(WALL[kind], *B, None, .62); open_.append((x-w/2, x+w/2, z, z+hh)); m.solid((x, deep+.06, z+hh/2), (w+.2, .12, hh+.2))
    if kind == 'rock':
        _rock(m, f, H, R)
        if bed:
            # Return the wall into the flag bedding. A coping or room-sized
            # backing plane above the floor would mask the actual joints.
            m.quad('XanCave', (0,0,-bed), (L,0,-bed), (L,0,0), (0,0,0), None,.62)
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


def _hollow(m, f, x, z, w, high, deep, R):
    """A niche picked out of the living rock: an arched mouth with a worn lip that stands a little proud, a back that rounds into its sides and its head with the picks' dents in it, and a thick dressed slab for a sill. Its sheet is laid out from the foot of the back, so it runs on without a pinch. Gives its outline for the wall."""
    g = np.random.default_rng(R.randrange(9999)); r = min(w/2, high*.62); n = 25; side = [(-w/2, v) for v in np.linspace(0, high-r, 5)[:-1]]; top = [(-w/2*math.cos(a), high-r+r*math.sin(a)) for a in np.linspace(0, math.pi, n)]; out = np.array(side+top+[(-q[0], q[1]) for q in side[::-1]]); k = len(out); wob = 1+g.normal(0, .012, k); wob[[0, -1]] = 1; out = out*wob[:, None]
    # A full depth arch with two rounded reveals and a separately cut back.
    # The rock grain runs along the arch, then onto a broad end face.
    o = g.random(2)*3
    arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(out,axis=0),axis=1))]
    rows = [(1.16,-.018,.80),(1.12,.021,1.),(1.07,.047,1.05),
            (1.035,.042,.95),(1.01,.018,.78),(1.,0.,.85),
            (.986,-.04,1.),(.97,-deep*.4,.94),(.945,-deep*.72,.82),
            (.89,-deep*.92,.74),(.81,-deep,.65)]
    P, UV, C = [], [], []
    run = 0.
    for j,(s,d,c) in enumerate(rows):
        q = out*s
        dent = .014*noise(np.c_[out*9,0*arc+d*8],2.,o[0])
        dent *= 0 if j in (5,len(rows)-1) else 1
        P.append([f.at(x+u,z+v,d+e) for (u,v),e in zip(q,dent)])
        if j: run += math.hypot(d-rows[j-1][1],(s-rows[j-1][0])*high)
        UV.append(np.stack([arc,0*arc+run],1)/4+o)
        C.append(c*(1+dent*4))
    P = np.array(P)
    m.grid('XanCave',P,np.array(UV),np.array(C)[...,None]*(1.,.96,.87),flip=True)
    # The back is planar mapped, with a shallow middle for pick marks.
    back = out*.81
    mid = np.array([0.,high*.36])
    profile = np.vstack([back,back[0]])
    rings = np.linspace(0,1,6)[:,None,None]
    xy = mid+(profile-mid)*rings
    zeta = (.046+.018*noise(np.dstack([xy*13,xy[...,0]*0]),1.).reshape(xy.shape[:2]))*(1-rings[...,0])
    shell = np.array([[f.at(x+u,z+v,-deep-e) for (u,v),e in zip(row,dents)] for row,dents in zip(xy,zeta)])
    m.grid('XanCave',shell,xy/4+o,(.54,.52,.46))
    block(m, f.at(x, z-.095, -deep/2-.018), (w*1.06+.13, deep+.285, .10),
          rot(f.yaw()), .018, 'd', 'XanDry', .92, R, .042)
    return [(x+u, z+v) for u, v in out]


def _rock(m, f, H, R):
    """A face cut with picks: it swells and dips in one skin, with the steps where slabs came away and the grooves of the picks, but is true at its ends, its foot, its head and round its openings."""
    import shapely as sh
    from shapely.geometry import Polygon
    n, k = max(2, round(f.L/.17)), max(2, round(f.H/.17)); s, t = np.linspace(0, f.L, n+1), np.linspace(0, f.H, k+1); S, T = np.meshgrid(s, t); o = R.uniform(0, 50); holes = [Polygon(q) for q in H]; O = sh.union_all([q.buffer(.10, join_style='mitre') for q in holes]) if H else None
    def deep(S, T):
        q = np.stack([S+o, T*1.15, 0*S+o], -1).reshape(-1, 3); g = noise(q, .55); h = .115*g+.045*noise(q, 1.7, 3.)+.016*noise(q, 5., 7.); u = S.ravel()*.55+T.ravel()*1.35+.45*noise(q, .9, 5.); h += .050*np.abs((u % 1.)-.5)*2*np.clip(.6+noise(q, .7, 9.), 0, 1); return h.reshape(S.shape)
    edge = np.minimum(np.minimum(S, f.L-S), np.minimum(T, f.H-T)); away = sh.distance(O, sh.points(S, T)) if H else np.full(S.shape, 9.); keep = np.clip(edge/.30, 0, 1)*np.clip((away-.25)/.32, 0, 1); D = (deep(S, T)-.02)*keep; gs, gt = np.gradient(D, t, s)[::-1]; C = np.clip(.90+1.5*(D-.03)+.05*noise(np.stack([S+o, T, 0*S], -1).reshape(-1, 3), 1.3).reshape(S.shape), .6, 1.08)
    P = np.array([[f.at(S[i, j], T[i, j], D[i, j]) for j in range(n+1)] for i in range(k+1)]); ax, up, out = f.at(1., 0, 0)-f.at(0, 0, 0), f.at(0, 1., 0)-f.at(0, 0, 0), f.at(0, 0, 1.)-f.at(0, 0, 0); N = out-gs[..., None]*ax-gt[..., None]*up; N /= np.linalg.norm(N, axis=-1, keepdims=True); UV = np.stack([(S+o)/4, T/4], -1); tri, uv, col, nor = [], [], [], []
    for i in range(k):
        for j in range(n):
            c = sh.box(s[j], t[i], s[j+1], t[i+1])
            if H and O.intersects(c):
                for q in sh.get_parts(c.difference(sh.union_all(holes))):
                    if q.geom_type == 'Polygon' and q.area > 1e-5: p = np.array(sh.orient_polygons(q).exterior.coords)[:-1]; m.poly('XanCave', [f.at(a, b, 0.) for a, b in p], (p+[o, 0])/4, .88)
                continue
            for a in (((i, j), (i, j+1), (i+1, j+1)), ((i, j), (i+1, j+1), (i+1, j))): tri.append([P[v] for v in a]); uv.append([UV[v] for v in a]); col.append([C[v] for v in a]); nor.append([N[v] for v in a])
    m.tris('XanCave', np.array(tri), np.array(uv), np.array(col)[..., None]*np.ones(3), np.array(nor))


def rock_roof(w, d, seed=1, soot_=()):
    """The underside of the hill over a room cut in it, a corner at the origin: one skin that swells and dips, true at its edges. soot_: (x, y, r) where a fire or a lamp has blackened it."""
    m = Mesh(); nx, ny = round(w/.28), round(d/.28); X, Y = np.meshgrid(np.linspace(-.12, w+.12, nx+1), np.linspace(-.12, d+.12, ny+1)); q = np.stack([X+seed*3.1, Y, 0*X+seed], -1).reshape(-1, 3); Z = (.060*noise(q, .8)+.030*noise(q, 2.3, 3.)+.012*noise(q, 6., 7.)).reshape(X.shape)+.05; C = np.clip(.74+2.2*(Z-.05)+.05*noise(q, 1.6, 2.).reshape(X.shape), .45, 1.)
    # Fade the ceiling into the cut wall. The outermost full triangle
    # either side of the joint sits below the head, even on raised rock.
    edge = np.minimum.reduce([X,w-X,Y,d-Y])
    Z = -.012+(Z+.012)*np.clip((edge-.24)/.36,0,1)
    for x, y, r in soot_: C = C*(1-.72*np.exp(-((X-x)**2+(Y-y)**2)/r**2*(1+.5*noise(q, 3.).reshape(X.shape))))
    m.grid('XanCave', np.stack([X, Y, Z], -1)[::-1], np.stack([X/4, Y/4], -1)[::-1], C[::-1][..., None]*np.array((1., .96, .90))); m.solid((w/2, d/2, .2), (w, d, .3)); return m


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
    for k, (at, yaw, L, q) in W.items():
        q = dict(q or {})
        if kind == 'rock':
            q.setdefault('bed', .08)
        out.append((f'{name}Wall{k.upper()}', wall, dict(L=L, h=h, kind=kind, band=q.pop('band', band), seed=seed+ord(k), **q), (*at, z), yaw))
    if floor:
        from outside import paving
        out.append((f'{name}Floor', paving, dict(w=w, d=d, seed=seed), (0, 0, z), 0.))
    if roof == 'flat': out.append((f'{name}Roof', ceiling, dict(w=w, d=d, kind=kind, beams=beams, seed=seed), (0, 0, z+h), 0.))
    if roof == 'vault':
        from halls import gable, vault
        out += [(f'{name}Vault', vault, dict(L=round(w+.36, 4), span=d, spring=0, kind=kind, seed=seed, **v), (-.18, 0, z+h), 0.), (f'{name}GableE', gable, dict(span=d, spring=0, kind=kind, **v), (w, d, z+h), -math.pi/2), (f'{name}GableW', gable, dict(span=d, spring=0, kind=kind, **v), (0, 0, z+h), math.pi/2)]
    return out


PIECES = {f.__name__: f for f in (wall, ceiling, rock_roof)}
