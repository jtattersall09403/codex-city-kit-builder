"""What stands side by side and wears the same sheets becomes one model: the same triangles, one draw a sheet for the lot of them.

The processor pays for each draw (docs/cost.md), so a street of small lots, each a model of its own with eight sheets, costs more than
its look. `neighbours` joins the pair that saves most draws first, and never past a size the game still drops well when it is out of
the picture. A door, a sign or anything a player uses stays a thing of its own: give `one` only names that nobody opens.
"""
import re
import numpy as np


def _box(m, at, yaw, s):
    lo, hi = (np.asarray(v, float) for v in m.bounds()); q = np.array([(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])])*s; c, n = np.cos(yaw), np.sin(yaw); q = q@np.array([[c, n], [-n, c]])+np.asarray(at, float)[:2]
    return np.r_[q.min(0), q.max(0)]


def neighbours(p, one=(('House_', 'Mark_'), ('Curtain', 'WallPylon'), ('MooringPost',)), wide=34., gap=1.5, triangles=(16000, 5800, 5800), sheets=(14, 9, 9)):
    """Join refs of p in place, each kind of `one` among itself. p.pieces {name: Mesh}, p.refs [(name, at, yaw, scale, owner)]. Returns draws saved."""
    from .mesh import Mesh
    before = sum(len(p.pieces[r[0]].parts) for r in p.refs)
    for kind, most, wear in zip(one, triangles, sheets):
        G = [dict(refs=[r], box=_box(p.pieces[r[0]], *r[1:4]), n=p.pieces[r[0]].count, s=set(p.pieces[r[0]].parts)) for r in p.refs if r[0].startswith(kind)]; near = gap if len(kind) > 1 else wide
        def gain(a, b):
            box = np.r_[np.minimum(a['box'][:2], b['box'][:2]), np.maximum(a['box'][2:], b['box'][2:])]; apart = np.maximum(np.maximum(a['box'][:2], b['box'][:2])-np.minimum(a['box'][2:], b['box'][2:]), 0).max()
            return 0 if (box[2:]-box[:2]).max() > wide or apart > near or a['n']+b['n'] > most or len(a['s'] | b['s']) > wear else len(a['s'] & b['s'])-.02*float((box[2:]-box[:2]).max())
        W = {(i, j): gain(G[i], G[j]) for i in range(len(G)) for j in range(i)}
        while W:
            i, j = max(W, key=W.get)
            if W[i, j] < 1: break
            a, b = G[i], G[j]; G[i] = dict(refs=a['refs']+b['refs'], box=np.r_[np.minimum(a['box'][:2], b['box'][:2]), np.maximum(a['box'][2:], b['box'][2:])], n=a['n']+b['n'], s=a['s'] | b['s']); G[j] = None; W = {k: v for k, v in W.items() if j not in k}
            for k in range(len(G)):
                if k != i and G[k]: W[max(i, k), min(i, k)] = gain(G[i], G[k])
        gone = set(); new = []
        for n, g in enumerate(g for g in G if g and len(g['refs']) > 1):
            R = sorted(g['refs'], key=lambda r: (not r[0].startswith(kind[-1] if kind[0] == 'House_' else kind[0]), r[0])); r0 = R[0]; o = np.asarray(r0[1], float); m = Mesh()
            [m.add(p.pieces[r[0]], np.asarray(r[1], float)-o, r[2], r[3]) for r in R]; name = r0[0] if sum(q[0] == r0[0] for q in p.refs) == 1 else f'{re.sub("[^A-Za-z].*", "", r0[0])}Row{n}'
            gone |= {id(r) for r in R}; new.append((name, m, r0))
        p.refs = [r for r in p.refs if id(r) not in gone]; left = {r[0] for r in p.refs}
        for k in [k for k in p.pieces if k.startswith(kind) and k not in left]: del p.pieces[k]
        for name, m, r in new: p.pieces[name] = m; p.refs.append((name, tuple(r[1]), 0., 1., *r[4:]))
    after = sum(len(p.pieces[r[0]].parts) for r in p.refs); print('joined', before, 'draws ->', after); return before-after
