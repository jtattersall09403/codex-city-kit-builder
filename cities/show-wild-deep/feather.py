"""The Sarpa's rock: a white cliff pierced like a flute where hackwings nest, a pillar standing off it with their houses woven on its top, a pair of great wings sewn from their dead, and the shaft inside the cliff."""
import math

import numpy as np

import deep
import growth as g
import peoples as p
from base import Space, carved, pads, trod
from jungle import dark
from stock import BLEACHED, DRIFT, HIDE, LIME, LOAM, REED, SHINGLE, STRAW, ease, mesh, rand
from lite import craft, works
from lite.hollow import Hollow, noise

HEAD = 17.
STACK = (-11.5, -11.)
TOP = 14.2


def front(x):
    x = np.asarray(x, float)
    return 5.+1.6*np.sin(x*.16+.6)+.6*np.sin(x*.47)-3.*ease(np.abs(x-2), 17, 27)


def brow(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return HEAD+.5*np.sin(x*.21)+.35*np.sin(y*.33+x*.1)+.9*ease(y, 12, 24)-(HEAD-1.)*ease(np.abs(x+.9*np.sin(y*.25)), 19.5, 31.)


def foot(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return .4*np.sin(x*.17+1)*np.sin(y*.21)+1.7*ease(1-(front(x)-y)/6., 0, 1)+1.5*np.exp(-(((x-STACK[0])/6.5)**2+((y-STACK[1])/6.)**2)**1.4)


def around(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return np.where((np.abs(x) < 28) & (y > -24) & (y < 24), -6., np.where(y > front(np.clip(x, -28, 28))+1, np.maximum(brow(x, np.minimum(y, 24.))-.2-.16*np.clip(y-23, 0, 100), .3), foot(np.clip(x, -40, 40), np.maximum(y, -60))-.06))


HOLES = [(-12., 6.4, 1.3), (-8.2, 10.6, 1.5), (-4.4, 5.6, 1.1), (-3.2, 12.8, 1.2), (.8, 9., 1.6), (5.4, 12.6, 1.4), (6.8, 7.2, 1.2), (10.2, 10.4, 1.5), (13.2, 6., 1.1), (14.8, 13., 1.2), (-14.6, 12.4, 1.2), (18., 9.2, 1.2), (3., 5.0, .9), (-9.8, 14.2, .9), (9.4, 14.6, .9), (-.8, 14.6, .8), (11.6, 4., .8), (-6.6, 8., .8)]


def white_cliff():
    H = Hollow((-29.5, -25, -3.2), (29.5, 25, 21.4), deep.LIME.rock(seed=101, out=1.25), h=.31).level((-2, 13.2, 1.6), (3.6, 16.4, 1.), (.6, 15.4, 1.5), (-6.6, 14.8, 1.4))
    H.port((3.2, 14.4, 1.7), (0, 1), "walk").port((15.2, 21.6, 14.9), (0, 1), "walk")
    H.cliff(front, brow, foot, lean=.045)
    def column(q):
        z = q[..., 2]
        k = np.clip(z/TOP, 0, 1)
        r = 3.9+1.0*(1-k)**2+1.0*ease(k, .72, 1.)+.4*np.sin(z*.9)
        a = np.arctan2(q[..., 1]-STACK[1], q[..., 0]-STACK[0])
        own = H.own[H._box((STACK[0]-9, STACK[1]-9, -1.), (STACK[0]+9, STACK[1]+9, TOP+1.))]
        return np.maximum(np.hypot(q[..., 0]-STACK[0]-.05*z, q[..., 1]-STACK[1])-r*(1+.07*np.sin(3*a+z*.2))+1.1*(own-.4), z-TOP-.12*np.sin(3*a))
    H.stone((STACK[0]-9, STACK[1]-9, -1.), (STACK[0]+9, STACK[1]+9, TOP+1.), column)
    b = H._box((STACK[0]-9, STACK[1]-9, TOP-1.), (STACK[0]+9, STACK[1]+9, TOP+4.))
    H.up[b] = np.minimum(H.up[b], np.abs(H.P[b][..., 2]-TOP))
    for i, (x, z, r) in enumerate(HOLES):
        y = float(front(x))+.045*z
        H.way([(x, y-1.5, z-r*.9), (x+.2, y+1.4, z-r*.9+.1), (x+.6*math.sin(i), y+3.0, z-r*.8+.2)], [(r*2.3, r*2.2), (r*2., r*2.), (r*1.1, r*1.2)], rough=.5, square=2.)
    H.way([(3.2, 14.4, 1.7), (3.1, 11, 1.8), (2.6, 8., 1.7), (2., 4.2, 1.5)], ["walk", (2.6, 3.4), (2.6, 4.6), (4., 6.)])
    H.way([(15.2, 21.6, 14.9), (15.1, 18.8, 14.9), (14.4, 15.8, 15.7), (13., 12.6, HEAD)], ["walk", (3., 3.2), (3.4, 4.), (4.4, 5.)])
    for i, (x, y, z, h) in enumerate(((-3.4, -1.6, .8, (1.7, 1.3, 1.1)), (8.6, -.8, 1., (2.2, 1.6, 1.4)), (-17, -3, .8, (1.8, 1.5, 1.3)), (-6.4, -15.6, .5, (1.5, 1.2, 1.0)), (16.6, -5.6, .5, (1.4, 1.1, .9)))):
        H.block((x, y, z), h, i*1.7, .2, i)
    pads(H, "FeatherRock")
    return H, H.cut(36000)


# ---- spaces
def feather_rock():
    s = Space("FeatherRock", "The rock of wings", "A band of the Sarpa, the winged people, nest on a pillar of white rock. Their houses are woven like nests and have no door at the ground. The great wings are sewn from the wings of their dead.", "feather", inside=False, kind="yard", people="sarpa", hour="evening")
    C, R = deep.LIME, rand("feather rock")
    H, V = carved("whitecliff", white_cliff)
    v = V.V
    c = C.colour(V, low=.38)*np.array([1.36, 1.22, 1.0])
    drip = ease(noise(v[None]*(1, 1, .12), 9, 1.3, 2)[0], .15, .8)*(V.N[:, 2] < .4)*ease(v[:, 2], 4, 12)
    c = c*(1+drip[:, None]*np.array([.55, .55, .58]))                 # what the birds leave
    path = lambda q: np.abs(q[:, 0]-3.4-.10*(q[:, 1]+4)-.4*np.sin(q[:, 1]*.6)) < 1.15+.25*np.sin(q[:, 1]*2.1)
    s.shell("WhiteCliff", V, C.face, LOAM, C.drip, colour=c, cell=20., reach=.5, pick=lambda q, n, up: np.where(path(q) & (n[:, 2] > .6) & (q[:, 1] < 4) & (q[:, 2] < 3), SHINGLE, ""))
    m = mesh.Mesh()
    g.talus(m, V, R, 130, (.15, .9), LIME, (1.15, 1.08, .95), lambda q: q[:, 2] < 4)
    s.piece("CliffStones", m, kind="building")
    m = mesh.Mesh()                                                    # what climbs: creepers from the brow and up from the foot, never over a hole
    for i in range(290):
        x, z = R.uniform(-24, 24), R.choice((R.uniform(1., 5.), R.uniform(12., 17.5), R.uniform(1., 7.)))
        if any(np.hypot(x-a, z-b) < c*1.5 for a, b, c in HOLES) or abs(x-3) < 2.6 and z < 7:
            continue
        q = H.hit((x, -4., z), (0, 1, 0), 20.)
        if q is None:
            continue
        o = H.out_(q)*(1, 1, 0)
        g.creeper(m, q+(0, 0, .3), R, R.choice(("curtain", "ivy", "trails", "ivy")), R.uniform(.7, 1.6), R.uniform(.9, 3.0), o/max(np.linalg.norm(o), .3))
    for i in range(30):
        a = R.uniform(0, 6.28)
        q = H.snap((STACK[0]+5.2*math.cos(a), STACK[1]+5.2*math.sin(a), R.choice((R.uniform(.6, 3.5), R.uniform(12, 13.8)))), .03)
        o = H.out_(q)*(1, 1, 0)
        g.creeper(m, q, R, R.choice(("ivy", "trails", "curtain")), R.uniform(.6, 1.2), R.uniform(.8, 2.2), o/max(np.linalg.norm(o), .3))
    s.piece("WhiteCliffGreen", m, kind="building")
    # nests in the holes and on the sills
    s.store("NestWide", nest(1.75, "nest wide", 170, .42), kind="furniture")
    s.store("NestSmall", nest(1.1, "nest small", 120, .45, 6), kind="furniture")
    for i, (x, z, r) in enumerate(HOLES):
        if r < .85:
            continue
        y0, sill = float(front(x))+.045*z+.15, None
        for o in np.arange(0., 1.8, .15):                              # out along the hole's floor to its lip, and no further
            q = H.drop((x, y0-o, z+.2), 3.)
            if q is None or sill is not None and q < sill[1]-.35:
                break
            sill = (y0-o, q)
        if sill is not None:
            s.use("NestWide" if r > 1.15 else "NestSmall", (x, sill[0]+.45, sill[1]-.12), i*1.9, 1., what="a hackwing's nest")
    m = mesh.Mesh()
    for i, (x, z, r) in enumerate(HOLES):                              # what was stolen hangs out of them
        if i % 2:
            continue
        y = float(front(x))+.045*z-.75
        w = R.uniform(.4, .8)
        q = H.snap((x+.3, y+.5, z-r), .05)
        p.hidedrop(m, q+(-w/2, -.15, 0), q+(w/2, -.15, .02), R.uniform(.7, 1.6), -1, R, (np.array([1.2, .45, .32]), np.array([.5, .62, .75]), np.array([1.2, 1.1, .85]))[i % 3], 2)
    s.piece("StolenCloth", m, kind="furniture")
    n_ = mesh.Mesh()
    g.fallen(n_, rand("fallen"))
    s.store("FallenFeathers", n_, kind="plant")
    for _ in range(40):
        x, y = R.uniform(-14, 16), R.uniform(-9, 3)
        z = H.drop((x, y, 5.))
        if z is not None and z < 3 and y < front(x)-.6 and np.hypot(x-STACK[0], y-STACK[1]) > 5.4:
            s.use("FallenFeathers", (x, y, z+.01), x*3, R.uniform(.8, 1.2))
    # the pillar's top
    X, Y = STACK[0]+.7, STACK[1]
    s.piece("RoostGreat", roost_out(4.2, 1.42), kind="building", at=(X-.2, Y+.3, TOP+.12))
    s.piece("RoostBrow", roost_out(3.3, 1.12), kind="building", at=(-15.6, 11.8, H.drop((-15.6, 11.8, 21.))+.1), yaw=1.)
    s.store("WingRight", p.wing(12.5, "wing right", 1), kind="building")
    s.store("WingLeft", p.wing(12.5, "wing left", -1), kind="building")
    s.use("WingRight", (X+1.5, Y-2.6, TOP-.2), -.30)
    s.use("WingLeft", (X-2.3, Y-2.4, TOP-.2), .34)
    m = mesh.Mesh()                                                    # the frame the wings stand on, wedged in the rock
    for k in (-1, 1):
        for a, b in (((X+k*1.0-.4, Y-3.6, TOP-1.4), (X+k*2.6-.4, Y-2.5, TOP+5.4)), ((X+k*2.6-.4, Y-1.2, TOP-.3), (X+k*2.4-.4, Y-2.5, TOP+5.2))):
            works.pole(m, a, b, .14, BLEACHED, sides=8, seed=k+3)
            p.solid_bar(m, a, b, .22)
    works.pole(m, (X-3.6, Y-2.5, TOP+4.9), (X+2.8, Y-2.5, TOP+4.9), .11, BLEACHED, sides=8, seed=6)
    s.piece("WingFrame", m, kind="building")
    s.store("FeatherPole", p.featherpole(3.8), kind="furniture")
    for x, y, a in ((-7.4, 9.6, .3), (-5.6, 10.2, -.5), (11.2, 11.4, .8), (1.2, -3.8, .2), (4.8, -3.4, -.3), (-20.6, 11.2, 1.2)):
        s.use("FeatherPole", (x, y, H.drop((x, y, 21. if y > 5 else 5.))), a)
    s.store("Perch", p.perch(3.2, 1.3), kind="furniture")
    for x, y, a in ((-2.2, 11.8, .2), (4.6, 10.6, -.3), (-11.2, 13.6, 1.2)):
        s.use("Perch", (x, y, H.drop((x, y, 21.))), a)
    b = np.array([-9.4, 7.6, 0.])
    b[2] = H.drop((b[0], b[1], 21.))+.05
    s.piece("FeatherBridge", p.ropebridge((X-.2+.5, Y+4.4, TOP+.12), b, 1.1, 1.3, "feather bridge"), kind="building")
    m = p.hangladder((X+4.55, Y+.6, TOP+.15), (X+4.75, Y+.7, TOP-5.6), "rock ladder")
    s.piece("RopeLadder", m, kind="furniture")
    # the camp on the head: a hide fly, a fire
    m = mesh.Mesh()
    zc = H.drop((2., 15.2, 21.))
    P = [(-1.0, 12.9, 2.0), (5.2, 12.7, 2.1), (5.4, 17.3, 3.1), (-1.2, 17.5, 3.0)]
    for x, y, h in P:
        works.pole(m, (x, y, zc-.5), (x*1.0+.05, y, zc+h+.2), .07, BLEACHED, sides=6, seed=int(x)+4)
    n = 9
    G = np.array([[(np.array(P[0])*(1-u)*(1-w)+np.array(P[1])*u*(1-w)+np.array(P[2])*u*w+np.array(P[3])*(1-u)*w)+(0, 0, zc-.45*math.sin(math.pi*u)*math.sin(math.pi*w)) for u in np.linspace(0, 1, n)] for w in np.linspace(0, 1, 6)])
    for sg in (1, -1):
        m.grid(HIDE, G+(0, 0, .012*sg), np.array([[(u*2.7, w*1.8) for u in np.linspace(0, 1, n)] for w in np.linspace(0, 1, 6)]), .95 if sg > 0 else .7, True, flip=sg < 0)
    for i in range(14):
        q = G[0, 0]+(G[0, -1]-G[0, 0])*(i+.5)/14+(0, 0, -.35*math.sin(math.pi*(i+.5)/14)*0)
        g.feather(m, q, q+(R.uniform(-.05, .05), R.uniform(-.1, .05), -R.uniform(.35, .7)), .14, R.choice((0, 1, 2, 3, 6)))
    s.piece("HideFly", m, kind="building")
    s.fire("head-fire", "hearth", (-3.4, 14.8, H.drop((-3.4, 14.8, 21.))+.05), 1.2, fixture="held: a ring of stones")
    s.fire("rock-fire", "brazier", (X+2.9, Y+2.0, TOP+.45), .6, fixture="held: a fire bowl")
    m = mesh.Mesh()                                                    # a landing by the hole, for those who can no longer fly: a pegged pole, a few sticks to stand on
    lx, ly, lz = X-.2, Y+2.6, TOP+3.06
    for u in (-.62, .62):
        works.pole(m, (lx+u*1.3, ly+.75, TOP-.4), (lx+u, ly+.45, lz-.05), .09, BLEACHED, sides=7, seed=3)
        works.pole(m, (lx+u*.8, ly-.95, lz-.10), (lx+u, ly+.75, lz-.10), .07, BLEACHED, sides=6, seed=4)
        craft.bind(m, (lx+u, ly+.45, lz-.12), (0, 0, 1), .085, 4, REED, sides=7)
    for i in range(9):
        y0 = ly-.75+i*.17
        works.pole(m, (lx-.85, y0, lz-.035), (lx+.85, y0+.02, lz-.035), .055, BLEACHED, sides=6, seed=i)
    m.solid((lx, ly-.05, lz-.06), (1.6, 1.6, .12))
    p.ladderpole(m, (lx+.05, ly+1.65, TOP-.1), (lx, ly+.86, lz+.7), R)
    s.piece("RoostLanding", m, kind="building")
    s.piece("RoostHatchOut", hatch(), kind="furniture", at=(X-.2, Y+.3, TOP+.12+3.55), door=True, what="down into the roost")
    s.door("feather/roost", "RoostHatchOut", (X-.2, Y+.3, TOP+3.67), 0., (X-.2, Y+2.6, TOP+3.06, 0.), "roost/in", "down into the roost", kind="trap", clear=(1.2, 1.2))
    s.piece("DarkCleft", dark("walk"), at=(3.2, 14.3, 1.7), yaw=0., door=True, what="the cleft at the cliff's foot")
    s.piece("DarkHead", dark("walk"), at=(15.2, 21.5, 14.9), yaw=0., door=True, what="the hole in the cliff's head")
    s.door("feather/cleft", "DarkCleft", (3.2, 14.3, 1.7), 0., (3.1, 11.8, 1.8, math.pi), "shaft/foot", "into the cliff", clear=(2.6, 2.9))
    s.door("feather/head", "DarkHead", (15.2, 21.5, 14.9), 0., (15.1, 19.4, 14.9, math.pi), "shaft/head", "down the shaft", clear=(2.6, 2.9))
    for x, y, h, k in ((-24, -14, 11, "tree"), (20, -17, 12, "tree"), (24, -8, 10, "tree"), (-26, -4, 9, "tree"), (-20, -22, 11, "tree"), (12, -23, 9, "tree"), (-20, 20, 7, "tree"), (24, 20, 8, "tree"), (15.5, -33, 12.5, "tree"), (-9., -34, 11, "tree"), (-30, -27, 12, "tree"), (30, -26, 12, "tree"), (-33, 2, 11, "tree"), (32, -2, 12, "tree"), (-31, 12, 12, "tree"), (-8, 30, 9, "tree"), (6, 34, 10, "tree"), (18, 30, 10, "tree"), (-16, 31, 10, "tree"), (27, 10, 11, "tree"), (-36, -14, 12, "tree"), (38, -16, 12, "tree")):
        s.plant(k, (x, y, ((H.drop((x, y, 21.)) if abs(x) < 28 and abs(y) < 24 else None) or float(around(x, y)))-.1), h, h*.7)
    for i in range(420):
        x, y = R.uniform(-28, 28), R.uniform(-24, 23)
        if np.sin(x*.5+1)*np.sin(y*.55) < (-.5 if y > -7 or abs(x) > 14 else .0) or abs(x-3) < 3 and y > -6 and y < 12:
            continue
        z = H.drop((x, y, 21.))
        if z is None or 3. < z < 15.5 or np.hypot(x-STACK[0], y-STACK[1]) < 6 or z > 15 and (y < front(x)+2.5 or -7 < x < 8):
            continue
        s.plant(*((R.choice(("fern", "leafy", "shrub", "fern", "palm")), (x, y, z-.03), R.uniform(.8, 1.9))))
    for i in range(150):                                               # both sides of the path are thick with green
        x, y = R.uniform(-14, 20), R.uniform(-28, -11)
        q = abs(x-3.4-.10*(y+4))
        if q < 1.6 or np.hypot(x-STACK[0], y-STACK[1]) < 6 or R.random() < (q-3)/14:
            continue
        z = (H.drop((x, y, 21.)) if y > -23.5 else None) or float(around(x, y))
        if z < 3:
            s.plant(R.choice(("fern", "fern", "leafy", "palm")), (x, y, z-.03), R.uniform(.7, 1.6))
    m = mesh.Mesh()                                                    # dry sedge along the path and in the open
    T = [(x, y) for x, y in ((R.uniform(-28, 28), R.uniform(-24, 4)) for _ in range(900)) if abs(x-3.4-.10*(y+4)) > 1.5 and np.hypot(x-STACK[0], y-STACK[1]) > 6.2 and y < front(x)-1.5 and np.sin(x*.8)*np.sin(y*.7+1) > -.35]
    g.grass(m, [(x, y, H.drop((x, y, 5.)) or 0.) for x, y in T[:300]], R, (.35, .95), (.62, .72, .34), 12)
    s.piece("CliffSedge", m, kind="building")
    s.ground = (-100, -100, 100, 100, around, LOAM)
    s.extra.update(sun=(17, 218), exposure=-.05)
    s.view("from the path", (4.8, -31., 2.2), (-2.4, 0, 9.2), 16)
    s.view("the pillar from the cliff's head", (-4., 9.4, HEAD+2.0), (-11., -11., TOP+2.4), 18)
    s.view("the pierced cliff", (13., -14., 2.), (1.5, 5, 7.5), 20)
    s.view("the camp on the head", (8.6, 10.8, HEAD+2.2), (-4, 14.6, HEAD+1.2), 20)
    return s


def roost_out(h, wide):
    """A Sarpa's house from outside: a nest as big as a hut, hides drawn over its upper half to the hole at the top. h: to where its poles would meet."""
    m = mesh.Mesh()
    g.made(m, "hut", (0, 0, -.12), 0., h, wide, solid=False, below=.86)
    r = 1.95/3.56*h*wide
    m.hull([(r*k*math.cos(a), r*k*math.sin(a), z*h) for a in np.linspace(0, math.tau, 13)[:-1] for k, z in ((.86, 0), (.92, .34), (.80, .5), (.12, .80))])
    return m


def nest(r, seed="", n=0, deep_=.34, f=9):
    """A hackwing's nest, r metres from its middle to its rim."""
    m = mesh.Mesh()
    g.made(m, "twigs", tall=r*.95, wide=1.05)
    return m


def hatch():
    """The hole at the top of a roost: a ring with a flap of hide laid back from it."""
    m, R = mesh.Mesh(), rand("hatch")
    A = np.linspace(0, math.tau, 15)
    m.poly(HIDE, [(.58*math.cos(a), .58*math.sin(a), .02) for a in A[:-1]], None, .06)
    g.tube(m, DRIFT, [(.62*math.cos(a), .62*math.sin(a), .05) for a in A], .05, 6)
    p.hidedrop(m, (-.5, .55, .1), (.5, .55, .1), .9, 1, R, 1., 2)
    return m


TURN = np.linspace(-1.12, .56+2*math.tau, 70)                         # the ledge: it starts beside the way in, climbs to the first nest, and ends where the way out begins
TURN = TURN, np.linspace(6.0, 5.7, 70), np.interp(TURN, (-1.12, 2.0, .56+2*math.tau), (.14, 4.05, 14.4))


def shaft():
    H = Hollow((-12.4, -12.6, -4.2), (14.4, 14., 21.5), deep.LIME.rock(seed=111, out=.95, whole=.7), h=.2)
    A = TURN[0]
    trod(H, [(-1.6, -12), (-1.6, -9), (-1.4, -5.8), (0., -5.), (2.4, -5.4)], [(5.85*math.cos(a), 5.85*math.sin(a)) for a in A], [(5.6*math.cos(A[-1]), 5.6*math.sin(A[-1])), (4.6, 3.), (7., 4.6), (9.2, 8.), (9.6, 13)], r=1.2)
    H.port((-1.6, -11.4, 0.), (0, -1), "walk").port((9.6, 12.4, 14.4), (.0, 1), "walk")
    bed = lambda x, y: .15-2.6*(1-ease(np.hypot((np.asarray(x)-.6)/3.8, (np.asarray(y)-.8)/3.4), .5, 1.))
    H.room((0, 0, 0), (7.6, 7.2), 7., bed=bed, seed=1, shape=((0, 1.), (.5, 1.), (.8, .94), (1., .86)))
    H.shaft((0, 0), (6.9, 6.1), 4.2, 21.5, seed=2, flare=.05)
    H.way([(-1.6, -11.4, 0.), (-1.6, -9., .05), (-1.4, -5.8, .15)], ["walk", (2.8, 3.2), (4, 4)])
    rooms = [(a, float(np.interp(b, TURN[0], TURN[2])), r) for a, b, r in ((2.0, 2.0, 1.5), (5.0, 5.0, 1.4), (.6, .6+math.tau, 1.7), (3.6, 3.6+math.tau, 1.4))]
    for i, (a, z, r) in enumerate(rooms):
        c, s_ = math.cos(a), math.sin(a)
        H.way([(5.4*c, 5.4*s_, z), (7.0*c, 7.0*s_, z), (8.7*c, 8.7*s_, z+.05)], [(2.6, 2.2), (2.4, 2.0), (r*2., r*1.35)], square=2.2)
    H.shelf([(r*math.cos(a), r*math.sin(a), z) for a, r, z in zip(*TURN)], 2.0, thick=1.0, under=.4)
    H.way([(4.6, 3., 14.4), (7., 4.6, 14.4), (9.2, 8., 14.4), (9.6, 12.4, 14.4)], [(3.4, 3.4), (3., 3.2), (2.8, 3.), "walk"])
    pads(H, "NestShaft")
    return H, H.cut(25000)


def nest_shaft():
    s = Space("NestShaft", "The flute in the rock", "An old river's shaft from the foot of the cliff to its head. A ledge climbs round it nearly three times, past low rooms where hackwings nest among what they have stolen.", "feather", kind="lair", people="hackwings")
    C, R = deep.LIME, rand("nest shaft")
    H, V = carved("shaft", shaft)
    c = C.colour(V, wet=-.25, low=.34)
    c = c*(1+ease(V.V[:, 2], 6, 19)[:, None]*np.array([.12, .12, .10]))
    streak = ease(noise(V.V[None]*(1, 1, .10), 9, .9, 2)[0], .35, .95)*(V.N[:, 2] < .5)*ease(V.V[:, 2], 2, 6)
    c = np.clip(c*(1-.35*ease(noise(V.V[None]*(1, 1, .08), 14, 1.3, 2)[0], .5, 1.1)[:, None]*(V.N[:, 2:] < .4)), 0, 1)
    c = np.clip(c+streak[:, None]*.40, 0, 1)                          # what the birds leave, and black where water has run
    s.shell("ShaftRock", V, C.face, C.floor, C.drip, colour=c, cell=None, pick=lambda q, n, up: np.where((n[:, 2] > .55) & (q[:, 2] > 9.5+3*np.sin(q[:, 0]*.8)) & (up < 4), LOAM, ""))
    m = mesh.Mesh()
    g.talus(m, V, R, 120, (.1, 1.5), LIME, (1.1, 1.04, .92), lambda q: (q[:, 2] < .6) & (np.abs(q[:, 0]+1.5+.3*(q[:, 1]+9)) > 1.5))
    g.talus(m, V, R, 80, (.06, .28), LIME, (1.1, 1.04, .92), lambda q: q[:, 2] >= .6)
    s.piece("ShaftStones", m, kind="room")
    s.store("NestWide", nest(1.75, "nest wide", 170, .42), kind="furniture")
    s.store("NestSmall", nest(1.1, "nest small", 120, .45, 6), kind="furniture")
    spots = [(2.0, 4.0, 7.7, "NestWide"), (5.0, 6.8, 7.7, "NestSmall"), (.6, 8.5, 7.7, "NestWide"), (3.6, 11.2, 7.6, "NestSmall")]
    for a, z, q, k in spots:
        x, y = q*math.cos(a), q*math.sin(a)
        f = H.drop((x, y, z+1.0))
        s.use(k, (x, y, f-.04), a, what="a hackwing's nest")
    m = mesh.Mesh()
    for i in range(210):
        a = R.uniform(0, 6.28)
        q = H.snap((6.1*math.cos(a), 6.1*math.sin(a), 20.4-13.*R.random()**2.2), .05)
        g.creeper(m, q, R, R.choice(("curtain", "trails", "trails", "beard")), R.uniform(.6, 1.3), R.uniform(1.4, 4.2), H.out_(q)*(1, 1, 0))
    s.piece("ShaftGreen", m, kind="room")
    m = mesh.Mesh()
    for i in range(16):
        a = R.uniform(0, 6.28)
        g.crawl(m, H, (6.1*math.cos(a), 6.1*math.sin(a), 19.), (0, 0, -1), R.uniform(4, 9), R.uniform(.05, .13), R, .7, .5, 1)
    n_ = mesh.Mesh()
    g.fallen(n_, rand("fallen"))
    s.store("FallenFeathers", n_, kind="plant")
    for _ in range(26):
        a, q, z = R.uniform(0, 6.28), R.uniform(5.2, 6.4), R.uniform(1, 14)
        f_ = H.drop((q*math.cos(a), q*math.sin(a), z), 3.)
        if f_ is not None and f_ > .2:
            s.use("FallenFeathers", (q*math.cos(a), q*math.sin(a), f_+.01), a*3, R.uniform(.8, 1.2))
    s.piece("ShaftRoots", m, kind="room")
    m = mesh.Mesh()
    g.skylight(m, (0, 0, 21.3), 7.6)
    s.piece("SkyShaft", m)
    s.piece("DarkFoot", dark("walk"), at=(-1.6, -11.3, 0.), yaw=math.pi, door=True, what="out at the cliff's foot")
    s.piece("DarkTop", dark("walk"), at=(9.6, 12.3, 14.4), yaw=0., door=True, what="out on the cliff's head")
    s.water.append(dict(id="pool", level=-.25, outline=[(-4.4, -3.8), (5.6, -3.8), (5.6, 5.4), (-4.4, 5.4)], what="rain and an old spring, green, over a man's head in the middle", tint=(.16, .34, .22, 1)))
    s.light("sun", (1.6, 2.6, 13.6), 13., (1., .84, .58), 11., True, "daylight", "the sun on the north-east wall")
    s.light("sun-low", (-3.4, 2.4, 5.4), 6.5, (1., .84, .56), 6., False, "daylight", "the sun where it reaches the first turn")
    s.light("sky", (-1., -1., 18.4), 22., (.78, .90, 1.), 6., True, "daylight", "the open sky at the head of the shaft")
    s.light("sky-low", (0.2, 0, 7.4), 10., (.78, .88, .86), 1.6, False, "daylight", "the day that reaches the pool")
    s.light("hole-1", (7.4*math.cos(2.0), 7.4*math.sin(2.0), 5.4), 4., (1., .82, .56), 1.0, fixture="evening light through the nest's hole in the cliff")
    s.light("hole-2", (7.4*math.cos(.6), 7.4*math.sin(.6), 10.8), 4., (1., .82, .56), 1.0, fixture="evening light through the nest's hole in the cliff")
    for x, y in ((-4.4, 4.2), (4.9, -3.8), (5.2, 3.2)):
        z = H.drop((x, y, 2.))
        s.plant("fern", (x, y, z-.03), .8)
    s.door("shaft/foot", "DarkFoot", (-1.6, -11.3, 0.), math.pi, (-1.6, -9.3, .05, 0.), "feather/cleft", "out at the cliff's foot", clear=(2.6, 2.9))
    s.door("shaft/head", "DarkTop", (9.6, 12.3, 14.4), 0., (9.4, 10., 14.4, math.pi), "feather/head", "out on the cliff's head", clear=(2.6, 2.9))
    s.ambient = (.040, .050, .060), (.024, .028, .028), (.030, .038, .044)
    s.extra.update(exposure=.8, haze=.005, sky=(.55, .70, .85), skylight=1.0)
    s.view("from the foot", (.6, -6.0, 2.3), (-.6, 3.4, 6.2), 12)
    s.view("from the second turn", (-5.2, -2.6, 9.6), (4.6, 3.4, 6.2), 15)
    s.view("at a nest", (-1.2, 5.2, 5.8), (-3.3, 7.2, 4.5), 16)
    s.view("looking down", (4.9, 2.0, 16.1), (-1.4, .2, 0.), 14)
    return s


def roost_in():
    s = Space("RoostHouse", "Inside a Sarpa's roost", "The only way in is the hole at the top, down a pole with pegs. It is round, soft underfoot and full of feathers, and everything in it hangs.", "feather", kind="home", people="sarpa")
    R = rand("roost in")
    r, h = 3.5, 2.8
    s.piece("RoostHouseShell", p.shade(p.roost(r, "roost house", True, h), (.62, .50, .40), (DRIFT, REED.mat)), kind="room")
    m = mesh.Mesh()                                                    # a sill of sticks to sit on, right round; a ring of poles overhead to hang things from
    A = np.linspace(0, math.tau, 25)
    for q, z, w in ((r*.86, .16, .08), (r*.82, .26, .07), (r*.92, .30, .09), (r*.88, .38, .07)):
        g.tube(m, DRIFT, [(q*math.cos(a), q*math.sin(a), z+.03*math.sin(a*5+q)) for a in A], w, 6, col=.85)
    for i in range(110):
        a = R.uniform(0, 6.28)
        q = r*R.uniform(.80, .98)
        c = np.array([q*math.cos(a), q*math.sin(a), R.uniform(.12, .46)])
        e = np.array([-math.sin(a+R.uniform(-.3, .3)), math.cos(a), R.uniform(-.1, .12)])*R.uniform(.3, .7)
        g.tube(m, DRIFT, [c-e, c+(0, 0, .03), c+e], R.uniform(.014, .03), 3, col=R.uniform(.5, 1.05))
    works.pole(m, (-r*.88, -.9, 2.35), (r*.88, -.8, 2.3), .06, BLEACHED, sides=6, seed=1)
    works.pole(m, (-r*.86, 1.0, 2.3), (r*.86, 1.1, 2.36), .06, BLEACHED, sides=6, seed=2)
    s.piece("RoostSill", p.shade(m, (.62, .50, .40)), kind="room")
    m = mesh.Mesh()                                                    # deep litter: straw, dry grass, down and feathers trodden into it
    B = np.linspace(0, math.tau, 41)
    m.grid(STRAW, np.array([[(q*math.cos(a), q*math.sin(a), z+.02*math.sin(a*7+q*5)*(q > 2.6)) for a in B] for q, z in ((.02, .010), (.8, .010), (1.6, .010), (2.5, .010), (2.95, .085))]), np.array([[(q*math.cos(a)/1.6, q*math.sin(a)/1.6) for a in B] for q in (.02, .8, 1.6, 2.5, 2.95)]), 1., True, flip=True)
    from furnishing import SPOTS
    free = lambda x, y: all(np.hypot(x-k[2], y-k[3]) > .35+.5*max(k[6][:2]) for k in SPOTS["RoostHouse"] if k[4] is None)
    for i in range(420):
        a, q, b, L = R.uniform(0, 6.28), 2.8*R.random()**.5, R.uniform(0, 6.28), R.uniform(.10, .34)
        if not free(q*math.cos(a), q*math.sin(a)):
            continue
        c, e = np.array([q*math.cos(a), q*math.sin(a), .03+.05*(q/2.8)**3]), np.array([math.cos(b), math.sin(b), R.uniform(-.1, .3)])*L/2
        w = np.array([-e[1], e[0], 0])/L*.012
        m.quad(STRAW, c-e-w, c-e+w, c+e+w+(0, 0, .02), c+e-w+(0, 0, .02), [(.1, 0), (.12, 0), (.12, .2), (.1, .2)], R.uniform(.7, 1.))
    for i in range(46):
        a, q, b, L = R.uniform(0, 6.28), 2.8*R.random()**.5, R.uniform(0, 6.28), R.uniform(.16, .36)
        c = np.array([q*math.cos(a), q*math.sin(a), .045])
        if not free(*c[:2]):
            continue
        g.feather(m, c, c+(L*math.cos(b), L*math.sin(b), .03), L*.26, R.choice((0, 0, 6, 1, 3, 5)))
    s.piece("RoostLitter", m, kind="room")
    m = mesh.Mesh()                                                    # what hangs from the two poles: gourds, a drum, bones on a string, grass
    for x, y in ((-2.0, -.88), (-.75, -.86), (.95, -.84), (1.9, -.82), (-.6, 1.03), (.55, 1.06), (1.5, 1.08)):
        k, z = R.randrange(4), 2.30
        L = R.uniform(.18, .5)
        g.tube(m, REED.mat, [(x, y, z), (x, y, z-L)], .006, 3, tile=1.)
        if k == 0:
            for j in range(R.randrange(3, 6)):
                m.lathe(DRIFT, (x+R.uniform(-.02, .02), y, z-L-.09*j), [(.012, 0), (.026, .02), (.026, .04), (.012, .06)], n=6)
        elif k == 1:
            g.tube(m, HIDE, [(x, y-.05, z-L-.2), (x, y+.05, z-L-.2)], .2, 14, tile=1.)
            for sg in (-1, 1):
                m.poly(HIDE, [(x+.2*math.cos(a), y+.052*sg, z-L-.2+.2*math.sin(a)) for a in (np.linspace(0, math.tau, 15)[:-1] if sg < 0 else np.linspace(math.tau, 0, 15)[:-1])], None, 1.)
        elif k == 2:
            for _ in range(22):
                e = np.array([x+R.gauss(0, .07), y+R.gauss(0, .07), z-L-R.uniform(.3, .55)])
                g.tube(m, STRAW, [(x, y, z-L+.02), ((x+e[0])/2, (y+e[1])/2, (z-L+e[2])/2+.02), e], [.004, .005, .002], 3, tile=1., col=R.uniform(.7, 1.))
        else:
            m.lathe(HIDE, (x, y, z-L-.34), [(.0, 0), (.09, .03), (.12, .12), (.08, .22), (.035, .28), (.03, .34)], n=9)
    s.piece("RoostHangings", m, kind="room")
    m = mesh.Mesh()                                                    # hammocks of hide; they sleep hung
    for i, (y0, y1, x) in enumerate(((-.85, 1.05, 1.15),)):
        a, b = np.array([x-.12, -.80, 1.86]), np.array([x+.10, .98, 1.86])
        n, w_ = 21, 11                                                 # gathered at both ends, slack between them
        t, k_ = np.linspace(0, 1, n), np.linspace(0, 1, w_)
        G = np.array([[a+(b-a)*u+np.array([(k-.5)*(.10+.86*math.sin(math.pi*u)**.6), 0, -.66*math.sin(math.pi*u)**.8+(.05+.30*math.sin(math.pi*u))*(2*k-1)**2+.012*math.sin(k*23+u*5)*(1-math.sin(math.pi*u))]) for k in k_] for u in t])
        for sg in (1, -1):
            m.grid(HIDE, G+(0, 0, .008*sg), np.array([[(u*1.2, k*.6) for k in k_] for u in t]), 1.0 if sg > 0 else .75, True, flip=np.cross(G[9, 5]-G[9, 4], G[10, 4]-G[9, 4])[2]*sg < 0)
        for e, r_, y_ in ((a, G[0], -.92), (b, G[-1], 1.10)):          # cords from its gathered end to the beam
            for q in r_[::2]:
                craft.rope(m, [q, (e+q)/2+(0, 0, .16), (e[0], y_, 2.34)], .007, REED, sides=3)
            craft.bind(m, (e[0], y_, 2.34), (0, 1, 0), .05, 4, REED, sides=6)
        m.solid((x, .08, 1.18), (.8, 1.2, .1))
    s.piece("Hammock", m, kind="furniture")
    m = mesh.Mesh()
    for i in range(34):                                                # the wings of those who are waiting for their place in the great pair
        a = .5+1.5*i/34
        q = r*1.02
        P = np.array([q*math.cos(a), q*math.sin(a), 1.95+.25*math.sin(i*.4)])
        g.feather(m, P, P+(-.05*math.cos(a), -.05*math.sin(a), -R.uniform(.5, .95)), .18, R.choice((0, 6, 3, 1, 2)))
    s.piece("KeptWings", m, kind="furniture")
    m = mesh.Mesh()
    g.skylight(m, (0, 0, h+1.9), 1.6)
    s.piece("SkyRoost", m)
    s.piece("RoostHatchIn", hatch(), kind="furniture", at=(0, 0, h+1.02), door=True, what="up and out")
    s.door("roost/in", "RoostHatchIn", (0, 0, 3.3), 0., (.2, 1.5, .02, math.pi), "feather/roost", "up and out", kind="trap", clear=(.7, .7))
    s.fire("bowl", "coals", (.95, 1.35, .36), .6, light_at=[.8, 1.0, .95], shadow=True, fixture="held: a fire bowl on a flat stone")
    s.zone("A", (-2.1, -2.1, 0), (2.1, 2.1, 2.2), 2.2)
    s.light("hole", (0., 0., 3.3), 6., (.92, .94, .98), 1.6, True, "daylight", "the hole they come in by")
    s.light("hide", (-1.6, -1.6, 2.0), 4.5, (1., .74, .46), .9, False, "daylight", "the evening through the hides")
    s.ambient = (.088, .072, .052), (.050, .038, .026), (.070, .056, .040)
    s.extra.update(exposure=1.0, haze=.004)
    s.lives = [dict(who="the band's eldest", use="sleep", at="hammock")]
    s.view("from the pole's foot", (.55, -2.55, 1.6), (-.55, 1.6, 1.0), 14)
    s.view("the kept wings", (-1.5, -1.7, 1.6), (1.6, 2., 1.3), 15)
    s.view("looking up", (1.7, 1.9, .9), (-.3, -.6, 3.0), 14)
    return s
