"""Rooms fitted inside real, crooked buildings. Shared by every city; carries no city's shapes.

A Cell is one interior: Rooms (a ring of walls, a floor level, a clear height), stairs between storeys and
links between rooms. `fit` sets a ring inside an outline by each wall's own thickness and remembers which
outer wall each inner wall belongs to, so doors and windows cut outside open in the right place inside.
Walls are walked anticlockwise with the room on the left. A wall's face is read from inside the room:
s metres from its left end, h metres up, d metres out into the room.
"""
import math
from dataclasses import dataclass, field
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, LineString, Point, box
from .mesh import Mesh, Face, TILE, inset

UP = np.array([0, 0, 1.])


def ring_of(g): return np.array(sh.orient_polygons(g).exterior.coords)[:-1]
def biggest(g):
    q = [x for x in sh.get_parts(g) if x.geom_type == 'Polygon' and x.area > 1e-4]; return max(q, key=lambda x: x.area) if q else Polygon()


def fit(outline, thick, spike=.42, tol=.12, near=None):
    """Ring inside an outline, wall i set in by thick[i]. Returns (ring, source edge of each wall or -1).

    Corners too sharp to stand in are cut off square: the leftover is wall. Where a waist is too thin to walk
    through, the part by the point `near` (the street door) is the room; without one, the largest."""
    P = np.asarray(outline, float); n = len(P); g = Polygon(P)
    cut = [LineString([P[i], P[(i+1) % n]]).buffer(thick[i], cap_style='square') for i in range(n)]
    q = g.difference(sh.union_all(cut)); q = biggest(q) if near is None else q; w = q.buffer(-spike, join_style='mitre'); w = biggest(w) if near is None else min(sh.get_parts(w), key=lambda x: x.distance(Point(near))-.02*min(x.area, 5)); q = biggest(w.buffer(spike, join_style='mitre', mitre_limit=1.7) & q).simplify(tol)
    R = ring_of(q); R = R[[i for i in range(len(R)) if np.hypot(*(R[i]-R[i-1])) > .05]]; src = []
    for i in range(len(R)):
        a, b = R[i], R[(i+1) % len(R)]; u = (b-a)/np.hypot(*(b-a)); m = (a+b)/2; best = (-1, .16)
        for j in range(n):
            c, d = P[j], P[(j+1) % n]; v = (d-c)/np.hypot(*(d-c))
            if u @ v < .985: continue
            off = abs((m-c) @ np.array([-v[1], v[0]])-thick[j]); t = (m-c) @ v
            if off < best[1] and -.3 < t < np.hypot(*(d-c))+.3: best = (j, off)
        src.append(best[0])
    return R, src


@dataclass
class Hole:
    kind: str                       # door window shop link niche
    s: float                        # centre, metres along the face
    w: float
    h0: float                       # sill above this floor
    t: float                        # height
    depth: float = .4
    ref: str = ''
    data: dict = field(default_factory=dict)


class Room:
    def __init__(self, id, ring, src, z, h, lot=None, level=0):
        self.id, self.ring, self.src, self.z, self.h, self.lot, self.level = id, np.asarray(ring, float), list(src), float(z), float(h), lot, level
        self.holes = [[] for _ in self.ring]; self.claims = [[] for _ in self.ring]; self.wells = []; self.stairs = []; self.solid = []; self.items = []; self.over = []; self.info = {}
    @property
    def n(self): return len(self.ring)
    @property
    def poly(self): return Polygon(self.ring)
    @property
    def floor(self): return self.poly.difference(sh.union_all(self.wells)) if self.wells else self.poly
    def ends(self, i): return self.ring[i], self.ring[(i+1) % self.n]
    def length(self, i): a, b = self.ends(i); return float(np.hypot(*(b-a)))
    def face(self, i, h=None, z=None):
        a, b = self.ends(i); z = self.z if z is None else z; h = self.h if h is None else h
        return Face([*b, z], [*a, z], [*b, z+h], [*a, z+h])
    def inward(self, i): a, b = self.ends(i); u = (b-a)/np.hypot(*(b-a)); return np.array([-u[1], u[0]])
    def spot(self, i, s, d=0.): a, b = self.ends(i); return b+(a-b)*s/self.length(i)+self.inward(i)*d
    def s_of(self, i, q): a, b = self.ends(i); return float((np.asarray(q)[:2]-b) @ (a-b)/self.length(i))
    def yaw(self, i): """A thing whose back is to wall i and whose front looks into the room along its +y."""; m = self.inward(i); return math.atan2(m[1], m[0])-math.pi/2
    def claim(self, i, s0, s1, what): self.claims[i].append((s0, s1, what))
    def free(self, i, pad=.08):
        """Stretches of wall nothing has taken, as (s0, s1)."""
        L = self.length(i); cut = sorted([(max(0, a), min(L, b)) for a, b, _ in self.claims[i]]); out = []; x = pad
        for a, b in cut:
            if a-x > .3: out.append((x, a))
            x = max(x, b)
        if L-pad-x > .3: out.append((x, L-pad))
        return out


class Cell:
    def __init__(self, id): self.id = id; self.rooms = []; self.links = []; self.doors = []; self.refs = []; self.pieces = {}; self.lights = []; self.fires = []; self.solids = []; self.reserves = []; self.notes = []
    def put(self, name, at, yaw=0., scale=1., kind='STAT', **k): self.refs.append(dict(piece=name, at=[float(v) for v in at], yaw=float(yaw), scale=float(scale), kind=kind, **k))
    def slab(self, poly, z0, z1):
        """Collision: a flat-topped prism for each convex part."""
        for q in convex(poly): self.solids.append(np.r_[np.column_stack((q, np.full(len(q), z0))), np.column_stack((q, np.full(len(q), z1)))])


def convex(g):
    """A polygon (holes allowed) as few convex rings: triangles merged greedily."""
    out = []
    for p in sh.get_parts(g):
        if p.geom_type != 'Polygon' or p.area < .004: continue
        if not p.interiors and p.convex_hull.area-p.area < 1e-3: out.append(ring_of(p)); continue
        tri = [t for t in sh.get_parts(sh.constrained_delaunay_triangles(p)) if t.area > 1e-4]
        go = True
        while go:
            go = False
            for i in range(len(tri)):
                for j in range(i+1, len(tri)):
                    if tri[i].distance(tri[j]) > 1e-6: continue
                    u = tri[i] | tri[j]
                    if u.geom_type == 'Polygon' and u.convex_hull.area-u.area < 2e-3: tri[i] = u.convex_hull; tri.pop(j); go = True; break
                if go: break
        out += [ring_of(t) for t in tri]
    return out


# ------------------------------------------------------------------------------------------- stairs
@dataclass
class Stair:
    treads: list                    # (ring xy ccw, top z, low side as two points)
    flights: list                   # (inner line start xy, end xy, z at start, going, count, rise, wall start xy, wall end xy, unit)
    well: object
    area: object
    foot: np.ndarray
    head: np.ndarray
    z0: float
    z1: float
    width: float
    edges: list
    solid: bool = True
    open: int = 0                   # steps at the foot left without a parapet, to be entered from the side


def _line(room, i, sgn):
    a, b = room.ends(i); return (a, b) if sgn > 0 else (b, a)


def stairs(lo, up, width=.95, goings=(.27, .25, .235, .22), avoid=(), head=2.4, slab=.3, exit=.85, prefer=None, walk=.31, slack=.36, clear=0.):
    """Best stair from room lo to room up: along one wall, or round one corner. None where nothing fits.

    walk is half the clear width wanted from the stair's ends to every door; slack is how far an end may lie from it.
    clear, if given, is half the width that must lead right up to the foot: for a room whose corner would pinch it."""
    H = up.z-lo.z; n = math.ceil(H/.2-1e-6); rise = H/n; best = []; PL, PU = lo.poly, up.poly
    for g in goings:
        for i in range(lo.n):
            for sgn in (1, -1):
                a, b = _line(lo, i, sgn); L = np.hypot(*(b-a)); u = (b-a)/L; m = lo.inward(i); near = [q for q in PU.exterior.coords]
                shift = max(0., min((np.array(q)-a) @ m for q in up.ring if -.6 < (np.array(q)-a) @ u < L+.6) if any(-.6 < (np.array(q)-a) @ u < L+.6 for q in up.ring) else 0.)
                shift = shift if shift < .7 else 0.; W = width+shift
                # straight
                need = (n-1)*g
                for s0 in np.r_[np.arange(.95, L-need-exit+1e-6, .35), [.2] if L-need-exit >= .2 else []]:
                    best = _try(lo, up, PL, PU, [(a, u, m, s0, n-1, i)], None, W, g, rise, n, head, avoid, best, exit, slab, prefer)
                # round the corner at b
                j = (i+sgn) % lo.n; c, d = _line(lo, j, sgn); L2 = np.hypot(*(d-c)); v = (d-c)/L2; m2 = lo.inward(j); cos = u @ v
                if not -.45 < cos < .8 or (u[0]*v[1]-u[1]*v[0])*sgn <= 0: continue
                q = [(np.array(x)-c) @ m2 for x in up.ring if -.6 < (np.array(x)-c) @ v < L2+.6]; far = max(0., min(q)) if q else 0.; W = width+max(shift, far if far < .7 else 0.)          # the storey above may stand in from either wall
                den = u[0]*v[1]-u[1]*v[0]; o1, o2 = a+m*W, c+m2*W; w = o2-o1; C = o1+u*((w[0]*v[1]-w[1]*v[0])/den); e1 = (C-a) @ u; s2 = (C-c) @ v
                k1max = int((e1-.2)/g); k2max = int((L2-s2-exit)/g)
                for k1 in range(2, min(k1max, n-4)+1):
                    k2 = n-2-k1
                    if k2 < 2 or k2 > k2max: continue
                    best = _try(lo, up, PL, PU, [(a, u, m, e1-k1*g, k1, i), (c, v, m2, s2, k2, j)], [a+u*e1, b, c+v*s2, C], W, g, rise, n, head, avoid, best, exit, slab, prefer)
        for cost, q in sorted(best, key=lambda x: x[0])[:160]:
            if clear and not _reached(lo, q, q.foot, lo.wells, q.area.difference(sh.union_all([Polygon(t[0]).buffer(.01) for t in q.treads[:q.open]])) if q.open else q.area, clear, .1, True): continue
            if _reached(lo, q, q.foot, lo.wells, q.area.difference(sh.union_all([Polygon(t[0]).buffer(.01) for t in q.treads[:q.open]])) if q.open else q.area, walk, slack) and _reached(up, q, q.head, [*up.wells, q.well], None, walk, slack): return q
        best = []
    return None


def _reached(r, q, at, wells, solid, walk=.31, slack=.36, foot=False):
    """Can a person walk from the stair's end to every door of the room and to most of its floor?"""
    g = r.poly.buffer(-walk)-sh.union_all([w.buffer(walk, quad_segs=2) for w in wells]+[s.area.buffer(walk-.03, quad_segs=2) for s in r.stairs]+([solid.buffer(walk-.03, quad_segs=2)] if solid is not None else [])); P = sh.get_parts(g)
    if not len(P): return False
    b = max(P, key=lambda p: p.area); K = [at, *[s.foot for s in r.stairs], *[s.head for s in r.info.get('below', [])]]
    K += [r.spot(i, (x+y)/2, .75) for i in range(r.n) for x, y, what in r.claims[i] if what in ('door', 'link')]
    if foot: return b.distance(Point(at)) < slack
    return b.area > .75*g.area and all(b.distance(Point(k)) < slack for k in K)


def _try(lo, up, PL, PU, legs, land, W, g, rise, n, head, avoid, best, exit, slab, prefer):
    z = lo.z; T = []; F = []; cost = 0.; k = 0
    for q, (a, u, m, s0, c, i) in enumerate(legs):
        lo_s = min(lo.s_of(i, a+u*s0), lo.s_of(i, a+u*(s0+c*g))); hi_s = max(lo.s_of(i, a+u*s0), lo.s_of(i, a+u*(s0+c*g)))
        for x, y, what in lo.claims[i]:
            if x < hi_s+.1 and y > lo_s-.1:
                if what in ('door', 'link', 'stair'): return best
                cost += 1.2
        if lo.src[i] in avoid: cost += .8
        if prefer is not None and i in prefer: cost -= 2.
        F.append((a+u*s0+m*W, a+u*(s0+c*g)+m*W, z+k*rise, g, c, rise, a+u*s0, a+u*(s0+c*g), u))
        for x in range(c):
            p, r = a+u*(s0+x*g), a+u*(s0+(x+1)*g); k += 1; T.append(([p, r, r+m*W, p+m*W], z+k*rise, (p, p+m*W)))
        if q == 0 and land: k += 1; T.append((land, z+k*rise, (land[0], land[3])))
    a, u, m, s0, c, i = legs[-1]; end = a+u*(s0+c*g); out = Polygon([end, end+u*exit, end+u*exit+m*W, end+m*W]); a0, u0, m0, s00, *_ = legs[0]; st = a0+u0*s00; into = Polygon([st, st-u0*.8, st-u0*.8+m0*W, st+m0*W])
    side = Polygon([st, st-u0*.8, st-u0*.8+m0*(W+.8), st+u0*.3+m0*(W+.8), st+u0*.3+m0*W, st+m0*W])
    rings = [ring_of(Polygon(t[0])) for t in T]; area = sh.union_all([Polygon(r) for r in rings]).buffer(.002)
    if area.difference(PL.buffer(.06)).area > .10: return best
    if (out & PU).area < out.area*.72 or (side & PL).area < .5: return best
    if up.wells and out.intersection(sh.union_all(up.wells)).area > .05: return best
    if lo.wells and area.intersection(sh.union_all(lo.wells)).area > 1e-3:
        w = sh.union_all(lo.wells)
        if side.difference(w).area < .85 or Polygon(T[0][0]).intersection(w).area > .02: return best
        cost -= 1.                                                    # over the flight below is the best place for a flight
    well = sh.union_all([Polygon(r) for r, t in zip(rings, T) if up.z-slab-t[1]+rise < head-slab*0]).buffer(.002)
    if well.is_empty: return best
    for q in lo.info.get('below', []):          # the flight that comes up from below keeps 2.05 m of air under this one
        if any(t[1]-.35-b[1] < 2.05 and Polygon(r).intersection(Polygon(b[0])).area > .02 for r, t in zip(rings, T) for b in q.treads): return best
    if well.difference(PU.buffer(.3)).area > .15: return best         # its head would come up outside the room above
    cost += 25*well.difference(PU.buffer(.12)).area         # or against that room's wall
    rest = biggest(PU.difference(well)); cost += 6*max(0, .5-rest.area/PU.area)+.5*(len(legs)-1)+(.27-g)*22; cost += .6*max(0, (area.area-rest.area*.45))
    cent = np.array(PL.centroid.coords[0]); 
    mk = lambda op, foot: Stair([(r, t[1], t[2]) for r, t in zip(rings, T)], F, well & PU.buffer(.3), area, foot, end+u*.45+m*W/2, lo.z, up.z, W, [(l[5],) for l in legs], open=op)
    best.append((cost, mk(0, st-u0*.45+m0*W/2)))
    if legs[0][4] > 3: best.append((cost+2.5, mk(2, st+m0*(W+.45)+u0*.25)))          # entered from the side, over two open steps
    return best


def seat(lo, up, st):
    """Record a chosen stair on both rooms."""
    lo.stairs.append(st); up.wells.append(st.well); st.solid = lo.level == 0
    for a, b, z, g, c, r, p, q, u in st.flights:
        for i in range(lo.n):
            f = lo.inward(i)
            if abs((p-lo.ends(i)[0]) @ f) < .02 and abs((q-lo.ends(i)[0]) @ f) < .02: s = sorted((lo.s_of(i, p), lo.s_of(i, q))); lo.claim(i, s[0]-.05, s[1]+.05, 'stair')
    for i in range(up.n):
        a, b = up.ends(i); w = st.well.buffer(.35) & LineString([a, b])
        if not w.is_empty and w.length > .1: s = sorted(up.s_of(i, q) for q in (w.bounds[:2], w.bounds[2:], (w.bounds[0], w.bounds[3]), (w.bounds[2], w.bounds[1]))); L = up.length(i); q = [up.s_of(i, c) for g in sh.get_parts(w) for c in g.coords]; up.claim(i, min(q), max(q), 'well')
    up.solid.append(Point(st.head).buffer(.42)); lo.solid.append(st.area); lo.solid.append(Point(st.foot).buffer(.45))


# ------------------------------------------------------------------------------------------- building faces
def pieces_of(g): return [p for p in sh.get_parts(g) if p.geom_type == 'Polygon' and p.area > 2e-4]


def zone(m, f, h0, h1, mat, holes=(), out=0., strip=None, col=None, s0=0., s1=None, corner=.4, u0=0., base=0., turn=False):
    """A level band of wall between two heights, cut by openings, standing out metres from the face.

    strip=(v0, v1) runs a trim along it, else the material tiles in metres. col(s, h) gives the shade."""
    s1 = f.L if s1 is None else s1; k = TILE.get(mat, 1.); g = box(s0, h0, s1, h1)
    if len(holes): g = g.difference(sh.union_all([Polygon(o).buffer(1e-6) for o in holes]))
    cuts = [s0]+([s0+corner, s1-corner] if corner and s1-s0 > 2.6*corner else [])+[s1]
    for a, b in zip(cuts, cuts[1:]):
        for p in pieces_of(g & box(a, h0, b, h1)):
            rings = [np.array(sh.orient_polygons(p).exterior.coords)[:-1]]+[np.array(q.coords)[:-1] for q in p.interiors]
            def uv(r): 
                if strip: q = np.stack([(r[:, 0]+u0)/k, strip[0]+(r[:, 1]-h0)/(h1-h0)*(strip[1]-strip[0])], -1)
                else: q = np.stack([(r[:, 0]+u0)/k, (r[:, 1]+base)/k], -1)
                return q[:, ::-1] if turn else q
            P = [f.at(r[:, 0], r[:, 1], out) for r in rings]; al = np.concatenate(rings); c = 1. if col is None else shade3(col(al[:, 0], al[:, 1]))
            m.poly(mat, P[0], np.concatenate([uv(r) for r in rings]), c, P[1:])
    if out > .015:
        top = .92 if col is None else None
        for p in pieces_of(g):
            r = np.array(sh.orient_polygons(p).exterior.coords)
            for a, b in zip(r, r[1:]):
                L = math.dist(a, b)
                if L < .02 or (abs(a[0]-b[0]) < 1e-6 and (abs(a[0]-s0) < 1e-4 and s0 <= 0 or abs(a[0]-s1) < 1e-4 and s1 >= f.L-1e-6)) or (abs(a[1]-b[1]) < 1e-6 and a[1] < .01): continue
                A, B, C, D = f.at(a[0], a[1], out), f.at(b[0], b[1], out), f.at(b[0], b[1]), f.at(a[0], a[1]); v = strip[1]-.004 if strip else 0.; w = v-min(out, .06)/k if strip else out/k; q = shade3(col(np.array([a[0], b[0]]), np.array([a[1], b[1]]))) if col is not None else np.full((2, 3), .92); dim = 1.06 if a[1] > (h0+h1)/2 and abs(a[1]-b[1]) < 1e-6 else .7
                m.quad(mat, D, C, B, A, [(a[0]/k, w), (b[0]/k if abs(b[0]-a[0]) > L/2 else a[0]/k+L/k, w), (b[0]/k if abs(b[0]-a[0]) > L/2 else a[0]/k+L/k, v), (a[0]/k, v)], np.clip(np.array([q[0], q[1], q[1], q[0]])*dim, 0, 1))


def shade3(c): c = np.asarray(c, float); return np.repeat(c[:, None], 3, 1) if c.ndim == 1 else c


def flat(m, mat, g, z, up=True, along=None, col=None, origin=(0, 0)):
    """A level polygon with holes, tiled in metres along a direction."""
    k = TILE.get(mat, 1.); t = np.array(along if along is not None else (1, 0), float); t /= np.hypot(*t); w = np.array([-t[1], t[0]])
    for p in pieces_of(g):
        r = [np.array(sh.orient_polygons(p).exterior.coords)[:-1]]+[np.array(q.coords)[:-1] for q in p.interiors]; r = [x if up else x[::-1] for x in r]; al = np.concatenate(r)-origin
        zz = z(np.concatenate(r)) if callable(z) else np.full(len(al), float(z)); P = np.column_stack((np.concatenate(r), zz)); i = np.cumsum([0]+[len(x) for x in r]); c = 1. if col is None else shade3(col(np.concatenate(r)))
        m.poly(mat, P[:i[1]], np.stack([al @ t, al @ w], 1)/k, c, [P[a:b] for a, b in zip(i[1:], i[2:])])


def reveal(m, f, o, depth, mat, front=0., splay=0., back=None, backmat='glass', rect=None, col=.85, inner=.6, floor=True, backcol=1.):
    """The thickness of an opening. splay narrows it towards the light. back: 'fill' closes it with backmat."""
    c = np.array([(o[:, 0].min()+o[:, 0].max())/2, o[:, 1].min()+(np.ptp(o[:, 1]))*.45]); w = np.ptp(o[:, 0]); q = c+(o-c)*(1-2*splay/w) if splay else o; k = TILE.get(mat, 1.); n = len(o); run = 0
    if not floor: q = q.copy(); q[np.abs(o[:, 1]-o[:, 1].min()) < 1e-6, 1] = o[:, 1].min()
    A = f.at(o[:, 0], o[:, 1], front); B = f.at(q[:, 0], q[:, 1], -depth)
    for i in range(n):
        j = (i+1) % n; d = math.dist(o[i], o[j])
        if d < 1e-4 or (not floor and abs(o[i, 1]-o[j, 1]) < 1e-6 and o[i, 1] < o[:, 1].min()+1e-6): run += d; continue
        m.quad(mat, A[i], A[j], B[j], B[i], [(run/k, 0), ((run+d)/k, 0), ((run+d)/k, (depth+front)/k), (run/k, (depth+front)/k)], [col, col, inner, inner]); run += d
    if back:
        lo, hi = q.min(0), q.max(0); uv = (q-lo)/(hi-lo); m.poly(backmat, B, rect(uv) if rect else (q/TILE.get(backmat, 1.)), backcol)


def shadow(room, i, h, low=.66, high=.78, side=.84):
    """Corner shade for a wall: darker at the foot, under the ceiling and into its two corners."""
    L = room.length(i)
    return lambda s, y: np.interp(y, [0, .35, 1.1, h-.7, h], [low, .86, 1., 1., high])*np.interp(np.minimum(s, L-s), [0, .4], [side, 1.])


def path(m, mat, P, w, d, strip=None, col=1., up=None, sides=True, normal=None):
    """A bar of width w and depth d swept along points: arch ribs, braces, rails. normal: which way its front looks."""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; k = TILE.get(mat, 1.); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/k
    N = np.asarray(normal if normal is not None else (0, 0, -1.), float); N = np.broadcast_to(N, P.shape); S = np.cross(T, N); S /= np.maximum(np.linalg.norm(S, axis=1), 1e-9)[:, None]; F = np.cross(S, T); C = np.broadcast_to(np.asarray(col, float), n)
    a, b = P-S*w/2+F*d, P+S*w/2+F*d; c, e = P+S*w/2, P-S*w/2; v0, v1 = strip or (0., w/k); t = min(d/k, (v1-v0)*.4)
    for i in range(n-1):
        q = [C[i], C[i+1], C[i+1], C[i]]
        _q(m, mat, a[i], b[i], b[i+1], a[i+1], [(run[i], v0), (run[i], v1), (run[i+1], v1), (run[i+1], v0)], [C[i], C[i], C[i+1], C[i+1]], F[i])
        if sides:
            _q(m, mat, b[i], c[i], c[i+1], b[i+1], [(run[i], v1), (run[i], v1-t), (run[i+1], v1-t), (run[i+1], v1)], .75*np.array([C[i], C[i], C[i+1], C[i+1]]), S[i])
            _q(m, mat, e[i], a[i], a[i+1], e[i+1], [(run[i], v0+t), (run[i], v0), (run[i+1], v0), (run[i+1], v0+t)], .75*np.array([C[i], C[i], C[i+1], C[i+1]]), -S[i])


def _q(m, mat, a, b, c, d, uv, col, face):
    """Quad turned to look along face."""
    n = np.cross(b-a, c-a)
    if n @ face < 0: a, b, c, d = d, c, b, a; uv = uv[::-1]; col = list(col)[::-1]
    m.quad(mat, a, b, c, d, uv, np.asarray(col, float))
