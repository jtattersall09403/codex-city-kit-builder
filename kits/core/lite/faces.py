"""Surfaces that turn their back on the player. The preview draws both sides; a one-sided surface in the game does not.

repair() asks, for every triangle, which side the eye points see. One seen only from
behind is turned round; one seen from both sides gets a second face. check() measures what an eye would still meet.
"""
import math
from collections import Counter
import numpy as np


def _scene(T):
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    S = EmbreeScene(); TriangleMesh(S, T.astype('f4')); return S


def _put(P, r):
    c, s = math.cos(r[2]), math.sin(r[2]); return P*np.broadcast_to(r[3], 3) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]).T+r[1]


def world(pieces, refs, skip):
    T = []; who = []
    for i, r in enumerate(refs):
        for k, rows in pieces[r[0]].parts.items():
            if k not in skip and not k.endswith('+'): T += [_put(q[0], r) for q in rows]; who += [(i, k)]*sum(len(q[0]) for q in rows)
    return np.concatenate(T), who


def strung(rays, T, o, e):
    """How far it is from `o` to the first face either way along `e`; endless where there is none."""
    d = np.array([-np.r_[e, 0], np.r_[e, 0]]); hit = rays.run(np.array([o, o], 'f4'), d.astype('f4')); out = []
    for h, v in zip(hit, d):
        if h < 0: out.append(math.inf); continue
        t = T[h]; q = np.cross(t[1]-t[0], t[2]-t[0]); out.append(float((t[0]-o)@q/(v@q)))
    return out


def _dirs(n):
    i = np.arange(n)+.5; z = 1-2*i/n; a = i*math.pi*(3-math.sqrt(5)); return np.stack([np.cos(a)*np.sqrt(1-z*z), np.sin(a)*np.sqrt(1-z*z), z], 1)


def clear(S, T, eyes, n=48):
    """Eye points that are not inside something."""
    D = _dirs(n); O = np.repeat(eyes, n, 0).astype('f4'); d = np.tile(D, (len(eyes), 1)).astype('f4'); h = S.run(O, d); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); b = (h >= 0) & ((N[np.maximum(h, 0)]*d).sum(1) > 0); return eyes[b.reshape(-1, n).mean(1) < .35]


def outside(T, eyes, most=.12, n=160):
    """The eye points that stand in the open. Ask it of the models as they were made, before `repair`: a point within a wall or a closed
    house meets backs all round it there, and nothing tells it from a street once those have been doubled for its sake."""
    T = np.asarray(T, float); E = np.asarray(eyes, float); S = _scene(T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); D = np.tile(_dirs(n), (len(E), 1)).astype('f4'); h = S.run(np.repeat(E, n, 0).astype('f4'), D)
    b = (h >= 0) & ((N[np.maximum(h, 0)]*D).sum(1) > 0); return E[b.reshape(-1, n).sum(1) <= most*np.maximum((h >= 0).reshape(-1, n).sum(1), 1)]


def _open(S, T, N, n=48, far=40.):
    """Of the rays leaving each side of each triangle, front and back, the share that rises and meets nothing for `far` metres. (Below a
    street there is no land here, and nothing would be met.)"""
    D = _dirs(n); u = N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; got = np.zeros((2, len(T)))
    for i in range(0, len(T), 4000):
        c, v = T[i:i+4000].mean(1), u[i:i+4000]; d = np.tile(D, (len(c), 1)); m = np.repeat(v, n, 0); s = np.sign((d*m).sum(1)); s[s == 0] = 1; O = np.repeat(c, n, 0)+m*(s*.01)[:, None]
        free = S.run(O.astype('f4'), d.astype('f4'), query='DISTANCE') >= far; free &= d[:, 2] > .03
        for j, w in enumerate((s > 0, s < 0)): got[j, i:i+4000] = (free & w).reshape(-1, n).sum(1)/np.maximum(w.reshape(-1, n).sum(1), 1)
    return got


def repair(pieces, refs, eyes, skip=(), rays=1400, rounds=4, least=.05):
    """Turn or double triangles in place, from what the eye points meet. A triangle of `least` square metres or more with open
    air on one side alone, or that no eye point meets, faces its open side: a wall nobody's eye was set before, or one met by an
    eye point inside its own masonry, still has its outside out. Run it last, before the files are written."""
    total = Counter(); g = np.random.default_rng(11); T, who = world(pieces, refs, skip); S = _scene(T); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); E = clear(S, T, np.asarray(eyes, float)); front, back = np.zeros(len(T), int), np.zeros(len(T), int)
    for part in np.array_split(np.tile(E, (rounds, 1)), max(1, rounds*len(E)*rays//400000)):
        O = np.repeat(part, rays, 0).astype('f4'); D = g.normal(size=O.shape); D[:, 2] *= .7; D = (D/np.linalg.norm(D, axis=1)[:, None]).astype('f4'); h = S.run(O, D); q = h >= 0; b = (N[h[q]]*D[q]).sum(1) > 0; back += np.bincount(h[q][b], minlength=len(T)); front += np.bincount(h[q][~b], minlength=len(T))
    big = np.flatnonzero(np.linalg.norm(N, axis=1) > 2*least); f, b = _open(S, T[big], N[big]); unmet = front[big]+back[big] == 0
    # A side the open air reaches, over one shut in, is an outside and is drawn, whatever an eye point within the masonry met.
    out, turn = (f > .1) & (b < .02) | unmet & (f > b+.25), (b > .1) & (f < .02) | unmet & (b > f+.25); front[big[out]] += 9*(front[big[out]] == 0); back[big[turn]] += 9*(back[big[turn]] < 3)
    front[big[f > .1]] += front[big[f > .1]] == 0          # air before its front: somebody may stand further off than any line was thrown, so it is doubled, never turned
    # Every placing of a model has its say: the counts of one model's triangles are added up.
    F = {}; a = 0
    for r in refs:
        n = sum(len(q[0]) for k, rows in pieces[r[0]].parts.items() if k not in skip for q in rows); v = F.setdefault(r[0], np.zeros((2, n), int)); v[0] += front[a:a+n]; v[1] += back[a:a+n]; a += n
    for k, (f, b) in F.items():
        act = np.where((b < 3) | (b < .01*f), 0, np.where(f < 1, 1, 2)); i = 0          # one line in a hundred slips through a joint: that is no back seen
        if not act.any(): continue
        total.update(act[act > 0].tolist()); m = pieces[k]
        for mat in [q for q in m.parts if q not in skip]:
            out = []
            for P, U, C, N_ in m.parts[mat]:
                t = act[i:i+len(P)]; i += len(P)
                if not t.any(): out.append((P, U, C, N_)); continue
                C = np.broadcast_to(C, P.shape); q = t == 1; turn = lambda q: (P[q][:, ::-1], U[q][:, ::-1], C[q][:, ::-1], -N_[q][:, ::-1]); out.append((P[~q], U[~q], C[~q], N_[~q])); [out.append(turn(w)) for w in (q, t == 2) if w.any()]
            m.parts[mat] = [q for q in out if len(q[0])]
    return dict(turned=total[1], doubled=total[2])


def check(pieces, refs, eyes, skip=(), rays=700, show=14):
    """Share of what the eyes meet that is the back of something, and the worst of it."""
    T, who = world(pieces, refs, skip); S = _scene(T); eyes = clear(S, T, np.asarray(eyes, float)); g = np.random.default_rng(3); O = np.repeat(eyes, rays, 0).astype('f4'); D = g.normal(size=O.shape); D[:, 2] *= .6; D = (D/np.linalg.norm(D, axis=1)[:, None]).astype('f4'); h = S.run(O, D); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); ok = h >= 0; back = ok & ((N[np.maximum(h, 0)]*D).sum(1) > 0)
    key = np.sort((np.round(T, 3)*[1, 7, 49]).sum(2), 1); _, inv, n = np.unique(np.round(key, 2), axis=0, return_inverse=True, return_counts=True); back &= n[inv.ravel()[np.maximum(h, 0)]] < 2; C = Counter((refs[who[t][0]][0], who[t][1]) for t in h[back])
    print(len(eyes), 'eyes,', int(ok.sum()), 'hits,', round(100*back.sum()/ok.sum(), 3), 'percent on backs'); [print(' ', v, *k) for k, v in C.most_common(show)]; return float(back.sum()/ok.sum())


def twinned(T):
    """Which triangles have their other side: the same three corners, to a tenth of a millimetre, facing the other way."""
    q = np.round(T*1e4).astype(np.int64); o = np.lexsort((q[..., 2], q[..., 1], q[..., 0]), axis=1); c = np.take_along_axis(q, o[..., None], 1).reshape(len(q), 9)
    odd = np.array([(b-a) % 3 != 1 for a, b in o[:, :2]])                          # which way round the sorted corners run
    _, i = np.unique(c, axis=0, return_inverse=True); i = i.ravel(); n = np.zeros((i.max()+1, 2), bool); n[i, odd.astype(int)] = True
    return n[i, 1-odd.astype(int)]


def backs(T, eyes, **k):
    """THE check. Every one-sided triangle whose back somebody can see: {index of triangle: index of eye}. In the game such a face is not there, and what is behind it, the sky most of all, shows through.
    T: all triangles that stand in the way (n, 3, 3). It looks from the eye at a point of the face and asks what is met first, so a face under an overlay of 2 mm or more
    is hidden, as it is for the player. What it finds is asked again with every face 1 mm out on its own front: of a sheet laid twice, once for each side,
    the side that faces the eye is then met first, however each side is cut into triangles. A triangle whose own other side is laid on it corner for corner
    is closed and never found: along its edge a low ray would pass between the two."""
    T = np.asarray(T, float); found = seen(T, T[:, ::-1], eyes, **k); two = twinned(T); found = np.array(sorted(t for t in found if not two[t]), int)
    if not len(found): return {}
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); T = T+(N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]*.001)[:, None]
    return {int(found[t]): e for t, e in seen(T, T[found][:, ::-1], eyes, **k).items()}


def seen(T, F, eyes, reach=45., least=.004, each=10, seed=3, graze=.03):
    """{index in F: index of an eye that sees its front, past all of T}. Goes face by face, not ray by ray, so a slit a hand wide is found as surely as a missing wall.
    Each face is looked at from the `each` nearest eyes and as many further off, at its middle and two other points, none on its edge."""
    from scipy.spatial import cKDTree
    T = np.asarray(T, float); F = np.asarray(F, float); E = np.asarray(eyes, float); S = _scene(T); g = np.random.default_rng(seed)
    N = np.cross(F[:, 1]-F[:, 0], F[:, 2]-F[:, 0]); L = np.linalg.norm(N, axis=1); go = np.flatnonzero(L/2 > least); N = N/np.maximum(L, 1e-9)[:, None]
    K = cKDTree(E); out = {}; k = min(len(E), each*8)
    for step in range(3):
        go = go[~np.isin(go, list(out))]; w = .85*g.dirichlet((1.2, 1.2, 1.2), len(go))+.05 if step else np.full((len(go), 3), 1/3)
        P = (F[go]*w[..., None]).sum(1)
        for part in np.array_split(np.arange(len(go)), max(1, len(go)*k//6000000)):
            d, i = K.query(P[part], k=k, distance_upper_bound=reach); pick = g.random(d.shape).argsort(1)[:, :each]; near = np.arange(min(each, k))[None].repeat(len(part), 0)
            for c in (near, pick):
                dd, ii = np.take_along_axis(d, c, 1), np.take_along_axis(i, c, 1); r, q = np.nonzero(np.isfinite(dd)); p, e = P[part][r], E[ii[r, q]]; v = e-p; far = np.linalg.norm(v, axis=1); v /= far[:, None]; t = go[part][r]
                ok = (v*N[t]).sum(1) > graze; p, v, far, t, e = p[ok], v[ok], far[ok], t[ok], ii[r, q][ok]
                h = np.asarray(S.run((p+v*far[:, None]).astype('f4'), (-v).astype('f4'), query='DISTANCE')); q = h >= far-.0015          # from the eye: nothing is met before the face itself
                # A ray along the joint of two triangles can slip between them. Look again from three spots a few millimetres off: a real opening is open from all.
                p, t, e = p[q], t[q], e[q]
                for _ in range(3):
                    if not len(e): break
                    o = E[e]+g.uniform(-.006, .006, (len(e), 3)); v = p-o; far = np.linalg.norm(v, axis=1); h = np.asarray(S.run(o.astype('f4'), (v/far[:, None]).astype('f4'), query='DISTANCE')); q = h >= far-.0015; p, t, e = p[q], t[q], e[q]
                for a, b in zip(t, e): out.setdefault(int(a), int(b))
    return out


def sided(T):
    """Which triangles have their other side laid too, on the same three corners."""
    T = np.asarray(T, float); K = np.round(T, 3)@np.array([1., 7.013, 49.07]); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); s = np.sign((N*[1., .137, .0171]).sum(1)) > 0
    _, inv = np.unique(np.sort(K, 1).round(2), axis=0, return_inverse=True); inv = inv.ravel(); a = np.bincount(inv[s], minlength=inv.max()+1) > 0; b = np.bincount(inv[~s], minlength=inv.max()+1) > 0; return (a & b)[inv]


def mend(pieces, refs, eyes, skip=(), rounds=3, graze=.08, **k):
    """What `backs` still finds is put right, in place: a face seen from both its sides is laid twice, one seen from its back alone is turned. `repair`
    throws lines about and misses the small ones, an open basket's inside or the ends of a stack of planks; this asks face by face. Run it after `repair`, given
    eye points from `outside`, and before anything is left out. A face whose front has open air before it is never turned: whoever sees it may stand further off than `seen` looks. -> how many were found each round."""
    found = []
    for _ in range(rounds):
        T, who = world(pieces, refs, skip); B = np.array(sorted(backs(T, eyes, graze=graze, **k)), int); B = B[~sided(T)[B]] if len(B) else B; found.append(len(B))
        if not len(B): break
        both = np.zeros(len(T), bool); both[B[list(seen(T, T[B], eyes, graze=graze, **k))]] = True; both[B[_open(_scene(T), T[B], np.cross(T[B][:, 1]-T[B][:, 0], T[B][:, 2]-T[B][:, 0]))[0] > .1]] = True; bad = np.zeros(len(T), bool); bad[B] = True; act = {}; a = 0
        for r in refs:          # every placing has its say: a face turned for one of them and right for another is laid twice
            n = sum(len(q[0]) for m, rows in pieces[r[0]].parts.items() if m not in skip for q in rows); b, w = bad[a:a+n], both[a:a+n]; a += n; v = act.setdefault(r[0], [np.zeros(n, bool), np.zeros(n, bool), 0]); v[0] |= b; v[1] |= w; v[2] += 1
        for name, (b, w, times) in act.items():
            if not b.any(): continue
            i = 0; m = pieces[name]
            for mat in [q for q in m.parts if q not in skip]:
                out = []
                for P, U, C, N_ in m.parts[mat]:
                    q = b[i:i+len(P)]; keep = ~q | w[i:i+len(P)] | (times > 1); i += len(P); C = np.broadcast_to(C, P.shape)
                    if not q.any(): out.append((P, U, C, N_)); continue
                    out += [x for x in ((P[keep], U[keep], C[keep], N_[keep]), (P[q][:, ::-1], U[q][:, ::-1], C[q][:, ::-1], -N_[q][:, ::-1])) if len(x[0])]
                m.parts[mat] = out
    return found


def seal(pieces, refs, eyes, skip=(), rounds=2, reach=160.):
    """The last pass over a finished place, after `mend`: every one-sided face whose back is still seen, near or from as far as `reach` metres, is laid twice.
    `mend` turns a face about when nobody near it sees its front, and looks no further than 45 m, so the head of a far tower or the end of a pent roof can still
    be turned away from whoever stands in the field; here nothing is turned, only added to. -> how many were found each round."""
    found = []; E = np.asarray(eyes, float); far = E[np.unique(np.floor(E/[14., 14., 20.]).astype(int), axis=0, return_index=True)[1]]          # `backs` asks the nearest few hundred eyes: among ten thousand they are all close by, so the far look has its own, one to a square
    for _ in range(rounds):
        T, who = world(pieces, refs, skip); two = sided(T); bad = np.zeros(len(T), bool); bad[list(backs(T, eyes, graze=.08))] = True; bad[list(backs(T, far, graze=.08, reach=reach, each=60, least=.02))] = True; bad &= ~two; found.append(int(bad.sum())); act = {}; a = 0
        if not bad.any(): break
        for r in refs:
            n = sum(len(q[0]) for k, rows in pieces[r[0]].parts.items() if k not in skip for q in rows); act[r[0]] = act.get(r[0], np.zeros(n, bool)) | bad[a:a+n]; a += n
        for name, b in act.items():
            i = 0; m = pieces[name]
            for mat in [q for q in m.parts if q not in skip]:
                for P, U, C, N_ in list(m.parts[mat]):
                    q = b[i:i+len(P)]; i += len(P)
                    if q.any(): C = np.broadcast_to(C, P.shape); m.parts[mat].append((P[q][:, ::-1], U[q][:, ::-1], C[q][:, ::-1], -N_[q][:, ::-1]))
    return found
