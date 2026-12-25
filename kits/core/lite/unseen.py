"""Leave out what nobody can ever see: the back of a jar against its wall, the underside of a sack on the street, a beam's end in the masonry.

    from lite import unseen; unseen.drop(p.pieces, p.refs, height, clear=skins.CUTOUT)      # last, after the shading, before the files

A face goes only if, from four points of it and in every direction before it, something stands within `room` metres. No head fits there, so the
picture cannot change from any place at all. A ray that falls counts only if it starts `head` metres over the ground it falls to: below that there
is nobody to look up along it. A line within 12 degrees of the face itself does not count: such a face is a sliver to whoever sees it. A model used more than once keeps a face that any one of its places shows. Collision is not touched.
Only an opaque sheet covers: what stands behind a cut-out (leaves, fallen plaster, a grille) shows through it."""
import numpy as np
from .faces import _dirs, _scene, world

SPOTS = np.array([[1/3, 1/3, 1/3], [.86, .07, .07], [.07, .86, .07], [.07, .07, .86]])
MORE = np.array([[a, b, 8-a-b] for a in range(1, 7) for b in range(1, 8-a)])/8.          # for a face over a tenth of a square metre: a wall is not judged by four points


def hidden(T, ground, near=None, cover=None, room=.55, head=.8, graze=.2, n=90):
    """T: every triangle that stands in the way (m, 3, 3). ground(x, y) -> height. near: which to ask about. cover: which are opaque, all when not given. -> mask over T."""
    T = np.asarray(T, float); S = _scene(T if cover is None else T[cover]); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); u = N/np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; out = np.zeros(len(T), bool); D = _dirs(n)
    left = np.arange(len(T)) if near is None else np.flatnonzero(near)
    big = np.linalg.norm(N, axis=1) > .2
    for j_, w in enumerate((*SPOTS, *MORE)):          # a face seen from one point is asked no more
        keep = [left[~big[left]]] if j_ >= len(SPOTS) else []; left = left[big[left]] if keep else left
        for i in range(0, len(left), 8000):
            k = left[i:i+8000]; c = np.einsum('k,nkj->nj', w, T[k]); v = np.repeat(u[k], n, 0); d = np.tile(D, (len(k), 1)); s = np.sign((d*v).sum(1)); s[s == 0] = 1; g = d*s[:, None]; flat = (g*v).sum(1) < graze; d = g; O = np.repeat(c, n, 0)+v*.004
            h = np.asarray(S.run(O.astype('f4'), d.astype('f4'), query='DISTANCE')).astype(float); ok = (h > room) & ~flat; fall = ok & (d[:, 2] < 0); j = np.flatnonzero(fall)
            if len(j): e = O[j]+d[j]*np.minimum(h[j], 60)[:, None]; ok[j] = O[j, 2]-np.minimum(ground(e[:, 0], e[:, 1]), 1e9) > head
            keep.append(k[~ok.reshape(-1, n).any(1)])
        left = np.concatenate(keep) if keep else left[:0]
    out[left] = True; return out


def drop(pieces, refs, ground, skip=(), clear=(), **k):
    """Takes the hidden faces out of `pieces` in place. skip: sheets left alone (leaves, cloth). clear: the kit's cut-out sheets, which cover nothing; those of `skip` cover nothing either. -> how many faces went, by the first word of the model's name."""
    T, who = world(pieces, refs, ()); T = np.asarray(T, float); mats = np.array([w[1] for w in who]); H = hidden(T, ground, ~np.isin(mats, list(skip)), ~np.isin(mats, [*skip, *clear]), **k); gone = {}; at = 0; seen = {}
    for r in refs:          # the order in which `world` lays them
        for mat, rows in pieces[r[0]].parts.items():
            for i, q in enumerate(rows): h = H[at:at+len(q[0])]; at += len(q[0]); key = (r[0], mat, i); seen[key] = seen[key] & h if key in seen else h
    for (name, mat, i), h in seen.items():
        if h.any(): q = pieces[name].parts[mat][i]; pieces[name].parts[mat][i] = tuple(np.broadcast_to(a, (len(h), 3, np.shape(a)[-1]))[~h] for a in q); w = name.split('_')[0]; gone[w] = gone.get(w, 0)+int(h.sum())
    for name in {r[0] for r in refs}:
        m = pieces[name]
        for mat in list(m.parts):
            m.parts[mat] = [q for q in m.parts[mat] if len(q[0])]
            if not m.parts[mat]: del m.parts[mat]
    return dict(sorted(gone.items(), key=lambda q: -q[1]))
