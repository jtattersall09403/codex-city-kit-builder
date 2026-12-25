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


def look(T, eyes, points=5, each=8, seed=3, agree=3, least=.0008):
    """What the eyes meet first: (triangles met from the front, {triangle met from behind: eye}). Looks from the eye to points of each triangle, so a face hidden a hair
    under another is not counted; a ray in a thousand slips through the seam of two faces, so three have to agree. A sheet laid twice has no back."""
    T = np.asarray(T, float); E = np.asarray(eyes, float); S = faces._scene(T); g = np.random.default_rng(seed); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(N, axis=1)/2; go = np.flatnonzero(A > least)
    from scipy.spatial import cKDTree
    K = cKDTree(E); n = min(each, len(E)); front = np.zeros(len(T), bool); back = {}; hits = np.zeros(len(T), int)
    for part in np.array_split(go, max(1, len(go)*points*2*n//3000000)):
        w = g.dirichlet((1., 1., 1.), (len(part), points)); w[:, 0] = 1/3; P = np.einsum('ijk,ikl->ijl', w, T[part]).reshape(-1, 3); t = np.repeat(part, points); near = K.query(P, k=n)[1].reshape(len(P), n); e = np.concatenate([near, g.integers(0, len(E), (len(P), n))], 1)
        O = E[e].reshape(-1, 3); V = np.repeat(P, 2*n, 0)-O; h = S.run(O.astype('f4'), V.astype('f4')); q = h == np.repeat(t, 2*n); h, V, e = h[q], V[q], e.reshape(-1)[q]; s = (N[h]*V).sum(1)/(2*A[h]*np.linalg.norm(V, axis=1)); front[h[s < -.02]] = True
        np.add.at(hits, h[s > .02], 1)
        for a, b in zip(h[s > .02].tolist(), e[s > .02].tolist()): back.setdefault(a, b)
    back = {i: e for i, e in back.items() if hits[i] >= agree}
    if back: key = lambda t: tuple(sorted(map(tuple, np.round(t, 3).tolist()))); two = collections.Counter(map(key, T)); back = {i: e for i, e in back.items() if two[key(T[i])] < 2}
    return front, back


def seen(T, eyes, **k): return look(T, eyes, **k)[1]


def round_(T, wall=False, hung=False):
    """Eyes all round a piece, from near the floor to a gallery above; from the room's side alone where it stands on a wall."""
    P = T.reshape(-1, 3); lo, hi = P.min(0), P.max(0); mid = (lo+hi)/2; r = np.linalg.norm(hi[:2]-lo[:2])/2; Z = [.5, 1.2, 1.7, 2.6, 4.5]+([lo[2]-1., lo[2]-.3] if hung else [])
    E = np.array([[mid[0]+(r+d)*np.cos(a), mid[1]+(r+d)*np.sin(a), z] for d in (.2, .5, 1.6) for a in np.linspace(0, 2*np.pi, 24, False) for z in Z]+[[mid[0]+(r+1)*np.cos(a), mid[1]+(r+1)*np.sin(a), lo[2]+t*(hi[2]-lo[2])] for a in np.linspace(0, 2*np.pi, 24, False) for t in (.25, .75)])
    X = np.arange(lo[0]-.3, hi[0]+.31, .35); Y = np.arange(lo[1]-.3, hi[1]+.31, .35); edge = [(x, y) for x in X for y in Y]; E = np.concatenate([E, [[x, y, z] for x, y in edge for z in Z]])
    S = faces._scene(T); E = faces.clear(S, T, E)
    if wall: q = wall*E[:, 1] > .08; E = E[q]
    return E


ROUNDS = 7


def acts(T, eyes, go=0):
    """For each triangle: 0 as it is, 1 turn it about, 2 lay it twice, once each way. The points looked at differ from go to go, and only the first go turns."""
    f, b = look(T, eyes, points=9, seed=11+go, agree=2); a = np.zeros(len(T), int)
    for i in b: a[i] = 2 if go or f[i] else 1
    return a


def mend(m, act):
    """Does it to a model, material by material in the order of its parts. The normals follow the side that is drawn."""
    i = 0
    for k, rows in m.parts.items():
        out = []
        for P, U, C, N in rows:
            t = act[i:i+len(P)]; i += len(P); out.append((P[t != 1], U[t != 1], C[t != 1], N[t != 1])) if (t != 1).any() else None
            if t.any():
                q = t > 0; P2, N2 = P[q][:, ::-1], N[q][:, ::-1]; G = np.cross(P2[:, 1]-P2[:, 0], P2[:, 2]-P2[:, 0]); s = np.sign((N2*G[:, None]).sum(2)); out.append((P2, U[q][:, ::-1], C[q][:, ::-1], N2*np.where(s < 0, -1., 1.)[..., None]))
        m.parts[k] = out
    return m


def right(m, eyes):
    """Mends a model by itself until nothing of it shows its back."""
    quiet = 0
    for go in range(ROUNDS):
        a = acts(stock(m)[0], eyes, go); quiet = quiet+1 if not a.any() else 0
        if quiet == 2: break
        mend(m, a)
    return m


def bare(m, eyes, goes=4):
    """Leaves out what no eye meets from any side: the insides of joints, what a cushion lies on, the wall side of a hanging."""
    T, _ = stock(m); met = np.zeros(len(T), bool); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); T = T+(N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]*.0004)[:, None]          # of a sheet laid twice, each eye meets the one that faces it: both stay
    for go in range(goes):
        f, b = look(T, eyes, points=12, each=10, seed=31+go, agree=1, least=1e-6); met |= f; met[list(b)] = True
    i = 0
    for k, rows in m.parts.items():
        out = []
        for q in rows: t = met[i:i+len(q[0])]; i += len(q[0]); out.append(tuple(v[t] for v in q)) if t.any() else None
        m.parts[k] = out
    m.parts = {k: v for k, v in m.parts.items() if v}; return m


def furniture_eyes(T, kind): return round_(T, wall=-1 if kind == 'hung' else False, hung=kind in ('hung', 'over'))


def room_eyes(c):
    import shapely as sh
    E = []
    for r in c.rooms:
        x0, y0, x1, y1 = r.poly.bounds; X, Y = np.meshgrid(np.arange(x0+.35, x1, .8), np.arange(y0+.35, y1, .8)); X, Y = X.ravel(), Y.ravel(); q = sh.contains_xy(r.poly.buffer(-.3), X, Y)
        for h in (1.0, 1.7): E.append(np.stack([X[q]-c.origin[0], Y[q]-c.origin[1], np.full(q.sum(), r.z-c.origin[2]+h)], 1))
    return np.concatenate(E)


def laid(c):
    """Every triangle of a room where it stands, and whose it is: (T, [piece:sheet], cut-out or not)."""
    import palette
    T = []; own = []; cut = []
    for q in c.refs:
        a = q['yaw']; R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        for mat, rows in c.pieces[q['piece']].parts.items():
            for P, *_ in rows: t = (P.reshape(-1, 3)@R.T*q['scale']+q['at']).reshape(-1, 3, 3); T.append(t); own += [(q['piece'], mat)]*len(t); cut += [mat in palette.CUTOUT]*len(t)
    return np.concatenate(T), own, np.array(cut)


def dress(c):
    """The last step of a room's making: whatever a walker would see from behind is turned about, or laid twice where both its sides are seen.
    A piece that many houses share is judged by itself, from all round it, so that it comes out the same in every house."""
    n = {}
    for q in c.refs: n[q['piece']] = n.get(q['piece'], 0)+1
    ids = tuple(r.id.replace('.', '_')+'_' for r in c.rooms); mine = lambda p: p.startswith(ids)
    for p in n:
        if mine(p): continue
        m = c.pieces[p]; look_ = lambda T: round_(T, hung=T[..., 2].min() > .2 or T[..., 2].min() < -.1); close(right(m, look_(stock(m)[0])), look_)
    quiet = 0
    for go in range(ROUNDS):
        T, own, cut = laid(c); S = faces._scene(T); a = acts(T, faces.clear(S, T, room_eyes(c)), go); a[cut] = 0; i = 0
        for q in c.refs:
            m = c.pieces[q['piece']]; k = sum(len(r[0]) for rows in m.parts.values() for r in rows); t = a[i:i+k]; i += k
            if mine(q['piece']) and n[q['piece']] == 1 and t.any(): mend(m, t)
        quiet = quiet+1 if not a.any() else 0
        if quiet == 2: break
    for go in range(3):
        T, own, cut = laid(c); S = faces._scene(T); h = [i for i in holes(T, faces.clear(S, T, room_eyes(c))) if not cut[i]]; a = np.zeros(len(T), int); a[h] = 2; i = 0
        for q in c.refs:
            m = c.pieces[q['piece']]; k = sum(len(r[0]) for rows in m.parts.values() for r in rows); t = a[i:i+k]; i += k
            if mine(q['piece']) and n[q['piece']] == 1 and t.any(): mend(m, t)
        if not h: break
    return c


def holes(T, eyes, b=None, least=3e-4):
    """{triangle: (square metres of its back an eye truly meets, that eye)}, of those the shared check names. That check sets every face out by a millimetre to tell the two
    sides of a doubled sheet apart, so along a bevelled edge it names slivers nobody can see; here the faces it names are looked at closely, a fifth of a millimetre out."""
    b = faces.backs(T, eyes) if b is None else b; T = np.asarray(T, float); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); A = np.linalg.norm(N, axis=1)/2; N = N/np.maximum(2*A, 1e-12)[:, None]; F = T+N[:, None]*.0002; S = faces._scene(F); g = np.random.default_rng(1); out = {}
    if b:
        key = lambda t: tuple(sorted(map(tuple, np.round(t, 4).tolist()))); two = collections.defaultdict(list); [two[key(T[i])].append(i) for i in range(len(T))]
        b = {i: e for i, e in b.items() if not any((N[i]*N[j]).sum() < -.99 for j in two[key(T[i])])}          # its own other side is there
    I = np.array(sorted(b), int); m = 200
    for at in np.array_split(I, max(1, len(I)//300)) if len(I) else []:
        E = np.stack([eyes[[b[i] for i in at]]]+[eyes[g.integers(0, len(eyes), len(at))] for _ in range(11)], 1); w = g.dirichlet((1., 1., 1.), (len(at), m)); P = np.einsum('ijk,ikl->ijl', w, F[at]); O = np.repeat(E[:, :, None], m, 2); V = P[:, None]-O
        h = S.run(O.reshape(-1, 3).astype('f4'), V.reshape(-1, 3).astype('f4')).reshape(V.shape[:3]); q = (h == at[:, None, None]) & ((V*N[at][:, None, None]).sum(3) > .1*np.linalg.norm(V, axis=3));          # edge on, nobody sees a face at all
        f = q.mean(2); j = f.argmax(1); a = A[at]*f.max(1)
        for i, x, e in zip(at, a, E[np.arange(len(at)), j]):
            if x > least: out[int(i)] = (float(x), e)
    return out


def close(m, eyes, goes=5):
    """The last look, after everything unseen is left out: what holes() still finds is laid twice. eyes(T) gives the eyes for the model as it then is."""
    for go in range(goes):
        T, _ = stock(m); h = holes(T, eyes(T))
        if not h: break
        a = np.zeros(len(T), int); a[list(h)] = 2; mend(m, a)
    return m


def off(T, E, d=.05):
    """The eyes that stand off what they look at: the game draws nothing nearer than its near plane, so an eye a centimetre from a seam is nobody's."""
    from scipy.spatial import cKDTree
    n = np.clip(np.ceil(np.linalg.norm(T-np.roll(T, 1, 1), axis=2).max(1)/(d/2)), 1, 60).astype(int); P = []
    for k in np.unique(n): w = np.array([(i, j, k-i-j) for i in range(k+1) for j in range(k+1-i)])/k; P.append(np.einsum('wv,tvc->twc', w, T[n == k]).reshape(-1, 3))
    return E[cKDTree(np.concatenate(P)).query(E)[0] > d]


def pieces(names=()):
    import furniture; bad = 0
    for k in names or furniture.PIECES:
        T, K = stock(furniture.build(k)); b = holes(T, off(T, furniture_eyes(T, furniture.PIECES[k]['kind'])))
        if b: a = sum(x for x, _ in b.values()); bad += a > .01; c = collections.Counter(K[i] for i in b); i = max(b, key=lambda i: b[i][0]); print(f'{k}: {len(b)} of {len(T)}, {1e4*a:.0f} cm2', dict(c), 'largest', round(1e4*b[i][0]), 'at', T[i].mean(0).round(2).tolist(), 'seen from', b[i][1].round(2).tolist())
    print(len(names or furniture.PIECES), 'pieces', bad, "show more of a back than slivers"); return bad


def room(k):
    import build
    c = build.make(build.layout.cells()[k]); T, own, cut = laid(c); S = faces._scene(T); E = faces.clear(S, T, room_eyes(c)); b = {i: v for i, v in holes(T, E).items() if not cut[i]}; W = collections.defaultdict(lambda: [0, 0., None])
    for i in sorted(b, key=lambda i: -b[i][0]): w = W[':'.join(own[i])]; w[0] += 1; w[1] += b[i][0]; w[2] = w[2] or (T[i].mean(0).round(2).tolist(), b[i][1].round(2).tolist())
    return k, len(T), dict(W), [r.id.replace('.', '_')+'_' for r in c.rooms]


def AREA(k): import build; return sum(r.poly.area for r in build.layout.cells()[k].rooms)


def rooms(names=()):
    import build
    from multiprocessing import Pool
    kinds = collections.Counter(); area = collections.Counter(); bad = 0; N = names or list(build.layout.cells())
    with Pool(4) as p:
        for k, n, W, ids in p.imap_unordered(room, N):
            bad += sum(a for m, a, w in W.values()) > max(.15, .0002*AREA(k))          # less than that is slivers: a hall ten times a house has ten times the edges
            for o, (m, a, w) in W.items():
                q = next((o[len(i):] for i in ids if o.startswith(i)), o); kinds[q] += m; area[q] += a
                if names: print(f'{k:18s} {o:34s} {m:4d} {a:8.3f} m2  at {w[0]} seen from {w[1]}')
    print(len(N), 'interiors', bad, "show more of a back than slivers"); [print(f'   {o:34s} {kinds[o]:5d} {a:9.2f} m2') for o, a in area.most_common(40)]; return bad


if __name__ == '__main__':
    a = sys.argv[1:]; bad = pieces() if not a or a[0] == 'pieces' and len(a) == 1 else 0
    if a != ['pieces']: bad += rooms(a)
    sys.exit(bool(bad))
