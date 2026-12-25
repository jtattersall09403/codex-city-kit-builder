"""A carved mass given as a formula, cut into laid blocks: how Ysan's giant and its head are made.

    f = lambda P: hard(limb(P, a, b, (4, 4), (3, 3)), ...)      # metres; below 0 is stone
    built(M, f, lo, hi, .3, courses, paint=..., faces=9000)

The mass is meshed once, thinned, then cut twice. Level planes cut it into courses. In each course the stones are the
nearest-point cells of points spread evenly over that course's face, so every upright joint stands square to the face whichever
way it turns, a flat top is paved and a thin fin is one stone thick. A joint is sunk by drawing in the cell's rim, so the
carving runs across the joints as it does on a wall carved after it was laid. No image is baked; a mass takes seconds.
"""
import math

import numpy as np
from scipy.spatial import cKDTree

EDGE, SINK = .055, .06       # how wide a stone's worn rim is, and how deep its joint


def unit(v):
    v = np.asarray(v, float)
    return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


# --- shapes: distance in metres, P (n, 3)
def limb(P, a, b, wa, wb, r=.8, up=(0, 0, 1), round_ends=False):
    """A squared bar from a to b with worn corners: (across, along `up`) at each end; r is the corner's radius."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b-a)
    f = (b-a)/L
    up = np.asarray(up, float)
    s = unit(np.cross(f, up))
    q = np.cross(s, f)
    d = P-a
    t = d @ f
    k = np.clip(t/L, 0, 1)[:, None]
    half = (np.asarray(wa, float)*(1-k)+np.asarray(wb, float)*k)/2
    rr = np.minimum(r, half.min(1)*.95)
    D = np.stack([abs(d @ s)-half[:, 0]+rr, abs(d @ q)-half[:, 1]+rr, np.maximum(-t, t-L)+(0 if round_ends else rr)], 1)
    return np.linalg.norm(np.maximum(D, 0), axis=1)+np.minimum(D.max(1), 0)-rr


def box(P, c, size, r=.3, yaw=0., turn=None):
    d = P-np.asarray(c, float)
    if turn is not None:
        d = d @ np.asarray(turn)
    elif yaw:
        k, s = math.cos(yaw), math.sin(yaw)
        d = d @ np.array([[k, -s, 0], [s, k, 0], [0, 0, 1.]])
    D = abs(d)-np.asarray(size, float)/2+r
    return np.linalg.norm(np.maximum(D, 0), axis=1)+np.minimum(D.max(1), 0)-r


def ball(P, c, size):
    d = (P-np.asarray(c, float))/(np.asarray(size, float)/2)
    k = np.linalg.norm(d, axis=1)
    g = np.linalg.norm(d/(np.asarray(size, float)/2), axis=1)
    return k*(k-1)/np.maximum(g, 1e-6)


def soft(k, *D):
    """Joined with a fillet k metres wide."""
    out = D[0]
    for d in D[1:]:
        h = np.clip(.5+.5*(d-out)/k, 0, 1)
        out = d*(1-h)+out*h-k*h*(1-h)
    return out


def less(a, b, k=.12):
    """a with b cut out of it."""
    return -soft(k, -a, b)


def both(*D):
    return np.max(D, 0)


def grad(f, P, e=.02):
    return unit(np.stack([f(P+d)-f(P-d) for d in np.eye(3)*e], 1))


# --- the mesh
def skin(f, lo, hi, step, faces, agg=7):
    import fast_simplification
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.ceil((hi-lo)/step).astype(int)+1
    ax = [lo[i]+step*np.arange(n[i]) for i in range(3)]
    ask = lambda Q: np.concatenate([f(Q[i:i+60000]) for i in range(0, len(Q), 60000)])
    # asked first at the middle of blocks of 4 cells; only a block the face may pass through is asked point by point
    m = [np.arange(0, k, 4) for k in n]
    C = np.stack(np.meshgrid(*[lo[i]+step*(m[i]+1.5) for i in range(3)], indexing="ij"), -1)
    far = ask(C.reshape(-1, 3)).reshape(C.shape[:3])
    D = np.repeat(np.repeat(np.repeat(far, 4, 0), 4, 1), 4, 2)[:n[0], :n[1], :n[2]]
    near = np.argwhere(np.abs(D) < step*7.5)
    D[tuple(near.T)] = ask(lo+step*near)
    V, F, _, _ = marching_cubes(D, 0., spacing=(step,)*3)
    V = V+lo
    if len(F) > faces:
        V, F = fast_simplification.simplify(V.astype("f4"), F.astype("i4"), target_reduction=1-faces/len(F), agg=agg)
        V = V.astype(float)
    for _ in range(3):       # back onto the true face
        g = grad(f, V)
        V -= g*np.clip(f(V), -.25, .25)[:, None]*.9
    T = V[F]
    g = grad(f, T.mean(1))
    flip = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*g).sum(1) < 0
    T[flip] = T[flip][:, ::-1]
    return T


def split(poly, d):
    """A convex polygon cut where d changes sign: (side d>=0, side d<0)."""
    a, b = [], []
    n = len(poly)
    for i in range(n):
        p, q, u, v = poly[i], poly[(i+1) % n], d[i], d[(i+1) % n]
        (a if u >= 0 else b).append(p)
        if (u >= 0) != (v >= 0):
            m = p+(q-p)*(u/(u-v))
            a.append(m)
            b.append(m)
    return (np.array(a) if len(a) > 2 else None), (np.array(b) if len(b) > 2 else None)


def spread(P, W, length, rng):
    """Points spread evenly over the samples P (weights W): one for each stone."""
    n = max(1, round(W.sum()))
    keep = [P[rng.integers(len(P))]]
    d = np.linalg.norm(P-keep[0], axis=1)
    while d.max() > length*.72:
        i = int(d.argmax())
        keep.append(P[i])
        d = np.minimum(d, np.linalg.norm(P-P[i], axis=1))
    S = np.array(keep)
    for _ in range(4):
        w = cKDTree(S).query(P)[1]
        S = np.array([P[w == i].mean(0) if (w == i).any() else S[i] for i in range(len(S))])
    return S+rng.normal(0, length*.055, S.shape)


def cells(T, levels, length, rng):
    """The mesh's triangles sorted into stones: rows (course, stone, polygon, [(plane point, plane normal)...])."""
    levels = np.asarray(levels, float)
    out, sites = [], {}
    strips = {}
    for t in T:
        lo, hi = t[:, 2].min(), t[:, 2].max()
        a, b = np.searchsorted(levels, lo+1e-6)-1, np.searchsorted(levels, hi-1e-6)-1
        rest = t
        for k in range(a, b):
            if rest is None:
                break
            up, low = split(rest, rest[:, 2]-levels[k+1])
            if low is not None:
                strips.setdefault(k, []).append(low)
            rest = up
        if rest is not None:
            strips.setdefault(b, []).append(rest)
    for k, polys in sorted(strips.items()):
        S = []
        for p in polys:       # samples over the course's face, by its area
            for i in range(1, len(p)-1):
                q = p[[0, i, i+1]]
                A = np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0]))/2
                w = rng.dirichlet((1, 1, 1), max(1, int(A*14)))
                S.append(w @ q)
        S = np.concatenate(S)[:, :2]
        L = length*rng.uniform(.88, 1.15)
        C = spread(S, np.ones(len(S)), L, rng)
        sites[k] = C
        tree = cKDTree(C)
        for p in polys:
            c = p.mean(0)[:2]
            r = np.linalg.norm(p[:, :2]-c, axis=1).max()
            d0 = tree.query(c)[0]
            near = tree.query_ball_point(c, d0+2*r+1e-6)
            for i in near:
                q = p
                for j in near:
                    if j == i or q is None:
                        continue
                    m, v = (C[i]+C[j])/2, C[i]-C[j]
                    q = split(q, (q[:, :2]-m) @ v)[0]
                if q is not None:
                    out.append((k, i, q))
    return out, sites


def flat_stone(Q, ctr, nm, tol, over=.03):
    """A stone whose face is as good as flat, as one face and its rim: 14 triangles for 60. Its rim runs `over` past the joint and so meets a bent neighbour's in the groove, with no gap."""
    from scipy.spatial import ConvexHull
    from stock import mesh
    P = np.concatenate([q for q, _ in Q])
    if abs((P-ctr) @ nm).max() > tol or min(g @ nm for _, g in Q) < .8:
        return None
    a = unit(np.cross([0, 0, 1.], nm) if abs(nm[2]) < .95 else np.array([1., 0, 0]))
    b = np.cross(nm, a)
    U = np.stack([(P-ctr) @ a, (P-ctr) @ b], 1)
    try:
        H = ConvexHull(U)
    except Exception:
        return None
    if sum(np.linalg.norm(sum(np.cross(q[j]-q[0], q[j+1]-q[0]) for j in range(1, len(q)-1)))/2 for q, _ in Q) < .955*H.volume or H.volume < .06:
        return None
    R = U[H.vertices]
    while len(R) > 4:       # corners that hardly turn are dropped
        p, n = np.roll(R, 1, 0), np.roll(R, -1, 0)
        h = abs((n-p)[:, 0]*(R-p)[:, 1]-(n-p)[:, 1]*(R-p)[:, 0])/np.maximum(np.linalg.norm(n-p, axis=1), 1e-9)
        if h.min() > .045:
            break
        R = np.delete(R, h.argmin(), 0)
    out, inn = mesh.inset(R, -over), mesh.inset(R, EDGE)
    A = lambda V: (V[:, 0]*np.roll(V[:, 1], -1)-V[:, 1]*np.roll(V[:, 0], -1)).sum()/2
    if A(inn) < .35*A(R):
        return None
    lift = lambda V: ctr+V[:, :1]*a+V[:, 1:]*b
    O, I, n = lift(out), lift(inn), len(R)
    rows = [(I, np.full(n, 9.), np.zeros((n, 3)))]
    for j in range(n):
        z = (j+1) % n
        e = R[z]-R[j]
        away = unit(e[1]*a-e[0]*b)
        rows.append((np.array([O[j], O[z], I[z], I[j]]), np.array([0, 0, 9., 9.]), np.repeat(away[None], 4, 0)))
    return rows


def even(T, W, least=.4):
    """Is a sheet laid on these triangles without being drawn out into stripes? Its narrowest scale against its widest, by area."""
    a, b = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
    n = np.cross(a, b)
    A = np.linalg.norm(n, axis=1)
    k = A > 1e-6
    if not k.any():
        return True
    a, b, n, A, W = a[k], b[k], n[k]/A[k][:, None], A[k], W[k]
    x = unit(a)
    y = np.cross(n, x)
    E = np.stack([np.stack([(a*x).sum(1), (a*y).sum(1)], 1), np.stack([(b*x).sum(1), (b*y).sum(1)], 1)], 1)
    J = np.linalg.solve(E, np.stack([W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]], 1))
    q = np.linalg.svd(J, compute_uv=False)
    return A[q[:, 1] < least*q[:, 0]].sum() < .15*A.sum()


def built(M, f, lo, hi, step, levels, faces=8000, length=1.35, seed=1, paint=None, drop=None, edge=EDGE, sink=SINK, rough=.018, note=None, flat_within=.05, back=None):
    """Adds the mass to M. paint(course, stone point, middle, normal, chance) -> dict(mat, col, uv=None or f(P, N) -> uv, out). drop(...) -> True leaves a stone out."""
    from stock import mesh
    rng = np.random.default_rng(seed)
    T = skin(f, lo, hi, step, faces)
    rows, sites = cells(T, levels, length, rng)
    trees = {k: cKDTree(c) for k, c in sites.items()}
    stones = {}
    mids = grad(f, np.array([q.mean(0) for _, _, q in rows]))       # one question for the whole mass: a formula is dear by the call, not by the point
    for (k, i, q), g in zip(rows, mids):
        stones.setdefault((k, i), []).append((q, g))
    work = []
    for (k, i), Q in sorted(stones.items()):
        C = sites[k]
        ctr = np.concatenate([q for q, _ in Q]).mean(0)
        nm = unit(sum(g*np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0])) for q, g in Q)+1e-9)
        area = sum(np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0])) for q, _ in Q)
        ch = np.random.default_rng([seed, k+99, i])
        if drop and drop(k, ctr, nm, ch):
            continue
        others = [j for j in trees[k].query_ball_point(C[i], length*2.6) if j != i]
        planes = [(np.array([*(C[i]+C[j])/2, 0]), np.array([*unit(C[i]-C[j]), 0])) for j in others]
        planes += [(np.array([0, 0, levels[k]]), np.array([0, 0, 1.])), (np.array([0, 0, levels[k+1]]), np.array([0, 0, -1.]))]
        pp, vv = np.array([p for p, _ in planes]), np.array([v for _, v in planes])
        pv = (pp*vv).sum(1)
        polys = []
        plain = flat_stone(Q, ctr, nm, flat_within) if flat_within else None
        if plain is not None:
            work.append((k, i, ctr, nm, area, ch, plain))
            continue
        for q, _ in Q:
            n = unit(np.cross(q[1]-q[0], q[2]-q[0]))
            wide = np.sqrt(np.maximum(1-(vv @ n)**2, .02))
            far = lambda X: (X @ vv.T-pv)/wide       # distance to the stone's rim, along its face
            todo, done = [q], []
            for z in np.flatnonzero(far(q).min(0) < edge):
                nxt = []
                for g in todo:
                    a, b = split(g, far(g)[:, z]-edge)
                    nxt += [a] if a is not None else []
                    done += [b] if b is not None else []
                todo = nxt
            for g in todo+done:
                d = np.clip(far(g), 0, None)
                polys.append((g, d.min(1), -vv[d.argmin(1)]))
        work.append((k, i, ctr, nm, area, ch, polys))
    flat = np.concatenate([g for w in work for g, _, _ in w[6]])
    NN_, at, laid = grad(f, flat), 0, 0
    proud = np.clip(f(flat), -.02, .25)       # how far a flattened slab's rim stands off the bent form: it is brought back to it, or its edge shows sky behind it
    for k, i, ctr, nm, area, ch, polys in work:
        look = paint(k, sites[k][i], ctr, nm, ch)
        tilt = ch.normal(0, .012, 2) if area > .15 else np.zeros(2)
        push = look.get("out", 0.)+ch.normal(0, rough)
        off = ch.random(2)
        t1 = unit(np.cross(nm, [0, 0, 1.]) if abs(nm[2]) < .95 else np.array([1., 0, 0]))
        t2 = np.cross(nm, t1)
        for g, m, away in polys:
            N, up = NN_[at:at+len(g)], proud[at:at+len(g)]
            at += len(g)
            w = np.clip(1-m/edge, 0, 1)
            X = g+N*((1-w)*(push+((g-ctr) @ t1)*tilt[0]+((g-ctr) @ t2)*tilt[1])-(sink+up)*w)[:, None]       # a rim is where its neighbour's is, however either face stands
            NN = unit(N*(1-.25*w)[:, None]+away*(.75*w)[:, None])
            ix = [(0, u, u+1) for u in range(1, len(g)-1)]
            own = unit(N.sum(0))
            tries = [mesh.planar(g, look["mat"], q)+off for q in ((nm, own) if own @ nm > .62 else (own,))]
            face = unit(sum(np.cross(g[b]-g[0], g[c]-g[0]) for _, b, c in ix)+1e-12)
            tries.append(mesh.planar(g, look["mat"], face if face @ own > 0 else -face)+off)       # square to the face itself it cannot be drawn out
            # a stone that turns a corner is papered face by face
            if look.get("uv"):
                tries.insert(0, look["uv"](g, N))
            uv = next((q for q in tries if even(g[ix], q[ix])), tries[-1])
            col = np.asarray(look["col"], float)*(1-.42*w)[:, None]
            M.tris(look["mat"], X[ix], uv[ix], np.clip(col[ix], 0, 1), NN[ix])
            laid += len(ix)
    if back:       # a coarse dark skin behind the joints, so no crack lets the sky through
        B = skin(lambda P: f(P)+back[0], lo, hi, step, back[1])
        M.tris(back[2], B, mesh.planar(B.reshape(-1, 3), back[2], np.array([0, 1., 0])), .16)
    if note is not None:
        note.update(stones=len(stones), faces=len(T))
    return laid
