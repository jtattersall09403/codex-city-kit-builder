"""A room's inside as several models of at most LIMIT triangles, all placed at the room's own origin: the game then draws only those in view.

trim: what nobody can see goes first: faces that have nothing but rock or wood before them within arm's reach (lite/unseen.py), and the outer faces of the
shell, which look out into the rock. cut: by halves across the longest side until each part is small enough. The collision goes with the part that it stands in."""
import numpy as np

from lite import mesh, unseen
from lite.faces import _dirs, _scene

LIMIT = 6000


def _all(ms):
    return np.concatenate([r[0] for m in ms for rows in m.parts.values() for r in rows]).astype(float)


def _keep(m, mask):
    out, i = mesh.Mesh(), 0
    for mat, rows in m.parts.items():
        for r in rows:
            k = mask[i:i+len(r[0])]
            i += len(r[0])
            if k.any():
                out.parts.setdefault(mat, []).append(tuple(np.broadcast_to(v, (len(k), 3, np.shape(v)[-1]))[k] for v in r))
    out.boxes, out.hulls = list(m.boxes), list(m.hulls)
    return out


def trim(P, eyes, clear=("CbFibre", "MgLeaf")):
    """P: models that stand at the room's origin. eyes: where people stand. Returns them without what no eye meets, and how many faces went."""
    T = _all(P.values())
    mats = np.array([k for m in P.values() for k, rows in m.parts.items() for r in rows for _ in range(len(r[0]))])
    solid = ~np.isin(mats, clear)
    gone = unseen.hidden(T, lambda x, y: np.full(len(x), T[..., 2].min()-9.), cover=solid)
    S, D = _scene(T), _dirs(60)
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    C, out = T.mean(1)+n*.004, np.zeros(len(T), bool)
    for i in range(0, len(T), 8000):
        c, v = np.repeat(C[i:i+8000], 60, 0), np.repeat(n[i:i+8000], 60, 0)
        d = np.tile(D, (len(c)//60, 1))
        s = np.sign((d*v).sum(1))
        d = d*np.where(s == 0, 1, s)[:, None]
        h = np.asarray(S.run(c.astype("f4"), d.astype("f4"), query="DISTANCE"))
        out[i:i+8000] = (h > 1e3).reshape(-1, 60).mean(1) > .5
    k = np.flatnonzero(out)
    for e in eyes:                                          # a way out that somebody can look up along is no outside
        if not len(k):
            break
        d = np.asarray(e, float)[:3]-C[k]
        L = np.linalg.norm(d, axis=1)
        h = np.asarray(S.run(C[k].astype("f4"), (d/L[:, None]).astype("f4"), query="DISTANCE"))
        see = ((d*n[k]).sum(1) > 0) & (h > L-.02)
        out[k[see]] = False
        k = k[~see]
    gone |= out
    R, i = {}, 0
    for name, m in P.items():
        R[name] = _keep(m, ~gone[i:i+m.count])
        i += m.count
    return R, int(gone.sum())


def cut(name, m):
    if m.count <= LIMIT:
        return {name: m}
    C = _all([m]).mean(1)
    todo, done = [np.arange(len(C))], []
    while todo:
        k = todo.pop()
        if len(k) <= LIMIT:
            done.append(k)
            continue
        ax = int(np.argmax(np.ptp(C[k], axis=0)))
        o = k[np.argsort(C[k, ax], kind="stable")]
        parts = -(-len(k)//LIMIT)
        at = len(k)*(parts//2)//parts                       # so that the last halves come out full
        todo += [o[at:], o[:at]]
    out = {}
    mid = [C[k].mean(0) for k in done]
    for i, k in enumerate(done):
        q = np.zeros(len(C), bool)
        q[k] = True
        p = out[f"{name}{i+1}"] = _keep(m, q)
        p.boxes, p.hulls = [], []
    near = lambda c: out[f"{name}{int(np.argmin([np.linalg.norm(c-q) for q in mid]))+1}"]
    for b in m.boxes:
        near(np.asarray(b[:3], float)).boxes.append(b)
    for h in m.hulls:
        near(np.asarray(h, float).mean(0)).hulls.append(h)
    return out


def room(P, eyes, apart=()):
    """Every model of a room, trimmed and cut. apart: leaves of doors, which stay whole."""
    R, n = trim({k: m for k, m in P.items() if k not in apart}, eyes)
    out = {}
    for k, m in R.items():
        out.update(cut(k, m))
    out.update({k: P[k] for k in apart if k in P})
    return out
