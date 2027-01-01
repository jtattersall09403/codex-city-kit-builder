"""The gallery and the cairn hall: behind the hall's door of chimes a round-vaulted gallery winds down about an open shaft, past the graves of the kings' singers,
to a cavern where cairns set with glass beads stand round a black pool. In one side the older Ayleid wall shows through. It opens again at a gate in a hillside."""
import math

import numpy as np

import ko_carve as V
import ko_deep as Q
import ko_dress as X
import ko_gear as G
import ko_green as L
import ko_metal as T
import ko_stone as K
from ko_base import CLAY, MOON, ROCK, STONE, Mesh, cuboid, heap, stones, tone, wave
import site_
from site_ import D, FOOT, LOW, Scene, Space, piece

A0, TURN, DROP, RS = 90., 420., 8., 3.7                   # where the gallery starts, how far it winds, how deep, the shaft's radius
W, WALL = 2.5, 1.7
PATH = Q.arc(RS+.62+W/2, A0, A0+TURN, 0., -DROP)
at = lambda a: PATH.L*(a-A0)/TURN
WINDOWS = [A0+35+45*i for i in range(9)]


def ground(x, y):
    n = .10*wave(np.stack([x, y, 0*x], -1), 4., 3)
    hill = 5.2*np.clip((y-1.2)/3.2, 0, 1)*np.exp(-(np.maximum(np.hypot(x, (y-14)*.8)-9, 0)/11)**2)
    front = np.clip((y-2.0)/.5, 0, 1)
    flat = np.clip((np.hypot(x, y+2)-4.5)/3, 0, 1)
    return .7+n*flat+np.where(np.abs(x) < 5, hill*np.where(y > 2.6, 1, front*0), hill)


def stubs():
    """Where candle stubs stand along the gallery: never where a grave's slab was thrown down."""
    return [s if all(abs(s-o) > 1.5 for o, _ in OPEN) else s+1.7 for s in (2.2, 6.4, 12.4, 16.0, 21.0, 26.2, 31.4, 35.0, 39.0)]


OPEN = []                                                  # the graves that robbers have opened: (metres along the way, height)


def models():
    holes = []
    OPEN.clear()
    for i, a in enumerate(WINDOWS):
        holes.append(dict(side="l", s=at(a), w=1.12, h=1.42, z=.66, kind="window", depth=.60))
    kinds = ("grave", "opened", "grave", "niche", "grave", "grave", "opened", "grave", "niche", "grave", "grave", "niche", "opened", "grave")
    for i, k in enumerate(kinds):
        s = 3.4+i*(PATH.L-6)/len(kinds)
        if k == "niche":
            holes.append(dict(side="r", s=s, w=.9, h=1.15, z=.62, kind=k, depth=.5))
            continue
        for row, (z, kk) in enumerate(((.28, k), (1.06, kinds[(i*5+3) % len(kinds)]))):            # two rows of graves, one over the other
            kk = "grave" if kk == "niche" else kk
            holes.append(dict(side="r", s=s+(.0 if row else .06), w=1.62, h=.60, z=z, kind="opened" if kk == "opened" and not row else "niche" if kk == "opened" else kk, square=True, cell=("hand", "tri0", "harp", "wind")[(i+row) % 4], depth=.78))
            if kk == "opened":
                OPEN.append((s, z))
    n = 5
    free = [v for v in np.arange(.5, PATH.L-.5, .02) if all(abs(v-q["s"]) > q["w"]/2+.16 for q in holes)]
    cuts = [0., *(float(min(free, key=lambda v: abs(v-PATH.L*j/n))) for j in range(1, n)), PATH.L]      # a joint goes where nothing is cut in either wall, or half of an opening is walled up by the next length
    for j in range(n):                                    # five lengths, each its own model, so that what is behind the walker is not drawn
        s0, s1 = cuts[j], cuts[j+1]
        part = Q.Part(PATH, s0, s1)
        piece(f"Gallery{j}", lambda part=part, s0=s0, s1=s1, j=j: Q.gallery(part, W, WALL, [dict(q, s=q["s"]-s0) for q in holes if s0+.0 <= q["s"] < s1], rib=2.2, seed=3, moss=.10, grain=1.4, stout=.20, out=.26, sill=('r', .27), ends=(j == 0, True))[0], big=True)
    top = [dict(a=a % 360, w=1.25, h=1.85, z=10.+PATH.at(at(a))[0][2]+.46, day=False) for a in WINDOWS]
    for j in range(n):                                    # a burial way: lamp smoke on its stone, darker overhead
        site_.PIECES.then(f"Gallery{j}", lambda m: m.shade(lambda P, N: np.array([.80, .74, .66])*(1-.22*np.clip(-N[:, 2:], 0, 1))))
    piece("Shaft", lambda: Q.shaft(RS, 13.4, top, seed=6, rings=4.4), big=True)
    site_.PIECES.then("Shaft", lambda m: m.shade(lambda P, N: np.array([.42, .52, .66])*(1-.35*np.clip((7-P[:, 2:])/7, 0, 1))))          # lit by nothing but the sky far over it
    piece("ShaftTop", lambda: K.corbel(RS, 13.3, 3.2, 6, side="in", eye=.9, seed=4))
    piece("ShaftFloor", lambda: Q.cavefloor(RS*1.02, 3, (0, 0, 2.7, .9)))
    piece("ChimeRail", rail)
    for k in range(3):
        piece(f"ChimeFall{k}", lambda k=k: fall(k), big=True)
    piece("EndWall", lambda: K.wall(3.2, 3.2, .5, [dict(x=0, w=1.7, h=2.6)], seed=3, moss=.05, cap=False))
    piece("ChimeDoor", lambda: T.gate(1.7, 2.55)); piece("Behind", behind)
    for i, (h, s, o) in enumerate(((3.1, "hive", False), (2.5, "cone", False), (2.7, "tower", False), (1.9, "boat", True), (1.7, "hive", True))):
        piece(f"Cairn{i}", lambda h=h, s=s, o=o, i=i: K.cairn(h, s, i, 110 if h > 2 else 60, o, .42), big=True)
    piece("Cavern", lambda: Q.cavern(10., 8.8, [dict(a=90, w=1.7, h=2.6), dict(a=-80, w=1.7, h=2.6), dict(a=180, w=3.4, h=3.1, square=True)], 5, wild=1.0, beads=0, eye=1.8), big=True)
    piece("CavernDress", caverndress, big=True)
    piece("CavernFloor", lambda: Q.cavefloor(10., 2, (-2.0, -.6, 3.3, .8), slabs=1.35), big=True)
    piece("Joint", lambda: Q.joint(4.6, 3.6, 4)[0])
    piece("OldWall", oldwall)
    for i, (p, r) in enumerate((("reaching", 1.0), ("singer", .85), ("drummer", .8), ("listening", 1.05))):
        piece(f"Figure{i}", lambda p=p: carved(p), big=True)
    piece("Reader", lambda: carved("reader"), big=True)
    piece("RingWall", lambda: ringwall())
    piece("Bier", lambda: G.bier(seed=1, lid="slid"))
    piece("BierShut", lambda: G.bier(seed=2, lid="shut"))
    piece("Lamp", lambda: T.lamp(1, 1.0)[0])
    piece("Strings2", lambda: T.curtain(1.7, 2.3, seed=8, torn=.35))
    piece("ShelfS", lambda: G.shelf(1.7, (.85, 1.35)))
    piece("Front", front, big=True)
    piece("Bank", bank, big=True)
    piece("PathMouth", lambda: K.way([(-7, -34), (-4.5, -22), (-1.2, -12), (0, -5), (0, 1.2)], 2.3, lambda x, y: float(ground(np.array([x], float), np.array([y], float))[0]), 6, ragged=.6))
    piece("Hoist", lambda: G.hoist(5.6, 2.6, 2, 3.4))
    piece("FaceStone", lambda: V.face_stone(2.3, "long", .40, 3)); piece("FaceStone2", lambda: V.face_stone(1.9, "beard", .60, 5))
    piece("Column", lambda: K.column(3.6, .36, 3)); piece("ColumnBroken", lambda: K.column(3.4, .36, 6, broken_=.5))
    piece("Menhir0", lambda: K.menhir(3.4, 1.05, .6, 2, (-.12, .1), "tri0"))
    piece("Menhir3", lambda: K.menhir(2.5, 1.05, .6, 5, (.24, .1), "wave0"))
    piece("StepsMouth", lambda: K.steps(4, 2.6, .16, .4, seed=6, cheeks=False))
    piece("Rubble", lambda: (lambda m: (heap(m, (0, 0, 0), 1.7, .5, 22, np.random.default_rng(3), (.16, .6)), m)[1])(Mesh()))


WAX = ((-1.55, 1.05), (1.45, 1.10), (-1.15, .55), (1.75, .35))


def mouthdress():
    """What is left before the tomb's gate: stubs of candles run together on flat stones."""
    m, g = Mesh(), np.random.default_rng(3)
    for i, (x, y) in enumerate(WAX):
        z = float(ground(np.array([x]), np.array([y]))[0])
        stones(m, [cuboid((x, y, z-.16), (.62, .40, .18), g.uniform(-.3, .3))], STONE, .85, .03, .01, g)
        X.wax(m, (x, y, z+.02), 6, i+60, .16)
    return m


def slab(w):
    m = Mesh()
    stones(m, [cuboid((0, 0, -.40), (w, w, .40), 0)], STONE, .9, .025, .004)
    m.solid((0, 0, -.2), (w, w, .4))
    return m


def behind():
    """What is seen through the bars of a wrought gate from inside: a yard and a half of the next vault, going into the dark. Its mouth is y = 0, it runs toward +y."""
    m, _ = Q.gallery(Q.line((0, 0, 0), (0, 2.2, 0)), 1.9, 1.7, ribs=False, seed=2)
    m.shade(lambda P, N: np.clip(.62-.28*P[:, 1], .04, 1))
    skin_ = [(-1., 2.15, -.1), (1., 2.15, -.1), (1., 2.15, 2.8), (-1., 2.15, 2.8)]
    m.quad(STONE, *skin_, None, .03)
    m.boxes, m.hulls = [], []
    return m


def carved(name, scale=1.25):
    """A figure of ko_sculpt.py at the size of those who cut it, a quarter over life."""
    import ko_sculpt
    m = Mesh()
    ko_sculpt.put(m, name, tall=None, col=np.array([.66, .68, .64]))
    if name != "reader":                                     # the rock they are half freed from: living rock, carved as a solid, its picks' work about them
        from lite import rock
        q = rock.carve({"reaching": 401, "singer": 402, "drummer": 403}.get(name, 404), [((0, .52, .75), (.74, .40, 1.15)), ((.25, .60, .45), (.62, .36, .80)), ((-.28, .58, .30), (.55, .40, .62)), ((0, .22, .02), (.66, .56, .24))], 1500, worn=.12, beds=(.36, .06, (.22, .05)), joints=[((1, .2, .3), .25, .03, .12), ((1, -.1, -.4), -.3, .025, .10)], rough=.04, moss=0., depth=.15, grid=80)
        for P, _, C_, N in (p for v in q.parts.values() for p in v):
            n = np.abs(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])).argmax(1)[:, None, None]; uv = np.stack([np.take_along_axis(P, np.array(w)[n].repeat(3, 1), 2)[..., 0] for w in ([1, 0, 0], [2, 2, 1])], -1)/2.2; l = np.asarray(C_).mean(-1, keepdims=True)
            m.tris(ROCK, P, uv, np.clip(.25+.75*l/max(float(np.percentile(l, 85)), 1e-6), .2, 1.)*np.array([.80, .84, .80]), np.nan_to_num(N))
    for k, L in m.parts.items():
        m.parts[k] = [(P*scale, U, C, N) for P, U, C, N in L]
    m.hull([(x*scale, y*scale, z*scale) for x in (-.32, .32) for y in (-.42, .3) for z in (0, 1.75)])
    return m


def rail():
    """Nine chimes on a bar hung across the vault, its foot over a walker's head."""
    q = T.rail(1.35, (.34, .58), 9, 3, False, beads=True)
    from ko_base import TIMBER, craft
    craft.member(q, (-1.0, 0, .035), (1.0, 0, .035), .075, .085, TIMBER, "beam1", arris=.008)      # the bar runs into the stone on both sides
    for s in (-.6, .6):
        T.wire(q, [(s, 0, .06), (s*.7, 0, .42)], .012, sides=4)
    return q


def fall(k):
    """One of the three great wires of the shaft with its rings of chimes, in the gallery's own metres."""
    m, a = Mesh(), k*2.1+.4
    x, y = 1.5*math.cos(a), 1.5*math.sin(a)
    T.wire(m, [(x*.6, y*.6, 6.2), (x, y, 0), (x, y, -6.4)], .022)
    for j in range(5):
        m.add(T.cluster(5+j % 3, 1.0+.25*((j+k) % 4), .26, k*7+j), (x, y, 3.2-2.2*j))
    return m


def oldwall():
    """A stand-in for the older people's white wall behind the joint: the held Ayleid pieces go here."""
    m, g = Mesh(), np.random.default_rng(4)
    C = [cuboid((-2.7+1.8*i+(.9 if j % 2 else 0), .3, -.1+.9*j), (1.78, .5, .88), 0) for j in range(5) for i in range(4)]
    for c in C:
        c[[0, 1, 4, 5], 1] -= g.uniform(0, .05)
    stones(m, C, MOON, np.array([.74, .80, .82])*g.uniform(.82, 1.04, len(C))[:, None], .03, .006, g)
    return m


def ringwall():
    """A length of fieldstone wall laid against the living rock, with three niches for urns."""
    return K.drum(9.1, 2.5, .5, holes=[dict(a=a, w=.85, h=1.05, z=.7) for a in (10, 22, 34)], a0=2, a1=42, side="in", seed=7, moss=.12, top=lambda a: 2.5+.3*np.sin(np.asarray(a)*.4), cap=True, foot=False, batter=0).add(
        K.drum(9.62, 2.2, .1, a0=2, a1=42, side="in", seed=9, moss=.0, cap=False, foot=False, solid=False))


def front():
    m = K.wall(8.4, 4.6, 1., [dict(x=0, w=1.7, h=2.6)], top=lambda x: 4.7-np.floor(np.abs(np.asarray(x))/.7)*.42, seed=12, near=True, bow=.5, moss=.55, glass=[(-3.7, 3.7, 1.5, 4.0, 110, 5)], off=[(-1.95, 1.75, .62), (1.95, 1.75, .62), (0, 3.45, .58)])
    for s, c in ((-1, "tri0"), (1, "tri2")):
        K.disc_cut(m, (s*1.95, -1.06, 1.75), (0, -1, 0), 1.0, c)
    K.disc_cut(m, (0, -1.12, 3.45), (0, -1, 0), .9, "hand")
    f = L.Face((-4.2, -.62, 0), (4.2, -.62, 0), (-4.2, -.62, 4.0), (4.2, -.62, 4.0))
    f.at = (lambda at: lambda s, h, d=0.: at(s, np.asarray(h)-np.floor(np.abs(np.asarray(s, float)-4.2)/.7)*.42*(np.asarray(h) > 2.6), d+.48*(1-((np.asarray(s, float)-4.2)/4.2)**2)))(f.at)
    L.climber.climb(m, f, 1.0, L.LOOK, high=2.9, wide=1.7, seed=4)
    L.climber.climb(m, f, 7.4, L.LOOK, high=2.4, wide=1.5, seed=9)
    L.climber.spill(m, f, 5.0, 7.6, L.LOOK, drop=1.1, seed=12)
    L.climber.spill(m, f, .8, 3.0, L.LOOK, drop=.9, seed=13)
    return m


def bank():
    """What holds the hillside: mossed rock breaking out of it, and the roots of the trees on top running down to the tomb's wall."""
    m, g = Mesh(), np.random.default_rng(14)
    h = lambda x, y: float(ground(np.array([x], float), np.array([y], float))[0])
    for i, (x, y, r) in enumerate(((-6.6, 2.5, 1.2), (-9.6, 2.7, 1.6), (6.7, 2.6, 1.1), (9.6, 2.7, 1.7), (12.9, 3.3, 1.3), (-12.9, 3.1, 1.2))):
        b = K.boulder(r, i+3, .9)
        b.shade(lambda P, N: np.where(N[:, 2:] > .30, np.array([.74, .88, .52]), 1.))
        m.add(b, (x, y, h(x, y)-r*.62), g.uniform(0, 6))
    class Slope(L.Face):                                     # the bank as a creeper reads it: along, down from its brow, and out of the ground
        def __init__(self, x0, wide):
            self.x0, self.L, self.H, self.out = x0, wide, 4.2, np.array([0, -1., 0])
        def at(self, s, up, d=0.):
            s, up, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(up, float), np.asarray(d, float))
            x, y = self.x0+s, 1.5+3.5*up/self.H
            return np.stack([x, y-d*.25, ground(x.ravel(), y.ravel()).reshape(x.shape)+d*.35], -1)
    for i, (x0, w) in enumerate(((-16., 3.6), (-12.8, 3.8), (-9.4, 3.2), (-6.9, 2.9), (4.0, 3.1), (6.8, 3.4), (9.9, 3.6), (13.2, 3.2))):
        L.climber.spill(m, Slope(x0, w), .1, w-.1, L.LOOK, drop=(2.6, 1.6, 3.2, 2.0)[i % 4], seed=i+50, back=.6)
        if i % 2:
            L.climber.climb(m, Slope(x0, w), w*.4, L.LOOK, high=2.2, wide=1.8, seed=i*2+70)
    for i, (x, y, r) in enumerate(((-5.2, 2.2, .55), (-7.9, 3.5, .8), (-8.4, 2.0, .5), (-11.2, 3.4, .9), (-10.9, 2.0, .6), (-14.4, 3.0, .9), (5.4, 2.4, .6), (8.2, 3.6, .9), (8.0, 2.0, .45), (11.2, 3.5, 1.0), (11.0, 2.2, .6), (14.6, 3.4, .9), (-6.0, 4.4, .6), (6.4, 4.5, .7), (-9.6, 4.8, .7), (10.2, 4.8, .7))):
        b = K.boulder(r, i+23, .8)                           # rock of every size breaks out of the slope, moss on its back
        b.shade(lambda P, N: np.where(N[:, 2:] > .35, np.array([.62, .80, .42]), .9))
        m.add(b, (x, y, h(x, y)-r*.45), g.uniform(0, 6))
    for i, (x0, w) in enumerate(((-15.4, 3.4), (-12.2, 3.6), (-8.8, 3.0), (-6.4, 2.4), (4.2, 2.6), (6.6, 3.2), (9.6, 3.4), (12.8, 3.0))):      # the great roots of the trees on the brow, gripping the slope, each forking as it goes
        L.over(m, Slope(x0, w), w*g.uniform(.3, .7), g.uniform(3.2, 4.6), (.17, .11, .20, .13)[i % 4], i*3+2, back=.5, fork=3, moss=.45, bounds=(-1.5, w+1.5, .0, 4.4))
    for i, (x, y, r) in enumerate(((-7.4, 3.3, 1.35), (-11.8, 2.9, 1.25), (7.0, 3.4, 1.4), (10.6, 2.8, 1.2), (-4.9, 3.7, .95), (4.9, 3.6, .9))):      # mossed ledges that stand out of the bank, the roots and moss of what grows on them hanging under the lip
        b = K.boulder(r, i+71, .42)
        b.shade(lambda P, N: np.where(N[:, 2:] > .25, np.array([.50, .68, .30]), .85))
        z_ = h(x, y)-.05
        m.add(b, (x, y, z_), g.uniform(-.3, .3))
        lip = [(x+u*r*.72, y-r*.74*math.sqrt(max(0., 1-(u*.8)**2)), z_+r*.16) for u in np.linspace(-1, 1, 5)+g.normal(0, .06, 5)]
        L.hanging(m, lip, (.25, .8), .016, i+5, 4)
        X.foot(m, [(x-r, y-r*.55), (x, y-r*.95), (x+r, y-r*.55)][::-1], i+11, z=h, big=.20)
    for i, x0 in enumerate(np.arange(-16.4, 15.5, 2.0)):     # low growth over the whole bank, so that no bare earth is left between the rocks
        if -6.2 < x0 < 4.0: continue
        L.climber.climb(m, Slope(x0, 2.6), 1.3, L.LOOK, high=2.4+.9*(i % 2), wide=2.5, seed=i+170)
        L.climber.spill(m, Slope(x0, 2.6), .05, 2.5, L.LOOK, drop=3.4-.8*(i % 2), seed=i+190, back=.5)
    for i, (x0, L_, r) in enumerate(((-13.9, 5.2, .25), (-8.1, 4.8, .28), (5.6, 5.0, .27), (11.2, 5.2, .24))): L.over(m, Slope(x0, 3.0), 1.5, L_, r, i*7+61, back=.6, fork=4, moss=.5, bounds=(-1.8, 4.8, .0, 4.4))
    class Brow(Slope):                                       # over the wall's head, from the brow down to its coping
        def at(self, s, up, d=0.):
            s, up, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(up, float), np.asarray(d, float))
            x, y = self.x0+s, 3.3+2.2*up/self.H
            return np.stack([x, y-d*.6, np.maximum(ground(x.ravel(), y.ravel()).reshape(x.shape), 2.2)+d*.7], -1)
    class Behind(Slope):                                     # the bare bank between the wall's head and the brow
        def at(self, s, up, d=0.):
            s, up, d = np.broadcast_arrays(np.asarray(s, float), np.asarray(up, float), np.asarray(d, float))
            x, y = self.x0+s, 2.72+2.1*up/self.H
            return np.stack([x, y-d*.75, ground(x.ravel(), y.ravel()).reshape(x.shape)+d*.6], -1)
    for i in range(6):
        L.climber.climb(m, Behind(-5.2+1.75*i, 2.0), 1.0, L.LOOK, high=2.3-.3*(i % 2), wide=1.9, seed=i+110)
    for i in range(16):                                      # stones that hold it
        x = -4.6+.62*i
        y = 3.0+.5*(i % 3)
        stones(m, [cuboid((x, y, h(x, y)-.18), (g.uniform(.4, .8), .5, g.uniform(.3, .5)), g.uniform(-.4, .4))], ROCK, .8*np.array([.9, 1., .75]), .08, .04, g)
    for i, (x0, s, L_, r) in enumerate(((-5.0, 1.1, 3.6, .17), (-3.2, .9, 2.9, .11), (2.4, 1.0, 3.3, .15), (3.6, 1.2, 3.9, .18))):      # roots of the trees above come over the wall's shoulders and grip it
        L.over(m, Brow(x0, 2.4), s, L_, r, i*5+40, back=.5, fork=3, moss=.5, bounds=(-1.2, 3.4, .0, 4.4))
    for i, (x0, w) in enumerate(((-4.8, 3.4), (-1.7, 3.4), (1.5, 3.5))):
        L.climber.spill(m, Brow(x0, w), .1, w-.1, L.LOOK, drop=2.4, seed=i+90, back=.6)
    return m


def caverndress():
    """Roots through the crown, the day over it, a wire of small bells across the roof, wax on the ledges and slabs to step on through the pool."""
    m, g = Mesh(), np.random.default_rng(6)
    X.day(m, lambda s, z: np.stack([s, z-1.6, 10.0+0*s], -1), 5.4, 5.2)
    A = np.linspace(0, math.tau, 8)[:-1]
    R_ = []                                                  # the crown has broken: beds of rock stick out round the hole, and roots and moss come over them
    for i in range(26):
        a, q, z = i*math.tau/26+g.uniform(-.1, .1), g.uniform(1.55, 2.25), g.uniform(8.3, 9.1)
        R_.append(cuboid((q*math.cos(a), q*math.sin(a), z), (g.uniform(.7, 1.5), g.uniform(.5, 1.0), g.uniform(.18, .42)), a, lean=(g.uniform(-.2, .2), g.uniform(-.2, .2)), top=g.uniform(.7, 1.)))
    stones(m, R_, ROCK, tone(g, 26, .55, .95), .05, .05, g)
    L.hanging(m, [(1.78*math.cos(a), 1.78*math.sin(a), 9.1) for a in np.linspace(0, math.tau, 13)[:-1]], (1.2, 3.6), .07, 3, 4)
    g2 = np.random.default_rng(31)
    for i in range(26):                                      # stone that has grown down from the roof, in families
        a, q = g2.uniform(0, math.tau), g2.uniform(1.8, 7.6)
        z = 2.6+6.2*math.sqrt(max(0, 1-(q/10.2)**2))-.1
        for j in range(int(g2.integers(1, 5))):
            x, y, L0, r0 = q*math.cos(a)+g2.normal(0, .35), q*math.sin(a)+g2.normal(0, .35), g2.uniform(.4, 1.9), g2.uniform(.09, .24)
            A_, T_ = np.linspace(0, math.tau, 10), np.linspace(0, 1, 7)
            P = np.array([[(x+r0*(1-t)**.75*(1+.16*math.sin(t*17+i))*math.cos(b)+.03*math.sin(t*5+j), y+r0*(1-t)**.75*(1+.16*math.sin(t*17+i))*math.sin(b), z+1.4-(L0+1.4)*t) for b in A_] for t in T_])
            m.grid(ROCK, P, np.stack(np.broadcast_arrays((A_*r0/4)[None], (T_*L0/4)[:, None]), -1), np.linspace(.42, .66, 7)[:, None]*(1+.25*np.sin(A_*3+i))[None]*np.ones((7, 10)))
            m.grid(ROCK, P, np.stack(np.broadcast_arrays((A_*r0/4)[None], (T_*L0/4)[:, None]), -1), np.linspace(.42, .66, 7)[:, None]*(1+.25*np.sin(A_*3+i))[None]*np.ones((7, 10)), back=True)
    L.hanging(m, [(5.2*math.cos(a+.3), 5.2*math.sin(a+.3), 8.6) for a in A[::2]], (.8, 2.2), .04, 9, 3)
    W_ = T.span((-8.2, 3.4, 4.6), (7.6, 4.6, 4.8), 1.0, 22)
    T.wire(m, W_, .02)
    for i in range(2, 21, 2):
        T.wire(m, [W_[i], W_[i]-[0, 0, .22+.1*(i % 3)]], .008, sides=3)
        m.add(T.bell(.13+.03*(i % 3), clapper=False, new=i % 4 > 0), W_[i]-[0, 0, .22+.1*(i % 3)])
    C = [cuboid((x, y, -.24), (g.uniform(.7, 1.05), g.uniform(.6, .85), .22), g.uniform(0, 3), top=.92) for x, y in ((1.35, -1.6), (.55, -2.5), (-.5, -3.2), (-1.7, -3.7), (-3.1, -3.6), (-4.3, -2.9), (-5.1, -1.9))]
    C = [np.asarray(c)+np.repeat(g.uniform(-.14, .14, (4, 3))*[1, 1, .25], 2, 0).reshape(4, 2, 3).transpose(1, 0, 2).reshape(8, 3) for c in C]
    stones(m, C, ROCK, tone(g, len(C), .55, .85), .06, .03, g)
    for q in C:
        m.hull(q)
    for i, (x, y, z) in enumerate(((3.0, .95, .84), (2.4, -.25, .84), (6.35, -.75, .06), (-3.4, 6.7, .92), (6.3, 1.2, .05))):
        X.wax(m, (x, y, z), 6, i, .13)
    return m


def build():
    models()
    S = Scene("deep", (200, 0), ground, title="The gallery and the cairn hall", hour="dusk")
    S.put("Front", 0, 2.4, .6, 0, "the gate in the hill")
    S.put("ChimeDoor", 0, 2.1, .66, 0, "the gate of the cairn hall", door="deep/mouth/out")
    S.doors.append(dict(id="mouth", slot="deep/mouth/out", building="Front", key="ChimeDoor", to="CairnHall", at=[0, 2.1, .66], turn=0., arrival=[0, .4, .7], w=1.7, h=2.6))
    S.put("Hoist", 3.6, 7.6, None, .5, "the hoist that let the dead down")
    S.put("Menhir0", -4.8, -1.4, None, .4, "a standing stone"); S.put("Menhir3", 5.2, -2.2, None, -.5, "a standing stone"); S.put("Menhir3", -8.4, -1.2, None, 1.2, "a standing stone")
    S.put("Cairn3", -8.4, -4.4, None, .8, "an opened cairn"); S.put("Cairn4", 8.6, .6, None, -.6, "an opened cairn"); S.put("Cairn1", 9.6, 7.6, None, 0, "a cairn on the slope")
    S.put("Column", -6.9, -7.6, None, .3, "a column for a cable"); S.put("ColumnBroken", 6.6, -8.2, None, 1.1, "a column, snapped")
    S.put("FaceStone", -6.6, .1, None, .35, "a face cut in a standing block"); S.put("FaceStone2", 7.2, -2.6, None, -.55, "a face cut in a standing block")
    S.put("Rubble", 3.9, 1.0, None, .3, "fallen stones")
    S.views = {"from the path": ((-.3, -14.6, 2.4), (.1, 3, 3.1), 24), "at the gate": ((2.6, -5.2, 2.4), (-.4, 2.4, 2.4), 22), "from the slope": ((15, -6, 6.4), (0, 4, 3), 28), "from the west": ((-13.5, -5.5, 2.6), (0, 3.4, 2.9), 26)}
    clear = [(-.5, y, 1.9) for y in range(-30, 3, 2)]+[(-15.5, 1.5, 3), (15, -6, 3), (2.6, -5.2, 2.5), (-3.5, -15.5, 3)]
    S.put("PathMouth", 0, 0, 0, 0, "the old path")
    piece("MouthDress", mouthdress); S.put("MouthDress", 0, 0, 0, 0, "wax and bowls left before the gate")
    for i, (x, y) in enumerate(WAX):
        for j, p in enumerate(X.wax(Mesh(), (x, y, S.g(x, y)+.02), 6, i+60, .16)[:3]):
            S.fires.append(dict(id=f"deep/wax{i}{j}", kind="candle", fixture="built in", at=[round(float(v), 3) for v in p], width=.035, high=.085, what="a light left for the dead"))
    S.grow(FOOT, [(x+.4*(i % 3), y) for i, (x, y) in enumerate([(s*(2.2+.55*j), 1.35-.10*j) for s in (-1, 1) for j in range(6)]+[(-4.8, -2.1), (5.2, -2.9), (-6.4, 2.6), (8.4, -.4), (-8.4, -5.2), (-7.3, -3.7), (4.3, .1)])], 5, clear)
    S.grow(LOW, [(x, y) for x in np.arange(-15, 16, 1.7) for y in np.arange(4.2, 20, 2.1) if abs(x-3.6) > 2.8 or abs(y-7.4) > 3], 6, clear)
    S.grow((("fern", .5, 1.2), ("leafy", .7, 1.4), ("fern", .6, 1.1), ("shrub", .8, 1.5)), [(x+.35*math.sin(x*7+y*3), y) for x in np.arange(-15, 15.5, .74) for y in np.arange(1.7, 6.6, .8) if (abs(x) > 4.7 or y > 4.6) and (abs(x-3.6) > 1.5 or y < 5.2)], 16, clear[:-4])
    S.put("Bank", 0, 0, 0, 0, "rock and roots in the bank")
    S.forest(12, 52, 80, 31, gaps=[(248, 284)], clear=clear+[(3.6, 8.2, 5.5), (0, 0, 9)])
    S.grow((("tree", 10., 13.),), [(-6.5, 8.6), (9.4, 13.5), (-1.6, 12.4), (-12.6, 7.5)], 8)
    for i, (k, x, y, h) in enumerate((("fern", -3.2, .9, .8), ("fern", 5.9, -.6, .7), ("shrub", 7.4, 4.4, 1.3), ("shrub", -8.6, 5.2, 1.4), ("leafy", -5.4, 1.6, 1.1), ("tree", -14, 12, 10), ("tree", 15, 16, 12), ("fern", 2.6, -2.9, .5))):
        S.plants.append(dict(id=f"deep/p{i}", kind=k, at=[x, y, S.g(x, y)], tall=h))
    mouth(S)
    gallery(S)
    cairns(S)
    return S


def mouth(S):
    Y = Space(S, "CairnMouth", "Before the gate in the hill", "a trodden place before a tomb's gate, where somebody still leaves a light", "ring", "the robbers", outdoors=(0, -2.2, S.g(0, -2.2)), zone=(-4.2, -2.6, 4.2, 3.2), tall=4.)
    Y.arrival = [0, -2.3, 0, 0]
    for i, (p, x, y, a, why) in enumerate((("rope coil", 2.5, 1.7, 0, "for the hoist"), ("crate", -2.4, 2.3, -60, "torches and oil"), ("tall jar", -3.1, 1.6, 0, "water"), ("wicker basket", 1.8, 2.6, 0, "beads, prised out"), ("tied sack", -1.7, 2.7, -90, "grave silver"))):
        Y.stand(f"s{i}", p, "store", x, y, a, why)
    Y.stand("chest", "small chest", "container", 2.6, .2, 150, "the watcher's own things", owner="the robbers", contents="household", lock=1)
    Y.goods("gifts", "chest", "offerings", "candles, bowls and purple flowers on the lid", "candle|mountain flower purple|bowl|glazed bowl|mountain flower purple|candle", "full")
    Y.left += [dict(id="way", at="zone:A", why="the way to the gate")]


def gallery(S):
    R = Space(S, "ChimeGallery", "The chime gallery", "a vaulted way that winds down round a shaft hung with chimes, the singers' graves on its outer side", "ring", "the dead", ambient=.045, tone=(.72, .86, 1.), tall=3., exposure=.8, zone=(-7, -7, 7, 7))
    for j in range(5):
        R.put(f"Gallery{j}")
    R.put("Shaft", 0, 0, -10.); R.put("ShaftTop", 0, 0, -10.); R.put("ShaftFloor", 0, 0, -9.9)
    for i in range(9):
        p, a = PATH.frame(2.4+i*(PATH.L-4)/9)
        R.put("ChimeRail", *(p+[0, 0, 2.74]), a+math.pi/2+(math.pi if i % 2 else 0), "chimes hung across the way")
    for k in range(3):
        R.put(f"ChimeFall{k}")
    R.water = [-3.9, -3.9, 3.9, 3.9, -10.05]
    for s, slot, to, says, f in ((0., "top", "RoyalHall", "up into the royal hall", 0), (PATH.L, "low", "CairnHall", "on into the cairn hall", 1)):
        p, a = PATH.frame(s)
        d = np.array([math.cos(a), math.sin(a), 0])*(-1 if not f else 1)
        R.put("EndWall", *(p+d*.16), a+math.pi/2 if not f else a-math.pi/2+math.pi)
        R.door(f"gallery/{slot}", *(p+d*.02), math.degrees(a)+(180 if f else 0), 1.7, 2.6, to, says, leaf="ChimeDoor", partner="hill/deep/out" if not f else "deep/cairns/in")
    R._refs[-1]["at"], R._refs[-3]["at"] = R._refs[-1]["at"], R._refs[-3]["at"]
    for r in (R._refs[-1], R._refs[-3]):                    # the wrought leaf is hung by its middle
        d_ = next(q for q in R.doors if q["slot"].endswith("low" if r is R._refs[-1] else "top"))
        r["at"] = tuple(d_["position"][:3])
    for s, k in ((0., -1), (PATH.L, 1)):
        p, a = PATH.frame(s)
        R.put("Behind", *(p+np.array([math.cos(a), math.sin(a), 0])*k*.42), a-math.pi/2+(math.pi if k < 0 else 0), "what lies past the bars")
    for i, a in enumerate(WINDOWS[1::2]):                    # the shaft's cold day, thrown in at every other window
        R.lights.append(dict(id=f"cold{i}", kind="glow", at=[float(v) for v in (4.7*math.cos(a*D), 4.7*math.sin(a*D), float(PATH.at(at(a))[0][2])+1.4)], radius=3., strength=1.0, colour=[.42, .66, 1.], shadow=False, fixture="day from the shaft"))
    for i, a in enumerate((A0+14, A0+72, A0+128, A0+190, A0+252, A0+318, A0+372, A0+404)):
        p, y = PATH.frame(at(a))
        n = np.array([math.sin(y), -math.cos(y)])
        q = p[:2]+n*(W/2-.12)
        R.fires.append(dict(id=f"torch{i}", kind="candle", fixture="built in", at=[*map(float, q), float(p[2]+1.02)], light=True, why="the robbers' torches mark how far they have come" if i < 3 else "left burning by the last who went down"))
    R.lights += [dict(id="day", kind="daylight", at=[0, 0, 5.2], radius=9., strength=1.5, colour=[.72, .86, 1.], shadow=True, fixture="the eye of the shaft"), dict(id="low", kind="glow", at=[0, 0, -7.6], radius=5., strength=.6, colour=[.35, .75, .85], shadow=False, fixture="the water at the foot")]
    for i, (s, p, side, why, role, k) in enumerate(((3.0, "painted urn", -1, "a singer's ashes", "store", {}), (10.2, "wide jar", 1, "lamp oil", "store", {}), (17.4, "small crate", -1, "a robber's own share, hidden from the others", "store", {}), (23.6, "tied sack", 1, "chimes cut down for their copper", "store", {}),
                                                 (29.8, "rope coil", -1, "enough to reach the shaft's foot", "store", {}), (36.1, "painted urn", -1, "a singer's ashes", "store", {}), (14.0, "rope coil", 1, "left when they ran", "store", {}), (39.2, "wide jar", 1, "water", "store", {}))):
        p0, y = PATH.frame(s)
        n = np.array([-math.sin(y), math.cos(y)])*side
        q = p0[:2]+n*(W/2-site_size(p)[1]/2-.20)
        z = float(p0[2])+(.26 if role == 'store' else .17)                                # the way slopes: what stands in it stands on a levelled slab
        w, d, _ = site_size(p)
        key = piece(f"Slab{round(max(w, d)*10)}", lambda: slab(max(w, d)+.14))
        R.put(key, *q, z, math.atan2(n[1], n[0]), "a levelled slab")
        R.stand(f"g{i}", p, role, *q, math.degrees(math.atan2(-n[1], -n[0])), why, z=z, **k)
    for i, s in enumerate((3.4+3*(PATH.L-6)/14, 3.4+8*(PATH.L-6)/14, 3.4+11*(PATH.L-6)/14)):
        p, y = PATH.frame(s)
        n = np.array([math.sin(y), -math.cos(y)])
        q = p[:2]+n*(W/2+.24)
        R.spot(f"niche{i}", "top", *q, p[2]+.62, math.atan2(-n[1], -n[0])-math.pi/2, (.78, .42, .9), True)
        R.goods(f"gift{i}", f"niche{i}", "offerings", "a skull, a bone flute and a garnet" if i != 1 else "a burial mask and candles", "skull|saxhleel bone flute|gem garnet" if i != 1 else "kothringi burial mask|candle|candle", "few")
    for i, (s, z) in enumerate(OPEN):
        p, y = PATH.frame(s)
        n = np.array([math.sin(y), -math.cos(y)])
        q = p[:2]+n*(W/2+.36)
        R.spot(f"open{i}", "top", *q, p[2]+z, math.atan2(-n[1], -n[0])-math.pi/2, (1.5, .6, .5), True)
        R.goods(f"bones{i}", f"open{i}", "offerings", ("a skull, a mask and beads", "a skull and a bowl", "a flute, a skull and a jug")[i % 3], ("skull|kothringi burial mask|gem garnet|gem amethyst|glazed bowl|candle", "skull|glazed bowl|bowl|gem sapphire|candle|saxhleel bone flute", "saxhleel bone flute|skull|ewer|glazed bowl|book: Rhymes and Chimes")[i % 3], "full")
    w = Mesh()
    for i, s in enumerate(stubs()):
        p, y = PATH.frame(s)
        n = np.array([math.sin(y), -math.cos(y)])
        X.wax(w, (*(p[:2]+n*(W/2-.14)), float(p[2])+.03), 6, i, .11)
    for a in (A0+14, A0+72, A0+128, A0+190, A0+252, A0+318, A0+372, A0+404):              # each lamp: a bowl of clay on a stone let into the wall
        p, y = PATH.frame(at(a))
        n = np.array([math.sin(y), -math.cos(y)])
        q = p[:2]+n*(W/2-.12)
        stones(w, [cuboid((*(p[:2]+n*(W/2+.20)), float(p[2])+.80), (.34, .80, .12), y, top=1.04)], STONE, .8, .025, .006)
        w.lathe(CLAY, (*q, float(p[2])+.92), [(.0, 0), (.06, .005), (.10, .035), (.105, .055)], 10, .55)
        w.lathe(CLAY, (*q, float(p[2])+.925), [(.0, .032), (.092, .036)], 10, .22)
    for i, s in enumerate((3.2, 9.0, 14.5, 19.5, 24.0, 30.0, 34.5, 38.0)):
        p, y = PATH.frame(s)
        L.hanging(w, [p+[0, 0, WALL+W/2+.14], p+[.4*math.cos(y), .4*math.sin(y), WALL+W/2+.10]], (.45, .9), .026, i, 5)
    for i, s in enumerate(stubs()):
        p, y = PATH.frame(s)
        n = np.array([math.sin(y), -math.cos(y)])
        R.flames((*(p[:2]+n*(W/2-.14)), float(p[2])+.03), 6, i, .11, few=2)
    for i, s in enumerate(np.arange(1.2, PATH.L-1, 1.1)):     # what has blown and washed down, and ferns under the windows where day comes in
        p, y = PATH.frame(s)
        X.litter(w, (*p[:2], float(p[2])+.02), 1.5, 1.2, 12, i)
    for i, a in enumerate(WINDOWS):
        p, y = PATH.frame(at(a)+.35)
        n = np.array([-math.sin(y), math.cos(y)])
        X.sprout(w, (*(p[:2]+n*(W/2-.06)), float(p[2])), .36, i, tuple(-n))
    piece("GalleryDress", w, big=True); R.put("GalleryDress")
    R.left += [dict(id="way", at="zone:A", why="a way down for people carrying the dead"), *[dict(id=f"w{q}", at="zone:A", wall=q, why="graves and windows") for q in "nesw"]]
    R.gives = [dict(kind="treasure", what="the robber's hidden crate"), dict(kind="treasure", what="the opened graves' masks")]
    p, y = PATH.frame(1.6)
    q, _ = PATH.frame(8.6)
    R.view("coming in", p+[0, 0, 1.7], q+[0, 0, 1.4], 18)
    p, y = PATH.frame(15.1)
    q, y2 = PATH.frame(18.9)
    q = q+[-.75*math.sin(y2), .75*math.cos(y2), 0]
    R.view("half way down", p+[.42*math.sin(y), -.42*math.cos(y), 1.7], q+[0, 0, 1.25], 17)
    a = WINDOWS[2]*D
    z = float(PATH.at(at(WINDOWS[2]))[0][2])
    R.view("out of a window into the shaft", (3.3*math.cos(a), 3.3*math.sin(a), z+1.5), (-2.4*math.cos(a), -2.4*math.sin(a), z-1.4), 15)
    R.view("up the shaft", (2.2*math.cos(1.), 2.2*math.sin(1.), -8.4), (-.8, -.5, -2), 14)
    p, y = PATH.frame(PATH.L-1.2)
    q, _ = PATH.frame(PATH.L-7)
    R.view("back up from the foot", p+[0, 0, 1.7], q+[0, 0, 1.6], 17)


def site_size(p):
    from site_ import SIZES
    return SIZES[p]


def cairns(S):
    R = Space(S, "CairnHall", "The cairn hall", "a cavern of bead-set cairns round a black pool, with singers of pale stone leaning out of its walls", "ring", "the dead", ambient=.075, tone=(.70, .88, 1.), tall=6., exposure=1., zone=(-8.6, -8.6, 8.6, 8.6))
    R.put("Cavern"); R.put("CavernDress"); R.put("CavernFloor"); R.put("Joint", -9.6, 0, 0, math.pi/2); R.put("OldWall", -10.6, 0, 0, math.pi/2)
    R.put("RingWall"); R.put("Rubble", -8.7, .9, -.02, .6, "what fell when the wall split"); R.put("Rubble", -8.5, -1.5, -.06, 2.3, "what fell when the wall split")
    R.water = [-6.2, -4.8, 2.2, 3.6, -.12]
    for k, x, y, a in (("Cairn0", -2.0, -.6, .4), ("Cairn1", 4.6, 3.6, 0), ("Cairn2", -5.6, 5.0, 1.), ("Cairn3", 5.2, -4.2, .8), ("Cairn4", 5.4, 5.6, 2.4), ("Cairn2", -6.0, -5.2, 2.), ("Cairn1", -2.4, -7.0, 1.)):
        R.put(k, x, y, -.55 if k == "Cairn0" else -.02, a, "a cairn")
    for i, a in enumerate((73, 128, -122, -36)):
        R.put(f"Figure{i}", 8.55*math.cos(a*D), 8.55*math.sin(a*D), .05, a*D-math.pi/2, "a figure half out of the rock")
    R.put("Reader", 7.0, .4, .05, -math.pi/2, "the finished statue, a book in her lap")
    R.put("Bier", 3.0, .2, .02, .35, "a headman's coffin, its lid slid"); R.put("BierShut", -3.4, 7.3, .1, 1.3, "a coffin")
    piece("LampWire", lambda: (lambda m: (T.wire(m, [(0, 0, 0), (0, 0, 4.6)], .009, sides=4), m)[1])(Mesh())); R.put("LampWire", 2.4, -2.2, 3.4, 0, "the lamp's wire, up to the rock"); R.put("Lamp", 2.4, -2.2, 3.4); R.put("Strings2", .1, 8.6, 2.9, 0, "a torn curtain of beads")
    for slot, a, to, says, partner in (("mouth", -80, "deep", "out to the hillside", "deep/mouth/out"), ("cairns", 90, "ChimeGallery", "up the chime gallery", "deep/gallery/low")):
        x, y = 10.05*math.cos(a*D), 10.05*math.sin(a*D)
        R.door(f"{slot}/in", x, y, 0, a+180, 1.7, 2.6, to, says, leaf="ChimeDoor", partner=partner)
        R._refs[-1]["at"] = (x, y, 0.)
        R.put("Behind", x+.45*math.cos(a*D), y+.45*math.sin(a*D), 0, a*D-math.pi/2, "what lies past the bars")
    R.lights += [dict(id="eye", kind="daylight", at=[.3, .2, 7.4], radius=13., strength=1.5, colour=[.86, .94, 1.], shadow=True, fixture="the crack in the crown"), dict(id="old", kind="glow", at=[-9.75, 0, 1.6], radius=6., strength=.8, colour=[.35, .80, 1.], shadow=True, fixture="light of the older people's stones, through the split"), dict(id="pool", kind="glow", at=[-3.6, 1.6, .7], radius=4., strength=.35, colour=[.35, .70, .85], shadow=False, fixture="the pool")]
    R.fires += [dict(id="lamp", kind="candle", fixture="ARGKoLamp", at=[2.4, -2.2, 2.45], light=True, why="a copper lamp the robbers have filled"), dict(id="t1", kind="torch", fixture="built in", at=[-1.9, 8.8, 2.0], light=True, why="beside the way up"), dict(id="t2", kind="torch", fixture="built in", at=[3.2, -8.4, 2.0], light=True, why="beside the way out"),
                dict(id="c1", kind="candle", fixture="held", at=[6.35, -.7, .35], light=True, why="somebody still brings her one"), dict(id="t3", kind="torch", fixture="built in", at=[-6.9, 5.6, 2.1], light=True, why="stuck in the rock by the robbers")]
    for i, (p, x, y, a, why, role, k) in enumerate((("household chest", 6.4, -2.2, 160, "what the robbers have from the opened cairn", "container", dict(owner="the robbers", contents="loot", lock=3, must=True)), ("tied sack", 5.9, -6.0, 120, "silver and glass", "store", {}), ("crate", 4.4, -6.4, 100, "picks and bars", "store", {}), ("rope coil", 3.4, -5.2, 0, "to bring it up", "store", {}), ("wide jar", 2.4, 7.4, -90, "ashes", "store", {}), ("painted urn", -1.4, 7.6, -90, "ashes", "store", {}),
                                                 ("painted urn", 5.9, 1.6, 200, "ashes", "store", {}), ("sleeping pallet", 3.6, -3.0, 0, "a robber keeps the night here", "bed", {}), ("great urn", -6.6, 2.6, -20, "the ashes of a whole house", "store", {}), ("tall jar", -7.0, -3.0, 20, "oil for the dead", "store", {}))):
        R.stand(f"c{i}", p, role, x, y, a, why, z=0., **k)
    R.spot("lap", "top", 7.0-.45, .4, .98, math.pi/2, (.30, .30, .4), True); R.spot("bier", "top", 3.0, .2, .84, .35, (1.6, .6, .5), True)
    for i, a in enumerate((10, 22, 34)):
        R.spot(f"n{i}", "top", 9.35*math.cos(a*D), 9.35*math.sin(a*D), .70, a*D+math.pi/2, (.7, .36, .9), True)
        R.goods(f"urns{i}", f"n{i}", "offerings", ("a mask and a skull", "a bone flute and glass", "candles and a shell")[i], ("kothringi burial mask|skull", "saxhleel bone flute|gem amethyst|gem garnet", "candle|shell|candle")[i], "few")
    R.goods("book", "lap", "offerings", "a spell book open in her lap", "book", "few")
    R.goods("headman", "bier", "offerings", "a shield and a headdress on the slab, a skull between them", "kothringi wheel shield|kothringi headdress|skull", "few")
    R.left += [dict(id="open", at="zone:A", why="mourners walked round the cairns"), *[dict(id=f"w{q}", at="zone:A", wall=q, why="living rock, with figures cut in it") for q in "nesw"]]
    for i, q in enumerate(((3.0, .95, .84), (2.4, -.25, .84), (6.35, -.75, .06), (-3.4, 6.7, .92), (6.3, 1.2, .05))):
        R.flames(q, 6, i, .13, lit=i in (0, 3), few=3)
    R.gives = [dict(kind="treasure", what="the chest, the headman's shield"), dict(kind="knowledge", what="the book in the statue's lap")]
    for i, a in enumerate((73, 128, -122, -36)):
        R.fires.append(dict(id=f"f{i}", kind="candle", fixture="held", at=[7.3*math.cos((a+9)*D), 7.3*math.sin((a+9)*D), .05], light=True, why="set down before the carved singer"))
    R.view("a singer in the rock", (1.5, 4.6, 1.7), (8.4*math.cos(73*D), 8.4*math.sin(73*D), 1.4), 26)
    R.view("from the way out", (1.4, -8.6, 1.8), (-.8, 1.5, 3.0), 16); R.view("across the pool", (3.2, 5.6, 1.8), (-6, -1.6, 1.4), 18); R.view("the older wall", (-6.2, .8, 1.7), (-9.6, -.2, 1.6), 20); R.view("the finished statue", (4.6, 1.7, 1.7), (7.3, .1, 1.1), 24); R.view("from the way up", (.2, 8.2, 1.9), (.4, -3, 1.3), 16)
