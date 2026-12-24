"""Wall tops that a hand laid and a hundred wet seasons moved: the parapet's long edges are cut and drawn a few centimetres out of true."""
import numpy as np


def _split(t, limit, z):
    """Every edge longer than `limit` that is asked for is halved, by the edge alone and only near the top, so neighbours stay joined. t: (P, U, C, N), each (n, 3, k)."""
    P = t[0]; e = (np.linalg.norm(np.roll(P, -1, 1)-P, axis=2) > limit) & (np.minimum(P, np.roll(P, -1, 1))[..., 2] > z); k = e.sum(1); out = [[q[k == 0]] for q in t]
    for n in (1, 2, 3):
        i = np.flatnonzero(k == n)
        if not len(i): continue
        # turn each triangle so that its split edges come first (for two: the whole edge last)
        s = np.argmax(e[i], 1) if n == 1 else (np.argmin(e[i], 1)+1) % 3 if n == 2 else np.zeros(len(i), int); ix = (s[:, None]+np.arange(3)) % 3
        for o, q in zip(out, t):
            a, b, c = (q[i, ix[:, j]] for j in range(3)); ab, bc, ca = (a+b)/2, (b+c)/2, (c+a)/2; T = lambda *v: np.stack(v, 1)
            o += [T(a, ab, c), T(ab, b, c)] if n == 1 else [T(ab, b, bc), T(a, ab, bc), T(a, bc, c)] if n == 2 else [T(a, ab, ca), T(ab, b, bc), T(ca, bc, c), T(ab, bc, ca)]
    return tuple(np.concatenate(o) for o in out), bool(k.any())


def tops(m, z0, z1, amount=.045, limit=3.3, skip=('openings', 'leaf', 'cloth', 'gilt', 'wood', 'timber', 'metal')):
    """Between z0, where nothing moves, and z1, the top, in the metres of the mesh."""
    def move(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = np.clip((z-z0)/(z1-z0), 0, 1); a = np.sin(1.31*x+.7*y)+.7*np.sin(2.3*y-1.1*x+1.9)+.5*np.sin(3.7*x+2.9*y+.4); return P+np.stack([0*w, 0*w, w*(a-.6)*amount*.6], -1)          # up and down only, so a break in the lime stays flat on its wall
    for n in [k for k in m.parts if k not in skip]:
        rows = []
        for r in m.parts[n]:
            t = tuple(np.array(np.broadcast_to(q, (*r[0].shape[:2], q.shape[-1])), float) for q in r); hot = t[0][..., 2].max(1) > z0+.02
            if not hot.any(): rows.append(r); continue
            h = tuple(q[hot] for q in t); flat = np.ptp(h[0][..., 2], 1)
            for _ in range(4):
                h, more = _split(h, limit, z0+.45*(z1-z0))
                if not more: break
            h = (move(h[0]), *h[1:]); rows += [tuple(q[~hot] for q in t), h] if (~hot).any() else [h]
        m.parts[n] = rows
    return m
