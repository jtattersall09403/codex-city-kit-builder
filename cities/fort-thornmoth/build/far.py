"""Far models: the same builders run with the fine work left out, so outline, walls and roofs stay true. What is under seven metres has none."""
import contextlib, sys
import numpy as np
import coarse
from lite import mesh, parts

MINE = ('masons', 'fittings', 'carpentry', 'rampart', 'crown', 'gates', 'ranges', 'court', 'river', 'outworks')
FINE = ('band', 'quoins', 'corbels', 'bind', 'pennant', 'canes', 'boards', 'rail', 'ring', 'leaf', 'screen', 'pole', 'goods', 'tilt', 'tilted', 'matting', 'roll', 'bench', 'woodpile', 'beam', 'spills', 'stakes', 'fill', 'window')


@contextlib.contextmanager
def mode():
    import props; K = props.kit(); old = []; mods = [sys.modules[k] for k in MINE if k in sys.modules]; from lite import craft, climber
    def swap(o, k, v): old.append((o, k, getattr(o, k))); setattr(o, k, v)
    tall = lambda o: np.ptp(np.asarray(o)[:, 1]) > 3.2; full, cut = parts.panel, parts.opening
    def opening(m, f, o, *a, **q): tall(o) and cut(m, f, o, *a, **q)
    def panel(m, f, mat, holes=(), h0=None, h1=None, s0=None, s1=None, tint=None):
        keep = [o for o in holes if tall(o)]
        if keep: return full(m, f, mat, keep, h0, h1, s0, s1, tint)
        h0, h1, s0, s1 = 0 if h0 is None else h0, f.H if h1 is None else h1, 0 if s0 is None else s0, f.L if s1 is None else s1; P = [f.at(s0, h0), f.at(s1, h0), f.at(s1, h1), f.at(s0, h1)]; m.quad(mat, *P, None, tint(np.array(P)) if callable(tint) else 1.)
    def skin(m, f, holes, tint, mat='bond', step=3.2, rows=()): panel(m, f, mat, holes, tint=tint)
    def trunk(m, a, b, r0, *q, **k):
        if r0 >= .085 and np.linalg.norm(np.subtract(b, a)) > 2.2: m.beam('spar', a, b, 2*r0, 2*r0, .8)
    for o in mods:
        for k in FINE:
            if hasattr(o, k): swap(o, k, lambda *a, **q: None)
        for k, v in (('skin', skin), ('panel', panel), ('opening', opening), ('trunk', trunk)):
            if hasattr(o, k): swap(o, k, v)
    swap(props, 'kit', lambda: K); swap(craft, 'rope', lambda *a, **q: None); swap(climber, 'spill', lambda *a, **q: None); M = mesh.Mesh; box = M.box; swap(M, 'box', lambda self, mat, c, size, *a, **q: box(self, mat, c, size, *a, **q) if max(size) > 1.35 else None)
    try: yield
    finally:
        for o, k, v in reversed(old): setattr(o, k, v)


def cuts(p):
    """{piece: Mesh} for every piece of p over 7 m."""
    import scene
    with mode(): q = scene.assemble(shaded=False, dressed=False)
    out = {}
    for k in sorted({r[0] for r in p.refs}):
        lo, hi = p.pieces[k].bounds()
        if np.ptp(np.stack([lo, hi]), 0).max() <= 7.: continue
        if k.startswith(('Cliff', 'Shore')): m = rock(p.pieces[k])
        elif k in q.pieces: m = coarse.trim(q.pieces[k])
        else: m = coarse.trim(p.pieces[k])
        if not m.count or m.count > .8*p.pieces[k].count: m = coarse.trim(p.pieces[k])
        if m.count: out[k] = shaded(m, p.pieces[k])
    return out


def rock(m):
    import fast_simplification as fs
    q = mesh.Mesh()
    for k, (P, U, C, N) in m.merged().items():
        V, I = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True); v, f = fs.simplify(V.astype('f4'), I.reshape(-1, 3).astype('i4'), target_count=max(60, len(P)//5), agg=8); T = v[f].astype(float); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1); T, n = T[a > 1e-4], n[a > 1e-4]; n /= np.linalg.norm(n, axis=1, keepdims=True); s = (T[..., :1]+T[..., 1:2])/9.; uv = np.concatenate([s-np.floor(s.min(1, keepdims=True)), T[..., 2:]/9.-np.floor((T[..., 2:]/9.).min(1, keepdims=True))], -1); uv /= np.maximum(uv.max((1, 2), keepdims=True), 1.); q.tris(k, T, uv, np.full(T.shape, .8), np.repeat(n[:, None], 3, 1))
    return q


def shaded(m, full):
    """The far model takes its shade from the nearest corner of the full one."""
    from scipy.spatial import cKDTree
    P = np.concatenate([v[0].reshape(-1, 3) for v in full.merged().values()]); C = np.concatenate([v[2].reshape(-1, 3) for v in full.merged().values()]); t = cKDTree(P); out = mesh.Mesh()
    for k, (a, u, c, n) in m.merged().items(): i = t.query(a.reshape(-1, 3))[1]; out.tris(k, a, u, (.5*c+.5*C[i].reshape(c.shape)), n)
    return out
