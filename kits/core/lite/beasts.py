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


def fang(m, root, way, long, r, stock, row='bone', bend=(0, 0, 0), flat=.82, sides=10, rings=7, foot=(.42, .27, .15), body=(1., .93, .78), tip=(.92, .80, .60), blunt=0., seed=0):
    """A tooth or a claw that grows out of something: thick at the root, oval, curved by `bend` (metres its point lies off the straight), stained at the foot, worn at the point.
    root: where its foot is, set a third of its thickness deep. blunt: 0 a point, .5 broken off half way. 2 x sides x rings triangles."""
    g = np.random.default_rng(abs(int(seed)))
    root, w, bend = np.asarray(root, float), craft.unit(np.asarray(way, float)), np.asarray(bend, float)
    x = np.cross(w, (0, 1., 0) if abs(w[1]) < .9 else (1., 0, 0))
    x /= np.linalg.norm(x)
    y = np.cross(w, x)
    t = np.linspace(0, 1, rings)**.85
    cut = 1-blunt
    C = root+w*(t*cut*long)[:, None]+bend*((t*cut)**2)[:, None]
    R = r*np.interp(t*cut, [0, .10, .35, .70, .92, 1.], [1.10, 1.02, .86, .50, .17, .02])
    A = np.linspace(0, 2*np.pi, sides+1)
    k = 1+.045*np.cos(3*A+g.uniform(0, 6))+.03*np.cos(5*A+g.uniform(0, 6))
    k[-1] = k[0]
    G = C[:, None]+(R[:, None]*k)[..., None]*(np.cos(A)[None, :, None]*x+flat*np.sin(A)[None, :, None]*y)
    if blunt:          # a ragged stump
        G[-1] += w*(r*.35*np.r_[(q := g.uniform(-1, 1, sides)), q[0]])[:, None]
    tone = np.array([[np.interp(q*cut, [0, .10, .30, .75, 1.], [f, .45*f+.55*b, b, b, e]) for f, b, e in zip(foot, body, tip)] for q in t])
    v = stock.v(row, .05+.9*np.abs((np.arange(sides+1)/sides*2) % 2-1))
    u = g.random()+t*cut*long/stock.metres
    f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-C[0]) < 0
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays(u[:, None], np.asarray(v)[None]), -1), np.broadcast_to(tone[:, None], G.shape).copy(), True, flip=bool(f))
    if blunt:
        o = C[-1]+w*r*.02
        for i in range(sides):
            q = [o, G[-1, i], G[-1, i+1]]
            if np.cross(q[1]-q[0], q[2]-q[0]) @ w < 0:
                q = [q[0], q[2], q[1]]
            m.tris(stock.mat, q, [(u[-1], float(stock.v(row, .5))), (u[-1]+.02, float(stock.v(row, .3))), (u[-1]+.02, float(stock.v(row, .7)))], np.asarray(foot)*1.3)


def lace(m, A, B, N, stock, r=.010, row='rope', zigzag=True, high=None, col=.7, seed=0, sides=5, slack=.25):
    """Cord through two edges: from each hole A[i] up over the gap and down into B[i], and on slantwise to A[i+1]. Every stitch is a raised arch whose ends go down into the skin, no two
    pulled quite alike. N: which way is out, one vector or one a hole. high: how far a stitch stands up."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    N = np.broadcast_to(np.asarray(N, float), A.shape)
    g = np.random.default_rng(abs(int(seed)))
    high = 1.9*r if high is None else high

    def stitch(a, b, n, h):
        L = np.linalg.norm(b-a)
        side = np.cross(n, craft.unit(b-a))*g.uniform(-slack, slack)*L*.35
        P = [a-n*r*1.4, a+(b-a)*.18+n*h, a+(b-a)*.80+n*h+side, b-n*r*1.4]
        craft.rope(m, P, r*g.uniform(.88, 1.12), stock, row, sides=sides, tail=False, col=np.asarray(col)*g.uniform(.8, 1.12))
    for i in range(len(A)):
        stitch(A[i], B[i], N[i], high*g.uniform(.9, 1.3))
        if zigzag and i+1 < len(A):
            stitch(B[i], A[i+1], N[i], high*g.uniform(.7, 1.))


def pelt(m, surface, corners, out, stock, row='scraped', pins=(5, 5, 5, 5), sag=.05, pull=.05, fold=.020, thick=.014, cell=.06, col=1., tone=None, seed=0, back=None, hem=True, eyes=True, down=None, span=(.03, .97)):
    """One skin made fast at its edge and hanging of its own weight: between two holes the edge draws back in a bow, folds run from each hole into the skin, the middle bellies, and the
    edge is a cut edge with its thickness showing.

    surface(a, b): a point; corners: four (a, b) in order round it; pins: how many holes on each side, corner 0 to 1 first; out: which way the seen face looks, a vector or a function
    of a point. sag, pull, fold, thick: metres. tone(P): a colour for each point. down: which way it bellies, else inward. pull may be four, one a side. hem: the edge rolls up a little. span: how much of the row's height it may show (a cloth's
    row ends in its fringe).
    Gives for each of the four sides its holes [n, 3], and for each hole the way out [n, 3]: hand them to `lace`."""
    g = np.random.default_rng(abs(int(seed)))
    K = np.asarray(corners, float)
    S = lambda q: np.asarray(surface(float(q[0]), float(q[1])), float)
    E = [np.linalg.norm(S(K[(i+1) % 4])-S(K[i])) for i in range(4)]
    w, h = max(E[0], E[2]), max(E[1], E[3])
    nu, nt = max(4, round(w/cell)), max(4, round(h/cell))
    U, T = np.meshgrid(np.linspace(0, 1, nu+1), np.linspace(0, 1, nt+1), indexing='ij')
    hole = []          # each in (u, t), and which side
    for side, n in enumerate(pins):
        for i in range(n):
            q = (i+.5)/n+g.uniform(-.12, .12)/n if n > 1 else .5
            q = np.interp(q, [0, 1], [.04, .96])
            hole.append(([(q, 0), (1, q), (1-q, 1), (0, 1-q)][side], side, q))
    bow = [np.zeros_like(U) for _ in range(4)]
    along = (U, T, 1-U, 1-T)
    for side in range(4):
        q = sorted(k for _, s, k in hole if s == side)
        if q:
            q = [0., *q, 1.]
            i = np.clip(np.searchsorted(q, along[side], side='right')-1, 0, len(q)-2)
            q = np.array(q)
            f = (along[side]-q[i])/np.maximum(q[i+1]-q[i], 1e-6)
            bow[side] = np.broadcast_to(pull, 4)[side]*np.sin(np.pi*np.clip(f, 0, 1))**.8*(q[i+1]-q[i])*len(q)*.8
    near = [np.exp(-d/.30) for d in (T*h, (1-U)*w, (1-T)*h, U*w)]
    x = np.clip(U+(bow[3]*near[3]-bow[1]*near[1])/w, 0, 1)
    y = np.clip(T+(bow[0]*near[0]-bow[2]*near[2])/h, 0, 1)
    P = np.array([[S((K[0]*(1-a)+K[1]*a)*(1-b)+(K[3]*(1-a)+K[2]*a)*b) for a, b in zip(p, q)] for p, q in zip(x, y)])

    def normals(P):
        n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
        n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-9)[..., None]
        o = np.asarray(out(P[nu//2, nt//2]) if callable(out) else out, float)
        return n if n[nu//2, nt//2] @ o > 0 else -n
    N = normals(P)
    z = np.zeros_like(U)
    for (a, b), side, _ in hole:          # folds run out from where it is held
        dx, dy = (U-a)*w, (T-b)*h
        r = np.hypot(dx, dy)
        th = np.arctan2(dy, dx)
        z += fold*g.uniform(.6, 1.3)*np.cos(th*g.choice([5, 6, 7])+g.uniform(0, 6))*np.exp(-r/(.30*min(1., min(w, h))+.05))*(1-np.exp(-(r/.07)**2))
        z -= .5*fold*np.exp(-(r/.05)**2)
    for _ in range(3):          # and a few slack ones right across
        a = g.uniform(0, np.pi)
        q = (U-.5)*w*np.cos(a)+(T-.5)*h*np.sin(a)
        z += .45*fold*np.sin(q*g.uniform(7, 15)+g.uniform(0, 6)+1.2*np.sin((U*w-T*h)*3))*(4*U*(1-U)*4*T*(1-T))**.5
    belly = sag*(16*U*(1-U)*T*(1-T))**.7
    P = P+N*z[..., None]+(N*-belly[..., None] if down is None else np.asarray(down, float)*belly[..., None])+N*thick
    N = normals(P)
    if hem:
        lift = np.max([np.exp(-d/.022) for d in (T*h, (1-U)*w, (1-T)*h, U*w)], axis=0)
        P = P+N*(lift*.6*thick*(1+.6*np.sin(U*w*21+T*h*17)))[..., None]
    c = np.broadcast_to(np.asarray(col, float)*np.ones(3), P.shape).copy()
    if tone is not None:
        c *= np.asarray(tone(P.reshape(-1, 3)), float).reshape(*U.shape, -1)
    c *= (1-np.clip(-z/(fold*2.4+1e-9), 0, .42))[..., None]          # the hollows of the folds
    held = np.max([np.exp(-(np.hypot((U-a)*w, (T-b)*h)/.055)**2) for (a, b), *_ in hole], axis=0) if hole else 0*U
    edge = np.min([T*h, (1-U)*w, (1-T)*h, U*w], axis=0)
    c *= (1-.38*held-.28*np.exp(-(edge/.05)**2))[..., None]
    n, size = (nt, h) if w > h else (nu, w)          # the row turns back on a line of the grid, never inside a cell, which would smear it
    tall = stock.tall(row)*(span[1]-span[0])
    turn = max(1, round(tall/(size/n)))
    use = min(1., turn*size/n/tall)
    q = (np.arange(n+1)+int(g.integers(0, 2*turn)))/turn
    v, u0 = np.asarray(stock.v(row, span[0]+(span[1]-span[0])*use*(1-np.abs((q % 2)-1)))), g.random()
    UV = np.stack(np.broadcast_arrays(u0+U*w/stock.metres, v[None]), -1) if w > h else np.stack(np.broadcast_arrays(u0+T*h/stock.metres, v[:, None]), -1)
    f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ N[0, 0] < 0
    m.grid(stock.mat, P, UV, np.clip(c, 0, 1), True, flip=bool(f))
    if back is not None:
        m.grid(stock.mat, P-N*thick*1.5, UV, np.clip(c*back, 0, 1), True, flip=not f)
    loop = [(i, 0) for i in range(nu)]+[(nu, j) for j in range(nt)]+[(i, nt) for i in range(nu, 0, -1)]+[(0, j) for j in range(nt, 0, -1)]
    loop.append(loop[0])
    I, J = np.array(loop).T
    e, n = P[I, J], N[I, J]
    mid = P[nu//2, nt//2]
    way = np.cross(np.gradient(e, axis=0), n)
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
    way *= np.sign(((e-mid)*way).sum(1).mean()) or 1.
    R = np.stack([e, e+way*thick*.55-n*thick*.7, e-n*thick*1.6-way*thick*.2])
    uv = np.stack([UV[I, J], UV[I, J]+.006, UV[I, J]+.012])
    ce = np.stack([c[I, J]*1.25, c[I, J]*1.05, c[I, J]*.45])          # a cut edge is paler than the face
    f = np.cross(R[0, 1]-R[0, 0], R[1, 0]-R[0, 0]) @ way[0] < 0
    m.grid(stock.mat, R, uv, np.clip(ce, 0, 1), True, flip=bool(f))
    H, W = [[] for _ in range(4)], [[] for _ in range(4)]
    for (a, b), side, _ in hole:
        a, b = np.clip(a, .026/w, 1-.026/w), np.clip(b, .026/h, 1-.026/h)
        i, j = min(int(round(a*nu)), nu), min(int(round(b*nt)), nt)
        d = [T*h, (1-U)*w, (1-T)*h, U*w][side]
        k = np.array([(0, 1), (-1, 0), (0, -1), (1, 0)][side])
        i1, j1 = i+k[0]*(1 if d[i, j] < .01 else 0), j+k[1]*(1 if d[i, j] < .01 else 0)
        s = min(1., .030/max(np.linalg.norm(P[i1, j1]-P[i, j]), 1e-6))
        p, n = P[i, j]*(1-s)+P[i1, j1]*s, N[i, j]
        if eyes:          # the hole, stretched by the pull
            q1 = craft.unit(np.cross(n, craft.unit(P[i1, j1]-P[i, j])+1e-9))
            q2 = np.cross(n, q1)
            t = np.linspace(0, 2*np.pi, 6, endpoint=False)
            ring = [p+n*.0025+q1*.011*np.cos(q)+q2*.017*np.sin(q) for q in t]
            if np.cross(ring[1]-ring[0], ring[2]-ring[1]) @ n < 0:
                ring = ring[::-1]
            m.poly(stock.mat, ring, [tuple(UV[i, j])]*6, .05)
        H[side].append(p)
        W[side].append(n)
    return [np.array(q).reshape(-1, 3) for q in H], [np.array(q).reshape(-1, 3) for q in W]


def horn(m, p, way, long, r, stock, row='horn', rise=.22, snap=False, sides=8, rings=12, col=1., seed=0):
    """A horn with its rings of growth standing out, dark at the root and rubbed pale at the point, bent upward by `rise` of its length. p: its root; way: the straight to its point,
    in metres. snap: broken at two thirds. 2 x sides x rings triangles."""
    t = np.linspace(0, .62 if snap else 1., rings)
    way, odd = np.asarray(way, float), np.arange(rings) % 2
    w = craft.unit(way)
    x = craft.unit(np.cross(w, (.1, 1, .2)))
    y = np.cross(w, x)
    C = np.asarray(p, float)+way*t[:, None]+(np.array([0, 0, 1.])-w*w[2])*(long*rise*t**2)[:, None]
    R = r*(1-t)**.8*np.where(odd, 1.07, .93)*(1+.12*np.exp(-t/.08))+.004
    A = np.linspace(0, 2*np.pi, sides+1)
    G = C[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*y)
    c = np.stack([np.interp(t, [0, .15, .7, 1], q) for q in ((.42, .62, .85, 1.), (.36, .55, .78, .95), (.28, .46, .68, .86))], -1)*np.where(odd, 1., .62)[:, None]*np.asarray(col, float)
    v = np.asarray(stock.v(row, .05+.9*np.abs((np.arange(sides+1)/sides*2) % 2-1)))
    f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-C[0]) < 0
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays((t*long/stock.metres+.13*seed)[:, None], v[None]), -1), np.broadcast_to(c[:, None], G.shape).copy(), True, flip=bool(f))
    if snap:
        q = list(G[-1, :-1])
        q = q if np.cross(q[1]-q[0], q[2]-q[1]) @ w > 0 else q[::-1]
        m.poly(stock.mat, q, [(.5+.02*np.cos(a), float(stock.v(row, .5+.4*np.sin(a)))) for a in A[:-1]], .5)


def dipped(m, c, U, V_, N, L, stock, kind="hand", seed=0, row="horn", col=(1., .52, .20)):
    """A hand (fingers down) or foot, half sunk in its board: dipped in sap or wax, one swelling skin over the fingers, pale where it is thin, dark where it ran thick, its drops hanging. U, V_: across and up; N: out of the board."""
    g = np.random.default_rng(abs(int(seed))+77)
    cap = [((0, .34), (0, .06), .155, .125)]          # from, to, radius at each: in lengths of the hand
    if kind == "hand":
        for x0, x1, y1, r in ((-.115, -.26, -.36, .027), (-.045, -.095, -.47, .030), (.030, .065, -.45, .030), (.105, .215, -.35, .027)):
            cap.append(((x0, .0), (x1+g.uniform(-.02, .02), y1+g.uniform(-.03, .03)), r*1.25, r))
        cap.append(((.12, .20), (.33, -.04), .050, .031))
    else:
        cap += [((0, .1), (.02, -.28), .12, .135)]+[((x*.9, -.28), (x, -.42+.05*abs(i)), .045, .038) for i, x in enumerate((-.11, -.05, .01, .07, .12))]
    drops = [(g.uniform(-.22, .22), g.uniform(-.30, .10), g.uniform(.05, .14)) for _ in range(5)]
    for x, y, d in drops:
        cap.append(((x, y), (x+.01, y-d), .018, .024))
    nx, ny = 24, 32
    X, Y = np.meshgrid(np.linspace(-.36, .36, nx+1), np.linspace(-.58, .52, ny+1), indexing="ij")
    f = np.zeros(X.shape)
    for (x0, y0), (x1, y1), r0, r1 in cap:
        dx, dy = x1-x0, y1-y0
        t = np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy), 0, 1)
        r = r0+(r1-r0)*t
        d = np.hypot(X-x0-dx*t, Y-y0-dy*t)
        z = np.sqrt(np.clip(r*r-d*d, 0, None))*(.72 if r0 > .1 else 1.05)-np.clip(d-r, 0, .03)*1.5
        f = np.maximum(f, z)+.012*np.exp(-((f-z)/.018)**2)*((f > 0) | (z > 0))
    keep = np.maximum.reduce([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]]) > .004
    rough = .006*np.sin(X*41+seed)*np.sin(Y*33)+.004*np.sin(X*77-Y*50)
    H = np.where(f > .002, f+rough*np.clip(f/.03, 0, 1), -.012)
    P = np.asarray(c, float)+L*(X[..., None]*U+Y[..., None]*V_+H[..., None]*N)
    G = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    G /= np.maximum(np.linalg.norm(G, axis=-1), 1e-12)[..., None]
    G *= np.sign((G @ N).sum()) or 1
    I, J = np.nonzero(keep)
    q = np.stack([np.stack([I, J], -1), np.stack([I+1, J], -1), np.stack([I+1, J+1], -1), np.stack([I, J+1], -1)], 1)
    e = P[q[:, :, 0], q[:, :, 1]]
    if (np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0])*G[I, J]).sum() < 0:
        q = q[:, ::-1]
    a, b = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 2).T
    thick = np.clip(f/.11, 0, 1)
    tone = np.asarray(col, float)*g.uniform(.72, 1.)
    C = (tone*(.50+.50*(1-thick)**.7)[..., None]) if kind == "hand" else tone*(.35+.5*(1-thick))[..., None]
    uv = np.stack([X*L*.35+.31*(seed % 3)+.2, np.asarray(stock.v(row, np.clip(.40+.2*(Y+.58)/1.1, 0, 1)))], -1)
    m.tris(stock.mat, P[a, b], uv[a, b], np.clip(C[a, b], 0, 1), G[a, b])
