"""Faces that show a walker their back. The game draws a face from its front alone, so such a face is a hole there.
Made furniture is looked at from all round at three heights; a room from the eye of somebody standing at every spot its floors allow.
Run: python backs.py [pieces] [room ...]     No name: all pieces and all rooms. Writes nothing; ends in an error where something is seen."""
import sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(HERE), str(ROOT/'kits/core')]
import numpy as np
from lite import faces


def stock(m):
    """All triangles of a model and which are single sided: a sheet laid twice, once each way, has no back."""
    T = np.concatenate([q[0] for k, rows in m.parts.items() for q in rows]); K = [k for k, rows in m.parts.items() for q in rows for _ in range(len(q[0]))]
    return T, K


def seen(T, eyes):
    b = faces.backs(T, eyes)
    if not b: return {}
    key = lambda t: tuple(sorted(map(tuple, np.round(t, 3).tolist()))); n = collections.Counter(map(key, T))
    return {i: e for i, e in b.items() if n[key(T[i])] < 2}


def pieces(names=()):
    import furniture; bad = 0
    for k in names or furniture.PIECES:
        T, K = stock(furniture.build(k)); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); mid = (lo+hi)/2; r = np.linalg.norm(hi[:2]-lo[:2])/2+.9; over = furniture.PIECES[k]['kind'] in ('hung', 'over')
        E = np.array([[mid[0]+r*np.cos(a), mid[1]+r*np.sin(a), z] for a in np.linspace(0, 2*np.pi, 24, False) for z in (.5, 1.2, 1.7, 2.6)])
        if furniture.PIECES[k]['kind'] == 'hung': E = E[E[:, 1] < lo[1]] if len(E[E[:, 1] < lo[1]]) else E
        b = seen(T, E); A = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2
        if b: bad += 1; c = collections.Counter(K[i] for i in b); i = max(b, key=lambda i: A[i]); print(f'{k}: {len(b)} of {len(T)}, {sum(A[i] for i in b):.3f} m2', dict(c), 'largest at', T[i].mean(0).round(2).tolist())
    print(len(names or furniture.PIECES), 'pieces', bad, 'show a back'); return bad


def room(k):
    import build, shapely as sh
    c = build.make(build.layout.cells()[k]); T = []; own = []
    for q in c.refs:
        a = q['yaw']; R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for mat, (P, *_) in c.pieces[q['piece']].merged().items():
            if mat in build.palette.CUTOUT: continue
            t = (np.asarray(P).reshape(-1, 3)@R.T*q['scale']+q['at']).reshape(-1, 3, 3); T.append(t); own += [q['piece'].split(k.replace('.', '_'))[-1].strip('_')+':'+mat]*len(t)
    T = np.concatenate(T); E = []
    for r in c.rooms:
        x0, y0, x1, y1 = r.poly.bounds; X, Y = np.meshgrid(np.arange(x0+.35, x1, .8), np.arange(y0+.35, y1, .8)); X, Y = X.ravel(), Y.ravel(); q = sh.contains_xy(r.poly.buffer(-.3), X, Y)
        for h in (1.0, 1.7): E.append(np.stack([X[q]-c.origin[0], Y[q]-c.origin[1], np.full(q.sum(), r.z-c.origin[2]+h)], 1))
    S = faces._scene(T); E = faces.clear(S, T, np.concatenate(E)); b = seen(T, E); A = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; W = collections.defaultdict(lambda: [0, 0., None])
    for i in sorted(b, key=lambda i: -A[i]): w = W[own[i]]; w[0] += 1; w[1] += A[i]; w[2] = w[2] or (T[i].mean(0).round(2).tolist(), E[b[i]].round(2).tolist())
    return k, len(T), dict(W)


def rooms(names=()):
    import build
    from multiprocessing import Pool
    kinds = collections.Counter(); area = collections.Counter(); bad = 0; N = names or list(build.layout.cells())
    with Pool(4) as p:
        for k, n, W in p.imap_unordered(room, N):
            bad += bool(W)
            for o, (m, a, w) in W.items():
                kinds[o] += m; area[o] += a
                if names: print(f'{k:18s} {o:34s} {m:4d} {a:8.3f} m2  at {w[0]} seen from {w[1]}')
    print(len(N), 'interiors', bad, 'show a back'); [print(f'   {o:34s} {kinds[o]:5d} {a:9.2f} m2') for o, a in area.most_common(40)]; return bad


if __name__ == '__main__':
    a = sys.argv[1:]; bad = pieces() if not a or a[0] == 'pieces' and len(a) == 1 else 0
    if a != ['pieces']: bad += rooms(a)
    sys.exit(bool(bad))
