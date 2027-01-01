"""Scene 2, the tapped root: a root of the Hist rears out of an undercut bank, furred with taps; between its feet a round road runs down inside it."""
import math

import numpy as np

from place import Place, rk
import crown
import decks
import hang
import lodge
import road
import roots
import sap
import trade
from lite import mesh, wares, works
from village import far, mid, recentre

S = math.pi/2


def ground(x, y, cut=True):
    """A river in front, a bank as high as a house behind it, cut away where the root came out."""
    b = 7.2+1.4*np.sin(x*.11)+.6*np.sin(x*.29+1)-3.2*np.exp(-(x/5.5)**4)          # where the bank's foot runs
    k = np.clip((y-b+4.4)/5.2, 0, 1)
    k = k*k*(3-2*k)
    top = 4.9+.5*np.sin(x*.17+1)*np.sin(y*.13)
    shelf = .55+.12*np.sin(x*.4)*np.sin(y*.5)
    d = np.clip((y+9+2.2*np.sin(x*.09+.6))/4.5, 0, 1)
    z = -1.6+(shelf+1.6)*d*d*(3-2*d)
    z = z+(top-shelf)*k*(y > -8)
    if not cut:
        return z
    m = np.exp(-((x/2.9)**8+((y-5.0)/4.5)**8))          # the way in is trodden level
    return z*(1-m)+.55*m


def outside():
    P = Place("tapped-root", (220, 0), ground)
    g = P.g
    # the root that rears up over the river: its head blunt and dead, its foot in the bank
    M = mesh.Mesh()
    L = [(-13., 12.5, -1.5), (-12.2, 9.0, 3.4), (-10.2, 5.4, 7.6), (-6.6, 1.4, 9.7), (-2.0, -2.6, 9.3), (2.2, -6.0, 7.5), (4.4, -8.0, 5.9)]
    C, R = roots.great(M, L, [2.7, 2.6, 2.3, 2.0, 1.85, 1.35], rk.DEAD, sides=100, n=88, plies=4, twist=.16, strands=14, seed=4, moss=.25, blunt=True)
    f = rk.unit(np.gradient(C, axis=0))
    n = len(C)

    def face(u, v):
        i = (.42+.57*u)*(n-1)
        k = int(min(i, n-2))
        c, r, t = C[k]+(C[k+1]-C[k])*(i-k), R[k]+(R[k+1]-R[k])*(i-k), f[k]
        s = rk.unit(np.cross(t, (0, 0, 1.)))
        b = np.cross(s, t)
        a = math.radians(-175+350*v)-S
        o = s*math.cos(a)+b*math.sin(a)
        return c+o*r*.99, o
    TP = mesh.Mesh()
    sap.taps(TP, face, 210, 5, .30)
    hang.hair(TP, C[10:-16:3], R[10:-16:3], 60, 1.7, 5, rk.DEAD)
    hang.green(TP, C[::3], R[::3], 190, 6, 1.2, ("mat", "mat", "mat", "mat", "fern", "trails", "ivy"), 1.0, (.68, .76, .40), k0=1, k1=len(C[::3])*4//5)
    crown.vines(TP, [C[k]+rk.unit(np.cross(f[k], (0, 0, 1.)))*sd*R[k]*.9-(0, 0, R[k]*.3) for k in range(14, len(C)-20, 3) for sd in (-1, 1)], 1, 1.7, 9)
    g_ = rk.rng(8)
    sap.drips(TP, [face(g_.uniform(.3, 1), g_.uniform(.42, .58))[0]+(0, 0, .06) for i in range(12)], 3, 1.5, .07, find=False)
    hang.mossy(M, .8, seed=5)
    P.put("RearingTaps", 0, 0, 0, 0, "the taps of a hundred years, and what grows over them", TP, True)
    PD = mesh.Mesh()          # moss in cushions on the back of the root
    hang.cushions(M, 130, (.12, .46), up=.35, seed=5, into=PD)
    P.put("RearingMoss", 0, 0, 0, 0, "moss on the back of the root", PD, True)
    P.put("Rearing", 0, 0, 0, 0, "the root that rears out of the bank, furred with taps", M, True)
    # two more that hold the bank up, and what runs over the shelf
    M = mesh.Mesh()
    roots.great(M, [(10, 14, 2.), (8.8, 9.0, 5.6), (7.4, 5.4, 4.0), (6.6, 2.6, .9), (6.4, -1.2, .3), (7.2, -6., -1.6)], [1.5, 1.35, 1.15, 1.0, .8, .5], rk.DEAD, sides=48, n=36, seed=9, strands=6, moss=.4)
    roots.great(M, [(3.8, 12, 4.2), (3.4, 8.0, 4.6), (4.6, 5.0, 2.6), (4.0, 2.4, .5), (2.8, -1.5, -.4)], [.7, .66, .6, .5, .3], rk.DEAD, seed=10, strands=3, sides=14)
    roots.great(M, [(-4.5, 12, 4.4), (-3.9, 7.8, 4.8), (-3.5, 5.0, 2.9), (-4.2, 2.0, .5), (-6.4, -1.8, -.4)], [.8, .72, .62, .5, .32], rk.DEAD, seed=12, strands=3, sides=14)
    g_ = rk.rng(31)
    for i in range(120):          # stones and clods that the rain has washed out of the clay
        x = g_.uniform(-13, 16)
        y = 7.2+1.4*math.sin(x*.11)+.6*math.sin(x*.29+1)-3.2*math.exp(-(x/5.5)**4)-g_.uniform(.2, 4.2)
        if abs(x) > 2.4 and float(g(x, y)) > .3:
            trade.stone(M, (x, y, float(g(x, y))+.01), g_.uniform(.07, .24)*(1.6 if i % 9 == 0 else 1.), g_, (1.0, .88, .72))
    for i in range(130):          # rootlets that hang out of the cut bank, and thicker ones that crawl down it to the water
        x = g_.uniform(-15, 17)
        y = 7.2+1.4*math.sin(x*.11)+.6*math.sin(x*.29+1)-3.2*math.exp(-(x/5.5)**4)+g_.uniform(-.2, .9)
        if abs(x) < 2.4 or i % 4 == 0:
            continue
        t = g_.uniform(.015, .10) if i % 4 else g_.uniform(.12, .22)
        l, w = g_.uniform(1.2, 4.6) if i % 4 else g_.uniform(4., 7.), g_.uniform(-.9, .9)
        q = np.linspace(0, 1, 9)
        Q = np.stack([x+w*q+.16*np.sin(q*8+i), y-l*q, 0*q], 1)
        Q[:, 2] = [float(g(u, v)) for u, v in Q[:, :2]]
        Q[:, 2] += t*.45
        Q[0, 2] -= t*2
        rk.tube(M, Q, [t*1.2, t, t*.75, t*.3], 6 if t > .1 else 5, rk.STRAND, rk.DEAD*g_.uniform(.6, 1.), tip=True)
    hang.mossy(M, .85, seed=6)
    LIP = mesh.Mesh()          # the bank's lip: turf that hangs over the cut, and the fine roots that hang out from under it
    xs = np.r_[np.linspace(-15, -2.6, 90), np.linspace(2.6, 17, 104)]
    for i, x in enumerate(xs):
        b_ = 7.2+1.4*math.sin(x*.11)+.6*math.sin(x*.29+1)-3.2*math.exp(-(x/5.5)**4)
        ys = np.linspace(b_-4.4, b_+.9, 24)
        zs = np.array([float(g(x, y)) for y in ys])
        k = int(np.argmax(zs > zs.max()*.86))
        y, z = ys[k], zs[k]
        for j in range(2):
            hang.tuft(LIP, (x+g_.uniform(-.1, .1), y+g_.uniform(-.25, .5), z+g_.uniform(-.02, .05)), g_.uniform(.22, .5), 4, g_, (.48, .66, .28), spread=1.1, w=.026)
        for j in range(1+i % 2):          # each hangs free of the clay, forks once
            l_, w_ = g_.uniform(.5, 1.9), g_.uniform(-.3, .3)
            q = np.linspace(0, 1, 7)
            Q = np.stack([x+w_*q+.05*np.sin(q*9+i+j), y-.10-.42*np.sin(q*1.5)*l_/1.6-.12*np.sin(q*7+j), z-.05-l_*q], 1)
            Q[:, 2] = np.maximum(Q[:, 2], [float(g(u, v))+.03 for u, v in Q[:, :2]])
            rk.tube(LIP, Q, [.022, .013, .004], 3, rk.STRAND, rk.DEAD*np.array([.80, .62, .46])*g_.uniform(.6, 1.2), tip=True)
    BF = mesh.Mesh()          # and the cut face itself: fine roots all over it, forking down
    def bank(x0, x1):
        def f(u, v):
            x = x0+(x1-x0)*u
            b_ = 7.2+1.4*math.sin(x*.11)+.6*math.sin(x*.29+1)-3.2*math.exp(-(x/5.5)**4)
            y = b_-3.7+4.0*v
            e = .15
            n_ = rk.unit(np.array([float(g(x-e, y)-g(x+e, y)), float(g(x, y-e)-g(x, y+e)), 2*e]))
            return np.array([x, y, float(g(x, y))]), n_
        return f
    hang.rootlets(BF, bank(-14.5, -2.7), 22, 61, (.016, .045), .8, rk.DEAD*np.array([.92, .74, .56]), .95, forks=4, off=.05, top=.98, across=.10)
    hang.rootlets(BF, bank(2.7, 16.5), 22, 62, (.016, .045), .8, rk.DEAD*np.array([.92, .74, .56]), .95, forks=4, off=.05, top=.98, across=.09)
    def clay(a, h):          # the cut, measured along it and up it: the roots that hold it grip it, fork, and lose themselves in it
        b_ = 7.2+1.4*math.sin(a*.11)+.6*math.sin(a*.29+1)-3.2*math.exp(-(a/5.5)**4)
        y = b_-4.6+4.8*np.clip(h, 0, 4.2)/4.
        e = .2
        return np.array([a, y, float(g(a, y))]), rk.unit(np.array([float(g(a-e, y)-g(a+e, y)), float(g(a, y-e)-g(a, y+e)), 2*e]))
    GB = mesh.Mesh()
    for i in range(26):
        a_ = g_.uniform(-14, -2.9) if i % 2 else g_.uniform(2.9, 16)
        r_ = g_.uniform(.05, .17)
        rk.gripping.grip(GB, clay, (a_, g_.uniform(3.0, 3.9)), rk.ROOT_, r_, g_.uniform(1.8, 4.2), (g_.normal(0, .8), -1), (g_.normal(0, .2), -.55), 700+i, 4, 2 if r_ > .09 else 1, .42, .3, col=rk.DEAD*np.array([.84, .70, .54])*g_.uniform(.65, 1.1), moss=.5, near=i % 3 == 0)
    P.put("BankGrip", 0, 0, 0, 0, "roots that grip the cut of the bank", GB, True)
    P.put("BankFace", 0, 0, 0, 0, "fine roots over the cut of the bank", BF, True)
    P.put("BankLip", 0, 0, 0, 0, "turf over the cut bank, and the roots that hang from under it", LIP, True)
    PD = mesh.Mesh()
    hang.cushions(M, 130, (.08, .30), up=.20, seed=6, into=PD)
    P.put("BracingMoss", 0, 0, 0, 0, "moss on the roots of the bank", PD, True)
    P.put("Bracing", 0, 0, 0, 0, "roots that hold the bank", M, True)
    M = mesh.Mesh()          # what the gatherers hung up to thicken and to keep off flies
    for i in range(5):
        x, y, z = 8.6+i*.52, -1.75+i*.19, float(g(9.6, -1.6))+2.42
        rk.wand(M, [(x, y, z+.45), (x, y, z-.2)], .010, row="rope", sides=4)
        hang.leave(M, "HungSapSkin", (x, y, z-.2), i*1.)
    hang.charms(M, (3.4, 2.5, 3.2), (1.2, 3.35, 3.75), 8, .7, 4)
    hang.litter(M, (6.4, -4.2, float(g(6.4, -4.2))+.02), 2.4, 70, 5, (.8, .7, .5))
    U_ = mesh.Mesh()
    hang.undergrowth(U_, g, ((-9, .5, 4.2, 56), (-4.6, 4.4, 2.6, 36), (4.6, 4.2, 2.4, 32), (11.5, 5.4, 3.6, 40), (-13.5, 5, 3.4, 34), (-6, -5.2, 3., 34), (16.5, -6.2, 2.4, 22), (0, 9.5, 5, 36), (-9.5, 10, 4, 24)), 42, keep=lambda x, y: abs(x) > 1.7 or y > 5.5)
    P.put("Undergrowth", 0, 0, 0, 0, "moss, fern and creeper on the bank", U_)
    G = lambda x, y: float(g(x, y))
    F = mesh.Mesh()          # the gatherers' yard: their bench under the hides, what they carry in, what they burn
    P.bench = trade.bench(F, "tap-bench", (7.0, .3, G(7.0, -.1)), (-.1, -1.), 1.7, .60, .80, 11, 0)
    for x, y, r_, h_, f_ in ((8.4, -2.4, .26, .5, "none"), (7.7, -2.7, .22, .44, "moss"), (12.0, .5, .24, .6, "withies"), (5.4, -2.2, .24, .46, "none"), (13.8, -3.0, .26, .62, "staves"), (3.6, .9, .24, .5, "fern")):
        trade.creel(F, (x, y, G(x, y)-.02), r_, h_, f_, int(x*9))
    hang.billets(F, (3.6, -4.9, G(3.6, -4.9)), (1, .4, 0), (5, 4, 3), .8, .08, 8)
    hang.billets(F, (10.4, -7.4, G(10.4, -7.4)), (.4, 1, 0), (3, 2), .7, .07, 9)
    for x, y, a_ in ((13.4, -1.6, 2.6), (14.4, -1.2, 2.3)):
        trade.stretched(F, (x, y, G(x, y)+.1), (math.cos(a_+S*1.4), math.sin(a_+S*1.4), 0), .9, 1.35, int(x), lean=-.18)
    trade.staves(F, (15.0, 1.6, G(15.0, 1.6)-.03), 1.9, 1.3, 1.7, 6, 14)
    P.put("GatherYard", 0, 0, 0, 0, "the gatherers' bench, creels, split wood and skins to dry", F, True)
    for i, (x, y, a_, l_) in enumerate(((-6.4, -2.6, .3, 3.4), (-3.4, -5.0, 2.7, 2.6))):          # logs that came down with the bank
        M_ = mesh.Mesh()
        A_, r_ = roots.great(M_, [(-l_/2, 0, .22), (0, .1, .26), (l_/2, 0, .18)], [.34, .38, .30], rk.DEAD, sides=48, plies=2, n=24, strands=1, ends=(True, True), seed=50+i)
        hang.green(M_, A_, r_, 22, 51+i, .6, ("mat", "mat", "fern"), .9, (.66, .76, .40))
        hang.mossy(M_, 1., seed=7+i)
        P.put(f"DownLog{i}", x, y, None, a_, "a log that came down with the bank", M_)
    P.put("SapSkins", 0, 0, 0, 0, "skins of sap hung to thicken", M)
    m = road.mouth(3, rk.DEAD, 3.3)
    xs_, ys_ = np.linspace(-3.9, 3.9, 27), np.linspace(.0, 6.6, 19)          # the bank goes on over it
    A_, B_ = np.meshgrid(xs_, ys_)
    Z_ = np.maximum(ground(A_, B_+4.0, False)-.55, 3.75*np.sqrt(np.clip(1-(A_/3.0)**2, 0, 1))*np.clip(.72+B_/2.5, 0, 1))+.07*np.sin(A_*3+B_*2)+.05*np.sin(A_*7-B_*5)
    X_ = np.stack([A_, B_, Z_], -1)
    N_ = rk.unit(np.cross(np.gradient(X_, axis=1), np.gradient(X_, axis=0)))
    hang.mossy(m.M, .8, seed=15)
    rk.sheet(m.M, rk.MUD, X_, X_[..., :2]/2.4+X_[..., 2:]/2.4*.4, np.where(N_[..., 2:] < 0, -N_, N_), np.array([.92, .84, .70]))
    top_ = lambda x, y: float(np.interp(y, ys_, [np.interp(x, xs_, z_) for z_ in Z_]))
    hang.undergrowth(m.M, top_, ((0, 2.6, 2.8, 70), (-2, 1.2, 1.4, 18), (2, 1.2, 1.4, 18)), 55, (.72, .84, .50), .9)
    mouth_face = lambda a_, h_: (np.array([a_, max(.02, 2.2-1.0*h_/2), h_+1.6]), np.array([0, -1., .2]))
    for i_ in range(9):          # roots of the bank that come over it and hang down by its sides
        q_ = (-3.3+.28*i_ if i_ < 5 else 2.2+.3*(i_-5))
        rk.gripping.root(m.M, rk.spline([(q_*.9, 1.9, top_(q_*.9, 1.9)+.05), (q_, .7, top_(q_, .7)+.08), (q_*1.04, -.05, max(1.2, top_(q_, .0)*.72)), (q_*1.08, -.35, .5), (q_*1.12, -.7, -.12)], 14), .10+.05*(i_ % 3), .035, rk.ROOT_, out=None, col=rk.DEAD*np.array([.9, .76, .6]), moss=.4, seed=700+i_)
    P.put("RoadMouth", 0, 4.0, .55, 0, "the mouth of the road inside the root", m.M, True)
    P.lights.append(dict(id="mouth", at=(0, 4.1, 2.7), radius=3.2, colour=[1., .62, .28], strength=.22, why="sap that weeps by the way in, and the lamp"))
    P.door("RootRoad", dict(at=(0, 4.0, .55), angle=-S, w=2.6, h=2.6), what="the dark between the roots", leaf=None)
    # the gatherers' yard
    for i, (x, y, a, row) in enumerate(((9.6, -1.6, .35, "amber"), (12.6, 3.4, 1.2, "straw"))):
        P.put(f"HideShelter{i}", x, y, None, a, "a shelter of laced hide", trade.awning(3.4, 2.8, 6+i))
    from village import hearth, lamp_arm
    for k_, m_ in zip(("Reeds", "Sward"), hang.margin(g, (-14, -13, 17, 6), 2574, 91, keep=lambda x, y: math.hypot(x-6.6, y+4.4) > 2. and abs(x) > 1.6 and not (3.9 < x < 6.5 and y < -6.2))):
        P.put(k_, 0, 0, 0, 0, "what grows at the water's edge", m_, True)
    P.put("Hearth", 6.6, -4.4, None, .6, "a ring of clay and root for the fire", hearth())
    P.stand("pot", "Skyrim.esm:0318FA", "a cooking pot", (6.6, -4.4, float(g(6.6, -4.4))+.55), .3, "it hangs from the bar over the fire, black with use")
    P.fire("yard", "cook", (6.6, -4.4, float(g(6.6, -4.4))+.13), .9, own_logs=True)
    for i, (x, y, z, q) in enumerate(((2.3, 2.6, 2.75, 2.4), (-9.0, -2.6, 2.9, .5), (14.2, .6, 3.0, 2.6))):
        P.put("LampArm", x, y, z, q, "a bent withy for a lamp", lamp_arm() if i == 0 else None)
        P.lantern(f"lamp{i}", (x+.72*math.cos(q), y+.72*math.sin(q), z), q)
    J = [wares.jar(rk.GOODS, "ware0", .86, .28, lid=rk.WOOD, seed=1), wares.jar(rk.GOODS, "ware1", .62, .25, seed=2)]
    for i, (x, y, k) in enumerate(((11.0, -2.4, 0), (11.55, -2.0, 1), (10.4, -2.7, 1), (2.9, -3.2, 0), (3.5, -3.5, 1), (13.2, 3.9, 0))):
        P.put(f"SapJar{k}", x, y, None, i*1.1, "a jar for sap", J[k] if f"SapJar{k}" not in P.P else None)
    P.put("Trough", .6, -5.0, None, .5, "a trough under the head of the root, half full", trough())
    P.put("Jetty", 5.2, -6.7, 0, -S, "the gatherers' landing", works.jetty([(0, 0), (6., 0)], 2., rk.WOOD, rk.FIBRE, z=.7, start=True, seed=7))
    P.put("Boat", -2.9, -9.9, -.16, .22, "a gatherers' boat", works.boat(4.6, 1.25, .48, rk.WOOD, "lapped", rk.FIBRE, seed=6))
    for i in range(5):
        x, y = 15.5+i*1.15, -3.4+.6*math.sin(i*2)
        P.put(f"Stake{i%3}", x, y, None, i, "a grave-stake", lodge.stake((2.0, 2.7, 3.3)[i % 3], 20+i) if i < 3 else None)
    far(P, ((-16, 17, .2), (16, 18, 1.3), (-1, 24, 2.8), (-28, 12, 4), (30, 14, .8), (24, -2, 2.0), (-20, -3, 5)), ring=6)
    P.start = (5.2, -10.6, .7, 340)
    return P


def trough():
    M = mesh.Mesh()
    roots.great(M, [(-1.5, 0, .22), (0, 0, .20), (1.5, 0, .24)], [.36, .40, .34], rk.DEAD, sides=12, plies=1, n=6, strands=0, ends=(True, True), moss=0, solid=False)
    sap.pool(M, np.array([(1.25*math.cos(a), .25*math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]]), .60)
    M.solid((0, 0, .3), (3., .75, .6))
    return M
