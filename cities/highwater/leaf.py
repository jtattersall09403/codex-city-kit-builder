"""The giant leaf that a person walks on, its stalk, and how both are bent, torn, leaned and broken.

    L = leaf.Leaf("four", r=8.8, notch=200, open=[(75, 3.)], pond=(2, -1, 2.4))      # its own frame: the stalk at 0, the deck at z 0, degrees against the clock from east
    M = L.mesh()                      # top, under side, ribs, rim, solids
    leaf.stalk("four", foot, top)     # a horn stalk at its true length

The ribs are a tree: 13 from the stalk, 26 past two fifths of the way, 52 at the rim. The skin follows the same tree, so the light between
two ribs is one long pane, and a pane can be eaten out.
"""
import math

import mapbox_earcut as earcut
import numpy as np
from shapely.geometry import MultiPoint, Polygon
from shapely.ops import unary_union

from stock import HORN, HORNS, LEAF, LEAF2, RIMS, SKIRT, UNDER, mesh, rand, unit
from lite import collide
from lite.mesh import TILE

MAIN, FINE = 13, 104                                   # ribs at the stalk; columns at the rim for solids and far models
CLOSE = 156                                            # columns at the rim of the model itself
RINGS = (0., .08, .16, .30, .40, .48, .58, .67, .76, .84, .92, 1.)
HALF = 4                                               # up to this ring a third of the columns do
APEX = .30                                             # how near the stalk the notch comes
THIN = .11                                             # the skin, from its top to its under side
RIM = 1.0


def bell(a, at, half):
    """1 at an angle, 0 half degrees away and beyond; wraps."""
    d = np.abs((np.asarray(a, float)-at+180) % 360-180)
    return np.clip(1-d/half, 0, 1)


class Leaf:
    def __init__(self, name, r, notch, open=(), low=(), pond=None, eaten=0, gap=6., egg=.04, droop=None, tint=(1., 1., 1.), keep=(), swell=None):
        """open: (degrees, metres wide) where there is no rim. low: (degrees, metres wide, height left) where it is torn down.
        pond: x, y, radius. eaten: panes gone; Highwater has none, since a hole read as a fault from above and from below. gap: half the notch, in degrees at the rim. droop: f(x, y) -> metres added to z.
        swell: f(degrees) -> metres added to the radius. keep: (x, y, radius) where no pane may go."""
        self.name, self.r, self.notch, self.open, self.low, self.pond, self.gap = name, r, notch, open, low, pond, math.radians(gap)
        self.way = None          # steps on it: degrees they go down towards, half their width
        self.droop, self.tint, self.eaten, self.keep, self.swell = droop, np.array(tint), eaten, keep, swell
        R = self.R = rand("highwater leaf "+name)
        self.wob = [(k, R.uniform(-1, 1)*egg/k**.5, R.uniform(0, math.tau)) for k in (2, 3, 5, 7)]
        self.warp = [(k, R.uniform(-1, 1)*.016/k, R.uniform(0, math.tau)) for k in (1, 2, 3, 5)]
        self.sway = [(k, R.uniform(.5, 1.)*.0075, R.uniform(0, math.tau), R.uniform(3.2, 6.5), R.uniform(0, math.tau)) for k in (2, 3, 5)]
        self.split = [(R.uniform(.34, .46), R.uniform(.66, .76)) for _ in range(MAIN)]

    # ---- where things are
    def angle(self, s, f):
        s, f = np.broadcast_arrays(np.asarray(s, float), np.asarray(f, float))
        w = s+sum(a*(np.sin(k*math.tau*s+p)-math.sin(p)) for k, a, p in self.warp)
        w = w+np.sqrt(np.clip(np.sin(math.pi*s), 0, 1))*sum(a*np.sin(k*math.tau*s+p)*np.sin(m*f+q) for k, a, p, m, q in self.sway)       # ribs and panes swing together as they run out
        d = self.gap*np.clip((f-APEX)/(1-APEX), 0, 1)**.8
        return math.radians(self.notch)+d+(math.tau-2*d)*w

    def radius(self, a):
        q = self.r*(1+sum(m*np.cos(k*a+p) for k, m, p in self.wob))
        return q+(self.swell(np.degrees(a)) if self.swell else 0)

    def xy(self, s, f):
        a = self.angle(s, f)
        q = self.radius(a)*f
        return np.stack([q*np.cos(a), q*np.sin(a)], -1)

    def deck(self, P):
        """The height of the walked side at x, y."""
        x, y = P[..., 0], P[..., 1]
        z = .018*np.sin(x*.9+self.r)*np.sin(y*.8)
        if self.pond:
            px, py, pr = self.pond
            z = z-.17*np.clip((pr*1.12-np.hypot(x-px, (y-py)*1.15))/(.45*pr), 0, 1)
        return z+(self.droop(x, y) if self.droop else 0)

    def height(self, a):
        """The rim's height at an angle, radians."""
        d = np.degrees(a)
        h = np.full(np.shape(d), RIM)
        for at, w, *left in [(*o, 0.) for o in self.open]+list(self.low):
            half = math.degrees(w/2/self.r)
            k = np.clip((half+10.5-np.abs((d-at+180) % 360-180))/9.4, 0, 1)            # it comes down to a way in a long slope, worn by hands
            k = k**.8*(1.2-.2*k)
            h = np.minimum(h, RIM+(left[0]-RIM)*k)
        return h

    # ---- the pieces
    def dry(self, P):
        """0 in the rain's hollow and on its shore, 1 away from it."""
        if not self.pond:
            return np.ones(np.shape(P)[:-1])
        x, y, r = self.pond
        return np.clip((np.hypot(P[..., 0]-x, (P[..., 1]-y)*1.15)/r-1.25)/.35, 0, 1)

    def floor(self, s, f):
        """The walked side as it is modelled: it sinks at every rib and swells between, and lies smooth where rain stands on it, so that the water has a clean shore."""
        xy = self.xy(s, f)
        q = np.abs(((np.asarray(s)*52-.0) % 1)-.5)*2         # 0 on a rib of the rim, 1 between two
        own = .5+.5*np.sin(np.floor(np.asarray(s)*52)*2.4+self.r*9)
        z = (.030+.050*own)*(np.sin(q*math.pi/2)-.45)*np.clip((np.asarray(f)-.50)*3, 0, 1)
        z = z+.030*np.sin(np.asarray(f)*21+own*9)*q*np.clip((np.asarray(f)-.45)*3, 0, 1)
        z = z*np.clip((1-np.asarray(f))/.10, 0, 1)            # level with the rim's foot where it meets it
        return np.concatenate([xy, (self.deck(xy)+z*self.dry(xy))[..., None]], -1)

    def cards(self):
        """Which picture each of the 52 panes wears: the sheet, the quarter of it, whether turned about, how far slid outward."""
        R = rand(f"highwater panes {self.name}")
        out = []
        for _ in range(52+1):
            while True:
                c = (R.randrange(2), R.randrange(4), R.randrange(2))
                if c[:2] not in [q[:2] for q in out[-3:]]:
                    break
            out.append((*c, R.random()))
        return out

    @staticmethod
    def faces(M, mat, P, N, UV, C, on, down=False, cut=None):
        """Cells of a grid as triangles. UV: a corner of each cell its own, [rows, columns, 4, 2]."""
        if cut:                                  # a cell that a hole goes through is cut along the hole's own outline, its picture and its tone where they were
            hit = Leaf.struck(P, cut) & on
            on = on & ~hit
            for i, j in zip(*np.nonzero(hit)):
                k = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
                for t in ((0, 1, 2), (0, 2, 3)):
                    A = [np.array([X[k[a]] for a in t]) for X in (P, N, C)]+[UV[i, j][list(t)]]
                    f = Polygon(A[0][:, :2])
                    f = f.difference(cut) if f.area > 1e-6 else Polygon()
                    for g in getattr(f, "geoms", [f]):
                        if g.geom_type != "Polygon" or g.area < 1e-5:
                            continue
                        rings = [np.array(q.coords)[:-1] for q in (g.exterior, *g.interiors)]
                        q = np.concatenate(rings)
                        T = earcut.triangulate_float64(np.ascontiguousarray(q), np.cumsum([len(x) for x in rings]).astype("uint32")).reshape(-1, 3)
                        a, b, c = A[0][:, :2]
                        w = np.linalg.solve(np.array([b-a, c-a]).T, (q-a).T).T
                        w = np.c_[1-w.sum(1), w]
                        p, n, col, u = [w @ X for X in A]
                        e = np.cross(p[T[:, 1]]-p[T[:, 0]], p[T[:, 2]]-p[T[:, 0]])[:, 2]
                        T[(e < 0) != down] = T[(e < 0) != down][:, ::-1]
                        M.tris(mat, p[T], u[T], np.clip(col[T], 0, 1), n[T])
        i, j = np.nonzero(on)
        if not len(i):
            return
        k = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
        q = np.stack([P[a] for a in k], 1)
        n, c, u = np.stack([N[a] for a in k], 1), np.stack([C[a] for a in k], 1), UV[i, j]
        turn = [0, 3, 2, 1] if down else [0, 1, 2, 3]
        q, n, c, u = q[:, turn], n[:, turn], c[:, turn], u[:, turn]
        t = [0, 1, 2, 0, 2, 3]
        M.tris(mat, q[:, t].reshape(-1, 3, 3), u[:, t].reshape(-1, 3, 2), np.clip(c[:, t].reshape(-1, 3, 3), 0, 1), n[:, t].reshape(-1, 3, 3))

    @staticmethod
    def struck(P, cut):
        """Which cells of a grid a hole goes through."""
        x0, y0, x1, y1 = cut.bounds
        out = np.zeros((P.shape[0]-1, P.shape[1]-1), bool)
        X = np.stack([P[:-1, :-1, :2], P[1:, :-1, :2], P[1:, 1:, :2], P[:-1, 1:, :2]], 2)
        lo, hi = X.min(2), X.max(2)
        for i, j in zip(*np.nonzero((lo[..., 0] < x1) & (hi[..., 0] > x0) & (lo[..., 1] < y1) & (hi[..., 1] > y0))):
            out[i, j] = MultiPoint(X[i, j]).convex_hull.intersects(cut)
        return out

    @staticmethod
    def hem(h):
        """A hole's outline, 22 points."""
        t = np.linspace(0, math.tau, 23)[:-1]
        p, e, w, l, wob = h
        k = 1+sum(a*np.cos(m*t+q) for m, a, q in wob)
        return p+np.outer(np.cos(t)*l*k, e)+np.outer(np.sin(t)*w*k, (-e[1], e[0]))

    def holes(self):
        """What has been eaten out: (middle, the way outward, half across, half along, its uneven outline). Each lies in one pane, between two ribs."""
        out, R = [], self.R
        beams = [self.xy(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(s)), s), np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(f)), f)) for _, s, f in self.tree()]
        for _ in range(3000):
            if len(out) >= self.eaten:
                break
            k, f = R.randrange(4, 48), R.uniform(.60, .84)
            p = self.xy((k+.5)/52, f)
            if any(math.hypot(p[0]-x, p[1]-y) < r+.9 for x, y, r in [*self.keep, *([(self.pond[0], self.pond[1], self.pond[2]*1.3)] if self.pond else [])]):
                continue
            a = math.degrees(math.atan2(p[1], p[0]))
            if any(abs((a-o[0]+180) % 360-180) < 27 for o in self.open) or any(np.linalg.norm(p-h[0]) < 2.4 for h in out):
                continue
            e = unit(self.xy((k+.5)/52, f+.05)-p)
            wide = np.linalg.norm(self.xy((k+1)/52, f)-self.xy(k/52, f))*R.uniform(.30, .40)
            if any(np.linalg.norm(q-p, axis=1).min() < wide*1.45 for q in beams):          # a beam across a hole reads as a bar left hanging there
                continue
            out.append((p, e, wide, wide*R.uniform(1.0, 1.8), [(m, R.uniform(.05, .16), R.uniform(0, 6.28)) for m in (2, 3, 5, 7)]))
        return out

    def bite(self, H, xy):
        """How far a point lies from a hole's middle: 1 on its outline; and the outline's point that way."""
        p, e, w, l, wob = H
        d = xy-p
        u, v = d @ e, d @ np.array([-e[1], e[0]])
        t = np.arctan2(v/w, u/l)
        k = 1+sum(a*np.cos(m*t+q) for m, a, q in wob)
        g = np.hypot(u/l, v/w)/k
        return g

    def tone(self, P, f, g=None):
        """What the sheet leaves to the model: the broad change from green to straw, dead ends brown from the rim in, the pale seat over the stalk, the wet round the rain, the dry edge of a hole."""
        x, y = P[..., 0], P[..., 1]
        old = (.5+.5*np.sin(x*.55+self.notch)*np.sin(y*.47+self.r))[..., None]
        c = self.tint*(.80+.18*old)
        c = c*(1+np.array([.18, .05, -.12])*np.clip((f-.72)/.28, 0, 1)[..., None])
        if self.pond:
            X, Y, r = self.pond
            k = np.clip((r*1.36-np.hypot(x-X, (y-Y)*1.15))/(.34*r), 0, 1)[..., None]          # wet a pace out from the water, and dark where it stands
            c = c*(1-k*np.array([.60, .50, .60]))
        q = .5+.5*np.sin(x*.83+self.notch)*np.cos(y*.71-self.r)+.22*np.sin(x*2.3+y*1.9+self.notch)+.10*np.sin(x*5.1-y*4.3)
        c = c*(1+np.array([.42, .12, -.18])*np.clip((q-.62)/.4, 0, 1)[..., None])
        k = np.clip((q+1.25*np.clip(f-.66, 0, 1)-1.02)/.13, 0, 1)[..., None]
        c = c*(1-k)+c*np.array([1.05, .52, .40])*k
        k = np.clip((.15-f)/.12, 0, 1)[..., None]
        c = c*(1-k)+np.array([1., .92, .72])*.92*k
        if g is not None:
            k = np.clip((1.75-g)/.6, 0, 1)[..., None]
            c = c*(1-k)+c*np.array([.62, .36, .26])*k
        return np.clip(c, 0, 1)

    def mesh(self):
        M = mesh.Mesh()
        F, H, card = np.array(RINGS), self.holes(), self.cards()
        cut = unary_union([Polygon(self.hem(h)) for h in H]) if H else None
        wider = lambda h: self.hem(h)+unit(self.hem(h)-h[0])*.12             # below, a hole is wider: its edge slopes under the leaf, where the sun never stands on it
        below = unary_union([Polygon(wider(h)) for h in H]) if H else None
        for lo, hi, n in ((0, HALF, CLOSE//3), (HALF, len(F)-1, CLOSE)):
            f, s = np.meshgrid(F[lo:hi+1], np.arange(n+1)/n, indexing="ij")
            P = self.floor(s, f)
            if n == CLOSE:                       # its inner edge is the coarser part's own edge, or a crack shows
                for j in (1, 2):
                    P[0, j::3] = P[0, 0:-1:3]+(P[0, 3::3]-P[0, 0:-1:3])*j/3
            U = np.concatenate([P[..., :2], (self.deck(P[..., :2])-THIN)[..., None]], -1)
            if n == CLOSE:
                for j in (1, 2):
                    U[0, j::3] = U[0, 0:-1:3]+(U[0, 3::3]-U[0, 0:-1:3])*j/3
            bite = np.full(f.shape, 9.)
            for h in H:
                g = self.bite(h, P[..., :2])
                bite = np.minimum(bite, g)
            on = np.ones((len(f)-1, n), bool)
            for Q, up in ((P, True), (U, False)):
                du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1)
                N = unit(np.cross(du, dv))
                N = N*np.where(N[..., 2:] < 0, -1, 1)*(1 if up else -1)
                if lo == 0:
                    N[0] = (0, 0, 1 if up else -1)
                if not up:
                    c = np.clip((.70+.30*np.clip(f*1.5, 0, 1))[..., None]*np.where(bite < 1.4, .5, 1.)[..., None]*np.ones(3), 0, 1)
                    v = Q[..., :2]/TILE[UNDER]+self.r*.7
                    uv = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], 2)
                    pair = np.zeros_like(on)      # below, away from what is cut, two rings go together
                    calm = ~self.struck(Q, below) if below else on
                    for i in range(0, len(on)-1, 2):
                        pair[i] = pair[i+1] = calm[i:i+2].all() and not f[i, 0] < APEX < f[i+2, 0]        # whole rounds only: beside a finer cell the edge would gape
                    I = np.arange(0, len(Q)-len(Q) % 2+1, 2)
                    I = I[I < len(Q)]
                    w = v[I]
                    self.faces(M, UNDER, Q[I], N[I], np.stack([w[:-1, :-1], w[1:, :-1], w[1:, 1:], w[:-1, 1:]], 2), c[I], pair[I[:-1]], True)
                    on = on & ~pair
                    self.faces(M, UNDER, Q, N, uv, c, on, True, below)
                    continue
                c = self.tone(Q, f, bite)
                m = 52
                k = np.minimum(((np.arange(n)+.5)/n*m).astype(int), m-1)              # the pane that each column lies in
                a, b = np.arange(n)/n*m-k, np.arange(1, n+1)/n*m-k
                C = np.array([card[q] for q in k])
                turned = C[:, 2] > .5
                a, b = np.where(turned, 1-a, a), np.where(turned, 1-b, b)
                out = self.radius(self.angle(s, f))*f/TILE[LEAF]
                ua, ub = (C[:, 1]+a)/4, (C[:, 1]+b)/4
                g = lambda u, o: np.stack([np.broadcast_to(u, (len(o), n)), o+C[:, 3]], -1)
                uv = np.stack([g(ua, out[:-1, :-1]), g(ua, out[1:, :-1]), g(ub, out[1:, 1:]), g(ub, out[:-1, 1:])], 2)
                for i, mat in enumerate((LEAF, LEAF2)):
                    self.faces(M, mat, Q, N, uv, c, on & (C[:, 0] == i), cut=cut)
        for h in H:                              # the cut edge of what is gone, thin and brown; round it the skin has dried and curled up in a torn lip
            p, xy = h[0], self.hem(h)
            z = self.deck(xy)
            g_ = rand(f"hem {self.name} {p[0]:.2f}")
            away = unit(xy-p)
            w = np.array([g_.uniform(.45, 1.5) for _ in xy])[:, None]
            curl = [np.concatenate([xy+away*o_*(w if o_ > 0 else 1), (self.deck(xy+away*o_)+q_*np.minimum(w[:, 0], 1.2))[:, None]], 1) for o_, q_ in ((.15, .004), (.075, .050), (.0, .075), (-.035, .035), (-.02, -.02))]
            curl = np.array([np.concatenate([r_, r_[:1]]) for r_ in curl])
            t_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(curl[0], axis=0), axis=1))]/3
            M.grid(HORN, curl, np.stack(np.broadcast_arrays(t_[None], HORNS.v("lip", [.05, .3, .55, .75, .95])[:, None]), -1), np.array([[.62, .66, .40], [.66, .56, .38], [.72, .54, .38], [.34, .24, .17], [.18, .11, .08]])[:, None]*np.ones((5, len(t_), 3)), True, flip=np.cross(curl[1, 1]-curl[0, 1], curl[0, 2]-curl[0, 1])[2] > 0)
            A, B = np.concatenate([xy, (z+.004)[:, None]], 1), np.concatenate([wider(h), (self.deck(wider(h))-THIN-.02)[:, None]], 1)
            for a in range(22):
                b = (a+1) % 22
                q, L = [A[a], A[b], B[b], B[a]], np.linalg.norm(A[b]-A[a])/3
                if np.cross(q[1]-q[0], q[2]-q[0])[:2] @ (p-xy[a]) < 0:
                    q = q[::-1]
                M.quad(UNDER, *q, [(a*L, 0.), (a*L+L, 0.), (a*L+L, .04), (a*L, .04)], (.16, .11, .09))          # the matt sheet: the horn's shine takes the sun here, and it reads as a block of pale wood however dark it is
        self.crowns(M)
        self.ribs(M)
        self.rim(M)
        self.litter(M)
        self.solids(M)
        return M

    def litter(self, M):
        """What lies on a leaf that nobody sweeps: dead scraps of leaf, dry and curled, blown up against the rim; and on the rain a skin of small round weed at its shore."""
        R = rand(f"highwater litter {self.name}")
        at = []
        for _ in range(0 if self.way else 60):          # a leaf that leans keeps none: they slide off
            if len(at) == 6:
                break
            a, f = R.uniform(0, math.tau), 1-abs(R.gauss(0, .16))-.07
            p = self.radius(np.array(a))*f*np.array([math.cos(a), math.sin(a)])
            d = math.degrees(a)
            if any(abs((d-o[0]+180) % 360-180) < 17 for o in self.open) or (self.pond and math.hypot(p[0]-self.pond[0], p[1]-self.pond[1]) < self.pond[2]*1.4) or any(self.bite(h, p) < 2 for h in self.holes()):
                continue
            at.append(p)
        skin = np.concatenate([r[0].reshape(-1, 3, 3) for k in (LEAF, LEAF2) for r in M.parts.get(k, ())])
        for p in at:
            l, w, t, roll = R.uniform(.24, .50), R.uniform(.10, .20), R.uniform(0, 6.28), R.uniform(.04, .12)
            e, s = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            q = np.array([[[*(p+e*l*u+s*w*k*v), .010+w*k*abs(v)*roll+.008*max(u, 0)**3] for v in (-1, 0, 1)] for u, k in ((-1, .3), (-.4, 1.), (.45, .85), (1., .08))])
            z = top_of(skin, q[..., :2])
            if not np.isfinite(z).all():
                continue
            q[..., 2] += z                            # it lies on the skin as that is, swelling and all: one edge in the air and it hovers
            o = R.random()
            uv = np.array([[(o+.18*v, o*.7+.20*u) for v in range(3)] for u in range(4)])
            tone = np.array([1.0, .74, .46])*R.uniform(.62, .95)
            for down in (False, True):
                M.grid(LEAF, q-(0, 0, .005 if down else 0), uv, np.clip(tone*(.92 if down else 1.)*np.ones((4, 3, 3)), 0, 1), True, flip=(np.cross(q[1, 1]-q[0, 1], q[0, 2]-q[0, 1])[2] > 0) != down)
        if self.pond:
            x, y, r = self.pond
            z = float(self.deck(np.array([x, y])))*0-.041
            for _ in range(5):                       # rafts of it, each pushed by the wind against the shore
                a = R.uniform(0, 6.28)
                for _ in range(9):
                    b, d = a+R.gauss(0, .16), r*(1.10-abs(R.gauss(0, .13)))
                    u, v, k, t = x+d*math.cos(b), y+d*math.sin(b)/1.15, R.uniform(.035, .10), R.uniform(0, 6)
                    ring = [(u+k*math.cos(t+i*math.tau/6), v+k*math.sin(t+i*math.tau/6), z+.004*R.random()) for i in range(6)]
                    M.poly(LEAF, ring, None, np.array([.80, 1., .55])*R.uniform(.6, 1.))

    def tree(self):
        """The ribs, one tree for both sides of the leaf: (rank, share across, share outward) for each branch, from where it leaves its parent."""
        R = rand(f"highwater ribs {self.name}")
        out = []
        for p in range(MAIN):
            c, (f1, f2) = 8*p+4, self.split[p]
            out.append((0, np.full(6, c)/FINE, np.linspace(.03, f1, 6)))
            for a in (-2, 2):
                k = f1+R.uniform(-.05, .05)
                f = np.linspace(k-.015, f2, 6)
                g = np.clip((f-k)/(f2-k), 0, 1)
                out.append((1, (c+a*(1-(1-g)**2.2))/FINE, f))
                for b in (-1, 1):
                    k = f2+R.uniform(-.06, .04)
                    f = np.linspace(k-.01, 1., 5)
                    g = np.clip((f-k)/(1-k), 0, 1)
                    s = c+a*(1-(1-np.clip((f-f1)/(f2-f1), 0, 1))**2.2)
                    out.append((2, (s+b*(1-(1-g)**2.4))/FINE, f))
        return out

    def ridge(self, M, P, half, high, down, col, row="rib", fine=7, cap=False):
        """A rib on points of the skin: a rounded back that grows out of it on both sides. half: half its width; high: how far it stands off; down: below the leaf."""
        t = unit(np.gradient(P, axis=0))
        side = unit(np.cross(t, (0, 0, 1.)))
        up = np.cross(side, t)*(-1 if down else 1)
        X, Y, shade = {7: ([-1.45, -.92, -.58, 0., .58, .92, 1.45], [-.03, .26, .80, 1., .80, .26, -.03], [.62, .80, 1., 1.06, 1., .80, .62]), 5: ([-1.3, -.66, 0., .66, 1.3], [-.03, .58, 1., .58, -.03], [.66, .90, 1.06, .90, .66]),
                       3: ([-1.1, 0., 1.1], [-.03, 1., -.03], [.7, 1.05, .7])}[fine]
        X, Y, shade = np.array(X), np.array(Y), np.array(shade)
        half, high = np.asarray(half), np.asarray(high)
        Q = P[:, None]+side[:, None]*(half[:, None]*X)[..., None]+up[:, None]*(high[:, None]*Y)[..., None]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3+self.R.random()
        V = HORNS.v(row, np.linspace(.03, .97, fine))
        C = np.clip(np.asarray(col, float)*shade[None, :, None]*np.ones((len(P), fine, 3)), 0, 1)
        if down:                                 # black with rot about a hole, where the sun comes through on to them: clean wood there reads as a pale block
            for h in self.holes():
                C = C*np.interp(self.bite(h, Q[..., :2]), [1.5, 4.5], [.22, 1.])[..., None]
        flip = (np.cross(Q[1, fine//2]-Q[0, fine//2], Q[0, fine//2+1]-Q[0, fine//2]) @ up[0]) > 0
        M.grid(HORN, Q, np.stack(np.broadcast_arrays(L[:, None], V[None]), -1), C, True, flip=flip)
        for e in (0, -1) if cap else ():         # its ends, closed: from below one looks in where it parts
            q, w = Q[e], t[-1] if e else -t[0]
            for i in range(1, fine-1):
                k = [q[0], q[i], q[i+1]]
                if np.cross(k[1]-k[0], k[2]-k[0]) @ w < 0:
                    k = [k[0], k[2], k[1]]
                M.tris(HORN, k, [(L[e], V[0]), (L[e]+.02, V[i]), (L[e]+.02, V[i+1])], C[e, 2]*.8)

    def crowns(self, M):
        """The great ribs from above: rounded backs that leave the stalk's seat, fork as the ones below do, and run to the rim."""
        R = rand(f"highwater crowns {self.name}")
        for rank, s, f in self.tree():
            if rank == 2:
                continue
            f = np.linspace(f[0], f[-1] if rank == 0 else min(.965, f[-1]+.10), 7)
            s = np.interp(f, np.linspace(f[0], f[-1], len(s)), s)
            P = self.floor(s, f)
            P[:, 2] = self.deck(P[:, :2])-.012
            k = .10+.90*self.dry(P)
            wide = np.interp(f, [0, .35, .8, 1.], [.150, .115, .060, .035])*R.uniform(.88, 1.15)
            high = np.interp(f, [0, .10, .35, .8, 1.], [.03, .125, .105, .050, .018])*R.uniform(.85, 1.1)*k*(1+.12*np.sin(f*31+R.random()*6))
            if rank == 1:
                high, wide = high*np.r_[.55, .90, np.ones(4), .3], wide*np.r_[.8, .97, np.ones(4), .5]
            else:
                high[-1] *= .8
            if self.way:                    # under a way that is walked the ribs were pared down, so that its logs lie clear of them
                b, half = math.radians(self.way[0]), self.way[1]
                high = high*np.interp(np.abs(P[:, :2] @ (-math.sin(b), math.cos(b))), [half+.2, half+.9], [.40, 1.])
            self.ridge(M, P, wide, high, False, np.array([1., .97, .92])*R.uniform(.84, 1.)*np.interp(f, [.02, .16], [.72, 1.])[:, None, None], "vein", 5)

    def ribs(self, M):
        """Below: beams that hold the leaf up. Deep at the stalk, swollen where they part, their feet spread into the skin; thin ones tie them across."""
        R = rand(f"highwater beams {self.name}")
        deep = lambda f: np.interp(f, [.03, .3, .6, .9, 1.], [.56, .42, .27, .14, .11])
        wide = lambda f: np.interp(f, [.03, .3, .6, 1.], [.145, .120, .085, .046])
        def path(s, f):
            xy = self.xy(s, f)
            return np.concatenate([xy, (self.deck(xy)-THIN+.02)[..., None]], -1)
        for rank, s, f in self.tree():
            k = R.uniform(.86, 1.12)
            P, w, d = path(s, f), wide(f)*k, deep(f)*k
            swell = 1+.26*np.exp(-((f-f[-1])/.035)**2)*(rank < 2)+.16*np.exp(-((f-f[0])/.04)**2)*(rank > 0)
            d = d*(1-.10*np.sin(np.linspace(0, math.pi, len(f))))*swell
            if rank == 2:       # its end climbs the outside of the rim and dies away there
                up = min(R.uniform(.38, .78), .66*float(self.height(self.angle(s[-1], 1.))))
                o = unit(P[-1]*(1, 1, 0))
                e = P[-1].copy()
                if up > .12:
                    P = np.concatenate([P[:-1], [e-o*.10, e+o*.035+(0, 0, .10), e+o*.075+(0, 0, up*.55), e+o*.10+(0, 0, up)]])
                    w, d, swell = np.r_[w[:-1], w[-1], .040, .030, .010], np.r_[d[:-1], .105, .085, .055, .012], None
            self.ridge(M, P, w*(1 if swell is None else swell), d, True, R.uniform(.80, 1.)*np.array([1., .97, .95]), fine=5 if rank < 2 else 3, cap=True)
        for f0, step, first in ((.27, 8, 4), (.50, 8, 2), (.68, 4, 2), (.85, 8, 3)):       # the ties across: none straight, none at one distance from the stalk
            S = np.arange(first, FINE-first+1, step)
            at = f0+np.array([R.uniform(-.035, .035) for _ in S])
            ties = []
            for i in range(len(S)-1):
                g = np.linspace(0, 1, 3)
                f = at[i]+(at[i+1]-at[i])*g+R.uniform(-.018, .030)*np.sin(g*math.pi)
                P = path((S[i]+(S[i+1]-S[i])*g)/FINE, f)                  # each begins just where the last one ends
                near = (P[:-1, None, :2]+(P[1:]-P[:-1])[:, None, :2]*np.linspace(0, 1, 5)[None, :, None]).reshape(-1, 2)
                gone = any(self.bite(h, p) < 1.5 for h in self.holes() for p in near)        # where the skin has rotted through, its thin ties went with it: one left across a hole stands in the sun, pale
                ties.append((g, f, P, R.uniform(.78, .95), gone))
            for i, (g, f, P, c, gone) in enumerate(ties):
                if gone:
                    continue
                sag = 1-.30*np.sin(g*math.pi)
                if i == 0 or ties[i-1][4]:              # an end that meets no other dies away in the skin, as a vein does
                    sag = sag*(.10, .75, 1.)
                if i == len(ties)-1 or ties[i+1][4]:
                    sag = sag*(1., .75, .10)
                self.ridge(M, P, wide(f)*.52*sag, deep(f)*.56*sag, True, c*np.ones(3), fine=3)

    def outline(self, n=FINE, m=5):
        """The rim's line, once round against the clock from one side of the notch to the other: points, how high."""
        s = np.arange(n+1)/n
        rim = self.xy(s, np.ones(n+1))
        F = np.linspace(1, APEX, m+1)[1:]
        end, start = self.xy(np.ones(m), F), self.xy(np.zeros(m-1), F[:-1][::-1])
        low = np.interp(F, APEX+(1-APEX)*np.array([0, .45, .62, .82, 1.]), [.03, .03, .10, .42, .97])       # it dies away long before the notch stops: a wall that runs in to a point reads as a stray wedge
        return np.concatenate([rim, end, start]), np.concatenate([self.height(self.angle(s, 1.)), RIM*low, RIM*low[:-1][::-1]])

    def rim(self, M):
        """The edge turned up: it grows out of the floor in a curve, stands, and at its lip rolls outward. It is thick at its foot and thin at the lip, higher and lower as it goes
        round, bitten in places, and in a few it has gone soft and folded over to the outside."""
        many, m = CLOSE, 12
        P, h = self.outline(many, m)
        n = len(P)
        g = np.random.default_rng(int(self.r*1000+self.notch) % 2**31)
        out = np.roll(P, -1, 0)-np.roll(P, 1, 0)
        out = unit(np.stack([out[:, 1], -out[:, 0]], -1))
        on = np.arange(n) <= many                                             # on the round, not in the notch
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0)-P, axis=1))]
        l = L[:-1]
        wave = lambda size, p=2: sum(np.sin(l/size*math.tau/k+g.uniform(0, 6.28))*k**.5/p for k in (1., .61, .37))
        full = h > .85
        h = h*(1+.055*wave(5.2)+.030*wave(1.3))+g.uniform(-.022, .022, n)
        ways = [o[0] for o in self.open]
        A = np.degrees(np.arctan2(P[:, 1], P[:, 0]))
        curl = .22+.20*wave(3.4)                                              # how far the lip rolls out, 1 is a half turn
        def places(k, wide, clear):
            got = []
            for _ in range(200):
                i = int(g.integers(12, many-12))
                if len(got) >= k:
                    break
                if full[max(0, i-8):i+9].all() and all(abs((A[i]-w+180) % 360-180) > clear for w in ways) and all(abs(l[i]-l[q]) > 3.4 for q in taken+got):
                    got.append(i)
            taken.extend(got)
            return [(l[i], g.uniform(*wide)) for i in got]
        taken = []
        for c, w in places(3, (.65, 1.25), 16):                               # folded over
            curl = np.maximum(curl, 1.12*np.clip(1.25*(1-((l-c)/w)**2), 0, 1)*on)
        for c, w in places(4, (.10, .24), 11):                                # torn: a narrow gap with one side standing prouder
            k = np.clip(1-np.abs(l-c)/w, 0, 1)
            h = h*(1-(.30+.35*g.random())*k**.7)
            curl = curl+.35*np.clip(1-np.abs(l-c-w)/(w*1.4), 0, 1)
        low = (h < .85) & on
        h = np.where(low & (h > .15), h*(1+.17*wave(.9)+.05*g.uniform(-1, 1, n)), h)      # where it has broken down its edge goes up and down
        curl = np.where(on, np.clip(curl, .02, 1.15), .03)
        h = np.maximum(h, np.where(on, .085, .022))                            # over the swell of the floor, or a slit stands open along the edge
        lean = np.where(on, .07+.10*wave(4.1)+.05*wave(.9), .0)
        thick = np.where(on, 1+.30*wave(2.3), .7)
        room = np.full(n, 9.)         # in the notch the two sides stand close: neither may bulge through the other
        top = many+m
        one, two = np.arange(many, top), np.r_[np.arange(top+1, n), 0]
        for a_, b_ in ((one, two), (two, one)):
            for a in a_:
                room[a] = .40*np.linalg.norm(P[b_]-P[a], axis=1).min()
        room[top] = .02
        # the section, a line walked up from the floor by its slope: outward at first, then up, then over
        K = 8
        t = np.linspace(0, 1, K)
        foot = np.minimum(.30, .30*np.clip(h*2.2, .15, 1))
        u = np.array([0, .10, .24, .42, .60, .76, .89, 1.])
        turn = np.interp(u, [0, .06, .21, .32, 1], [1.42, 1.15, .42, .0, .0])[:, None]+lean[None]*np.interp(u, [.2, .5, 1], [0, 1, 1.4])[:, None]
        turn = turn+curl[None]*math.pi*np.clip((u[:, None]-.46)/.54, 0, 1)**1.5
        step = np.diff(u)[:, None]*(h*1.16+foot*.45)[None]
        mid = (turn[1:]+turn[:-1])/2
        X = np.concatenate([np.zeros((1, n)), np.cumsum(np.sin(mid)*step, 0)])-foot
        Y = np.concatenate([np.zeros((1, n)), np.cumsum(np.cos(mid)*step, 0)])-.035
        X = np.clip(X, -room*.9-foot*on, room)
        X = np.where(on, X, np.clip(X, -.10, room))
        nx, ny = np.cos(turn), -np.sin(turn)                                 # to its outer side
        th = np.interp(u, [0, .2, .5, .85, 1.], [.10, .092, .080, .068, .074])[:, None]*thick[None]*np.where(on, 1, .6)
        th = np.minimum(th, room*.55)
        z0 = self.deck(P)
        at = lambda x, y: np.concatenate([P+out*np.asarray(x)[:, None], (z0+y)[:, None]], -1)
        I = np.array([at(X[k], Y[k]) for k in range(K)])
        O = [at(X[k]+nx[k]*th[k], Y[k]+ny[k]*th[k]) for k in (7, 5, 3)]
        O = np.array([*O, at(np.where(on, .025, .004), -THIN-.010+0*h), at(np.where(on, -.14, -.03), 0*h-THIN-.014)])
        lip = np.array([I[-1], at((X[-1]+nx[-1]*th[-1]*.5)+np.sin(turn[-1])*th[-1]*.55, (Y[-1]+ny[-1]*th[-1]*.5)+np.cos(turn[-1])*th[-1]*.55), O[0]])
        close = lambda Q: np.concatenate([Q, Q[:, :1]], 1)
        I, O, lip = close(I), close(O), close(lip)
        # inside: a sheet of its own, twelve metres before it comes again, and then from another of its rows
        band = L/4.
        row = np.zeros(n, int)
        flip = np.zeros(n, bool)
        G = rand(f"highwater rim {self.name}")
        cell, last = np.floor(band[:-1]).astype(int), -1
        for c in range(cell.max()+1):
            q = G.choice([k for k in range(3) if k != last])
            last = q
            row[cell == c], flip[cell == c] = q, G.random() < .5
        up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(I[:, :-1], axis=0), axis=2).mean(1))]
        up = up/max(up[-1], 1e-6)
        dry = np.array([1.05, .98, .90])
        worn_ = close(np.where(on, 1., np.clip((h-.10)/.45, 0, 1))[None])               # nothing where the notch's edge has sunk to the floor: green as the floor is, or it reads as a plank left lying there
        shade = np.interp(up, [0, .15, .5, 1.], [.70, .84, 1., 1.08])[:, None, None]
        flick = (.92+.10*wave(1.1))[None, :, None]
        c = close(np.clip(self.tint*(1+(dry-1)*up[:, None, None])*(shade*worn_[:, :-1, None]+1.05*(1-worn_[:, :-1, None]))*flick, 0, 1)*np.ones((K, n, 3)))
        NI = self.sides(I)
        for r in range(3):
            for fl in (False, True):
                k = (row == r) & (flip == fl)
                if not k.any():
                    continue
                a, b = band[:-1]-cell, band[1:]-cell
                a, b = (1-a, 1-b) if fl else (a, b)
                run = np.concatenate([np.zeros((1, n+1)), np.cumsum(np.linalg.norm(np.diff(I, axis=0), axis=2), 0)])
                v = (2-r)/3+.004+np.maximum(run+np.maximum(1.27-run[-1:], 0)*(worn_*np.linspace(.0, 1, K)[:, None]**2+.35*(1-worn_)), 0)/np.maximum(run[-1:], 1.27)*.325          # its brown edge is painted at the top of the row, however low the rim
                uv = np.stack([np.stack([np.broadcast_to(a, (K-1, n)), v[:-1, :-1]], -1), np.stack([np.broadcast_to(a, (K-1, n)), v[1:, :-1]], -1), np.stack([np.broadcast_to(b, (K-1, n)), v[1:, 1:]], -1), np.stack([np.broadcast_to(b, (K-1, n)), v[:-1, 1:]], -1)], 2)
                self.faces(M, RIMS, I, NI, uv, c, np.broadcast_to(k, (K-1, n)), False)
        k = np.clip(.5+.55*wave(1.9), 0, 1)[None, :, None]                    # dry and brown here, still green there, black where it rots: one colour all round reads as a strip laid on
        worn = (np.array([.96, .80, .58])*(1-k)+np.array([.46, .56, .26])*k)*(1-.55*np.clip(wave(2.7)-.45, 0, 1))[None, :, None]
        worn = worn*worn_[:, :-1, None]+np.array([.50, .70, .32])*(1-worn_[:, :-1, None])
        a, b, e = HORNS.v("lip", [.1, .45, .8])
        uv = np.stack(np.broadcast_arrays((L/3)[None], np.array([a, b, e])[:, None]), -1)
        q = np.stack([uv[:-1, :-1], uv[1:, :-1], uv[1:, 1:], uv[:-1, 1:]], 2)
        self.faces(M, HORN, lip, self.sides(lip), q, close(np.clip(worn, 0, 1)*np.ones((3, n, 3)))*np.array([.86, 1., .74])[:, None, None], np.ones((2, n), bool), False)
        # outside: a sheet of its own as well, its rows drawn in another order
        run = np.concatenate([np.zeros((1, n+1)), np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=2), 0)])
        c = close(np.interp(np.linspace(0, 1, len(O)), [0, .2, .7, 1.], [1., .97, .84, .66])[:, None, None]*flick*np.ones((len(O), n, 3)))
        NO = self.sides(O)
        for r in range(3):
            for fl in (False, True):
                k = ((row+1+cell//5) % 3 == r) & (flip != fl)
                if not k.any():
                    continue
                a, b = band[:-1]-cell, band[1:]-cell
                a, b = (1-a, 1-b) if fl else (a, b)
                v = (3-r)/3-.004-(run+.12*(1-worn_))/np.maximum(run[-1:]+.12, 1.27)*.325
                uv = np.stack([np.stack([np.broadcast_to(e, (len(O)-1, n)), v[p:len(O)-1+p, q:n+q]], -1) for e, p, q in ((a, 0, 0), (a, 1, 0), (b, 1, 1), (b, 0, 1))], 2)
                self.faces(M, SKIRT, O, NO, uv, np.clip(c, 0, 1), np.broadcast_to(k, (len(O)-1, n)), False)

    @staticmethod
    def sides(Q):
        """Smooth normals of a closed band whose rows go on and whose columns go round against the clock: they look to the left of the way its rows go."""
        dv = np.gradient(Q, axis=0)
        w = np.concatenate([Q[:, -2:-1], Q, Q[:, 1:2]], 1)
        du = w[:, 2:]-w[:, :-2]
        return unit(np.cross(dv, du))

    def steps(self, M, down, half, lo, hi, gap=.62):
        """Treads across a way that climbs the leaf: split logs, the flat side level and up, each let into the skin and held by two pegs. down is where the way goes down, degrees."""
        from lite import craft
        from stock import ROPE, WOOD, pole
        a = math.radians(down)
        d, e = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        R = self.R
        for i, t in enumerate(np.arange(lo, hi, gap)):
            w = half*R.uniform(.88, 1.06)
            off, turn = R.uniform(-.10, .10), R.uniform(-.035, .035)
            P = [d*(t+turn*k)+e*(k*w+off) for k in (-1, 1)]
            P = [p+(0, 0, float(self.deck(p))-.008)+self.level*.03 for p in P]          # thick enough to stand clear of the leaf's ribs
            craft.member(M, P[0], P[1], .25*R.uniform(.9, 1.1), .16, WOOD, f"b{R.randrange(7)}", arris=.018, up=tuple(self.level), col=R.uniform(.74, .98), seed=i+int(t*10), taper=R.uniform(.9, 1.1))
            for k in (-1, 1) if i % 4 == 0 else ():       # pegs on the lower side of every fourth: the side poles hold the rest
                p = d*(t+.155+turn*k*.8)+e*(k*(w-.20)+off)
                p = p+(0, 0, float(self.deck(p)))
                pole(M, p-self.level*.12, p+self.level*.23, .030, R, 5, .8, .9)
        for k in (-1, 1):           # a long pole over the ends of them on each side, tied down: it holds them together, and a foot that slips finds it
            Q = [d*t+e*k*(half-.13+.03*math.sin(t*1.7)) for t in np.linspace(lo-.25, hi-gap*.4, 4)]
            Q = [p+(0, 0, float(self.deck(p)))+self.level*(.158+.012*(j % 2)) for j, p in enumerate(Q)]
            for p, q in zip(Q, Q[1:]):
                f = unit(q-p)
                pole(M, p-f*.16, q+f*.16, .044, R, 6, R.uniform(.78, .95), .88)
            T = np.arange(lo, hi, gap)[1::4]
            for t in T:
                p = d*t+e*k*(half-.13)
                craft.lashing(M, p+(0, 0, float(self.deck(p)))+self.level*.112, d, .10, .19, 2, .012, ROPE, up=tuple(self.level), sides=6)

    def solids(self, M):
        """The deck in convex blocks, the pond's floor lower; the rim as a railing of leaned blocks, open where it is torn away."""
        P, h = self.outline()
        g = Polygon(P[np.r_[0:FINE+1:4, FINE+1:len(P)]]).buffer(0)
        z = lambda x, y: self.deck(np.stack([x, y], -1)) if self.droop else np.zeros(len(x))
        if self.pond:
            from shapely.geometry import Point
            from shapely.affinity import scale
            x, y, r = self.pond
            q = scale(Point(x, y).buffer(r*.86, quad_segs=2), 1, 1/1.15)
            r_ = np.array(q.exterior.coords)[:-1]
            M.hull(np.concatenate([np.column_stack((r_, np.full(len(r_), k))) for k in (-.15, -.4)]))
            g = g-q
        collide.slab(M, g, z, .15, cell=4. if self.droop else None, slack=.97, level=not self.droop)          # people pass under the leaves that lean
        i, n = 0, len(P)
        while i < n:
            j = i+(4 if i < FINE else 1)
            j = min(j, FINE if i < FINE else n)
            k = np.arange(i, j+1) % n
            top = h[k].min()
            if top > .22:
                a, b = P[k[0]], P[k[-1]]
                t = unit(b-a)
                o = np.array([t[1], -t[0]])
                z = self.deck(np.stack([a, b])).min()
                M.hull([(*(p+o*d), z+q) for p in (a, b) for d in (-.02, .14) for q in (-.1, top)])
            i = j


def top_of(T, xy):
    """How high a skin of triangles stands at each point, NaN where there is none."""
    xy = np.asarray(xy, float)
    out = np.full(xy.shape[:-1], np.nan)
    a, u, v = T[:, 0, :2], T[:, 1, :2]-T[:, 0, :2], T[:, 2, :2]-T[:, 0, :2]
    d = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]
    good = np.abs(d) > 1e-9
    for i in np.ndindex(out.shape):
        w = xy[i]-a
        with np.errstate(all="ignore"):
            p, q = (w[:, 0]*v[:, 1]-w[:, 1]*v[:, 0])/d, (u[:, 0]*w[:, 1]-u[:, 1]*w[:, 0])/d
            hit = good & (p >= -1e-6) & (q >= -1e-6) & (p+q <= 1+1e-6)
        if hit.any():
            out[i] = (T[hit, 0, 2]+p[hit]*(T[hit, 1, 2]-T[hit, 0, 2])+q[hit]*(T[hit, 2, 2]-T[hit, 0, 2])).max()
    return out


def carry(M, turn, to):
    """A mesh moved as one stiff body: turn is a 3 by 3 matrix."""
    T, to = np.asarray(turn, float), np.asarray(to, float)
    for rows in M.parts.values():
        for i, (P, UV, C, N) in enumerate(rows):
            rows[i] = (P @ T.T+to, UV, C, N @ T.T)
    if M.boxes:
        raise ValueError("a leaned piece keeps its solids as hulls")
    M.hulls = [h @ T.T+to for h in M.hulls]
    return M


def tilt(towards, degrees):
    """The matrix that lowers the side `towards` (degrees against the clock from east)."""
    a, b = math.radians(towards), math.radians(degrees)
    k = np.array([-math.sin(a), math.cos(a), 0])
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3)+math.sin(b)*K+(1-math.cos(b))*K @ K


def tube(M, path, rad, sides=12, col=None, seed=0, close=False, lid=None):
    """Horn along a path; the skin's row goes twice round."""
    P = np.asarray(path, float)
    T = unit(np.gradient(P, axis=0))
    x = unit(np.cross(T[0], (0, 1., 0)) if abs(T[0][1]) < .9 else np.cross(T[0], (1., 0, 0)))
    X = []
    for t in T:
        x = unit(x-t*(x @ t))
        X.append((x, np.cross(t, x)))
    A = np.linspace(0, math.tau, sides+1)
    Q = np.array([[p+(u*math.cos(a)+w*math.sin(a))*r for a in A] for p, (u, w), r in zip(P, X, rad)])
    if lid is not None:       # its end is cut level with what it carries: (point, normal)
        over = np.clip((Q-lid[0]) @ lid[1], 0, None)
        Q = Q-over[..., None]*lid[1]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3.+seed*.31
    dr = np.gradient(rad)/np.maximum(np.linalg.norm(np.gradient(P, axis=0), axis=1), 1e-6)
    N = np.array([[unit(u*math.cos(a)+w*math.sin(a)-t*d) for a in A] for (u, w), t, d in zip(X, T, dr)])
    col = np.ones((len(P), 3)) if col is None else np.asarray(col)
    half = sides//2
    for i in range(len(P)-1):
        for j in range(sides):
            va, vb = HORNS.v("skin", [(j % half)/half, (j % half+1)/half])
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            M.quad(HORN, *[Q[k] for k in q], [(L[i], va), (L[i], vb), (L[i+1], vb), (L[i+1], va)], np.array([col[k[0]] for k in q]), [N[k] for k in q])
    return Q


def curve(points, n):
    """A smooth line through points."""
    from scipy.interpolate import CubicSpline
    P = np.asarray(points, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, t[-1], n)
    return CubicSpline(t, P, bc_type="natural")(q)


def stem(M, P, rad, R, sides=16, col=None, lid=None, flutes=7, foot=0., crown=0.):
    """A stalk's skin: seven soft flutes that wind round it as it grew, bands swollen by uneven amounts, a foot and a head that part into lobes. foot, crown: how far those lobes stand out."""
    sides += sides % 2                                               # the skin's picture is folded once round it: an odd number would leave one side without a picture of its own
    P = np.asarray(P, float)
    T = unit(np.gradient(P, axis=0))
    x = unit(np.cross(T[0], (0, 1., 0)))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    A = np.linspace(0, math.tau, sides+1)
    wind, p0, low = R.uniform(-.35, .35), R.uniform(0, 6.28), rand(str(R.random()))
    Q = []
    for i, (p, t, r) in enumerate(zip(P, T, rad)):
        x = unit(x-t*(x @ t))
        y = np.cross(t, x)
        a = np.exp(-L[i]/.45)*foot
        b = np.exp(-(L[-1]-L[i])/.30)*crown
        k = 1+(.075+.5*a+.45*b)*np.cos(flutes*A+p0+wind*L[i])+(.03+.3*a)*np.cos(3*A+p0*2)+.012*np.cos(12*A+i)
        Q.append(p+(np.outer(np.cos(A), x)+np.outer(np.sin(A), y))*(r*k)[:, None])
    Q = np.array(Q)
    if lid is not None:
        over = np.clip((Q-lid[0]) @ lid[1], 0, None)
        Q = Q-over[..., None]*lid[1]
    col = np.ones((len(P), 3)) if col is None else np.asarray(col)
    groove = 1-.34*np.clip(-np.cos(flutes*A+p0), 0, 1)
    V = HORNS.v("skin", np.abs(((A/math.tau*2) % 2)-1))
    u = L/3+low.random()
    M.grid(HORN, Q, np.stack(np.broadcast_arrays(u[:, None], V[None]), -1), np.clip(col[:, None]*groove[None, :, None], 0, 1), True)
    return Q


STOOD = 2.55                      # the last level the lake kept for long: shells and dry weed end at it on every stalk, exactly


def shells(M, P, q, R):
    """Mussels in clumps, thick under the old level and none over it, and weed that dried as it hung."""
    from stock import MOSS
    z0 = max(float(P[0, 2])+.75, -.2)
    D = unit(np.gradient(P, axis=0))
    spots = []

    def out(z, a):                                                   # square to the stalk, which leans
        t = unit(np.array([np.interp(z, P[:, 2], D[:, k]) for k in range(3)]))
        o = np.array([math.cos(a), math.sin(a), 0])
        return unit(o-t*(t @ o))
    for i in range(6):
        spots.append((i*2.7+R.uniform(-.5, .5), STOOD-abs(R.gauss(0, .55))-.10))
    for a0, z1 in spots:
        for _ in range(R.randrange(9, 17)):
            z, a = min(z1+R.gauss(0, .105), STOOD-.05), a0+R.gauss(0, .17)
            if z < z0:
                continue
            c = np.array([np.interp(z, P[:, 2], P[:, k]) for k in range(3)])
            r = float(np.interp(z, P[:, 2], q))
            o = out(z, a)
            if c[2]+o[2]*r > STOOD:
                continue
            s = unit(np.cross((0, 0, 1.), o))
            L, t = R.uniform(.05, .12), R.uniform(-1.1, 1.1)
            u, w = np.array([0, 0, 1.])*math.cos(t)+s*math.sin(t), s*math.cos(t)-np.array([0, 0, 1.])*math.sin(t)
            u = unit(u-o*(u @ o))
            b = c+o*(r*1.055)
            g = np.array([.62, .76, .96])*R.uniform(.8, 1.3)
            # a mussel: a beak, a round back that is highest a third of the way along, a broad thin end; pale rings where it grew
            sec = [(1., .10, .05), (.52, .40, .52), (-.12, .54, .44), (-.80, .24, .06)]
            Q = np.array([[b+u*L*a_+w*L*w_*side+o*L*(h_*(1.25 if side == 0 else 0.)-.05) for side in (-1, 0, 1)] for a_, w_, h_ in sec])
            if np.cross(Q[2, 1]-Q[1, 1], Q[1, 2]-Q[1, 1]) @ o > 0:
                Q = Q[:, ::-1]
            v = HORNS.v("lip", [.2, .5, .8])
            M.grid(HORN, Q, np.stack(np.broadcast_arrays(np.linspace(0, .11, 4)[:, None]+z, v[None]), -1), np.clip(g*np.array([.75, 1.05, .9, 1.7])[:, None, None]*np.ones((4, 3, 1)), 0, 1), True)
    for _ in range(6):                                               # dry weed
        a, z, L, wide = R.uniform(0, 6.28), STOOD-R.uniform(.0, .10), R.uniform(.6, 1.5), R.uniform(.35, .65)
        rows = []
        for k in np.linspace(0, 1, 4):
            h = max(z-k*L, z0)
            c = np.array([np.interp(h, P[:, 2], P[:, j]) for j in range(3)])
            r = float(np.interp(h, P[:, 2], q))*1.035+.004                 # close on the skin: further out, its strands stand off the outline as loose hairs
            rows.append([c+r*out(h, a+b*wide/r/2) for b in (-1, 0, 1)])
        cell = R.randrange(8)
        u0, v0 = cell % 4/4+.004, 1-(cell//4)/2-.004
        M.grid(MOSS, np.array(rows), np.stack(np.broadcast_arrays(u0+.242*np.array([0, .5, 1.])[None], v0-.488*np.linspace(0, 1, 4)[:, None]), -1), np.array([.66, .56, .36])*R.uniform(.7, 1.), True)


def stalk(name, points, r=.40, n=30, wet=0., kink=None, lid=None, ground=None):
    """points: from the mud to the under side of the leaf. The last is where the ribs begin. wet: the height the pool has stained. Its roots spread from its foot and go down into the mud."""
    M, R = mesh.Mesh(), rand("highwater stalk "+name)
    P = curve(points, n)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    L = d[-1]
    # rings close together where it spreads, further apart between
    want = np.interp(np.linspace(0, 1, n), [0, .20, .84, 1.], [0, .13, .90, 1.])*L
    P = np.array([np.interp(want, d, P[:, k]) for k in range(3)]).T
    d = want
    band = np.array([R.uniform(-1, 1) for _ in range(n)])
    q = r*(1+.045*band*np.where(np.arange(n) % 2, 1, -1)+.05*np.sin(d*1.9+R.random()*6))
    q = q*(1+1.15*np.exp(-d/.42)+.10*np.exp(-d/1.6))
    q = q*(1+.95*np.exp(-(L-d)/.30)+.08*np.exp(-(L-d)/1.1))
    if kink is not None:       # where it folded it is pinched and has split pale
        k = np.linalg.norm(P-kink, axis=1)
        q = q*(1-.30*np.exp(-(k/.45)**2))
    c = np.array([1., .97, .92])*np.linspace(.92, 1., n)[:, None]*(1+.08*band)[:, None]
    k = np.clip((wet+.5-P[:, 2])/.8, 0, 1)[:, None]
    c = np.clip(c*(1-k*np.array([.45, .38, .48])), 0, 1)
    ring = np.exp(-((P[:, 2]-STOOD)/.10)**2)[:, None]+.6*np.exp(-((P[:, 2]-STOOD+.55)/.08)**2)[:, None]
    c = np.clip(c*np.where(P[:, 2:] < STOOD, .70, 1.)*(1+.55*ring), 0, 1)          # where the lake stood for a year on its way down: paler lines, darker under them
    stem(M, P, q, R, 16, c, None if lid is None else (P[-1], np.asarray(lid, float)), foot=.34, crown=.30)
    g = P[0, 2]+.45 if ground is None else ground                   # the mud's own height at its foot
    a0, m = R.uniform(0, 6.28), R.randrange(8, 11)
    for i in range(m):
        a = a0+math.tau*(i+R.uniform(-.28, .28))/m
        e = np.array([math.cos(a), math.sin(a), 0])
        s_ = np.array([-e[1], e[0], 0])*R.uniform(-.5, .5)
        long = r*R.uniform(5.2, 9.5)
        b = P[0]*(1, 1, 0)
        high = R.uniform(1.7, 3.0)*r+max(-g, 0)                                 # it leaves the stalk's own side, wherever that leans
        o = np.array([np.interp(g+high, P[:n//3, 2], P[:n//3, k]) for k in range(3)])
        way = curve([o+e*r*.55, (o*.7+b*.3+e*r*1.35+s_*.10)*(1, 1, 0)+(0, 0, g+high*.60), b+e*r*2.5+s_*.30+(0, 0, g+high*.24), b+e*long*.60+s_*.9+(0, 0, g+r*.14), b+e*long+s_*2.1+(0, 0, g-.30)], 8)
        w = r*R.uniform(.36, .56)*np.linspace(1., .20, 8)*np.array([.9+.2*R.random() for _ in range(8)])
        stem(M, way, w, R, 7, np.clip(np.array([.72, .66, .58])*np.linspace(1., .62, 8)[:, None], 0, 1), flutes=3)
    shells(M, P, q, R)
    A = np.arange(8)*math.pi/4
    k = [0, *range(4, n-2, 4), n-1]
    for a, b in zip(k, k[1:]):
        M.hull([P[i]+np.array([math.cos(t), math.sin(t), 0])*q[i]*.95 for i in (a, b) for t in A])
    collide.underfoot(M, np.concatenate([r[0] for r in M.parts[HORN]]), below=g+.9, skin=.15, thick=.15, least=.6)          # its roots, where they lie low enough to step on
    return M
