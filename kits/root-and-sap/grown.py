"""Grown root: the one way a thing of the Root and Sap family is made.

    B = Body()
    leg = B.limb([(0, 0, 0), (.1, 0, .5), (.1, .05, 1.)], [.09, .07, .1], k=.05)       # a run of tapering lengths, joined with a fillet k wide
    B.ball((0, 0, 1.2), (.4, .3, .5), k=.08);  B.cut(lambda P: ..., k=.02)
    B.skin(M, .02, 900)                                                                 # meshed once, thinned, the bark laid along each limb
    B.strand(M, [leg, trunk, arm], turn=.4, twist=1.2, r=.03)                           # a root that runs up one limb and on into the next

Shape comes first: a body is plain round masses until it reads. Then strands flow along it as muscle does, each a half round laid on
the true face of the mass and sunk into it, so nothing hovers and no joint shows. The bark's own small roots are the sheet's (sheets.py).
A strand costs 6 triangles a length, a finger about 20. Metres; below 0 is wood.
"""
import math

import numpy as np

import sys
from pathlib import Path
sys.path[:0] = [p for p in (str(Path(__file__).resolve().parents[1]/"core"),) if p not in sys.path]
from lite import mesh  # noqa: E402

STRAND, SKIN = "RooStrand", "RooSkin"          # running root, and the close skin it makes where it has learnt to
mesh.TILE.update({STRAND: 2.4, SKIN: 1.6})


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def soft(a, b, k):
    """Joined with a fillet k wide."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k-abs(a-b), 0)/k
    return np.minimum(a, b)-h*h*k/4


def less(a, b, k):
    return -soft(-a, b, k)


def spline(P, n):
    """n points evenly spaced along a smooth line through P."""
    P = np.asarray(P, float)
    if len(P) < 3:
        return P[0]+(P[-1]-P[0])*np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    out = []
    for i in range(1, len(Q)-2):
        t = np.linspace(0, 1, 13)[:-1, None]
        a, b, c, d = Q[i-1:i+3]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out = np.vstack(out+[P[-1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    w = np.linspace(0, s[-1], n)
    return np.stack([np.interp(w, s, out[:, i]) for i in range(out.shape[1])], 1)


def frames(P, up=None):
    """Tangent and two sides at each point, carried along so that nothing spins."""
    P = np.asarray(P, float)
    T = unit(np.gradient(P, axis=0))
    a = np.asarray(up if up is not None else ([1., 0, 0] if abs(T[0, 0]) < .8 else [0, 1., 0]), float)
    A = []
    for t in T:
        a = unit(a-t*(a@t))
        A.append(a)
    A = np.array(A)
    return T, A, np.cross(T, A)


class Limb:
    """A run of round lengths. flat < 1 makes it narrower across `up` than along it."""
    def __init__(self, P, R, k, up, flat, n, u0):
        self.P = spline(P, n) if n else np.asarray(P, float)
        s = np.linspace(0, 1, len(R))
        self.R = np.interp(np.linspace(0, 1, len(self.P)), s, R) if n or len(R) != len(self.P) else np.asarray(R, float)
        self.k, self.flat, self.u0 = k, flat, u0
        self.T, self.A, self.B = frames(self.P, up)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))]

    def near(self, Q):
        """For each point: distance to the face, length along, turn about the middle, radius there."""
        best = np.full(len(Q), 1e9)
        S, th, rr = np.zeros(len(Q)), np.zeros(len(Q)), np.ones(len(Q))
        for i in range(len(self.P)-1):
            a, b = self.P[i], self.P[i+1]
            v = b-a
            L2 = max(v@v, 1e-12)
            t = np.clip((Q-a)@v/L2, 0, 1)
            w = Q-a-t[:, None]*v
            A, B = self.A[i], self.B[i]
            x, y, z = w@A, w@B, w@self.T[i]
            f = self.flat
            r = self.R[i]+(self.R[i+1]-self.R[i])*t
            d = np.sqrt(x*x+(y/f)**2+z*z)-r
            d = d*(f if f < 1 else 1.) if f != 1 else d
            m = d < best
            best = np.where(m, d, best)
            S = np.where(m, self.s[i]+t*math.sqrt(L2), S)
            th = np.where(m, np.arctan2(y/f, x), th)
            rr = np.where(m, r, rr)
        return best, S, th, rr

    def near_only(self, Q):
        return self.near(Q)[0]

    def point(self, s, th, out=0.):
        s = np.clip(np.asarray(s, float), 0, self.s[-1])
        j = lambda V: np.stack([np.interp(s, self.s, V[:, i]) for i in range(3)], -1)
        r = np.interp(s, self.s, self.R)[..., None]
        th = np.asarray(th, float)[..., None]
        return j(self.P)+j(self.A)*np.cos(th)*(r+out)+j(self.B)*np.sin(th)*(r*self.flat+out)


class Body:
    def __init__(self, seed=1):
        self.ops, self.limbs, self.roots, self.balls, self.rng = [], [], [], [], np.random.default_rng(seed)
        self.fine = 1.       # over 1: the bark drawn closer than the sheet's own size

    # --- masses
    def limb(self, P, R, k=.05, up=None, flat=1., n=0):
        L = Limb(P, R, k, up, flat, n, self.rng.random()*3)
        self.ops.append((1, lambda Q, L=L: L.near(Q)[0], k))
        self.limbs.append(L)
        return L

    def sinew(self, P, R, k=.012, n=0, up=None, flat=1.):
        """A root of the bundle that a body is made of: like `limb`, but it joins narrowly, so a valley stays between it and the next. Asked only near itself, so a body may have a hundred."""
        L = Limb(P, R, k, up, flat, n, self.rng.random()*3)
        m = L.R.max()+max(k, .01)+.09
        lo, hi = L.P.min(0)-m, L.P.max(0)+m

        def f(Q, L=L):
            d = np.full(len(Q), 1e3)
            on = ((Q > lo) & (Q < hi)).all(1)
            if on.any():
                d[on] = L.near(Q[on])[0]
            return d
        self.ops.append((1, f, k))
        self.limbs.append(L)
        self.roots.append(L)
        return L

    def hollow(self, P, N, reach=(.018, .045, .11), low=.12, power=1.7):
        """How open each point of the face is, from `low` in a valley to 1 on a ridge: the shade that belongs in the vertex colour."""
        P, N = np.asarray(P, float), np.asarray(N, float)
        o = np.zeros(len(P))
        for h, w in zip(reach, (.4, .35, .25)):
            o += w*np.clip(self(P+N*h)/h, 0, 1)
        return low+(1-low)*np.clip(o, 0, 1)**power

    def ball(self, c, size, k=.05, turn=None):
        c, h = np.asarray(c, float), np.asarray(np.broadcast_to(size, 3), float)/2
        R = np.eye(3) if turn is None else np.asarray(turn, float)

        def f(Q):
            d = (Q-c)@R/h
            r = np.linalg.norm(d, axis=1)
            return r*(r-1)/np.maximum(np.linalg.norm(d/h, axis=1), 1e-6)
        self.ops.append((1, f, k))
        w = np.sqrt(((R*h)**2).sum(1))          # how far it reaches along x, y and z
        self.balls.append((c-w, c+w))
        return f

    def add(self, f, k=.05):
        self.ops.append((1, f, k))

    def cut(self, f, k=.02):
        self.ops.append((0, f, k))

    def __call__(self, Q):
        Q = np.asarray(Q, float)
        d = np.full(len(Q), 1e3)
        for on, f, k in self.ops:
            d = soft(d, f(Q), k) if on else less(d, f(Q), k)
        return d

    def grad(self, Q, e=.004):
        Q = np.asarray(Q, float)
        n = len(Q)
        E = np.eye(3)*e
        W = self(np.concatenate([Q+s*E[i] for i in range(3) for s in (1, -1)]))
        return unit(np.stack([W[2*i*n:(2*i+1)*n]-W[(2*i+1)*n:(2*i+2)*n] for i in range(3)], 1))

    def seat(self, Q, out=0., most=.4, turns=5):
        """Points moved onto the true face, or `out` over it."""
        Q = np.array(Q, float)
        for _ in range(turns):
            Q -= self.grad(Q)*np.clip(self(Q)-out, -most, most)[:, None]
        return Q

    # --- faces
    def solid(self, step, faces, lo=None, hi=None, agg=6, keep=None):
        """The mass as triangles facing out, and the normal at every corner. keep(points) picks what is meshed."""
        import fast_simplification
        from skimage.measure import marching_cubes
        if lo is None:
            P = np.concatenate([np.concatenate([L.P-L.R[:, None], L.P+L.R[:, None]]) for L in self.limbs])
            lo, hi = P.min(0)-.12, P.max(0)+.12
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        n = np.ceil((hi-lo)/step).astype(int)+1
        # a coarse pass first: only the shell near the face is asked in full
        c = 4
        m = np.ceil((n-1)/c).astype(int)+1
        X = [lo[i]+step*c*np.arange(m[i]) for i in range(3)]
        G = np.stack(np.meshgrid(*X, indexing="ij"), -1).reshape(-1, 3)
        C = self(G).reshape(m)
        from scipy.ndimage import zoom
        D = zoom(C, [((m[i]-1)*c+1)/m[i] for i in range(3)], order=1, grid_mode=False, mode="nearest").astype("f4")
        near = np.argwhere(abs(D) < step*c*1.9)
        Q = lo+near*step
        D[tuple(near.T)] = np.concatenate([self(Q[i:i+150000]) for i in range(0, len(Q), 150000)]) if len(Q) else []
        V, F, _, _ = marching_cubes(D, 0., spacing=(step,)*3)
        V = V+lo
        if len(F) > faces:
            V, F = fast_simplification.simplify(V.astype("f4"), F.astype("i4"), target_reduction=1-faces/len(F), agg=agg)
            V = V.astype(float)
        V = self.seat(V, most=step, turns=3)
        if len(self.roots) > 3:
            V = self.valleys(V, F)
        g = self.grad(V)
        T, N = V[F], g[F]
        n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
        if ((n*N.sum(1)).sum(1) < 0).mean() > .5:          # all faces turn together: one alone turned in a crease would be a hole
            T, N, n = T[:, ::-1], N[:, ::-1], -n
        N = np.where((n[:, None]*N).sum(-1, keepdims=True) < 0, unit(n)[:, None], N)
        if keep is not None:
            k = keep(T.mean(1))
            T, N = T[k], N[k]
        return T, N

    def valleys(self, V, F, turns=2):
        """Corners that stand close to the line where one root meets the next are moved onto it, so that the bark of each ends in the valley and not across a face."""
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
        l = np.linalg.norm(V[e[:, 0]]-V[e[:, 1]], axis=1)
        reach = .42*np.bincount(e.ravel(), np.repeat(l, 2), len(V))/np.maximum(np.bincount(e.ravel(), minlength=len(V)), 1)
        face = lambda X: np.cross(X[F[:, 1]]-X[F[:, 0]], X[F[:, 2]]-X[F[:, 0]])
        first, W = unit(face(V)), V.copy()
        boxes = [(L.P.min(0)-L.R.max()-.12, L.P.max(0)+L.R.max()+.12) for L in self.limbs]

        def two(Q):
            a, b, i, j = np.full(len(Q), 1e3), np.full(len(Q), 1e3), np.zeros(len(Q), int), np.zeros(len(Q), int)
            for k, (L, (lo, hi)) in enumerate(zip(self.limbs, boxes)):
                on = np.flatnonzero(((Q > lo) & (Q < hi)).all(1))
                if not len(on):
                    continue
                d = L.near(Q[on])[0]
                m = d < a[on]
                o = on[m]
                b[o], j[o], a[o], i[o] = a[o], i[o], d[m], k
                m = ~m & (d < b[on])
                b[on[m]], j[on[m]] = d[m], k
            return a, b, i, j
        a, b, i, j = two(V)
        go = np.flatnonzero((b < 10) & (b-a < 2*reach))
        i, j, Q = i[go], j[go], V[go].copy()

        def apart(Q):          # how much further off the second root is than the first
            d = np.zeros((2, len(Q)))
            for e, own in enumerate((i, j)):
                o = np.argsort(own, kind="stable")
                for m in np.split(o, np.flatnonzero(np.diff(own[o]))+1):
                    if len(m):
                        d[e, m] = self.limbs[own[m[0]]].near(Q[m])[0]
            return d[1]-d[0]
        n = self.grad(Q)
        for _ in range(turns):
            G = np.stack([(apart(Q+d)-apart(Q-d))/.004 for d in np.eye(3)*.002], 1)
            G -= n*(G*n).sum(1, keepdims=True)
            Q -= G*(apart(Q)/np.maximum((G*G).sum(1), .05))[:, None]
        Q = self.seat(Q, most=.02, turns=1)
        ok = np.linalg.norm(Q-V[go], axis=1) < reach[go]
        W[go[ok]] = Q[ok]
        for _ in range(6):          # a face that turned over, or was drawn to a thread, gets its corners back
            n = face(W)
            bad = (unit(n)*first).sum(1) < .55
            bad |= np.linalg.norm(n, axis=1) < .12*np.linalg.norm(face(V), axis=1)
            if not bad.any():
                break
            W[np.unique(F[bad])] = V[np.unique(F[bad])]
        return W

    def owner(self, T, D):
        """Which limb each face belongs to: the nearest, but no face alone among those of another."""
        who = D.argmin(0)
        _, v = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True)
        v = v.reshape(-1, 3)
        e = np.sort(np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]), 1)
        _, e = np.unique(e, axis=0, return_inverse=True)
        o = np.argsort(e.ravel(), kind="stable")
        e, f = e.ravel()[o], (np.arange(3*len(T)) % len(T))[o]
        same = np.flatnonzero(e[1:] == e[:-1])
        A = np.concatenate([np.stack([f[same], f[same+1]], 1), np.stack([f[same+1], f[same]], 1)])
        for _ in range(8):
            n = who[A[:, 1]]
            k, c = np.unique(np.stack([A[:, 0], n], 1), axis=0, return_counts=True)
            k = k[c >= 2]
            k = k[(k[:, 1] != who[k[:, 0]]) & (D[k[:, 1], k[:, 0]] < D[who[k[:, 0]], k[:, 0]]+.03)]
            if not len(k):
                break
            who[k[:, 0]] = k[:, 1]
        return who

    def bark(self, T, mat, limbs=None):
        """The sheet laid along each limb: u runs with the grain, v round it."""
        tile = mesh.TILE[mat]/self.fine
        c = T.mean(1)
        L = limbs or self.limbs
        D = np.stack([q.near(c)[0] for q in L])
        who = self.owner(T, D)
        UV = np.zeros((len(T), 3, 2))
        for i, q in enumerate(L):
            m = who == i
            if not m.any():
                continue
            off, s, th, r = q.near(T[m].reshape(-1, 3))
            X = T[m].reshape(-1, 3)          # a mass goes on past the end of its line, and the grain with it
            s = s+np.where(s <= 1e-9, np.minimum((X-q.P[0]) @ q.T[0], 0), 0)+np.where(s >= q.s[-1]-1e-9, np.maximum((X-q.P[-1]) @ q.T[-1], 0), 0)
            th, r = th.reshape(-1, 3), r.reshape(-1, 3)
            _, _, tc, rc = q.near(c[m])
            w = float(q.R.mean())          # one width for the whole of a root, or its bark breaks where the root swells; a root that swells much takes it in steps
            rc = np.full(len(rc), w) if q.R.max() < 3.6*max(q.R.min(), 1e-3) or w < .05 else w*2.**np.round(np.log2(np.maximum(rc, 1e-3)/w))
            th = tc[:, None]+(th-tc[:, None]+math.pi) % (2*math.pi)-math.pi
            UV[m] = np.stack([(s.reshape(-1, 3)+q.u0)/tile, (th*np.maximum(rc, .03)[:, None]+np.maximum(off.reshape(-1, 3), 0))/tile+q.u0*.37], -1)          # and on over whatever lies beside the root
        # a face that looks along its limb (a sole, a crown) would be drawn into stripes: it is papered by its own plane
        e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
        n = np.cross(e1, e2)
        A = np.linalg.norm(n, axis=1)/2
        w = UV[:, 1:]-UV[:, :1]
        a = abs(w[:, 0, 0]*w[:, 1, 1]-w[:, 0, 1]*w[:, 1, 0])/2*tile*tile
        bad = a < .2*A
        if bad.any():
            t = T[bad]
            for i, q in enumerate(L):          # one flat sheet across the end of each limb, so that neighbours agree
                m = who[bad] == i
                k = len(q.P)//2
                UV_ = np.stack([t[m] @ q.B[k], t[m] @ q.A[k]], -1)/tile
                UV[np.flatnonzero(bad)[m]] = UV_
        return UV

    def skin(self, M, step, faces, mat=STRAND, col=1., limbs=None, **k):
        T, N = self.solid(step, faces, **k)
        M.tris(mat, T, self.bark(T, mat, limbs), col, N)
        return T

    # --- strands
    def strand(self, M, limbs, turn=0., twist=0., r=.025, tip=.35, n=None, mat=STRAND, col=1., span=(0., 1.), sides=4, lift=.35, wander=.12):
        """A root that runs along the limbs in turn, `twist` radians a metre round them. r at its thickest; tip: how thin its end is."""
        limbs = limbs if isinstance(limbs, (list, tuple)) else [limbs]
        P, th = [], turn
        for j, q in enumerate(limbs):
            L = q.s[-1]
            lo = .12*L if j else 0.
            hi = L if j == len(limbs)-1 else L*.9
            s = np.linspace(lo, hi, max(3, round((hi-lo)/.09)))
            if j:       # come on from where the last limb left it
                d = q.point(np.full(24, s[0]), np.linspace(0, 2*math.pi, 25)[:-1])-P[-1][-1]
                th = np.linspace(0, 2*math.pi, 25)[:-1][np.linalg.norm(d, axis=1).argmin()]
            a = th+twist*(s-s[0])+wander*np.sin(s*7+turn*3)
            P.append(q.point(s, a))
            th = a[-1]
        P = np.concatenate(P)
        P = spline(P, 40)
        i0, i1 = round(span[0]*39), round(span[1]*39)
        P = P[i0:i1+1]
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        n = n or max(3, round(L/.13))
        return self.lay(M, spline(P[::3] if len(P) > 8 else P, n+1), r, tip, mat, col, sides, lift)

    def weave(self, M, runs, gap=.075, r=.020, twist=1.2, lean=.5, mat=STRAND, col=1., over=.35, stray=0., seed=0, sides=4, step=.10, only=None):
        """The body as it grew: roots laid side by side all round each run of limbs, close and dark below, then fewer and thicker ones that cross them.
        gap: from one root to the next round the limb. over: how many thick ones to a thin one. stray: loose ends a metre. only(points): where roots may run."""
        g = np.random.default_rng(seed)
        out = []
        for run in runs:
            run = run if isinstance(run, (list, tuple)) else [run]
            L = sum(q.s[-1] for q in run)
            n = max(3, round(2*math.pi*float(np.mean([q.R.mean()*(1+q.flat)/2 for q in run]))/gap))
            for k, (m, w, c) in enumerate(((n, 1., (.62, .92)), (max(2, round(n*over)), 1.65, (.88, 1.16)))):
                for i in range(m):
                    a = 2*math.pi*(i+g.uniform(-.38, .38))/m
                    t = twist*(g.uniform(-lean, lean)+(0 if not k else (1 if i % 2 else -1)*.8))
                    s0 = 0. if g.random() < .55 else g.uniform(0, .45)
                    s1 = 1. if g.random() < .55 else g.uniform(max(.55, s0+.3), 1)
                    rr = r*w*g.uniform(.65, 1.3)
                    P = self.strand(M, run, a, t, rr, g.uniform(.15, .45), max(4, round(L*(s1-s0)/step)), mat, col*g.uniform(*c), (s0, s1), sides, .30+.25*k, .22)
                    if len(P) > 3:
                        out.append((P, rr))
        for P, rr in out:
            Ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
            for _ in range(g.poisson(stray*Ln)):          # an end that has let go of the body and points along it
                i = int(g.integers(1, len(P)-1))
                t, m = unit(P[i+1]-P[i]), self.grad(P[i:i+1])[0]
                e = unit(np.cross(m, t))*g.uniform(-.7, .7)
                l = rr*g.uniform(4, 9)
                tube(M, [P[i]-m*rr*.3, P[i]+t*l*.4+m*l*.16+e*l*.1, P[i]+t*l*.75+m*l*.42+e*l*.4, P[i]+t*l+m*l*.60+e*l*.9], [rr*.75, rr*.6, rr*.42, rr*.16], 4, mat, col*g.uniform(.8, 1.1))
        return out

    def lay(self, M, P, r, tip=.35, mat=STRAND, col=1., sides=4, lift=.35, r0=None):
        """A half-round root laid on the face along P, sunk so that its edges are in the wood."""
        P = self.seat(P)
        m = (P[1:]+P[:-1])/2
        far = np.flatnonzero((self(m) > max(.34*r, .010)) | (abs(self(P[1:])) > .02))       # a length that would hang in the air ends the root
        if len(far):
            P = P[:far[0]+1]
        if len(P) < 3:
            return P
        n = len(P)
        N = self.grad(P)
        T = unit(np.gradient(P, axis=0))
        S = unit(np.cross(N, T))
        t = np.linspace(0, 1, n)
        R = r*np.interp(t, [0, .12, .6, 1], [r0 if r0 is not None else .22, 1, .85, tip])*(1+.12*np.sin(t*9+r*400))
        A = np.linspace(-1.45, 1.45, sides)
        X = P[:, None]+(S[:, None]*np.sin(A)[None, :, None]*1.1+N[:, None]*(np.cos(A)-.62+lift)[None, :, None])*R[:, None, None]
        X[:, [0, -1]] -= N[:, None]*(.25*R+min(.012, .6*r))[:, None, None]          # the drawn face is flatter than the true one: the edges go well under it
        NN = unit(S[:, None]*np.sin(A)[None, :, None]+N[:, None]*np.cos(A)[None, :, None]*1.1)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        o = self.rng.random(2)*3
        UV = np.stack(np.broadcast_arrays((s+o[0])[:, None], A[None]*R[:, None]+o[1]), -1)/mesh.TILE[mat]
        sheet(M, mat, X, UV, NN, col)
        return P

    def wrap(self, M, P, r, tip=.35, mat=STRAND, col=1., ease=2, foot=.75, out=.25):
        """A root that crosses the face along P and bridges whatever dips under it, where `lay` would end. Its two edges go well below the face."""
        P = self.seat(P)
        N = self.grad(P)
        for _ in range(ease):          # stiff: it does not follow every fold
            P[1:-1], N[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4, (N[:-2]+2*N[1:-1]+N[2:])/4
        N = unit(N)
        P = P+N*np.maximum(-self(P), 0)[:, None]          # and never dives under it
        for e, w in ((0, foot), (-1, tip)):          # an end that is not cut short goes back into the face
            if w < 1:
                P[e] -= N[e]*r*(.35+.75*w)
        T = unit(np.gradient(P, axis=0))
        S = unit(np.cross(N, T))
        t = np.linspace(0, 1, len(P))
        R = r*np.interp(t, [0, .15, .6, 1], [foot, 1, .85, tip])*(1+.12*np.sin(t*9+r*400))
        a = np.array([-1.75, -.62, .62, 1.75])
        X = P[:, None]+(S[:, None]*np.sin(a)[None, :, None]*1.15+N[:, None]*(np.cos(a)+out-.3*(abs(a) > 1))[None, :, None])*R[:, None, None]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        o = self.rng.random(2)*3
        sheet(M, mat, X, np.stack(np.broadcast_arrays((s+o[0])[:, None], a[None]*R[:, None]+o[1]), -1)/mesh.TILE[mat], unit(S[:, None]*np.sin(a)[None, :, None]+N[:, None]*np.cos(a)[None, :, None]*1.1), col)
        return P


ENDS = None          # a list while ends.py looks for roots that hang in the air: (model, sheet, which of its parts, the point, how thick, first or last)


def sheet(M, mat, X, UV, N, col=1.):
    """A grid of corners as faces that look the way their normals do."""
    r, c = X.shape[:2]
    i = np.arange(r*c).reshape(r, c)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    P, U, NN = X.reshape(-1, 3), UV.reshape(-1, 2), N.reshape(-1, 3)
    f = np.cross(P[t[:, 1]]-P[t[:, 0]], P[t[:, 2]]-P[t[:, 0]])
    flip = (f*NN[t].sum(1)).sum(1) < 0
    t[flip] = t[flip][:, ::-1]
    C = np.asarray(col, float)
    if C.ndim == 2 and len(C) == r:
        C = np.repeat(C[:, None], c, 1).reshape(-1, 3)
    if C.ndim == 2:
        C = C[t]
    M.tris(mat, P[t], U[t], C, NN[t])


UPRIGHT = {"RooHeart"}          # sheets whose grain runs along v: a pole of them takes its picture turned, or it is striped across like a tail


def tube(M, P, R, sides=4, mat=SKIN, col=1., tip=True, up=None, flat=1., turn=0., off=None, round_=1.):
    """A free root, finger or horn: closed at its end by a point. Its first ring is meant to stand inside something."""
    P = np.asarray(P, float)
    R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R)
    T, A, B = frames(P, up)
    th = turn+np.linspace(0, 2*math.pi, sides+1)
    d = A[:, None]*np.cos(th)[None, :, None]+B[:, None]*np.sin(th)[None, :, None]*flat
    k = 1/math.cos(math.pi/sides)**.5       # as thick as the round it stands for
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if mat in (STRAND, "RooBark", "SpoFlesh") and sides >= 7 and len(P) > 4:          # sinews that wind along it and knots where it was hurt: a smooth pipe is no root
        q_ = s[:, None]/max(float(R.max()), .03)
        p_ = P[0]@(3.1, 1.7, 2.3)
        w_ = .13*np.sin(2*th[None]+.22*q_+p_)+.10*np.sin(3*th[None]-.31*q_+2*p_)+.07*np.sin(.55*q_+p_)*np.cos(th[None]+p_)+.05*np.sin(.9*q_+2*p_)
        w_[:, -1] = w_[:, 0]
        c_ = np.asarray(col, float)
        c_ = c_ if c_.ndim == 2 and len(c_) == len(P) else np.broadcast_to(c_, (len(P), 3) if c_.ndim else (len(P), 3))
        col = (c_[:, None]*(1+2.0*np.minimum(w_, .06))[..., None]).reshape(-1, 3)
        w_ = 1+w_
    else:
        w_ = np.ones((len(P), sides+1))
    X = P[:, None]+d*(R*k)[:, None, None]*w_[..., None]
    o = np.asarray(off if off is not None else (P[0, 0]*3.1+P[-1, 2]*1.7, P[0, 1]*2.3+P[-1, 0]), float)
    tile = mesh.TILE[mat]/float(np.clip(.055/max(float(R.max()), 1e-4), 1., 5.))          # a thin root wears finer grain: a narrow slice of the sheet, drawn long, reads as bands across it
    UV = np.stack(np.broadcast_arrays((s+o[0])[:, None], th[None]*R.max()+o[1]), -1)/tile
    if mat in UPRIGHT:
        UV = UV[..., ::-1]
    N = unit(A[:, None]*np.cos(th)[None, :, None]+B[:, None]*np.sin(th)[None, :, None]/flat)
    if mat in (STRAND, "RooBark") and sides >= 7 and len(P) > 4:          # lit by the lobes it has, not as the pipe it would be without them
        dv = np.roll(X[:, :-1], -1, 1)-np.roll(X[:, :-1], 1, 1)
        F = unit(np.cross(np.gradient(X, axis=0)[:, :-1], dv)+1e-12)
        F = np.where((F*N[:, :-1]).sum(-1, keepdims=True) < 0, -F, F)
        N[:, :-1] = unit(F+.25*N[:, :-1])
        N[:, -1] = N[:, 0]
    sheet(M, mat, X, UV, N, col)
    if ENDS is not None:
        ENDS.extend((M, mat, len(M.parts[mat])-1, P[e], float(R[e]), w) for e, w in ((0, "first"),)+(() if tip else ((-1, "last"),)))
    if tip:
        e = P[-1]+T[-1]*R[-1]*round_
        a, b = X[-1, :-1], X[-1, 1:]
        F = np.stack([a, b, np.broadcast_to(e, a.shape)], 1)
        n1, n2 = N[-1, :-1], N[-1, 1:]
        NN = np.stack([unit(n1+T[-1]*.5), unit(n2+T[-1]*.5), np.broadcast_to(T[-1], a.shape)], 1)
        f = np.cross(F[:, 1]-F[:, 0], F[:, 2]-F[:, 0])
        if (f*NN.sum(1)).sum() < 0:
            F, NN = F[:, ::-1], NN[:, ::-1]
        uv = np.zeros((len(a), 3, 2))
        uv[..., 0] = (s[-1]+o[0]+np.array([0, 0, R[-1]]))/tile
        uv[..., 1] = (np.stack([th[:-1], th[1:], (th[:-1]+th[1:])/2], 1)*R.max()+o[1])/tile
        if mat in UPRIGHT:
            uv = uv[..., ::-1]
        c = np.asarray(col, float)
        M.tris(mat, F, uv, c[-1] if c.ndim == 2 else c, NN)
    return X
