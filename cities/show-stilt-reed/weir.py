"""Scene 1: the Riverbacks' weir. One fishing work from bank to bank: a wattle weir, a fish-maze that winds in under a house on one post, a low round-backed house over its own pool."""
import base  # noqa: F401
from base import *  # noqa: F403

W = RIVER
WEIR = House(W, back(6, 9.6, 1.8), [Door(0, 1.2), Win(2, 1.5), Win(2, 4.6), Win(6, 3.0)], roof="back", over=1.1, high=2.1, gables=(0, 4), pitch=.62, seed=3, hatch=(-2.75, -.5, -1.7, 1.75), smoke=True)
POST = House(W, square(3.6, 4.2), [Door(0, 1.8), Win(1, 2.1), Win(3, 2.1), Win(2, 1.8)], roof="flare", over=.75, pitch=1.15, seed=5, high=2.4, coat=1.7, hatch=(-.42, .28, .62, 1.02))
H0, H1 = 2.2, 4.6
AT = (-7., 3.)               # the round-backed house
MID = (1.4, 2.4)             # the maze's heart, under the house on its post


def ground(x, y):
    bend = 1.4*np.sin(y*.09)
    d = np.abs(x-bend)
    z = np.interp(d, [0, 9, 13, 16.5, 19, 24, 40], [-2.4, -2.2, -1.5, -.25, 1.3, 2.05, 2.5])
    return z+.12*np.sin(x*.7+y*.4)+.08*np.sin(y*1.3-x*.5)


def build():
    s = Site("weir")
    g = lambda x, y: float(ground(x, y))
    dk = lambda name, w, l, x, y, z, **k: (s.put(name, lambda: frame.deck(w, l, who=W, **k), (x, y, z), 0, f"deck {name}"))
    legs = lambda name, pts, z, **k: s.put(name, lambda: frame.piles(pts, g, W, 0., top=z-.26, **k), (0, 0, 0), 0, f"legs {name}")
    # the house over its pool
    s.put("WeirHouse", lambda: outside(WEIR), (*AT, H0), 0, "the weir-keepers' house", kind="building")
    s.put("WeirPool", lambda: water.pool(WEIR.plan, 1.1, 1.7, W, gap=2, high=H0-.2, seed=3, lay=.16, woven=True), (*AT, 0), 0, "the pool under the house", kind="building")
    s.put("SmokeCap", lambda: smokecap(W, 1.1), (AT[0], AT[1]+1.4, H0+4.02), 0, "smoke cap")
    d = WEIR.doors()[0][1]
    s.door("weir/house", "WeirHouse", "LeafRiver", lambda: leaf(W), (AT[0]+d[0], AT[1]+d[1], H0+.01), d[3], "the weir-keepers' door")
    for y, n in ((-1.8-.62, 1), (7.8+.5, 2)):
        s.put(f"Chimes{n}", lambda n=n: water.chimes(1.3, 9, n, (.18, .5)), (AT[0]+(1.15 if n == 1 else 0), y+(.16 if n == 1 else -.16), H0+(1.98 if n == 1 else 2.4)), 0, "chimes under the gable")
    # its front deck, the smoke racks, the way to both banks
    dk("DeckFront", 7.2, 4.8, -7, -4.2, H0, edges="sw", gaps=[("s", 2.6, 4.2), ("w", 1.4, 3.4)], seed=1)
    legs("LegsFront", [(-10.3, -6.3), (-7, -6.3), (-3.7, -6.3), (-10.3, -2.2), (-3.7, -2.2)], H0)
    s.put("RackSmoke", lambda: water.rack(2.6, 2.0, W, seed=1, kinds=[("fish", 1), ("fish", 4), ("fish", 2), ("gourd", 0), ("gourd", 1), ("fish", 1), ("fish", 0)]), (-9.03, -5.75, H0), 0, "the smoke rack")
    s.put("HearthOut", lambda: gear.hearth(1.1, .9, W, spit=False, seed=2), (-8.7, -4.9, H0), 0, "the smoke fire")
    s.put("BenchFish", lambda: gear.bench_(1.9, .65, .86, W, "fish"), (-4.4, -5.6, H0), math.pi/2, "the cutting bench")
    s.put("LampFront", lambda: gear.lamp(W, "post"), (-3.9, -2.35, H0), math.pi, "lamp by the house")
    for i, x in enumerate((-19.9, -15.4)):
        s.put("Walk48b", lambda: frame.walk(4.8, 1.8, W, "s", seed=2), (x, -4.2, H0), 0, f"way to the west bank {i}")
    legs("LegsWest", [(-15.3, -4.9), (-15.3, -3.5), (-19.4, -4.9), (-19.4, -3.5)], H0)
    s.put("Walk48", lambda: frame.walk(4.8, 1.8, W, "s", seed=1), (-3.4, -4.2, H0), 0, "way to the stair")
    dk("Deck24", 2.4, 2.4, 2.6, -4.2, H0, edges="s", seed=2)
    legs("LegsStair", [(1.6, -5.2), (3.6, -5.2), (1.6, -3.2), (3.6, -3.2)], H0)
    s.put("Stair24", lambda: frame.stair(2.4, who=W, w=1.2), (2.6, -3.0, H0), math.pi/2, "stair to the house on the post")
    for i, x in enumerate((3.8, 8.6, 13.4)):
        s.put("Walk48", lambda: frame.walk(4.8, 1.8, W, "s", seed=1), (x, -4.2, H0), 0, f"way to the east bank {i}")
    s.put("Walk24", lambda: frame.walk(2.4, 1.8, W, "", seed=3), (18.2, -4.2, H0), 0, "way to the east bank, its end")
    legs("LegsEast", [(x, y) for x in (8.6, 13.4, 18.3) for y in (-4.9, -3.5)], H0)
    # the house on one post, in the middle of the maze
    s.put("PostHouse", lambda: outside(POST), (MID[0]+.4, MID[1]+.7, H1), 0, "the house on the post", kind="building")
    dk("DeckPost", 6.0, 6.0, MID[0]+.4, MID[1], H1, edges="nesw", gaps=[("s", 2.9, 4.5)], seed=4)
    d = POST.doors()[0][1]
    s.door("weir/post", "PostHouse", "LeafRiver", lambda: leaf(W), (MID[0]+.4+d[0], MID[1]+.7+d[1], H1+.01), d[3], "the door of the house on the post", out=.95)

    def trunk():
        m = mesh.Mesh()
        x, y = MID[0]+.4, MID[1]
        a, b = V(x, y, g(x, y)-.8), V(x, y, H1-.3)
        works.pole(m, a, b, .46, W.wood, tide=.4, sides=12, taper=.86, caps=(False, False), seed=4)
        for i in range(8):          # raking arms from one crotch, bound to the trunk
            t = i*math.pi/4+.2
            e = V(x+2.55*math.cos(t), y+2.55*math.sin(t), H1-.22)
            works.pole(m, V(x+.25*math.cos(t), y+.25*math.sin(t), H1-2.35), e, .13, W.wood, sides=8, seed=i, taper=.8, caps=(False, False))
        for z, r_, n in ((H1-2.05, .50, 7), (H1-2.72, .425, 6), (1.05, .44, 6)):          # rope, wound: one line from its first turn to its last
            house.lash(m, V(x, y, z), r_, n, .030, .95, int(z*10))
        m.hull([p+V(dx, dy, 0) for p in (a, b) for dx in (-.4, .4) for dy in (-.4, .4)])
        return m
    s.put("OnePost", trunk, (0, 0, 0), 0, "the one post", kind="building")
    lines = water.maze(1.9, 6.0, 1.75, start=-.55, low=.18, high=1.55)
    for i, (line, z0, z1) in enumerate(lines):
        s.put(f"Maze{i}", lambda line=line, z0=z0, z1=z1, i=i: water.weir(line, z0, -2.7, W, i, z1, every=.92), (MID[0]+.4, MID[1], 0), 0, f"the fish-maze {i}")
        if i % 2 == 1 or i > len(lines)-4:
            s.put(f"MazeWay{i}", lambda line=line, z0=z0, z1=z1, i=i: water.crown(line, z0, z1, W, seed=i), (MID[0]+.4, MID[1], 0), 0, f"plank way on the maze {i}")
    # the weir itself, bank to bank
    ends = [(-17.6, 1.4), (-10.1, 1.8)], [(7.0, -.6), (12.2, .2), (17.8, 1.0)]
    k = 0
    for run in ends:
        for a, b in zip(run, run[1:]):
            n = max(1, round(math.dist(a, b)/3.9))
            for i in range(n):
                p, q = (tuple(np.add(a, np.subtract(b, a)*t)) for t in (i/n, (i+1)/n))
                s.put(f"Weir{k}", lambda p=p, q=q, k=k: water.weir([p, q], .75, -2.7, W, k+20), (0, 0, 0), 0, f"the weir {k}")
                k += 1
    # east: the mending roof, the nets
    dk("DeckMend", 4.8, 4.8, 12, -.9, H0, edges="ne", gaps=[("n", 1.6, 3.2)], seed=6)
    legs("LegsMend", [(9.9, -3.0), (14.1, -3.0), (9.9, 1.2), (14.1, 1.2)], H0)
    s.put("MendRoof", lambda: house.shelter(4.2, 4.2, 2.40, W, "cone", 2, .72), (12, -.9, H0), 0, "the mending roof", kind="building")
    s.put("NetDry", lambda: water.net([(9.6, 1.5, 4.3), (14.2, 1.5, 4.4), (14.8, 6.6, 3.0), (9.4, 6.8, 2.9)], .8, .5, .010), (0, 0, 0), 0, "a net drying")
    s.put("NetPoles", lambda: base.many([lambda m, p=p: frame.pile(m, p[0], p[1], p[2], g(p[0], p[1]), .075, W, seed=int(p[0])) for p in ((14.8, 6.6, 3.2), (9.4, 6.8, 3.1))]), (0, 0, 0), 0, "net poles")
    s.put("LampEast", lambda: gear.lamp(W, "post"), (9.9, -2.8, H0), 0, "lamp at the mending roof")
    s.put("Hammock", lambda: gear.hammock(2.6, who=W, posts=True), (12.6, .55, H0), 0, "a net bed under the mending roof")
    # the landing
    s.put("Jetty", lambda: works.jetty([(-7.2, -8.0), (-7.2, -13.4)], 1.8, W.wood, REED, z=1.0, start=True, foot=-3), (0, 0, 0), 0, "the landing")
    s.put("Stair12", lambda: frame.stair(1.2, 1.4, who=W, nosing=True), (-7.2, -8.0, 1.0), math.pi/2, "stair to the landing")
    s.put("Moor", lambda: frame.mooring(1.0, -3.2, W), (-6.0, -12.9, 1.0), 0, "mooring post")
    s.put("Moor", lambda: frame.mooring(1.0, -3.2, W), (-8.4, -10.4, 1.0), 1, "mooring post, west")
    s.put("Canoe", lambda: water.boat(5.2, 1.15, .46, W.wood, "lapped", seats=2, deep=.14), (-5.3, -11.2, -.02), -1.5, "the gar-hunter's boat")
    s.put("Canoe2", lambda: water.boat(4.4, 1.05, .42, W.wood, "lapped", seats=2, seed=3, deep=.13), (-9.4, -12.4, -.02), -1.9, "the ferryman's boat")
    for i, (x, y, a) in enumerate(((-7.6, -10.6, 1.4), (-6.8, -11.6, 1.8))):
        s.put("Trap", lambda: water.trap(), (x, y, 1.0), a, f"an eel trap {i}")
    s.put("Trap2", lambda: water.trap(1.5, .3, 2, 0), (-14.2, 2.3, -.1), .1, "an eel trap in the weir")
    s.put("Float", lambda: water.shoal(), (5.5, -9.0, 0), .6, "bait line")
    s.put("Float", lambda: water.shoal(), (-2.6, -11.5, 0), 1.9, "bait line, south")
    import extra
    extra.weir(s, g)
    base.jungle(s, ground, [(-19, -7, 21.5, 9), (-12, -30, 12, 30)], 5, near=9., trees=120, low=170)
    return s


ROOMS = dict(WeirHouse=(WEIR, (*AT, H0)), PostHouse=(POST, (MID[0]+.4, MID[1]+.7, H1)))
VIEWS = dict(water=((-1.5, -21, 1.6), (-3, 2, 3.2), 24), bank=((20.5, -9, 3.9), (0, 1, 2.6), 24), north=((-2, 20, 1.5), (-1, 2, 3.4), 24), deck=((-4.6, -6.0, 3.9), (-8, 1, 3.2), 22), maze=((8.6, -4.4, 3.9), (1.4, 3, 1.6), 22), landing=((-9.2, -13.6, 2.7), (-4, -2, 3.2), 24))
