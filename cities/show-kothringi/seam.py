"""The street in the seam: miners took a slanting sheet of ore out of a grey cliff, and Chime-Keepers live in the gap it left. House fronts of old stone close
the wide places one above another; an open forge glows between; a casting yard with a great bell lies at the foot. Rooms: the founder's house and the mine."""
import math

import numpy as np
from shapely.geometry import LineString, Polygon

import ko_deep as Q
import ko_dress as DR
import ko_green as L_
import ko_gear as G
import ko_metal as T
import ko_stone as K
from ko_base import CLAY, COPPER, FIELD, IRON, METAL, NEW, OLD, PAVE, ROCK, STONE, TIMBER, Mesh, arch, box, craft, cuboid, heap, reveal, skin, stick, stones, tone, wave
from lite import cover, rockwall, works
from site_ import D, FOOT, LOW, Scene, Space, piece

CL, CH = 34., 14.                                          # the cliff's length and height
LEDGES = ((-7.5, .5, 5.6), (-.6, 3.4, 5.4), (6.6, 6.3, 5.4))   # each gap: its middle, its floor over the yard, its width
GAP = 3.3
BASE = .9


def ground(x, y):
    n = wave(np.stack([x, y, 0*x], -1), 5., 5)
    z = BASE+.12*n*np.clip((np.hypot(x, y+4)-13)/5, 0, 1)
    side = np.maximum(np.abs(x)-14.5, 0)                      # the hill the cliff is cut in: sheer behind the face, falling away past its two ends
    up = np.clip((y-6.6+.55*side)/(.4+1.05*side), 0, 1)
    top = (topz(np.clip(x, -CL/2, CL/2))*.97+.10*np.clip(y, 0, 40))*np.exp(-(side/24)**2)
    return z+np.where((np.abs(x) < 17) & (y < 6.4), 0, 1)*top*up*up*(3-2*up)*(1+.05*n)


def topz(x):
    """The cliff's head: it stands highest over the forge and falls away in steps to both ends."""
    x = np.asarray(x, float)
    k = np.clip((np.abs(x-1.5)-6)/10, 0, 1)
    return CH+.9-4.6*k**1.3+1.1*wave(np.stack([x, 0*x, 0*x], -1), 6.5, 4)+.45*np.sign(wave(np.stack([x, 0*x+3, 0*x], -1), 3.1, 8))


def seamline(x):
    return np.interp(x, [-13, -7.5, -.6, 6.6, 13.5], [.2, .5, 3.4, 6.3, 8.9])


def face(s, z, d=0.):
    """The cliff's face, looking toward -y: beds and joints, leaning back as it goes up."""
    s, z = np.broadcast_arrays(np.asarray(s, float), np.asarray(z, float))
    p = np.stack([s, 0*s, z], -1)
    w = wave(p*[1, 1, 1.9], 3.1, 11)
    k = (z-.27*s+.5*wave(p, 5., 2))/1.35                         # beds that slant as the ore did: each stands out over the one below and is broken along its length
    bed = (k-np.floor(k))**2.2*(.55+.45*np.sign(wave(np.stack([s, 0*s, np.floor(k)*3.], -1), 2.2, 6)))
    e = .75*wave(p, 7., 3)+.42*np.sign(w)*np.abs(w)**.55+.16*wave(p, 1.1, 8)+.62*bed
    calm = np.clip((np.abs(z-seamline(s)-GAP/2)-GAP*.62)/1.1, 0, 1)
    back = np.maximum(np.abs(s)-13.4, 0)**1.75*.95                  # its two ends turn back into the hill
    return np.stack([s-np.sign(s)*back*.12, -e*(.25+.75*calm)+.10*z-d-.5*np.exp(-z/1.1)+back, z], -1)


def gapshape(x, z0, w):
    """The outline of one emptied place in the seam, slanting as the ore lay."""
    k = .10
    return Polygon([(x-w/2, z0), (x+w/2, z0), (x+w/2+.2, z0+GAP*.55), (x+w/2-.5, z0+GAP+k*w*.5), (x, z0+GAP+.10), (x-w/2+.6, z0+GAP-k*w*.5), (x-w/2-.15, z0+GAP*.5)])


def cliff():
    m = Mesh()
    holes = [gapshape(*q) for q in LEDGES]
    mouth = Polygon(arch(-13., -.05, 2.2, 2.5, 8))
    X_ = np.linspace(-CL/2, CL/2, 60)
    region = Polygon([(-CL/2, -.6), (CL/2, -.6), *np.column_stack((X_, topz(X_)))[::-1]])
    for h in (*holes, mouth):
        region = region-h
    def shade(P, s, z):
        c = .70+.25*np.clip(z/2.5, 0, 1)+.14*wave(P, 2., 4)
        g = np.exp(-((z-seamline(s)-GAP*.45)/1.5)**2)*(.75+.35*wave(P, 1.3, 9))          # the stain of the copper, along the seam and running down from it
        g = np.clip(np.maximum(g, .7*np.exp(-np.clip(seamline(s)-z, 0, 9)/2.4)*(z < seamline(s))*np.clip(wave(P*[2.4, 1, .25], 1.4, 6)+.25, 0, 1)), 0, 1)[:, None]
        return np.stack([c, c, c*.97], 1)*(1-g*np.array([.62, .12, .34]))
    skin(m, ROCK, region, face, .62, tint=shade, grain=.5, near="far", slabs=10.)
    stick(m, region.buffer(-.2), face, .11, False, shade, 7, ROCK, (.6, 1.9), (.08, .30))         # ledges and split blocks, large and small
    stick(m, region.buffer(-.2), face, .25, False, shade, 8, ROCK, (.30, .6), (.03, .11))
    for h in holes:
        o = np.array(h.exterior.coords)[:-1]
        if Polygon(o).exterior.is_ccw is False:
            o = o[::-1]
        x0, x1, z0 = o[:, 0].min(), o[:, 0].max(), o[:, 1].min()
        deep = lambda s, z: face(s, z)*[1, 0, 1]+[0, 5.2, 0]
        for k_ in range(4):                                  # the sides follow the face's own unevenness: cut as the face is, so no slit is left at its edge
            o = np.array([p for a_, b_ in zip(o, np.roll(o, -1, 0)) for p in (a_, (a_+b_)/2)]) if len(o) < 48 else o
        reveal(m, ROCK, o, lambda s, z: face(s, z, .16), deep, np.array(.62), foot=True, inner=.35)
        skin(m, ROCK, h, deep, 1.2, col=.4)
        dim = lambda P, s, z: np.full(len(P), .74)          # the beds stand out of the back and of both sides as the picks left them
        stick(m, h.buffer(-.05), deep, 1.0, False, dim, int(x0*7)+90, ROCK, (.5, 1.7), (.10, .36)); stick(m, h.buffer(-.05), deep, 1.6, False, dim, int(x0*7)+91, ROCK, (.25, .7), (.06, .20))
        for sd, xw in ((False, x0-.02), (True, x1-.06)):
            side_ = lambda s, z, xw=xw: np.stack(np.broadcast_arrays(np.asarray(xw, float), np.asarray(s, float), np.asarray(z, float)), -1)
            stick(m, box(.5, z0+.05, 5.0, z0+GAP*.86), side_, 1.3, sd, dim, int(x0*7)+92+sd, ROCK, (.4, 1.5), (.06, .30))
        m.hull([(x, y, z) for x in (x0-.2, x1+.2) for y in (-.3, 5.4) for z in (z0-.6, z0+.02)])
        for a in (x0-.5, x1+.5):
            m.hull([(a+d, y, z) for d in (-.4, .4) for y in (-.6, 5.4) for z in (z0, z0+GAP)])
    for h, dp in ((mouth, 2.4),):
        o = np.array(h.exterior.coords)[:-1]
        if not h.exterior.is_ccw:
            o = o[::-1]
        deep = lambda s, z, dp=dp: face(s, z)+[0, dp, 0]
        reveal(m, ROCK, o, face, deep, np.array(.6), foot=True, inner=.12)
        skin(m, ROCK, h, deep, 1.2, col=.05)
    # the turf over the top
    f = lambda x, y: np.stack([x, y+face(x, topz(x))[..., 1]-.12*(y < .2), topz(x)-.03+.35*wave(np.stack([x, y, 0*x], -1), 3., 2)*np.clip(y/1.5, 0, 1)+.10*y], -1)
    skin(m, ROCK, box(-CL/2, 0, CL/2, 9), f, 1.6, tint=lambda P, s, z: np.outer(.55+.12*wave(P, 2., 1), (.62, .85, .36)), near=False)
    for a in np.arange(-CL/2, CL/2, 2.):
        m.hull([(a+d, y, z) for d in (0, 2.) for y in (.8, 3.) for z in ((9.9, 10.9) if 2. < a < 11. else (8., 9.))])          # clear of the heads of those who stand in the highest gap
        if not any(abs(a+1-q[0]) < q[2]/2+1.2 for q in LEDGES) and abs(a+1+13) > 1.6:
            m.hull([(a+d, y, z) for d in (0, 2.) for y in (-.6, 1.6) for z in (-.5, CH-1.5)])
        elif abs(a+1+13) > 1.6:
            q = min(LEDGES, key=lambda q: abs(q[0]-a-1))
            if q[1] > .6:
                m.hull([(a+d, y, z) for d in (0, 2.) for y in (-.5, 1.6) for z in (-.5, q[1]-.1)])
            m.hull([(a+d, y, z) for d in (0, 2.) for y in (-.3, 1.6) for z in (q[1]+GAP+.2, CH-1.5)])
    return m


def housefront(x, z0, w, seed, doorx, winx):
    """An old wall that closes a gap, its foot on the ledge, its head cut to the hanging rock and patched with boards and reed."""
    m = Mesh()
    g = gapshape(0, 0, w)
    from shapely import affinity
    H = 2.75
    m.add(K.wall(w+.3, H, .55, [dict(x=doorx, w=1.05, h=2.05), dict(x=winx, w=.62, h=.72, z=1.15)], top=lambda s: H-.55+.35*np.sin(np.asarray(s)*1.7+seed), near=True, seed=seed, moss=.14, bow=.25, cap=True, ends=False))
    X = np.linspace(-w/2-.1, w/2+.1, 7)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        lo = H-.62+.35*math.sin((a+b)/2*1.7+seed)
        hi = GAP+.35
        if i % 2 == seed % 2:
            cover.reed_wall(m, (a, -.10), (b, -.10), lo, hi-lo, NEW, seed=i, ties=(.2, .8))
        else:
            for j in range(4):
                x0 = a+(b-a)*(j+.5)/4
                craft.member(m, (x0, -.06, lo), (x0, -.06, hi-.05*(j % 2)), (b-a)/4-.012, .035, TIMBER, f"board{(i+j) % 4}", up=(0, 1, 0), seed=i*7+j, col=.78+.07*(j % 3))
    craft.member(m, (-w/2-.1, -.2, H-.42), (w/2+.1, -.2, H-.30), .12, .14, TIMBER, "beam0", arris=.016)
    for s in (-1, 1):
        T.tube(m, (doorx+s*.75, -.36, 2.2), .42+.12*(s > 0), .024, seed+s+1)
    cover.mat_over(m, [(doorx-.75, -.30, 2.42), (doorx+.75, -.30, 2.42), (doorx+.78, -1.15, 2.16), (doorx-.78, -1.15, 2.16)][::1], NEW, out=(0, -.3, 1), sag=.04, fringe=.12)
    DR.day(m, lambda s, z: np.stack([s, 0*s-.02, z], -1), .64, .74, winx, 1.14, DR.LAMP)
    DR.shutter(m, (winx+.36, -.34, 1.16), -.45, .58, .70, seed)
    DR.hang(m, DR.herbs(.9, 4, seed, .36), (winx, -.46, 2.12))
    for s in (-1, 1):
        craft.member(m, (doorx+s*.72, -.30, 1.75), (doorx+s*.74, -1.10, 2.13), .055, .055, TIMBER, "beam1", arris=.008)
    return m


def stair(n, wide, rise):
    return K.steps(n, wide, rise, .33, seed=n, cheeks=True, moss=.12)


def models():
    piece("Cliff", cliff, big=True)
    piece("CliffGreen", cliffgreen, big=True)
    piece("Awnings", awnings, big=True)
    piece("FrontLow", lambda: housefront(*LEDGES[0], 3, -.9, 1.5), big=True)
    piece("FrontHigh", lambda: housefront(*LEDGES[2], 6, 1.1, -1.4), big=True)
    piece("DoorFlapS", lambda: K.leaf(1.05, 2.03, "hide", 3))
    piece("Ledge", ledge, big=True)
    piece("Forge", lambda: G.forge(3, GAP+1.0)); piece("Moulds", lambda: G.moulds(8, 2.8, 4)); piece("Kiln", lambda: K.kiln(1.25, 2, True)); piece("KilnCold", lambda: K.kiln(.9, 5))
    piece("Pit", lambda: K.pit(1.7, 1.5, 3)); piece("Bell", lambda: T.bell(1.05)); piece("BellFrame", bellframe)
    piece("Props", lambda: props(), big=True); piece("PropDoor", lambda: G.prop(2.45, 2.0, 1))
    piece("Slag", slag); piece("WayYard", lambda: K.way([(-8.5, -34), (-6.5, -24), (-1.2, -17.5), (.4, -12), (-3.2, -7.2), (-8.6, -4.4)], 2.4, lambda x, y: float(ground(np.array([x], float), np.array([y], float))[0]), 8, ragged=.7)); piece("Chimney5", lambda: K.chimney(5.2, .45, 4)); piece("Chimney3", lambda: K.chimney(3.4, .40, 6))
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 22, np.random.default_rng(3), (.16, .6)), m)[1])(Mesh()))
    piece("RockHeap", lambda: (lambda m: (heap(m, (0, 0, 0), 2.6, .7, 22, np.random.default_rng(8), (.4, 1.3), mat=ROCK, bevel=.12), m)[1])(Mesh()))


def cliffgreen():
    """Creepers down the cliff from its head and along its beds, and the roots of the trees on top."""
    m, g = Mesh(), np.random.default_rng(3)
    class Rock(L_.Face):
        def __init__(self, x0, wide, z0, high):
            self.x0, self.L, self.z0, self.H, self.out = x0, wide, z0, high, np.array([0, -1., 0])
        def at(self, s, h, d=0.):
            s, h, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float), np.asarray(d, float))
            return face(self.x0+s, self.z0+h, d)
    for i, (x0, w, top, drop) in enumerate(((-15.5, 5.0, CH, 6.5), (-10.4, 4.6, CH, 4.4), (-5.8, 5.6, CH, 5.2), (-.4, 4.4, CH, 3.4), (4.2, 3.6, CH, 4.4), (7.4, 4.6, CH, 3.0), (11.6, 4.2, CH, 6.0), (-15.0, 3.0, 9.0, 2.6), (-7.6, 3.4, 10.0, 2.2), (-11.8, 2.6, 6.9, 1.6), (-3.6, 2.8, 9.2, 1.5), (10.4, 2.6, 7.4, 1.8), (2.8, 2.4, 8.6, 1.2))):
        top = float(topz(x0+w/2))-.1 if top == CH else top
        r = Rock(x0, w, max(top-7, .2), top-max(top-7, .2))
        L_.climber.spill(m, r, .1, w-.1, L_.LOOK, drop=drop, seed=i+3)
        if i % 2 == 0 and w > 3:                             # thickest where the water comes down: a second fall of it, narrower and longer, in front of the first
            L_.climber.spill(m, r, w*.22, w*.66, L_.LOOK, drop=min(drop*1.35, 6.6), seed=i+53)
    g3 = np.random.default_rng(17)
    for x in np.arange(-16.2, 16.3, .62):                    # ferns along the brow, leaning out over the drop
        x = x+g3.normal(0, .2)
        p = face(np.array(x), np.array(float(topz(x))-.05), .05)
        DR.sprout(m, tuple(np.asarray(p).reshape(3)), g3.uniform(.45, .95), int(g3.integers(99)), (0, -.5), "fern")
    for i, (x0, high) in enumerate(((-16.2, 5.0), (11.2, 4.6), (-10.8, 3.0), (14.0, 6.0))):
        L_.climber.climb(m, Rock(x0, 3.4, 0, 8), 1.7, L_.LOOK, high=high, wide=2.6, seed=i+21)
    for i, (x0, drop) in enumerate(((-13.0, 5.5), (-7.2, 4.0), (-1.4, 4.6), (4.6, 3.8), (10.4, 5.0), (14.2, 6.5))):
        L_.over(m, Rock(x0-2, 4, float(topz(x0))-8, 8), 2., drop, .15, i+31, back=1.4, fork=4)
    return m


def awnings():
    """Red and blue cloth over the ledges, on poles from the old wall, with lamps' hooks and a line of washing between two of them."""
    from pool import awning
    m = Mesh()
    for (x, z, w), c, k in zip(LEDGES, ("red", "blue", "red"), (0, 1, 2)):
        a, b = (x-w/2+.2, x-w/2+2.5) if k == 1 else (x+w/2-2.6, x+w/2-.2) if k == 0 else (x-w/2+.1, x-w/2+2.3)
        m.add(awning([(a, -.35, z+2.85), (b, -.35, z+2.85), (b+.1, -1.95, z+2.30), (a-.1, -1.95, z+2.30)], c, k+4))
        for q in (a, b):
            craft.member(m, (q, -1.92, z-.05), (q, -1.95, z+2.34), .06, .06, TIMBER, "beam0", arris=.01)
            craft.member(m, (q, -.1, z+2.80), (q, -2.0, z+2.32), .05, .05, TIMBER, "beam1", arris=.008)
    DR.hang(m, DR.herbs(1.3, 6, 3, .4), (LEDGES[1][0]-LEDGES[1][2]/2+1.35, -.36, LEDGES[1][1]+2.46))
    return m


def lamparm():
    """A lamp on an arm of iron let into the wall behind it: hung at the origin, the wall .75 back."""
    m = T.lamp(4, .9)[0]
    craft.member(m, (0, .85, .06), (0, -.06, .06), .035, .045, IRON, "bar", arris=0)
    craft.member(m, (0, .80, -.42), (0, .16, .04), .03, .035, IRON, "bar", arris=0)
    T.wire(m, [(0, 0, 0), (0, 0, .08)], .014)
    return m


def ledge():
    """The street itself: ledges of old stone before each gap and the flights between, with a rail of wire. In the scene's metres, z 0 at the yard."""
    m, g = Mesh(), np.random.default_rng(5)
    C = []
    for x, z, w in LEDGES:
        if z < 1:
            z0 = z
        n = round((w+1.4)/.95)
        for i in range(n):
            for j in (-1, 0, 1):
                C.append(cuboid((x-(w+1.4)/2+(w+1.4)*(i+.5)/n, -.55-1.0*j, z-.24-.02*(j < 0)), ((w+1.4)/n-.012, .99, .26+g.uniform(0, .015)), 0))
        m.solid((x, -1.05, z-.13), (w+1.4, 2.0, .28))
        k = K.wall(w+1.4, z-.2, .6, near=True, seed=int(z*3)+2, moss=.2, cap=False, side="out") if z > 1 else None
        if k:
            m.add(k, (x, -1.72, 0))
            T.wire(m, [(x-(w+1.4)/2+.1, -1.95, z+.95), (x, -1.95, z+.90), (x+(w+1.4)/2-.1-(1.5 if x < 3 else 0), -1.95, z+.95)], .018)
            for q in np.linspace(-(w+1.4)/2+.1, (w+1.4)/2-.1-(1.5 if x < 3 else 0), 4):
                craft.member(m, (x+q, -1.95, z-.05), (x+q, -1.95, z+1.0), .05, .05, IRON, "bar", arris=0)
    stones(m, C, STONE, tone(g, len(C), .74, .98), .03, .010, g)
    for (xa, za, wa), (xb, zb, wb) in zip(((-14.2, 0., 5.6), *LEDGES), LEDGES):
        if za == 0.:
            continue
        n = round((zb-za)/.20)
        st = stair(n, 1.35, (zb-za)/n)
        L = n*.33
        x1 = xb-(wb+1.4)/2+.15
        m.add(st, (x1-L+.0, -2.55, za), -math.pi/2+math.pi*0) if False else m.add(st, (x1-L, -2.75, za), -math.pi/2)
        for q in np.linspace(.15, L-.15, 5):                  # a rail of wire up the open side
            craft.member(m, (x1-L+q, -3.30, za+q/L*(zb-za)+.05), (x1-L+q, -3.30, za+q/L*(zb-za)+1.15), .05, .05, IRON, "bar", arris=0)
        for q in np.linspace(.15, L-.15, 5):
            T.tie(m, (x1-L+q, -3.30, za+q/L*(zb-za)+1.10), (L, 0, zb-za), .045, 3, .010)
        T.wire(m, [(x1-L+.15, -3.30, za+1.12), (x1-L/2, -3.30, (za+zb)/2+1.12), (x1-.15, -3.30, zb+1.12)], .020)
        w = K.wall(L, 1, .6, near=True, seed=n, moss=.2, cap=False, side="out", top=lambda s, L=L, za=za, zb=zb: np.maximum(.3, za-.15+(np.asarray(s)+L/2)/L*(zb-za)))
        m.add(w, (x1-L/2, -3.30, 0))
        m.solid((x1-L-.7, -2.4, za-.13), (1.6, 2.2, .28))
        stones(m, [cuboid((x1-L-.7, -2.4, za-.24), (1.7, 2.2, .26), 0)], STONE, .9, .03, .01)
        m.add(K.wall(1.7, max(za-.2, .3), .6, near=True, seed=n+3, moss=.2, cap=False, side="out"), (x1-L-.7, -3.3, 0))
    st = stair(3, 2.2, .17)
    m.add(st, (-7.5-.9, -3.1, 0), 0)
    return m


def bellframe():
    """Two crooked trees of timber over the pit with a beam between, the great bell's own ropes of wire over it."""
    m = Mesh()
    for s in (-1, 1):
        for q in (-1, 1):
            craft.member(m, (s*2.35, q*1.0, -.15), (s*2.25, q*.08, 4.0), .24, .24, TIMBER, "beam0", arris=.03, seed=3+q)
            stones(m, [cuboid((s*2.35, q*1.05, -.14), (.6, .6, .22), .2)], STONE, .8, .05, .02)
            m.hull([(s*2.35+a, q*1.0+b, z) for a in (-.14, .14) for b in (-.14, .14) for z in (-.1, 2.)])
        craft.member(m, (s*2.31, -.75, 1.35), (s*2.31, .75, 1.35), .14, .14, TIMBER, "beam1", arris=.02)
        T.tie(m, (s*2.25, 0, 3.95), (0, 0, 1), .22, 4, .022)
    craft.member(m, (-2.75, 0, 4.15), (2.75, 0, 4.15), .30, .34, TIMBER, "beam1", arris=.035)
    for x in (-.16, 0, .16):
        T.tie(m, (x, 0, 4.15), (1, 0, 0), .24, 1, .026)
    T.wire(m, [(0, -.05, 3.98), (0, 0, 3.55)], .04); T.wire(m, [(.06, .05, 3.98), (.02, 0, 3.55)], .04)
    return m


def mineleaf():
    """The old door of the mine: five hewn planks on two ledges and a brace, its hinge at the origin, standing open. It hangs by wire."""
    m = Mesh()
    for i in range(5):
        x = .17+.335*i
        craft.member(m, (x, 0, .06+.02*(i % 2)), (x, .0, 2.18-.03*(i % 3)), .325, .05, TIMBER, f"board{i % 4}", up=(0, 1, 0), seed=i, col=.72+.06*(i % 3))
    for z in (.42, 1.72):
        craft.member(m, (.02, -.055, z), (1.66, -.055, z), .15, .05, TIMBER, "beam1", up=(0, 1, 0), arris=.01, seed=3)
        T.tie(m, (.03, 0, z), (0, 0, 1), .06, 3, .012)
    craft.member(m, (.16, -.06, .50), (1.55, -.06, 1.62), .13, .045, TIMBER, "beam1", up=(0, 1, 0), arris=.01, seed=5)
    craft.member(m, (-.02, 0, -.1), (-.02, 0, 2.4), .13, .13, TIMBER, "beam0", arris=.02, seed=7)
    m.solid((.83, 0, 1.1), (1.7, .1, 2.2))
    return m


def props():
    """A huddle of old pit props stood on the turf and hung with every chime cast this year."""
    m, g = Mesh(), np.random.default_rng(12)
    for i in range(6):
        a = i*1.05+.3
        r = .4+1.5*(i % 3)/2
        m.add(G.prop(2.2+.5*(i % 3), 1.2+.25*(i % 2), i, True), (r*math.cos(a), r*math.sin(a), 0), a*1.7)
    for i in range(5):
        a, r = i*1.05+.3, .4+1.5*(i % 3)/2                   # each from the lintel of one of them
        m.add(T.cluster(4, .6+.12*i, .12, i), (r*math.cos(a)+.35*math.cos(a*1.7), r*math.sin(a)+.35*math.sin(a*1.7), 2.2+.5*(i % 3)+.01))
    return m


def slag():
    m, g = Mesh(), np.random.default_rng(9)
    heap(m, (0, 0, 0), 2.1, 1.1, 60, g, (.16, .5), mat=ROCK, bevel=.05, col=(.36, .52, .58))
    A = np.linspace(0, math.tau, 15)
    P = np.array([[(q*2.0*math.cos(a), q*2.0*math.sin(a), 1.0*max(0., 1-q)**.8+.06*math.sin(a*5)) for a in A] for q in (1.05, .7, .35, 0)])
    m.grid(ROCK, P, P[..., :2]/6, .30)
    return m


def build():
    models()
    S = Scene("seam", (200, 200), ground, title="The street in the seam", hour="dusk")
    S.put("Cliff", 0, 0, BASE, 0, "the cliff"); S.put("Ledge", 0, 0, BASE, 0, "the street up the seam"); S.put("CliffGreen", 0, 0, BASE, 0, "what grows on the cliff"); S.put("Awnings", 0, 0, BASE, 0, "dyed cloths over the ledges")
    for k, (x, z, w), dx, to in (("FrontLow", LEDGES[0], -.9, "FounderHouse"), ("FrontHigh", LEDGES[2], 1.1, None)):
        S.put(k, x, .25, BASE+z, 0, "a house front")
        slot = "seam/house/out" if to else None
        if to:
            S.put("DoorFlapS", x+dx-.525, .15, BASE+z+.02, 0, "a door", door=slot)
            S.doors.append(dict(id="house", slot=slot, building=k, key="DoorFlapS", to=to, at=[x+dx, .15, BASE+z+.02], turn=0., arrival=[x+dx, -1.3, BASE+z+.02], w=1.05, h=2.03))
    x, z, w = LEDGES[1]
    S.put("Forge", x+.3, 1.7, BASE+z+.02, 0, "the open forge halfway up"); S.put("Moulds", x-1.5, 1.0, BASE+z+.04, .1, "clay moulds")
    S.fire("forge", "forge", (x+.3, 1.7, BASE+z+.82), .85, "Forge", what="the casting fire")
    S.put("PropDoor", -13., -.55, BASE, 0, "the mine's mouth")
    piece("MineLeaf", mineleaf); S.put("MineLeaf", -13.95, -.30, BASE, 1.15, "the mine's door, left open")
    piece("WoodPile", lambda: DR.woodpile(1.7, .85, 3)); S.put("WoodPile", -16.0, -1.3, BASE, .10, "wood for the kilns"); S.put("WoodPile", -2.9, -8.3, BASE, .5, "wood for the kilns")
    S.doors.append(dict(id="mine", slot="seam/mine/out", building="Cliff", key="Dark", to="Mine", at=[-13., .4, BASE], turn=0., arrival=[-13., -2., BASE], w=1.7, h=2.3))
    S.put("Pit", 3.4, -9.6, BASE+.02, .3, "the casting pit"); S.put("BellFrame", 3.4, -9.6, BASE, .3, "the frame over the pit"); S.put("Bell", 3.4, -9.6, BASE+3.55, .3, "the last bell the Kothringi cast, never fetched")
    S.put("Kiln", -3.4, -10.6, BASE, -.25, "a kiln"); S.put("KilnCold", -6.0, -12.0, BASE, .2, "a bead oven"); S.put("Chimney5", -1.4, -12.6, BASE-.1, 0, "a chimney"); S.put("Chimney3", -7.9, -10.2, BASE-.1, 0, "a chimney")
    S.fire("kiln", "cook", (-3.4-.9*math.sin(.25), -10.6-.9*math.cos(.25), BASE+.12), .6, "Kiln", what="the kiln's stoke hole")
    for i, q in enumerate(((-1.4, -12.6, 5.3), (-7.9, -10.2, 3.5))):
        S.fire(f"smoke{i}", "smoke", (q[0], q[1], BASE+q[2]), None, ("Chimney5", "Chimney3")[i], what="the kilns' smoke")
    S.put("Props", 12.2, -8.2, BASE, 0, "old pit props hung with new chimes"); S.put("Slag", 14.6, -3.2, BASE-.1, 0, "blue slag"); S.put("RockHeap", -16.6, -3.2, BASE-.1, 0, "waste from the mine"); S.put("RockHeap", 16.8, -.6, BASE-.1, 2, "fallen rock")
    for i, (px, py, pz) in enumerate(((LEDGES[0][0]-1.75, -.62, LEDGES[0][1]+2.25), (LEDGES[2][0]+2.1, -.62, LEDGES[2][1]+2.25))):          # one beside each door, clear of the forge's own light
        k = "LampArm" if i < 2 else "LampA"
        piece("LampArm", lamparm); piece("LampA", lambda: T.lamp(4, .9)[0])
        S.put(k, px, py, BASE+pz+.1, 0, "a lamp"); S.fire(f"lamp{i}", "candle", (px, py, BASE+pz-.75), None, k, what="a lamp by a door")
    S.views = {"from the turf": ((-7, -25, 2.6), (1, 0, 5.6), 24), "the casting yard": ((10.4, -16.2, 2.6), (0, -7.6, 2.5), 24), "up the street": ((-10.6, -4.6, 3.0), (1.5, -.6, 5.2), 22), "at the forge": ((-3.6, -2.0, BASE+3.4+1.7), (.9, 2.2, BASE+3.4+1.0), 20), "the chimes": ((7.2, -12.4, 2.5), (13, -7, 2.5), 26), "from the air": ((-24, -24, 19), (0, -3, 4.5), 30), "the mine's mouth": ((-9.6, -6.4, 2.5), (-13.2, 0, 2.0), 26)}
    clear = [(0, -7.5, 9.0), (-7, -25, 3), (-13, -3, 3.), (12.2, -8.2, 3), (7.4, -6.6, 3)]
    S.put("WayYard", 0, 0, 0, 0, "the old paving of the yard")
    S.grow(FOOT, [(x, -.9-.5*(i % 3)) for i, x in enumerate(np.arange(-17, 17.5, 1.1)) if not -14.6 < x < -11.2 and not -11 < x < 10.2]+[(x, -4.1-.4*(i % 2)) for i, x in enumerate(np.arange(-6.5, 9.5, 1.3))], 3)
    S.grow(LOW, [(s*(13+3.4*math.sin(i*2.1)**2), -4-1.5*i) for i in range(16) for s in (-1, 1)], 5, clear)
    S.grow(LOW, [(x, 8.4+1.8*(i % 3)) for i, x in enumerate(np.arange(-17, 18, .9))], 6)
    S.grow((("tree", 9., 13.), ("tree", 10., 13.)), [(x, 10.5+2.5*(i % 3)) for i, x in enumerate(np.arange(-17, 18, 3.4))], 7)
    S.forest(20, 62, 120, 61, gaps=[(246, 278)], clear=clear+[(x, 4, 12.5) for x in (-3, 3)])
    S.grow((('tree', 10., 13.), ('tallpalm', 9., 12.)), [(-19.5, -3.5), (-22, 1.5), (-18.8, 4.5), (19.4, -1.0), (21.5, 3.5), (-17.4, -8.6), (24, -5)], 9)
    S.grow(LOW, [(s*(16.6+1.5*(i % 5)), -2+1.4*(i//5)) for i in range(45) for s in (-1, 1)], 11)
    for i, (k, x, y, h) in enumerate((("fern", -10.8, -1.6, .7), ("fern", 10.4, -2.8, .9), ("shrub", 18.4, -5.6, 1.4), ("leafy", -18.8, -6, 1.3), ("tree", -22, -12, 10), ("tree", 23, -14, 12), ("shrub", -10.6, -13.8, 1.1))):
        S.plants.append(dict(id=f"seam/p{i}", kind=k, at=[x, y, S.g(x, y)], tall=h))
    yard(S)
    high(S)
    house(S)
    mine(S)
    return S


def yard(S):
    Y = Space(S, "CastingYard", "The casting yard", "a pit, a kiln and a row of wares at the foot of the cliff, where the founder's sister sells steel", "works", "the chime-founder's sister", by="Chime-Keepers", outdoors=(0, -9.0, BASE), zone=(-6.5, -4.4, 8.2, 4.2), tall=4.5)
    Y.arrival = [.4, -4.0, 0, 0]
    piece("Stall", lambda: __import__("pool").stall()); S.put("Stall", 7.4, -6.6, BASE, -.5, "her stall")
    t = -.5
    Y.spot("counter", "top", 7.4+.2*math.sin(t), 2.4-.2*math.cos(t), .92, t+math.pi, (2.2, .55, .9), True)
    Y.goods("wares", "counter", "for sale", "steel maces and axes, a shield and a dagger", "steel mace|iron mace|axe|iron dagger|kothringi heavy shield", "some")
    for i, (p, r, x, y, a, why, k) in enumerate((("anvil", "station", -1.2, .6, -90, "for the small work", dict(user="the chime-founder", must=True)), ("wide jar", "store", -2.0, -2.6, 0, "sand for the moulds", {}), ("crate", "store", -4.6, .6, 0, "ingots of tin", {}), ("short firewood", "store", -5.6, -.2, 0, "for the kiln", {}), ("tied sack", "store", -4.8, -1.0, 0, "clay", {}), ("rope coil", "store", 6.4, -2.4, 0, "wire to lift the bell", {}), ("household chest", "container", 5.6, 3.6, -90, "the day's takings", dict(owner="the chime-founder's sister", contents="stock", lock=3)), ("stool", "seat", 1.0, 2.6, -90, "for whoever waits", {}), ("store barrel", "container", -.4, 2.8, -90, "water", dict(owner="the chime-founder", contents="stores", lock=0)), ("handcart on its legs", "store", 6.6, -3.6, 90, "to fetch ore from the mine", {}), ("wicker basket", "store", -3.6, 1.4, 0, "slag to be picked over", {}), ("wide jar", "store", -5.2, 1.4, 0, "wax", {}), ("grindstone", "station", -.6, -3.4, 90, "for the maces", dict(user="the chime-founder's sister")), ("crate", "store", 6.2, 1.2, 180, "tools", {}), ("tied sack", "store", -5.9, -1.8, 0, "charcoal", {}), ("tall jar", "store", 7.6, 1.0, 180, "oil for the quench", {}))):
        Y.stand(f"y{i}", p, r, x, y, a, why, **k)
    Y.left += [dict(id="work", at="zone:A", why="room to swing a bell out of its pit")]


def high(S):
    """The topmost gap: its doorway stands open, and the family's ore, wax and spare bed are kept behind the old front."""
    x, z, w = LEDGES[2]
    Y = Space(S, "HighStore", "The high store", "the topmost gap in the rock, where the founders keep ore, wax and a bed for a lodger", "store", "the chime-founder", by="Chime-Keepers", outdoors=(x, 2.7, BASE+z+.02), zone=(-2.2, -1.8, 2.2, 1.8), tall=2.4)
    Y.arrival = [1.1, -1.5, 0, 0]
    for i, (p, r, u, v, a, why, k) in enumerate((("sleeping pallet", "bed", -1.4, .3, -90, "the lodger's", dict(user="the lodger")), ("crate", "store", 1.7, 1.2, 180, "tin ore", {}), ("wide jar", "store", 1.2, 1.5, -90, "wax for the moulds", {}), ("tall jar", "store", .7, 1.5, -90, "oil", {}), ("small chest", "container", -.4, 1.4, -90, "the lodger's own", dict(owner="the lodger", contents="household", lock=1)), ("tied sack", "store", 1.8, .3, 180, "clay", {}), ("rope coil", "store", 1.8, -.4, 180, "wire", {}))):
        Y.stand(f"q{i}", p, r, u, v, a, why, **k)
    Y.goods("lid", "q4", "household", "a book and a candle on the lid", "book|candle", "few")
    Y.left += [dict(id="open", at="zone:A", why="room to turn with a load")]


def rockroom():
    """The founder's house: a cave the miners left, its front the old wall, its back living rock, limed to a man's height."""
    m = Mesh()
    w, dp, h = 5.6, 5.0, 2.95
    P = [(-w/2, 0), (w/2, 0), (w/2+.3, dp*.6), (w/2-1.0, dp), (-w/2+1.2, dp+.2), (-w/2-.2, dp*.55)]
    L = LineString([P[1], P[2], P[3], P[4], P[5], P[0]])
    V = 6.2
    def f(s, v, d=0.):
        s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
        q = np.array([np.r_[L.interpolate(float(min(max(k, 0), L.length))).coords[0]] for k in s.ravel()]).reshape(*s.shape, 2)
        c = np.array([0, .12])                              # the roof closes against the old front, so no gap is left over it
        t = np.clip((v-2.2)/(V-2.2), 0, 1)
        xy = q+(c-q)*(t**1.35)[..., None]
        z = np.where(v < 2.2, v, 2.2+(h-2.2)*np.sin(t*math.pi/2))
        p = np.concatenate([xy, z[..., None]], -1)
        e = (.16*wave(p, 1.7, 4)+.07*wave(p, .6, 5))*np.clip(np.minimum(s, L.length-s)/.6, 0, 1)*(1-.7*t)
        n = np.concatenate([(q-[0, dp*.45])/np.linalg.norm(q-[0, dp*.45], axis=-1, keepdims=True), 0*z[..., None]], -1)
        return p+n*(e+np.asarray(d, float))[..., None]
    def shade(P_, s, v):
        lime = np.clip((1.75+.12*wave(P_, .9, 3)-P_[:, 2])/.12, 0, 1)[:, None]
        c = .62+.16*wave(P_, 1.5, 2)
        g = np.clip(wave(P_, 1.6, 9)*.9-.1, 0, 1)[:, None]*(1-lime)
        return np.stack([c]*3, 1)*(1-g*np.array([.55, .05, .28]))*(1-lime)+lime*np.array([1., .97, .90])*(.92+.06*wave(P_, .7, 1))[:, None]
    skin(m, ROCK, box(0, 0, L.length, V-.02), lambda s, v, d=0.: f(s, v, np.asarray(d)+.20*np.clip((4.9-np.asarray(v, float))/.7, 0, 1)), .62, flip=True, tint=shade, level=.75, near=False)          # behind the carved rock, for the slits at its edges
    rockwall.over(m, f, 0, L.length, ROCK, (0., 2.1), 12, col=.9, tint=lambda P_, s, v: np.clip(shade(P_, s, v)*1.25, 0, 1), inset=.11)
    K_ = Polygon(P)
    skin(m, PAVE, K_.buffer(.35), lambda x, y: np.stack([x, y, 0*x], -1), 1.2, tint=lambda P_, s, z: .85+.12*wave(P_, 1.7, 3), near="body", seed=4)
    m.hull([(x, y, z) for x, y in np.array(K_.buffer(.3).exterior.coords)[:-1] for z in (-.3, 0.)])
    n = 10
    for i in range(n):
        a, b = (f(np.array(L.length*(i+k)/n), np.array(1.0)) for k in (0, 1))
        c = np.array([0, dp/2, 0])
        m.hull([(*(p[:2]+(p[:2]-c[:2])/np.linalg.norm(p[:2]-c[:2])*o), z) for p in (a, b) for o in (0., .5) for z in (-.2, 2.4)])
    return m


def house(S):
    piece("RockRoom", rockroom, big=True)
    piece("FrontIn", lambda: K.wall(6.0, 3.3, .55, [dict(x=.9, w=1.05, h=2.05), dict(x=-1.5, w=.62, h=.72, z=1.15)], near=True, seed=3, side="out", moss=0, lime=0, cap=False, ends=False))
    piece("RackS", lambda: G.rack(1.7, 1.75, 2)); piece("HearthG", lambda: G.hearth(.72, 7, True)); piece("ShelfS2", lambda: G.shelf(1.9, (.9, 1.38))); piece("WorkBench", lambda: G.workbench(1.9)); piece("Bunk1", lambda: G.bunk(seed=1)); piece("PropIn", lambda: G.prop(2.35, 2.6, 4))
    R = Space(S, "FounderHouse", "The chime-founder's house", "a room in the emptied seam: rock limed to head height, old props for a roof beam, and a frame of chimes he is still tuning", "home", "the chime-founder", by="Chime-Keepers", ambient=.07, tall=2.6, zone=(-2.6, .3, 2.6, 4.7))
    R.put("RockRoom"); piece("FounderDress", founderdress, big=True); R.put("FounderDress"); R.lights.append(dict(id="roof", kind="glow", at=[.3, 2.6, 2.0], radius=4.5, strength=.45, colour=[1., .72, .42], shadow=False, fixture="firelight thrown back by the rock")); R.put("FrontIn", 0, -.0, 0, math.pi, "the old wall")
    R.door("house/in", -.9, -.12, 0, 90, 1.05, 2.05, "seam", "out to the street", leaf="DoorFlapS", partner="seam/house/out")
    R.put("HearthG", .75, 2.35, 0, .4); R.put("PropIn", .1, 3.55, 0, 0, "old props"); R.put("ShelfS2", -.2, 4.90, 0, 0, "shelves")
    R.put("Bunk1", 2.62, 1.6, 0, -math.pi/2, "a bunk"); R.put("WorkBench", -2.55, 3.45, 0, math.pi/2, "his bench")
    piece("ChimeFrame", lambda: T.frame(new=True)); R.put("ChimeFrame", 1.75, 4.0, 0, -.5, "a frame of chimes")
    R.spot("shelfA", "top", -.2, 4.55, .90, math.pi, (1.7, .30, .44), True); R.spot("shelfB", "top", -.2, 4.55, 1.38, math.pi, (1.7, .30, .44), True); R.spot("bench", "top", -2.18, 3.22, .88, -math.pi/2, (1.2, .6, .8), True)
    R.fires.append(dict(id="hearth", kind="hearth", own_logs=True, fixture="ARGKoHearthG", at=[.75, 2.35, .12], width=.62, light=True, why="supper"))
    R.put("LampArm", -1.5, 2.5, 2.95); R.fires.append(dict(id="lamp", kind="candle", fixture="ARGKoLampR", at=[-1.5, 2.5, 2.10], light=True, why="over the bench"))
    R.lights.append(dict(id="win", kind="daylight", at=[1.5, .35, 1.6], radius=4.5, strength=.8, colour=[1., .72, .48], shadow=True, fixture="the window"))
    R.spot("bunktop", "top", 2.14, 1.6, .50, math.pi/2, (1.9, .8, 1.), True)
    for i, (p, r, x, y, a, why, k) in enumerate((("sleeping pallet", "bed", -.35, 3.75, 0, "his nephew's", dict(user="the nephew")), ("small chest", "container", -2.15, 2.05, 0, "silver for the chimes, and his master's marks", dict(owner="the chime-founder", contents="household", lock=2, must=True)), ("stool", "seat", -1.45, 3.4, 0, "at the bench", dict(user="the chime-founder")), ("stool", "seat", -.15, 1.9, 60, "by the fire", dict(user="the nephew")), ("wide jar", "store", -2.2, .65, 0, "rice", {}), ("tall jar", "store", 1.95, .62, 90, "water", {}), ("wicker basket", "store", 1.9, 3.0, 180, "beads", {}), ("tied sack", "store", 1.2, .72, 90, "charcoal", {}), ("rush rug", "dressing", -.8, 1.5, 90, "red and yellow", {}))):
        R.stand(f"h{i}", p, r, x, y, a, why, **k)
    R.goods("work", "bench", "tools", "a hammer, a file for tuning, silver and a tin bowl", "hammer|chisel|ingot silver|bowl|tong|wax|candle|crock|ingot silver", "full"); R.goods("kitchen", "shelfA", "kitchen", "bowls, a crock and smoked eel", "bowl|crock|eelfin meat cooked|dish|pot|ewer|beaker|bowl|crock", "full"); R.goods("keep", "shelfB", "household", "a flute, a drum and a book of tunes", "saxhleel bone flute|drum|book: Chimes of Silver|book: Songs of the Stone-Nest People|glazed bowl|bottle|crock", "full"); R.goods("bunk", "bunktop", "household", "a cushion and a folded cloak", "cushion|cloak", "few")
    R.gives = [dict(kind="service", what="teaches smithing at the forge"), dict(kind="treasure", what="his chest")]
    R.left += [dict(id=f"w{q}", at="zone:A", wall=q, why="living rock, hung and shelved where it is flat") for q in "nesw"]
    R.view("from the door", (-.7, .5, 1.7), (.4, 4.2, 1.1), 15); R.view("from the back", (-.45, 3.2, 1.75), (1.1, .3, 1.0), 15)


def founderdress():
    """A founder's room: a red curtain before the nephew's bed, bells he has cast in a row, a clay mould on the bench, tubes in graded lengths on the props, herbs and a string of beads."""
    m = Mesh()
    DR.day(m, lambda s, z: np.stack([s, 0*s-.22, z], -1), .70, .80, 1.5, 1.11)
    DR.lattice(m, lambda s, z: np.stack([s, 0*s, z], -1), .62, .72, 1.5, 1.15)
    m.add(DR.drape(1.5, 2.0, "red", 3, 8, .52), (-.55, 3.28, 2.16))
    m.add(DR.drape(1.2, 1.9, "blue", 5, 7, .5), (2.1, 3.05, 2.1), -1.1)
    for q in (-.66, .66):                                    # the blue one hangs from the rock overhead, for there is no post on that side
        x, y = 2.1+q*math.cos(-1.1), 3.05+q*math.sin(-1.1)
        craft.rope(m, [(x, y, 2.12), (x+.01, y, 2.6), (x, y+.01, 3.3)], .010, NEW, sides=4, tail=False)
    for i in range(6):
        T.wire(m, [(.55+.13*i, 3.50, 2.35), (.55+.13*i, 3.50, 2.16-.0*i)], .005, sides=3)
        T.tube(m, (.55+.13*i, 3.50, 2.18), .34+.09*i, .024, i+3, new=True)
    for i in range(7):                                       # and a row of small ones over the bench
        x, y, z = -2.55, .2+.24*i, 2.0-.06*(i % 3)
        T.wire(m, [(x, y, 2.42), (x, y, z)], .006, sides=3)
        m.add(T.bell(.055+.008*i, clapper=False, new=i % 3 > 0), (x, y, z))
    craft.member(m, (-2.55, .05, 2.43), (-2.55, 1.8, 2.43), .05, .05, TIMBER, "beam0", arris=.008)
    for y in (.2, .78, 1.3, 1.7):                            # let into the rock on four sticks
        craft.member(m, (-2.50, y, 2.42), (-3.3, y+.03, 2.44), .045, .045, TIMBER, "beam1", arris=.006)
    for i in range(5):                                       # bells he has cast this month, hung by their crowns from the prop's lintel to be heard
        x, z = -1.35+.24*i, 1.86-.05*(i % 2)
        T.wire(m, [(x, 3.42, 2.36), (x, 3.42, z)], .007, sides=3)
        m.add(T.bell(.070+.016*i, clapper=False, new=True), (x, 3.42, z))
    DR.hang(m, DR.herbs(1.1, 5, 4, .4), (.4, 2.75, 2.45), .1)
    m.add(T.curtain(.9, .55, 6, 4, .1), (-1.9, 1.05, 2.3), 1.2)
    for i, (x, y, L0) in enumerate(((-.98, 3.40, .9), (-.90, 3.38, .62), (-1.02, 3.44, .5), (1.14, 3.40, .8), (1.06, 3.38, .55))):      # strings of beads on the props
        T.string(m, (x, y, 2.05), (x+.02, y-.01, 2.05-L0), 0, .05, 40+i, (.010, .017), .003, dull=True)
    for z, n, x0 in ((1.30, 7, -.95), (.82, 6, -.88)):       # the small work of the month, hung along the shelves' edges to sound when one goes by
        for i in range(n):
            x, zz = x0+.235*i, z-.05*(i % 2)
            T.wire(m, [(x, 4.535, z+.05), (x, 4.535, zz)], .004, sides=3)
            m.add(T.bell(.040+.006*(i*3 % 4), clapper=False, new=i % 3 > 0), (x, 4.535, zz))
    A_ = np.linspace(0, math.tau, 17)                        # a bell's mould of clay and straw, stuck down to the bench with its own slip
    prof = ((1.25, .0), (1.12, .015), (1.05, .05), (1.02, .12), (.97, .19), (.90, .25), (.74, .285), (.46, .295), (.42, .33), (.30, .34), (.26, .30), (.0, .29))
    P = np.array([[(-2.22+.165*q*math.cos(a)*(1+.03*math.sin(a*3+z*20)), 4.05+.165*q*math.sin(a), .875+z) for a in A_] for q, z in prof])
    m.grid(CLAY, P, P[..., :2]*1.6+P[..., 2:]*1.6, np.array([.50, .6, .8, .95, 1., .95, .9, .85, .8, .7, .4, .25])[:, None, None]*np.array([.70, .46, .32])*np.ones((12, 17, 3)), True)
    for z in (.10, .20): craft.rope(m, [(-2.22+.175*math.cos(a), 4.05+.175*math.sin(a), .875+z) for a in A_], .007, NEW, sides=4, tail=False)
    return m


MINE = None


def mine(S):
    A = Q.line((0, 0, 0), (0, 7, -.0), (2.5, 12, -.0), (8, 15.5, -.0), (14, 15.5, 0))
    B = Q.line((2.4, 11.8, 0), (-2.5, 15.5, 0), (-6.5, 21, 0))
    kw = dict(mat=ROCK, floor=ROCK, ribs=False, rough=.24, moss=0)
    joinA = 11.9
    piece("MineA", lambda: Q.gallery(A, 2.7, 1.35, [dict(side="l", s=joinA, w=2.3, h=2.2, kind="window", frame=False, depth=1.5, foot=True), dict(side="r", s=5.2, w=1.6, h=1.2, z=.35, kind="niche", depth=.7), dict(side="l", s=20.2, w=1.8, h=1.3, z=.3, kind="niche", depth=.8)], seed=5, fallen=((15.6, 17.6),), **kw)[0], big=True)
    B2 = Q.Path(np.array([B.at(np.array(s))[0] for s in np.linspace(1.6, B.L, 10)]))
    piece("MineB", lambda: Q.gallery(B2, 2.5, 1.35, [dict(side="r", s=4.4, w=1.5, h=1.1, z=.3, kind="niche", depth=.7)], seed=9, **kw)[0], big=True)
    piece("MineEnd", lambda: Q.cavern(2.6, 3.3, [dict(a=180, w=2.1, h=2.2)], 6, wild=.5, low=1.6, seg=16).add(Q.cavefloor(2.6, 4)), big=True)
    [site_dark(k) for k in ("MineA", "MineB", "MineEnd")]; piece("MineFace", mineface); piece("ClayWall", lambda: Q.claywall(2.7, 2.75, 3)); piece("OreVein", vein); piece("Grave", lambda: K.cairn(1.1, "boat", 7, 14, False, .36))
    piece("PropM", lambda: G.prop(2.12, 1.9, 2, True)); piece("PropM2", lambda: G.prop(2.12, 1.95, 7, True))
    piece("MineBeds", lambda: Q.rockface(Q.rockface(Q.rockface(Mesh(), A, 2.7, 1.35, .25, 10.4, 3, keep=((1, 4.3, 6.1),), wall_seed=5), A, 2.7, 1.35, 13.4, 21.2, 5, keep=((-1, 19.2, 21.2),), wall_seed=5), B2, 2.5, 1.35, 1.2, B2.L-.5, 7, keep=((1, 3.5, 5.3),), wall_seed=9), big=True)
    piece("MineMouth", lambda: K.wall(3.4, 3.2, .5, [dict(x=0, w=1.7, h=2.3)], near=True, seed=3, moss=.05, cap=False, side="out", ends=False))
    R = Space(S, "Mine", "The old mine", "low galleries that follow the ore, propped with crooked timber, to a clay wall covered with hand prints and what lies behind it", "store", "the dead miners", by="Kothringi", ambient=.055, tone=(.86, .95, 1.), tall=2.6, exposure=.7, zone=(-7.5, .5, 14, 22))
    piece("MineRoof", mineroof); R.put("MineRoof"); R.put("MineA"); R.put("MineB"); R.put("MineBeds"); R.put("MineMouth", 0, .05, 0, math.pi)
    p, a = A.frame(A.L)
    R.put("MineEnd", float(p[0])+2.35, float(p[1]), 0, 0); R.put("ClayWall", float(p[0])-.25, float(p[1]), 0, a-math.pi/2, "the clay wall with its prints")
    p2, a2 = B2.frame(B2.L)
    R.put("MineFace", *(p2+[.0, .0, 0]), a2-math.pi/2, "the working face")
    R.door("mine/in", 0, -.05, 0, 90, 1.7, 2.3, "seam", "out to the casting yard", partner="seam/mine/out")
    for i, s in enumerate((1.5, 4.0, 7.6, 14.2, 18.8)):
        q, y = A.frame(s)
        R.put("PropM" if i % 2 else "PropM2", *q, y-math.pi/2, "pit props")
    for s in (1.6, 6.6):
        q, y = B2.frame(s)
        R.put("PropM", *q, y-math.pi/2, "pit props")
    for s, side, P in ((5.2, "r", A), (20.2, "l", A), (4.4, "r", B2)):
        q, y = P.frame(s)
        n = np.array([-math.sin(y), math.cos(y)])*(1 if side == "l" else -1)
        R.put("OreVein", *(q[:2]+n*1.72), .95, math.atan2(n[1], n[0])-math.pi/2, "a vein of copper and tin")
    R.put("Grave", float(p[0])+3.1, float(p[1])+.9, 0, .6, "a miner's grave")
    for i, (P, s, side, pc, role, why, k) in enumerate(((A, 2.6, 1, "crate", "store", "ore, picked and washed", {}), (A, 6.4, 1, "rope coil", "store", "for the lower gallery", {}), (A, 9.6, -1, "tied sack", "store", "copper crystals", {}), (A, 6.2, -1, "store barrel", "container", "lamp oil", dict(owner="the chime-founder", contents="stores", lock=0)), (B2, 3.0, 1, "crate", "store", "tools", {}), (B2, 5.4, 1, "wicker basket", "store", "to carry ore", {}), (A, 13.2, -1, "wide jar", "store", "water", {}), (A, 19.6, -1, "tied sack", "store", "clay left over from the wall", {}), (A, 1.0, -1, "short firewood", "store", "wedges", {}), (A, 3.3, -1, "wicker basket", "store", "for ore", {}), (A, 8.6, 1, "crate", "store", "picks, worn out", {}), (A, 12.6, 1, "tied sack", "store", "tin sand", {}), (B2, 2.2, -1, "wide jar", "store", "water", {}), (B2, 7.2, -1, "crate", "store", "ore", {}), (B2, 7.6, 1, "tied sack", "store", "copper crystals", {}), (A, 14.8, 1, "rope coil", "store", "to lower the dead", {}))):
        q, y = P.frame(s)
        n = np.array([-math.sin(y), math.cos(y)])*side
        c = q[:2]+n*(1.25-site_size(pc)[1]/2-.16)
        R.stand(f"m{i}", pc, role, *c, math.degrees(math.atan2(-n[1], -n[0])), why, **k)
    R.stand("chest", "household chest", "container", float(p[0])+3.6, float(p[1])-1.0, 160, "the miners' own: silver ingots, gems and their axes", owner="the dead miners", contents="treasure", lock=3, must=True)
    R.goods("tools", "chest", "tools", "a pick, a shovel and an axe left on the lid", "axe|shovel|hammer", "few")
    for i, (P, s, k) in enumerate(((A, 2.9, "candle"), (A, 8.4, "candle"), (B2, 5.2, "candle"), (A, 19.4, "candle"), (A, 15.2, "candle"), (B2, 1.8, "candle"))):
        q, y = P.frame(s)
        n = np.array([-math.sin(y), math.cos(y)])*(1 if i % 2 == 0 else -1)
        c = q[:2]+n*(1.18 if k == "torch" else .882)
        R.fires.append(dict(id=f"t{i}", kind=k, fixture="built in", at=[*map(float, c), 1.12], **({"out": [float(-n[0]), float(-n[1])]} if k == "torch" else {}), light=True, why="the founder's own" if i < 3 else "for those behind the wall"))
    w, g_ = Mesh(), np.random.default_rng(17)
    for i, (P, s) in enumerate(((A, 2.9), (A, 8.4), (B2, 5.2), (A, 19.4), (A, 15.2), (B2, 1.8))):                    # each lamp has a shelf of rock let into the wall
        q, y = P.frame(s)
        n = np.array([-math.sin(y), math.cos(y)])*(1 if i % 2 == 0 else -1)
        c = q[:2]+n*1.14
        stones(w, [cuboid((*c, .97), (.62, .66, .10), y)], ROCK, .8, .035, .02)
        stones(w, [cuboid((*(c+n*.16), .50), (.40, .44, .48), y, top=1.35)], ROCK, .66, .05, .03)          # and what bears it
        DR.claylamp(w, (*(q[:2]+n*.99), 1.072), math.atan2(-n[1], -n[0]), .085); X_ = q[:2]+n*.95+np.array([math.cos(y), math.sin(y)])*.16; DR.wax(w, (*X_, 1.072), 2, i+70, .03)
    for P, a, b in ((A, 1.2, 11.), (A, 13, 21.5), (B2, 1., B2.L-.6)):                                                 # rock fallen from the walls along both feet
        for k in range(round((b-a)*3.2)):
            s = g_.uniform(a, b)
            q, y = P.frame(s)
            sd = g_.choice((-1, 1))
            n = np.array([-math.sin(y), math.cos(y)])*sd*g_.uniform(1.02, 1.34)
            r = g_.uniform(.10, .30)
            stones(w, [cuboid((*(q[:2]+n), -.06), (r*1.4, r, r*.8), g_.uniform(0, 3), lean=(g_.uniform(-.05, .05), 0), top=.8)], ROCK, g_.uniform(.55, .85), .05, .03, g_)
    for i, (P, s, sd) in enumerate(((A, 2.9, 1), (A, 8.4, -1), (B2, 5.2, 1), (A, 19.4, -1), (A, 15.2, 1), (B2, 1.8, -1))):      # the ore's green has run down the rock about each lamp, where the wet comes out
        q, y = P.frame(s); n = np.array([-math.sin(y), math.cos(y)])*sd; d = np.array([math.cos(y), math.sin(y)])
        for j in (0, 1, 5, 6):
            o = (-.64+.21*j); zz = 1.02+.30*math.sin(j*2.1+i); c = q[:2]+d*o+n*(1.38-.02*(j % 3))
            stones(w, [cuboid((*c, zz-.07), (.17+.05*(j % 3), .56, .10+.05*(j % 2)), y, lean=(g_.uniform(-.03, .03), g_.uniform(-.03, .03)))], ROCK, np.array([.36, .52, .41])*g_.uniform(.75, 1.05), .025, .02, g_)
    for s, sd in ((1.5, 1), (4.0, -1), (7.6, 1), (14.2, -1)):                                 # webs between the props and their lintels
        q, y = A.frame(s); n = np.array([-math.sin(y), math.cos(y), 0])*sd
        DR.web(w, q+n*.86+[0, 0, 2.06], -n, (0, 0, -1), .55, int(s*7))
    for P, s in ((B2, .15), (B2, .9), (A, 12.6), (A, 11.0)):                                  # broken rock lies where the two galleries were driven into one another
        q, y = P.frame(s); heap(w, (*(q[:2]+np.array([-math.sin(y), math.cos(y)])*(.85 if P is A else -.8)), 0), .75, .35, 15, np.random.default_rng(int(s*9)+3), (.10, .38), mat=ROCK, bevel=.05, col=np.array([.62, .59, .55]))
    piece("MineDress", w, big=True); R.put("MineDress")
    R.lights += [dict(id="day", kind="daylight", at=[0, .9, 1.7], radius=5., strength=.8, colour=[1., .75, .52], shadow=True, fixture="the mine's mouth"), dict(id="behind", kind="glow", at=[float(p[0])+2.6, float(p[1]), 2.2], radius=4., strength=.6, colour=[.55, .85, .75], shadow=False, fixture="fungus on the graves")]
    R.gives = [dict(kind="goods", what="copper and tin to dig"), dict(kind="treasure", what="the miners' chest behind the clay wall")]
    R.left += [dict(id="way", at="zone:A", why="room to swing a pick")]+[dict(id=f"w{q}", at="zone:A", wall=q, why="rock") for q in "nesw"]
    R.view("coming in", (.1, 1.95, 1.7), (.3, 9, 1.2), 18); R.view("where it forks", (.9, 8.6, 1.7), (2.2, 13.5, 1.2), 15); q, _ = A.frame(A.L-3.6)
    R.view("the clay wall", q+[0, .2, 1.65], p+[0, 0, 1.25], 22); R.view("behind the wall", (float(p[0])+.7, float(p[1])+.1, 1.6), (float(p[0])+4.4, float(p[1])-.1, .7), 16); q, _ = B2.frame(1.2)
    R.view("the working face", q+[0, 0, 1.7], p2+[0, 0, 1.1], 18)


def mineroof():
    """The rock over the place where two galleries meet: it closes what their two vaults leave open."""
    m = Mesh()
    X, Y = np.meshgrid(np.linspace(-3.2, 10., 12), np.linspace(6., 19., 12))
    Z = 2.9-.020*((X-2.4)**2+(Y-11.9)**2)*0+.16*wave(np.stack([X, Y, 0*X], -1), 1.6, 3)
    m.grid(ROCK, np.stack([X, Y, Z], -1), np.stack([X/3, Y/3], -1), .74, back=True)
    return m


def site_dark(k):
    """Old workings: five hundred years of lamp smoke on the rock."""
    from site_ import PIECES
    PIECES.then(k, lambda m: m.shade(lambda P, N: np.array([.66, .62, .56])*(1-.25*np.clip(P[:, 2:]-1.3, 0, 1))))


def site_size(p):
    from site_ import SIZES
    return SIZES[p]


def mineface():
    """The end of a gallery: cut rock with the ore in it."""
    m = Mesh()
    f = lambda x, z, d=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), .25*wave(np.stack(np.broadcast_arrays(np.asarray(x, float), 0., np.asarray(z, float)), -1), .8, 3)-.1, np.asarray(z, float)), -1)
    skin(m, ROCK, box(-1.6, -.1, 1.6, 2.95), f, .42, tint=lambda P, s, z: (.6+.16*wave(P, .8, 3))[:, None]*(1-np.exp(-((z-1.2-.35*s)/.32)**2)[:, None]*np.array([.70, -.25, .15])))
    heap(m, (0, -.7, 0), 1.0, .4, 18, np.random.default_rng(3), (.12, .4), mat=ROCK, bevel=.05)
    m.solid((0, .3, 1.4), (3.2, .5, 2.9))
    return m


def vein():
    """A seam of green ore in broken rock, .9 wide, its back at y = 0."""
    m, g = Mesh(), np.random.default_rng(6)
    C = [cuboid((g.uniform(-.62, .62), .05+.12*g.random(), g.uniform(-.42, .30)), (g.uniform(.14, .34), .26, g.uniform(.10, .26)), 0, lean=(g.uniform(-.05, .05), g.uniform(-.06, 0))) for _ in range(20)]
    k = g.random(20)[:, None] < .6
    stones(m, C, ROCK, np.where(k, np.array([[.34, .50, .38]]), np.array([[.62, .60, .56]]))*g.uniform(.8, 1.1, 20)[:, None], .03, .03, g)
    return m
