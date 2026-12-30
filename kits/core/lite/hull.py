"""A ship's hull from its lines: the planking, ribs, decks, lining and cut faces of any boat, whole, holed, stripped or sawn.

    L = hull.Lines(17., 6.4, 3.6)                                    # long, broad, deep to the deck; rail over it
    hull.planking(m, L, W, holes=[hull.Hole(1, -1., 1., .9, 2.6)])   # both sides, bow and quarters
    hull.ribs(m, L, W); hull.deck(m, L, W, 3.6); hull.face(m, L, W, 2.4, out=1)
    hull.pose(m, roll=math.pi)                                       # keel up. A heel, a slope and a turn go the same way

One frame for everything, inside and out: x forward from midships, y to port, z up from the keel, metres. The outside and the room
are cut from the same Lines, so they agree. Frames stand every STEP metres, and whatever is sawn is sawn at one.
"""
from dataclasses import dataclass
import math
import numpy as np
import shapely
from shapely.geometry import Polygon, box
from . import cover, craft

STEP = 1.2
THICK = .07


@dataclass
class Hole:
    """A way through one side. side 1 is port, -1 starboard."""
    side: int
    x0: float
    x1: float
    z0: float
    z1: float


class Lines:
    """kind: 'ship' has a flat stern, 'boat' is sharp at both ends, 'flat' is a barge."""
    def __init__(s, L, B, D, rail=.9, kind='ship', sheer=(.05, .08)):
        s.L, s.B, s.D, s.rail, s.kind, s.H = L, B, D, rail, kind, L/2; s.sheer = [v*L/2 if v < .3 else v for v in sheer]
        s._x = np.linspace(-s.H, s.H, 121); s._q = np.linspace(0, 1, 41); s._z = np.array([s._girth(x) for x in s._x])

    def deck(s, x): t = np.clip(np.asarray(x, float)/s.H, -1, 1); return s.D+np.where(t > 0, s.sheer[1]*np.abs(t)**2.2, s.sheer[0]*np.abs(t)**2)
    def top(s, x): return s.deck(x)+s.rail

    def half(s, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); t = np.clip(x/s.H, -1, 1); a = np.abs(t); h = np.clip(z/(s.D*1.07), 0, 1.7)
        if s.kind == 'flat': return s.B/2*(1-.16*a**4)*(.80+.20*np.clip(h/.42, 0, 1)**.5)*np.where(h < .001, .97, 1)
        fine = (1-a**2.7)**.6; plan = fine if s.kind == 'boat' else np.where(t > 0, fine, 1-.30*a**2.3)
        low = np.clip(1-h/.52, 0, 1); f = (1-low**2.5)**.55*(1-.10*np.clip((h-.55)/.65, 0, 2)**1.6)
        sharp = 1+np.where((t > 0) | (s.kind == 'boat'), 1.5*a**4, 1.1*a**3); return s.B/2*plan*np.where(h < .55, f**sharp, f)

    def rake(s, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); t = x/s.H; h = z/s.D; k = s.L/28
        fore = (1.7 if s.kind != 'flat' else 2.4)*k*np.clip(t, 0, 1)**6*(h-.5); aft = -(.7 if s.kind == 'ship' else 1.4 if s.kind == 'boat' else 2.4)*k*np.clip(-t, 0, 1)**6*(h-.45); return x+np.where(t > 0, fore, aft)

    def skin(s, x, z, side, off=0.):
        x, z, off = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float), np.asarray(off, float)); e = .04
        P = lambda a, b: np.stack([s.rake(a, b), side*s.half(a, b), b], -1); p = P(x, z)
        if not off.any(): return p
        return p+s.normal(x, z, side)*off[..., None]

    def normal(s, x, z, side):
        e = .04; P = lambda a, b: np.stack([s.rake(a, b), side*s.half(a, b), b], -1); x, z = np.asarray(x, float), np.asarray(z, float)
        n = np.cross(P(np.clip(x+e, -s.H, s.H), z)-P(np.clip(x-e, -s.H, s.H), z), P(x, z+e)-P(x, np.maximum(z-e, 0)))*(-side)
        L = np.linalg.norm(n, axis=-1, keepdims=True); n = n/np.maximum(L, 1e-9); n = np.where(L < 1e-7, np.array([0, side, -.2]), n); return np.where(n[..., 1:2]*side < -1e-3, -n, n)

    def _girth(s, x):
        z = np.linspace(0, float(s.top(x)), 60); y = s.half(np.full(60, x), z); d = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; d = d+.25*z*(s.kind != 'flat'); return np.interp(s._q, d/d[-1], z)
    def z(s, x, q):
        """The height of a point the share q of the way round from keel to rail."""
        x, q = np.broadcast_arrays(np.asarray(x, float), np.asarray(q, float)); i = np.clip((x+s.H)/(2*s.H)*120, 0, 119.999); a = i.astype(int); f = i-a; j = np.clip(q*40, 0, 39.999); b = j.astype(int); g = j-b; Z = s._z
        return (1-f)*((1-g)*Z[a, b]+g*Z[a, b+1])+f*((1-g)*Z[a+1, b]+g*Z[a+1, b+1])
    def q(s, x, z):
        k = int(round(np.clip((x+s.H)/(2*s.H), 0, 1)*120)); return float(np.interp(z, s._z[k], s._q))
    def at(s, x, q, side, off=0.): return s.skin(x, s.z(x, q), side, off)

    def stations(s, x0=None, x1=None, step=STEP, fine=True):
        """Where the planking bends: every frame, and closer where the ends turn in."""
        x0, x1 = -s.H if x0 is None else x0, s.H if x1 is None else x1; X = [x0, x1, *(k*step for k in range(-60, 61))]
        if fine:
            for sg in (1, -1):
                if sg > 0 or s.kind != 'ship': X += [sg*s.H*v for v in (.80, .90, .96, .99)]
        X = np.unique(np.round([x for x in X if x0-1e-6 <= x <= x1+1e-6], 4)); keep = [X[0]]
        for x in X[1:-1]:
            if x-keep[-1] > .22*step and X[-1]-x > .08: keep.append(x)
        return np.array([*keep, X[-1]])

    def section(s, x, z0, z1, n=9, off=0.):
        """The outline of a cut across her at x between two heights, as (y, z), counter-clockwise seen from ahead of the bow side."""
        z = np.linspace(z0, z1, n); y = np.maximum(s.half(np.full(n, x), z)+off, .01); return [*zip(y, z), *zip(-y[::-1], z[::-1])]


def planking(m, L, stock, x0=None, x1=None, sides=(-1, 1), holes=(), lost=None, strake=.30, step=STEP, thick=THICK, inner=False, only_in=False, lap=0., q0=0., q1=1., off=0., col=1., rows=4, seed=0, edges=True, tints=None):
    """Her skin, strake by strake, each plank its own. tints: colours (red, green, blue about 1) dealt out to the planks, so that a wall is of many trees and
    of some old paint, never of one brown. A plank whose neighbour has gone ends in splinters along the grain. lost(x, z, chance) -> True where a plank has gone: its neighbours end ragged. inner: seen
    from within as well; only_in: a room's lining, nothing outside. lap: clinker, how far each strake stands over the one below."""
    X = L.stations(x0, x1, step); mid = L.z(0., np.linspace(0, 1, 30)); girth = np.hypot(np.diff(L.half(np.zeros(30), mid)), np.diff(mid)).sum(); n = max(3, round(girth*(q1-q0)/strake)); Q = np.linspace(q0, q1, n+1); nx = len(X)-1; k = stock.metres
    for side in sides:
        H = [Polygon([(x, L.q(x, z)) for x, z in [*((x, h.z0) for x in np.linspace(h.x0, h.x1, 5)), *((x, h.z1) for x in np.linspace(h.x1, h.x0, 5))]]) for h in holes if h.side == side]; g = np.random.default_rng([seed, side+3])
        gone = np.zeros((n+2, nx+2), bool)
        if lost is not None:
            for j in range(n):
                for i in range(nx): x = (X[i]+X[i+1])/2; gone[j+1, i+1] = lost(x, float(L.z(x, (Q[j]+Q[j+1])/2)), g.random())
        for j in range(n):
            i = -int(g.integers(4)); u0 = tone = row = None; tint = (1., 1., 1.); jag = lambda: g.uniform(.05, .45)
            for c in range(nx):
                if c == 0 or c >= i: i = c+int(g.integers(3, 6)); u0, tone, row = g.random(), g.uniform(.74, 1.08), f'board{int(g.integers(rows))}'; tint = tints[int(g.integers(len(tints)))] if tints else tint
                if gone[j+1, c+1]: continue
                a, b = X[c], X[c+1]; w = b-a; la = lb = 0.
                ends = [[(a, Q[j+1]), (a, Q[j])], [(b, Q[j]), (b, Q[j+1])]]
                for e, on, x, s in ((0, gone[j+1, c] and c, a, -1), (1, gone[j+1, c+2] and c < nx-1, b, 1)):          # splinters: long and short by turns, the break never square
                    if on:          # no two breaks alike: a long slanting split, one splinter left standing, or a few uneven teeth
                        kind = g.random(); k_ = g.random() < .5
                        if kind < .42: F, D = np.array([0, g.uniform(.3, .7), 1]), np.array([g.uniform(.02, .12), g.uniform(.10, .3), g.uniform(.4, .95)])
                        elif kind < .70: c_ = g.uniform(.12, .3); F, D = np.array([0, c_*.5, c_, c_+.10, 1]), np.array([g.uniform(.5, .9), g.uniform(.35, .6), g.uniform(.12, .2), g.uniform(.03, .10), g.uniform(.05, .2)])
                        else: F = np.sort(np.r_[0, 1, g.uniform(.12, .88, 4)]); D = g.uniform(.04, .34, 6)*np.where(g.random(6) < .3, 1.9, 1)
                        F, D = (1-F[::-1], D[::-1]) if k_ else (F, D); q_ = [(x+s*w*d, Q[j]+(Q[j+1]-Q[j])*f) for f, d in zip(F, D)]; ends[e] = q_ if e else q_[::-1]
                cell = Polygon([*ends[0], *ends[1]]); cut = [h for h in H if h.intersects(cell)]
                bits = [cell] if not cut else [p for p in shapely.get_parts(cell.difference(shapely.unary_union(cut))) if p.geom_type == 'Polygon' and p.area > 1e-6]
                for p in bits:
                    R = np.array(shapely.orient_polygons(p).exterior.coords)[:-1]; x, q = R[:, 0], R[:, 1]; t = (q-Q[j])/(Q[j+1]-Q[j]); zz = L.z(x, q); N = L.normal(x, zz, side); base = L.skin(x, zz, side); uv = np.column_stack((u0+x/k, stock.v(row, .03+.94*t))); shade = tone*col*(.80+.20*np.clip(t*5, 0, 1)); T = _fan(R)
                    out = base+N*(off+lap*(1-t))[:, None]; inn = base+N*(off-thick)
                    if not only_in: _put(m, stock.mat, out, uv, shade, N, T, side < 0, tint)
                    if inner or only_in: _put(m, stock.mat, inn, uv, shade*(.92 if only_in else .80), -N, T, side > 0, tint)
                    if not edges or only_in and not cut and lost is None: continue
                    for v in range(len(R)):
                        o = (v+1) % len(R); xm, qm = (R[v]+R[o])/2; rim = abs(R[v, 0]-R[o, 0]) < 1e-9 and (gone[j+1, c] and abs(xm-a) < 1e-6 or gone[j+1, c+2] and abs(xm-b) < 1e-6 or (c == 0 and abs(xm-a) < 1e-6 or c == nx-1 and abs(xm-b) < 1e-6) and abs(xm) < L.H-.01) or not cut and (xm < X[c]-1e-6 or xm > X[c+1]+1e-6) and abs(R[v, 1]-R[o, 1]) < (Q[j+1]-Q[j])*.999
                        rim = rim or abs(R[v, 1]-R[o, 1]) < 1e-9 and (gone[j, c+1] and abs(qm-Q[j]) < 1e-9 or gone[j+2, c+1] and abs(qm-Q[j+1]) < 1e-9 or j == n-1 and abs(qm-Q[-1]) < 1e-9) or bool(cut) and any(h.boundary.distance(shapely.Point(xm, qm)) < 2e-3 for h in cut)
                        if rim or lap and abs(R[v, 1]-R[o, 1]) < 1e-9 and abs(qm-Q[j]) < 1e-9 and j:
                            deep = inn if rim else base+N*off; P = [out[v], out[o], deep[o], deep[v]]; P = P if side < 0 else P[::-1]; e = [float(stock.v('end', y)) for y in (.3, .5)]; l = np.linalg.norm(out[v]-out[o])/k; m.quad(stock.mat, *P[::-1], [(u0, e[0]), (u0+l, e[0]), (u0+l, e[1]), (u0, e[1])], .7*tone*col)
    return m


def _fan(R):
    if len(R) <= 4: return np.array([(0, i, i+1) for i in range(1, len(R)-1)])
    import mapbox_earcut as e
    s = np.array(R, 'f8'); s[:, 1] *= 6; return e.triangulate_float64(np.ascontiguousarray(s), np.array([len(R)], 'uint32')).reshape(-1, 3)


def _put(m, mat, P, uv, col, N, T, flip, tint=(1., 1., 1.)):
    T = T[:, ::-1] if not flip else T; m.tris(mat, P[T], uv[T], np.asarray(col)[T][..., None]*np.asarray(tint, float), N[T])
    P2, U, C, N2 = m.parts[mat][-1]; bad = np.einsum('ij,ij->i', np.cross(P2[:, 1]-P2[:, 0], P2[:, 2]-P2[:, 0]), N2.mean(1)) < 0          # wound to the way it looks
    if bad.any(): m.parts[mat][-1] = tuple(np.where(bad[:, None, None], A[:, ::-1], A) for A in (P2, U, C, N2))


def spine(m, L, stock, w=.26, helm=.86, keel=True, stem=True, stern=True, rudder=False, col=.9, x0=None, x1=None, iron=None):
    """Keel, stem and stern post, and the rudder with its irons."""
    a, b = -L.H*.94 if x0 is None else x0, L.H*.88 if x1 is None else x1
    if keel: craft.member(m, (a, 0, -.10), (b, 0, -.10), w, w*1.25, stock, 'beam0', arris=.02, col=col)
    for on, s in ((stem, 1), (stern, -1)):
        if not on or s < 0 and L.kind == 'ship': continue
        z = np.linspace(-.12, float(L.top(s*L.H))+.35*(s > 0), 8); craft.bent(m, [(float(L.rake(s*L.H, max(v, 0)))+s*.05-(s*.22 if i == 0 else 0), 0, v) for i, v in enumerate(z)], w*.9, w*1.1, stock, 'beam1', up=(0, 1, 0), arris=.02, col=col)
    if rudder:
        z1 = float(L.deck(-L.H))*helm; x = lambda v: float(L.rake(-L.H, max(v, 0)))-.10; hi = z1+.5; wd = lambda v: .95*L.L/28+.35-(.3*L.L/28)*v/z1
        for i in range(3):
            f0, f1 = i/3, (i+1)/3; craft.member(m, (x(0)-wd(0)*(f0+f1)/2-.05, 0, -.15), (x(z1)-wd(z1)*(f0+f1)/2-.05, 0, z1+(.4 if i == 0 else -.25*i)), .11, (wd(0)+wd(z1))/6, stock, f'board{i}', up=(1, 0, 0), arris=.012, col=col*(.9+.07*i))
        if iron:
            for v in (.25, .75): craft.member(m, (x(v*z1)+.12, 0, v*z1), (x(v*z1)-wd(v*z1)*.8, 0, v*z1), .14, .09, iron, 'strap', arris=.004)
    return m


def ribs(m, L, stock, xs=None, z0=.02, z1=None, w=.18, h=.20, off=None, broken=0., col=.9, seed=0, n=7, sides=(-1, 1), holes=(), step=STEP):
    """Her frames, following the inside of the planking. broken: the share whose heads have gone. z1: how high they reach, a height or a function of x."""
    g = np.random.default_rng(seed); xs = np.arange(-math.floor((L.H-.5)/step), math.floor((L.H-.5)/step)+1)*step if xs is None else xs; off = THICK+h/2 if off is None else off
    for x in xs:
        for s in sides:
            t = float(z1(x)) if callable(z1) else float(L.top(x))-.1 if z1 is None else z1
            if g.random() < broken: t *= g.uniform(.45, .9)
            runs = [(z0, t)]
            for o in holes:
                if o.side == s and o.x0-w/2 < x < o.x1+w/2: runs = [r for a, b in runs for r in ((a, min(b, o.z0)), (max(a, o.z1), b)) if r[1]-r[0] > .15]
            for a, b in runs:
                z = np.linspace(a, b, n) if b-a > 1 else np.linspace(a, b, 3); craft.bent(m, [L.skin(x, max(v, .01), s, -off) if v > .3 else L.skin(x, max(v, .01), s, 0)*[1, .9, 0]+[0, 0, max(v, .01)+off] for v in z], w, h, stock, f'beam{int(g.integers(2))}', up=(1, 0, 0), arris=.014, col=col*g.uniform(.82, 1.06), seed=int(g.integers(999)), taper=.9)
    return m


def outline(L, x0, x1, z, off=.12, step=STEP):
    """The floor she has at a height, as a flat shape."""
    X = L.stations(x0, x1, step); y = np.maximum(L.half(X, np.full(len(X), z))-off, .02); r = L.rake(X, np.full(len(X), z)); return Polygon([*zip(r, -y), *zip(r[::-1], y[::-1])]).buffer(0)


def deck(m, L, stock, z, x0=None, x1=None, holes=(), off=.12, wide=.26, thick=.06, col=.95, seed=0, under=True, bay=4.8, solid=True, worn=0.):
    """A level deck to the hull's sides. holes: shapely shapes left open (hatches, stairs). worn: the share of its boards that have gone."""
    A = outline(L, -L.H if x0 is None else x0, L.H if x1 is None else x1, z, off)
    for h in holes: A = A.difference(h)
    a, _, b, _ = A.bounds; n = max(1, round((b-a)/bay)); g = np.random.default_rng(seed)
    for i in range(n):
        part = A & box(a+(b-a)*i/n, -99, a+(b-a)*(i+1)/n, 99)
        if worn: part = part.difference(shapely.unary_union([box(u, v, u+g.uniform(.6, 2.4), v+wide*g.integers(1, 3)) for u, v in zip(g.uniform(a, b, int(worn*A.area)), g.uniform(-L.B/2, L.B/2, int(worn*A.area)))])) if int(worn*A.area) else part
        cover.boards_over(m, part, (1, 0), z, stock, wide, thick, col, (0, .004), seed=seed+i, under=under)
    dark(m, stock, A, z)
    if solid: slab(m, A, z)
    return A


def ceiling(m, L, stock, z, x0=None, x1=None, holes=(), solid=True, **k):
    """A deck seen from below: the same boards, looking down, their faces at z. holes lie evenly to both sides."""
    from .mesh import Mesh
    q = Mesh(); A = outline(L, -L.H if x0 is None else x0, L.H if x1 is None else x1, z, k.pop('off', .05))
    for h in holes: A = A.difference(h)
    w = k.get('wide', .3); a, _, b, _ = A.bounds
    for i, (u, v) in enumerate(zip(np.arange(a, b, 4.8), [*np.arange(a, b, 4.8)[1:], b])): cover.boards_over(q, A & box(u, -99, v, 99), (1, 0), 0., stock, w, .05, k.get('col', .9), (0, .004), seed=k.get('seed', 0)+i, under=False)
    dark(q, stock, A, 0.); pose(q, math.pi, at=(0, 0, z)); m.add(q)
    if solid: slab(m, A, z+.14)
    return A


def dark(m, stock, A, z, down=.045):
    """What shows in the joints of a floor: the dark under it. A is the floor's outline."""
    for p in shapely.get_parts(A.simplify(.01)):
        if p.geom_type != 'Polygon' or p.area < .05: continue
        p = shapely.orient_polygons(p); R = [np.column_stack((np.array(r.coords)[:-1], np.full(len(r.coords)-1, z-down))) for r in (p.exterior, *p.interiors)]; n = sum(map(len, R)); m.poly(stock.mat, R[0], np.tile([.1, float(stock.v('edge', .5))], (n, 1)), .16, holes=R[1:])


def slab(m, A, z, thick=.12, wide=2.4):
    """Solid blocks under a floor of any outline."""
    a, c, b, d = A.bounds
    for x in np.arange(a, b, wide):
        for p in shapely.get_parts(A & box(x, c-1, min(x+wide, b), d+1)):
            if p.geom_type != 'Polygon' or p.area < .02: continue
            for q in ([p] if p.convex_hull.area < p.area*1.03 else [r for y in np.arange(c, d, .6) for r in shapely.get_parts(p & box(a, y, b, y+.6))]):
                if q.geom_type == 'Polygon' and q.area > .02: P = np.array(q.convex_hull.exterior.coords)[:-1]; m.hull(np.vstack([np.column_stack((P, np.full(len(P), v))) for v in (z, z-thick)]))


def beams(m, L, stock, z, xs, w=.22, h=.24, knees=True, off=.08, col=.88, seed=0, holes=(), iron=None):
    """Deck beams with their tops at z, a knee at each end. knees: False, or a call (x, side) that says whether one stands there: none over a run of shelves. iron: a metal stock; a strap then goes round each beam's ends, bolted, and one down each knee."""
    for x in xs:
        y = float(L.half(x, z-h/2))-off
        if y < .3 or any(p.x0 < x < p.x1 for p in holes): continue
        r = float(L.rake(x, z)); craft.member(m, (r, -y, z-h/2), (r, y, z-h/2), w, h, stock, 'beam0', arris=.014, col=col, seed=int(x*7)+seed, ends=(False, False))
        if iron:
            for s in (-1, 1):
                for d in (.42, min(1.5, y*.62)):
                    yy = s*(y-d); craft.member(m, (r-w/2-.012, yy, z-h/2), (r+w/2+.012, yy, z-h/2), .075, h+.022, iron, 'strap', arris=.003)
                    for e in (-1, 1): craft.turned(m, (r+e*(w/2+.008), yy, z-h*.5), (e, 0, 0), [(0, .022), (.012, .020), (.020, .008)], iron, 'worn', 6)
        if knees:
            k = min(.8, y*.4)
            for s in (-1, 1):
                if callable(knees) and not knees(x, s): continue
                craft.bent(m, [(r+.01, s*(float(L.half(x, z-h-k))-off-.10), z-h-k), (r+.01, s*(y-k*.40), z-h-k*.42), (r+.01, s*(y-k), z-h-.05)], w*.75, .16, stock, 'beam1', up=(1, 0, 0), arris=.012, col=col)


def face(m, L, stock, x, z0=.05, z1=None, out=1, holes=(), both=True, wide=.27, upright=True, rim=.16, col=.95, seed=0, off=0., solid=True, thick=.06, bow=0.):
    """A wall across her at x: a bulkhead, or the planked face of a sawn cut. out: which way it looks, 1 to the bow. holes: (y0, y1, z0, z1).
    rim: the width of the sawn timbers that show round it. Returns the shape it fills, as (y, z)."""
    z1 = float(L.top(x)) if z1 is None else z1; g = np.random.default_rng(seed+5); A = Polygon(L.section(x, z0, z1, 11, off)).buffer(0); B = A
    for h in holes: B = B.difference(box(h[0], h[2], h[1], h[3]))
    a, c, b, d = A.bounds; lo, hi = (a, b) if upright else (c, d); n = max(1, round((hi-lo)/wide)); cuts = np.linspace(lo, hi, n+1); pos = lambda y, z, o=0.: (np.asarray(L.rake(x, z))+o*np.ones_like(np.asarray(z)), y, z); k = stock.metres
    for i in range(n):
        s = box(cuts[i]+.006, -9, cuts[i+1]-.006, 99) if upright else box(-99, cuts[i]+.006, 99, cuts[i+1]-.006); tone, u0, row = col*g.uniform(.72, 1.05), g.random(), f'board{int(g.integers(4))}'; lift = g.uniform(0, .008)
        for p in shapely.get_parts(B & s):
            if p.geom_type != 'Polygon' or p.area < .003: continue
            P = np.array(shapely.orient_polygons(p).exterior.coords)[:-1]; al, ac = (P[:, 1], P[:, 0]) if upright else (P[:, 0], P[:, 1]); uv = np.column_stack((u0+al/k, stock.v(row, .03+.94*(ac-cuts[i])/(cuts[i+1]-cuts[i]))))
            for w in ((out,) if not both else (out, -out)): V = np.column_stack(pos(P[:, 0], P[:, 1], w*(thick/2+lift))); m.poly(stock.mat, V if w > 0 else V[::-1], uv if w > 0 else uv[::-1], tone*(1 if w == out else .85))
    if upright is not None:          # dark behind the joints
        V = np.array(shapely.orient_polygons(B.buffer(-.004) if B.buffer(-.004).geom_type == 'Polygon' else B).exterior.coords)[:-1]; H = [np.array(q.coords)[:-1] for q in getattr(B.buffer(-.004), 'interiors', [])]; lift = lambda Q, w=1: np.column_stack(pos(Q[:, 0], Q[:, 1], w*.012))
        for w in (1, -1): R = [lift(V, w), *(lift(q, w) for q in H)]; m.poly(stock.mat, R[0] if w > 0 else R[0][::-1], np.column_stack((V[:, 0]/k, np.full(len(V), stock.v('edge', .5))))[::(1 if w > 0 else -1)] if not H else np.zeros((sum(map(len, R)), 2))+[.1, float(stock.v('edge', .5))], .22, holes=R[1:])
    for h in holes:
        y0, y1, a0, a1 = h
        for p, q, u in (((y0, a0), (y0, a1), (0, 1, 0)), ((y1, a1), (y1, a0), (0, 1, 0)), ((y0, a1), (y1, a1), (0, 0, 1)), *((((y1, a0), (y0, a0), (0, 0, 1)),) if a0 > z0+.1 else ())):
            craft.member(m, pos(*p), pos(*q), thick+.09, .10, stock, 'beam1', up=u, arris=.008, col=col*.8)
    if rim:
        for s in (-1, 1): Z = np.linspace(max(z0, .06), z1, 9); craft.bent(m, [(float(L.rake(x, z)), s*(float(L.half(x, z))+off-rim/2+.03), z) for z in Z], rim*1.1, rim, stock, 'beam0', up=(1, 0, 0), arris=.012, col=col*.92, seed=seed)
    if solid: wall(m, L, x, z0, z1, holes)
    return B


def boarded(m, shape, place, stock, wide=.27, upright=True, col=.95, seed=0, back=True, lift=.03):
    """Boards laid over any flat shape that stands, a wall, a door, the head of a cask: each its own, with the dark behind their joints.
    shape: shapely, in metres along and up. place(s, h, out) -> points, so out > 0 is the side that is seen."""
    g = np.random.default_rng(seed); shape = shape.buffer(0); a, c, b, d = shape.bounds; lo, hi = (a, b) if upright else (c, d); n = max(1, round((hi-lo)/wide)); e = np.linspace(lo, hi, n+1); k = stock.metres
    def put(P, uv, t, o):
        V = np.asarray(place(P[:, 0], P[:, 1], o)); N = np.cross(V[1]-V[0], V[2]-V[1]); far = np.asarray(place(P[:1, 0], P[:1, 1], o+1.))[0]-V[0]; good = np.sum(np.cross(V, np.roll(V, -1, 0)), 0) @ far > 0; m.poly(stock.mat, V if good else V[::-1], uv if good else uv[::-1], t)
    for i in range(n):
        for p in shapely.get_parts(shape & (box(e[i], -999, e[i+1], 999) if upright else box(-999, e[i], 999, e[i+1]))):
            if p.geom_type != 'Polygon' or p.area < .003: continue
            P = np.array(shapely.orient_polygons(p).exterior.coords)[:-1]; al, ac = (P[:, 1], P[:, 0]) if upright else (P[:, 0], P[:, 1]); put(P, np.column_stack((g.random()+al/k, stock.v(f'board{int(g.integers(4))}', .03+.94*(ac-e[i])/(e[i+1]-e[i])))), col*g.uniform(.72, 1.05), lift+g.uniform(0, .008))
    return m


def wall(m, L, x, z0, z1, holes=(), deep=.16):
    """Solid blocks for a face, open at its holes that a person passes."""
    y = float(L.half(x, (z0+z1)/2))+.1; c = float(L.rake(x, (z0+z1)/2)); E = sorted({-y, y, *(v for h in holes for v in h[:2])})
    for a, b in zip(E, E[1:]):
        h = next((h for h in holes if h[0] <= a+1e-6 and b <= h[1]+1e-6 and h[3]-h[2] > 1.5), None)
        for u, v in ([(z0, z1)] if h is None else [(z0, h[2]), (h[3], z1)]):
            if v-u > .08: m.solid((c, (a+b)/2, (u+v)/2), (deep, b-a, v-u))


def solids(m, L, x0=None, x1=None, whole=True, holes=(), z=(0, .35, .75, 1.6), rail=True, step=2*STEP, inn=.28, upto=None, low=0.):
    """What stops a person. whole: lengths of the whole body, for one nobody enters. Else her two sides, open at holes."""
    X = L.stations(x0, x1, step, False); up = lambda x: float(L.deck(x)) if upto is None else upto
    for a, b in zip(X, X[1:]):
        if b-a < .1: continue
        if whole: m.hull([L.skin(x, v*up(x), s) for x in (a, b) for v in (0, .15, .35, .65, 1) for s in (-1, 1)])
        for s in (-1, 1):
            if not whole:          # low: where the floor is, so that no block's chord stands up through it
                E = [0, .05, .11, .19, .30, .48, .75, 1.] if not low else [low/up(a)+(1-low/up(a))*v for v in (-.03, .06, .14, .26, .45, .7, 1.)]; H = [h for h in holes if h.side == s and h.x0 < b-.05 and h.x1 > a+.05]; cuts = sorted({a, b, *(min(max(v, a), b) for h in H for v in (h.x0, h.x1))})
                for p, q in zip(cuts, cuts[1:]):
                    if q-p < .04: continue
                    o = next((h for h in H if h.x0 <= p+1e-6 and q <= h.x1+1e-6), None)
                    for u, v in zip(E, E[1:]):
                        for lo, hi in ([(u, v)] if o is None else [(u, min(v, o.z0/up(p))), (max(u, o.z1/up(p)), v)]):
                            if hi-lo > .01: m.hull([L.skin(x, t*up(x), s, d) for x in (p, q) for t in (lo, hi) for d in (0, -inn)])
            if rail and L.rail > .3: m.hull([L.skin(x, float(L.deck(x))+h, s, o) for x in (a, b) for h in (-.05, L.rail) for o in (0, -.16)])


def turned(roll=0., pitch=0., yaw=0.):
    """roll: over to starboard is minus, keel up is pi. pitch: the bow up. yaw: the bow round to the left. Radians."""
    c, s = math.cos, math.sin; X = np.array([[1, 0, 0], [0, c(roll), -s(roll)], [0, s(roll), c(roll)]]); Y = np.array([[c(pitch), 0, -s(pitch)], [0, 1, 0], [s(pitch), 0, c(pitch)]]); Z = np.array([[c(yaw), -s(yaw), 0], [s(yaw), c(yaw), 0], [0, 0, 1]]); return Z @ Y @ X


def pose(m, roll=0., pitch=0., yaw=0., at=(0, 0, 0)):
    """The mesh and its solids laid over. A box that no longer stands upright becomes a convex block."""
    R, at = turned(roll, pitch, yaw), np.asarray(at, float)
    for k, rows in m.parts.items(): m.parts[k] = [(P @ R.T+at, U, C, N @ R.T) for P, U, C, N in rows]
    level = abs(roll) < 1e-6 and abs(pitch) < 1e-6; m.hulls = [np.asarray(h) @ R.T+at for h in m.hulls]; B, m.boxes = m.boxes, []
    for x, y, z, w, d, h, a in B:
        if level: m.boxes.append([*(R @ [x, y, z]+at), w, d, h, a+yaw]); continue
        u, v = np.array([math.cos(a), math.sin(a), 0])*w/2, np.array([-math.sin(a), math.cos(a), 0])*d/2; m.hulls.append(np.array([[x, y, z]+i*u+j*v+[0, 0, k*h/2] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) @ R.T+at)
    return m
