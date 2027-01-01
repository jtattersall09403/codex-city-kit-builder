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


def hide(m, surface, stock, row='scraped', out=(0, 0, 1), col=1., back=.55, seed=0, wide=.5, bands=None, thick=.012, tint=None, vary=.12, sewn=None, fine=1):
    """Skins sewn edge to edge over a frame. surface(u, t): a point, u 0 to 1 along the skins, t 0 to 1 up them, each a band of the sheet's row.
    back: how dark its inner side is, None for none. tint(points): a colour. 4 triangles for each half metre of a band, inner side in it.
    sewn(A, B, N): called for each seam between two skins with the points along both its edges and the way out, to lay real stitches on it. fine: into how many strips each band is cut, so that it bellies and lies slack."""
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
        t = np.linspace(b/k, (b+1)/k, 2*fine+1)
        P = np.array([[S(u, q) for u in U] for q in t])
        W = np.array([[way(u, q) for u in U] for q in t])
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
        N *= np.where((N*W).sum(-1) < 0, -1, 1)[..., None]
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
        P = P+N*((np.array([.4, 1.2, .4]) if fine == 1 else .4+.8*np.sin(np.linspace(0, np.pi, 2*fine+1))**.6)[:, None]*thick*(1 if fine == 1 else 1+.5*np.sin(U*long*5.3+b*2+seed)*np.sin(np.linspace(0, np.pi, 2*fine+1))[:, None]))[..., None]          # each skin bellies a little between its seams
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[1], axis=0), axis=1))]
        UV = np.stack(np.broadcast_arrays((w/stock.metres+g.random())[None], np.asarray(stock.v(row, np.linspace(.985, .015, 2*fine+1)))[:, None]), -1)
        C = g.uniform(1-1.3*vary, 1+.7*vary)*np.asarray(col, float)*np.ones(3)*np.ones((2*fine+1, n+1, 1))
        if tint is not None:
            C = C*np.asarray(tint(P.reshape(-1, 3)), float).reshape(2*fine+1, n+1, -1)
        f = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ W[0, 0] < 0
        m.grid(stock.mat, P, UV, np.clip(C, 0, 1), True, flip=bool(f))
        if back is not None:
            m.grid(stock.mat, P-N*thick*1.6, UV, np.clip(C*back, 0, 1), True, flip=not f)
        if sewn is not None and b+1 < k:
            sewn(P[-1], P[-1], N[-1])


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


def skin(m, P, stock, row='bone', skip=None, out=(0, 0, 1), tone=1., up=1., even=False):
    """One unbroken skin over a bent grid of points P[i, j]: a skull, a coat, a mask. Its light is smooth, and the row runs on over many cells, turned back only where its own width
    is used up, so no cell shows. tone: a colour, or one for each point [i, j, 3]; skip(i, j): a cell left open; out: which way it faces, or a function of a point; up: how much of the row's width to use before it turns.
    even: the row is laid by the length of each line of points, not by their mean, and turns back cell by cell: for a grid whose cells differ much, where the mean would draw the grain out."""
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
    if even:
        from scipy.ndimage import gaussian_filter1d as soft
        Q = soft(soft(P, 6., axis=0, mode='nearest'), 6., axis=1, mode='nearest')          # by the form as a whole: each bump's own length would shear the row
        la, lb = np.linalg.norm(np.diff(Q, axis=0), axis=-1), np.linalg.norm(np.diff(Q, axis=1), axis=-1)
        U = soft(np.vstack([np.zeros((1, k)), np.cumsum(la, 0)]), 2., axis=1)/stock.metres
        W = np.hstack([np.zeros((n, 1)), np.cumsum(lb, 1)])
        W = soft(W-W[:, k//2][:, None], 2., axis=0)/(stock.tall(row)*.94)+.5
    for i in range(n-1):
        for j in range(k-1):
            if skip and skip(i, j):
                continue
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if s < 0:
                q = q[::-1]
            if even:
                w_ = np.array([W[e] for e in q])
                t_ = np.floor(w_.mean())
                w_ = np.clip(w_-t_, 0, 1)
                w_ = 1-w_ if int(t_) % 2 else w_
                m.quad(stock.mat, *(P[e] for e in q), [(U[e], float(stock.v(row, .03+.94*a_))) for e, a_ in zip(q, w_)], np.array([C[e] for e in q]), [N[e] for e in q])
                continue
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


def pelt(m, surface, corners, out, stock, row='scraped', pins=(5, 5, 5, 5), sag=.05, pull=.05, fold=.020, thick=.014, cell=.06, col=1., tone=None, seed=0, back=None, hem=True, eyes=True, down=None, span=(.03, .97), fans=(), calm=0.):
    """One skin made fast at its edge and hanging of its own weight: between two holes the edge draws back in a bow, folds run from each hole into the skin, the middle bellies, and the
    edge is a cut edge with its thickness showing.

    surface(a, b): a point; corners: four (a, b) in order round it; pins: how many holes on each side, corner 0 to 1 first; out: which way the seen face looks, a vector or a function
    of a point. sag, pull, fold, thick: metres. tone(P): a colour for each point. down: which way it bellies, else inward. pull may be four, one a side. hem: the edge rolls up a little. span: how much of the row's height it may show (a cloth's
    row ends in its fringe). fans: gathers, each (u, t, the way it runs in radians across the skin, how high): long folds that spread from where it was hauled tight.
    calm: metres in from its edge over which every fold dies out, so that two skins that share an edge lie close along it.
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
    for a, b, way, tall in fans:
        dx, dy = (U-a)*w, (T-b)*h
        r, th = np.hypot(dx, dy), (np.arctan2(dy, dx)-way+np.pi) % (2*np.pi)-np.pi
        z += tall*np.cos(th*13+1.1*np.sin(r*4+a+b)+g.uniform(0, 6))*np.exp(-(r/(.62*min(w, h)+.10))**2)*np.exp(-(th/1.0)**4)*(1-np.exp(-(r/.16)**2))
    if calm:
        q = np.clip(np.min([T*h, (1-U)*w, (1-T)*h, U*w], axis=0)/calm, 0, 1)
        z = z*q*q*(3-2*q)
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


def horn(m, p, way, long, r, stock, row='horn', rise=.22, snap=False, sides=8, rings=12, col=1., seed=0, ridge=.07, band=.62):
    """A horn with its rings of growth standing out, dark at the root and rubbed pale at the point, bent upward by `rise` of its length. p: its root; way: the straight to its point,
    in metres. snap: broken at two thirds. ridge: how far its rings stand out, as a share of its radius; band: how dark the groove between two is. 2 x sides x rings triangles."""
    t = np.linspace(0, .62 if snap else 1., rings)
    way, odd = np.asarray(way, float), np.arange(rings) % 2
    w = craft.unit(way)
    x = craft.unit(np.cross(w, (.1, 1, .2)))
    y = np.cross(w, x)
    C = np.asarray(p, float)+way*t[:, None]+(np.array([0, 0, 1.])-w*w[2])*(long*rise*t**2)[:, None]
    ridge = ridge*np.interp(t, [0, .55, 1.], [1., .8, .1])*np.random.default_rng(abs(int(seed))+3).uniform(.6, 1.3, rings)          # worn smooth towards the point
    R = r*(1-t)**.8*np.where(odd, 1+ridge, 1-ridge)*(1+.12*np.exp(-t/.08))+.004
    A = np.linspace(0, 2*np.pi, sides+1)
    G = C[:, None]+R[:, None, None]*(np.cos(A)[None, :, None]*x+np.sin(A)[None, :, None]*y)
    c = np.stack([np.interp(t, [0, .15, .7, 1], q) for q in ((.42, .62, .85, 1.), (.36, .55, .78, .95), (.28, .46, .68, .86))], -1)*np.where(odd, 1., band)[:, None]*np.asarray(col, float)
    v = np.asarray(stock.v(row, .05+.9*np.abs((np.arange(sides+1)/sides*2) % 2-1)))
    f = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-C[0]) < 0
    m.grid(stock.mat, G, np.stack(np.broadcast_arrays((t*long/stock.metres+.13*seed)[:, None], v[None]), -1), np.broadcast_to(c[:, None], G.shape).copy(), True, flip=bool(f))
    if snap:
        q = list(G[-1, :-1])
        q = q if np.cross(q[1]-q[0], q[2]-q[1]) @ w > 0 else q[::-1]
        m.poly(stock.mat, q, [(.5+.02*np.cos(a), float(stock.v(row, .5+.4*np.sin(a)))) for a in A[:-1]], .5)


def dipped(m, c, U, V_, N, L, stock, kind="hand", seed=0, row="horn", col=(1., .52, .20), tris=760):
    """A hand (fingers down) or foot on its board, dipped in sap or wax: one skin over the fingers, pale where it is thin, dark where it ran thick between them, a drop at each tip and the salt
    that dried on it. U, V_: across and up; N: out of the board; L: its length."""
    g = np.random.default_rng(abs(int(seed))+77)
    j = lambda k=.012: g.uniform(-k, k)
    if kind == "hand":          # palm, knuckles, four fingers of three bones, a thumb
        cap = [((-.05, .02, .02), (-.03, .22, .02), .095, .080), ((.055, .02, .02), (.04, .22, .02), .095, .080), ((0, .22, .02), (0, .42, .015), .080, .066)]
        ends = []
        for x0, x1, y1, r in ((-.115, -.215, -.33, .031), (-.040, -.080, -.46, .035), (.038, .060, -.44, .035), (.112, .190, -.31, .030)):
            a, e = np.array([x0, -.03, .045]), np.array([x1+j(), y1+j(.02), .028])
            k1, k2 = a+(e-a)*.42+[0, 0, .034+j()], a+(e-a)*.74+[j(), 0, .024]
            cap += [(a, k1, r*1.12, r*1.10), (k1, k2, r*1.12, r*.92), (k2, e, r*.96, r*.72)]
            ends.append((e, r))
        a, k1, e = np.array([.10, .20, .02]), np.array([.225, .09, .045]), np.array([.275+j(), -.045+j(), .035])
        cap += [(a, k1, .050, .037), (k1, e, .038, .026)]
        ends.append((e, .030))
    else:
        cap = [((0, .30, .03), (0, .06, .04), .095, .115), ((0, .06, .04), (.02, -.24, .02), .110, .125)]
        ends = [(np.array([x, -.40+.06*abs(i-1), .03]), r) for i, (x, r) in enumerate(((-.095, .050), (-.02, .040), (.045, .038), (.10, .034), (.145, .030)))]
        cap += [((e[0]*.9, -.27, .03), e, r, r*.92) for e, r in ends]
    for e, r in ends:          # it ran to the tips and hung there
        cap.append((e, e+[0, -.05-.03*g.random(), -.004], r*.52, r*.30))
    cap = [(np.asarray(a, float)*L, np.asarray(b, float)*L, r0*L, r1*L) for a, b, r0, r1 in cap]
    way = np.stack([np.asarray(U, float), np.asarray(V_, float), np.asarray(N, float)], 1)
    ph = g.uniform(0, 6, 4)

    def space(P):
        q = P/L
        run = .0045*np.sin(q[..., 0]*52+ph[0]+2*np.sin(q[..., 1]*9+ph[1]))*np.sin(q[..., 1]*15+ph[2])          # runs of it, down the back of the hand
        up = np.concatenate([P[..., :2], np.maximum(P[..., 2:], .032*L)], -1)          # below its middle it goes straight down to the board: nothing is made that looks into it
        return np.maximum(capsules(up, cap, .014*L)-run*L, -(P[..., 2]+.012*L))
    tint = np.asarray(col, float)*g.uniform(.80, 1.)

    def tone(q, k):
        rise = np.clip(q[:, 2]/L/.12, 0, 1)
        blot = .5+.5*np.sin(q[:, 0]/L*17+ph[3])*np.sin(q[:, 1]/L*13+ph[0])
        return tint*(.58+.40*rise+.16*blot)[:, None]
    lo, hi = np.array([-.33, -.60, -.02])*L, np.array([.36, .54, .16])*L
    carved(m, space, lo, hi, .0125*L, tris, stock, row, (0, 1, 0), 1., tone, keep=lambda p: p[:, 2] > -.010*L, at=(c, way), deep=.022*L, dark=.80, sharp=.25, seed=seed, size=.7)
    done, P0 = 0, np.concatenate([p.reshape(-1, 9) for p, *_ in m.parts[stock.mat][-1:]]).reshape(-1, 3, 3)
    n0 = np.cross(P0[:, 1]-P0[:, 0], P0[:, 2]-P0[:, 0])
    size = np.linalg.norm(n0, axis=1)
    for i in g.choice(len(P0), 60, p=size/size.sum()):          # salt, in grains
        n = n0[i]/size[i]
        if n @ way[:, 2] < .25 or done >= 26:
            continue
        b = g.dirichlet((1, 1, 1)) @ P0[i]+n*.0012
        x = craft.unit(np.cross(n, g.normal(size=3)))
        y, s = np.cross(n, x), L*g.uniform(.006, .015)
        m.tris(stock.mat, [b+x*s, b-x*s*.5+y*s*.9, b-x*s*.6-y*s*.7], np.tile([.31, float(stock.v("bone", .5))], (3, 1)), np.array([1., .95, .84]))
        done += 1


def capsules(P, caps, soft=.02):
    """Metres to limbs run together: each (from, to, radius there, radius here), joined with a fillet `soft` wide."""
    from .hollow import any_of
    D = []
    for a, b, r0, r1 in caps:
        a, d = np.asarray(a, float), np.asarray(b, float)-np.asarray(a, float)
        t = np.clip(((P-a) @ d)/max(d @ d, 1e-12), 0, 1)
        D.append(np.linalg.norm(P-a-t[..., None]*d, axis=-1)-(r0+(r1-r0)*t))
    return any_of(*D, soft=soft)


def carved(m, space, lo, hi, cell, tris, stock, row='bone', grain=(1, 0, 0), col=1., tone=None, keep=None, at=None, deep=.05, dark=.55, sharp=.35, seed=0, size=1.):
    """A thing with no round of its own (a joint with its wings and holes, a hand, a stool), cut from one body so that its limbs grow out of it and a hole goes through.

    space(P): metres from its skin, below 0 within; lo, hi, cell: where to look and how finely; tris: what it may cost. The row's picture is laid on it from whichever side it faces, its grain
    along `grain`, turned back at the row's edge triangle by triangle. at: (origin, 3 x 3 with the piece's own axes in its columns) to stand it in the world. keep(P): False for what nobody sees,
    told each triangle's middle. Hollows `deep` metres across darken by `dark`; tone(P, N): a colour more. col: up to 1. size: the picture's scale."""
    from skimage.measure import marching_cubes

    from .cliff import normals, simplify
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.maximum(np.rint((hi-lo)/cell).astype(int), 2)
    X = np.stack(np.meshgrid(*[np.linspace(a, b, k+1) for a, b, k in zip(lo, hi, n)], indexing='ij'), -1)
    P, T, _, _ = marching_cubes(space(X).astype('f4'), 0., spacing=tuple((hi-lo)/n))
    P, T = simplify(P+lo, T, tris)
    f = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]])
    c, u = P[T].mean(1), f/np.maximum(np.linalg.norm(f, axis=1), 1e-12)[:, None]
    if np.median(space(c+u*cell*.4)-space(c-u*cell*.4)) < 0:
        T = T[:, ::-1]
    if keep is not None:
        T = T[np.asarray(keep(P[T].mean(1)), bool)]
    N, u = normals(P, T, sharp)
    Q = P[T]
    g = craft.unit(np.asarray(grain, float))
    a = craft.unit(np.cross(g, [.31, .17, .93] if abs(g[2]) < .9 else [1., .1, 0]))
    b = np.cross(g, a)
    # laid from the side it faces: along the grain, and across by whichever of the other two it does not look along; an end that looks along the grain takes them both
    na, nb, ng = np.abs(u @ a), np.abs(u @ b), np.abs(u @ g)*.8
    U = np.where(((ng > na) & (ng > nb))[:, None], Q @ a, Q @ g)
    W = np.where(((na > nb) | (ng > np.maximum(na, nb)))[:, None], Q @ b, Q @ a)
    rng = np.random.default_rng(abs(int(seed)))
    tall = stock.tall(row)*size
    w = W/(tall*.74)+rng.random()*7
    fold = np.floor(w.mean(1)).astype(int)
    r = w-fold[:, None]
    r = np.where((fold % 2)[:, None] == 1, 1-r, r)
    UV = np.stack([U/(stock.metres*size)+rng.random(), np.asarray(stock.v(row, np.clip(.13+.74*r, .01, .99)))], -1)
    q, k = Q.reshape(-1, 3), N.reshape(-1, 3)
    open_ = np.min([np.clip(space(q+k*d)/d, 0, 1)*.5+.5*np.clip(space(q+k*d*.4)/(d*.4), 0, 1) for d in (deep, deep*2.5)], axis=0)
    C = (1-dark*(1-open_))[:, None]*(np.ones(3)-np.array([.0, .10, .20])*(1-open_)[:, None])*np.asarray(col, float)
    if tone is not None:
        C = C*np.asarray(tone(q, k), float).reshape(len(q), -1)
    if at is not None:
        o, M = np.asarray(at[0], float), np.asarray(at[1], float)
        Q, N = o+Q @ M.T, N @ M.T
        if np.linalg.det(M) < 0:
            Q, N, UV, C = Q[:, ::-1], N[:, ::-1], UV[:, ::-1], C.reshape(-1, 3, 3)[:, ::-1]
    m.tris(stock.mat, Q, UV, np.clip(C, 0, 1).reshape(-1, 3, 3), N)
    return len(T)


def vertebra(m, at, way, up, r, L, tris, stock, row='bone', arms=1.7, drop=.10, thorn=1.5, col=1., seed=0, faces=(True, True), size=1.):
    """One joint of a great backbone, whole: a waisted drum with lipped ends, an arch over the cord with a hole each side of its foot, two broad arms, four knuckles that reach for the joints
    before and behind, and the stump a spine stands on. at: the drum's middle; way: along the back; up: towards its spine; r, L: the drum's radius and length. arms, thorn: how far those reach,
    in r; drop: how far the arms sink at their tips; faces: whether each end is seen (hollowed and grained as sawn). Seen from under, turn `up` over."""
    g = np.random.default_rng(abs(int(seed))+5)
    f = craft.unit(np.asarray(way, float))
    y = craft.unit(np.cross(np.asarray(up, float), f))
    M = np.stack([f, y, np.cross(f, y)], 1)
    h = L/2/r
    e = lambda k=.06: g.uniform(-k, k)
    limb = []
    for s in (-1, 1):
        limb += [((e(), s*.55, .42), (e()-.10*h, s*arms*.62, .42-drop*.4+e()), .40, .30), ((-.10*h, s*arms*.62, .42-drop*.4), (-.26*h+e(), s*arms, .42-drop+e()), .30, .25)]
        limb += [((q*h*.55, s*.50, .78), (q*h*1.12, s*(.50 if q > 0 else .34), .92+.10*q), .26, .19) for q in (-1, 1)]
    if thorn:
        limb += [((0, 0, .80), (-.10*h, 0, 1.05), .50, .36), ((-.10*h, 0, 1.05), (-.32*h+e(), e(), thorn), .34, .20)]
    ph = g.uniform(0, 6, 6)

    def space(P):
        from .hollow import any_of
        q = P/r
        x = np.abs(q[..., 0])/h
        a = np.arctan2(q[..., 2], q[..., 1])
        drum = np.hypot(q[..., 1], q[..., 2]*1.06)-(.74+.26*np.clip(x, 0, 1.2)**2.4)*(1+.035*np.sin(3*a+ph[0])+.03*np.sin(7*a+ph[1]))
        drum = np.maximum(drum, np.abs(q[..., 0])-h*(.97+.02*np.sin(2*a+ph[2])))
        for s, on in zip((-1, 1), faces):          # its ends are dished
            if on:
                drum = np.maximum(drum, -(np.linalg.norm(q-np.array([s*(h+1.35), 0, 0]), axis=-1)-1.52))
        d = any_of(drum, capsules(q, limb, .16), soft=.20)
        for s in (-1, 1):          # where the nerves came out, and the pit in each flank
            d = np.maximum(d, -(np.linalg.norm((q-np.array([.42*h, s*.80, .74]))*[1.1/max(h, .5), 1., 1.2], axis=-1)-.17))
            d = np.maximum(d, -(np.linalg.norm((q-np.array([-.12*h, s*1.02, -.18]))*[.8, 1., 1.1], axis=-1)-.36))
        d = d+.018*np.sin(q[..., 0]*7+ph[3])*np.sin(q[..., 1]*6+ph[4])*np.sin(q[..., 2]*8+ph[5])
        return d*r
    top = max(1.35, thorn+.35) if thorn else 1.35
    lo, hi = np.array([-h*1.15-.3, -arms-.4, -1.35])*r, np.array([h*1.15+.3, arms+.4, top])*r
    return carved(m, space, lo, hi, r*.115, tris, stock, row, (1, 0, 0), col, at=(np.asarray(at, float), M), deep=r*.22, dark=.72, sharp=.30, seed=seed, size=size)


def stool(m, r, high, tris, stock, row='bone', seed=0, col=1.):
    """One joint stood on end to sit on, z = 0 the floor: a dished top with a worn lip, a waist, four stout arms that are its feet, and a hole right through low down, where the cord ran."""
    g = np.random.default_rng(abs(int(seed))+31)
    H = high/r
    ph = g.uniform(0, 6, 4)
    arm = []
    for k, a in enumerate((35, 145, 218, 322)):
        a = np.radians(a+g.uniform(-7, 7))
        c, s = np.cos(a), np.sin(a)
        far = g.uniform(1.22, 1.42)
        arm += [((c*.45, s*.45, H*.62), (c*far*.92, s*far*.92, H*g.uniform(.74, .82)), .36, .26), ((c*.45, s*.45, H*.45), (c*far, s*far, .20), .42, .25)]

    def space(P):
        from .hollow import any_of
        q = P/r
        z = q[..., 2]/H
        a = np.arctan2(q[..., 1], q[..., 0])
        drum = np.hypot(q[..., 0], q[..., 1])-(.62+.40*np.clip((z-.45)/.5, 0, 1.1)**2+.22*np.clip((.35-z)/.35, 0, 1)**2)*(1+.03*np.sin(3*a+ph[0])+.025*np.sin(8*a+ph[1]))
        drum = np.maximum(drum, q[..., 2]-H*.985)
        d = any_of(drum, capsules(q, arm, .22), soft=.30)
        d = np.maximum(d, -(np.linalg.norm((q-np.array([0, 0, H+.92])), axis=-1)-1.20))          # the seat
        e = np.hypot(q[..., 0]*1.1, (q[..., 2]-H*.33)/1.25)-(.25+.22*np.clip(np.abs(q[..., 1])-.25, 0, 1))          # the hole, wide at its mouths
        d = -any_of(-d, e, soft=.10)
        for x, y in ((.80, .1), (-.78, -.15)):
            d = np.maximum(d, -(np.linalg.norm((q-np.array([x, y, H*.52]))*[1., .9, .8], axis=-1)-.20))
        d = np.maximum(d, -q[..., 2]+.01)
        return (d+.02*np.sin(q[..., 0]*6+ph[2])*np.sin(q[..., 1]*7+ph[3])*np.sin(q[..., 2]*7))*r
    return carved(m, space, np.array([-1.8, -1.8, -.1])*r, np.array([1.8, 1.8, H+.2])*r, r*.085, tris, stock, row, (0, 0, 1), col, keep=lambda p: p[:, 2] > .02*r, deep=r*.25, dark=.70, sharp=.30, seed=seed)
