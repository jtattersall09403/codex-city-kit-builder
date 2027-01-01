"""What people of root and reed hang up, lay down and leave lying: fixed dressing that no game or mod holds, each one call with its measures.

    charms(M, a, b, n)      a string from a to b with shells, teeth and seed pods let down from it;   mobile(M, at, n, long)  the same from one hook
    hammock(M, a, b)        netted cord slung between two points;     netbag(M, at)  gourds in a net
    hanks(M, a, b, n)       dyed sedge and herbs hung in a row to dry (bunch: one of herbs);          sheaf(M, at, h)  a stook of it on the ground
    shavings(M, at, r)      curls from a bow-maker's knife;           litter(M, at, r)  loose straw and leaf on a floor
    zigzag(M, a, b, z0, z1) a mat of split sedge in the Wardens' zigzag;   rolled(M, a, b, r)  a mat rolled up
    trap(M, a, b)           a long eel trap of withies;               tray(M, at, out)  a winnowing tray hung flat on a wall
    leave(M, key, p)        a bunch of herbs or a net of gourds that the player takes where it hangs: a model of herbs.py, stood by the room or scene
    pegs(M, a, b, n)        a rail along a wall with coils, reed and withies on its pegs;   billets(M, at, along)  split wood stacked to season
    undergrowth(M, ground, spots)  moss, fern and creeper over bare mud
    creepers(M, face, n)    living roots that feel their way down a wall
    hair(M, P, n)  green(M, P, r, n)      rootlets under a great root, and what grows along the top of one
Tried first: the held `wind chimes`, `resin strings`, `net basket` and `broad-leaved herb bunch`. They stand beside these; none of them is a string of shells, a
hammock or a hank of dyed weft, which is what tells one people's room from another's.
"""
import math

import numpy as np

import rootkit as rk
from lite import cover, drape, strand
from rootkit import FIBRE, HEART, LIVE, STRAND, WICK, sheet, spline, tube, unit

DYE = dict(green=(.50, .66, .34), straw=(1.05, .95, .68), black=(.20, .18, .16), red=(.90, .44, .28), amber=(1.1, .78, .36), brown=(.70, .56, .40))
BONE, SHELL, POD = np.array([1.55, 1.48, 1.25]), np.array([1.5, 1.38, 1.22]), np.array([.95, .70, .42])


def bead(M, c, r, col, squash=1., long=1., n=6):
    a, q = np.linspace(0, 2*math.pi, n+1), np.array([.05, .75, 1., .7, .05])
    z = np.array([1., .62, 0., -.62, -1.])*r*long
    X = np.stack([c[0]+q[:, None]*r*np.cos(a), c[1]+q[:, None]*r*squash*np.sin(a), np.broadcast_to(c[2]+z[:, None], (5, n+1))], -1)
    N = unit(X-np.asarray(c)+1e-6)
    sheet(M, STRAND, X, np.stack([np.broadcast_to(z[:, None]/2.4+c[0], (5, n+1)), np.broadcast_to(a[None]*r/2.4+c[1], (5, n+1))], -1), N, col)


def drop(M, p, long, g, size=1.):
    """One string with things on it, let down from p: shells with their lips, teeth, split feathers, eggs blown and dyed, beads of clay and glass, no two of one size."""
    p = np.asarray(p, float)
    rk.wand(M, [p, p-(0, 0, long*.5)+(g.uniform(-.01, .01), g.uniform(-.01, .01), 0), p-(0, 0, long)], .005*size**.5, row="rope", sides=3, col=.8)
    z = .05
    while z < long+.02:
        k = int(g.integers(6))
        c, a = p-(0, 0, z), g.uniform(0, 6.28)
        e = np.array([math.cos(a), math.sin(a), 0])
        if k == 0:          # a shell: ribbed, cupped, its lip pale
            r = size*g.uniform(.026, .046)
            t, q = np.linspace(-1.25, 1.25, 9), np.array([.06, .55, 1.])
            o = np.cross(e, (0, 0, 1.))
            rib = 1+.07*np.cos(t*14)
            X = np.stack([c+e*(k_*r*rib*np.sin(t))[:, None]-np.array([0, 0, 1.])*(k_*r*1.15*rib*np.cos(t))[:, None]+o*(r*.42*np.sin(k_*math.pi*.8)+.0*t)[:, None] for k_ in q])
            tone = np.array([(.62, .40, .30), (.95, .76, .62), (1., .97, .88)])*g.uniform(.8, 1.05)
            for f_ in (1, -1):
                sheet(M, STRAND, X+o*.001*f_, np.stack([np.broadcast_to(q[:, None]*.02+c[0], (3, 9)), np.broadcast_to(t*.01+c[1], (3, 9))], -1), np.broadcast_to(o*f_, X.shape), np.repeat(tone[:, None], 9, 1)*(1. if f_ > 0 else .7))
            z += r*1.3
        elif k == 1:          # a tooth or a claw
            t = size**.5*g.uniform(.07, .13)
            tube(M, [c, c-(0, 0, t*.3)+e*.006, c-(0, 0, t*.7)+e*.004, c-(0, 0, t)-e*.016], [.011, .014, .010, .002], 7, STRAND, BONE*g.uniform(.85, 1.05))
            rk.wand(M, [c+(0, 0, .006), c-(0, 0, .012)], .014, row="rope", sides=6, col=.55)
            z += t
        elif k == 2:          # a feather
            l, o = g.uniform(.09, .15), np.cross(e, (0, 0, 1.))
            q = np.linspace(0, 1, 6)
            P = c-np.array([0, 0, 1.])*(q*l)[:, None]+e*(.02*q*q)[:, None]
            w = np.array([.003, .014, .018, .017, .011, .002])
            col = np.array([(.50, .42, .34), (.85, .80, .70), (.30, .36, .30)][int(g.integers(3))])
            for f_ in (1, -1):
                sheet(M, FIBRE.mat, np.stack([P-o*w[:, None], P+e*.002*f_, P+o*w[:, None]]), np.stack([np.broadcast_to(q*l/2+c[0], (3, 6)), np.broadcast_to(np.array([.70, .72, .74])[:, None], (3, 6))], -1), np.broadcast_to(e*f_, (3, 6, 3)), np.array([1., .5, .9])[:, None, None]*np.ones((1, 6, 1))*col)
            z += l*.8
        elif k == 3:          # an egg, blown
            r = size*g.uniform(.020, .030)
            bead(M, c-(0, 0, r), r, np.array([(1., .94, .82), (.92, .74, .56), (.72, .80, .74)][int(g.integers(3))])*g.uniform(.9, 1.), 1., 1.3, 9)
            z += r*1.6
        else:          # three or four beads together
            for _ in range(int(g.integers(2, 5))):
                r = size*g.uniform(.008, .016)
                bead(M, p-(0, 0, z), r, np.array([(.95, .55, .30), (.40, .72, .62), (.90, .84, .70), (.34, .24, .18), (1., .74, .28)][int(g.integers(5))])*g.uniform(.75, 1.1), 1., .8, 7)
                z += r*1.7
        z += g.uniform(.02, .07)


def charms(M, a, b, n=7, long=.45, seed=1, sag=.12, size=1.):
    """size: how large the things on the strings are; 1.7 to be read from across a room."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = spline([a, (a+b)/2-(0, 0, sag), b], 13)
    rk.wand(M, L, .007, row="rope", sides=4, col=.8)
    for i in range(n):
        drop(M, L[int(round((i+.7)/(n+.4)*12))], long*g.uniform(.45, 1.), g, size)


def mobile(M, at, n=5, long=.6, r=.13, seed=1, up=.0):
    """up: how far over `at` its cord goes on, to the beam or the vault it hangs from."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    if up:
        rk.wand(M, [at, at+(0, 0, up)], .007, row="rope", sides=4, col=.8)
    a = np.linspace(0, 2*math.pi, 11)
    rk.wand(M, at-(0, 0, .16)+np.stack([r*np.cos(a), r*np.sin(a), 0*a], 1), .009, row="bark", sides=4, col=.8)
    for i in range(n):
        o = np.array([math.cos(i*2*math.pi/n), math.sin(i*2*math.pi/n), 0])*r
        rk.wand(M, [at, at+o-(0, 0, .16)], .004, row="rope", sides=3, col=.8)
        drop(M, at+o-(0, 0, .16), long*g.uniform(.6, 1.), g)


def hammock(M, a, b, wide=.85, sag=.42, seed=1, dye="straw", blanket=None):
    """Cord netted and slung: every mesh of it is open, its two ends gathered to a ring."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit((b-a)*(1, 1, 0))
    s = np.array([-f[1], f[0], 0])
    t, u = np.linspace(.17, .83, 11), np.linspace(-1, 1, 7)
    P = a+(b-a)*t[:, None]-(0, 0, 1.)*(sag*np.sin(t*math.pi))[:, None]
    w = wide/2*np.sin((t-.17)/.66*math.pi*.80+.31)**.6
    X = P[:, None]+s*(w[:, None]*u)[..., None]+np.array([0, 0, 1.])*(.20*abs(u)**2.2)[None, :, None]
    N = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)))
    N = np.where(N[..., 2:] < 0, -N, N)
    along = np.broadcast_to(t[None]*np.linalg.norm(b-a), (7, 11))
    from scipy.ndimage import map_coordinates
    m = max(9, round(np.linalg.norm(b-a)*.66/.14))
    at = lambda T, W: np.stack([map_coordinates(X[..., i], [np.clip(T, 0, 1)*10, (np.clip(W, -1, 1)+1)*3], order=1) for i in range(3)], -1)
    for k in (1, -1):          # cords laid both ways across it, knotted where they cross
        for j in range(-6, m+1):
            q = np.linspace(0, 6, 7)
            T, W = (j+q)/m, k*(q/3-1)
            on = (T >= 0) & (T <= 1)
            if on.sum() > 1:
                rk.wand(M, at(T[on], W[on])+(0, 0, .004*k), .0062, row="rope", sides=3, col=np.array(DYE[dye])*1.15)
    for e, i in ((a, 0), (b, -1)):
        for j in range(7):
            rk.wand(M, [e, X[i, j]], .006, row="rope", sides=3, col=.8)
        rk.wand(M, [e, e+unit(e-(a+b)/2)*.05+(0, 0, .05)], .016, row="rope", sides=4, col=.7)
    for q in (0, -1):
        rk.wand(M, X[:, q], .014, row="rope", sides=4, col=.8)
    if blanket:
        i = slice(3, 9)
        Y = X[i]+(0, 0, .03)
        strand.weave(M, Y.swapaxes(0, 1), N[i].swapaxes(0, 1), FIBRE, along[:, i]*1.6, np.array(DYE[blanket])*.8)


def slung(M, a, b, wide=.78, sag=.34, seed=1, dye="straw", fan=.42):
    """A bed of reeds slung from a to b: split reeds laced side by side across two cords, so that it bellies and every reed is seen, a spreader bar at each end and its cords fanned from there to the hook."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit((b-a)*(1, 1, 0))
    s, L = np.array([-f[1], f[0], 0]), np.linalg.norm(b-a)
    t0 = fan/L
    at = lambda t: a+(b-a)*t-np.array([0, 0, 1.])*(sag*np.sin(np.clip((t-t0)/(1-2*t0), 0, 1)*math.pi)**.8+.16*min(1., min(t, 1-t)/t0))
    n = round((L-2*fan)/.030)
    for i in range(n+1):
        t = t0+(1-2*t0)*i/n
        c, w = at(t), wide/2*g.uniform(.97, 1.06)
        rk.wand(M, [c-s*w+(0, 0, .11), c-s*w*.5+(0, 0, .025), c-(0, 0, .0), c+s*w*.5+(0, 0, .025), c+s*w+(0, 0, .11)], .0165*g.uniform(.8, 1.1), row="reed", sides=5, col=np.array(DYE[dye])*g.uniform(.66, 1.08))
    T = np.linspace(t0, 1-t0, 15)
    for u, h in ((-.86, .085), (-.35, .03), (.35, .03), (.86, .085)):          # what they are laced to
        rk.wand(M, [at(t)+s*u*wide/2+(0, 0, h+.014) for t in T], .009, row="rope", sides=4, col=.8)
    for e, t in ((a, t0), (b, 1-t0)):
        c = at(t)+(0, 0, .07)
        tube(M, [c-s*(wide/2+.07), c, c+s*(wide/2+.07)], [.022, .027, .022], 7, STRAND, LIVE*.8, tip=True)
        for u in np.linspace(-1, 1, 9):
            rk.wand(M, [c+s*u*wide/2, e+s*u*.012], .0055, row="rope", sides=3, col=.85)
        bound(M, e+(c-e)*.06, c-e, .024, 4, .009, .8, 7)


def bound(M, p, axis, r, n=3, cord=.009, col=.55, sides=11):
    """Cord wound n times round a pole of radius r at p."""
    p, T = np.asarray(p, float), unit(np.asarray(axis, float))
    a = unit(np.cross(T, (0, 0, 1.) if abs(T[2]) < .9 else (1., 0, 0)))
    b = np.cross(T, a)
    t = np.linspace(0, 2*math.pi, sides)
    for i in range(n):
        q = (i-(n-1)/2)*cord*1.9
        rk.wand(M, p+T*(q+cord*.7*np.sin(t+i))[:, None]+(a*np.cos(t)[:, None]+b*np.sin(t)[:, None])*(r+cord*.35), cord, row="rope", sides=3, col=np.asarray(col)*(.9+.1*(i % 2)))


def held_up(M, gap=.06, step=.055):
    """The same model without the twigs and hairs that touch nothing else of it: each thing laid as one sheet is held against all the rest."""
    from scipy.spatial import cKDTree
    R = [(k, i, np.asarray(r[0])) for k, rows in M.parts.items() for i, r in enumerate(rows)]
    def dots(T):
        n = np.clip(np.ceil(np.linalg.norm(T[:, [1, 2]]-T[:, :1], axis=2).max(1)/step).astype(int), 1, 14)
        out = []
        for m in np.unique(n):
            u, v = (q.ravel() for q in np.meshgrid(np.arange(m+1)/m, np.arange(m+1)/m))
            on = u+v <= 1+1e-9
            t = T[n == m]
            out.append((t[:, None, 0]+(t[:, 1]-t[:, 0])[:, None]*u[on][:, None]+(t[:, 2]-t[:, 0])[:, None]*v[on][:, None]).reshape(-1, 3))
        return np.concatenate(out)
    D = [dots(T) for _, _, T in R]
    own = np.repeat(np.arange(len(D)), [len(d) for d in D])
    A = np.concatenate(D)
    tree, big = cKDTree(A), [len(T) > 260 for _, _, T in R]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    pairs = tree.query_pairs(gap, output_type="ndarray")
    a, b = own[pairs[:, 0]], own[pairs[:, 1]]
    c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(D), len(D))), directed=False)[1]
    low, high = np.array([d.min(0) for d in D]), np.array([d.max(0) for d in D])
    gone = [R[j][:2] for q in np.unique(c) for m in [np.flatnonzero(c == q)] if np.linalg.norm(high[m].max(0)-low[m].min(0)) < 3.4 and not any(big[j] for j in m) for j in m]
    for k, i in sorted(gone, reverse=True):
        del M.parts[k][i]
    M.parts = {k: v for k, v in M.parts.items() if v}
    return M


def leave(M, key, p, yaw=0.):
    """Something the player harvests hangs here: a small model of its own (herbs.py), not part of M. The room or scene stands it when it is written."""
    M.__dict__.setdefault("hung", []).append((key, np.asarray(p, float), float(yaw)))


def netbag(M, at, r=.15, n=3, seed=1, drop_=.35, up=.0):
    """A net of gourds on a cord from `at`, to be taken where it hangs."""
    at = np.asarray(at, float)
    long = max(0., drop_-.18)
    if up:
        rk.wand(M, [at, at+(0, 0, up)], .006, row="rope", sides=3, col=.8)
    if long > .02:
        rk.wand(M, [at, at-(0, 0, long)], .006, row="rope", sides=3, col=.8)
    leave(M, "HungGourds", at-(0, 0, long), seed*1.3)


def hank(M, p, long=.55, r=.072, col=(1, 1, 1), g=None, down=True):
    """A bundle bound near its head, spreading to loose ends."""
    g = g or rk.rng(1)
    p, r = np.asarray(p, float), r*1.35
    k = -1. if down else 1.
    col = np.asarray(col, float)
    if down:          # the loop it hangs by
        rk.wand(M, [p-(0, 0, .02), p+(.012, 0, .05), p+(0, .008, .13)], .006, row="rope", sides=3, col=.7)
    rk.wand(M, [p+(0, 0, k*-.03), p+(0, 0, k*long*.12), p+(0, 0, k*long*.22), p+(0, 0, k*long*.55), p+(0, 0, k*long*.80)], [r*.5, r*.60, r*.40, r*.62, r*.42], row="thatch", sides=7, col=col*.8)
    bound(M, p+(0, 0, k*long*.20), (0, 0, 1.), r*.52, 3, .007, .6, 8)
    n = 30          # what makes it a hank and not a broom: the strands part, and no two are of one length
    for i in range(n):
        a = i*2.4
        q = math.sqrt((i+.5)/n)
        o = np.array([math.cos(a), math.sin(a), 0])*r*q
        l = long*g.uniform(.82, 1.18)
        rk.wand(M, [p+o*.45+(0, 0, k*long*.24), p+o*g.uniform(.95, 1.35)+(0, 0, k*l*.62), p+o*g.uniform(1.0, 1.75)+(0, 0, k*l)], [.009, .011, .003], row="reed", sides=3, col=col*g.uniform(.62, 1.22))


def bunch(M, p, long=.5, g=None, kind=None, col=None):
    """Herbs tied by their stalks and hung head down to dry, to be taken where they hang."""
    g = g or rk.rng(1)
    import herbs
    leave(M, kind or herbs.BUNCHES[int(g.integers(len(herbs.BUNCHES)))], p, g.uniform(0, 6.28))


def hanks(M, a, b, n=9, long=.55, seed=1, dyes=("green", "straw", "straw", "green", "brown", "black", "red")):
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b-a)
    rk.wand(M, spline([a-f*.15+(0, 0, .03), (a+b)/2-(0, 0, .01), b+f*.15+(0, 0, .03)], 7), .011, row="rope", sides=5, col=.7)          # the cord they hang from
    for i in range(n):
        q = a+(b-a)*(i+.5)/n+(0, 0, -.02)
        if i % 5 in (1, 3):          # herbs dry between the weft
            bunch(M, q, long*g.uniform(.9, 1.2), g)
        else:
            hank(M, q, long*g.uniform(.8, 1.1), g.uniform(.045, .065), DYE[dyes[int(g.integers(len(dyes)))]], g)


def sheaf(M, at, h=1.15, r=.20, dye="straw", seed=1):
    """A stook of cut sedge stood on its feet, tied at its waist, its heads loose."""
    g = rk.rng(seed)
    p, col = np.asarray(at, float), np.array(DYE[dye])
    rk.wand(M, [p-(0, 0, .03), p+(0, 0, h*.30), p+(0, 0, h*.52), p+(0, 0, h*.78)], [r, r*.66, r*.40, r*.70], row="thatch", sides=10, col=col*.9)
    rk.wand(M, [p+(0, 0, h*.48), p+(0, 0, h*.56)], r*.47, row="rope", sides=8, col=.7)
    for i in range(26):
        a, q = i*2.4, math.sqrt((i+.5)/26)
        o = np.array([math.cos(a), math.sin(a), 0])
        rk.wand(M, [p+o*r*.5*q+(0, 0, h*.60), p+o*r*.95*q+(0, 0, h*.84), p+o*r*1.6*q+(0, 0, h*g.uniform(.95, 1.12))], [.013, .011, .003], row="reed", sides=3, col=col*g.uniform(.75, 1.2))
        if i % 2:
            rk.wand(M, [p+o*r*.8*q+(0, 0, h*.2), p+o*r*(1.05+.35*g.random())+(0, 0, -.01)], [.012, .006], row="reed", sides=3, col=col*g.uniform(.6, 1.))
    M.hull(np.array([[p[0]+r*.8*math.cos(t), p[1]+r*.8*math.sin(t), p[2]+z] for t in np.arange(6)*math.pi/3 for z in (0, h*.8)]))


def shavings(M, at, r=.5, n=46, seed=1, high=.10, col=(1.95, 1.62, 1.16)):
    """Long pale curls that lie where they fell; over `high` .05 they lie on a heap of their own."""
    g = rk.rng(seed)
    at = np.asarray(at, float)
    up = np.array([0, 0, 1.])
    hill = lambda q: high*np.clip(1-(q/(r*.72))**1.5, 0, 1) if high > .05 else 0*np.asarray(q)
    if high > .05:
        t, q = np.linspace(0, 2*math.pi, 17), np.array([0, .25, .5, .75, 1.])*r*.72
        w = 1+.16*np.sin(t*3+seed)+.09*np.sin(t*7+seed*2)
        X = np.stack([at[0]+q[:, None]*w*np.cos(t), at[1]+q[:, None]*w*np.sin(t), at[2]+np.broadcast_to(hill(q)[:, None]*.86, (5, 17))+.012*np.sin(t*9+q[:, None]*40)*(q[:, None] < r*.6)], -1)
        N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+up*1e-3)
        sheet(M, HEART, X, X[..., [1, 0]]/.9, np.where(N[..., 2:] < 0, -N, N), np.array(col)*.46)
    for i in range(n):
        a, q = g.uniform(0, 6.28), r*g.random()**(.62 if high <= .05 else .85)
        t, w, R = g.uniform(0, 6.28), g.uniform(.008, .019), g.uniform(.014, .036)
        c = at+(q*math.cos(a), q*math.sin(a), .004+float(hill(q)))
        f, s = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0])
        turns_, pull = g.uniform(2.4, 9.5), g.uniform(.003, .013)
        k = np.linspace(0, turns_, max(4, int(turns_*1.1)))
        m = len(k)
        rr = R*(1-.05*k)
        P = c+f*(rr*np.sin(k))[:, None]+up*(R-rr*np.cos(k))[:, None]+s*(k*pull)[:, None]
        X = np.stack([P-s*w, P+s*w])
        N = unit(np.broadcast_to(f[None]*np.sin(k)[:, None]-up*np.cos(k)[:, None], (2, m, 3)))
        U = np.stack([np.stack([0*k, 0*k+w*2])/2.4+g.random(), np.stack([k*R/2.4]*2)+g.random()], -1)
        for u in (1, -1):
            sheet(M, HEART, X, U, N*u, np.array(col)*g.uniform(.95, 1.6)*(1. if u < 0 else .80))


def straw(M, P, w, col=1., row="thatch", up=(0, 0, 1.), both=False):
    """A flat blade along P, `w` wide, that lies on something and is lit from over it. A round one this thin is shaded as if it were buried, and reads as a black needle. both: its back is lit as its face is, for a blade that stands."""
    P, up = np.asarray(P, float), np.asarray(up, float)
    e = unit(np.gradient(P, axis=0))
    o = unit(np.cross(up, e)+1e-9)*np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(w)), np.atleast_1d(w))[:, None]/2
    v0, v1 = strand.rise(FIBRE, row)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/FIBRE.metres+P[0, 0]*.37
    k = (P[0, 1]*7.3) % .7
    UV = np.stack([np.stack([s, s]), np.stack([0*s+v0+(v1-v0)*k, 0*s+v0+(v1-v0)*(k+.25)])], -1)
    if not both:
        X = np.stack([P-o, P+o])
        sheet(M, FIBRE.mat, X, UV, np.broadcast_to(up, X.shape), col)
        return
    UV = np.stack([np.stack([0*s+k, 0*s+k+.012]), np.stack([s*.10+k, s*.10+k])], -1)          # two faces of a one-sided sheet: on a two-sided one the face that looks away shows through, black
    h = unit(np.cross(e, o)+1e-12)
    h = h*(np.sign((h@up)[len(P)//2]) or 1.)
    for q in (1, -1):
        X = np.stack([P-o, P+o])
        n = len(P)
        a = np.arange(n-1)
        t = np.concatenate([np.stack([a, a+1, a+1+n], 1), np.stack([a, a+1+n, a+n], 1)])
        Y, V = X.reshape(-1, 3), UV.reshape(-1, 2)
        f = np.cross(Y[t[:, 1]]-Y[t[:, 0]], Y[t[:, 2]]-Y[t[:, 0]])
        w_ = (f*(h[t[:, 0] % n]*q)).sum(1) < 0
        t[w_] = t[w_][:, ::-1]
        M.tris(rk.FLESH, Y[t], V[t], np.clip(np.broadcast_to(np.asarray(col, float), 3), 0, 1), np.broadcast_to(up, (len(t), 3, 3)))


def rootlets(M, face, n=60, seed=1, r=(.004, .013), long=1.2, col=LIVE, fall=.75, forks=4, off=.02, top=.97, across=1.):
    """Fine roots that come through a wall of clay, wander, fork and fork again. face(u, v) of 0 to 1 gives (a point, the way out of the wall); v is up it.
    fall: 1 they all make for the floor, 0 any way. top: they stop there, under where a vault closes; across: how far u carries, small where u is a whole round wall. This, and stones between, is what a cut bank is made of: thick roots alone read as poles."""
    g = rk.rng(seed)

    def one(u, v, a, l, t, deep):
        m = 12 if deep == 0 else 7
        q = np.linspace(0, 1, m)
        b = a+np.cumsum(g.normal(0, .42, m))
        U = u+np.r_[0, np.cumsum(np.cos(b[1:]))]*l/m*across
        V = v+np.r_[0, np.cumsum(np.sin(b[1:]))]*l/m
        U, V = np.clip(U, .003, .997), np.clip(V, .003, top)
        h = off*(.6+1.6*np.sin(q*g.uniform(3, 8)+u*40)**2)+t
        X = []
        for i in range(m):
            p, o = face(U[i], V[i])
            X.append(np.asarray(p, float)+np.asarray(o, float)*h[i])
        if np.linalg.norm(np.diff(X, axis=0), axis=1).max() > .14+.17*max(1., np.linalg.norm(X[-1]-X[0])):          # it would leap over a doorway
            return
        rk.wand(M, spline(np.array(X), round(1.6*m)), [t, t*.75, t*.25], None, "bark", 4 if deep == 0 else 3, np.asarray(col)*g.uniform(.65, 1.25))
        if deep < 2:
            for k in range(forks if deep == 0 else 1):
                i = int(g.integers(1, m-1))
                one(U[i], V[i], b[i]+g.choice([-1, 1])*g.uniform(.5, 1.1), l*g.uniform(.30, .55), t*.6, deep+1)
    for _ in range(n):
        a = -math.pi/2 if g.random() < fall else g.uniform(0, 6.28)
        one(g.uniform(.01, .99), g.uniform(.25, 1.)*top, a+g.normal(0, .45), long*g.uniform(.5, 1.2), g.uniform(*r), 0)


def litter(M, at, r=1., n=40, seed=1, col=(1., .95, .7), long=(.10, .30)):
    g = rk.rng(seed)
    at = np.asarray(at, float)
    for i in range(round(n*.45)):          # few, short and of the floor's own tone: pale slivers all over a floor read as needles
        a, q, t = g.uniform(0, 6.28), r*math.sqrt(g.random()), g.uniform(0, 6.28)
        c = at+(q*math.cos(a), q*math.sin(a), .007)
        d = np.array([math.cos(t), math.sin(t), 0])*g.uniform(*long)*.38
        z = .004+.010*g.random()
        straw(M, [c-d+(0, 0, z), c+(d[1]*g.uniform(-.35, .35), -d[0]*g.uniform(-.35, .35), z+.008), c+d+(0, 0, z*.6)], [.009, .013, .006], np.array(col)*g.uniform(.45, .85))


def zigzag(M, a, b, z0, z1, dyes=("green", "straw", "black", "straw"), step=.075, n=6, seed=1, frame=True):
    """Split sedge woven in a zigzag of the Wardens' colours, upright between two points of the plan."""
    o = cover.patterned(M, a, b, z0, z1, FIBRE, [DYE[d] for d in dyes], step, n, seed)
    if frame:
        import decks
        f, L, A = np.array([-o[1], o[0], 0]), float(np.hypot(*(np.asarray(b, float)-a)[:2])), np.array([*np.asarray(a, float)[:2], 0])
        for q in (0, L):
            decks.pole(M, A+f*q+(0, 0, z0-.7), A+f*q+(0, 0, z1+.18), .040, .75, 6)
        for z in (z0, z1):
            decks.pole(M, A-f*.12+(0, 0, z), A+f*(L+.12)+(0, 0, z), .028, .75, 5)
    return o


def chimes(M, at, n=6, long=.7, r=.22, seed=1, col=(.42, 1.0, .78)):
    """Tubes of green copper let down from a hoop, each of its own length: what the boatmen hang from a cap's rim."""
    g, at = rk.rng(seed), np.asarray(at, float)
    t = np.linspace(0, 2*math.pi, 13)
    rk.wand(M, at-(0, 0, .5)+np.stack([r*np.cos(t), r*np.sin(t), 0*t], 1), .016, row="bark", sides=5, col=.6)
    for i in range(n):
        a = i*2*math.pi/n
        o = np.array([math.cos(a), math.sin(a), 0])*r
        l = long*g.uniform(.55, 1.2)
        rk.wand(M, [at, at+o-(0, 0, .5), at+o-(0, 0, .72)], .007, row="rope", sides=3, col=.8)
        tube(M, [at+o-(0, 0, .72), at+o-(0, 0, .72+l)], [r*.155, r*.155], 9, STRAND, np.array(col)*g.uniform(.7, 1.1), tip=True, round_=.15)


def rolled(M, a, b, r=.11, dye="straw"):
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b-a)
    rk.wand(M, [a, b], r, row="mat", sides=11, col=np.array(DYE[dye]))
    A, B = rk.frames(np.stack([a, b]), None)[1:]
    q = np.linspace(0, 4.5*math.pi, 30)
    for e, s in ((a, -1), (b, 1)):          # its end is a spiral
        k = r*(1-q/q[-1]*.9)
        X = np.stack([e+f*s*.004+(A[0]*np.cos(q)[:, None]+B[0]*np.sin(q)[:, None])*(k*w)[:, None] for w in (1., .80)])
        v0, v1 = strand.rise(FIBRE, "bark")
        sheet(M, FIBRE.mat, X, np.stack([np.stack([q*r/2]*2), np.stack([0*q+v0+.01, 0*q+v0+.03])], -1), np.broadcast_to(f*s, X.shape), np.array(DYE[dye])*.8)
        rk.wand(M, [e+f*s*-.18*1-A[0]*0, e+f*s*-.22], r*1.04, row="rope", sides=10, col=.7)


def trap(M, a, b, r=.12):
    """An eel trap: a long bottle of withies, its mouth turned in."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    P = a+(b-a)*np.array([0, .06, .3, .62, .85, 1.])[:, None]
    T, A, B = rk.frames(P, None)
    R = np.array([.80, .74, 1.25, 1.35, .85, .50])*r
    t = np.linspace(0, 2*math.pi, 11)
    d = A[:, None]*np.cos(t)[None, :, None]+B[:, None]*np.sin(t)[None, :, None]
    L = np.linalg.norm(b-a)
    X = P[:, None]+d*R[:, None, None]
    U = np.stack([np.broadcast_to(t[None]*r, X.shape[:2]), np.broadcast_to((np.array([0, .06, .3, .62, .85, 1.])*L)[:, None], X.shape[:2])], -1)/1.2
    tt = np.linspace(0, 1, 13)          # open work: split cane wound both ways round it, and rings that hold it
    rr = np.interp(tt, [0, .06, .3, .62, .85, 1.], R)
    C = a+(b-a)*tt[:, None]
    for k in range(12):
        for w in (-1, 1):
            th = k*2*math.pi/12+w*tt*2.6
            rk.wand(M, C+(A[2]*np.cos(th)[:, None]+B[2]*np.sin(th)[:, None])*rr[:, None], .0095, row="bark", sides=4, col=.80+.07*(k % 4))
    for q in np.linspace(.04, .96, 9):
        th = np.linspace(0, 2*math.pi, 13)
        rk.wand(M, a+(b-a)*q+(A[2]*np.cos(th)[:, None]+B[2]*np.sin(th)[:, None])*float(np.interp(q, tt, rr))*1.03, .011, row="bark", sides=4, col=.72)
    rk.wand(M, X[0], .013, row="bark", sides=4, col=.8)


def tray(M, at, out, r=.24, dye="straw"):
    """A winnowing tray hung flat on a wall: a coil of reed bound with dyed split, a rolled rim. at: the wall's face; out: the way it looks."""
    at, o = np.asarray(at, float), unit(np.asarray(out, float))
    s = unit(np.cross(o, (0, 0, 1.)))
    u = np.cross(s, o)
    t, q = np.linspace(0, 2*math.pi, 21), np.array([1., .80, .58, .34, .0])
    h = np.array([.075, .040, .026, .020, .018])*r/.24
    e = s*np.cos(t)[:, None]+u*np.sin(t)[:, None]
    X = np.stack([at+e*r*k+o*z for k, z in zip(q, h)])
    N = unit(o-e*np.array([.5, .3, .1, 0, 0])[:, None, None])
    v0, v1 = strand.rise(FIBRE, "bark")
    sheet(M, FIBRE.mat, X, np.stack([np.broadcast_to(t[None]*r*.6, X.shape[:2]), np.broadcast_to((v0+(v1-v0)*(.03+.9*q))[:, None], X.shape[:2])], -1), N, np.array([.75, 1.05, .8, 1.1, .7])[:, None, None]*np.array(DYE[dye])*np.ones((1, 21, 1)))
    for k, z, w, d in ((1., .078, .013, "brown"), (.72, .036, .007, "red"), (.44, .026, .006, "black"), (.14, .022, .010, "brown")):
        rk.wand(M, at+e*r*k+o*z*r/.24, w, row="rope", sides=5, col=np.array(DYE[d]))
    for i in range(12):          # the binding that holds one coil to the next
        a = i*math.pi/6+.2
        d = s*math.cos(a)+u*math.sin(a)
        rk.wand(M, [at+d*r*.16+o*.026*r/.24, at+(d*math.cos(.35)+np.cross(o, d)*math.sin(.35))*r*.68+o*.040*r/.24], .0045, row="reed", sides=3, col=np.array(DYE["red" if i % 3 == 0 else dye])*.9)
    rk.wand(M, [at+u*r*.98+o*.07*r/.24, at+u*r*1.16+o*.012], .005, row="rope", sides=3, col=.7)


hat = tray          # what hangs on a wall and looks as if one could wear it would have to be a thing to take: they hang their trays


def creepers(M, face, n=6, seed=1, r=(.012, .04), col=LIVE, top=1., long=.8, wander=1.):
    """Living roots over a wall. face(u, v) -> (point, the way it looks), u across and v up, 0 to 1. Each starts high, wanders down and forks once."""
    g = rk.rng(seed)
    for i in range(n):
        u, w = g.uniform(.05, .95), g.uniform(-.16, .16)*wander
        t = np.linspace(0, 1, 9)
        l, R = long*g.uniform(.5, 1.1), g.uniform(*r)
        U = np.clip(u+w*t+.035*wander*np.sin(t*9+i), .02, .98)
        V = np.clip(top-t*l, .01, 1.)
        P = np.array([face(a, b)[0]+face(a, b)[1]*R*.45 for a, b in zip(U, V)])
        if np.linalg.norm(np.diff(P, axis=0), axis=1).max() > .14+.17*max(1., np.linalg.norm(P[-1]-P[0])):          # it would leap from one side of a doorway to the other
            continue
        P[0] -= face(U[0], V[0])[1]*R*2
        tube(M, P, [R*1.2, R, R*.75, R*.25], 5, STRAND, col*g.uniform(.6, .95), tip=True)
        k = int(g.integers(3, 6))
        m = 9-k
        U2 = np.clip(U[k]+(g.choice([-1, 1])*g.uniform(.05, .13)*wander)*np.linspace(0, 1, m)**.7, .02, .98)
        P2 = np.array([face(a, b)[0]+face(a, b)[1]*R*.3 for a, b in zip(U2, V[k:])])
        P2[0] = P[k]
        tube(M, P2, [R*.7, R*.5, R*.2], 4, STRAND, col*g.uniform(.6, .9), tip=True)


def hair(M, P, r, n=20, long=1.2, seed=1, col=LIVE, floor=-9.):
    """Rootlets that hang from the under side of a great root whose middle is P and whose half thickness is r at each point."""
    g = rk.rng(seed)
    P, r = np.asarray(P, float), np.broadcast_to(r, len(P))
    for i in range(n):
        k = int(g.integers(1, len(P)-1))
        f = unit((P[k+1]-P[k-1])*(1, 1, 0)+1e-9)
        s = np.array([-f[1], f[0], 0])
        b = g.uniform(-.8, .8)
        p = P[k]+(P[k+1]-P[k])*g.random()+s*math.sin(b)*r[k]*.92-(0, 0, math.cos(b)*r[k]*.92)
        l = min(long*g.uniform(.3, 1.2), p[2]-floor-.05)
        if l < .15:
            continue
        w, t = g.uniform(-.22, .22, 3), g.uniform(.010, .034)
        tube(M, spline([p+(0, 0, t*3), p+(w[0]*.3, w[1]*.3, -l*.4), p+(w[0], w[2], -l*.8), p+(w[1]*1.2, w[2]*1.2, -l)], 6), [t*1.6, t, t*.7, t*.2], 4, STRAND, col*g.uniform(.55, .9))


def green(M, P, r, n=40, seed=1, size=1., kinds=("mat", "mat", "fern", "ivy", "trails"), side=.75, tint=(.85, 1., .7), k0=1, k1=None, bare=0., keep=None):
    """Moss, fern and trailers that have taken the top of a root or a lying trunk. bare: the angle either side of its top that feet keep clear; keep(p): False where none grows."""
    g = rk.rng(seed)
    P, r = np.asarray(P, float), np.broadcast_to(r, len(P))
    k1 = k1 or len(P)-1
    for i in range(n):
        k = int(g.integers(k0, k1))
        f = unit(P[k]-P[k-1])
        s = unit(np.cross(f, (0, 0, 1.)))
        up = np.cross(s, f)
        b = g.normal(0, side*.6)
        b += math.copysign(bare, b)
        o = s*math.sin(b)+up*math.cos(b)
        p = P[k-1]+(P[k]-P[k-1])*g.random()+o*r[k]*.96
        if keep and not keep(p):
            continue
        kind = kinds[int(g.integers(len(kinds)))]
        S = size*g.uniform(.45, 1.)
        c = np.array(tint)*g.uniform(.6, 1.05)
        a = g.uniform(0, 6.28)
        e = unit(np.cross(o, s)*math.cos(a)+s*math.sin(a))
        if kind == "mat":
            rk.card(M, p-o*.03-e*S*.4, np.cross(o, e)*S*.9, e*S*.8+o*.05, "mat", c, out=o)
        elif kind in ("fern", "ivy"):
            for q in range(3 if kind == "fern" else 2):
                h = a+q*2.1
                d = unit(e*math.cos(h)+np.cross(o, e)*math.sin(h))
                rk.card(M, p-o*.05, unit(np.cross(d, o))*S*.55, d*S*.55+o*S*.62, kind, c, out=unit(o+d*.4), both=True)
        else:
            d = s*(1 if b > 0 else -1)
            q = p+d*r[k]*.12
            rk.card(M, q-(0, 0, S*1.1), f*S*.6, (0, 0, S*1.1), "trails", c, out=unit(d+(0, 0, .3)), both=True)


def pegs(M, a, b, n=6, seed=1, long=.45, dyes=("green", "straw", "brown", "red", "black")):
    """A peeled pole with pegs along a wall between two points of its face, and on the pegs cane rings, bundles of reed and coils of cord."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit((b-a)*(1, 1, 0))
    o = np.array([-f[1], f[0], 0])          # it looks to the left of the way from a to b
    rk.wand(M, [a-f*.08, (a+b)/2+(0, 0, .012), b+f*.08], .026, row="bark", sides=6, col=.62)
    for i in range(n):
        p = a+(b-a)*(i+.5)/n
        rk.wand(M, [p, p+o*.06+(0, 0, .004), p+o*.13+(0, 0, .035)], [.014, .012, .009], row="bark", sides=5, col=.8)
        p = p+o*.085
        k = (i+int(g.integers(2))) % 3
        if k == 0:
            bunch(M, p, long*g.uniform(.9, 1.2), g) if i % 2 else hank(M, p, long*g.uniform(.8, 1.15), g.uniform(.045, .06), DYE[dyes[int(g.integers(len(dyes)))]], g)
        elif k == 1:          # a coil of cord
            r, t = g.uniform(.09, .14), np.linspace(0, 2*math.pi, 10)
            for j in range(3):
                q = r*(1+.05*j)
                rk.wand(M, p-(0, 0, q*1.25)+f*(q*np.sin(t))[:, None]+np.array([0, 0, 1.])*(q*1.25*np.cos(t))[:, None]+o*(.012*j-.02), .011, row="rope", sides=3, col=np.array(DYE[("straw", "brown")[i % 2]])*g.uniform(.7, 1.))
        else:          # split withies, bound twice
            for j in range(7):
                e = f*.035*math.cos(j*2.4)*math.sqrt(j/7)*1.6+o*.03*math.sin(j*2.4)*math.sqrt(j/7)
                rk.wand(M, [p+e+(0, 0, .02), p+e*1.1-(0, 0, long*1.5*g.uniform(.85, 1.1))], .009, row="bark", sides=4, col=np.array(DYE["straw"])*g.uniform(.6, 1.05))
            for z in (.10, long*1.1):
                rk.wand(M, [p-(0, 0, z), p-(0, 0, z+.04)], .062, row="rope", sides=7, col=.6)


def billets(M, at, along, n=(5, 4, 3), long=.7, r=.075, seed=1, col=(1.05, .95, .75)):
    """Split wood stacked to season: each row lies in the hollows of the one under it."""
    g = rk.rng(seed)
    at, f = np.asarray(at, float), unit(np.asarray(along, float)*(1, 1, 0))
    s = np.array([-f[1], f[0], 0])
    for j, m in enumerate(n):
        for i in range(m):
            c = at+s*((i-(m-1)/2)*r*2.05)+(0, 0, r*.92+j*r*1.72)
            l, R, w = long*g.uniform(.88, 1.08)/2, r*g.uniform(.86, 1.02), f*g.uniform(-.04, .04)
            tube(M, [c-f*l+w, c+w, c+f*l+w], [R, R*1.03, R*.96], 7, HEART, np.array(col)*g.uniform(.65, 1.05), tip=False)
            for e in (-1, 1):
                t = np.arange(7)*2*math.pi/7*e
                M.poly(HEART, c+w+f*e*l*.998+s*(R*np.cos(t))[:, None]+np.array([0, 0, 1.])*(R*np.sin(t))[:, None] if np.cross(s, (0, 0, 1.)) @ f > 0 else (c+w+f*e*l*.998+s*(R*np.cos(t))[:, None]+np.array([0, 0, 1.])*(R*np.sin(t))[:, None])[::-1], None, 1.2)
    w = max(n)*r
    M.hull(np.array([at+f*x*long/2+s*y*w+(0, 0, z) for x in (-1, 1) for y in (-1, 1) for z in (0, len(n)*r*1.75)]))


def drift(P, seed=1):
    """A slow, uneven number from 0 to 1 over space: where moss or a stain has taken and where it has not."""
    p = rk.rng(seed).uniform(0, 6.28, 9)
    x, y, z = np.asarray(P, float)[..., 0], np.asarray(P, float)[..., 1], np.asarray(P, float)[..., 2]
    v = np.sin(1.1*x+.7*y+p[0])*np.sin(.9*y-.6*z+p[1])+.7*np.sin(2.3*x-1.7*z+p[2])*np.sin(2.1*y+1.3*x+p[3])+.5*np.sin(5.1*x+3.7*y+p[4])*np.sin(4.3*z-2.9*y+p[5])
    return np.clip(.5+.42*v, 0, 1)


def mossy(M, amount=.9, mats=(STRAND, rk.BARK), low=None, seed=1, tint=(.56, .86, .30), foot=1.6, sides=.05):
    """Moss as a colour of the bark itself, thick on what looks up and, with low=, on every side near that height; sides: how far it hangs down over the flanks. Cards alone lie on it like leaves that fell. No triangle is added."""
    t = np.array(tint)
    for k in mats:
        rows = M.parts.get(k, [])
        for i, (P, U, C, N) in enumerate(rows):
            P, N = np.asarray(P), np.asarray(N)
            u = np.clip(N[..., 2]*1.25+sides, 0, 1)
            if low is not None:
                u = np.maximum(u*np.clip(1.2-(P[..., 2]-low)/9, .25, 1), .95*np.exp(-np.clip(P[..., 2]-low, 0, None)/foot))
            u = np.clip(u*amount*(.25+1.15*drift(P, seed)), 0, .96)[..., None]
            rows[i] = (P, U, np.asarray(C)*(1-u)+np.asarray(C)*t*u*1.12, N)
    return M


def pad_(M, p, r, g, col=(1., 1., 1.), high=.30):
    """One cushion of moss on level ground."""
    p = np.asarray(p, float)
    A = np.linspace(0, 2*math.pi, 11)
    R, t = np.array([1.05, .90, .62, .30, 0.]), high*r*np.array([-.16, .34, .78, .97, 1.02])*g.uniform(.7, 1.2)
    e = r*(1+.20*np.sin(2*A+g.uniform(0, 6))+.13*np.sin(3*A+g.uniform(0, 6)))
    X = np.stack([p[0]+R[:, None]*e*np.cos(A), p[1]+R[:, None]*e*np.sin(A), p[2]+t[:, None]*(1+.16*np.sin(5*A+p[0]*9)*(R[:, None] > .2))], -1)
    X[:, -1], X[-1] = X[:, 0], X[-1].mean(0)
    N = np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+(0, 0, 1e-7)
    N = unit(np.where(N[..., 2:] < 0, -N, N))
    N[-1] = (0, 0, 1)
    rk.sheet(M, rk.PADS, X, X[..., :2]/.7+g.random(2), N, np.array([.42, .72, .92, 1., 1.])[:, None, None]*np.array(col)*g.uniform(.7, 1.08)*np.ones((1, 11, 1)))


def cushions(M, n=120, size=(.10, .34), mats=(STRAND, rk.BARK), up=.25, low=None, foot=1.2, high=.28, seed=1, col=(1., 1., 1.), keep=None, into=None, drift_=.45, off=(0, 0, 0), fine=False):
    """Moss that stands off the bark: n cushions grown together in drifts, each moulded to what is under it, thick in its middle, its edge let into the wood.
    up: the least its ground may face the sky; low: a height near which it grows on every side. into: another model they are laid in (its place from M's: off). About 70 triangles each."""
    from scipy.spatial import cKDTree
    g = rk.rng(seed*17+3)
    V, O = [], []
    for k in mats:
        for P, U, C, N in M.parts.get(k, []):
            V.append(np.asarray(P, float).reshape(-1, 3)), O.append(np.asarray(N, float).reshape(-1, 3))
    if not V:
        return M
    V, O = np.concatenate(V), unit(np.concatenate(O)+1e-12)
    T = cKDTree(V)
    w = np.clip((O[:, 2]-up)/.35, 0, 1)
    if low is not None:
        w = np.maximum(w, np.exp(-np.clip(V[:, 2]-low, 0, None)/foot)*(O[:, 2] > -.35))
    w = w*(drift(V, seed) > drift_)
    if keep is not None:
        w = w*np.array([bool(keep(p)) for p in V]) if w.any() else w
    if w.sum() <= 0:
        return M
    D = M if into is None else into
    n_ = 19 if fine else 11          # fine: for an eye an arm's length off
    A = np.linspace(0, 2*math.pi, n_)
    R, H_ = (np.array([1.06, .97, .84, .64, .36, 0.]), np.array([-.16, .16, .50, .80, .97, 1.02])) if fine else (np.array([1.06, .90, .62, .30, 0.]), np.array([-.16, .34, .78, .97, 1.02]))
    L_ = np.interp(H_, [-.16, .34, .78, 1.], [.42, .72, .92, 1.])
    for c in g.choice(len(V), n, p=w/w.sum()):
        p, o = V[c], O[c]
        r = g.uniform(*size) if g.random() < .6 else size[0]*g.uniform(.7, 1.6)
        t1 = unit(np.cross(o, (.3, .2, 1.) if abs(o[2]) < .9 else (1., 0, .2)))
        t2 = np.cross(o, t1)
        e = 1+.20*np.sin(2*A+g.uniform(0, 6))+.13*np.sin(3*A+g.uniform(0, 6))
        a, b = g.uniform(.8, 1.35), g.uniform(.7, 1.)
        Q = p+(R[:, None]*r*e)[..., None]*(np.cos(A)[None, :, None]*t1*a+np.sin(A)[None, :, None]*t2*b)
        d, j = T.query(Q.reshape(-1, 3))
        if d.max() > .40*r+.05 or np.abs(np.einsum("...k,...k->...", Q.reshape(-1, 3)-V[j], O[j])).max() > .5*r:          # past the edge of what it would lie on
            continue
        v, m = V[j].reshape(Q.shape), O[j].reshape(Q.shape)
        h = np.einsum("...k,...k->...", Q-v, m)
        X = Q-m*np.clip(h, -.5*r, .5*r)[..., None]
        m = unit(m.mean((0, 1))*.5+m*.5+1e-9)
        t = high*r*H_*g.uniform(.7, 1.2)
        X = X+m*(t[:, None]*(1+.16*np.sin(5*A+c)*(R[:, None] > .2)+.07*np.sin(9*A+R[:, None]*11+c)*(R[:, None] > .2)))[..., None]
        X[:, -1], X[-1] = X[:, 0], X[-1].mean(0)
        N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0))+m*1e-6)
        N = np.where((N*m).sum(-1, keepdims=True) < 0, -N, N)
        N[0] = unit(N[0]*.6+m[0]*.6)
        N[-1] = m[-1]
        N[:, -1] = N[:, 0]
        q = g.random(2)
        U = np.stack([(X-p) @ t1/.7+q[0], (X-p) @ t2/.7+q[1]], -1)
        k = L_[:, None, None]*np.array(col)*g.uniform(.70, 1.08)*np.ones((1, n_, 1))
        rk.sheet(D, rk.PADS, X+np.asarray(off, float), U, N, k)
    return M


def stained(M, mats, amount=.7, seed=1, tint=(.66, .50, .34), low=None, foot=2.5):
    """Damp, bruising and the droppings of years on pale flesh: brown in drifts that run down, darkest at the foot."""
    t = np.array(tint)
    for k in mats:
        rows = M.parts.get(k, [])
        for i, (P, U, C, N) in enumerate(rows):
            P = np.asarray(P)
            u = drift(P*(1.6, 1.6, .35), seed)**1.4+.35*drift(P*(4.2, 4.2, .8), seed+1)
            if low is not None:
                u = u*.8+.9*np.exp(-np.clip(P[..., 2]-low, 0, None)/foot)
            u = np.clip(u*amount, 0, .95)[..., None]
            rows[i] = (P, U, np.asarray(C)*(1-u+t*u), N)
    return M


def undergrowth(M, ground, spots, seed=1, tint=(.80, .95, .66), size=1., keep=None):
    """Moss, fern and creeper over bare mud. ground(x, y) -> height; spots: (x, y, how wide the patch is, how many plants); keep(x, y): False where feet go."""
    g = rk.rng(seed)
    up = np.array([0, 0, 1.])
    for x, y, r, n in spots:
        for i in range(n):
            a, q = g.uniform(0, 6.28), r*math.sqrt(g.random())
            u, v = x+q*math.cos(a), y+q*math.sin(a)
            z = float(ground(u, v))
            if z < .06 or keep and not keep(u, v):
                continue
            e = .2
            o = unit(np.array([float(ground(u-e, v))-float(ground(u+e, v)), float(ground(u, v-e))-float(ground(u, v+e)), 2*e]))
            p, S, c, h = np.array([u, v, z]), size*g.uniform(.5, 1.05), np.array(tint)*g.uniform(.55, 1.05), g.uniform(0, 6.28)
            f = unit(np.cross(o, np.array([math.cos(h), math.sin(h), 0])))
            if i % 5 != 3:          # moss and creeper that lie on the mud, flat, their edge let into it
                s = np.cross(o, f)
                rk.card(M, p+o*.012-f*S*.40, s*S*.8, f*S*.8+o*.004, "mat" if i % 5 < 3 else "ivy", c, bend=.03, out=o)
            else:
                for k in range(4):
                    t = h+k*1.57+g.uniform(-.3, .3)
                    d = np.array([math.cos(t), math.sin(t), 0])
                    rk.card(M, p-up*.05, np.cross(d, up)*S*.42, d*S*.46+up*S*.38, "fern", c, out=unit(up+d*.4), both=True)


def tuft(M, p, h=.3, n=6, g=None, col=(.62, .80, .36), up=(0, 0, 1.), spread=.55, w=.02):
    """Grass, sedge or reed from one foot: blades that rise together and fall outward."""
    p, up = np.asarray(p, float), unit(np.asarray(up, float))
    a = unit(np.cross(up, (.31, .95, .1)))
    b = np.cross(up, a)
    t0 = g.uniform(0, 6.28)
    for i in range(n):
        t = t0+i*2.4
        d = a*math.cos(t)+b*math.sin(t)
        l, s = h*g.uniform(.6, 1.15), spread*g.uniform(.3, 1.2)
        q = p+d*.03*(i % 3)
        straw(M, [q-up*.03, q+up*l*.42+d*l*s*.12, q+up*l*(.80-.08*s)+d*l*s*.48, q+up*l*(1-.35*s)+d*l*s], [w, w*.95, w*.65, w*.08], np.asarray(col)*.62*g.uniform(.6, 1.25), up=unit(up+d*.25), both=True)


def pad(M, p, r, g, col=(.34, .56, .26)):
    """A lily's leaf on the water, notched, its rim a little up."""
    t = np.linspace(.12, 2*math.pi-.12, 11)+g.uniform(0, 6.28)
    q = np.array([.06, .6, 1.])
    X = np.stack([p[0]+q[:, None]*r*np.cos(t), p[1]+q[:, None]*r*np.sin(t), np.broadcast_to(p[2]+np.array([.004, .006, .020])[:, None], (3, 11))+.006*np.sin(t*3)*q[:, None]], -1)
    sheet(M, rk.FLESH, X, np.stack([np.broadcast_to(q[:, None]*r, (3, 11)), np.broadcast_to(t*.25, (3, 11))], -1), np.broadcast_to((0, 0, 1.), X.shape), np.array([.7, 1., .82])[:, None, None]*np.ones((1, 11, 1))*np.asarray(col)*g.uniform(.7, 1.2))


def margin(ground, box, n=1500, seed=1, keep=None, tall=1.5):
    """What grows where land meets water, and thins out up the bank: (reeds and lily leaves, grass and fallen blades), two models. box: x0, y0, x1, y1; the water stands at 0.
    Growth stands in stands: where one reed is there are twenty."""
    from lite import mesh
    g, R, G_ = rk.rng(seed), mesh.Mesh(), mesh.Mesh()
    ph = g.uniform(0, 6.28, 4)
    thick = lambda x, y: .5+.5*math.sin(x*.9+ph[0]+1.3*math.sin(y*.5))*math.sin(y*.8+ph[1]+math.sin(x*.4+ph[2]))
    for _ in range(n):
        x, y = g.uniform(box[0], box[2]), g.uniform(box[1], box[3])
        z, k = float(ground(x, y)), thick(x, y)
        if keep and not keep(x, y):
            continue
        if -.62 < z < .04 and g.random() < k*1.1:
            tuft(R, (x, y, z), tall*g.uniform(.6, 1.1)+max(0, -z), 4, g, (.60, .88, .40) if g.random() < .75 else (1., .86, .55), spread=.24, w=.030)
        elif -1.3 < z < -.30 and k > .55 and g.random() < .5:
            for i in range(int(g.integers(3, 8))):
                pad(R, (x+g.normal(0, .5), y+g.normal(0, .5), .006), g.uniform(.10, .24), g)
        elif z >= .04 and g.random() < k*(1. if z < .5 else .55)*.42:
            dry = g.random() > .82
            for _ in range(3 if k > .6 else 2):          # a tuft is a clump: single blades all over read as stubble
                u, v = x+g.normal(0, .09), y+g.normal(0, .09)
                tuft(G_, (u, v, float(ground(u, v))), g.uniform(.16, .36), 5, g, (1., .84, .52) if dry else (.52, .78, .30), spread=.75, w=.022)
            if g.random() < .5:
                a = g.uniform(0, 6.28)
                d = np.array([math.cos(a), math.sin(a), 0])*g.uniform(.06, .16)
                q = np.array([x+g.normal(0, .4), y+g.normal(0, .4), 0])
                q[2] = float(ground(q[0], q[1]))+.012
                straw(G_, [q-d, q+(0, 0, .012), q+d], [.012, .016, .008], np.array([1.2, .92, .58])*g.uniform(.6, 1.1))
    return R, G_


def pelt(M, at, yaw, w=.95, l=1.15, drop=.24, seed=1, col=(.62, .46, .32), pale=None):
    """A fur thrown over a bed or a bench: at, the middle of the top it lies on; its front edge, the way `yaw` turns +y, hangs `drop` down. Too heavy for a bag: part of the bed.
    w: how deep the top is; l: how long the skin is along it. drop 0: it lies on a floor."""
    at, col = np.asarray(at, float), np.asarray(col, float)
    face = drape.lying(at+(0, 0, .012), yaw, w if drop else 9., (1,), seed, .016 if drop else .006)          # it falls over the bed's front edge alone
    f = (lambda x, y: face(x, y+drop*.5)) if drop else face
    drape.fur(M, f, rk.FUR, (l, w+drop), col*.72, np.minimum(col*1.75+.10, 1.) if pale is None else pale, seed, turn=.12*(seed % 3-1), long=.13 if drop else .10)


def quiver(M, p, axis, out, long=.62, r=.055, n=7, seed=1):
    """A hide case of arrows hung on a wall, part of it: p its middle."""
    g = rk.rng(seed)
    p, T = np.asarray(p, float), unit(np.asarray(axis, float))
    P = [p-T*long/2, p-T*long*.3, p+T*long*.1, p+T*long/2]
    tube(M, P, [r*.75, r*.95, r, r*1.12], 10, STRAND, np.array([.62, .36, .22]), tip=False)
    for q in (-.36, -.02, .44):
        bound(M, p+T*long*q, T, r*1.05, 3, .008, np.array([.95, .78, .52]), 9)
    a = unit(np.cross(T, out))
    for i in range(n):
        o = a*r*.62*math.cos(i*2.4)*math.sqrt(i/n)+np.asarray(out, float)*r*.62*math.sin(i*2.4)*math.sqrt(i/n)
        e = p+T*(long*.5+g.uniform(.10, .17))+o*1.3
        rk.wand(M, [p+T*long*.42+o, e], .0045, row="reed", sides=3, col=.95)
        for k in range(3):          # three vanes of feather
            b = unit(a*math.cos(k*2.1)+np.asarray(out, float)*math.sin(k*2.1))
            straw(M, [e-T*.075+b*.010, e-T*.035+b*.013, e-T*.004+b*.009], [.018, .022, .010], np.array([.8, .74, .62])*g.uniform(.5, 1.2), up=unit(np.cross(T, b)))
    rk.wand(M, [p-T*long*.36+a*r, p+a*(r+.10)+T*.1, p+T*long*.44+a*r], .008, row="rope", sides=3, col=.6)
