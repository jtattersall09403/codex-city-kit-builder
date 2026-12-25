"""The last step on every model: a face that a walker would see from behind is turned about, or doubled (kits/core/lite/faces.py). What was found is remembered for each shape it was found on."""
import hashlib
import pickle
import sys

import numpy as np

from stock import HERE, LEAF, mesh


def _sig(P):
    h = hashlib.sha1(b"6")
    for k in sorted(P):
        for m, rows in P[k].parts.items():
            for r in rows:
                h.update(np.ascontiguousarray(r[0], dtype="f4").tobytes())
        h.update(k.encode())
    return h.hexdigest()


def mend(P, refs, eyes, name, skip=(LEAF,), rays=1400, rounds=3):
    """P {key: Mesh} as made; refs (key, x, y, turn, z, scale). Returns the same models with no back showing."""
    from lite import faces
    f = HERE/"draft"/"maps"/f"mended-{name}.pkl"
    sig = _sig(P)
    if f.exists():
        s, parts = pickle.loads(f.read_bytes())
        if s == sig:
            out = {}
            for k, m in P.items():
                q = out[k] = mesh.Mesh()
                q.parts, q.boxes, q.hulls = parts[k], m.boxes, m.hulls
            return out
    q = {}
    for k, m in P.items():
        q[k] = mesh.Mesh()
        q[k].parts, q[k].boxes, q[k].hulls = {a: list(b) for a, b in m.parts.items()}, m.boxes, m.hulls
    n = faces.repair(q, [(k, np.array([x, y, z], float), a, s, k) for k, x, y, a, z, s in refs if k in q], np.array(eyes, float), skip, rays=rays, rounds=rounds, least=1e9)
    n["doubled since"] = 0
    for each in (10, 24):                                    # what chance did not meet is looked for face by face, and given its second side
        T, who = faces.world(q, [(k, np.array([x, y, z], float), a, s, k) for k, x, y, a, z, s in refs if k in q], skip)
        at, i, start = [], 0, {}
        order = [r for r in refs if r[0] in q]
        for j, r in enumerate(order):
            start[j] = i
            i += sum(len(w[0]) for m, rows in q[r[0]].parts.items() if m not in skip for w in rows)
        todo = {}
        for t in faces.backs(T, np.array(eyes, float), each=each):
            j = who[t][0]
            if np.linalg.norm(np.cross(T[t, 1]-T[t, 0], T[t, 2]-T[t, 0])) < .008:
                continue                                     # smaller than a matchbox: nobody sees it missing
            todo.setdefault(order[j][0], set()).add(t-start[j])
        for k, S in todo.items():
            n["doubled since"] += len(S)
            i, S = 0, np.array(sorted(S))
            for m in [m for m in q[k].parts if m not in skip]:
                new = []
                for P_, U, C, N in q[k].parts[m]:
                    w = S[(S >= i) & (S < i+len(P_))]-i
                    i += len(P_)
                    if len(w):
                        n_ = np.cross(P_[w][:, 1]-P_[w][:, 0], P_[w][:, 2]-P_[w][:, 0])
                        n_ /= np.maximum(np.linalg.norm(n_, axis=1), 1e-9)[:, None]
                        new.append((P_[w][:, ::-1]-n_[:, None]*.004, U[w][:, ::-1], np.broadcast_to(C, P_.shape)[w][:, ::-1], -N[w][:, ::-1]))
                q[k].parts[m] = [*q[k].parts[m], *new]
    print("mended", name, dict(n), file=sys.stderr)
    f.write_bytes(pickle.dumps((sig, {k: m.parts for k, m in q.items()})))
    return q
