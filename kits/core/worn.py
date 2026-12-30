"""Worn things at arm's length: stone with chipped, rounded edges and a dished top, and cloth that hangs.

`dressed(m, mat, p, (w, d, h), uv)` is `Mesh.block` for a stone somebody stands beside: its edges are rolled and knocked, its
faces wave as a chisel leaves them, its top may be worn hollow or cut out as a trough. It costs 150 to 600 triangles where a
block costs 44, so it is for furniture and thresholds, never for walls.

`sheet(m, mat, G, uv0)` draws a grid of points as cloth lit smooth on both sides; `tube` runs a hem or a cord along points.
"""
from math import ceil, cos, pi, sin
import numpy as np


def _wave(r, n=5, lo=3., hi=11.):
    """A smooth random field over space, about -1 to 1."""
    K = np.array([[r.uniform(-1, 1) for _ in range(3)] for _ in range(n)])
    K *= np.array([r.uniform(lo, hi) for _ in range(n)])[:, None] / np.linalg.norm(K, axis=1)[:, None]
    f = np.array([r.uniform(0, 6.3) for _ in range(n)])
    return lambda p: np.sin(np.asarray(p) @ K.T + f).sum(-1) / n * 1.6


def dressed(m, mat, p, size, uv, A=None, r=.03, seg=.11, rough=.006, chips=5, chip=.05, dish=0., hollow=None, taper=0., belly=0., top=True, rgb=None, damp=True, soft=.55):
    """One stone, its foot's centre at p. r: how round its edges are worn. chips: how many knocks along the top edge, chip: how big.
    dish: how deep the top is worn. hollow (wall, depth): the top cut out as a trough. taper: how far each side leans in by the top.
    belly: how far the middle of its height swells. soft: 0 every facet shows, 1 all is smooth."""
    A = np.eye(3) if A is None else np.asarray(A, float)
    R, (w, d, h), p = m.r, size, np.asarray(p, float)
    r = min(r, .24 * min(w, d, h))
    f = _wave(R)
    # round the stone: every side in steps, one step across each corner
    ring = []                                                          # (x share, y share, side)
    rc = (r * 1.1 / w, r * 1.1 / d)
    for s in range(4):
        L = w if s % 2 == 0 else d
        q = rc[s % 2]
        n = max(1, round(L * (1 - 2 * q) / seg / (1.6 if m.thrift else 1)))
        for t in np.linspace(-.5 + q, .5 - q, n + 1):
            ring.append(((t, -.5), (.5, t), (-t, .5), (-.5, -t))[s] + (s,))
    N = len(ring)
    X = np.array([q[:2] for q in ring]); side = [q[2] for q in ring]
    k = max(1, round((h - 1.6 * r) / (seg * 1.5)))
    Zs = [(0., r * .30), (r * .6, 0.)] + [(r * .6 + (h - 1.6 * r) * i / k, 0.) for i in range(1, k + 1)] + [(h - r * .30, r * .32), (h, r * 1.05)]
    if m.thrift:                                                       # the wave of a face is under a centimetre: the normal map's
        Zs = [(0., 0.), (h - r, 0.)] + Zs[-2:]
    edge = len(Zs) - 3                                                 # from here up the stone can be knocked
    knock = []
    for _ in range(chips):
        i = R.randrange(N); knock.append((X[i] * (w, d), chip * R.uniform(.5, 1.25)))
    G = []
    for j, (z, i) in enumerate(Zs):
        q = X * (w - 2 * i - 2 * taper * z / h + 2 * belly * sin(pi * z / h), d - 2 * i - 2 * taper * z / h + 2 * belly * sin(pi * z / h))
        v = np.column_stack((q, np.full(N, z)))
        n = np.array([((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[s] for s in side], float)
        v += n * (f(v) * rough)[:, None]
        if j >= edge:
            for c, a in knock:
                near = np.clip(1 - np.linalg.norm(X * (w, d) - c, axis=1) / (a * 1.7), 0, 1)[:, None]
                v -= near * np.column_stack((X * 2 * a * .55, np.full(N, a * (.12, .42, .30)[j - edge])))
        elif 0 < j:
            v[:, 2] += f(v * 1.7 + 3) * rough * .8
        G.append(v)
    faces = []                                                         # (four points, side letter)
    for j in range(len(G) - 1):
        for i in range(N):
            q = (i + 1) % N
            faces.append(((j, i), (j, q), (j + 1, q), (j + 1, i), 'frbl'[side[i] if side[i] == side[q] else side[i]]))
    if hollow:
        t, e = hollow
        for z, i in ((h - .012, t), (h - .05, t + .02), (h - e, t + .05)):
            v = np.column_stack((X * (w - 2 * i, d - 2 * i), np.full(N, z))); v[:, 2] += f(v * 1.3) * rough * .6
            G.append(v)
        for j in range(len(G) - 4, len(G) - 1):
            for i in range(N):
                q = (i + 1) % N
                faces.append(((j, i), (j, q), (j + 1, q), (j + 1, i), 'u' if j == len(G) - 4 else 'bflr'[side[i]]))
    if top:
        last = G[-1]; c = np.array((0, 0, last[:, 2].mean()))
        steps = max(1, round(min(w, d) / 2 / (seg * 1.5)))
        for s in range(1, steps):
            t = 1 - s / steps
            v = last * (t, t, 1); v[:, 2] = last[:, 2] * t + c[2] * (1 - t) - dish * (1 - t ** 2) + f(v * 1.4) * rough * .5
            G.append(v); j = len(G) - 2
            faces += [((j, i), (j, (i + 1) % N), (j + 1, (i + 1) % N), (j + 1, i), 'u') for i in range(N)]
        c[2] -= dish; G.append(np.repeat(c[None], N, 0)); j = len(G) - 2
        faces += [((j, i), (j, (i + 1) % N), (j + 1, i), 'u') for i in range(N)]
    # light: each corner shares some of its neighbours' slope, and keeps some of its own facet
    P = np.array(G); S = np.zeros_like(P); own = []
    for q in faces:
        a = [P[t] for t in q[:-1]]
        n = np.cross(a[2] - a[0], a[-1] - a[1]) if len(a) == 4 else np.cross(a[1] - a[0], a[2] - a[0])
        own.append(n)
        for t in q[:-1]:
            S[t] += n
    if top:
        S[-1] = S[-1].sum(0)
    unit = lambda v: v / max(np.linalg.norm(v), 1e-12)
    key = R.random(); base = np.ones(3) if rgb is None else np.broadcast_to(np.asarray(rgb, float), 3)
    worn, wet = np.array((1.13, 1.12, 1.08)), np.array((.72, .80, .62))
    for q, n in zip(faces, own):
        if np.linalg.norm(n) < 1e-10:
            continue
        ids, letter = q[:-1], q[-1]
        v = np.array([P[t] for t in ids]); a = unit(n)
        ns = np.array([unit(soft * unit(S[t]) + (1 - soft) * a) for t in ids])
        if letter == 'u':
            W, H, tex = w, d, [(x + w / 2, y + d / 2) for x, y, _ in v]
        else:
            W, H = (w, h) if letter in 'fb' else (d, h)
            tex = [((x if letter in 'fb' else y) + W / 2, min(h, max(0, z))) for x, y, z in v]
        col = [base * (worn if edge <= t[0] <= edge + 2 else 1) * ((wet + (1 - wet) * min(1, P[t][2] / .16)) if damp else 1) for t in ids]
        m.poly(mat, v @ A.T + p, [uv(letter, x, y, W, H, key) for x, y in tex], ns @ A.T, np.array(col))


def sheet(m, mat, G, tex, rgb=(1, 1, 1), under=.62, thick=.005):
    """Cloth from a grid of points, rows from head to hem, with a near and a far face `thick` apart. tex(i, j) gives each point's place on the sheet; rgb may be a grid."""
    G = np.asarray(G, float); C = np.broadcast_to(np.asarray(rgb, float), G.shape)
    n = np.cross(np.gradient(G, axis=1), -np.gradient(G, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    for j in range(G.shape[0] - 1):
        for i in range(G.shape[1] - 1):
            q = ((j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i))
            p = np.array([G[a] for a in q]); N = np.array([n[a] for a in q]); c = np.array([C[a] for a in q]); t = [tex(b, a) for a, b in q]
            if (N @ np.cross(p[1] - p[0], p[2] - p[0])).sum() < 0:
                N = -N
            t = np.array(t); far = p - N * thick
            for k in ([0, 1, 2], [0, 2, 3]):                          # both faces split the same way, or the far one pokes through
                b = k[::-1]
                m.poly(mat, p[k], t[k], N[k], c[k]); m.poly(mat, far[b], t[b], -N[b], c[b] * under)


def tube(m, mat, P, r, tex, sides=5, rgb=1.):
    """A hem, a cord or a tail along points. tex(length, share round) gives its place on the sheet."""
    P = np.asarray(P, float); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
    L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    s = np.cross(D[0], (0, 0, 1) if abs(D[0][2]) < .9 else (1, 0, 0)); rows = []
    for p, d in zip(P, D):
        s = s - d * (s @ d); s /= np.linalg.norm(s); u = np.cross(d, s)
        rows.append([s * cos(2 * pi * i / sides) + u * sin(2 * pi * i / sides) for i in range(sides + 1)])
    for j in range(len(P) - 1):
        for i in range(sides):
            a, b, c, e = rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]
            m.poly(mat, [P[j] + a * r, P[j] + b * r, P[j + 1] + c * r, P[j + 1] + e * r], [tex(L[j], i / sides), tex(L[j], (i + 1) / sides), tex(L[j + 1], (i + 1) / sides), tex(L[j + 1], i / sides)], [a, b, c, e], rgb)
