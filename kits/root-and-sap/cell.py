"""Rooms cut from the inside of a trunk or of a fungus, in eighths: flat walls that furniture stands against, a root or a rib at each corner.

    c = Cell(a=3.8, floors=3, door=6, windows={0: [0, 2], 1: [4]}, stair=(7, 3))        a: middle to wall; sides are numbered from east, 45 degrees each
    c.build()      c.M the shell, c.record(...) what room.json says of it
    leaf(w, h)     the round-headed door of the lane, its hinge at the origin, shut across +x

Side 6 is south: the door stands there, in the plane y = -a, and whoever comes in walks north. `flesh=True` is the spore tree's own room.
"""
import math

import numpy as np
from shapely import Polygon

import rootkit as rk
from lite import craft, mesh, strand
from rootkit import FLESH, HEART, HIDE, LIVE, STOREY, STRAND, WOOD, loft, sheet, spline, tube, unit
import decks
import hang

E8 = rk.EIGHTH


class Cell:
    def __init__(s, a=3.8, floors=1, door=6, windows=None, stair=None, seed=1, flesh=False, height=2.95, holes=None, top="beams", tint=1., grown=True):
        s.a, s.floors, s.door, s.win, s.stair, s.flesh, s.H, s.top = a, floors, door, windows or {}, stair, flesh, height, top
        s.grown = grown
        s.deco = mesh.Mesh()          # what hangs on the walls, apart from them, so that a room's check still finds the wall behind it
        s.M, s.g, s.holes = mesh.Mesh(), rk.rng(seed), holes or {}
        s.L = 2*a*math.tan(E8/2)
        s.mat, s.tint = (FLESH if flesh else HEART), np.array([1, .97, .9])*tint if flesh else np.array([1., 1., 1.])*tint
        s.lights, s.sol, s.doors, s.panes = [], [], [], []
        s.ph = s.g.uniform(0, 6.28, 8)

    def dirs(s, k):
        t = k*E8
        return np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])

    def face(s, k, l=0):
        """A side of a storey as a place to hang things on: (u, v), 0 to 1 across and up, gives the point and the way it looks."""
        n, t = s.dirs(k)
        return lambda u, v: (n*(s.a+.02)+t*(u-.5)*s.L+(0, 0, l*STOREY+v*(STOREY-.1)), -n)

    def wall(s, k, l):
        """One side of one storey, with its door or window."""
        M, (n, t) = s.M, s.dirs(k)
        z0, H, L = l*STOREY, (s.H if l == s.floors-1 else STOREY-.06), s.L
        hole = None
        if k == s.door and l == 0:
            hole = (0., 0., 1.30, 2.20, "door")
        elif k in s.win.get(l, ()):
            hole = (s.g.uniform(-.15, .15)*L*.6, 1.12, .78, .98, "window")
        for q in s.holes.get((l, k), ()):
            hole = q
        U, Z = np.linspace(-L/2, L/2, 15), np.linspace(0, H, 10)
        if hole:
            u, z, w, h, kind = hole
            for v in (u-w/2-.03, u+w/2+.03):
                U = np.append(U[(abs(U-v) > .10) | (abs(U) > L/2-1e-6)], v)
            for v in (z, z+h+.10):
                Z = np.append(Z[(abs(Z-v) > .15) | (Z < 1e-6) | (Z > H-1e-6)], v)
        U, Z = np.unique(U.round(5)), np.unique(Z.round(5))
        uu, zz = np.meshgrid(U, Z)
        e = np.clip((L/2-abs(uu))/.35, 0, 1)
        off = (.05*np.sin(uu*2.3+zz*1.7+s.ph[k])+.035*np.sin(uu*4.1-zz*2.9+s.ph[k-1]))*e*(1.6 if s.flesh else 1.)
        off = np.clip(off, -.03, .022)          # as uneven as a hand leaves it, and a shelf or a peg rail still lies flat
        P = n*s.a+t*uu[..., None]+np.array([0, 0, 1.])*(z0+zz-.06*(zz < 1e-6)+.05*(zz > H-1e-6))[..., None]+n*(off+.02)[..., None]
        N = unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
        N = np.where((N @ n)[..., None] > 0, -N, N)
        ax = np.stack([(uu+k*L)/2.4, (z0+zz)/2.4], -1) if not s.flesh else np.stack([(z0+zz)/2., (uu+k*L)/2.], -1)
        fold = .5+.5*np.sin(uu*5.2+.9*np.sin(zz*1.3+s.ph[k])+s.ph[(k+3) % 8])          # the tree's own folds, darker where they go in
        c = np.clip(1.02-.46*np.exp(-zz/.40)-.34*np.exp(-(H-zz)/.55), .25, 1.)*(1-.40*(1-e))*(.70+.34*fold)
        col = np.repeat(c[..., None], 3, -1)*s.tint
        dead = np.zeros((len(Z)-1, len(U)-1), bool)
        if hole:
            um, zm = (U[:-1]+U[1:])/2, (Z[:-1]+Z[1:])/2
            j, i = np.flatnonzero(abs(um-u) < w/2), np.flatnonzero((zm > z) & (zm < z+h+.05))
            dead[np.ix_(i, j)] = True
            i0, i1, j0, j1 = i.min(), i.max()+1, j.min(), j.max()+1
            ring = np.array([P[q, j0] for q in range(i0, i1+1)]+[P[i1, q] for q in range(j0+1, j1+1)]+[P[q, j1] for q in range(i1-1, i0-1, -1)])
        ii = np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2])
        q = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1)[~dead]
        tt = q[:, [0, 2, 1, 0, 3, 2]].reshape(-1, 3)
        X, NN = P.reshape(-1, 3), N.reshape(-1, 3)
        f = np.cross(X[tt[:, 1]]-X[tt[:, 0]], X[tt[:, 2]]-X[tt[:, 0]])
        if (f @ n).sum() > 0:
            tt = tt[:, ::-1]
        M.tris(s.mat, X[tt], ax.reshape(-1, 2)[tt], col.reshape(-1, 3)[tt], NN[tt])
        w0 = L/2+.22
        bars = [(-w0, w0, 0, H)]
        if hole:
            bars = [(-w0, u-w/2, 0, H), (u+w/2, w0, 0, H), (u-w/2, u+w/2, z+h, H)]+([(u-w/2, u+w/2, 0, z)] if z > .05 else [])
        for a0, a1, b0, b1 in bars:
            c = n*(s.a+.20)+t*(a0+a1)/2+(0, 0, z0+(b0+b1)/2)
            s.box(c, (.40, a1-a0, b1-b0), k*E8)
        if not hole:
            return
        F, A = n*(s.a-.015), rk.arch(w, h, 17)
        F = F+t*(u+A[:, :1])+np.array([0, 0, 1.])*(z0+z+A[:, 1:])
        deep = .34 if kind != "window" else .40
        B = F+n*deep
        cen = F.mean(0)
        loft(M, s.mat, ring, F, .8*s.tint, n=25, look=-n)
        loft(M, s.mat, F, B, .62*s.tint, n=25, look=("to", cen+n*deep/2))
        loft(M, s.mat, F[[0, -1]], B[[0, -1]], .7*s.tint, n=3, look=np.array([0, 0, 1.]))
        Q = B if (np.cross(B[4]-B[0], B[-1]-B[0]) @ -n) > 0 else B[::-1]
        if kind == "window":
            M.poly(HIDE, Q, np.stack([(Q-cen) @ t*.8+.5+k*.31, (Q-cen)[:, 2]*.8+l*.4], -1), 1.)
            for x in (-.17*w, .17*w):
                rk.wand(M, [F.mean(0)*(1, 1, 0)+n*(deep-.05)+t*x+(0, 0, z0+z), F.mean(0)*(1, 1, 0)+n*(deep-.05)+t*x+(0, 0, z0+z+h*.93)], .018, row="bark", sides=4, col=.6)
            p = n*(s.a-.25)+t*u+(0, 0, z0+z+h/2)
            s.panes.append(dict(at=p.round(3).tolist(), side=k, level=l, w=w, h=h, sill=z))
        elif kind == "door":
            M.poly(s.mat, Q+n*.02, None, .05)
            s.box(n*(s.a+.55)+t*u+(0, 0, z0+h/2), (.2, w+.2, h), k*E8)
        for q in (-1, 1):          # the roots that frame it
            half = F[:10] if ((F[0]-cen) @ t)*q > 0 else F[::-1][:10]
            r = .075 if kind == "window" else .115
            path = [half[0]+t*q*r*.6-(0, 0, .12)]+[p+t*q*r*.4*(1-i/6)+np.array([0, 0, r*.6*i/5]) for i, p in enumerate(half[1::2])]+[half[-1]-t*q*w*.30+(0, 0, r*.9)-n*.03*(q > 0), half[-1]-t*q*w*.52+(0, 0, r*.2)+n*r]
            tube(M, spline(path, 13), [r*1.2, r, r*.9, r*.5], 6, STRAND if not s.flesh else FLESH, (LIVE*.85) if not s.flesh else s.tint*.9, tip=False)

    def box(s, c, size, yaw):
        s.M.solid(c, size, yaw)
        q, w = math.cos(yaw), math.sin(yaw)
        s.sol.append((np.asarray(c, float).tolist(), list(map(float, size)), np.array([[q, -w, 0], [w, q, 0], [0, 0, 1.]])))

    # ---- floors
    def well(s, l):
        """The hole in floor l that the stair below comes up through."""
        if not s.stair or l == 0:
            return None
        k, n = s.stair
        a0 = (k-.5)*E8
        a1 = a0+n*E8
        b = a0+(a1-a0)*.30
        r = s.a/math.cos(E8/2)+.1
        A = np.linspace(b, a1, 12)
        return Polygon([(r*1.1*math.cos(q), r*1.1*math.sin(q)) for q in A]+[(s.ri*math.cos(q), s.ri*math.sin(q)) for q in A[::-1]])

    @property
    def ri(s):
        return s.a-1.18

    def floor(s, l):
        M, z = s.M, l*STOREY
        P = Polygon(rk.ngon(s.a+.09))
        w = s.well(l)
        P = P.difference(w) if w is not None else P
        for Q in (P.geoms if hasattr(P, "geoms") else [P]):
            if s.flesh:
                q = np.asarray(Q.exterior.coords)[:-1]
                q = q if Q.exterior.is_ccw else q[::-1]
                M.poly(FLESH, np.column_stack([q, np.full(len(q), z)]), q/2., .80*s.tint)
            else:
                decks.deckboards(M, Q, (1, 0) if l % 2 else (0, 1), z)
        if l:          # its underside: boards on round joists
            q = np.asarray(P.exterior.coords)[:-1]
            q = q if P.exterior.is_ccw else q[::-1]
            q = q[::-1]
            v = q[:, 1]/2.
            M.poly("RooWood" if not s.flesh else FLESH, np.column_stack([q, np.full(len(q), z-.075)]), np.column_stack([q[:, 0]/2., .63+.24*(q[:, 1]+s.a)/(2*s.a)]) if not s.flesh else q/2, .42)
            for x in np.arange(-s.a+.55, s.a-.2, .95):
                h = min(s.a, s.a*math.sqrt(2)-abs(x))+.05
                ends = [(x, -h), (x, h)]
                from shapely import LineString
                g = LineString(ends).intersection(P.buffer(-.02))
                for e in (g.geoms if hasattr(g, "geoms") else [g]):
                    if e.length > .6:
                        (x0, y0), (x1, y1) = e.coords[0], e.coords[-1]
                        decks.pole(M, (x0, y0, z-.15), (x1, y1, z-.15), .085, .62, 6)
        # solids: the floor in eighths less the well
        c = np.array([0, 0, z-.20])
        if w is None:
            for k in range(4):
                s.box(c, (2*s.a+.4, s.L, .40), k*E8)
        else:
            k, n = s.stair
            s.box(c, (2*s.ri*.98, 2*s.ri*math.tan(E8/2), .40), 0)
            for j in range(1, 4):
                s.box(c, (2*s.ri*.98, 2*s.ri*math.tan(E8/2), .40), j*E8)
            for j in range(8):
                if (j-k) % 8 >= n:
                    d, t = s.dirs(j)
                    A_ = np.linspace((j-.5)*E8, (j+.5)*E8, 3)          # a wedge, as it is drawn: a box would stand out into the stair's well
                    M.hull(np.array([(q*math.cos(u), q*math.sin(u), v) for u in A_ for q in (s.ri-.03, s.a/math.cos((u-j*E8) if abs(u-j*E8) < .5 else 0)+.05) for v in (z, z-.40)]))
                    n_ = len(M.boxes)
                    s.box(d*(s.ri+s.a)/2+(0, 0, z-.20), (s.a-s.ri+.1, s.L, .40), j*E8)
                    del M.boxes[n_:]          # the furnishing check reads a box; the game gets the wedge
            d, t = s.dirs(k)
            b = -(.5-.30*n)*s.L if False else None
            a0 = (k-.5)*E8
            d, t = np.array([math.cos(a0+.13*n*E8), math.sin(a0+.13*n*E8), 0]), None
            s.box(d*(s.ri+s.a)/2*1.02+(0, 0, z-.20), (s.a-s.ri, .24*n*E8*s.a*.62, .40), a0+.13*n*E8)
            q = np.linspace(a0+.30*n*E8, a0+n*E8, 9)
            R = np.stack([(s.ri-.06)*np.cos(q), (s.ri-.06)*np.sin(q), 0*q+z], 1)
            decks.rail(M, R[:-1], .95, 1.3, seed=l)
            for u, v in zip(R, R[1:-1]):
                m = (u+v)/2
                s.box(m+(0, 0, .5), (np.linalg.norm(v-u), .10, 1.), math.atan2(*(v-u)[[1, 0]]))

    def steps(s, l):
        k, n = s.stair
        a0, a1 = (k-.5)*E8+.05, (k-.5+n)*E8-.10
        m = 16
        M = s.M
        for i in range(m):
            q = a0+(a1-a0)*(i+.5)/m
            z = l*STOREY+STOREY*(i+1)/m
            d, t = np.array([math.cos(q), math.sin(q), 0]), np.array([-math.sin(q), math.cos(q), 0])
            ro = s.a/max(math.cos((q+E8/2) % E8-E8/2), .9)+.02
            wide = (a1-a0)/m*(s.ri+ro)/2
            if s.flesh:
                import fungus
                fungus.shelf(M, d*(ro+.05)+(0, 0, z), q+math.pi, ro-s.ri+.12, wide*1.9, i+l*40, thick=.17, col=.66, top_=rk.FLESH, plain=True)
            else:
                craft.member(M, d*(s.ri+.03)+(0, 0, z-.045), d*(ro+.12)+(0, 0, z-.045), wide*1.20, .09, WOOD, f"board{i % 4}")
                if i % 3 == 1:          # the root that carries it
                    tube(M, spline([d*(ro+.05)+(0, 0, z-.75), d*(ro-.35)+(0, 0, z-.38), d*(s.ri+.10)+(0, 0, z-.12)], 5), [.09, .07, .05], 5, STRAND, LIVE*.75, tip=False)
            s.box(d*(s.ri+ro)/2+(0, 0, z-.12), (ro-s.ri, wide*1.15, .24), q)
        A = np.linspace(a0, a1, 15)
        R = np.stack([(s.ri-.02)*np.cos(A), (s.ri-.02)*np.sin(A), l*STOREY+STOREY*(A-a0)/(a1-a0)+.10], 1)
        for i in range(0, 15, 3):
            decks.pole(M, R[i]-(0, 0, .1), R[i]+(0, 0, .97), .054, .75, 7)
            hang.bound(M, R[i]+(0, 0, .90), (0, 0, 1.), .060, 3, .012, .8, 8)
        rk.wand(M, R+(0, 0, .48), .016, row="rope", sides=5, col=.8)
        tube(M, R+(0, 0, .90), [.056, .050, .058, .048], 7, STRAND, LIVE*.95, tip=False)
        if l == 0:          # the newel: a knotted trunk, polished by hands, that the whole stair leans on
            n_ = R[0]*(1, 1, 0)+np.array([0, 0, l*STOREY])
            z_ = np.linspace(-.1, 1.42, 15)
            tube(M, n_+np.stack([.018*np.sin(z_*6), .015*np.cos(z_*5), z_], 1), [.15, .115, .105, .12, .10, .105, .125, .095, .10, .12, .07], 11, STRAND, LIVE*np.array([.95, .82, .66]), tip=True, round_=.5)
            for h_ in (.48, 1.0):
                hang.bound(M, n_+(0, 0, h_), (0, 0, 1.), .125, 5, .014, .85, 11)
            s.box(n_+(0, 0, .7), (.22, .22, 1.4), 0)
        s.routes = getattr(s, "routes", {})
        s.routes[f"stair {l}"] = [np.round([(s.ri+s.a)/2*math.cos(q), (s.ri+s.a)/2*math.sin(q), l*STOREY+STOREY*(q-a0)/(a1-a0)], 3).tolist() for q in np.linspace(a0, a1, 6)]

    def build(s):
        M = s.M
        for l in range(s.floors):
            for k in range(8):
                s.wall(k, l)
            s.floor(l)
            if s.stair and l < s.floors-1:
                s.steps(l)
        top = (s.floors-1)*STOREY+s.H
        for k in range(8):          # a root left standing in each corner, from the lowest floor to the top
            q = (k+.5)*E8
            r = s.a/math.cos(E8/2)
            z = np.linspace(-.2, top+.1, 4*s.floors+2)
            P = np.stack([(r+.02+.05*np.sin(z*1.3+k))*np.cos(q+.012*np.sin(z*2+k)), (r+.02+.05*np.sin(z*1.3+k))*np.sin(q+.012*np.sin(z*2+k)), z], 1)
            if not s.flesh:
                tube(M, P, [.24, .16, .15, .18], 7, STRAND, LIVE*s.g.uniform(.72, .95), tip=False)
            else:
                tube(M, P, [.20, .11, .11, .17], 6, FLESH, s.tint*.82, tip=False)
        if not s.flesh and s.grown:          # living roots that have found their way in
            import hang
            for l in range(s.floors):
                for k in range(8):
                    if k != s.door or l:
                        hang.creepers(s.deco, s.face(k, l), 1 if k in s.win.get(l, ()) else 3, l*10+k, (.010, .034), LIVE*np.array([1.05, .92, .74])*s.tint, 1., .75)
        # the ceiling
        R = rk.ngon(s.a+.12)
        q = np.array([0, .35, .7, 1.])
        rise = np.array([.75, .62, .34, 0.])*(1. if s.top != "flat" else .1)
        ring = np.vstack([R, R[:1]])
        ring = np.array([ring[int(i)]*(1-i % 1)+ring[min(8, int(i)+1)]*(i % 1) for i in np.linspace(0, 8, 25)])
        X = np.stack([np.column_stack([ring*v, np.full(25, top+u)]) for v, u in zip(q, rise)])
        X[1:3, :, 2] += .05*np.sin(ring[:, 0]*2.1)*np.sin(ring[:, 1]*2.4)
        sheet(M, s.mat, X, X[..., :2]/2.2, np.broadcast_to((0, 0, -1.), X.shape), np.array([.34, .40, .48, .55])[:, None]*s.tint)
        if not s.flesh:
            for k in range(8):
                q = (k+.5)*E8
                r = s.a/math.cos(E8/2)
                P = [(r*c*math.cos(q+w), r*c*math.sin(q+w), top+v) for c, v, w in ((1.02, -.25, 0), (.90, .0, 0), (.62, .26, .06), (.30, .52, .10), (.02, .62, .0))]
                tube(M, spline(P, 9), [.17, .13, .10, .08], 6, STRAND, LIVE*s.g.uniform(.6, .85), tip=False)
        s.box((0, 0, top+.95), (2*s.a, 2*s.a, .3), 0)
        return s


def leaf(w=1.26, h=2.16, seed=1, knob=True):
    """The lane's door: three split boards cut round at the head, two withy bands, a root for a pull. Its hinge line is the z axis; it lies along +x, its outer face to -y."""
    M = mesh.Mesh()
    strand.leaf(M, w, h, WOOD, seed=seed)
    d = .032
    for z in (.42, 1.45):
        for y in (-1, 1):
            tube(M, [(.02, y*(d+.012), z), (w*.5, y*(d+.022), z+.02), (w-.03, y*(d+.012), z)], [.036, .030, .036], 5, "RooWood" if False else STRAND, LIVE*.7, tip=True)
    for y in (-1, 1):
        tube(M, spline([(w-.20, y*d, .92), (w-.17, y*(d+.09), 1.02), (w-.17, y*(d+.09), 1.16), (w-.20, y*d, 1.26)], 7), [.022, .020, .022], 5, STRAND, LIVE*1.1, tip=False)
    return M
