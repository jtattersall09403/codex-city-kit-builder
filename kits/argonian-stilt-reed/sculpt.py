"""Figures in stone. A shape is said as distances to simple solids melted into each other (a skull, a jaw, a nose, a fold), and a net of points is let down on it from a middle or an axis,
closest where there is most to see. So a face has eyes, lips and a brow, and every light on it is smooth.

    sculpt.head(m, at, yaw, k)            # a head on its neck, its chin about .10 k over `at`, looking to -y
    sculpt.bust(m, at)                    # a Roman's head and draped shoulders on a turned foot
    sculpt.figure(m, high, seed)          # a robed figure, one arm lost"""
from stock import *  # noqa: F403
from stock import WHITE, Mesh, V, Z, chance, craft, math, np

ROWS = craft.Stock(WHITE, dict(all=(.02, .11)), 4., "stone")
PALE = np.array([.90, .90, .82])


def ball(P, c, r):
    """Distance to an ellipsoid, near enough close to its skin."""
    q = (P-np.asarray(c, float))/np.asarray(r, float)
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q/np.asarray(r, float), axis=-1)
    return k0*(k0-1)/np.maximum(k1, 1e-9)


def rod(P, a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b-a
    t = np.clip(((P-a) @ d)/(d @ d), 0, 1)
    return np.linalg.norm(P-a-t[..., None]*d, axis=-1)-(r0+((r0 if r1 is None else r1)-r0)*t)


def melt(a, b, k=.012):
    h = np.clip(.5+.5*(b-a)/k, 0, 1)
    return b*(1-h)+a*h-k*h*(1-h)


def dig(a, b, k=.006):
    return -melt(-a, b, k)


def let_down(f, O, D, far=.6, near=0., steps=44):
    """Where rays from O along D last leave the solid f < 0: from outside in, then halved."""
    t = np.full(O.shape[:-1], far)
    for _ in range(steps):
        d = f(O+D*t[..., None])
        t = np.maximum(near, t-np.maximum(d, 0)*.8)
    return O+D*t[..., None]


def face(P, laurel=False, old=.5):
    """A man of the old town, his head's middle over 0; z from the chin's root at .03 to the crown at .255."""
    d = ball(P, (0, .018, .165), (.076, .098, .088))
    d = melt(d, ball(P, (0, -.022, .110), (.059, .073, .088)), .022)
    s = P*np.array([1., 1., 1.])
    s[..., 0] = np.abs(s[..., 0])
    d = melt(d, ball(P, (0, -.070, .040), (.024, .022, .018)), .022)          # chin
    d = melt(d, rod(s, (.047, -.012, .072), (.016, -.066, .040), .014), .02)          # jaw
    d = melt(d, ball(s, (.040, -.062, .118), (.020, .018, .014)), .018)          # cheekbone
    d = dig(d, ball(s, (.0305, -.104, .1395), (.0185, .020, .0125)), .010)          # the eye's hollow
    d = melt(d, rod(s, (.009, -.093, .157), (.048, -.074, .154), .0085, .006), .009)          # brow
    d = melt(d, ball(s, (.0305, -.0795, .1385), (.0135, .0125, .0125)), .003)          # eyeball
    d = melt(d, rod(s, (.018, -.0885, .1455), (.043, -.081, .1445), .0030), .003)          # its upper lid
    d = melt(d, rod(s, (.019, -.0875, .1320), (.042, -.0805, .1325), .0024), .003)
    d = melt(d, rod(P, (0, -.094, .150), (0, -.1135, .107), .0072, .0095), .009)          # nose
    d = melt(d, ball(s, (.0105, -.100, .102), (.0075, .011, .0070)), .005)
    d = dig(d, rod(P, (0, -.101, .094), (0, -.098, .084), .0030), .004)
    d = melt(d, rod(s, (0, -.0935, .0815), (.0250, -.0800, .0765), .0068, .0030), .004)          # lips
    d = melt(d, rod(s, (0, -.0925, .0660), (.0210, -.0800, .0705), .0078, .0036), .004)
    d = dig(d, rod(s, (0, -.1010, .0738), (.0275, -.0835, .0735), .0024), .002)
    d = dig(d, rod(s, (.019, -.096, .096), (.037, -.078, .076), .0016*(1+old)), .008)          # a line from nose to mouth
    d = melt(d, ball(s, (.076, .012, .126), (.010, .020, .031)), .006)          # ear
    d = dig(d, ball(s, (.088, .006, .128), (.009, .010, .019)), .005)
    d = melt(d, rod(P, (0, .012, .09), (0, .018, -.10), .053, .060), .030)          # neck
    a, z = np.arctan2(P[..., 0], -P[..., 1]), P[..., 2]          # his hair, in locks combed forward
    line = .188+.010*np.cos(a*3)-np.clip((np.abs(a)-1.05)/.5, 0, 1)*.070-np.clip((np.abs(a)-1.9)/.6, 0, 1)*.045
    on = np.clip((z-line)/.010, 0, 1)
    row = (z-.10)*52
    lock = np.abs(np.sin(a*8+np.floor(row)*1.7))**.7*np.abs(np.sin((row % 1)*math.pi))**.6
    d = d-on*(.0035+.0085*lock*(1-.45*np.clip((np.abs(a)-.9)/.4, 0, 1)*np.clip((.20-z)/.03, 0, 1)))
    if laurel:
        w = np.exp(-((z-.205-.012*np.cos(a))/.010)**2)
        d = d-w*(.010+.006*np.abs(np.sin(a*11)))
    return d


def _skin(m, G, at, yaw, k, col, hollow, wrap=True, stock=ROWS):
    """The net as a smooth skin, darker where it is hollow: hollow holds a share 0..1 for each point."""
    c, s = math.cos(yaw), math.sin(yaw)
    Q = np.stack([c*G[..., 0]-s*G[..., 1], s*G[..., 0]+c*G[..., 1], G[..., 2]], -1)*k+np.asarray(at, float)
    n, w = G.shape[:2]
    a, b = stock.rows["all"]
    room = (b-a)*stock.metres
    U = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=-1).mean(1))]
    A = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=-1).mean(0))]
    f = np.abs(((A/room) % 2)-1)
    uv = np.stack(np.broadcast_arrays((U/stock.metres+.37)[:, None], np.asarray(stock.v("all", .04+.92*f))[None]), -1)
    C = np.clip(np.asarray(col)*(1-hollow)[..., None], 0, 1)
    o = Q[n//2].mean(0)
    p = np.cross(Q[n//2, 1]-Q[n//2, 0], Q[n//2+1, 0]-Q[n//2, 0]) @ (Q[n//2, 0]-o)
    m.grid(stock.mat, Q, uv, C, True, flip=bool(p < 0))


def _hollow(f, G, O, r=.012):
    """How shut in each point is: what lies in front of it a little way out."""
    N = np.zeros_like(G)
    for i in range(3):
        e = np.zeros(3)
        e[i] = .002
        N[..., i] = f(G+e)-f(G-e)
    N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]
    return np.clip((r-f(G+N*r))/r*1.5+(2*r-f(G+N*2*r))/r*.45, 0, .55)


def head(m, at=(0, 0, 0), yaw=0., k=1., fine=1., col=PALE, laurel=False, low=-.09):
    """fine 1 is for one seen from a step away (about 3,600 triangles); .5 for one in a street."""
    na, nz = int(56*fine), int(34*fine)
    q = np.linspace(-1, 1, na+1)
    A = math.pi*(.30*q+.70*q**3)          # most of the lines fall on the face
    f = lambda P: face(P, laurel)
    rows = []
    for t in np.linspace(low, .098, max(3, int(6*fine))):          # the neck from its axis, level
        O = np.zeros((na+1, 3))
        O[:, 1:] = (.014, t)
        D = np.stack([np.sin(A), -np.cos(A), np.zeros(na+1)], -1)
        rows.append((O, D))
    cut = len(rows)
    rows = rows[:max(2, cut-2)]
    c = V(0, -.004, .128)
    w = np.linspace(-.92, 1.56, 400)          # and most of the rows between chin and brow
    w = np.interp(np.linspace(0, 1, nz), (lambda c_: c_/c_[-1])(np.cumsum(1+2.2*np.exp(-((w+.22)/.34)**2))), w)
    for e in w:
        O = np.broadcast_to(c, (na+1, 3)).copy()
        D = np.stack([np.sin(A)*math.cos(e), -np.cos(A)*math.cos(e), np.full(na+1, math.sin(e))], -1)
        rows.append((O, D))
    O, D = (np.array([r[i] for r in rows]) for i in (0, 1))
    G = let_down(f, O, D, .24)
    _skin(m, G, at, yaw, k, col, _hollow(f, G, O), stock=ROWS)
    return m


def bust(m, at=(0, 0, 0), k=1., fine=1., col=PALE):
    """Head and draped shoulders cut round below, on a turned foot: about .66 k high, looking to -y."""
    def f(P):
        z = P[..., 2]
        d = ball(P, (0, .020, -.120), (.185, .088, .062))          # shoulders
        d = melt(d, ball(P, (0, .004, -.200), (.140, .102, .135)), .05)
        d = melt(d, rod(P, (0, .018, .02), (0, .018, -.12), .056, .078), .05)
        # the cloak: folds that fall from the left shoulder over the breast to the right side
        s = P[..., 0]*.80+(z+.10)*1.0
        on = np.clip((-P[..., 0]*.55-(z+.085)*1.+.055)/.02, 0, 1)*np.clip((.02-z-.085)/.02, 0, 1)
        d = d-on*(.010+.011*np.abs(np.sin(s*40+np.sin(P[..., 0]*18)*.7))**1.4*1.7)
        nk = np.clip((P[..., 0]*.55+(z+.085)-.055)/.02, 0, 1)*np.clip((-.075-z)/.02, 0, 1)          # under it a shirt with small pleats
        return d-nk*.0035*np.abs(np.sin(P[..., 0]*150))
    na = int(60*fine)
    A = np.linspace(-math.pi, math.pi, na+1)
    S = np.r_[np.linspace(-.335, -.075, int(28*fine)), -.060, -.045, -.030]
    O = np.zeros((len(S), na+1, 3))
    O[..., 1], O[..., 2] = .012, S[:, None]
    D = np.stack(np.broadcast_arrays(np.sin(A)[None], -np.cos(A)[None], np.zeros((len(S), 1))), -1)
    G = let_down(f, O, D, .34)
    cut = np.clip((S+.335)/.10, 0, 1)**.5          # rounded off below, as a bust is
    G = O+(G-O)*(.30+.70*cut)[:, None, None]
    G[-1] = O[-1]+(G[-1]-O[-1])*.6          # shut on the neck
    foot = V(*at)
    _skin(m, G, foot+Z*.405*k, 0, k, col, _hollow(f, G, O)*(cut > .6)[:, None], stock=ROWS)
    head(m, foot+Z*.405*k, .22, k, fine, col)
    craft.turned(m, foot, Z, [(0, .098*k), (.022*k, .100*k), (.030*k, .088*k), (.040*k, .060*k), (.052*k, .050*k), (.066*k, .056*k), (.076*k, .070*k), (.086*k, .062*k)], ROWS, "all", sides=20, col=col*.95)
    return m


def figure(m, high=1.75, seed=0, fine=.7, col=PALE, tide=None):
    """A robed figure, weight on one leg, one arm lost at the shoulder, the other hand holding its cloak to the breast. tide: how much of it, from the foot, is dark with weed."""
    k = high/1.75
    g = chance(("figure", seed))
    p, tilt = g.uniform(0, 6), g.uniform(-.25, .25)

    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        sway = .030*np.sin(z*2.2+.4)
        Q = P-np.stack([sway, np.zeros_like(z), np.zeros_like(z)], -1)
        x = Q[..., 0]
        d = rod(Q, (0, .01, .0), (0, .01, .80), .205, .150)
        d = melt(d, ball(Q, (0, .01, .92), (.165, .125, .17)), .06)
        d = melt(d, ball(Q, (0, .005, 1.18), (.170, .115, .21)), .07)
        d = melt(d, ball(Q, (0, .012, 1.36), (.215, .090, .075)), .05)
        d = melt(d, rod(Q, (0, .012, 1.36), (0, .012, 1.50), .082, .066), .05)
        d = melt(d, rod(Q, (.07, -.10, .50), (.055, -.045, .92), .065, .09), .06)          # the knee that is bent
        a = np.arctan2(x, -y)
        low = np.clip((1.02-z)/.35, 0, 1)          # skirts in long folds, deeper to the hem
        d = d-low*(.012+.036*np.clip((1.0-z), 0, 1))*np.abs(np.sin(a*3.5+p+.6*np.sin(z*3+a)))**1.3
        s = x*.75+(z-1.12)          # and the cloak across him
        on = np.clip((.30-np.abs(s-.02))/.03, 0, 1)*np.clip((z-.62)/.05, 0, 1)*np.clip((1.40-z)/.04, 0, 1)
        d = d-on*(.012+.024*np.abs(np.sin(s*24+.6*np.sin(a*2)))**1.3)
        d = melt(d, rod(Q, (.205, .01, 1.34), (.250, -.015, 1.10), .056, .050), .03)
        d = melt(d, rod(Q, (.250, -.015, 1.10), (.085, -.150, 1.14), .046, .034), .03)
        d = melt(d, ball(Q, (.055, -.158, 1.15), (.042, .026, .030)), .015)
        d = melt(d, rod(Q, (-.205, .012, 1.34), (-.235, .005, 1.24), .058, .050), .03)          # the stump
        return d
    na = int(64*fine)
    A = np.linspace(-math.pi, math.pi, na+1)
    S = np.r_[np.linspace(0, 1.0, int(22*fine)), np.linspace(1.03, 1.47, int(34*fine))]
    O = np.zeros((len(S), na+1, 3))
    O[..., 0], O[..., 1], O[..., 2] = (.030*np.sin(S*2.2+.4))[:, None], .01, S[:, None]
    D = np.stack(np.broadcast_arrays(np.sin(A)[None], -np.cos(A)[None], np.zeros((len(S), 1))), -1)
    G = let_down(f, O, D, .5)
    wet = 0. if tide is None else tide
    c = np.asarray(col)*np.ones(G.shape)
    z = G[..., 2:3]*k
    slime = np.clip((wet+.12+.10*np.sin(G[..., :1]*22+p)-z)/.22, 0, 1) if tide else np.zeros_like(z)
    c = c*(1-slime*np.array([.52, .42, .60]))
    _skin(m, G, (0, 0, 0), 0., k, c, _hollow(f, G, O, .035), stock=ROWS)
    head(m, V(.030*math.sin(1.47*2.2+.4)*k, 0, 1.475*k), tilt, k*1.10, fine, col, laurel=seed % 2 == 0)
    craft.member(m, (-.27*k, .01, .02), (.27*k, .01, .02), .50*k, .09, craft.Stock(WHITE, dict(all=(.008, .118)), 4., "stone"), "all", arris=.012, col=np.asarray(col)*(.6 if tide else .9))
    return m
