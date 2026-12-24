"""The giant leaf that a person walks on, its stalk, and how both are bent, torn, leaned and broken.

    L = leaf.Leaf("four", r=8.8, notch=200, open=[(75, 3.)], pond=(2, -1, 2.4))      # its own frame: the stalk at 0, the deck at z 0, degrees against the clock from east
    M = L.mesh()                      # top, under side, ribs, rim, solids
    leaf.stalk("four", foot, top)     # a horn stalk at its true length

The ribs are a tree: 13 from the stalk, 26 past two fifths of the way, 52 at the rim. The skin follows the same tree, so the light between
two ribs is one long pane, and a pane can be eaten out.
"""
import math

import numpy as np
from shapely.geometry import Polygon

from stock import HORN, HORNS, LEAF, UNDER, mesh, rand, unit
from lite import collide
from lite.mesh import TILE

MAIN, FINE = 13, 104                                   # ribs at the stalk; columns at the rim
RINGS = (0., .10, .22, .36, .50, .64, .78, .90, 1.)
APEX = .30                                             # how near the stalk the notch comes
THIN = .11                                             # the skin, from its top to its under side
RIM = 1.0


def bell(a, at, half):
    """1 at an angle, 0 half degrees away and beyond; wraps."""
    d = np.abs((np.asarray(a, float)-at+180) % 360-180)
    return np.clip(1-d/half, 0, 1)


class Leaf:
    def __init__(self, name, r, notch, open=(), low=(), pond=None, eaten=2, gap=6., egg=.04, droop=None, tint=(1., 1., 1.), keep=(), swell=None):
        """open: (degrees, metres wide) where there is no rim. low: (degrees, metres wide, height left) where it is torn down.
        pond: x, y, radius. eaten: panes gone. gap: half the notch, in degrees at the rim. droop: f(x, y) -> metres added to z.
        swell: f(degrees) -> metres added to the radius. keep: (x, y, radius) where no pane may go."""
        self.name, self.r, self.notch, self.open, self.low, self.pond, self.gap = name, r, notch, open, low, pond, math.radians(gap)
        self.droop, self.tint, self.eaten, self.keep, self.swell = droop, np.array(tint), eaten, keep, swell
        R = self.R = rand("highwater leaf "+name)
        self.wob = [(k, R.uniform(-1, 1)*egg/k**.5, R.uniform(0, math.tau)) for k in (2, 3, 5, 7)]
        self.warp = [(k, R.uniform(-1, 1)*.016/k, R.uniform(0, math.tau)) for k in (1, 2, 3, 5)]
        self.split = [(R.uniform(.34, .46), R.uniform(.66, .76)) for _ in range(MAIN)]

    # ---- where things are
    def angle(self, s, f):
        s, f = np.broadcast_arrays(np.asarray(s, float), np.asarray(f, float))
        w = s+sum(a*(np.sin(k*math.tau*s+p)-math.sin(p)) for k, a, p in self.warp)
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
            k = np.clip((half+4.5-np.abs((d-at+180) % 360-180))/3.4, 0, 1)
            h = np.minimum(h, RIM+(left[0]-RIM)*k)
        return h

    # ---- the pieces
    def pleat(self, P, f, odd):
        """The skin swells between its ribs towards the rim, and lies smooth where rain stands on it, so that the water has a clean shore."""
        z = np.where(odd, -.02, .035)*np.clip((np.asarray(f)-.64)*5, 0, 1)
        return z*self.dry(P)

    def dry(self, P):
        """0 in the rain's hollow and on its shore, 1 away from it."""
        if not self.pond:
            return 1.
        x, y, r = self.pond
        return np.clip((np.hypot(P[..., 0]-x, (P[..., 1]-y)*1.15)/r-1.25)/.35, 0, 1)

    def slip(self, pane):
        """How far the sheet is slid outward on one pane, metres over its size: no two panes side by side carry the same veins."""
        return (np.asarray(pane)*.618+self.r*.37) % 1.

    def skin(self, M, mat, P, UV, C, gone, flip, slip=None):
        r, c = P.shape[:2]
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = unit(np.cross(dv, du) if not flip else np.cross(du, dv))
        if N[r//2, c//2, 2]*(1 if not flip else -1) < 0:
            N = -N
        if np.allclose(P[0, 0], P[0, -1]):
            N[0] = (0, 0, 1 if not flip else -1)
        for i in range(r-1):
            for j in range(c-1):
                if (i, j) in gone:
                    continue
                q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
                if flip:
                    q = q[::-1]
                M.quad(mat, *[P[k] for k in q], [UV[k]+(0, slip[j] if slip is not None else 0.) for k in q], np.array([C[k] for k in q]), [N[k] for k in q])

    def panes(self):
        """Which panes are eaten out: (ring, column of the 52)."""
        out, R = set(), self.R
        for _ in range(200):
            if len(out) >= self.eaten:
                break
            i, k = R.choice((5, 6, 6)), R.randrange(3, FINE//2-4)
            p = self.xy((2*k+2)/FINE, (RINGS[i]+RINGS[i+1])/2)
            ways = [(o[0], 14) for o in self.open]
            if any(math.hypot(p[0]-x, p[1]-y) < r+.8 for x, y, r in [*self.keep, *([self.pond] if self.pond else [])]):
                continue
            a = math.degrees(math.atan2(p[1], p[0]))
            if any(abs((a-w+180) % 360-180) < g for w, g in ways) or any(abs(k-q[1]) < 6 for q in out):
                continue
            out.add((i, k))
        return out

    def along(self, s, f, step=1):
        """Where a point lies on the sheet of the leaf: across in panes, a rib on each quarter, and outward in metres. Past the forks there are twice as many."""
        return np.stack([(s*(26 if step == 2 else 52)+.5)/4, self.radius(self.angle(s, f))*f/TILE[LEAF]+self.r], -1)

    def crowns(self, M):
        """The great ribs from above: low rounded backs that leave the stalk's seat, fork as the ones below do, and run to the rim."""
        R = self.R

        def back(s, f, w, h):
            P = np.concatenate([self.xy(s, f), np.zeros((len(s), 1))], -1)
            P[:, 2] = self.deck(P)-.018
            h = h*(.15+.85*self.dry(P))
            t = unit(np.gradient(P, axis=0))
            side = unit(np.cross(t, (0, 0, 1.)))
            n = np.cross(side, t)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3+R.random()
            a, b, top = P-side*w[:, None], P+side*w[:, None], P+n*(h+.018)[:, None]
            v0, vm, v1 = HORNS.v("vein", [.04, .5, .96])
            c = R.uniform(.74, .92)*np.array([.66, .90, .42])
            for A, B, va, vb, na, nb in ((a, top, v0, vm, unit(n-side*.9), n), (top, b, vm, v1, n, unit(n+side*.9))):
                for i in range(len(P)-1):
                    M.quad(HORN, A[i], B[i], B[i+1], A[i+1], [(L[i], va), (L[i], vb), (L[i+1], vb), (L[i+1], va)], c, [na[i], nb[i], nb[i+1], na[i+1]])
        for p in range(MAIN):
            c, (f1, f2) = 8*p+4, self.split[p]
            f = np.array([.03, .12, .26, .42, .64, .82, .965])
            back(np.full(7, c)/FINE, f, np.interp(f, [0, .3, 1.], [.13, .10, .035])*R.uniform(.9, 1.15), np.interp(f, [0, .3, 1.], [.085, .070, .022]))
            for a in (-2, 2):
                f = np.array([f1, f1+.10, .74, .955])
                back(np.array([c, c+a*.75, c+a, c+a])/FINE, f, np.interp(f, [.3, 1.], [.075, .028]), np.interp(f, [.3, 1.], [.055, .018])*np.array([.6, 1, 1, 1]))

    def mesh(self):
        M, R = mesh.Mesh(), self.R
        F = np.array(RINGS)
        gone = self.panes()
        g = np.random.default_rng(abs(hash(self.r*1000+self.notch)) % 2**32)
        old = lambda P: np.stack([.5+.5*np.sin(P[..., 0]*.55+self.notch)*np.sin(P[..., 1]*.47+self.r)]*3, -1)        # the broad change of green to straw

        def tone(P, f, rib):
            c = self.tint*(.80+.16*old(P))
            c = c*(1+np.array([.16, .05, -.10])*np.clip((f-.72)/.28, 0, 1)[..., None])       # the edge has dried
            c = c*np.where(rib[..., None], 1.12, .86)
            if self.pond:
                x, y, r = self.pond
                k = np.clip((r*1.15-np.hypot(P[..., 0]-x, P[..., 1]-y))/(.5*r), 0, 1)[..., None]
                c = c*(1-k*np.array([.50, .38, .52]))
            # what the sheet leaves to the model: whole stretches going to straw, dead ends brown from the rim in, the pale seat over the stalk
            q = .5+.5*np.sin(P[..., 0]*.83+self.notch)*np.cos(P[..., 1]*.71-self.r)+.22*np.sin(P[..., 0]*2.3+P[..., 1]*1.9+self.notch)
            c = c*(1+np.array([.42, .12, -.18])*np.clip((q-.62)/.4, 0, 1)[..., None])
            k = np.clip((q+1.25*np.clip(f-.66, 0, 1)-1.02)/.13, 0, 1)[..., None]
            c = c*(1-k)+c*np.array([1.05, .52, .40])*k
            k = np.clip((.17-f)/.12, 0, 1)[..., None]
            c = c*(1-k)+np.array([1., .92, .72])*.92*k
            return np.clip(c, 0, 1)
        # above: 52 columns near the stalk, 104 towards the rim
        for lo, hi, step in ((0, 5, 2), (5, 8, 1)):
            j = np.arange(0, FINE+1, step)
            f, s = np.meshgrid(F[lo:hi+1], j/FINE, indexing="ij")
            xy = self.xy(s, f)
            rib = np.broadcast_to((j % 2 == 1) if step == 1 else (j % 8 == 4), f.shape)
            z = self.deck(xy)+(self.pleat(xy, f, rib) if step == 1 else 0)
            P = np.concatenate([xy, z[..., None]], -1)
            if step == 1:
                P[0, 1::2] = (P[0, 0:-1:2]+P[0, 2::2])/2
            top = {(i-lo, 2*k+1+e) for i, k in gone for e in (0, 1)} if step == 1 else set()
            self.skin(M, LEAF, P, self.along(s, f, step), tone(P, f, rib), top, False, self.slip(np.floor((j[:-1]+step/2)/(2*step)+.5)))
        # below: a column at each of the 52 ribs
        j = np.r_[0, np.arange(1, FINE, 2), FINE]
        f, s = np.meshgrid(F, j/FINE, indexing="ij")
        xy = self.xy(s, f)
        U = np.concatenate([xy, (self.deck(xy)-THIN)[..., None]], -1)
        c = np.clip((.70+.30*np.clip(f*1.5, 0, 1))[..., None]*(1-.22*old(U)), 0, 1)
        self.skin(M, UNDER, U, xy/TILE[UNDER]+self.r*.7, c, {(i, k+1) for i, k in gone}, True)
        for i, k in sorted(gone):       # what is left of an eaten pane round its uneven hole, above and below, and the cut edge
            c = [((2*k+1)/FINE, F[i]), ((2*k+2)/FINE, F[i]), ((2*k+3)/FINE, F[i]), ((2*k+3)/FINE, (F[i]+F[i+1])/2), ((2*k+3)/FINE, F[i+1]), ((2*k+2)/FINE, F[i+1]), ((2*k+1)/FINE, F[i+1]), ((2*k+1)/FINE, (F[i]+F[i+1])/2)]
            def at(a, b, top):       # the very corners the skins round it have, or a crack shows
                p = self.xy(a, b)
                n = round(a*FINE)
                if top and i == 5 and b == F[5] and n % 2:
                    return (at((n-1)/FINE, b, 1)+at((n+1)/FINE, b, 1))/2
                return np.array([*p, float(self.deck(p))+(float(self.pleat(p, b, n % 2 == 1)) if top else 0)])
            O = []
            for top in (1, 0):
                o = [at(a, b, top) for a, b in c]
                o[3], o[7] = (o[2]+o[4])/2, (o[6]+o[0])/2
                if not top:
                    o[1], o[5] = (o[0]+o[2])/2, (o[4]+o[6])/2
                O.append(np.array(o))
            m = O[0].mean(0)
            w = np.array([R.uniform(.40, .86)*(.80 if j % 2 == 0 else 1.) for j in range(8)])[:, None]
            q = m+(O[0]-m)*w
            W = self.along(*np.array(c).T)+(0, float(self.slip(k+1)))
            m0 = W.mean(0)
            shade = tone(O[0], np.array([b for _, b in c]), np.array([1, 0, 1, 1, 1, 0, 1, 1], bool))
            for a in range(8):
                b = (a+1) % 8
                for mat, o, z in ((LEAF, O[0], 0.), (UNDER, O[1], -THIN)):
                    g_ = [p+(0, 0, z) for p in (o[a], o[b], q[b], q[a])]
                    u_ = [p[:2]/TILE[mat]+self.r*.7 for p in g_] if mat == UNDER else [W[a], W[b], m0+(W[b]-m0)*w[b], m0+(W[a]-m0)*w[a]]
                    t = [shade[a], shade[b], shade[b]*.8, shade[a]*.8] if mat == LEAF else [np.ones(3)*.9]*4
                    if (np.cross(g_[1]-g_[0], g_[2]-g_[0])[2] > 0) != (mat == LEAF):
                        g_, u_, t = [[k[0], k[3], k[2], k[1]] for k in (g_, u_, t)]
                    M.quad(mat, *g_, u_, np.clip(np.array(t), 0, 1), [(0, 0, 1. if mat == LEAF else -1.)]*4)
            q = list(q)
            if np.cross(q[2]-q[0], q[4]-q[0])[2] < 0:      # the cut edge looks into the hole
                q = q[::-1]
            for a, b in zip(q, q[1:]+q[:1]):
                d = np.array([0, 0, THIN+.02])
                v = HORNS.v("lip", [.1, .8])
                M.quad(HORN, a, b, b-d, a-d, [(0, v[0]), (.3, v[0]), (.3, v[1]), (0, v[1])], .8)
        self.crowns(M)
        self.ribs(M)
        self.rim(M)
        self.solids(M)
        return M

    def bar(self, M, s, f, wide, deep, sides=3, col=.95, up=None):
        """A rib along points (s, f) under the skin: two sides and a sole, or two sides that meet."""
        P = np.concatenate([self.xy(s, f), np.zeros((len(s), 1))], -1)
        P[:, 2] = self.deck(P)-THIN+.03
        if up is not None:       # its end climbs the outside of the rim
            out = unit(P[-1]*(1, 1, 0))
            e = P[-1].copy()
            P[-1] = e-out*.12
            P = np.concatenate([P, [e+out*(.02+.06*min(up*5, 1))+(0, 0, min(.16, up*.4))], [e+out*(.08+.10*up)+(0, 0, up)]])
            wide, deep = np.r_[wide, .036, .012], np.r_[deep[:-1], .075, .055, .02]
        t = unit(np.gradient(P, axis=0))
        side = unit(np.cross(t, (0, 0, 1.)))
        n = np.cross(side, t)       # up off the rib
        w, d = np.asarray(wide)[:, None], np.asarray(deep)[:, None]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/3.+self.R.random()
        a, b = P-side*w, P+side*w
        k = .55 if sides == 3 else 0.
        c, e = P-side*w*k-n*d, P+side*w*k-n*d
        rows = [(a, c, -side, -side*.8-n*.6, 0., .42), (c, e, -n, -n, .42, .58), (e, b, side*.8-n*.6, side, .58, 1.)]
        for A, B, NA, NB, va, vb in (rows if sides == 3 else (rows[0], rows[2])):
            va, vb = HORNS.v("rib", [va, vb])
            for i in range(len(P)-1):
                q = [A[i], A[i+1], B[i+1], B[i]]
                uv = [(L[i], va), (L[i+1], va), (L[i+1], vb), (L[i], vb)]
                N = [unit(NA[i]), unit(NA[i+1]), unit(NB[i+1]), unit(NB[i])]
                if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) @ np.sum(N, 0) < 0:
                    q, uv, N = q[::-1], uv[::-1], N[::-1]
                M.quad(HORN, *q, uv, col, N)

    def ribs(self, M):
        deep = lambda f: np.interp(f, [.05, .3, .6, 1.], [.46, .34, .21, .10])
        wide = lambda f: np.interp(f, [.05, .3, .6, 1.], [.13, .115, .08, .045])
        R = self.R
        for p in range(MAIN):
            c, (f1, f2) = 8*p+4, self.split[p]
            f = np.array([.05, .2, f1])
            self.bar(M, np.full(3, c)/FINE, f, wide(f), deep(f), col=R.uniform(.85, 1.))
            for a in (-2, 2):
                f = np.array([f1-.02, f1+.12, f2])
                self.bar(M, np.array([c, c+a*.8, c+a])/FINE, f, wide(f)*.9, deep(f)*.96, col=R.uniform(.85, 1.))
                for b in (-1, 1):
                    f = np.array([f2-.01, f2+.13, 1.])
                    self.bar(M, np.array([c+a, c+a+b*.85, c+a+b])/FINE, f, wide(f)*.8, deep(f)*.92, sides=2, up=min(R.uniform(.35, .6), .6*float(self.height(self.angle((c+a+b)/FINE, 1.)))))
        for f0, step, first in ((.30, 8, 4), (.54, 4, 2), (.83, 2, 1)):       # the ribs across
            s = np.arange(first, FINE-first+1, step)
            f = f0+np.array([R.uniform(-.02, .02) for _ in s])
            for i in range(len(s)-1):
                q = np.array([s[i], (s[i]+s[i+1])/2, s[i+1]])/FINE if step > 2 else np.array([s[i], s[i+1]])/FINE
                g = np.array([f[i], (f[i]+f[i+1])/2+.012, f[i+1]]) if step > 2 else f[i:i+2]
                self.bar(M, q, g, wide(g)*.55, deep(g)*.62, sides=2, col=.9)

    def outline(self):
        """The rim's line, once round against the clock from one side of the notch to the other: points, angles, how high."""
        s = np.arange(FINE+1)/FINE
        rim = self.xy(s, np.ones(FINE+1))
        F = np.linspace(1, APEX, 6)[1:]
        end, start = self.xy(np.ones(5), F), self.xy(np.zeros(4), F[:-1][::-1])
        P = np.concatenate([rim, end, start])
        h = np.concatenate([self.height(self.angle(s, 1.)), RIM*np.array([.93, .82, .66, .5, .38]), RIM*np.array([.5, .66, .82, .93])])
        return P, h

    def rim(self, M):
        P, h = self.outline()
        n = len(P)
        t = unit(np.roll(P, -1, 0)-np.roll(P, 1, 0))
        out = np.stack([t[:, 1], -t[:, 0]], -1)
        g = np.random.default_rng(int(self.r*1000+self.notch))
        z0 = self.deck(P)
        nib = np.where((h > .3) & (h < .97), g.uniform(-.10, .10, n), np.convolve(np.tile(g.normal(0, .16, n), 3), [.2, .3, .3, .2], 'same')[n:2*n]+g.uniform(-.05, .03, n))*(h > .08)
        h = np.maximum(h+nib, .03)
        pleat = np.where(np.arange(n) % 2 == 1, .05, -.02)*(np.arange(n) <= FINE)
        flare = np.convolve(np.tile(g.normal(0, .13, n), 3), [.25, .5, .25], 'same')[n:2*n]*(np.arange(n) <= FINE)       # it nods in and out as it goes round
        lean = (.03+pleat+flare)*np.clip(h, 0, 1)+.16*np.clip((.95-h)*(h > .1), 0, .5)       # a torn end hangs outward
        room = np.full(n, 9.)         # in the notch the two sides stand close: neither may bulge through the other
        top = FINE+5                  # the notch's end, where the sides meet
        one, two = np.arange(FINE, top), np.r_[np.arange(top+1, n), 0]
        for A, B in ((one, two), (two, one)):
            for a in A:
                room[a] = .40*np.linalg.norm(P[B]-P[a], axis=1).min()
        room[top] = .02
        at = lambda d, z, k=1.: np.concatenate([P+out*np.reshape(np.minimum(np.broadcast_to(d, n), room*k), (-1, 1)), np.reshape(z0+z, (-1, 1))], -1)
        lip = np.minimum(.035+.015*h, .05)
        inner = [at(-.26*np.clip(h*2, .2, 1), 0*h-.05), at(np.where(np.arange(n) > FINE, -.07, -.03), np.minimum(.16, h*.5), .6), at(lean, h, .6)]
        outer = [at(lean+lip*2, h-.012), at(.10+0*h, np.minimum(.22, h*.4)), at(np.where(np.arange(n) > FINE, .0, -.08), 0*h-THIN-.012)]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0)-P, axis=1))]
        i = np.r_[np.arange(n), 0]

        U = np.r_[(np.arange(FINE+1)/2+.5)/4, (FINE/2+.5)/4+(L[FINE+1:]-L[FINE])/4.1]       # the panes go on up the rim

        def strip(mat, A, B, va, vb, k, ca, cb, NA, NB):
            for a in range(n):
                b = i[a+1]
                q = [A[a], A[b], B[b], B[a]]
                N = [NA[a], NA[b], NB[b], NB[a]]
                x0, x1 = (U[a], U[a+1]) if mat == LEAF else (L[a]/k, L[a+1]/k)
                e = float(self.slip(math.floor((U[a]+U[a+1])*2))) if mat == LEAF else 0.
                uv = [(x0, va[a]+e), (x1, va[b]+e), (x1, vb[b]+e), (x0, vb[a]+e)]
                C = np.array([ca[a], ca[b], cb[b], cb[a]])
                if np.cross(q[1]-q[0], q[2]-q[0]) @ np.sum(N, 0) < 0:
                    q, N, uv, C = q[::-1], N[::-1], uv[::-1], C[::-1]
                M.quad(mat, *q, uv, C, N)
        O = np.concatenate([out, np.zeros((n, 1))], -1)
        Z = np.array([0, 0, 1.])
        rib = np.where(np.arange(n) % 2 == 1, 1.05, .86)[:, None]
        dry = np.array([1.0, .92, .74])
        ci = [np.clip(self.tint*.88*rib, 0, 1), np.clip(self.tint*.92*rib, 0, 1), np.clip(self.tint*dry*1.05*rib, 0, 1)]
        v = lambda z: z/TILE[LEAF]
        o = np.linalg.norm(P, axis=1)/TILE[LEAF]+self.r       # outward from the stalk, as on the floor
        strip(LEAF, inner[0], inner[1], o+v(0*h), o+v(inner[1][:, 2]-z0+.2), TILE[LEAF], ci[0], ci[1], unit(Z-O*.3), unit(Z*.5-O))
        strip(LEAF, inner[1], inner[2], o+v(inner[1][:, 2]-z0+.2), o+v(h+.2), TILE[LEAF], ci[1], ci[2], unit(Z*.5-O), -O)
        a, b = HORNS.v("lip", [.1, .6])
        one = np.ones((n, 3))
        strip(HORN, inner[2], outer[0], 0*h+a, 0*h+b, 3., one*.95, one*.9, unit(Z-O*.4), unit(Z+O*.4))
        strip(UNDER, outer[0], outer[1], v(h), v(outer[1][:, 2]-z0), TILE[UNDER], one*rib*.62, one*rib*.52, O, unit(O-Z*.2))
        strip(UNDER, outer[1], outer[2], v(outer[1][:, 2]-z0), v(0*h-.15), TILE[UNDER], one*rib*.52, one*.5, unit(O-Z*.2), unit(O*.6-Z))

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
            P = [p+(0, 0, float(self.deck(p))-.008) for p in P]
            craft.member(M, P[0], P[1], .25*R.uniform(.9, 1.1), .10, WOOD, f"b{R.randrange(7)}", arris=.018, up=tuple(self.level), col=R.uniform(.74, .98), seed=i+int(t*10), taper=R.uniform(.9, 1.1))
            for k in (-1, 1):       # pegs on the lower side
                p = d*(t+.155+turn*k*.8)+e*(k*(w-.20)+off)
                p = p+(0, 0, float(self.deck(p)))
                pole(M, p-self.level*.12, p+self.level*.17, .030, R, 5, .8, .9)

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
        collide.slab(M, g, z, .28, cell=6. if self.droop else None, slack=.97)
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


def stalk(name, points, r=.40, n=15, crown=True, foot=True, wet=0., solids=True, kink=None, lid=None):
    """points: from the mud to the under side of the leaf. The last is where the ribs begin. wet: the height the pool has stained."""
    M, R = mesh.Mesh(), rand("highwater stalk "+name)
    P = curve(points, n)
    s = np.linspace(0, 1, n)
    q = r*(1+.05*np.sin(s*23+R.random()*6)+.03*np.cos(np.arange(n)*math.pi))
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    d = s*L
    if foot:
        q = q*(1+.75*np.exp(-d/.42))
    if crown:
        q = q*(1+.70*np.exp(-(L-d)/.26))
    if kink is not None:       # where it folded it is pinched and has split pale
        k = np.linalg.norm(P-kink, axis=1)
        q = q*(1-.28*np.exp(-(k/.45)**2))
    c = np.array([1., .97, .92])*np.linspace(.92, 1., n)[:, None]*(1+.07*np.cos(np.arange(n)*math.pi))[:, None]
    k = np.clip((wet+.5-P[:, 2])/.8, 0, 1)[:, None]
    c = np.clip(c*(1-k*np.array([.45, .38, .48])), 0, 1)
    tube(M, P, q, col=c, seed=R.random()*9, lid=None if lid is None else (P[-1], np.asarray(lid, float)))
    if solids:
        A = np.arange(8)*math.pi/4
        k = [0, *range(3, n-1, 3), n-1]
        for a, b in zip(k, k[1:]):
            M.hull([P[i]+np.array([math.cos(t), math.sin(t), 0])*q[i]*.95 for i in (a, b) for t in A])
    return M
