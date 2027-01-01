"""Far cuts: the same builders run with the fine work switched off, so silhouette, walls and roofs stay true.

Skyrim's own far models are about a seventh of the full ones (docs/skyrim-asset-methods.md 2.7).
"""
import contextlib
import numpy as np
from lite import mesh, parts

FINE = ('band', 'fin', 'leaner', 'ringstrip', 'sill', 'board', 'balcony', 'strip', 'rail', 'stub', 'pentice', 'pier', 'finial', 'spiral', 'post', 'spire', 'lintel', 'lattice')
DROP = {'leaf', 'worn', 'cloth', 'relief', 'bark', 'weave'}


@contextlib.contextmanager
def mode():
    """Inside this, houses, landmarks and walls are massed."""
    import harbour, landmarks, nature, props, scene, shell, walls
    old = []; K, N = props.kit(), nature.kit()
    def swap(o, k, v): old.append((o, k, getattr(o, k))); setattr(o, k, v)
    swap(scene, 'FAR', True); swap(props, 'kit', lambda: K); swap(nature, 'kit', lambda: N); M = mesh.Mesh; box, beam, lathe, grid = M.box, M.beam, M.lathe, M.grid
    tall = lambda o: np.ptp(np.asarray(o)[:, 1]) > 3.2; full, cut = parts.panel, parts.opening          # an arch you see sky or a gateway through stays open
    def opening(m, f, o, *a, **q):
        if tall(o): cut(m, f, o, *a, **q)
    def panel(m, f, mat, holes=(), h0=None, h1=None, s0=None, s1=None, tint=None):
        keep = [o for o in holes if tall(o)]
        if keep: return full(m, f, mat, keep, h0, h1, s0, s1, tint)
        h0, h1, s0, s1 = 0 if h0 is None else h0, f.H if h1 is None else h1, 0 if s0 is None else s0, f.L if s1 is None else s1; P = [f.at(s0, h0), f.at(s1, h0), f.at(s1, h1), f.at(s0, h1)]; m.quad(mat, *P, None, tint(np.array(P)) if callable(tint) else 1.)
    for mod in (shell, landmarks, walls, harbour):
        for k in FINE:
            if hasattr(mod, k): swap(mod, k, lambda *a, **q: None)
        if hasattr(mod, 'panel'): swap(mod, 'panel', panel)
        if hasattr(mod, 'walled'): swap(mod, 'walled', lambda m, f, mat, holes=(), cuts=(), tint=None, *a, h0=0., **q: panel(m, f, mat, holes, h0=h0, tint=tint))
        if hasattr(mod, 'opening'): swap(mod, 'opening', opening)
    swap(M, 'box', lambda self, mat, c, size, *a, **q: box(self, mat, c, size, *a, **q) if max(size) > 2. else None)
    swap(M, 'beam', lambda *a, **q: None)
    def far_lathe(self, mat, c, profile, n=12, col=1., *a, **q):
        if max(r for r, _ in profile) < .5: return
        p = np.array(profile, float); keep = np.unique(np.r_[0, np.linspace(0, len(p)-1, min(len(p), 4)).round().astype(int)]); lathe(self, mat, c, [tuple(v) for v in p[keep]], min(n, 6), col if np.ndim(col) == 0 else np.asarray(col)[keep], *a, **q)
    swap(M, 'lathe', far_lathe)
    try: yield
    finally:
        for o, k, v in reversed(old): setattr(o, k, v)


def trim(m, share=.2):
    """Drop what cannot be told at two hundred metres, and bring every triangle's UV inside one repeat for the atlas."""
    q = mesh.Mesh()
    for k, (P, U, C, N) in m.merged().items():
        if k in DROP: continue
        a = np.linalg.norm(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), axis=1)/2; keep = a > .12; P, U, C, N = P[keep], U[keep], C[keep], N[keep]
        if not len(P): continue
        lo = U.min(1, keepdims=True); span = np.maximum((U-lo).max((1, 2), keepdims=True), 1.); base = np.floor(lo) if (span <= 1).all() else lo; V = (U-lo)/span; q.tris(k, P, np.clip(V*.98+.01, 0, 1), C, N)
    return q
