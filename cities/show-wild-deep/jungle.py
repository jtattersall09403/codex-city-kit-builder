"""The wood under the ground: a way down between roots, a cavern with a jungle and a river in it, a gallery where lime has covered the dead, a beast's burrow, and the pool where the storm beasts lay."""
import math

import numpy as np

import deep
import growth as g
from base import Space, carved, trod
from stock import ASH, BARK, CHAR, CRUST, FLOW, JUNGLE, LEAF, LIME, LOAM, MOULD, cells, SHINGLE, ease, mesh, rand, unit
from lite.hollow import Hollow, noise

RIVER = -.45                                 # the water in the cavern


def bend(x):
    """The river's middle."""
    return 4.2*np.sin(np.asarray(x, float)*.115+.3)+.5


def bed(x, y):
    d = np.abs(y-bend(x))
    bank = .25+1.25*ease(d, 4.5, 14.)+.22*np.sin(x*.7+1)*np.sin(y*.6)
    return bank-(bank+1.75)*(1-ease(d, 1.7, 4.2+.8*np.sin(x*.5)))


def caps_store(s):
    for i in range(4):
        m, R = mesh.Mesh(), rand(f"caps {i}")
        for j in range((9, 7, 6, 5)[i]):
            a, q = j*2.4+R.uniform(-.4, .4), (.0, .5, .8, 1.0, 1.2, 1.3, 1.45, 1.5, 1.6)[j]
            h = (1.9, 1.45, 1.0, .75)[i]*(1-j/10)**1.5*R.uniform(.85, 1.1)
            g.cap(m, (q*math.cos(a), q*math.sin(a), -.06), h, h*R.uniform(.32, .46), R, R.uniform(.05, .2), 11 if h > .8 else 8)
        s.store(f"GlowCaps{i+1}", m, kind="plant" if m.count < 1790 else "rock")


def cavern():
    C = deep.JUNGLE
    H = Hollow((-37, -23.5, -5), (37.4, 23, 19.4), C.rock(seed=23), h=.23)
    trod(H, [(-36, -5), (-30, -4.4), (-25.5, -3.2), (-20, -2.5), (-16, -3), (-13, -4)], [(9, -22.5), (9, -17), (8, -13.6)], [(15, 22), (14.6, 17), (14, 12)],
         [(-25.5, -3.), (-24.5, -1.5), (-22.5, 4.5), (-18, 10.4), (-11, 13.4), (-5, 13.6), (-4, 8), (-2.4, 0), (-1, -7), (.2, -12.8), (4, -13.8), (9, -13.6), (14, -11.6), (17, -8), (17.5, -4), (17., -1.)])
    H.port((-35.4, -5, 3.2), (-1, 0), "walk").port((9, -21.8, 3.0), (0, -1), "walk").port((15, 21.2, 1.3), (0, 1), "crawl").port((-20, -21.6, -1.4), (0, -1), (5.4, 5.2))
    H.room((0, 0, 0), (25.5, 17.), 14.5, bed=bed, seed=3, bays=.085)
    H.way([(-35.4, -5, 3.2), (-30, -4.4, 3.2), (-25.5, -3.2, 3.0), (-20, -2.5, 1.2), (-16, -3, .5)], ["walk", "walk", (4.4, 4.5), (6, 6), (6, 6)])
    H.way([(-14, -6, -1.9), (-18, -13, -1.8), (-20, -18.6, -1.4), (-20, -21.6, -1.4)], [(7, 6), (6, 5.6), (5.4, 5.2), (5.4, 5.2)])                    # where the river leaves
    H.way([(31.5, 10, 5.8), (26, 8, 5.4), (20, 6.5, 5.)], [(4.2, 3.8), (4.6, 4.2), (6, 6)])                               # where it falls in
    H.shaft((4.5, 5.), (6.2, 5.2), 11., 19.4, seed=2, flare=.3)
    H.way([(9, -21.8, 3.0), (9, -17, 3.0), (8, -13.6, 3.)], ["walk", "walk", (4, 4)]).way([(15, 21.2, 1.3), (14.6, 17, 1.3), (14, 13, 1.3)], ["crawl", (2.2, 2.3), (3.4, 3.)])
    # the high way: from the landing by the north wall over the bridge to the south ledge, and down
    north = [(-24.5, -1.5, 3.1), (-22.5, 4.5, 3.5), (-18, 10.4, 3.9), (-11, 13.4, 4.1), (-5, 13.6, 4.2)]
    H.way([(-24.6, -1.8, 3.1), (-23.6, 1.2, 3.3), (-22.6, 4.4, 3.5), (-20.6, 7.4, 3.7)], [(3.4, 3.4), (3.4, 3.3), (3.6, 3.4), (4., 4.)])
    H.shelf(north, 2.7, thick=1.7, under=.35)
    H.shelf([(9, -18.6, 3.0), (9, -16, 3.0), (9, -13.4, 3.0)], 2.8, thick=1.6, under=.1, rough=.1)
    H.shelf([(-5.4, 13.8, 4.2), (-4, 8, 4.5), (-2.4, 0, 4.7), (-1, -7, 4.3), (.2, -12.8, 3.7)], 2.2, thick=.75, arch=2.4, head=3.4)
    H.shelf([(-1.5, -13.4, 3.6), (4, -13.8, 3.2), (9, -13.6, 3.0), (14, -11.6, 2.4), (17, -8, 1.4), (17.5, -4, .6)], 3.0, thick=2.0, under=.3)
    for i, (x, y, z, h) in enumerate((((-9.5, -8.4, .3, (1.7, 1.3, 1.2))), (6., -1.2, -1., (1.5, 1.1, 1.3)), (11.5, 8.8, .6, (2.2, 1.5, 1.5)), (-15.5, 6.2, .4, (1.6, 1.2, .9)), (18.8, 3.8, -.6, (2., 1.5, 1.6)), (1.2, 11.4, .8, (1.3, 1., .7)), (-3.4, -4.0, -.7, (1., .8, .8)))):
        H.block((x, y, z), h, i*1.3, .15, i)
    for i, (x, y, top, r) in enumerate(((23.6, -3.5, 9.5, 1.9), (-12.5, -14., 8.5, 1.6), (-22.2, 11.6, 11., 1.7), (19.6, 11.8, 8., 1.5))):
        H.drape((x, y), top, -.4, r, i)
    V = H.cut(38500)
    return H, V


def mossed(m, n, up):
    """Moss lies on every ledge and stone that looks up, thickest where the day comes."""
    k = np.sin(m[:, 0]*.9+1)*np.sin(m[:, 1]*1.1+m[:, 2]*.7)
    return np.where((n[:, 2] > .52+.18*k) & (up < 9.) & (up > .1), LOAM, "")


def limes():
    C = deep.LIME
    H = Hollow((-.5, -43, -1.5), (21, -21.4, 13), C.rock(seed=5, out=.8), h=.17)
    H.port((9, -21.8, 3.0), (0, 1), "walk")
    def floor(x, y):                                                  # steps down to the pool, each with a lip that the lime has built, scalloped
        a = np.arctan2(y+33., x-10)
        q = np.hypot((x-10)/5.6, (y+33.)/4.4)*(1+.07*np.sin(5*a+1)+.05*np.sin(11*a)+.03*np.sin(23*a))
        z = 3.05+.5*ease(np.hypot((x-10)/9, (y+33)/7.5), .7, 1.)
        for r_, drop_ in ((1.08, .20), (.88, .20), (.68, .22)):
            z = z-drop_*ease(r_-q, 0., .03)+.15*np.exp(-((q-r_-.015)/.030)**2)
        return z-1.0*ease(.62-q, .0, .35)
    H.way([(9, -21.8, 3.0), (9.2, -25, 3.05), (9.6, -28, 3.05)], ["walk", (3.4, 3.4), (5, 5)]).room((10, -33, 3.05), (8.6, 7.6), 7., bed=floor, seed=4)
    for i, (x, y, top, r) in enumerate(((3.4, -29.5, 8.2, 1.4), (17., -30, 8.6, 1.5), (16.2, -37.4, 7.6, 1.3), (4., -37.6, 8.4, 1.5), (10.4, -40.4, 8.8, 1.7), (7.2, -40.0, 7.2, 1.0))):
        H.drape((x, y), top, 2.8, r, i)
    V = H.cut(33000, thin=.16)
    return H, V


def den():
    C = deep.CLAY
    H = Hollow((8.5, 20.8, -3.5), (25.5, 39, 6.2), C.rock(seed=8), h=.15)
    H.port((15, 21.2, 1.3), (0, -1), "crawl")
    H.way([(15, 21.2, 1.3), (15.3, 24, .9), (16.4, 27.4, .1)], ["crawl", (2.1, 2.2), (2.6, 2.4)], square=2.).room((17, 32, -.1), (6., 5.), 3.9, bed=lambda x, y: -.15+.5*ease(np.hypot((x-17)/6, (y-32)/5), .45, 1.), shape=Hollow.DOME, seed=2, bays=.05)
    V = H.cut(8200)
    return H, V


# ---- spaces
def under_jungle():
    s = Space("UnderJungle", "The wood under the ground", "A cavern with a hole in its roof. Roots have come down through it and a jungle has grown up under it, on both banks of a river.", "jungle", kind="lair", people="nobody")
    C, R = deep.JUNGLE, rand("under jungle")
    H, V = carved("cavern", cavern)
    s.shell("JungleRock", V, *C.sheets, colour=C.colour(V, wet=RIVER+.1), cell=24., pick=mossed)
    s.walk = V
    # stones
    m = mesh.Mesh()
    g.talus(m, V, R, 170, (.12, .8), JUNGLE, (1.0, .96, .84))
    g.stones(m, [(x, float(bend(x))+q, H.drop((x, float(bend(x))+q, 3.)) or -1.5, R.uniform(.35, 1.1)) for x, q in [(R.uniform(-13, 20), R.choice((-1, 1))*R.uniform(1.6, 4.)) for _ in range(34)]], R, JUNGLE, (.62, .62, .56))
    for x in np.arange(-15, 21, .8):
        for q in (-1.5, 0., 1.5):
            if R.random() < (.6 if -9 < x < -2 or 9 < x < 15 else .12):
                a, b, w = x+R.uniform(-.4, .4), float(bend(x))+q+R.uniform(-.6, .6), R.uniform(.45, 1.25)
                g.stones(m, [(a, b, RIVER-w*.22, w*1.15)], R, JUNGLE, (.50, .52, .46), .1)
    Q = [(x, float(bend(x))+k) for x, k in ((R.uniform(-15, 20), R.choice((-1, 1))*R.uniform(2.6, 5.2)) for _ in range(420))]          # the shingle at the water's edge
    g.stones(m, [(x, y, z, R.uniform(.05, .26)) for x, y, z in ((x, y, H.drop((x, y, 2.6))) for x, y in Q) if z is not None and RIVER-.5 < z < RIVER+.7], R, JUNGLE, (.78, .76, .68), .1)
    n_ = mesh.Mesh()
    g.made(n_, "mossy", tall=1.)
    s.store("RiverStones", n_, kind="furniture")
    for i, (x, q, k) in enumerate(((-9.5, 3.6, 1.0), (-5.5, -3.5, 1.2), (-1.0, 3.7, .8), (3.2, -3.6, 1.1), (6.5, 3.4, .9), (8.0, -4.4, .8), (12.8, 3.6, 1.2), (15.6, -3.4, 1.), (-13., -3.6, 1.1), (1.2, 4.6, 1.), (18., 3.8, .9))):
        y = float(bend(x))+q
        z = H.drop((x, y, 2.6))
        if z is not None and z < 1.6:
            s.use("RiverStones", (x, y, z-.16*k), i*1.7, k)
    n_ = mesh.Mesh()
    g.made(n_, "column", tall=10., wide=.7)
    s.store("DripColumn", n_, kind="room")
    for i, (x, y) in enumerate(((-9.2, 10.8), (20.2, -9.6), (-14.6, 9.4))):
        lo, hi = H.drop((x, y, 5.)), H.roof((x, y, 5.))
        if lo is not None and hi is not None:
            s.use("DripColumn", (x, y, lo-.25), i*2., (hi-lo+.9)/10.)
    n_ = mesh.Mesh()
    g.made(n_, "bank", tall=1.)
    s.store("MossBank", n_, kind="furniture")
    for i, (x, q, k) in enumerate(((-11.4, 4.6, 1.3), (-7.0, -4.8, 1.5), (4.8, 4.9, 1.4), (10.6, -4.9, 1.5), (9.4, 4.8, 1.2), (14.2, 4.9, 1.4), (0.8, -5.0, 1.3), (-15.0, 4.4, 1.2), (17.2, -4.8, 1.3))):
        y = float(bend(x))+q
        z = H.drop((x, y, 2.6))
        if z is not None and z < 2.:
            s.use("MossBank", (x, y, z-.22*k), (0. if q > 0 else math.pi)+.35*math.sin(i*2.1), k)
    m2 = mesh.Mesh()                                              # the bridge's own rock, drawn over the ledge that carries: its back follows the way
    g.made(m2, "bridge", (0, 0, 0), 0., 4., solid=False, tile=(JUNGLE, 3.2), col=1.15)
    way = np.array([(-5.4, 13.8, 4.2), (-4, 8, 4.5), (-2.4, 0, 4.7), (-1, -7, 4.3), (.2, -12.8, 3.7)])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way[:, :2], axis=0), axis=1))])
    for key, (P, UV, C, N) in list(m2.merged().items()):
        x0, x1 = P[..., 0].min(), P[..., 0].max()
        bins = np.linspace(x0, x1, 15)
        v = P.reshape(-1, 3)
        mid = np.abs(v[:, 1]) < 1.2
        top = np.array([v[mid & (np.abs(v[:, 0]-b) < .9), 2].max() for b in bins])
        t = np.interp(P[..., 0], (x0, x1), (run[-1]+1.2, -1.2))
        c = np.stack([np.interp(t, run, way[:, i]) for i in range(3)], -1)
        c[..., :2] += np.where(t[..., None] < 0, t[..., None], np.where(t[..., None] > run[-1], t[..., None]-run[-1], 0))*unit(way[-1, :2]-way[0, :2])
        i = np.clip(np.searchsorted(run, t)-1, 0, 3)
        d = unit(way[i+1, :2]-way[i, :2])
        crown = np.interp(P[..., 0], bins, top)
        deck = (np.interp(t, np.linspace(-1.2, run[-1]+1.2, 13), [(lambda q, z: z if z is not None and abs(z-q[2]) < 1. else q[2])((*[np.interp(e, run, way[:, j]) for j in range(3)],), H.drop((*[np.interp(e, run, way[:, j]) for j in range(2)], np.interp(e, run, way[:, 2])+1.2), 3.)) for e in np.linspace(-1.2, run[-1]+1.2, 13)]))
        low = np.interp(t, (0, 4.5, run[-1]-4.5, run[-1]), (1.35, 1.15, 1.15, 1.35))
        R3 = np.stack([c[..., 0]-d[..., 1]*P[..., 1]*-.62, c[..., 1]+d[..., 0]*P[..., 1]*-.62, deck+.05+(P[..., 2]-crown)*low], -1)
        fn = np.repeat(np.cross(R3[:, 1]-R3[:, 0], R3[:, 2]-R3[:, 0]), 3, 0)
        _, own = np.unique(np.round(R3.reshape(-1, 3), 3), axis=0, return_inverse=True)
        own = own.ravel()
        N = unit(np.stack([np.bincount(own, fn[:, i]) for i in range(3)], -1))[own].reshape(-1, 3, 3)
        m3 = mesh.Mesh()
        moss = N[..., 2].mean(1) > .55
        m3.tris(key, R3[~moss], UV[~moss], C[~moss], N[~moss])
        m3.tris(LOAM, R3[moss], R3[moss][..., :2]/3., np.clip(C[moss]*1.1, 0, 1), N[moss])
        s.piece("RockBridge", m3, kind="room")
    s.piece("JungleStones", m, kind="rock" if m.count < 3900 else "room")
    # roots
    for i, (x, y, n, thick, k) in enumerate(((.6, 9.0, 24, .32, 1.7), (8.7, 7.6, 11, .20, 1.1), (-9.5, 5.2, 9, .17, 1.0), (12.4, -7.4, 9, .16, .9))):
        m = mesh.Mesh()
        if i == 0:                                                     # the great one, that the day comes down: it stands on the bank and goes out through the hole
            z = H.drop((x, y, 5.))
            g.made(m, "roots", (x, y, z-.45), .5, 14.6-z, .62)
            s.piece("RootFall1", m, kind="room", big=True)
            continue
        g.rootfall(m, H, (x, y, 7.5), rand(f"fall {i}"), n, thick, k, reach=(.85, .5, .6, .4)[i], splay=(4.6, 2.6, 2.4, 2.0)[i], top=14.5 if i == 0 else None)
        s.piece(f"RootFall{i+1}", m, kind="room")
    m = mesh.Mesh()
    for i in range(20):
        a = math.tau*i/20
        g.crawl(m, H, (4.5+5.*math.cos(a), 5+5.*math.sin(a), 14.5+R.uniform(-1, 2)), (math.cos(a)*.6, math.sin(a)*.6, -.6), R.uniform(5, 12), R.uniform(.07, .2), R, .35, .55)
    for x, y, z, h in ((-24, 6, 8, (.3, .3, -1)), (-14, 15, 9, (.4, 0, -1)), (3, 16, 8, (.5, 0, -1)), (22, 5, 8, (0, .3, -1)), (16, -13, 8, (-.5, .2, -1)), (12, 11, 9, (.4, .1, -1)), (18, 2, 9, (.3, 0, -1)), (20, -6, 8, (0, .3, -1)), (8, -13, 8, (.3, 0, -1)), (-10, 13, 9, (.2, 0, -1)), (24, 1, 7, (0, -.2, -1)), (13, 12, 6, (-.4, 0, -1)), (-2, -15, 8, (.1, 0, -1)), (-6, -16, 8, (.4, .1, -1)), (-20, -11, 7, (.3, 0, -1))):
        g.crawl(m, H, (x, y, z), h, 9., .2, R, .5, .5, 2)
    s.piece("RootsOnRock", m, kind="room")
    # green
    leaf = cells()
    m = mesh.Mesh()
    for i in range(46):
        a = R.uniform(0, 6.28)
        p = H.snap((4.5+5.3*math.cos(a), 5+5.3*math.sin(a), R.uniform(11.5, 17.5)), .05)
        o = H.out_(p)*(1, 1, 0)
        g.creeper(m, p, R, R.choice(("curtain", "ivy", "curtain", "beard")), R.uniform(.9, 1.7), R.uniform(1.6, 4.2), o/max(np.linalg.norm(o), .1) if np.linalg.norm(o) > .2 else None)
    for x, y, z in [(-24, 6, 7), (-20, 10, 8), (-3, 15.5, 7), (2, 15.5, 9), (22, 7, 8.6), (22, 10, 8), (13, -14, 7), (17, -11, 8), (-4, -15.5, 8), (-16, -13, 6.5)]:
        for _ in range(2):
            p = H.snap((x+R.uniform(-1.5, 1.5), y+R.uniform(-1, 1), z+R.uniform(-1, 1)), .05)
            o = H.out_(p)*(1, 1, 0)
            g.creeper(m, p, R, "curtain", R.uniform(1., 1.8), R.uniform(1.6, 3.4), o/max(np.linalg.norm(o), .1) if np.linalg.norm(o) > .2 else None)
    for i in range(60):                                          # under the bridge's edges and the ledges' lips
        t = R.random()
        q = np.array([-5.4+5.6*t, 13.8-26.6*t, 4.1])
        k = R.choice((-1, 1))
        p = q+(k*1.42, k*.3, R.uniform(-.45, -.05))
        g.creeper(m, p, R, R.choice(("curtain", "ivy", "curtain", "beard")), R.uniform(.8, 1.5), R.uniform(1.0, 2.9), (k, k*.2, 0))
    for i in range(760):                                         # tufts in every ledge the day reaches
        a, q = R.uniform(0, 6.28), R.uniform(5, 15)
        p = H.snap((4.5+q*math.cos(a), 5+q*.8*math.sin(a), R.uniform(2.5, 12)), .02)
        o = H.out_(p)
        if o[2] < -.5 or o[2] > .45 or abs(H.at(p)) > .12:
            continue
        e, w = np.array([-o[1], o[0], 0])/max(np.hypot(*o[:2]), .2), R.uniform(.35, .8)
        for t in (-.5, .1, .6):
            k = o*(1, 1, .3)+e*t*.7
            g.card(m, LEAF, p+k*w*1.2+(0, 0, .55*w)-e*w*.55, p+k*w*1.2+(0, 0, .55*w)+e*w*.55, -(k*w*1.2+np.array([0, 0, .75*w])), leaf[R.choice(("fern", "broad", "fern"))], R.uniform(.55, 1.05), .12)
    s.piece("JungleGreen", m, kind="room")
    m = mesh.Mesh()
    g.mosslocks(m, [tuple(H.snap((x, y, z), .03)) for x, y, z in [(R.uniform(-6, 1), R.uniform(-11, 13), 3.6) for _ in range(36)]], R)
    s.piece("JungleMoss", m, kind="room")
    # stone that drops, and what glows
    m = mesh.Mesh()
    for x, y, n in ((-17, -6, 10), (-14, 9, 9), (14, -10, 9), (18, 8, 8), (-23, -2, 6)):
        g.icicles(m, H, (x, y, 5.5), R, n, 1.9, (.4, 2.6))
    s.piece("JungleDrops", m, kind="room")
    caps_store(s)
    for i, (x, y) in enumerate(((-12.5, -8.8), (-19.5, 6.6), (9.6, 10.6), (-16.4, -6.2), (16.2, -6.6), (17., 12.2), (-6.6, 12.0), (3.4, -9.4))):
        z = H.drop((x, y, 3. if i not in (6,) else 7.))
        k = i % 4+1
        s.use(f"GlowCaps{k}", (x, y, z), i*1.7, (1., .85, 1.15, .9)[i % 4])
        s.light(f"caps-{i+1}", (x, y, z+1.5), 7.5, (.20, .75, .85), 1.15, i < 3, fixture="glowing caps")
    m = mesh.Mesh()
    for x, y, z in ((22.3, -4.5, 2.2), (20.5, -10.3, 3.2), (-9.3, 11.5, 5.4), (-24.6, -6, 4.4), (12.6, 9.6, 1.5)):
        g.shelves(m, H, (x, y, z), R, 7, .62)
    s.piece("ShelfCaps", m, kind="room")
    s.light("shelf-1", (21., -5.4, 3.4), 5., (1., .50, .16), .9, fixture="orange shelf fungus")
    s.light("shelf-2", (-23.6, -6, 5.4), 4., (1., .50, .16), .8, fixture="orange shelf fungus")
    n_ = mesh.Mesh()
    g.glowbud(n_, rand("buds"))
    s.store("GlowBuds", n_, kind="plant")
    for x, y in ((-13, -7), (-18.6, 7.6), (8.5, 9.6), (13, -5), (4, 10), (-7, 7.6), (-21, -1), (16.4, 10.8)):
        g.buds(s, H, (x, y, H.drop((x, y, 3.)) or 0), R, 9, 1.6)
    # the way in and the ways on
    s.piece("DarkWest", dark("walk"), at=(-35.3, -5, 3.2), yaw=math.pi/2, door=True, what="up to the wood")
    s.piece("DarkRiver", dark((5.4, 5.2)), at=(-20, -21.5, -1.4), yaw=math.pi, door=True, what="with the river, to the storm pool")
    burrow(s)
    s.water.append(dict(id="river", level=RIVER, outline=[(-26, -23.4), (29, -23.4), (29, 22), (-26, 22)], what="a slow river, brown and clear, knee deep at its banks and over a man's head in the middle", tint=(.20, .26, .16, 1)))
    s.piece("DarkLime", dark("walk"), at=(9, -21.7, 3.0), yaw=math.pi, door=True, what="to the lime gallery")
    s.door("jungle/lime", "DarkLime", (9, -21.7, 3.0), math.pi, (9, -19.6, 3.05, 0.), "lime/in", "to the lime gallery", clear=(2.6, 2.9))
    s.falls.append(dict(id="fall", deep=.3, top=(20.4, 6.6, 5.0), foot=(18.4, 6., RIVER), wide=2.6, turn=math.radians(107), what="the river comes in over a lip of rock"))
    m = mesh.Mesh()
    g.skylight(m, (4.5, 5, 19.2), 7.4)
    s.piece("SkyJungle", m)
    s.light("sky", (4.5, 5, 15.2), 28., (.96, 1., .80), 20., True, "daylight", "the hole in the roof")
    s.light("sky-foot", (4.4, 7.2, 4.2), 15., (.92, 1., .60), 13., False, "daylight", "the day that lands on the bank")
    for x, y, h in [(4.4, 8.6, 1.3), (6.2, 9.4, 1.1), (2.6, 10., 1.2), (7.6, 7.2, .9), (-.6, 8.4, 1.2), (9.6, 9.4, 1.0), (-11, 8.4, .9), (-7.4, 8.8, 1.1), (3.2, -4.2, 1.1), (5.2, -5., .9), (8.6, -5.4, 1.2), (-1.6, -7.2, 1.), (11.4, -6.2, .8), (-13.6, -10.2, .9), (-17., 4.4, .8), (14.6, 11.8, .9), (1., 13.4, .8), (12.8, 6.8, .8)]:
        z = H.drop((x, y, 3.2))
        if z is not None and z > RIVER+.1:
            s.plant("fern", (x, y, z-.03), h, h*1.6)
    for i in range(150):                                              # the bank under the hole is packed; it thins into the dark
        a, q = R.uniform(0, 6.28), 9.5*R.random()**.6
        x, y = 4.6+q*1.15*math.cos(a), 8.2+q*.72*math.sin(a)
        z = H.drop((x, y, 3.2))
        if z is None or z < RIVER+.12 or z > 3. or np.hypot(x-.6, y-9) < 1.8 or (abs(x-8.6) < 1.1 and abs(y-11) < .9):
            continue
        k, h = R.choice((("fern", R.uniform(.7, 1.3)), ("fern", R.uniform(.6, 1.1)), ("leafy", R.uniform(.8, 2.0)), ("palm", R.uniform(1.1, 2.4)), ("leafy", 1.2)))
        s.plant(k, (x, y, z-.03), h)
    for i in range(130):
        x, y = R.uniform(-22, 20), R.uniform(-13, 14)
        z = H.drop((x, y, 3.2))
        if z is not None and RIVER+.15 < z < 2.6 and np.sin(x*.6)*np.sin(y*.7+1) > -.25:
            s.plant(R.choice(("fern", "fern", "leafy")) if y > -3 else "fern", (x, y, z-.03), R.uniform(.6, 1.2))
    for x, y, h, k in ((3.0, 11.6, 6.4, "banana"), (6.6, 12.6, 5.6, "banana"), (9.6, 9.0, 4.6, "banana"), (5.4, 11.2, 5.2, "banana"), (8.4, 11.6, 4.4, "banana"), (2.2, 12.6, 4.2, "slim"), (6.8, -7.2, 3.8, "slim"), (4.0, 9.8, 2.0, "leafy"), (7.2, 9., 1.8, "palm"), (1., 9.9, 1.7, "palm"), (5., -6.6, 1.6, "leafy"), (-9.4, 7., 1.4, "leafy"), (9.8, -7.4, 1.6, "palm")):
        z = H.drop((x, y, 3.2))
        s.plant(k, (x, y, (z or 1)-.04), h, h*.45)
    s.ambient = (.044, .066, .056), (.024, .030, .020), (.034, .050, .042)
    s.fog = dict(near=12., far=95., most=.30, colour=(.016, .034, .032))
    s.extra.update(exposure=1.1, haze=.007)
    s.door("jungle/west", "DarkWest", (-35.3, -5, 3.2), -math.pi/2, (-33.4, -5, 3.25, -math.pi/2), "jungle/mouth", "up to the wood", clear=(2.6, 2.9))
    s.door("jungle/river", "DarkRiver", (-20, -21.5, -1.4), math.pi, (-19.6, -19.2, max(H.drop((-19.6, -19.2, 0.)), RIVER-1.15), 0.), "storm/north", "with the river", clear=(5.4, 5.2))
    s.view("from the landing", (-26.4, -3.6, 4.85), (4, 4, 4.2), 17)
    s.view("from the bridge", (-1.5, -8.6, 5.9), (5, 9, 4.2), 17)
    s.view("from the bank", (12.6, -5.4, 2.5), (.8, 6.6, 4.5), 16)
    s.view("under the hole", (-3.6, 9.4, 2.3), (7, 4, 8.5), 15)
    s.view("the beast's den", (15.9, 28.6, 1.5), (18.4, 34, .2), 15)
    return s


def dark(size):
    """A way on that nobody can see down: a plane of dark across a port, a little inside it. It looks to -y."""
    from lite import hollow
    w, h = hollow.WAYS[size] if isinstance(size, str) else size
    m = mesh.Mesh()
    m.quad(ASH, (-w/2-.3, .0, -.3), (w/2+.3, .0, -.3), (w/2+.3, .0, h+.3), (-w/2-.3, .0, h+.3), [(0, 0)]*4, .0)
    return m


def lime_gallery():
    s = Space("LimeGallery", "The gallery of the limed dead", "A spring full of lime runs down over whoever died here and turns them to stone. The newest can still be recognised.", "jungle", people="nobody")
    C, R = deep.LIME, rand("lime gallery")
    s.piece("DarkLimeIn", dark("walk"), at=(9, -21.9, 3.0), yaw=0., door=True, what="back to the wood")
    s.door("lime/in", "DarkLimeIn", (9, -21.9, 3.0), 0., (9.1, -24., 3.05, math.pi), "jungle/lime", "back to the wood", clear=(2.6, 2.9))
    s.water.append(dict(id="lime-pool", level=2.46, outline=[(2.4, -39), (17.6, -39), (17.6, -26), (2.4, -26)], what="still water, milk white with lime", tint=(.42, .52, .46, 1)))
    s.ambient = (.050, .052, .048), (.030, .031, .027), (.038, .040, .036)
    s.extra.update(exposure=1.25, haze=.006)
    s.view("among the limed dead", (9., -24.8, 4.6), (10.6, -34, 3.9), 17)
    s.view("across the pool", (15.4, -29.2, 4.6), (6.2, -36.4, 4.0), 17)
    H, V = carved("lime", limes)
    s.shell("LimeRock", V, C.face, C.face, C.drip, colour=np.clip(C.colour(V, wet=2.36)*np.array([.80, .70, .55])*(1-.52*ease(V.N[:, 2:], .4, .8)*(.75+.35*noise(V.V[None], 19, 1.1, 2)[0][:, None])), 0, 1), cell=None, reach=.9,
            pick=lambda q, n, up: np.where((q[:, 2] < 5.2) & (np.hypot((q[:, 0]-10)/8.2, (q[:, 1]+33)/6.6) < 1.) & (n[:, 2] > .45) & (np.hypot((q[:, 0]-10)/8.2, (q[:, 1]+33)/6.6) < .7), CRUST, ""))
    m = mesh.Mesh()
    n_ = mesh.Mesh()
    g.made(n_, "column", tall=7., wide=.72, col=(.96, .92, .84), low=.6)
    s.store("LimeColumn", n_, kind="room")
    for i, (x, y, w) in enumerate(((4.9, -30.4, 1.), (15.4, -31.2, .95), (14.6, -36.4, .8), (6.0, -38.0, .85), (3.4, -34.2, .8))):
        lo, hi = H.drop((x, y, 5.)), H.roof((x, y, 5.))
        s.use("LimeColumn", (x, y, lo-.2), i*1.9, (hi-lo+.7)/7.)
    n_ = mesh.Mesh()
    g.made(n_, "rims", tall=1., col=(.96, .92, .84))
    s.store("RimSteps", n_, kind="furniture")
    for i, (x, y, k) in enumerate(((11.8, -29.5, .62), (8.3, -29.7, .55), (15.7, -34.1, .72), (10.4, -37.5, .74), (3.9, -31.9, .62), (6.6, -36.9, .6))):
        z = H.drop((x, y, 4.6))
        f = np.array([10.-x, -33.-y])
        s.use("RimSteps", (x, y, (z or 2.9)-.2*k), math.atan2(f[0], -f[1]), k)
    n_ = mesh.Mesh()
    g.made(n_, "mound", tall=2., col=(.96, .92, .84))
    s.store("LimeMound", n_, kind="furniture")
    for i, (x, y, k) in enumerate(((16.9, -29.0, .95), (4.6, -28.2, .8), (17.4, -33.0, .9), (6.9, -40.2, 1.05), (11.6, -40.0, 1.1), (3.2, -38.0, .9), (15.6, -38.8, .85))):
        z = H.drop((x, y, 4.6))
        if z is not None:
            s.use("LimeMound", (x, y, z-.12), i*1.9, k)
    n_ = mesh.Mesh()
    g.made(n_, "drips", tall=2., col=(.96, .92, .84), solid=False)
    s.store("LimeCluster", n_, kind="furniture")
    for i, (x, y, k) in enumerate(((8.0, -36.6, 1.3), (11.8, -37.2, 1.1), (6.4, -31.6, 1.0), (13.6, -31.4, 1.0), (10.2, -28.6, .8), (12.6, -34.2, .9), (8.6, -33.0, .8), (10.4, -39.4, 1.2), (7.4, -27.6, .7), (12.8, -27.8, .75))):
        z = H.roof((x, y, 5.))
        if z is not None:
            s.use("LimeCluster", (x, y, z-2.*k+.35*k), i*2.3, k)
    for x, y, n in ((10, -31, 12), (7.6, -35, 9), (13, -36.6, 9), (9.4, -26.4, 7), (12.6, -29.4, 7)):
        g.icicles(m, H, (x, y, 5.4), R, n, 1.8, (.3, 1.9), foot=False)
    for x, y in ((8, -29.6), (12, -31.6), (7, -33.4), (13.4, -34.2), (10, -36.2), (9.4, -31.4), (5.6, -35.8), (15.2, -31.0)):
        g.straws(m, H, (x, y, 5.4), R, 34, 1.3, (.15, 1.1))
    s.piece("LimeDrops", m, kind="hall")
    m = mesh.Mesh()
    g.talus(m, V, R, 420, (.03, .29), LIME, (1., .97, .9))
    s.piece("LimePebbles", m, kind="room")
    m = mesh.Mesh()
    for i, (x, y, a, pose, k) in enumerate(((7.2, -28.8, -.1, "shields", 1.), (10.3, -28.0, .5, "kneels", 1.), (13.0, -29.0, .45, "slumps", 1.), (5.2, -33.0, -1.5, "kneels", .96), (14.7, -32.2, 1.5, "robed", 1.), (13.2, -37.7, .4, "robed", 1.05), (8.2, -38.3, -.1, "robed", .97), (4.7, -36.0, -.9, "shields", .98), (15.8, -36.0, 1.3, "slumps", 1.05))):
        z = H.drop((x, y, 4.6))
        g.dead(m, (x, y, (z or 3)-.05), a+math.pi, R, pose, k, (1., .95, .84) if i < 4 else (.86, .82, .72))
    s.piece("LimedDead", m, kind="room")
    s.falls += [dict(id=f"step-{i+1}", kind="trickle", deep=.02, wide=w, top=t, foot=f, what="a thread of lime water over the lip of a step") for i, (t, f, w) in enumerate((((13.6, -29.6, 2.92), (13.1, -30.1, 2.70), .5), ((6.4, -36.2, 2.92), (6.9, -35.7, 2.70), .6), ((12.4, -30.9, 2.70), (12.0, -31.3, 2.47), .7)))]
    s.falls.append(dict(id="drip", kind="drip", deep=0., wide=.1, top=(10., -31., 8.), foot=(10., -31., 2.46), what="drops from the roof into the milk-white pool"))
    s.light("lime-pool", (10., -33.2, 3.9), 8., (.62, .92, .72), 1.1, True, fixture="the milk-white pool, lit from under by what lives in it")
    s.light("lime-door", (9.4, -26.4, 5.6), 8., (1., .86, .66), 1.2, fixture="what is left of the day")
    n_ = mesh.Mesh()
    g.glowbud(n_, rand("buds"))
    s.store("GlowBuds", n_, kind="plant")
    for x, y in ((6.8, -34.8), (13., -32.2), (9.8, -36.6), (12.2, -29.6), (6.2, -31.8)):
        g.buds(s, H, (x, y, H.drop((x, y, 5.)) or 3.), R, 8, 1.1)
    return s


def burrow(s):
    C, R = deep.CLAY, rand("burrow")
    H, V = carved("burrow", den)
    c = C.colour(V)
    claw = np.sin(V.V[:, 2]*9+V.V[:, 0]*3.1+V.V[:, 1]*2.7) > .35
    s.shell("BurrowClay", V, *C.sheets, colour=np.where(claw[:, None] & (V.N[:, 2:] < .6), c*.80, c), cell=None)
    m = mesh.Mesh()
    g.castskin(m, [(14.8, 22.6, 1.45), (15.2, 24.6, 1.0), (16.0, 27, .3), (14.6, 29.6, .06), (13.2, 32.4, .1), (14.4, 35, .15)], .42, R)
    s.piece("CastSkin", m, kind="furniture")
    m = mesh.Mesh()
    g.made(m, "twigs", (18.4, 33.4, -.16), .7, .62, 1.7, col=(.62, .58, .46))
    for i in range(6):
        a = i*2.4
        g.egg(m, (18.4+.62*math.sqrt(i/3)*math.cos(a), 33.4+.62*math.sqrt(i/3)*math.sin(a), .06), R.uniform(.42, .54), R, False)
    s.piece("BurrowNest", m, kind="building")
    m = mesh.Mesh()
    for i in range(9):
        g.rootfall(m, H, (R.uniform(13, 21), R.uniform(28.5, 35.5), 1.5), R, 3, .05, .35, reach=0.)
    g.talus(m, V, R, 40, (.08, .3), C.face, .9)
    s.piece("BurrowRoots", m, kind="room")
    s.light("burrow-mould", (13.4, 29.4, 1.2), 5.5, (.52, .95, .42), .75, True, fixture="mould on the clay")
    s.light("burrow-back", (19.6, 35, 1.4), 5., (.52, .95, .42), .6, fixture="mould on the clay")
    s.extra["mould"] = True
    s.held("bones-1", "Dawnguard.esm:00E3E3", (20.6, 29.8, .0), .6, "what the snakes have eaten: a heap of bones, trodden in", .5)
    s.held("bones-2", "Skyrim.esm:0AF5FB", (15.4, 34.6, .0), 1.9, "a hunter, who got as far as the eggs")


def basin(x, y):
    """The storm pool's bed: a shelf where the eggs lie, a deep, and the shore."""
    f = np.hypot(np.asarray(x)/16., np.asarray(y)/12.)
    shelf_ = -.55-.10*np.sin(x*1.3)*np.sin(y*1.1)
    deep_ = -3.6*ease(1-np.hypot((np.asarray(x)-5.)/8.5, (np.asarray(y)+1.)/6.5), 0, .55)
    return np.minimum(shelf_, deep_)+1.1*ease(f, .80, 1.0)


def storm():
    H = Hollow((-22, -18, -6), (25, 28, 15), deep.JUNGLE.rock(seed=31, out=1.0, whole=.55), h=.21)
    H.port((-7, 26.4, -1.4), (0, 1), (5.4, 5.2)).port((23.4, -7.5, 1.6), (1, 0), "walk")
    H.room((0, 0, -.5), (17, 12.6), 11.5, bed=basin, seed=6, bays=.09)
    H.way([(-7, 26.4, -1.4), (-7.1, 23.6, -1.4), (-7.4, 20, -2.6), (-6.4, 16.4, -3.3), (-4.6, 11, -2.8), (-3, 7, -1.2)], [(5.4, 5.2), (5.4, 5.2), (5, 4.6), (4.2, 2.6), (4.4, 3.0), (6, 5)])       # under a lip of rock
    H.way([(23.4, -7.5, 1.6), (19.6, -7.4, 1.5), (14.5, -7., 1.1), (11.5, -6.4, .6)], ["walk", (3.2, 3.2), (4.2, 4), (5, 4.4)])
    H.shelf([(12.5, -6.4, .75), (13.6, -1, 1.5), (12.4, 4.6, 2.3), (7, 8.6, 3.0), (1, 10., 3.2), (-4, 9.4, 3.2)], 2.7, thick=2.2, under=.3)
    H.shelf([(12.6, -6.5, .72), (10.4, -6.0, .35), (8.2, -5.2, -.15), (6.6, -4.6, -.62)], 2.6, thick=1.4, under=.2, head=0, rough=.3)       # and the way out of the water
    H.shelf([(-13.4, 3.4, .5), (-13.6, -2.6, .5), (-10, -7.6, .5)], 3.0, thick=2.4, under=.25)
    for i, (x, y, r, top, a) in enumerate(((-7.4, -3.2, .50, 1.5, .3), (-4.6, -6.8, .42, .9, 1.2), (-9.8, 1.2, .52, 1.3, 2.), (-1.4, -8.0, .55, 1.9, .8), (-5.2, 3.6, .46, 1.0, 1.7), (2., -4.0, 1.3, -.1, .2), (10.4, 1.8, 1.4, .3, 1.), (-13., -7.2, .8, .5, 2.2))):
        def worn(q, x=x, y=y, r=r, top=top, a=a, i=i):                 # a stone that water has gone round for ages: narrow head, broad foot, grooves
            z = q[..., 2]
            t = np.clip((z+1.2)/(top+1.2), 0, 1)
            u, v = q[..., 0]-x-.12*np.sin(z*1.3+a), q[..., 1]-y-.12*np.cos(z*1.1+a)
            w = r*np.sqrt(np.clip(1-t**3.2, 0, 1))*(1.35-.45*t)*(1+.10*np.sin(3*np.arctan2(v, u)+a+z))
            return np.maximum(np.hypot(u, v*1.18)-w, z-top)+.09*noise(q, 60+i, .7, 2)
        H.stone((x-2.4, y-2.4, -2.5), (x+2.4, y+2.4, top+.5), worn)
    H.shaft((-3., -2.), 1.3, 8., 15., seed=1)
    V = H.cut(33000, thin=.16)
    return H, V


def storm_pool():
    s = Space("StormPool", "The pool where the storm beasts lay", "Eggs of the marsh's lightning beast lie in the shallows of a flooded cave and light it. Some have gone dark.", "jungle", people="wamasu")
    C, R = deep.JUNGLE, rand("storm pool")
    H, V = carved("storm", storm)
    s.shell("StormRock", V, *C.sheets, colour=np.clip(C.colour(V, wet=.1, green=.55), 0, 1)*np.array([.62, .68, .80]), cell=26.)
    m = mesh.Mesh()
    g.talus(m, V, R, 230, (.05, .8), JUNGLE, (.95, 1., 1.05))
    Q = [(x, y, H.drop((x, y, 1.6), 5.)) for x, y in ((-10.4+R.gauss(0, 2.2), -6.8+R.gauss(0, 1.5)) for _ in range(300))]
    g.stones(m, [(*q, R.uniform(.05, .30)*R.random()**.5+.03) for q in Q if q[2] is not None and q[2] > -.7], R, SHINGLE, 1., .1)
    s.piece("StormStones", m, kind="room")
    n, A = 0, []
    n_ = mesh.Mesh()
    g.made(n_, "eggs", tall=1.3, col=(.9, .92, .96))
    s.store("StormNest", n_, kind="building")
    m = mesh.Mesh()
    for i, (x, y, k, live) in enumerate(((-3.4, -4.4, 1., 3), (-7.2, -1.0, .95, 3), (-10.8, -4.4, .9, 2), (-1.4, 1.4, .8, 2), (-8.2, 5.0, .85, 2), (3.4, -7.4, .9, 1), (-12.0, 4.4, .95, 0), (-6.8, -8.2, 1., 0))):
        z = H.drop((x, y, 1.2), 4.)
        if z is None:
            continue
        s.use("StormNest", (x, y, max(z, -.62)-.12), i*2.2+.4, k)
        n += 2
        for e in range(live or 2):                                    # the rest of the clutch, lying against the heap
            a = i*1.3+e*1.25+2.6
            px, py = x+1.55*k*math.cos(a), y+1.55*k*math.sin(a)
            q = H.drop((px, py, 1.2), 4.)
            if q is None or q > .3:
                continue
            g.egg(m, (px, py, q-.05), R.uniform(1.0, 1.35), R, bool(live), 14, .35)
            n += 1
            if live:
                A.append((px, py, q+.85))
    for u, v in zip(A[:-1:2], A[1::2]):
        if np.linalg.norm(np.subtract(u, v)) < 3.2:
            g.arc(m, u, v, R)
    s.piece("StormEggs", m, kind="room")
    s.eggs = n
    for i, (x, y, r) in enumerate(((-3.4, -4.2, 9.5), (-7., -.6, 8.5), (-10.4, -4., 6.5), (-7.6, 4.6, 6.))):
        s.light(f"eggs-{i+1}", (x, y, 1.1), r, (.46, .64, 1.), .62 if i < 2 else .5, i < 3, fixture="eggs that spark under the water: the game's light flickers here")
    m = mesh.Mesh()
    for x, y, c in ((-9, 6, 9), (4, -6, 10), (10, 4, 9), (-1, 4, 8), (-13, -5, 7)):
        g.icicles(m, H, (x, y, 5.), R, c, 2., (.4, 2.4))
    s.piece("StormDrops", m, kind="room")
    n_ = mesh.Mesh()
    g.made(n_, "drips", tall=2., col=(.46, .52, .56), solid=False)
    s.store("StormCluster", n_, kind="furniture")
    for i, (x, y, k) in enumerate(((-9, 6, 1.5), (4, -6, 1.4), (9, 4, 1.3), (-1.4, 5.4, 1.2), (-12.4, -4, 1.3), (0.6, -1.0, 1.), (-6., -4.6, 1.1))):
        z = H.roof((x, y, 4.))
        if z is not None:
            s.use("StormCluster", (x, y, z-2.*k+.4*k), i*2.3, k)
    m = mesh.Mesh()
    for i, (x, y, c) in enumerate(((-3.4, -2.6, 8), (13.6, -4., 7), (3., 8.6, 6))):
        g.rootfall(m, H, (x, y, 6.), rand(f"storm root {i}"), c, .13, .8, reach=.12, top=12.5 if i == 0 else None)
    for x, y, z in ((14, -8, 4), (-14, 0, 5), (0, 11, 7), (10, 8, 6)):
        g.crawl(m, H, (x, y, z), (R.uniform(-1, 1), R.uniform(-1, 1), -.6), 7., .16, R, .5, .5, 2)
    s.piece("StormRoots", m, kind="room")
    # what the beasts shed on the high shelf, and what the hunters left
    m = mesh.Mesh()
    g.castskin(m, [(8.6, 8.2, 3.1), (6., 9.3, 3.2), (3., 9.8, 3.25), (.6, 9.2, 3.3)], .5, R, .3, (.62, .70, .80))
    s.piece("ShedHide", m, kind="furniture")
    for i, (x, y, a, k) in enumerate(((-13.4, -.6, 1.5, .85), (13.4, -5.6, -.3, .8))):
        m = mesh.Mesh()
        z = H.drop((x, y, 2.5))
        g.made(m, "shore", (x, y, (z or 0)-.06), a, k*.8, 1., (1., 1., 1.), solid=False, ground=H)
        s.piece(f"StormShore{i+1}", m, kind="furniture")
    s.piece("DarkNorth", dark((5.4, 5.2)), at=(-7, 26.3, -1.4), yaw=0., door=True, what="back with the river")
    s.piece("DarkEast", dark("walk"), at=(23.3, -7.5, 1.6), yaw=-math.pi/2, door=True, what="out to the river bank")
    s.water.append(dict(id="pool", level=-.36, outline=[(-21, -17), (22, -17), (22, 27), (-21, 27)], what="still water over the eggs, clear, with a deep at the east side", tint=(.10, .17, .26, 1)))
    m = mesh.Mesh()
    g.skylight(m, (-3, -2, 14.8), 2.1)
    s.piece("SkyCrack", m)
    s.light("crack", (-3., -2., 9.6), 14., (1., .92, .76), 14., True, "daylight", "a crack in the roof, choked with roots")
    s.light("way-out", (18.5, -7.4, 3.2), 6., (.66, .80, .86), 1.1, False, "daylight", "the day down the way out")
    s.ambient = (.020, .030, .050), (.012, .018, .030), (.016, .024, .040)
    s.fog = dict(near=6., far=70., most=.25, colour=(.010, .016, .026))
    s.extra.update(exposure=1.0, haze=.006)
    s.held("bones", "Dawnguard.esm:00E3E3", (-13.2, 1.2, .45), 1.2, "what the beasts have eaten", .45)
    s.held("chest", "Skyrim.esm:0AF5FB", (2.4, 9.9, 3.2), .4, "the last of the hunters, who died on the high shelf")
    s.door("storm/north", "DarkNorth", (-7, 26.3, -1.4), 0., (-7.1, 24.2, max(H.drop((-7.1, 24.2, 0.)), -.36-1.15), math.pi), "jungle/river", "back with the river", clear=(5.4, 5.2))
    s.door("storm/east", "DarkEast", (23.3, -7.5, 1.6), -math.pi/2, (20.6, -7.4, 1.6, math.pi/2), "jungle/bank", "out to the river bank", clear=(2.6, 2.9))
    s.view("from the way out", (14.6, -6.4, 2.9), (-6, 0, .8), 16)
    s.view("from the high shelf", (6.8, 8.6, 4.8), (-6, -4, .3), 17)
    s.view("at the water", (-11.2, -8.6, 2.3), (-1.6, 1.6, .3), 16)
    return s


OUT = (-30, -30, -10.5), (30, 30, 8)
LOW = -5.2                                   # the river outside


def wood(x, y):
    """The forest floor over the cavern: a dell with the cleft in it, a stony hump with the hole, a river with a high bank."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = .35*np.sin(x*.21+1)*np.sin(y*.17)+.25*np.sin(x*.09+y*.13)
    z = z-4.4*(1-ease(np.hypot((x+15.5)/9.5, (y-3)/7.), .45, 1.))
    z = z+2.2*(1-ease(np.hypot((x-6)/11., (y-8)/9.5), .35, 1.))
    bank = -19.+2.2*np.sin(x*.12+.6)
    return z*(1-ease(bank+4-y, 0, 5))+(LOW-1.4+1.2*ease(np.abs(y-bank+7)/8, .3, 1.)-.2)*ease(bank+.6*np.sin(x*.7)-y, -.6, 1.0)


def around(x, y):
    return np.where((np.abs(x) < 29) & (np.abs(y) < 29), -11., wood(x, y)-.05)


def mouth():
    C = deep.JUNGLE
    H = Hollow(*OUT, C.rock(seed=41, out=1.1), h=.27)
    H.port((-28.4, 5.6, -4.0), (-1, 0), "walk").port((13.4, -9.6, -3.6), (0, 1), "walk")
    H.sky(wood)
    H.shaft((6, 8), (3.7, 4.6), -9., 4.5, seed=2, flare=.2)
    H.way([(-28.4, 5.6, -4.0), (-24.5, 4.8, -4.1), (-20.5, 3.6, -4.2), (-16, 3, -4.2)], ["walk", (3., 3.6), (3.6, 5.), (5, 6)])
    H.way([(13.4, -9.6, -3.6), (13.2, -13, -3.8), (12.6, -17, -4.2), (12., -21, -4.9)], ["walk", (3., 3.), (3.6, 3.4), (5, 5)])
    for i, (x, y, z, h) in enumerate(((-20.6, 7.8, -2.4, (2.2, 1.7, 2.4)), (-21.4, -.6, -2.6, (2.4, 1.8, 2.8)), (1.0, 11.2, 2.3, (1.7, 1.2, 1.2)), (10.6, 4.8, 2.0, (1.9, 1.4, 1.1)), (2.4, 3.6, 1.8, (1.3, 1., 1.)), (5., -19.4, -4.9, (1.6, 1.3, 1.)), (17.4, -19., -4.2, (2.1, 1.6, 1.5)))):
        H.block((x, y, z), h, i*1.1, .2, i)
    V = H.cut(27000)
    return H, V


def crown(m, Q, at, yaw, R):
    """Leaf in clusters on a sculpted tree's boughs, and roots let down from them. Q: the tree as `growth.made` gives it back."""
    c = cells()
    T = np.array([[math.cos(yaw), math.sin(yaw), 0], [-math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    P = Q.mean(1)
    top = Q[..., 2].max()
    P = P[(P[:, 2] > top*.68) & (np.hypot(P[:, 0], P[:, 1]) > top*.12)]
    P = P[[R.randrange(len(P)) for _ in range(330)]]@T+np.asarray(at, float)
    for i, e in enumerate(P):
        q = e+np.array([R.gauss(0, .5), R.gauss(0, .5), R.uniform(-.1, .8)])
        b, w = R.uniform(0, 6.28), R.uniform(1.1, 1.9)
        u, v = np.array([math.cos(b), math.sin(b), R.uniform(-.2, .2)]), np.array([-math.sin(b), math.cos(b), R.uniform(-.9, -.3)])
        g.card(m, LEAF, q-u*w/2-v*w/2, q+u*w/2-v*w/2, v*w, c[R.choice(("mat", "mat2", "ivy"))], R.uniform(.5, 1.), .12)
        if i % 9 == 0:
            g.root(m, [e, e+(R.uniform(-.2, .2), R.uniform(-.2, .2), -1.4), e+(R.uniform(-.3, .3), R.uniform(-.3, .3), -R.uniform(2., 4.))], .05, .03, R, 4, n=5)


def jungle_mouth():
    s = Space("JungleMouth", "The dell of roots", "A dell in the wet forest. A cleft between roots goes down under it, a hole falls through a stony hump, and light flickers in the river bank after dark.", "jungle", inside=False, kind="yard", people="nobody", hour="late afternoon")
    C, R = deep.JUNGLE, rand("jungle mouth")
    H, V = carved("mouth", mouth)
    s.shell("DellRock", V, *C.sheets, colour=np.clip(C.colour(V, wet=LOW+.1, low=.32), 0, 1.1)*np.array([.80, .84, .72])*(1-.72*(1-ease(V.V[:, :1], -24.5, -21.5))*(V.V[:, 2:] < .2)), cell=20., pick=mossed)
    m = mesh.Mesh()
    g.talus(m, V, R, 150, (.15, 1.), JUNGLE, (1., .98, .86))
    s.piece("DellStones", m, kind="rock" if m.count < 3900 else "building")
    m = mesh.Mesh()
    for i in range(13):                                             # over the cleft: an old tree's roots, poured down both sides of it
        t = i/12
        y = -1.8+10.4*t
        g.crawl(m, H, (-24.6+R.uniform(-1, 1), y, .6), (1, R.uniform(-.25, .25), -.35), R.uniform(8, 13), R.uniform(.12, .42), R, .75, .4, 2)
    for i in range(14):
        a = math.tau*i/14
        g.crawl(m, H, (6+8*math.cos(a), 8+8*math.sin(a), 3.), (-math.cos(a), -math.sin(a), 0), R.uniform(8, 13), R.uniform(.1, .28), R, .6, .4, 1)
    for x in (9.6, 11, 14, 15.6, 17.4, 6.4):
        g.crawl(m, H, (x, -14.6, .4), (R.uniform(-.3, .3), -1, -.3), 8., R.uniform(.1, .24), R, .7, .4, 1)
    s.piece("DellRoots", m, kind="building")
    m = mesh.Mesh()
    crown(m, g.made(m, "fig", (-22.3, 3.95, -4.55), math.pi/2-.08, 10.6, 1.12, deep=.8, solid=False, tile=(BARK, 1.0), col=1.1), (-22.3, 3.95, -4.55), math.pi/2-.08, rand("old fig"))
    s.piece("OldFig", m, kind="building", big=True)
    m = mesh.Mesh()
    for a, b, r_ in (((-15.6, -1.2, 0), (-12.0, .8, 0), .34), ((-11.4, 7.6, 0), (-14.8, 9.0, 0), .28), ((-7.6, 1.6, 0), (-6.6, 5.0, 0), .24), ((9.6, -11.2, 0), (6.2, -12.4, 0), .3)):
        q = [(x, y, (H.drop((x, y, 6.)) or 0)+r_*.55) for x, y, _ in (a, b)]
        g.log(m, *q, r_, R, H)
    s.piece("DellLogs", m, kind="building")
    m = mesh.Mesh()                                                    # leaf that has come down, and the twigs in it
    F = [(x, y, H.drop((x, y, -1.5))) for x, y in ((R.uniform(-21.5, -8.5), R.uniform(-1.8, 8.2)) for _ in range(230))]
    F = [q for q in F if q[2] is not None and q[2] < -3.4]
    g.litter(m, F[:150], R)
    for x, y, z in F[150:200]:
        b, L = R.uniform(0, 6.28), R.uniform(.25, .9)
        g.tube(m, BARK, [(x-L*math.cos(b), y-L*math.sin(b), z+.01), (x, y, z+R.uniform(.02, .07)), (x+L*math.cos(b+.3), y+L*math.sin(b+.3), z+.015)], [.022, .018, .006], 4, col=R.uniform(.6, 1.))
    for y0, k in ((1.2, 1), (6.4, -1), (.4, 1), (7.4, -1)):            # the thick roots, that come over the lip and down both sides of the way
        g.root(m, [(-24.0, y0+k*1.2, .9), (-21.6, y0+k*.6, -.1), (-20.3, y0+k*.15, -1.7), (-19.5, y0-k*.1, -3.3), (-18.3, y0-k*.7, -4.35), (-16.9, y0-k*1.3, -4.5)], .34, .10, R, 8, n=14)
    s.piece("DellLitter", m, kind="building")
    m = mesh.Mesh()
    for i in range(34):
        a = R.uniform(0, 6.28)
        p = H.snap((6+4.3*math.cos(a), 8+4.3*math.sin(a), R.uniform(-1, 2.4)), .05)
        g.creeper(m, p, R, R.choice(("curtain", "ivy", "trails")), R.uniform(.8, 1.4), R.uniform(1.2, 3.2), H.out_(p)*(1, 1, 0))
    for i in range(60):                                              # the walls of the dell drip and are green
        a = R.uniform(-1.9, 1.9) if i % 2 else R.uniform(1.6, 4.7)
        p = H.snap((-15.5+8.4*math.cos(a), 3+6.4*math.sin(a), R.uniform(-2.8, -.2)), .05)
        o = H.out_(p)*(1, 1, 0)
        if np.linalg.norm(o) > .4 and not (p[0] < -21 and 2.6 < p[1] < 7.6):
            g.creeper(m, p, R, R.choice(("curtain", "ivy", "trails", "beard", "beard")), R.uniform(.7, 1.5), R.uniform(.8, 2.4), o/np.linalg.norm(o))
    for i in range(16):
        p = H.snap((-20.6+R.uniform(-1.5, 1.5), R.uniform(.4, 7), R.uniform(-.6, .8)), .05)
        g.creeper(m, p, R, R.choice(("curtain", "ivy", "beard")), R.uniform(.7, 1.3), R.uniform(.8, 2.2), (1, 0, 0))
    for i in range(18):
        p = H.snap((R.uniform(5, 20), -17.4, R.uniform(-2, -.6)), .05)
        g.creeper(m, p, R, R.choice(("curtain", "ivy", "trails")), R.uniform(.8, 1.4), R.uniform(1., 2.6), (0, -1, 0))
    s.piece("DellGreen", m, kind="building")
    s.piece("DarkMouth", dark("walk"), at=(-28.3, 5.6, -4.0), yaw=math.pi/2, door=True, what="down into the wood under the ground")
    s.piece("DarkBank", dark("walk"), at=(13.4, -9.7, -3.6), yaw=0., door=True, what="in to the storm pool")
    s.water.append(dict(id="river", level=LOW, outline=[(-30, -30), (30, -30), (30, -14), (-30, -14)], what="the brown river, slow, over a man's head in the middle", tint=(.16, .20, .10, 1), colour=[.050, .046, .026]))
    m = mesh.Mesh()                                                    # the first of what glows below, just inside the cleft
    spots_ = []
    for x, y in ((-26.2, 3.9), (-27.2, 6.7), (-25.2, 6.6)):
        g.caps(m, H, (x, y, H.drop((x, y, -3.)) or -4.), R, 5, (.12, .42), .5)
        spots_.append((x, y, H.drop((x, y, -3.)) or -4.))
    s.piece("CleftCaps", m, kind="rock")
    n_ = mesh.Mesh()
    g.glowbud(n_, rand("buds"))
    s.store("GlowBuds", n_, kind="plant")
    for q in spots_:
        g.buds(s, H, q, R, 7, .8)
    s.light("cleft", (-26.4, 5.4, -3.4), 2.6, (.22, .62, .66), .10, fixture="glowing caps inside the cleft")
    s.light("flicker", (12.8, -14.2, -2.6), 6., (.45, .66, 1.), 1.6, fixture="light that flickers out of the hole in the bank, after dark")
    totem(s, H)
    for x, y, h in ((-9, 12, 11), (-20, 13.5, 12), (18, 14, 12.5), (22, 2, 11), (-4, -9, 10), (-22, -10, 12), (0, 20, 12), (24, 20, 11), (-27, 22, 12), (12, 22, 10), (-27, 13, 12), (-28, -3, 12), (-14, 15, 11), (-12, -8, 11), (-18, 20, 12), (-33, 6, 12), (-32, 14, 12), (-34, -6, 12), (-30, 28, 12), (-6, 22, 12), (-38, 2, 12), (-16, -13, 11), (6, 17, 11)):
        s.plant("tree", (x, y, float(wood(x, y))-.1), h, h*.6)
    for i in range(330):
        x, y = R.uniform(-26, 27), R.uniform(-13, 26)
        if np.sin(x*.55+1)*np.sin(y*.5+.6) < -.1 and not np.hypot(x+15.5, y-3) < 8:                    # they stand in drifts, with ground between
            continue
        z = H.drop((x, y, 6.))
        if z is None or np.hypot(x-6, y-8) < 5.4 or z < -5.0 or (x < -13 and 2.4 < y < 6.6):
            continue
        k, h = R.choice((("fern", R.uniform(.7, 1.3)), ("leafy", R.uniform(.8, 1.9)), ("fern", 1.), ("palm", R.uniform(1.2, 2.4)), ("shrub", R.uniform(.8, 1.5))))
        s.plant(k, (x, y, z-.03), h)
    s.ground = (-90, -90, 90, 90, around, LOAM)
    s.door("jungle/mouth", "DarkMouth", (-28.3, 5.6, -4.0), -math.pi/2, (-25.6, 5.1, H.drop((-25.6, 5.1, -3.)), -math.pi/2), "jungle/west", "down into the wood under the ground", clear=(2.6, 2.9))
    s.door("jungle/bank", "DarkBank", (13.4, -9.7, -3.6), math.pi, (13.3, -12.2, -3.7, math.pi), "storm/east", "in to the storm pool", clear=(2.6, 2.9))
    s.extra.update(sun=(32, 245), haze=0.)
    s.view("the cleft", (-10.4, 3.4, -2.2), (-24, 5.0, -1.4), 17)
    s.view("the hole in the hump", (-3.4, .4, 3.4), (6.6, 8.6, 1.), 20)
    s.view("the river bank", (5.4, -27., -3.6), (13.4, -14, -2.9), 20)
    s.view("the dell from the trees", (3., -9., 3.6), (-12, 6, -1.), 20)
    return s


def totem(s, H):
    """The hunters' post over the hole in the bank: a black rune totem split from top to foot, and what is left of its stockade."""
    from stock import CHARRED
    from lite import craft
    R, m = rand("totem"), mesh.Mesh()
    for k, lean in ((-1, -.16), (1, .13)):
        P = np.array([(16.2+k*(.16+lean*k*q*.9), -13.4, z) for q, z in ((0, -1.4), (.3, .2), (.6, 1.8), (.85, 3.2), (1., 4.4))])
        for a, b in zip(P[:-1], P[1:]):
            craft.member(m, a, b+(b-a)*.02, .30, .52, CHARRED, f"beam{R.randrange(3)}", seed=R.randrange(99), up=(1, 0, 0))
        for i, z in enumerate((.5, 1.7, 2.9)):                     # brows and jaws cut out of each half
            c = P[0]+(P[-1]-P[0])*((z+1.4)/5.8)
            craft.member(m, c+(k*.02, -.34, .0), c+(k*.30, -.24, .10), .16, .22, CHARRED, "beam1", seed=i)
    for i in range(17):
        a = 2.6+4.2*i/16
        x, y = 13.2+5.2*math.cos(a), -13.6-3.6*math.sin(a)*(.6 if math.sin(a) > 0 else 1.)
        if R.random() < .3 or abs(x-12.8) < 1.7 and y < -13:
            continue
        z = H.drop((x, y, 4.))
        if z is None or z < LOW+.1:
            continue
        h = R.uniform(.5, 2.1)
        g.tube(m, CHARRED.mat, [(x, y, z-.5), (x+R.uniform(-.12, .12), y+R.uniform(-.12, .12), z+h*.6), (x+R.uniform(-.25, .25), y+R.uniform(-.25, .25), z+h)], [.11, .10, .02], 6, col=R.uniform(.8, 1.2))
    s.piece("SplitTotem", m, kind="building")
