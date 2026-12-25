"""Where a person on the ground sees the back of a rock: a face drawn from one side only, looked at from the other, is a hole in the game.

    python backs.py          # after scene.py: square metres of open back seen from the ground, for each piece, and from where most is seen
"""
import math, pickle, sys
import numpy as np
from kit import *
from lite.walked import _drop, _scene


def placed(q, land):
    """Every triangle that stands in the scene, its piece's name, and the land last."""
    T, names = [], []
    for n, at, yaw, s, *_ in q['refs']:
        c, d = math.cos(yaw), math.sin(yaw); R = np.array([[c, d, 0], [-d, c, 0], [0, 0, 1.]]); s = np.array(s, float)
        for mat, v in q['pieces'][n].items():
            if mat in ('leaf', 'openings'): continue
            t = (np.asarray(v[0]).reshape(-1, 3, 3)*s)@R+np.array(at); T.append(t); names += [n]*len(t)
    g = np.asarray(land['land'][0]).reshape(-1, 3, 3); return np.concatenate(T+[g]), np.array(names+['land']*len(g))


def seen(q, land, box=(-300., -75., -165., 15.), step=2., reach=32.):
    T, names = placed(q, land); S = _scene(T); X, Y = np.meshgrid(np.arange(box[0], box[2], step), np.arange(box[1], box[3], step)); P = np.column_stack((X.ravel(), Y.ravel(), np.full(X.size, 80.)))
    d, i = _drop(S, P, 200.); ok = (i >= 0) & (80-d > .2); ok[ok] = np.char.find(names[i[ok]].astype(str), 'land') == 0; E = P[ok]; E[:, 2] = 80-d[ok]+1.65          # eyes over open ground
    k = np.flatnonzero(np.char.find(names.astype(str), 'Cliff') == 0); t = T[k]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); a = np.linalg.norm(n, axis=1)/2; n /= np.maximum(2*a, 1e-9)[:, None]
    W = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); W /= W.sum(1, keepdims=True); C = np.einsum('wj,tjk->twk', W, t); hit = np.zeros((len(t), 4), bool); far = {}
    key = np.sort(np.round(t, 2).view([('', float)]*3)[..., 0], axis=1); _, w_, c_ = np.unique(key, axis=0, return_inverse=True, return_counts=True); one = c_[w_.ravel()] == 1          # faces.repair draws a face on both sides where it was seen from behind
    for e in E:
        v = C-e; r = np.linalg.norm(v, axis=2); f = one[:, None] & (r < reach) & ((v*n[:, None]).sum(2) > .02*r)
        if not f.any(): continue
        u = v[f]/r[f][:, None]; h = S.run(np.tile(e.astype('f4'), (len(u), 1)), u.astype('f4'), output=1); g = np.zeros_like(f); g[f] = (h['geomID'] >= 0) & (h['tfar'] > r[f]-.02); hit |= g
        w = np.where(g, a[:, None]/4*(v*n[:, None]).sum(2)/np.maximum(r, .5)**3, 0).sum(1)
        for m in np.unique(names[k][w > 0]): b = float(w[names[k] == m].sum()); far[m] = max(far.get(m, (0, None)), (b, tuple(e.round(1).tolist())))
    return {m: (float((a[:, None]/4*hit)[names[k] == m].sum()), *far[m]) for m in far}


if __name__ == '__main__':
    import hill
    got = seen(pickle.loads((WORK/'scene.pkl').read_bytes()), hill.landmesh().merged())
    for m, (a, w, e) in sorted(got.items(), key=lambda v: -v[1][1]): print(f'{m:16} {a:6.2f} m2 of its back seen; most from {e}, {100*w/(2*math.pi):.2f} % of the view')
    print('no rock shows its back') if not got else None
