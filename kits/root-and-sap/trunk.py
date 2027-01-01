"""A trunk as thick as a house: standing, broken or fallen, of bark, dead wood or fungus. One operator for the whole lane.

    t = Trunk(r=3.4, h=16, seed=4, flare=.9, top="broken", clear=(0.,))       clear: angles kept free of buttresses, for a door
    door = t.door(0., z=.1)          cut, framed in grown root, with its recess; gives the place of the leaf
    t.window(1.2, z=4.1)             a round-headed light of scraped hide in the bark
    t.shelf_roots(M)                 roots that run out of the foot into the ground
    M = t.build()                    the mesh with its solids; t.point(a, z, out) is any place on its face

Angles are from the trunk's own +x. The leaf, the deck and the stair all ask `point`, so nothing stands off the bark.
"""
import math

import numpy as np

import grown
import rootkit as rk
from rootkit import AMBER, HEART, HIDE, STRAND, loft, mesh, sheet, spline, tube, unit


class Trunk:
    def __init__(s, r=3.4, h=16., seed=1, flare=.8, foot=2.2, lobes=8, taper=.20, flute=.17, lean=(0., 0.), curve=0., top="broken", jag=2., clear=(), mat=rk.BARK, tint=(1., 1., 1.), around=None, twist=.05, inner=HEART, ridge=1.):
        g = s.g = rk.rng(seed)
        s.r, s.h, s.flare, s.foot, s.taper, s.flute, s.lean, s.curve, s.top, s.jag, s.mat, s.twist, s.inner = r, h, flare, foot, taper, flute, np.array(lean, float), curve, top, jag, mat, twist, inner
        s.tint = np.array(tint, float)
        s.L = (np.arange(lobes)+g.uniform(-.28, .28, lobes))*2*math.pi/lobes+g.uniform(0, 6.28)
        s.amp, s.wide = g.uniform(.55, 1.25, lobes), g.uniform(.42, .66, lobes)*math.pi/lobes*1.5
        s.clear, s.ph = tuple(clear), g.uniform(0, 6.28, 6)
        s.ridge = ridge
        s.around = around or int(np.clip(round(2*math.pi*r/.40), 32, 72))
        s.cuts, s.M, s.jobs = [], mesh.Mesh(), []
        s.near = s.around > 24          # seen from beside it: its bark is modelled; the trees of the background have it painted alone
        h_ = np.random.default_rng([abs(int(seed)), 7])
        s.burls = [(h_.uniform(-math.pi, math.pi), h_.uniform(.06, .8)*h, h_.uniform(.16, .34)*min(r, 2.6), h_.uniform(.05, .13)*min(r, 2.6)) for _ in range(9 if s.near else 0)]          # knots it closed over its lost boughs

    def lobe(s, a):
        a = np.asarray(a, float)
        d = (a[..., None]-s.L+math.pi) % (2*math.pi)-math.pi
        return (s.amp*np.exp(-(d/s.wide)**2)).sum(-1)

    def free(s, a):
        k = np.ones(np.shape(a))
        for c in s.clear:
            k = k*(1-np.exp(-(((a-c+math.pi) % (2*math.pi)-math.pi)*s.r/1.15)**4))
        return k

    def rad(s, a, z):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        zz = np.clip(z, -2, None)
        b = s.lobe(a-s.twist*zz)
        low = np.exp(-np.clip(zz+.4, 0, None)/s.foot)
        k = s.free(a)+(1-s.free(a))*np.clip((z-3.2)/2.5, 0, 1)
        base = s.r*(1-s.taper*np.clip(z/s.h, 0, 1.15))
        fine = .5*np.sin(13*a+2.1*np.sin(z*.35+s.ph[0])+s.ph[1])+.5*np.sin(21*a+1.6*np.sin(z*.5+s.ph[2])+s.ph[3])
        swell = .05*np.sin(z*.7+s.ph[4]+2*np.sin(a+s.ph[5]))
        knot = 0.
        for a_, z_, w_, h_ in s.burls:
            d = np.hypot(((a-a_+math.pi) % (2*math.pi)-math.pi)*s.r/w_, (z-z_)/(w_*1.5))
            knot = knot+h_*(np.exp(-d*d)-.55*np.exp(-(d*2.6)**2))          # a ring of bark round a healed hollow
        return base*(1+swell*.5)+s.r*s.flute*s.ridge*(b-.6)*k+s.flare*b*low*k+(.030*s.r*fine+(.060 if s.near else .034)*getattr(s, 'deep', 1.)*min(s.r, 2.4)*s.furrow(a, zz)+knot)*s.ridge*(.35+.65*k)

    def furrow(s, a, z):
        """The deep cracks of old bark: ridges that run up the trunk, part and join. -1 in a crack, up to .5 on a ridge."""
        n = max(9, round(s.around/3.2))
        w = np.sin(n*a+1.7*np.sin(z*.9+s.ph[1]+3*np.sin(a+s.ph[2]))+s.ph[0])
        return .5-1.5*np.clip(.62-np.abs(w), 0, .62)/.62*(.6+.4*np.sin(z*1.7+4*a+s.ph[4]))

    def axis(s, z):
        t = np.asarray(z, float)/s.h
        return np.stack([s.lean[0]*t+s.curve*np.sin(t*math.pi)*.5, s.lean[1]*t, np.asarray(z, float)], -1)

    def point(s, a, z, out=0.):
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        r = s.rad(a, z)+out
        return s.axis(z)+np.stack([np.cos(a)*r, np.sin(a)*r, 0*r], -1)

    def rim(s, a):
        """How high the broken edge stands at each angle."""
        if s.top != "broken":
            return np.full(np.shape(a), s.h)
        a = np.asarray(a, float)
        j = .75*np.sin(a+s.ph[0])+.40*np.sin(3*a+s.ph[1])+.55*np.abs(np.sin(4.5*a+s.ph[2]))**1.6+.30*np.sin(11*a+s.ph[3])+.22*np.sin(17*a+s.ph[4])
        return s.h+s.jag*(j-.4)

    # ---- cuts
    def cut(s, a, z, w, h):
        """A round-headed cut w wide and h high at the angle a: its row, whose edges the bark's own grid then follows."""
        r = float(s.rad(a, z+h/2))
        s.cuts.append((a, w/2/r+.02, z, z+h+.12))
        return r

    def arch(s, a, z, w, h, out=0., n=15):
        """The edge of the cut on the bark, `out` metres off it: a flat arch, as a frame is made, set where the bark is at its middle."""
        q = rk.arch(w, h, n)
        c, t = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        p = s.point(a, z+h*.45, out)
        return p+t*q[:, :1]+np.array([0, 0, 1.])*(q[:, 1:]+z-p[2]), c, t

    def door(s, a, z=0., w=1.34, h=2.30, deep=.42, frame=.15, leaf=True):
        """A doorway: arched, set back, framed by two roots that were led over it. Returns (at, turn, w, h): the foot of the leaf and the way it faces (radians, its face to +y)."""
        s.cut(a, z, w+.10, h+.05)
        s.jobs.append(("door", a, z, w, h, deep, frame))
        p = s.point(a, z+h*.45, -deep+.05)
        return dict(at=(float(p[0]), float(p[1]), float(z)), turn=a-math.pi/2, w=w, h=h, angle=a)

    def window(s, a, z, w=.72, h=.95, deep=.26, frame=.11):
        s.cut(a, z, w+.04, h+.02)
        s.jobs.append(("window", a, z, w, h, deep, frame))
        p = s.point(a, z+h/2, .15)
        return dict(at=p.tolist(), angle=a)

    def gap(s, a, z=0., w=1.5, h=2.3, deep=1.1, frame=.2):
        """A way in with no leaf: a split between two roots, dark behind."""
        s.cut(a, z, w+.10, h+.05)
        s.jobs.append(("gap", a, z, w, h, deep, frame))
        p = s.point(a, z+h*.45, -.2)
        return dict(at=(float(p[0]), float(p[1]), float(z)), turn=a-math.pi/2, w=w, h=h, angle=a)

    # ---- making
    def lines(s):
        A = np.linspace(-math.pi, math.pi, s.around+1)
        zs = [-1.2, -.4, 0, .5, 1.1, 1.9, 2.9]
        z = 2.9
        while z < s.h-1.:
            z += min(1.7, .9+z*.05) if not s.near else min(.85, .48+z*.02)
            zs.append(z)
        Z = np.array([v for v in zs if v < s.h-.7]+[s.h])
        for i, (a, da, z0, z1) in enumerate(s.cuts):
            a = (a+math.pi) % (2*math.pi)-math.pi
            for v in (a-da, a+da):
                v = (v+math.pi) % (2*math.pi)-math.pi
                A = np.append(A[(abs(A-v) > .045) | (abs(abs(A)-math.pi) < 1e-9)], v)
            for v in (z0, z1):
                keep = (abs(Z-v) > .22) | np.isin(Z, [q for c in s.cuts[:i] for q in c[2:]])
                Z = np.append(Z[keep], v)
        A, Z = np.unique(A.round(6)), np.unique(Z.round(6))
        return A, Z

    def build(s, solid=True, cap=True):
        M, (A, Z) = s.M, s.lines()
        rep = max(1, round(2*math.pi*s.r/mesh.TILE[s.mat]))
        top = s.rim(A)
        V = np.clip((Z-.72*s.h)/(.28*s.h), 0, 1)
        ZZ = Z[:, None]+V[:, None]*(top-s.h)[None]
        AA = np.broadcast_to(A, ZZ.shape)
        P, e = s.point(AA, ZZ), .06
        N = unit(np.cross(s.point(AA+e, ZZ)-s.point(AA-e, ZZ), s.point(AA, ZZ+.15)-s.point(AA, ZZ-.15)))
        UV = np.stack([ZZ/mesh.TILE[s.mat], AA/(2*math.pi)*rep], -1)
        b = s.lobe(AA-s.twist*ZZ)
        k = np.clip(.62+.42*b, .5, 1.12)*(1-.30*np.exp(-np.clip(ZZ, 0, None)/.9))
        k = k*(1-.42*np.clip(-s.furrow(AA, ZZ), 0, 1))
        col = np.repeat(k[..., None], 3, -1)*s.tint
        green = np.clip(np.exp(-np.clip(ZZ, 0, None)/2.6)*(.65+.35*np.sin(AA*2+s.ph[0]))-.12, 0, .8)[..., None]
        col = col*(1-green)+col*np.array([.70, .95, .48])*green
        dead = np.zeros((len(Z)-1, len(A)-1), bool)
        rings = []
        for a, da, z0, z1 in s.cuts:
            a = (a+math.pi) % (2*math.pi)-math.pi
            mid, zm = (A[:-1]+A[1:])/2, (Z[:-1]+Z[1:])/2
            j = np.flatnonzero(abs((mid-a+math.pi) % (2*math.pi)-math.pi) < da)
            i = np.flatnonzero((zm > z0) & (zm < z1))
            if len(j) and j.max()-j.min() >= len(j):
                raise ValueError("a cut lies over the back seam (angle pi): turn the trunk")
            dead[np.ix_(i, j)] = True
            i0, i1, j0, j1 = i.min(), i.max()+1, j.min(), j.max()+1
            rings.append(np.array([P[q, j1] for q in range(i0, i1+1)]+[P[i1, q] for q in range(j1-1, j0-1, -1)]+[P[q, j0] for q in range(i1-1, i0-1, -1)]))
        ii = np.arange(len(Z)*len(A)).reshape(len(Z), len(A))
        q = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1)[~dead]
        t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
        M.tris(s.mat, P.reshape(-1, 3)[t], UV.reshape(-1, 2)[t], col.reshape(-1, 3)[t].clip(0, 1), N.reshape(-1, 3)[t])
        for job, ring in zip(s.jobs, rings):
            s.fit(job, ring)
        if s.top == "broken" and cap:
            s.torn(A, top)
        elif s.top == "bough":          # drawn in to a blunt leader that the last boughs hide
            P1 = s.point(A, top)
            c = s.axis(s.h)
            Q1, Q2 = c+(P1-c)*.66+(0, 0, .35*s.r), c+(P1-c)*.16+(0, 0, .55*s.r)
            for X, Y in ((P1, Q1), (Q1, Q2)):
                loft(M, s.mat, X, Y, .85*s.tint, n=len(A), look=("to", c-(0, 0, 4.*s.r)))
                P9, U9, C9, N9 = M.parts[s.mat][-1]
                f = np.cross(P9[:, 1]-P9[:, 0], P9[:, 2]-P9[:, 0])
                o = (f*(P9.mean(1)-c)).sum(1) < 0
                P9[o], U9[o], N9 = P9[o][:, ::-1], U9[o][:, ::-1], np.repeat(unit(P9.mean(1)-c)[:, None], 3, 1)
                M.parts[s.mat][-1] = (P9, U9, C9, N9)
        elif s.top == "flat" and cap:
            R = s.point(A[:-1], s.h)
            M.poly(s.inner, R[:, :], col=.8)
        if solid:
            s.solids()
        return M

    def fit(s, job, ring):
        M = s.M
        kind, a, z, w, h, deep, fr = job
        F, c, t = s.arch(a, z, w, h, .03, 17)
        ring = ring[::-1] if (ring[0]-ring[-1]) @ t > 0 else ring
        ring = np.concatenate([ring, ])
        n = 25
        cen = F.mean(0)
        G, H = rk.spread(ring, n), rk.spread(F, n)          # bark drawn in to the frame, its grain running on
        rep = max(1, round(2*math.pi*s.r/mesh.TILE[s.mat]))
        ang = lambda X: a+(np.arctan2(X[:, 1]-s.axis(z)[1], X[:, 0]-s.axis(z)[0])-a+math.pi) % (2*math.pi)-math.pi
        loft(M, s.mat, ring, F, np.array([.80*s.tint, .55*s.tint]), n=n, look=c, uv=np.stack([np.column_stack([X[:, 2]/mesh.TILE[s.mat], ang(X)/(2*math.pi)*rep]) for X in (G, H)]))
        B = F-c*deep
        loft(M, s.inner, F, B, .62, n=n, look=("to", cen-c*deep/2))
        loft(M, s.inner, F[[0, -1]]+[0, 0, .0], B[[0, -1]], .5, n=3, look=(0, 0, 1))          # the sill
        flat = lambda Q, mat, col, u0=0.: M.poly(mat, Q[::-1] if np.cross(Q[1]-Q[0], Q[2]-Q[1]) @ c > 0 and False else Q, None, col)
        if kind == "window":
            q = rk.arch(w, h, 17)
            Q = B if (np.cross(B[4]-B[0], B[-1]-B[0]) @ c) > 0 else B[::-1]
            uv = np.stack([(Q-cen) @ t*.8+.5+z*.37, (Q-cen)[:, 2]*.8+a], -1)
            M.poly(HIDE, Q, uv, 1.)
            for x in (-.17*w, .17*w):          # bent withies before the hide
                top = np.interp(abs(x), q[8:, 0], q[8:, 1])
                p0 = cen+(0, 0, -cen[2])+t*x-c*(deep-.05)
                rk.wand(M, [p0+(0, 0, z), p0+(0, 0, z+top*.5)+c*.02, p0+(0, 0, z+top)], [.022, .018], row="bark", sides=4, col=.6)
            p0 = cen-c*(deep-.06)
            rk.wand(M, [p0-t*w*.48, p0+c*.02, p0+t*w*.48], [.020, .020], row="bark", sides=4, col=.6)
        elif kind == "gap":
            Q = B if (np.cross(B[4]-B[0], B[-1]-B[0]) @ c) > 0 else B[::-1]
            M.poly(s.mat, Q, None, .045)
        elif kind == "door":
            Q = B if (np.cross(B[4]-B[0], B[-1]-B[0]) @ c) > 0 else B[::-1]
            M.poly(s.inner, Q-c*.10, None, .06)          # the dark behind the leaf
            loft(M, s.inner, B, B-c*.10, .3, n=n, look=("to", cen-c*deep))
        # two roots, or two withies, led up either side and over
        g = s.g
        for k in (-1, 1):
            half = F[:10] if ((F[0]-cen) @ t)*k > 0 else F[::-1][:10]
            over = half[-1]-t*k*(.32*w)+(0, 0, fr*.9)
            path = [half[0]+t*k*fr*1.1+c*fr*.5-(0, 0, .35 if kind != "window" else .10)]+[p+t*k*fr*.62*(1-i/10)+np.array([0, 0, fr*.62*i/10])+c*(.02+.03*math.sin(i*1.7+k)) for i, p in enumerate(half[1::2])]+[over+c*(.05+.05*(k > 0)), over-t*k*w*.42-(0, 0, fr*.2 if kind != "window" else .02)-c*.02, over-t*k*w*.62-(0, 0, .02 if kind == "window" else fr*3.)-c*fr*.9]
            path[-1] = path[-1]-c*.30          # its end goes into the bark
            tube(M, spline(path, 15 if kind != "window" else 10), [fr*1.35, fr*1.02, fr*.95, fr*.8, fr*.45], 7, STRAND, s.tint*(.78+.12*g.random()), tip=False)

    def torn(s, A, top):
        """The broken head: splinters of the wall standing round a dark hollow."""
        M = s.M
        n = len(A)
        O = s.point(A, top)
        thick = .10*s.r+.10
        g = s.g
        I = s.point(A, top-.12*g.random(n)-.05, -thick)
        I[-1] = I[0]
        for i in range(34 if s.near else 8):          # long splinters that stood when the rest tore away
            a = g.uniform(-3.1, 3.1)
            p, l = s.point(a, float(s.rim(np.array([a]))[0])-.25, -thick*g.uniform(.1, .9)), s.jag*g.uniform(.25, .75)
            tube(M, [p-(0, 0, .3), p+(0, 0, l*.5)+np.append(g.normal(0, .04, 2), 0), p+(0, 0, l)+np.append(g.normal(0, .09, 2), 0)], [.085, .055, .006], 4, s.inner, s.tint*g.uniform(.55, 1.), tip=True)
        D = s.point(A, np.full(n, s.h-1.5*s.jag-.6), -thick*1.7)
        loft(M, s.inner, O, I, .80, n=n, look=(0, 0, 1), uv=None)
        loft(M, s.inner, I, D, np.array([[.62]*3, [.22]*3]), n=n, look=("to", s.axis(s.h-2)))
        M.poly(s.inner, D[:-1], col=.16)

    def solids(s):
        """Eighths, in lengths: a cut's own ground stays open."""
        M, m = s.M, 12
        zs = [-1., 0, .8, 2.4, 5.]+list(np.arange(9, s.h+3, 5.))
        zs = [z for z in zs if z < s.h-1]+[s.h]
        for i in range(m):
            a = np.linspace(i, i+1, 3)*2*math.pi/m-math.pi
            for z0, z1 in zip(zs, zs[1:]):
                if any(k in ("door", "gap") and abs((a.mean()-c+math.pi) % (2*math.pi)-math.pi) < math.pi/m+w/2/s.r and z0 < z+h and z1 > z for k, c, z, w, h, *_ in s.jobs):
                    continue
                if z1 <= s.h:
                    M.hull(np.concatenate([s.point(a, z0, .0), s.point(a, z1, .0), s.point(a, z0, -min(1.2, s.r*.5)), s.point(a, z1, -min(1.2, s.r*.5))]))
        for k, c, z, w, h, *_ in s.jobs:          # a doorway's own sides and back
            if k in ("door", "gap"):
                C, T = np.array([math.cos(c), math.sin(c), 0]), np.array([-math.sin(c), math.cos(c), 0])
                p = s.point(c, z+1.)*np.array([1, 1, 0])
                for x0, x1 in ((-w/2-.9, -w/2), (w/2, w/2+.9)):
                    M.hull(np.array([p+T*x+C*y+(0, 0, zz) for x in (x0, x1) for y in (.05, -1.) for zz in (z, z+h)]))
                M.hull(np.array([p+T*x+C*y+(0, 0, zz) for x in (-w/2, w/2) for y in (-.75, -1.2) for zz in (z, z+h)]))

    def roots(s, reach=1.6, r=.30, dip=.9, more=1, keep=None, sides=7, ground=None, water=None):
        """Roots that leave each buttress, run over the ground and go into it. ground(x, y) is its height."""
        M, g = s.M, s.g
        ground = ground or (lambda x, y: 0.)
        for i, a in enumerate(s.L):
            if float(s.free(np.array(a))) < .55:
                continue
            for k in range(more):
                b = a+g.uniform(-.12, .12)+(k-.5*(more-1))*.30
                L = s.r*reach*g.uniform(.7, 1.3)
                R0 = r*s.amp[i]*g.uniform(.85, 1.25)
                p0 = s.point(b, 1.5*s.foot*.55*s.amp[i], -R0*.55)
                P, w = [p0, s.point(b, .62*s.foot*.6*s.amp[i], -R0*.25)], g.uniform(-1, 1)
                for q in (.12, .3, .5, .72, 1.):
                    d = float(s.rad(b, 0.))-R0*.3+L*q
                    bb = b+w*.22*q*q+.06*math.sin(q*9+i)
                    x, y = d*math.cos(bb), d*math.sin(bb)
                    P.append((x, y, ground(x, y)+R0*(.42-.25*q)*(1-q)+.22*R0*math.sin(q*8+i)-(dip*max(0, q-.72)/.28)*.6))
                tube(M, spline(P, 13), [R0*.75, R0*1.3, R0*1.1, R0*.75, R0*.5, R0*.28], sides, s.mat, s.tint*g.uniform(.72, .95), tip=False)

    def wrap(s, n=5, z0=.3, z1=6., r=.10, turn=.9, col=.95, leaf=0):
        """Climbing roots that wind up the bark, half sunk."""
        for i in range(n):
            a, k = s.g.uniform(-3, 3), s.g.choice([-1, 1])
            z = np.linspace(z0-1, z0+(z1-z0)*s.g.uniform(.6, 1), 14)
            q = np.linspace(0, 1, 14)
            aa = a+k*turn*q+.12*np.sin(q*9+i)
            if any(abs((aa-c+math.pi) % (2*math.pi)-math.pi).min() < (w+.5)/2/s.r for c, _da, zz, zt in s.cuts for w in (1.3,)):
                continue
            tube(s.M, s.point(aa, z, -.02), [r*s.g.uniform(.8, 1.3), r, r*.35], 5, s.mat, s.tint*col*s.g.uniform(.8, 1.1), tip=True)


def porthole(M, at, out, r=.32, light=True, seed=1, tint=rk.LIVE, mat=STRAND, lip=1.):
    """A knot-hole made into a round window: a collar of healed wood, the hole through it, scraped hide in its throat. It stands on the face, which need not be cut. at: the wall's face; out: the way it looks; lip: how far the healed wood swells, .4 for the inside of a hewn wall."""
    g = rk.rng(seed)
    at, o = np.asarray(at, float), unit(np.asarray(out, float))
    s = unit(np.cross(o, (0, 0, 1.)))
    u = np.cross(s, o)
    t = np.linspace(0, 2*math.pi, 21)
    w = 1+.07*np.sin(3*t+g.uniform(0, 6))+.05*np.sin(5*t+g.uniform(0, 6))
    e = s*np.cos(t)[:, None]+u*np.sin(t)[:, None]
    k, h = 1+(np.array([1.75, 1.45, 1.18, 1.0, .96])-1)*(.45+.55*lip), np.array([-.05, .13, .19, .12, .035])*lip+np.array([0, 0, 0, 0, .012])*(1-lip)
    X = np.stack([at+e*(r*w*a)[:, None]+o*b for a, b in zip(k, h)])
    N = unit(np.stack([e*a+o*b for a, b in ((.7, .7), (.5, 1.), (-.3, 1.), (-1., .3), (-1., 0.))]))
    ring = lambda a, b: np.stack([a, b] if mat not in grown.UPRIGHT else [b, a], -1)          # the grain heals round the hole
    sheet(M, mat, X[:4], ring(np.broadcast_to(t[None]*r/2.4, (4, 21)), np.broadcast_to(k[:4, None]*r/2.4, (4, 21))), N[:4], np.array([.8, 1., .95, .7])[:, None, None]*np.ones((1, 21, 1))*tint)
    sheet(M, HEART, X[3:], np.stack([np.broadcast_to(t[None]*r/2.4, (2, 21)), np.stack([0*t, 0*t+.05])], -1), N[3:], np.array([.7, .5])[:, None, None]*np.ones((1, 21, 3)))
    Q = X[-1, :-1]
    Q = Q if np.cross(Q[1]-Q[0], Q[2]-Q[1]) @ o > 0 else Q[::-1]
    M.poly(HIDE if light else HEART, Q, np.stack([(Q-at) @ s*.8+.5+g.random(), (Q-at) @ u*.8+g.random()], -1), 1. if light else .1)
    for q in (-.3, .35):
        rk.wand(M, [at+s*r*q+u*r*.93+o*.06, at+s*r*q-u*r*.93+o*.06], .014, row="bark", sides=4, col=.6)


def plates(M, P, r, n=26, seed=1, tint=rk.LIVE, keep=None, size=1.):
    """Plates of bark that still cling to a dead trunk lying along P, r thick: each curved to it, thick at its edge, its lower end lifting."""
    g = rk.rng(seed)
    P, r = np.asarray(P, float), np.broadcast_to(r, len(P))
    for i in range(n):
        k = int(g.integers(1, len(P)-1))
        f = unit(P[k]-P[k-1])
        s = unit(np.cross(f, (0, 0, 1.)))
        u = np.cross(s, f)
        b, w, l = g.uniform(-1.9, 1.9), g.uniform(.16, .40)*size, g.uniform(.6, 1.7)*size
        c = P[k-1]+(P[k]-P[k-1])*g.random()
        if keep and not keep(c+(s*math.sin(b)+u*math.cos(b))*r[k]):
            continue
        q, t = np.linspace(-1, 1, 6), np.linspace(-1, 1, 7)
        e = 1-.18*np.abs(np.sin(t*4+i))-.35*np.abs(t)**3
        B = b+(w/r[k])*q[None]*e[:, None]*1.6
        h = r[k]*1.0+.035+.05*(t[:, None]*g.choice([-1, 1])).clip(0, 1)**2*2.2+.012*np.sin(q*7+i)[None]
        d = s*np.sin(B)[..., None]+u*np.cos(B)[..., None]
        X = c+f*(t*l/2)[:, None, None]*(1-.12*np.abs(q))[None, :, None]+d*h[..., None]
        o = g.random(2)
        U = np.stack([np.broadcast_to((t*l/2)[:, None], (7, 6)), B*r[k]], -1)/2.4+o
        col = tint*g.uniform(.50, .74)
        sheet(M, rk.BARK, X, U, d, col)
        R = np.concatenate([X[0], X[1:, -1], X[-1, ::-1][1:], X[::-1, 0][1:]])
        D = np.concatenate([d[0], d[1:, -1], d[-1, ::-1][1:], d[::-1, 0][1:]])
        v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
        E = np.stack([R, R-D*.075])
        sheet(M, STRAND, E, np.stack([np.stack([v, v]), np.stack([0*v, 0*v+.07])], -1)/2.4, unit(np.broadcast_to(R-X[3, 2:4].mean(0), E.shape)), col*.55)


def lay(M, at, turn, tilt=0., roll=0.):
    """A model built standing, laid over: its +z goes along `turn` on the ground, its head `tilt` radians over level. Solids go with it."""
    ca, sa = math.cos(turn), math.sin(turn)
    f = np.array([ca*math.cos(tilt), sa*math.cos(tilt), math.sin(tilt)])
    side = np.array([-sa, ca, 0])
    up = np.cross(f, side)
    a, b = side*math.cos(roll)+up*math.sin(roll), up*math.cos(roll)-side*math.sin(roll)
    R = np.stack([a, b, f], 1)
    if np.linalg.det(R) < 0:
        R[:, 0] *= -1
    out = mesh.Mesh()
    for k, rows in M.parts.items():
        for P, U, C, N in rows:
            out._put(k, P @ R.T+at, U, C, N @ R.T)
    for h in M.hulls:
        out.hull(np.asarray(h) @ R.T+at)
    for x, y, z, w, d, h, t in M.boxes:
        c, q = math.cos(t), math.sin(t)
        B = np.array([(i*w/2, j*d/2, k*h/2) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]) @ np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]]).T+(x, y, z)
        out.hull(B @ R.T+at)
    return out, R
