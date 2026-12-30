"""What is bent, woven or cut round, from the shared fibre, timber and goods sheets: for surfaces that no flat call reaches.

    from lite import strand
    strand.wand(m, points, .02, FIBRE, 'bark')                a withy, a pole or a rope along any line, thick or thin along it
    strand.weave(m, P, N, FIBRE, along)                       matting over any grid of points: the wall of a basket room, a bed's lattice
    strand.overhead(m, P, N, FIBRE)                           thatch as it is seen from inside, over any roof's grid
    strand.leaf(m, w, h, WOOD, FIBRE_or_None)                 a round-headed door of split boards, its hinge on the z axis
    strand.cup(m, at, GOODS, 'ware0', r, h)                   a small open cup of your people's ware: 90 triangles, to hang by the dozen

From the root-canopy lane (December 2026). Tried first: `cover.mat`, `cover.boards_over`, `cover.thatch` and `wares.jar`, which lay flat, level, from
outside and at 320 triangles. Grids are P[rows, across, 3] with N the way each corner looks. Metres.
"""
import math

import numpy as np

unit = lambda v: np.asarray(v, float)/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rise(stock, row):
    """Where a row lies up the picture, its lower edge first. A Stock's rows are written from the sheet's TOP and v runs up: taken as they stand, a rope wears the thatch and a mat the reed."""
    a, b = stock.rows[row]
    return 1-b, 1-a


def sheet(m, mat, X, UV, N, col=1.):
    """A grid of corners as faces that look the way their normals do. col: one tone, a colour, one for each row, or (rows, across, 3)."""
    X, UV, N = (np.asarray(q, float) for q in (X, UV, N))
    r, c = X.shape[:2]
    i = np.arange(r*c).reshape(r, c)
    t = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    P, U, M = X.reshape(-1, 3), UV.reshape(-1, 2), N.reshape(-1, 3)
    f = np.cross(P[t[:, 1]]-P[t[:, 0]], P[t[:, 2]]-P[t[:, 0]])
    flip = (f*M[t].sum(1)).sum(1) < 0
    t[flip] = t[flip][:, ::-1]
    C = np.clip(np.asarray(col, float), 0, 1)
    if C.ndim == 3:
        C = C.reshape(-1, 3)[t]
    elif C.ndim == 2:
        C = np.repeat(C[:, None], c, 1).reshape(-1, 3)[t]
    m.tris(mat, P[t], U[t], C, M[t])


def frames(P):
    """Two sides at each point of a line, carried along so that nothing spins."""
    T = unit(np.gradient(P, axis=0))
    a, A = np.array([1., 0, 0] if abs(T[0, 0]) < .8 else [0, 1., 0]), []
    for t in T:
        a = unit(a-t*(a @ t))
        A.append(a)
    A = np.array(A)
    return A, np.cross(T, A)


def wand(m, P, r, stock, row='bark', sides=5, col=1.):
    """A rod along P. row: 'bark' for a withy, a cane or a pole, 'rope' for cord. The row `cane` is woven chair caning: round a rod it reads as plaited hose."""
    P = np.asarray(P, float)
    R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r).astype(float))
    A, B = frames(P)
    th = np.linspace(0, 2*math.pi, sides+1)
    d = A[:, None]*np.cos(th)[None, :, None]+B[:, None]*np.sin(th)[None, :, None]
    v0, v1 = rise(stock, row)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/stock.metres+(P[0, 0]*.37+P[0, 1]*.73)
    UV = np.stack(np.broadcast_arrays(s[:, None], np.linspace(v0+.004, v1-.004, sides+1)[None]), -1)
    sheet(m, stock.mat, P[:, None]+d*R[:, None, None], UV, d, col)


def weave(m, P, N, stock, along, col=1.):
    """One band of matting: its strands run across the grid, `along` metres at each corner of a row. A band is .43 m from its first row to its last."""
    P = np.asarray(P, float)
    v0, v1 = rise(stock, 'mat')
    V = np.linspace(v0+.004, v1-.004, len(P))
    sheet(m, stock.mat, P, np.stack([np.broadcast_to(np.asarray(along, float)/stock.metres, P.shape[:2]), np.broadcast_to(V[:, None], P.shape[:2])], -1), N, col)


def overhead(m, P, N, stock, col=1.):
    """rows go up the slope, columns along the eave: each column of the grid is one breadth of reed."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    v0, v1 = rise(stock, 'thatch')
    up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]/stock.metres
    c = np.asarray(col, float)
    for i in range(P.shape[1]-1):
        U = np.stack([np.repeat(up[:, None]+i*.3, 2, 1), np.broadcast_to(np.array([v0+.006, v1-.006]), (len(P), 2))], -1)
        sheet(m, stock.mat, P[:, i:i+2], U, N[:, i:i+2], c[:, i:i+2] if c.ndim == 3 else c)


def arch(w, h, n=14, square=.62):
    """A round-headed opening as (across, up), from one foot over the top to the other. square: how upright its sides are, 1 for a true half round."""
    a = np.linspace(math.pi, 0, n)
    c, s = np.cos(a), np.sin(a)
    return np.stack([np.sign(c)*abs(c)**square*w/2, abs(s)**.75*h], -1)


def leaf(m, w, h, stock, boards=4, thick=.064, seed=1):
    """Boards upright, each cut to the arch at its head, lying along +x from the hinge at the origin, the outer face to -y."""
    g = np.random.default_rng(seed)
    A, d, x0 = arch(w, h, 25), thick/2, np.linspace(-w/2, w/2, boards+1)
    for i, (a, b) in enumerate(zip(x0, x0[1:])):
        a_, b_ = a+.006, b-.006
        u = np.unique(np.r_[a_, A[(A[:, 0] > a_) & (A[:, 0] < b_), 0], b_])
        top = np.interp(u, A[:, 0], A[:, 1])
        Q = np.array([(a_, .015), (b_, .015)]+[(p, q) for p, q in zip(u[::-1], np.maximum(top[::-1], .3))])
        v0, v1 = rise(stock, f'board{i % 4}')
        uv = np.column_stack([Q[:, 1]/stock.metres+g.random(), np.interp(Q[:, 0], [a_, b_], [v0+.006, v1-.006])])
        t = g.uniform(-.004, .004)
        face = lambda y: np.column_stack([Q[:, 0]+w/2, np.full(len(Q), y), Q[:, 1]])
        m.poly(stock.mat, face(t-d), uv, g.uniform(.75, .95))
        m.poly(stock.mat, face(t+d)[::-1], uv[::-1], g.uniform(.7, .9))
        e0, e1 = rise(stock, 'edge')
        P = face(t)
        for p, q in zip(P, np.roll(P, -1, 0)):
            l = np.linalg.norm(p-q)
            if l > 1e-4:
                m.quad(stock.mat, p-(0, d, 0), q-(0, d, 0), q+(0, d, 0), p+(0, d, 0), [(0, e0+.004), (l/stock.metres, e0+.004), (l/stock.metres, e0+.03), (0, e0+.03)], .5)
    m.solid((w/2, 0, h/2), (w, .08, h))


def cup(m, at, goods, row='ware0', r=.105, h=.16, fill=None, col=1.):
    """at: the middle of its foot. fill: a material that stands in it, a finger under the rim."""
    at = np.asarray(at, float)
    v0, v1 = rise(goods, row)
    a = np.linspace(0, 2*math.pi, 10)
    q, z = np.array([.43, .81, 1., .95, .86, .57, 0])*r, np.array([0, .19, .62, 1., .97, .69, .62])*h
    X = np.stack([at[0]+q[:, None]*np.cos(a), at[1]+q[:, None]*np.sin(a), np.broadcast_to(at[2]+z[:, None], (7, 10))], -1)
    o = np.array([1, 1, 1, 0, -1, -1, 0])[:, None]
    N = unit(np.stack([o*np.cos(a), o*np.sin(a), np.broadcast_to(np.array([-.5, -.2, 0, 1, .3, .6, 1])[:, None], (7, 10))], -1))
    sheet(m, goods.mat, X[:5], np.stack([np.broadcast_to(a/6.28*.6, (5, 10)), np.broadcast_to(np.interp(z[:5], [0, h], [v0+.01, v1-.01])[:, None], (5, 10))], -1), N[:5], col)
    if fill:
        sheet(m, fill, X[4:], X[4:, :, :2]*2, N[4:], 1.)
    else:
        sheet(m, goods.mat, X[4:], np.stack([np.broadcast_to(a/6.28*.6, (3, 10)), np.broadcast_to(np.linspace(v1-.02, v0+.02, 3)[:, None], (3, 10))], -1), N[4:], .6*col)
