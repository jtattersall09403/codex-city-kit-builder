"""Bone and hide as builders use them: a bone along any path, and skins sewn in bands over any frame. The sheet is sheets/beast.py.

    S = beast.stock('SrBeast')
    beasts.bone(m, [(0, 0, 0), (.4, 0, 2.), (1.6, 0, 3.4)], [.22, .17, .08], S, 'bone', knob=(1.5, None))
    beasts.hide(m, lambda u, t: point, S, 'scraped', out=lambda u, t: way)          # u along the skins, t up them
"""
import numpy as np

from . import craft


def bone(m, path, radii, stock, row='bone', sides=8, flat=1., knob=(None, None), col=1., seed=0, up=(0, 0, 1), step=None):
    """A bone swept along points, one radius each, its cracks running with it. flat: its width across `up` against its depth (a rib is .55).
    knob: how much wider each end swells into a joint, None for a cut or a tip. About 2 x sides triangles a step."""
    P, R = np.asarray(path, float), np.asarray(radii, float)
    sides += sides % 2                      # the picture is folded at two opposite corners: an odd ring would leave one face with none
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    L = d[-1]
    n = max(2, round(L/(step or max(.35, L/14))))
    s = np.linspace(0, L, n+1)
    for k, e in enumerate(knob):
        if e:
            w = min(.35*L, 2.2*R[-k])
            s = np.unique(np.r_[s, [w*q if k == 0 else L-w*q for q in (.22, .5, 1.)]])
    from scipy.interpolate import PchipInterpolator
    C = PchipInterpolator(d, P)(s) if len(P) > 2 else P[0]+(P[1]-P[0])*(s/L)[:, None]
    r = np.interp(s, d, R)
    for k, e in enumerate(knob):
        if e:
            w = min(.35*L, 2.2*R[-k])
            q = (s if k == 0 else L-s)/w
            r = r*(1+(e-1)*np.interp(q, [0, .22, .5, 1.], [.62, 1., .55, 0.]))
    g = np.random.default_rng(abs(int(seed)))
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.cross(np.asarray(up, float), T)
    bad = np.linalg.norm(x, axis=1) < .15
    x[bad] = np.cross((1., 0, 0) if abs(T[0][0]) < .9 else (0, 1., 0), T[bad]) if bad.any() else x[bad]
    for i in range(1, len(x)):
        if x[i] @ x[i-1] < 0:
            x[i] = -x[i]
    x /= np.linalg.norm(x, axis=1)[:, None]
    y = np.cross(T, x)
    A = np.linspace(0, 2*np.pi, sides+1)
    lump = 1+.05*np.sin(2*A[None]+g.uniform(0, 6))+.05*np.sin(3*A[None]+s[:, None]*2+g.uniform(0, 6))
    G = C[:, None]+(r[:, None]*lump)[..., None]*(flat*np.cos(A)[None, :, None]*x[:, None]+np.sin(A)[None, :, None]*y[:, None])
    v = stock.v(row, .03+.94*np.abs(((np.arange(sides+1)/sides*2)+.0) % 2-1))
    UV = np.stack(np.broadcast_arrays((s/stock.metres+g.random())[:, None], np.asarray(v)[None]), -1)
    shade = np.clip(.80+.20*np.sin(A)[None]*np.ones((len(s), 1)), .55, 1.)[..., None]*np.asarray(col, float)*np.ones(3)
    f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-C[0]) < 0
    m.grid(stock.mat, G, UV, shade, True, flip=bool(f))
    for k, way in ((0, -T[0]), (-1, T[-1])):
        if r[k] < .012:
            continue
        ring, o = G[k, :-1], C[k]+way*(r[k]*.35 if knob[k] else .01)
        for i in range(sides):
            q = [o, ring[i], ring[(i+1) % sides]]
            uv = [(UV[k, i, 0], float(stock.v(row, .5))), (UV[k, i, 0]+.02, float(v[i])), (UV[k, i, 0]+.02, float(v[i+1]))]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ way < 0:
                q, uv = [q[0], q[2], q[1]], [uv[0], uv[2], uv[1]]
            m.tris(stock.mat, q, uv, np.asarray(col, float)*(.85 if knob[k] else .55))
    return C, r


def hide(m, surface, stock, row='scraped', out=(0, 0, 1), col=1., back=.55, seed=0, wide=.5, bands=None, thick=.012, tint=None, vary=.12):
    """Skins sewn edge to edge over a frame. surface(u, t): a point, u 0 to 1 along the skins, t 0 to 1 up them, each a band of the sheet's row.
    back: how dark its inner side is, None for none. tint(points): a colour. 4 triangles for each half metre of a band, inner side in it."""
    S = lambda u, t: np.asarray(surface(float(u), float(t)), float)
    way = (lambda u, t: np.asarray(out(u, t), float)) if callable(out) else (lambda u, t: np.asarray(out, float))
    U0 = np.linspace(0, 1, 25)
    high = np.linalg.norm(np.diff([S(.5, t) for t in np.linspace(0, 1, 13)], axis=0), axis=1).sum()
    long = max(np.linalg.norm(np.diff([S(u, t) for u in U0], axis=0), axis=1).sum() for t in (0., .5, 1.))
    k = bands or max(1, round(high/stock.tall(row)))
    n = max(2, round(long/wide))
    U = np.linspace(0, 1, n+1)
    g = np.random.default_rng(abs(int(seed)))
    for b in range(k):
        t = np.linspace(b/k, (b+1)/k, 3)
        P = np.array([[S(u, q) for u in U] for q in t])
        W = np.array([[way(u, q) for u in U] for q in t])
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
        N *= np.where((N*W).sum(-1) < 0, -1, 1)[..., None]
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
        P = P+N*(np.array([.4, 1.2, .4])[:, None]*thick)[..., None]          # each skin bellies a little between its seams
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[1], axis=0), axis=1))]
        UV = np.stack(np.broadcast_arrays((w/stock.metres+g.random())[None], np.asarray(stock.v(row, np.array([.985, .5, .015])))[:, None]), -1)
        C = g.uniform(1-1.3*vary, 1+.7*vary)*np.asarray(col, float)*np.ones(3)*np.ones((3, n+1, 1))
        if tint is not None:
            C = C*np.asarray(tint(P.reshape(-1, 3)), float).reshape(3, n+1, -1)
        f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ W[0, 0] < 0
        m.grid(stock.mat, P, UV, np.clip(C, 0, 1), True, flip=bool(f))
        if back is not None:
            m.grid(stock.mat, P-N*thick*1.6, UV, np.clip(C*back, 0, 1), True, flip=not f)


def plate(m, P, stock, row='bone', skip=None, out=None, metres=None, col=1., tone=None):
    """A shell of bone over a bent grid of points P[i, j]: a skull, a shoulder blade, a carapace. The cracks run along i. skip(i, j): a cell left open (a socket);
    out(i, j, middle): which way it faces, a vector; col: a tone, or a function of (i, j); tone: a colour for each point of the grid, [i, j, 3], so a stain runs over cells
    with no step between them. 2 triangles a cell; call it again with `out` turned for its inner side."""
    P = np.asarray(P, float)
    va, vb = float(stock.v(row, .06)), float(stock.v(row, .94))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, P.shape[1]//2], axis=0), axis=1))]/stock.metres
    for i in range(P.shape[0]-1):
        for j in range(P.shape[1]-1):
            if skip and skip(i, j):
                continue
            q = [P[i, j], P[i+1, j], P[i+1, j+1], P[i, j+1]]
            a, b = (va, vb) if j % 2 == 0 else (vb, va)          # folded at every other line, so no edge of the row shows
            uv = [(d[i]+j*.037, a), (d[i+1]+j*.037, a), (d[i+1]+j*.037, b), (d[i]+j*.037, b)]
            c = (col(i, j) if callable(col) else col) if tone is None else np.array([tone[i, j], tone[i+1, j], tone[i+1, j+1], tone[i, j+1]], float)
            if out is not None and np.cross(q[1]-q[0], q[3]-q[0]) @ np.asarray(out(i, j, np.mean(q, 0)), float) < 0:
                q, uv, c = q[::-1], uv[::-1], c if tone is None else c[::-1]
            m.quad(stock.mat, *q, uv, c)


def skin(m, P, stock, row='bone', skip=None, out=(0, 0, 1), tone=1., up=1.):
    """One unbroken skin over a bent grid of points P[i, j]: a skull, a coat, a mask. Its light is smooth, and the row runs on over many cells, turned back only where its own width
    is used up, so no cell shows. tone: a colour, or one for each point [i, j, 3]; skip(i, j): a cell left open; out: which way it faces, or a function of a point; up: how much of the row's width to use before it turns."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    a, b = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(a, b)
    N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
    mid = P[n//2, k//2]
    o = np.asarray(out(mid) if callable(out) else out, float)
    s = np.sign(np.nansum([N[i, j] @ (np.asarray(out(P[i, j]) if callable(out) else o, float)) for i in range(0, n, max(1, n//8)) for j in range(0, k, max(1, k//8))])) or 1.
    N *= s
    wide = np.linalg.norm(np.diff(P, axis=1), axis=-1).mean()
    c = max(1, int(round(stock.tall(row)*up*.88/max(wide, 1e-6))))
    w = np.arange(k)/c
    w = 1-np.abs((w % 2)-1)
    v = np.asarray(stock.v(row, .06+.88*w*min(1., c*wide/(stock.tall(row)*.88))), float)
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]/stock.metres
    C = np.broadcast_to(np.asarray(tone, float), P.shape) if np.ndim(tone) else np.full(P.shape, float(tone))
    C = np.clip(C, 0, 1)
    for i in range(n-1):
        for j in range(k-1):
            if skip and skip(i, j):
                continue
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if s < 0:
                q = q[::-1]
            m.quad(stock.mat, *(P[e] for e in q), [(u[e[0]], v[e[1]]) for e in q], np.array([C[e] for e in q]), [N[e] for e in q])


def cutout(m, outline, across, stock, row='eel', col=1., thick=.012, seed=0):
    """One flat piece of skin or shell cut to an outline, both its sides: a split fish, a sole, a shield's face. outline: points in order; across: each one's place over the row, 0 to 1."""
    O = np.asarray(outline, float)
    n = np.cross(O[1]-O[0], O[2]-O[0])
    for k in range(2, len(O)-1):
        if np.linalg.norm(n) > 1e-6:
            break
        n = np.cross(O[k]-O[0], O[k+1]-O[0])
    n = n/max(np.linalg.norm(n), 1e-9)*thick/2
    u0 = np.random.default_rng(abs(int(seed))).random()
    uv = [(u0+np.linalg.norm(p-O[0])/stock.metres, float(stock.v(row, .04+.92*t))) for p, t in zip(O, across)]
    m.poly(stock.mat, O+n, uv, col)
    m.poly(stock.mat, (O-n)[::-1], uv[::-1], col)
