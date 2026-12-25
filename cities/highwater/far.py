"""python cities/highwater/far.py     The far model of every outdoor piece over 7.3 metres (512 units), for the game to show from other cells.

Each is made again from its own form, coarse, so that its outline is the same one. A leaf's ribs are left to its painted under side; its rim, its notch,
its torn places and its lean stay. A far model has no vertex colour in the game.
"""
import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import flower
import home
import leaf
import leaves
import models
import plan
import throat
from stock import FIBRE, HORN, LEAF, MOSS, ROCK, TIMBER, UNDER, mesh
from lite.mesh import TILE

OVER = 512/70
BELOW = ("Cav", "Float", "HoleDark")
I3 = np.eye(3)


def two(M, mat, Q, UV, up, other=None):
    """A grid of points seen from both sides; up: which way its first side looks."""
    for i in range(len(Q)-1):
        for j in range(len(Q[0])-1):
            k = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            f = np.cross(Q[k[2]]-Q[k[0]], Q[k[3]]-Q[k[1]])
            r = [k[0], k[3], k[2], k[1]]
            if f @ up(Q[k[0]]) < 0:
                k, r = r, k
            M.quad(mat, *[Q[q] for q in k], [UV[q] for q in k], 1.)
            M.quad(other or mat, *[Q[q] for q in r], [UV[q] for q in r], 1.)


def one_leaf(n):
    L, M = leaves.make(n), mesh.Mesh()
    s = np.linspace(0, 1, 27)
    F = np.array([0, .36, .72, 1.])
    f, g = np.meshgrid(F, s, indexing="ij")
    xy = L.xy(g, f)
    P = np.concatenate([xy, L.deck(xy)[..., None]], -1)
    for mat, z in ((LEAF, 0.), (UNDER, -leaf.THIN)):
        for i in range(3):
            for j in range(26):
                q = [P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]]
                q = q[1:] if i == 0 else q
                q = [p+(0, 0, z) for p in q]
                if (np.cross(q[1]-q[0], q[2]-q[0])[2] < 0) == (z == 0):
                    q = q[::-1]
                uv = [p[:2]/TILE[mat] for p in q]
                M.tris(mat, q, uv, 1.) if i == 0 else M.quad(mat, *q, uv, 1.)
    O, h = L.outline()
    k = np.r_[0:leaf.FINE+1:4, leaf.FINE+2:len(O):2, 0]
    z = L.deck(O)
    at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O[k], axis=0), axis=1))]
    for a, b, u, w in zip(k, k[1:], at, at[1:]):
        if max(h[a], h[b]) < .12:
            continue
        q = np.array([(*O[a], z[a]-.1), (*O[b], z[b]-.1), (*O[b], z[b]+h[b]), (*O[a], z[a]+h[a])])
        t = O[b]-O[a]
        if np.cross(q[1]-q[0], q[2]-q[0])[:2] @ (t[1], -t[0]) < 0:
            q, (u, w) = q[[1, 0, 3, 2]], (w, u)
        uv = [(u/3, 0), (w/3, 0), (w/3, .3), (u/3, .3)]
        M.quad(UNDER, *q, uv, 1.)
        M.quad(LEAF, *q[::-1], uv[::-1], 1.)
    return leaf.carry(M, leaves.lean(n), (*leaves.AT[n], leaves.MID.get(n, leaves.DECK)))


def lumps(P):
    """The separate bodies of a pile of triangles, by the corners they share."""
    _, i = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    i = i.reshape(-1, 3)
    e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]]])
    _, of = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (i.max()+1,)*2), directed=False)
    return [P[of[i[:, 0]] == k] for k in np.unique(of[i[:, 0]])]


def timbers(M, near, least):
    """Its long poles, four flat sides each."""
    for P in lumps(np.concatenate([r[0] for r in near.parts[TIMBER]])):
        Q = P.reshape(-1, 3)
        c = Q.mean(0)
        ax = np.linalg.svd(Q-c, full_matrices=False)[2]
        lo, hi = ((Q-c) @ ax.T).min(0), ((Q-c) @ ax.T).max(0)
        if hi[0]-lo[0] > least:
            w = max(hi[1]-lo[1], .05)
            a, b = c+ax[0]*lo[0], c+ax[0]*hi[0]
            R = np.array([ax[0], ax[1], np.cross(ax[0], ax[1])])
            for i in range(4):
                n, m = [(R[1], R[2]), (R[2], -R[1]), (-R[1], -R[2]), (-R[2], R[1])][i]
                q = [a+(n-m)*w/2, a+(n+m)*w/2, b+(n+m)*w/2, b+(n-m)*w/2]
                if np.cross(q[1]-q[0], q[2]-q[0]) @ n < 0:
                    q = q[::-1]
                M.quad(TIMBER, *q, [(0, .02), (0, .1), (1, .1), (1, .02)], 1.)


def boat(near):
    """The tilt and its poles: what shows over the rim. The boat itself is held and has its own."""
    M = mesh.Mesh()
    timbers(M, near, 1.2)
    P = np.concatenate([r[0] for r in near.parts[FIBRE]]).reshape(-1, 3)
    P = P[P[:, 2] > home.EAVE-.4]
    x0, x1 = P[:, 0].min(), P[:, 0].max()
    e = np.abs(P[:, 1]).max()
    for s in (-1, 1):
        Q = np.array([[(x, s*e*t, home.RIDGE+.10-(home.RIDGE-home.EAVE+.30)*t-.07*math.sin(math.pi*t)) for x in (x0, x1)] for t in (0, .5, 1.)])
        UV = np.array([[(x/2, .3+.2*t) for x in (x0, x1)] for t in (0, .5, 1.)])
        two(M, FIBRE, Q, UV, lambda p: np.array([0, 0, 1.]))
    return M


def whole_flower():
    """The same petals, thin and coarse."""
    M, own, thread, solids, mend = mesh.Mesh(), flower.petal, flower.thread, flower.solids, flower.mend

    def petal(_, a, spine, half, R, **k):
        P = own(mesh.Mesh(), a, spine, half, R, **k)
        r, c = len(P)-1, len(P[0])-1
        i, j = sorted({0, round(r*.35), round(r*.7), r}), sorted({0, round(c/2), c})
        if r < 8:
            return P              # the small scales at their feet are not seen from there
        mat, x0, x1 = flower.CELL[k.get("cell", "outside")]
        UV = np.array([[(x0+.02+(x1-x0-.04)*q/c, .01+.98*p/r) for q in j] for p in i])
        two(M, mat, P[np.ix_(i, j)], UV, lambda p: np.array([p[0], p[1], .5]))
    try:
        flower.petal, flower.thread, flower.solids, flower.mend = petal, lambda *a, **k: None, lambda *a: None, lambda *a: None
        flower.shell()
    finally:
        flower.petal, flower.thread, flower.solids, flower.mend = own, thread, solids, mend
    return M


def moss(near):
    """Every fifth lock, twice as wide, one piece long."""
    M = mesh.Mesh()
    P, UV = (np.concatenate([r[i] for r in near.parts[MOSS]]) for i in (0, 1))
    P, UV = P.reshape(-1, 18, 3), UV.reshape(-1, 18, 2)       # a lock is three quads
    for p, uv in list(zip(P, UV))[::5]:
        a, b, c, d = p[0], p[1], p[14], p[17]
        m, w = (a+b)/2, (b-a)*.9
        n = (c+d)/2
        two(M, MOSS, np.array([[m-w, m+w], [n-w, n+w]]), np.array([[uv[0], uv[1]], [uv[17], uv[14]]]), lambda p: np.array([p[0], p[1], .3]))
    return M


def stalk(near):
    """Six sides, five rings, measured from the near one's own skin at five heights."""
    M = mesh.Mesh()
    P = np.concatenate([r[0] for r in near.parts[HORN]]).reshape(-1, 3)
    lo, hi = P[:, 2].min(), P[:, 2].max()
    rings = []
    for t in (0, .28, .52, .76, 1.):
        z = lo+(hi-lo)*t
        q = P[np.argsort(np.abs(P[:, 2]-z))[:70]]
        c = np.median(q[:, :2], 0)
        r = np.median(np.linalg.norm(q[:, :2]-c, axis=1))
        rings.append([(c[0]+r*math.cos(a), c[1]+r*math.sin(a), z) for a in np.arange(6)*math.tau/6])
    for A, B in zip(np.array(rings), np.array(rings)[1:]):
        c = A.mean(0)
        for j in range(6):
            q = [A[j], A[(j+1) % 6], B[(j+1) % 6], B[j]]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ (q[0]-c) < 0:
                q = q[::-1]
            M.quad(HORN, *q, [(0, j/12), (0, (j+1)/12), (1, (j+1)/12), (1, j/12)], 1.)
    return M


def pieces():
    out = {}
    for k, m in models.pieces().items():
        lo, hi = m.bounds()
        if (max(hi-lo) < OVER and not k.startswith("Stalk")) or k.startswith(BELOW):
            continue
        if k.startswith("Leaf"):
            out[k] = leaf.carry(one_leaf(int(k[4:])), I3, -np.array(plan.origin(k)))
        elif k.startswith("Stalk"):
            out[k] = stalk(m)
        elif k == "Flower":
            out[k] = whole_flower()
        elif k.startswith("Treads"):
            continue                 # too thin to be seen from where far models are drawn
        elif k == "Moss9":
            out[k] = moss(m)
        elif k == "BoatBed":
            out[k] = boat(m)
        elif k == "Hole":
            out[k] = throat.far()
        else:
            out[k] = mesh.Mesh()
            timbers(out[k], m, 1.5)
    return out


if __name__ == "__main__":
    near = models.pieces()
    for k, m in pieces().items():
        lo, hi = m.bounds()
        a, b = near[k].bounds()
        print(f"{k:9} {near[k].count:5} -> {m.count:4}  1/{near[k].count/m.count:.1f}  off by {np.abs(np.r_[lo-a, hi-b]).max():.2f} m, sheets {len(m.merged())}")
