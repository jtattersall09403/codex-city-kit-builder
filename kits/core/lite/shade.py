"""Corner shade and damp into vertex colour: how much sky each corner sees, by rays, for the whole place at once.

Repeated pieces are shaded once, on their own; one-off masses are shaded where they stand among their
neighbours. No image is baked, so it costs seconds and no texture.
"""
import hashlib, math, pickle
from pathlib import Path
import numpy as np


def rays(n=28, seed=1):
    k = np.arange(n)+.5; z = np.sqrt(1-k/n*.94); a = k*2.399963; r = np.sqrt(1-z*z); return np.stack([r*np.cos(a), r*np.sin(a), z], 1)


def openness(scene, P, N, reach=5., n=16, near=.06):
    """Share of the cosine half-sphere clear within reach metres, softened by distance."""
    D = rays(n); up = np.where(np.abs(N[:, 2:3]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); t = np.cross(up, N); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); b = np.cross(N, t); out = np.zeros(len(P), 'f4'); O = (P+N*near).astype('f4')
    for d in D: w = (t*d[0]+b*d[1]+N*d[2]).astype('f4'); h = scene.run(O, w, query='DISTANCE', dists=np.full(len(O), reach, 'f4')); out += np.clip(h/reach, 0, 1)**.7
    return out/n


def risen(scene, P, N, o, reach, near, buried=.10, step=.25, most=6.):
    """A corner of a wall that is buried, under a stair or a bank, sees nothing, and its dark would be drawn out up the wall over the whole of a tall
    triangle. It takes the shade of the first place straight above it, along the face, that is in the open."""
    todo = np.flatnonzero((o < buried) & (np.abs(N[:, 2]) < .5)); up = np.array([0, 0, 1.])-N*N[:, 2:3]; up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9); o = o.copy()
    for h in np.arange(step, most+step/2, step):
        if not len(todo): break
        q = openness(scene, P[todo]+up[todo]*h, N[todo], reach, near=near); free = q >= buried; o[todo[free]] = q[free]; todo = todo[~free]
    return o


def place(pieces, refs, extra=(), low=.5, skip=(), reach=5., store=None, near=.06):
    """Multiply each piece's vertex colour. near: how far off a face it is asked, metres; .06 for buildings, .004 for furniture, whose corners are then also asked a little inside each face, clear of what they are joined to. store: a file that keeps the answers, so only changed pieces are asked again. pieces: {name: Mesh}; refs: (name, at, yaw, scale, owner)."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    uses = {}
    for r in refs: uses[r[0]] = uses.get(r[0], 0)+1
    def tris(m, r=None):
        P = np.concatenate([q[0].reshape(-1, 3) for k, rows in m.parts.items() for q in rows if k not in skip] or [np.zeros((0, 3))])
        if r is not None: c, s = math.cos(r[2]), math.sin(r[2]); P = P*np.broadcast_to(r[3], 3) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+r[1]
        return P.reshape(-1, 3, 3).astype('f4')
    old = pickle.loads(Path(store).read_bytes()) if store and Path(store).exists() else {}; new = {}; S = None; T = [tris(pieces[r[0]], r) for r in refs]+[np.asarray(e, 'f4') for e in extra]; at = {r[0]: r for r in refs}; total = 0
    for k, m in pieces.items():
        if k not in uses: continue
        sig = hashlib.md5(repr((uses[k] == 1 and at[k][1:4], low, reach)+((near,) if near != .06 else ())+(('risen',) if near >= .05 and uses[k] == 1 else ())).encode())
        for mat in m.parts: sig.update(mat.encode()); [sig.update(q[0].astype('f4').tobytes()) for q in m.parts[mat]]
        sig = sig.hexdigest(); known = old.get(sig); new[sig] = known or []; r = at[k] if uses[k] == 1 else None
        if known is None and r is None: sc = EmbreeScene(); g = tris(m); TriangleMesh(sc, g) if len(g) else None
        elif known is None:
            if S is None: S = EmbreeScene(); TriangleMesh(S, np.concatenate([t for t in T if len(t)]))
            sc = S
        if known is None and r is None and not len(g): continue
        turn = iter(known or ())
        for mat, rows in m.parts.items():
            if mat in skip: continue
            for i, (P, U, C, N) in enumerate(rows):
                if known: o = next(turn); rows[i] = (P, U, tone(C, o.astype(float)/255, low, P), N); continue
                p, n = (P if near >= .05 else P*.84+P.mean(1, keepdims=True)*.16).reshape(-1, 3), N.reshape(-1, 3).astype(float)
                if r is not None: c, s = math.cos(r[2]), math.sin(r[2]); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); p = p*np.broadcast_to(r[3], 3) @ M.T+r[1]; n = n @ M.T
                # Shared corners are asked once.
                key, back = np.unique(np.round(np.column_stack((p, n)), 2 if near >= .05 else 3), axis=0, return_inverse=True); o = openness(sc, key[:, :3], key[:, 3:], reach, near=near); o = (risen(sc, key[:, :3], key[:, 3:], o, reach, near) if near >= .05 and r is not None else o)[back.ravel()]; total += len(key)
                o = np.rint(np.clip(o, 0, 1)*255).astype('u1'); new[sig].append(o); rows[i] = (P, U, tone(C, o/255., low, P), N)
    if store: Path(store).write_bytes(pickle.dumps(new))
    return total


def tone(C, o, low, P):
    """Shade is warm: light that reaches a corner has bounced off plaster and earth."""
    return np.clip(C*(low+(1-low)*np.clip(o*1.15, 0, 1)).reshape(P.shape[:2])[..., None]**np.array([.82, 1., 1.16]), 0, 1)
