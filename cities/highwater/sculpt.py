"""Living rock cut from a solid: beds that lie one on another, split by two sets of joints, so that every block stands out or back by its own amount, some have
dropped out, and ledges, overhangs and corners are real. For hollows (the cavern, the throat) and for what stands (the shell over the hole).

    F, ax = grid(lo, hi, h)                 # points
    S = beds(P, seed, ...)                  # metres that the rock is worn back at each point
    skin(F, ax, tris, ...)                  # F < 0 is air: corners, faces, how deep each corner lies in a hollow
    lay(M, V, T, col)                       # as triangles of a Mesh, its picture laid flat from the side each face looks to
"""
import numpy as np

from stock import ROCK, unit


def grid(lo, hi, h):
    ax = [np.arange(a, b+h, h, dtype="f4") for a, b in zip(lo, hi)]
    return np.stack(np.meshgrid(*ax, indexing="ij"), -1), ax


def noise(P, seed, wave, octaves=3, gain=.5):
    from lite.rock import _noise
    return _noise(P, seed, wave, octaves, gain).astype("f4")


def beds(P, seed, thick=(.35, 1.1), block=(1.2, 3.4), turn=.5, dip=(.03, -.02), sag=.25, lost=.12, rounded=.16, whole=0.):
    """(own, join): own 0..1, how far each block is worn back (1 and over where it has fallen out); join 0..1, the open line round it."""
    g = np.random.default_rng(seed)
    n = 80
    at = np.cumsum(g.uniform(*thick, n))
    at = at-at[n//2]
    W = noise(P, seed+1, 9., 2)*sag
    z = P[..., 2]+dip[0]*P[..., 0]+dip[1]*P[..., 1]+W
    b = np.clip(np.searchsorted(at, z), 1, n-1)
    lo, hi = at[b-1].astype("f4"), at[b].astype("f4")
    near = np.minimum(z-lo, hi-z)
    under = z-lo
    c, s = np.cos(turn), np.sin(turn)
    u, v = P[..., 0]*c+P[..., 1]*s+.5*W, -P[..., 0]*s*1.0+P[..., 1]*c-.4*W
    key = b.astype(np.int64)
    for q, k in ((u, 0), (v, 1)):
        w = g.uniform(*block, n)[b].astype("f4")
        t = (q+g.uniform(0, 9, n)[b].astype("f4"))/w
        i = np.floor(t)
        f = t-i
        near = np.minimum(near, np.minimum(f, 1-f)*w*1.25)
        key = key*1009+i.astype(np.int64)+500
    H = lambda m: ((np.sin((key % 1000003).astype("f8")*12.9898+m*78.233)*43758.5453) % 1).astype("f4")
    own = H(1)**1.3
    own = own*(1-whole)+whole*(g.random(n)**1.2)[b].astype("f4")      # whole: how much a bed stands out or back as one, a ledge
    own = np.where(H(2) < lost, 1.55, own)
    join = np.clip(1-near/rounded, 0, 1)**2
    return own, join*np.clip(.35+1.2*noise(P, seed+3, 3.1, 2), .1, 1), under


def firm(F, h, thin=.20, shut=.0):
    """Rock without splinters: what is thinner than `thin` metres goes, and, with shut, a hole narrower than that is filled."""
    from scipy.ndimage import distance_transform_edt as edt
    if shut:
        core = edt(F < 0)*h > shut/2                           # where a ball of that size has its middle in air; air that no such ball reaches is filled
        F = np.where((F < 0) & (edt(~core)*h > shut/2+h), .02, F)
    core = edt(F >= 0)*h > thin/2
    stays = edt(~core)*h <= thin/2+h
    return np.where((F >= 0) & ~stays, -.02, F).astype("f4")


def skin(F, ax, tris, keep=None, agg=5):
    """The surface between rock and air. keep(middles) says which faces stay."""
    import fast_simplification as fs
    from skimage.measure import marching_cubes
    from scipy.ndimage import label, map_coordinates
    part, n = label(F < 0)
    if n > 1:                    # a bubble in the rock goes
        F = np.where((part > 0) & (part != np.bincount(part.ravel())[1:].argmax()+1), .1, F)
    part, n = label(F >= 0)
    if n > 1:                    # and so does a stone that hangs by nothing
        F = np.where((part > 0) & (part != np.bincount(part.ravel())[1:].argmax()+1), -.1, F)
    h = float(ax[0][1]-ax[0][0])
    o = np.array([a[0] for a in ax])
    V, T, *_ = marching_cubes(F, 0, spacing=(h,)*3)
    G = np.stack(np.gradient(F, h), -1)
    at = lambda A, p: map_coordinates(A, (p/h).T, order=1, mode="nearest")
    m = V[T].mean(1)
    n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    if (n_*np.stack([at(G[..., i], m) for i in range(3)], -1)).sum() > 0:       # it looks into the air
        T = T[:, ::-1]
    if keep is not None:
        T = T[keep(V[T].mean(1)+o)]
    V, T = fs.simplify(V.astype("f4"), T.astype("i4"), target_count=int(tris), agg=agg)
    V = V.astype(float)
    n_ = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    ok = np.linalg.norm(n_, axis=1) > 1e-6
    T, n_ = T[ok], n_[ok]
    N = np.zeros_like(V)
    np.add.at(N, T.ravel(), np.repeat(n_, 3, 0))
    N = unit(N)
    deep = np.zeros(len(V))
    for d in (.25, .6, 1.2):     # how much rock stands before a corner: hollows and undersides of ledges are dark
        deep += np.clip(1+at(F, V+N*d)/d, 0, 1)/3
    return V+o, T, np.clip(deep, 0, 1), N


def lay(M, V, T, col, metres=4., crease=.72, mat=ROCK, shift=0., flat=.95):
    """flat: how readily a face takes the picture from above; lower, and a ledge in a wall carries the wall's own on, with no seam along it."""
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    u = unit(n)
    order = np.argsort(T.ravel(), kind="stable")
    owner = np.repeat(np.arange(len(T)), 3)[order]
    start = np.searchsorted(T.ravel()[order], np.arange(len(V)+1))
    N = np.zeros((len(T), 3, 3))
    for a, t in enumerate(T):
        for b, v in enumerate(t):
            q = owner[start[v]:start[v+1]]
            N[a, b] = n[q[u[q] @ u[a] > crease]].sum(0)
    axis = np.abs(u*(1, 1, flat)).argmax(1)
    P = V[T]
    uv = np.empty((len(T), 3, 2))
    for a, (x, y) in enumerate(((1, 2), (0, 2), (0, 1))):
        k = axis == a
        uv[k] = np.stack([P[k][..., x], -P[k][..., y]], -1)/metres+a*.37+shift
    M.tris(mat, P, uv, np.clip(col, 0, 1)[T], unit(N))


def shards(M, spots, R, col=.8, mat=ROCK):
    """Broken stone: each a sharp cornered lump of its own. spots: (x, y, z of the ground, size)."""
    from scipy.spatial import ConvexHull
    g = np.random.default_rng(R.randrange(9999))
    for x, y, z, s in spots:
        P = unit(g.normal(0, 1, (9, 3)))*g.uniform(.75, 1.05, (9, 1))*s*.5*np.array([1.15, .9, .62])
        H = ConvexHull(P)
        a = g.uniform(0, 6.28)
        c_, s_ = np.cos(a), np.sin(a)
        T = P[H.simplices]
        n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
        T[(n*H.equations[:, :3]).sum(1) < 0] = T[(n*H.equations[:, :3]).sum(1) < 0][:, ::-1]
        Q = np.stack([T[..., 0]*c_-T[..., 1]*s_+x, T[..., 0]*s_+T[..., 1]*c_+y, T[..., 2]+z+s*.16], -1)
        k = np.abs(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0])).argmax(1)
        ij = np.array([(1, 2), (0, 2), (0, 1)])[k]
        uv = np.stack([np.take_along_axis(Q, ij[:, None, :1].repeat(3, 1), 2)[..., 0], np.take_along_axis(Q, ij[:, None, 1:].repeat(3, 1), 2)[..., 0]], -1)/2.5+g.random(2)
        c = col*g.uniform(.8, 1.15)*np.clip(.55+.6*(Q[..., 2]-z)/max(s*.5, .01), .4, 1.05)
        M.tris(mat, Q, uv, np.clip(c[..., None]*np.array([1., 1., .97]), 0, 1))
