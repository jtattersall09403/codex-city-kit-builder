"""python cities/ysan/far.py     The far model of every piece of Ysan over 7.3 metres (512 units), for the game to show from other cells.

The figure and the head are meshed again from their own forms, coarse, so the outline is the same one. Tried first: thinning the near model,
which is a thousand separate stones and falls to splinters. Everything else is its solids and its long timbers.
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull

import form
import giant
import head
import models
from stock import SEA, STONE, mesh

OVER = 512/70
WOOD = "TsoIn_timber"


def flat(T, mat):
    """Sheet laid on by each triangle's own facing, at the near model's scale."""
    n = np.abs(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])).argmax(1)[:, None, None]
    return (np.where(n == 0, T[..., [1, 2]], np.where(n == 1, T[..., [0, 2]], T[..., [0, 1]]))/mesh.TILE.get(mat, 1.)).reshape(-1, 2)


def skins():
    """Giant and head from their forms: pale where the mending is thick, sea stone below."""
    out = {}

    def put(name, T):
        M = out.setdefault(name, mesh.Mesh())
        c = T.mean(1)
        pale = (c[:, 2] > 16.5) & (c[:, 0] > 2.5) if name != "Head" else np.zeros(len(T), bool)
        for mat, on in ((STONE, pale), (SEA, ~pale)):
            if on.any():
                M.tris(mat, T[on], flat(T[on], mat), 1.)
    T = form.skin(giant.mass, (-26, -14, -1.4), (19.5, 19, 22.6), .3, 4200)
    c = T.mean(1)
    tail = (c[:, 0] > 7.5) & (c[:, 2] < 6) & (c[:, 1] < 3)
    arm = c[:, 0] < -9.2
    trunk = (c[:, 1] < 2.) & (abs(c[:, 0]) < 10.5) & (c[:, 2] > 4) & ~tail & ~arm
    for name, on in (("GiantTail", tail), ("GiantArm", arm), ("GiantTrunk", trunk), ("GiantLegs", ~(tail | arm | trunk))):
        put(name, T[on])
    put("Head", form.skin(lambda P: np.minimum(head.whole(P), head.eye(P)), (-6, -9.2, -1), (6, 10.2, 9.6), .16, 1500))
    return out


def lumps(P):
    """The separate bodies of a pile of triangles, by the corners they share."""
    _, i = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)
    i = i.reshape(-1, 3)
    n = i.max()+1
    e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]]])
    _, of = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)
    of = of[i[:, 0]]
    return [P[of == k] for k in np.unique(of)]


def timber(M, P, least=2.4):
    """A long pole or beam as four flat sides."""
    Q = P.reshape(-1, 3)
    c = Q.mean(0)
    _, _, ax = np.linalg.svd(Q-c, full_matrices=False)
    lo, hi = ((Q-c) @ ax.T).min(0), ((Q-c) @ ax.T).max(0)
    if hi[0]-lo[0] < least:
        return
    a, b = c+ax[0]*lo[0], c+ax[0]*hi[0]
    M.beam(WOOD, a, b, max(hi[1]-lo[1], .12), max(hi[2]-lo[2], .12))


def plain(m):
    """Solids and long timbers only."""
    M = mesh.Mesh()
    stone = SEA if sum(len(r[0]) for r in m.parts.get(SEA, ())) > sum(len(r[0]) for r in m.parts.get(STONE, ())) else STONE
    P = [r[0] for r in m.parts.get(WOOD, ())]
    if P:
        for q in lumps(np.concatenate(P)):
            timber(M, q)
    wooden = M.count > 200
    for h in m.hulls:
        H = ConvexHull(h)
        T = h[H.simplices]
        flip = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*H.equations[:, :3]).sum(1) < 0
        T[flip] = T[flip][:, ::-1]
        mat = WOOD if wooden else stone
        M.tris(mat, T, flat(T, mat), 1.)
    for x, y, z, w, d, h, a in m.boxes:
        M.box(WOOD if wooden else stone, (x, y, z-h/2), (w, d, h), a, skip="b")
    return M


def pieces():
    out = skins()
    for k, m in models.pieces().items():
        lo, hi = m.bounds()
        if k not in out and max(hi-lo) > OVER and k != "HeadHall":
            out[k] = plain(m)
    return out


if __name__ == "__main__":
    near = models.pieces()
    for k, m in pieces().items():
        lo, hi = m.bounds()
        a, b = near[k].bounds()
        print(f"{k:12} {near[k].count:6} -> {m.count:5}  1/{near[k].count/m.count:.1f}  off by {np.abs(np.r_[lo-a, hi-b]).max():.2f} m, sheets {len(m.merged())}")
