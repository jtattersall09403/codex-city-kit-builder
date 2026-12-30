"""Soft and small things with body: woven cloth with folds, a hem and stripes, rolled bedding, lashings that go round and across, lumps, embers, feathers, leaves, fish and skulls.

    weave.cloth(m, P, col, bands=weave.stripes('rose', n))       # over a grid of points P[i, j]; the stripes run along j and change along i
    weave.roll(m, (0, 0, 0), .5, .09)                            # bedding rolled up, its spiral at both ends
    weave.lash(m, at, axis, r, 4)                                # rope wound round and then across a joint
`hang.py` and `gear.py` are written with it. The weave is the reed sheet's own (`cane` a plain cloth, `mat` a figured one), laid finer by `fine`: the dyed sheet has no thread in it when seen from near."""
import contextlib

from stock import *  # noqa: F403
from stock import BEAST, CLAY, REED, WOOD, Mesh, V, Z, beasts, chance, craft, math, np, unit
from lite import cover

run = cover.run
NEAR = [True]          # False while a scene out of doors is built: things there are seen from a few metres and share one view's triangles


@contextlib.contextmanager
def seen(near):
    """Build what is inside for an eye at arm's length (near), or for one a few metres off."""
    was, NEAR[0] = NEAR[0], near
    try:
        yield
    finally:
        NEAR[0] = was

EMBER = craft.Stock("SrGlass", dict(all=(.20, .235)), 1., "glass")          # a spot of the glass with no slat in it
POTTERY = craft.Stock(CLAY, dict(all=(.05, .30)), 4., "stone")

# (metres, tint) of the stripes of each cloth, over and over: the names are those of the dyed sheet
DYE = dict(rose=((.075, (.98, .43, .30)), (.018, (1., .86, .52)), (.045, (.92, .30, .24)), (.030, (1., .66, .30)), (.018, (.50, .20, .18)), (.030, (1., .66, .30))),
           indigo=((.090, (.36, .52, .68)), (.018, (.95, .92, .82)), (.030, (.26, .36, .52)), (.018, (.95, .92, .82))),
           sail=((.300, (1., .94, .82)), (.022, (.52, .40, .32)), (.030, (1., .94, .82)), (.022, (.52, .40, .32))),
           blood=((.110, (.62, .22, .17)), (.022, (.92, .70, .42)), (.040, (.34, .20, .17)), (.022, (.92, .70, .42))),
           sack=((9., (.80, .68, .54)),))
PLAIN = dict(rose=(.98, .50, .38), indigo=(.40, .56, .70), sail=(1., .95, .84), blood=(.66, .26, .20), sack=(.80, .68, .54))


def stripes(name, s):
    """A colour for each cell between the lengths s along a cloth."""
    S = DYE[name]
    e = np.cumsum([w for w, _ in S])
    return [S[int(np.searchsorted(e, ((a+b)/2) % e[-1]))][1] for a, b in zip(s, s[1:])]


def cloth(m, P, col=1., row="cane", fine=1.8, thick=.012, bands=None, stock=None, **k):
    """`cover.woven` in this kit's reed sheet; a hide (stock BEAST) is `beasts.skin` on both its faces with a bound edge."""
    if stock is BEAST:
        P, c = np.asarray(P, float), np.asarray(col, float)*(1. if k.get("tone") is None else np.asarray(k["tone"], float))
        o = np.asarray(k.get("out", (0, 0, 1)), float)
        beasts.skin(m, P+o*thick/2, BEAST, row, out=o, tone=c)
        if k.get("under", .62) is not None:
            beasts.skin(m, P-o*thick/2, BEAST, row, out=-o, tone=np.asarray(c)*k.get("under", .62))
        hem = k.get("hem", True)
        for q in "lrtb" if hem is True else hem or "":
            craft.rope(m, list(dict(l=P[:, 0], r=P[:, -1], t=P[0], b=P[-1])[q]), thick*.62, REED, "braid", sides=4, tail=False, col=np.clip(np.asarray(col, float)*.9, 0, 1))
        return
    return cover.woven(m, P, stock or REED, row, col, fine, thick, bands, **k)


def tube(m, P, stock, row, out, tone=1., up=1.):
    """`beasts.skin` over a grid whose last column is its first again (a body, a bag, a skull): its light runs on over the join, where the skin alone would show a seam."""
    P = np.asarray(P, float)
    wrap = lambda A: np.concatenate([A[:, -2:-1], A, A[:, 1:2]], 1)
    k = P.shape[1]+2
    tone = wrap(np.broadcast_to(np.asarray(tone, float), P.shape)) if np.ndim(tone) else tone
    beasts.skin(m, wrap(P), stock, row, skip=lambda i, j: j in (0, k-2), out=out, tone=tone, up=up)


def disc(m, edge, stock, row, tone=1., n=9, up=1., out=(0, 0, 1)):
    """A round face with its grain straight across it, not drawn to a point: edge(a, q) is the place at the angle a, q of the way from the middle to the rim; tone: a colour, or a function of the same two."""
    G, C = [], []
    for x in np.linspace(-1, 1, n):
        for y in np.linspace(-1, 1, n):
            u, v = x*math.sqrt(1-y*y/2), y*math.sqrt(1-x*x/2)
            a, q = math.atan2(v, u), math.hypot(u, v)
            G.append(edge(a, q))
            C.append(np.asarray(tone(a, q) if callable(tone) else tone, float)*np.ones(3))
    beasts.skin(m, np.array(G).reshape(n, n, 3), stock, row, out=out, tone=np.array(C).reshape(n, n, 3), up=up)


def creases(R, w, d, n=7, high=.024, wide=.040):
    """What lies on a bed is never flat: a height over (x, y) made of n crossing folds."""
    F = [(R.uniform(-w/2, w/2), R.uniform(-d/2, d/2), R.uniform(0, 3.14), R.uniform(.12, .32), R.uniform(.5, 1.)*high, R.uniform(.8, 1.5)*wide, R.uniform(0, 6.3)) for _ in range(n)]

    def at(x, y):
        z = 0.
        for cx, cy, a, L, h, b, p in F:
            e, q = (x-cx)*math.cos(a)+(y-cy)*math.sin(a), -(x-cx)*math.sin(a)+(y-cy)*math.cos(a)
            z += h*math.exp(-((q+.05*math.sin(5*e+p))/b)**2-(e/L)**2)
        return z
    return at


def roll(m, at, w=.5, r=.09, col=1., name="sack", axis=(0, 1, 0), turns=2.4, ties=2, seed=0, stock=None, row="cane", fine=1.8):
    """Bedding rolled up, w long along `axis` about its middle `at`, its spiral to be seen at both ends."""
    R = chance(("roll", seed))
    f, x, y = craft.frame(np.zeros(3), np.asarray(axis, float))
    stock = stock or REED
    at, f = np.asarray(at, float), unit(axis)
    tint = np.asarray(col, float)*np.array(PLAIN.get(name, (1., 1., 1.)))
    p = R.uniform(0, 6.3)
    k, fine_ = (17, 12) if NEAR[0] else (11, 6)
    A = np.linspace(0, 2*math.pi, k)
    a0 = -.9
    S = np.linspace(-.5, .5, 9 if NEAR[0] else 5)
    t = r/turns*.92
    lump = lambda s, a: 1+.035*math.sin(3*a+p)+.03*math.sin(9*s+2*a+p)-.10*sum(math.exp(-((s-q)/.045)**2) for q in ((-.27, .27) if ties else ()))
    ring = lambda s, a, q: at+f*(s*w+.012*math.sin(4*a+p)*(abs(s) > .45))+(x*math.cos(a+a0)+y*math.sin(a+a0)*.92)*q
    G = np.array([[ring(s, a, (r-t*(1-a/(2*math.pi)))*lump(s, a)) for a in A] for s in S])
    cloth(m, G.transpose(1, 0, 2), tint, row, fine, 0., hem=False, under=None, out=G[len(S)//2, k//2]-at, stock=stock)
    B = np.linspace(-2*math.pi*(turns-1), 2*math.pi, int(fine_*turns)+1)
    rad = lambda a: max(.006, r-t*(1-a/(2*math.pi)))
    v = float(stock.v(row, .5))
    for e in (-1, 1):
        s = e*.5
        O = np.array([ring(s, a, rad(a)*lump(s, a if a > 0 else 0)) for a in B])
        I = np.array([ring(s, a, max(.003, rad(a)-t*.62)*lump(s, a if a > 0 else 0)) for a in B])-f*e*.004
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]*fine/stock.metres
        G2 = np.array([I, (I+O)/2+f*e*.006, O])
        uv = np.stack(np.broadcast_arrays(L[None], np.array([v-.012, v, v+.012])[:, None]), -1)
        c = np.array([.45, 1., .85])[:, None, None]*tint*np.ones((3, len(B), 3))
        m.grid(stock.mat, G2, uv, np.clip(c, 0, 1), True, flip=bool(np.cross(G2[0, 1]-G2[0, 0], G2[1, 0]-G2[0, 0]) @ f*e < 0))
        D = [ring(s, a, r*.94)-f*e*.022 for a in A[:-1]]
        m.poly(stock.mat, D if np.cross(D[1]-D[0], D[2]-D[1]) @ f*e > 0 else D[::-1], [(.1, v)]*len(D), tint*.16)
    for q in ((-.27, .27) if ties else ()):
        for d in (-.010, .010):
            craft.rope(m, [ring(q, a, r*.93)+f*d for a in A], .007, REED, sides=3, tail=False, col=.8)


def lash(m, at, axis, r, n=4, rope=.011, across=2, turn=0., col=1., per=8, sides=4):
    """Rope wound n times round a joint, then slantwise across it both ways, its end tucked."""
    if not NEAR[0]:
        n, per, sides, across = min(n, 3), 5, 3, 0
    at = np.asarray(at, float)
    f, x, y = craft.frame(at, at+np.asarray(axis, float))
    f = unit(axis)
    c = lambda a, z, q: at+f*z+(x*math.cos(a+turn)+y*math.sin(a+turn))*q
    h = rope*1.95
    craft.rope(m, [c(2*math.pi*i/per, (i/per-n/2)*h, r+rope*.7) for i in range(n*per+1)], rope, REED, sides=sides, tail=False, col=col)
    for s in (-1, 1) if across else ():
        craft.rope(m, [c(2*math.pi*i/per, s*(n*h*.62)*math.cos(2*math.pi*i/per)+(i/per-across/2)*rope*1.2, r+rope*(2.1 if s > 0 else 1.8)) for i in range(int(across*per/2)*2+1)], rope*.92, REED, sides=sides, tail=False, col=np.asarray(col)*.92)


def lump(m, p, r, stock=None, row="all", col=1., seed=0, sides=11, rings=7, flat=.8, rough=.13):
    """A river stone, a coal, a nut: rounded, no two alike. r: a radius, or one for each way."""
    stock = stock or POTTERY
    if not NEAR[0]:
        sides, rings = min(sides, 7), min(rings, 5)
    R = chance(("lump", seed, sides))
    r = np.broadcast_to(np.asarray(r, float), 3)*(1, 1, flat)
    q = [R.uniform(0, 6.3) for _ in range(5)]
    A, B = np.linspace(0, 2*math.pi, sides+1), np.linspace(0, math.pi, rings)
    f = lambda a, b: 1+rough*(math.sin(2*a+q[0])*math.sin(b)+.7*math.cos(3*b+q[1])*math.sin(a+q[2])*math.sin(b)+.4*math.sin(3*a+q[3])*math.sin(b)**2)
    a0 = R.uniform(0, 6.3)
    G = np.array([[np.asarray(p, float)+V(math.sin(b)*math.cos(a+a0), math.sin(b)*math.sin(a+a0), -math.cos(b))*r*f(a, b) for a in A] for b in B])
    k = max(r)*2.4/stock.metres
    u0 = R.random()
    uv = np.array([[(u0+k*a/2, float(stock.v(row, .1+.8*abs((a/math.pi+.2) % 2-1)*min(1., r[0]*3/stock.tall(row))))) for a in A] for b in B])
    uv[..., 0] += k*(B/math.pi)[:, None]
    c = (.62+.38*np.clip((1-np.cos(B))/1.3, 0, 1))[:, None, None]*np.asarray(col, float)*np.ones((rings, sides+1, 3))
    m.grid(stock.mat, G, uv, np.clip(c, 0, 1), True)


def embers(m, w, d, z, seed=0, n=34, stock=None):
    """A bed of coals, w by d across, its foot at z: ash with fire under it, black lumps heaped to the middle, each lit from below in its cracks."""
    from stock import DARK
    n = n if NEAR[0] else n//3
    R = chance(("embers", seed))
    A = np.linspace(0, 2*math.pi, 19)
    Q = (0., .3, .55, .8, 1.)
    h = lambda q: .045*(1-q*q)
    G = np.array([[V(w/2*q*math.cos(a), d/2*q*math.sin(a), z+h(q)+.006*math.sin(5*a+9*q+seed)) for a in A] for q in Q])
    hot = np.array([[max(.05, (.95-.85*q)*(.45+.55*math.sin(3*a+7*q+seed)**2)) for a in A] for q in Q])
    c = np.stack([np.clip(hot*1.1, .04, 1), hot**1.5*.42, hot**2.4*.07], -1)
    uv = np.stack([.1+.2*A[None]/6.3+0*G[..., 0], np.broadcast_to(np.array([.203, .205, .208, .216, .224])[:, None], G.shape[:2])], -1)
    m.grid("SrGlass", G, uv, c, True)
    for i in range(n):
        a, q = i*2.39996+R.uniform(-.2, .2), math.sqrt((i+.5)/n)
        r = R.uniform(.020, .040)*(1.1-.25*q)
        p = V(w/2*q*.95*math.cos(a), d/2*q*.95*math.sin(a), z+h(q)+r*.35)
        lump(m, p, r, DARK, "beam0", np.array([.08, .07, .07])*R.uniform(.6, 1.6) if R.random() < .75 else np.array([.62, .58, .54])*R.uniform(.7, 1.), i+seed*50, 7, 5, .8, .24)
    for i in range(5 if NEAR[0] else 1):          # sticks burnt through at their ends
        a = i*1.26+R.uniform(-.3, .3)
        p, e = V(w*.44*math.cos(a), d*.44*math.sin(a), z+.05), V(w*.10*math.cos(a+.5), d*.10*math.sin(a+.5), z+.085)
        beasts.bone(m, [p, (p+e)/2+Z*.004, e], [.017, .016, .010], DARK, "beam0", 6, step=.1, col=.32, seed=i)


def feather(m, p, way, L, wide, col=(.3, .3, .34), row="black", bend=.2, turn=0., seed=0, bars=0, seg=8):
    """A flight feather from its quill at p: a curved shaft, two vanes that fall away from it, their barbs swept to the tip and parted here and there."""
    seg = seg if NEAR[0] else seg//2
    R = chance(("feather", seed))
    d = unit(way)
    f, x, y = craft.frame(np.zeros(3), d)
    s0, n0 = x*math.cos(turn)+y*math.sin(turn), y*math.cos(turn)-x*math.sin(turn)
    c = lambda t: np.asarray(p, float)+d*L*t+n0*L*bend*t*t+s0*L*.06*math.sin(3*t+seed)
    T = np.linspace(.14, 1., seg+1)
    prof = np.interp(T, [.14, .22, .45, .75, .92, 1.], [.25, .8, 1., .86, .45, .05])
    col = np.asarray(col, float)
    for sd in (-1, 1):
        E, S, C = [], [], []
        for i, t in enumerate(T):
            q = wide*(.42 if sd < 0 else .58)*prof[i]*(1-(R.random() < .3)*R.uniform(.15, .45)*(0 < i < seg))
            S.append(c(t))
            E.append(c(min(1.04, t+.09+R.uniform(-.015, .02)))+s0*sd*q-n0*q*.30)
            C.append(col*(1-.45*(bars and i % 2))*(1-.3*(t > .85)))
        V_ = np.array([S, E])          # across the vane first, so the grain of the row runs as its barbs do
        K = np.array([[q*.7 for q in C], C])
        for side in (1, -1):
            beasts.skin(m, V_+n0*side*.0015, BEAST, row, out=n0*side, tone=K*(1 if side > 0 else .8))
    craft.rope(m, [c(t) for t in (0, .3, .62, .97)], max(.0018, wide*.045), BEAST, "bone", sides=3, tail=False, col=.8 if col.mean() > .4 else .55)


def sprig(m, p, L, col, seed=0, stems=6, pairs=7, leaf=.040, spread=.30):
    """A bunch of a herb hung head down from p: stalks that part from their tie, with pairs of cupped leaves, larger to the head."""
    R = chance(("sprig", seed))
    col = np.asarray(col, float)
    for k in range(stems):
        a, q = k*2.4+R.uniform(-.4, .4), spread*R.uniform(.25, 1.)
        l = L*R.uniform(.78, 1.08)
        o = V(math.cos(a), math.sin(a), 0)
        c = lambda t: np.asarray(p, float)+o*(.008+l*q*t*t*.75)-Z*l*t
        craft.rope(m, [c(t) for t in (0, .35, .7, 1.)], .0032, REED, "bark", sides=3, tail=False, col=np.clip(col*.75, 0, 1))
        tone = R.uniform(.7, 1.1)
        for i in range(pairs):
            t = .30+.70*(i+.5)/pairs
            for s in (-1, 1):
                b = a+i*1.9+s*1.57+R.uniform(-.4, .4)
                e = unit(V(math.cos(b), math.sin(b), R.uniform(-1.3, -.3)))
                w = unit(np.cross(e, V(0, 0, 1)))
                n = np.cross(w, e)
                g = leaf*(.65+.6*t)*R.uniform(.75, 1.2)
                r0 = c(t)
                P = [r0, r0+e*g*.5+w*g*.26+n*g*.10, r0+e*g*1.05-n*g*.12, r0+e*g*.5-w*g*.26+n*g*.10]
                mid = r0+e*g*.52-n*g*.03
                u0, v0 = R.random(), float(REED.v("bark", R.uniform(.2, .8)))
                U = [(u0, v0), (u0+g*.25, v0+.008), (u0+g*.5, v0), (u0+g*.25, v0-.008), (u0+g*.26, v0)]
                k_ = np.clip(col*tone*R.uniform(.8, 1.15), 0, 1)
                for x, y in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    T = [P[x], P[y], mid]
                    m.tris(REED.mat, T, [U[x], U[y], U[4]], k_*(1. if x in (0, 1) else .82))


def fish(m, p, L, turn=0., col=(.72, .76, .78), back=(.30, .34, .36), deep=.24, seed=0, sides=8, split=False):
    """A whole fish hung by its tail at p: a round body with a dark back and a pale belly, its gill, eye, mouth and fins. A smoked one keeps the bands of the eel row."""
    R = chance(("fish", seed))
    d = V(math.cos(turn), math.sin(turn), 0)          # to its back
    o = np.cross(Z, d)
    S = np.array([.12, .18, .30, .48, .68, .80, .90, .985])
    H = np.interp(S, [.12, .17, .26, .52, .70, .80, .93, .985], [.30, .26, .52, 1., .97, .90, .55, .20])*L*deep/2
    W = np.interp(S, [.12, .17, .26, .52, .70, .80, .93, .985], [.10, .16, .30, .62, .68, .72, .46, .16])*L*deep/2
    c = lambda s: np.asarray(p, float)-Z*L*s+o*L*.05*math.sin(3.2*s+seed)
    A = np.linspace(0, 2*math.pi, sides+1)
    G = np.array([[c(s)+d*h*math.cos(a)+o*w*math.sin(a) for a in A] for s, h, w in zip(S, H, W)])
    col, back = np.asarray(col, float), np.asarray(back, float)
    C = np.array([[(back+(col-back)*min(1., max(0., .75-.95*math.cos(a))))*(.52 if s == .80 else .82 if s > .8 else 1.) for a in A] for s in S])
    if split:          # opened and smoked: the cut down its belly
        C[2:5, [sides//2]] = (.46, .16, .10)
    mid = c(.5)
    tube(m, G, BEAST, "eel" if split else "bone", lambda q: (q-mid)*(1, 1, 0), np.clip(C, 0, 1))
    tip = c(1.)
    for i in range(sides):          # the mouth, a little open
        q = [G[-1, i], G[-1, i+1], tip+Z*L*.004]
        q = q if np.cross(q[1]-q[0], q[2]-q[0]) @ -Z > 0 else [q[1], q[0], q[2]]
        m.tris(REED.mat, q, [(.1, float(REED.v("bark", .5)))]*3, back*.45)
    fin = lambda P, k: beasts.cutout(m, P, [.1+.8*i/(len(P)-1) for i in range(len(P))], BEAST, "eel", np.clip(k*np.array([1., .95, .9]), 0, 1), .004)
    for s in (-1, 1):          # the forked tail, dried apart
        fin([c(.135)-d*.004*s, c(.02)+d*s*L*.105+o*.006, c(-.02)+d*s*L*.125, c(.045)+d*s*L*.030], .75)
    fin([c(.34)+d*np.interp(.34, S, H)*.9, c(.33)+d*L*deep*.62, c(.44)+d*L*deep*.80, c(.60)+d*np.interp(.60, S, H)*.95], .8)
    fin([c(.30)-d*np.interp(.30, S, H)*.9, c(.27)-d*L*deep*.55, c(.40)-d*np.interp(.40, S, H)*.95], .8)
    for s in (-1, 1):
        q = c(.76)+o*s*np.interp(.76, S, W)*.95-d*L*deep*.10
        fin([q, q+Z*L*.13+o*s*L*.035-d*L*.02, q+Z*L*.10+o*s*L*.04-d*L*.055], .85)
        craft.turned(m, c(.905)+d*L*deep*.10+o*s*np.interp(.905, S, W)*.90, o*s, [(0, L*.017), (L*.006, L*.014), (L*.010, L*.004)], BEAST, "black", sides=5, col=.45)


def skull(m, p, r, turn=0., col=1.02, beak=1.):
    """A bird's skull hung by its crown at p, its beak down: a round case, hollow sockets, a hooked bill. r: half its width."""
    d = V(math.cos(turn), math.sin(turn), 0)          # the way it looks
    o = np.cross(Z, d)
    S = np.linspace(0, 1, 13 if NEAR[0] else 8)
    L = r*(2.4+1.7*beak)
    W = np.interp(S, [0, .06, .18, .34, .48, .58, .70, .88, 1.], [.10, .62, .98, 1., .70, .42, .30, .17, .03])*r
    D = np.interp(S, [0, .06, .18, .34, .48, .58, .70, .88, 1.], [.10, .66, 1.10, 1.12, .80, .52, .40, .22, .03])*r
    A = np.linspace(0, 2*math.pi, 17 if NEAR[0] else 11)
    G, C = np.zeros((len(S), len(A), 3)), np.ones((len(S), len(A), 3))*np.asarray(col, float)
    for i, s in enumerate(S):
        for j, a in enumerate(A):
            e = math.exp(-((s-.40)/.085)**2-((abs(math.atan2(math.sin(a), math.cos(a)))-1.02)/.36)**2)          # the sockets, either side of its front
            n = math.exp(-((s-.66)/.05)**2-((abs(math.atan2(math.sin(a), math.cos(a)))-.75)/.3)**2)
            k = 1-.46*e
            G[i, j] = np.asarray(p, float)-Z*L*s+d*(D[i]*k*math.cos(a)-r*.55*max(0, s-.62)**2*4)+o*W[i]*k*math.sin(a)
            C[i, j] *= (1-.93*min(1, 1.25*e))*(1-.7*n)*(1 if s < .5 else .88)
    tube(m, G, BEAST, "bone", lambda q: q-(np.asarray(p, float)-Z*L*.3), C)


def ink(m, P, w, stock, row, col, off):
    """A painted stroke along points P, w wide (one width, or one for each point), lifted by `off` from what it is painted on: its edge stays sharp however near one stands."""
    P = np.asarray(P, float)
    w = np.broadcast_to(np.asarray(w, float), len(P))
    off = np.asarray(off, float)
    n = unit(off)
    T = np.gradient(P, axis=0)
    B = np.cross(n, T)
    B /= np.maximum(np.linalg.norm(B, axis=1), 1e-9)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]/stock.metres
    G = np.stack([P-B*w[:, None]/2, P+B*w[:, None]/2], 1)+off
    v = [float(stock.v(row, q)) for q in (.3, .3+min(.5, float(w.max())/stock.tall(row)))]
    uv = np.stack(np.broadcast_arrays(L[:, None], np.array(v)[None]), -1)
    m.grid(stock.mat, G, uv, np.clip(np.asarray(col, float)*np.ones((len(P), 2, 3)), 0, 1), False, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ n < 0))
