"""Anything fixed to a wall sits on it along its whole back, whatever the wall does: round, leaning, lumpy.

    from lite import seat
    seat.frame(m, made, wall, out)            a frame, shutter, sign or panel `made` flat (a Mesh of its own), bent to the wall and added to m
    d = seat.depths(P, wall, out)             how far before each point the wall stands, for a thing you place yourself (nan over an opening)
    at, lean = seat.on(p, wall, out)          one point and the wall's own way out there, for a bracket, a peg, a lamp, a pipe's clip

`wall` is the wall as it is drawn: its triangles [n,3,3]. Call it when the wall is finished, never on the plan of it. A frame that must stay flat (a sash, a
glazed leaf) goes in a seat: seat.flat gives the one depth at which it touches nowhere less than `sink`; cut the wall back to that plane round the opening.
"""
import numpy as np
from scipy.spatial import cKDTree


def _hits(P, wall, d, far):
    from lite.walked import _scene
    q = _scene(np.asarray(wall, 'f4').reshape(-1, 3, 3)).run(np.asarray(P, 'f4'), np.tile(np.asarray(d, 'f4'), (len(P), 1)), output=1); ok = (q['geomID'] >= 0) & (q['tfar'] <= far); return np.where(ok, q['tfar'], np.nan), np.where(ok, q['primID'].astype(int), -1)


def unit(v): v = np.asarray(v, float); return v/np.linalg.norm(v)


def depths(P, wall, out, before=.6, behind=.5):
    """The wall's face along `out` from each point: above nought where it stands out past the point. nan where there is none near."""
    o = unit(out); P = np.asarray(P, float).reshape(-1, 3); return before-_hits(P+o*before, wall, -o, before+behind)[0]


def on(p, wall, out, before=.6, behind=.5):
    """Where a fitting's foot goes, and the way the wall itself looks there. Refuses a place with no wall."""
    o = unit(out); t, f = _hits(np.asarray(p, float)[None]+o*before, wall, -o, before+behind)
    if f[0] < 0: raise ValueError(f'no wall within {behind} m behind {np.round(p, 2).tolist()}: nothing can be fixed there')
    a, b, c = np.asarray(wall, float).reshape(-1, 3, 3)[f[0]]; n = np.cross(b-a, c-a); n = unit(n); return np.asarray(p, float)+o*(before-t[0]), n if n@o > 0 else -n


def _field(V, wall, o, before, behind, broad):
    """The wall's depth under each point of a frame, carried over its opening from the rim and made even over `broad` metres."""
    d = depths(V, wall, o, before, behind); ok = np.isfinite(d)
    if ok.sum() < 6: raise ValueError('a frame with no wall behind it: give it the finished wall, and the way that wall looks')
    m = np.median(d[ok]); ok &= d > m-.30                                     # deeper than that it is the hole, not the face
    flat = V-np.outer(V@o, o); q, i = np.unique(np.round(flat[ok], 3), axis=0, return_index=True); dq = d[ok][i]; t = cKDTree(q); e, k = t.query(flat, k=min(24, len(q))); e, k = e.reshape(len(V), -1), k.reshape(len(V), -1); w = np.exp(-(e-e[:, :1])**2/broad**2); return (w*dq[k]).sum(1)/w.sum(1)


def frame(m, made, wall, out, sink=.02, before=.6, behind=.5, broad=.06, foot=None):
    """Bends `made` to the wall: each line through it along `out` moves as one, so that its back lies `sink` under the wall's face everywhere and its thickness stays.
    foot: for a door case, a height over what may lie heaped against the wall: below it the legs go straight down."""
    o = unit(out); rows = [(k, r) for k, R in made.parts.items() for r in R if len(r[0])]; V = np.concatenate([np.asarray(r[0], float).reshape(-1, 3) for _, r in rows]); back = (V@o).min(); base = V-np.outer(V@o-back, o); base[:, 2] = base[:, 2] if foot is None else np.maximum(base[:, 2], foot); by = _field(base, wall, o, before, behind, broad)-sink; n = 0
    for k, (P, UV, C, N) in rows: P = np.asarray(P, float); c = P.shape[0]*3; m.parts.setdefault(k, []).append((P+by[n:n+c].reshape(-1, 3)[..., None]*o, UV, C, N)); n += c
    for h in getattr(made, 'hulls', ()): h = np.asarray(h, float); m.hulls.append(h+o*float(np.median(by)))
    for b in getattr(made, 'boxes', ()): b = list(b); b[:3] = (np.asarray(b[:3], float)+o*float(np.median(by))).tolist(); m.boxes.append(tuple(b))
    return m


def flat(made, wall, out, sink=.01, **k):
    """For what cannot bend: (how far to move it along `out`, how much of the wall then stands before its back). Cut the wall back by the second, or set it in a reveal."""
    o = unit(out); V = np.concatenate([np.asarray(r[0], float).reshape(-1, 3) for R in made.parts.values() for r in R]); back = (V@o).min(); d = depths(V-np.outer(V@o-back, o), wall, o, **k); d = d[np.isfinite(d)]; d = d[d > np.median(d)-.30]; return float(d.min()-sink), float(np.ptp(d))


def crumbs(m, least=2.5):
    """Takes out of a skinned body (Clay.skin, Hollow.skin) the small islands that hang in the air beside it: what is left where two hollows nearly met. Call it on the skin alone,
    before anything is added. Returns how many went."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    rows = [(k, i, r) for k, R in m.parts.items() for i, r in enumerate(R) if len(r[0])]
    if not rows: return 0
    T = np.concatenate([np.asarray(r[0], float).reshape(-1, 3, 3) for *_, r in rows]); n = len(T); v = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True)[1].ravel(); c = connected_components(coo_matrix((np.ones(3*n), (np.repeat(np.arange(n), 3), n+v)), (n+v.max()+1,)*2), directed=False)[1][:n]; q = c.max()+1; lo, hi = np.full((q, 3), np.inf), np.full((q, 3), -np.inf)
    i = np.repeat(c, 3); np.minimum.at(lo, i, T.reshape(-1, 3)); np.maximum.at(hi, i, T.reshape(-1, 3)); used = np.unique(c); size = np.linalg.norm(hi-lo, axis=1); small = (size < least) & (np.arange(q) != used[np.argmax(size[used])]); keep = ~small[c]; a = 0
    for k, j, r in rows: w = keep[a:a+len(r[0])]; a += len(r[0]); m.parts[k][j] = r if w.all() else tuple(np.asarray(x)[w] if x is not None and np.ndim(x) and len(x) == len(w) else x for x in r)
    return int(small[used].sum())
