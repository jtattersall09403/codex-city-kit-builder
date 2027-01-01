"""Scene 5: a street of the Mine-Burners' galleries, two high, from charred mine props with reed between them; a shaft with a fire over it, a casing with a stair in it."""
import base  # noqa: F401
from base import *  # noqa: F403
import handworn

BURNT = House(BURNER, square(4.8, 3.6), [Door(2, 2.4), Win(0, 1.4), Win(1, 1.8)], roof="flare", over=.55, pitch=.75, high=2.35, wall="charred", wash=(1.05, .98, .92), seed=41, sky="dusk")
B, U = burnt.BAY, burnt.UP
Y0 = 0.


def ground(x, y):
    r = np.hypot(x-9.6, y+9.0)
    z = np.interp(y, [-46, -24, -18, -14, 10, 46], [-2.0, -1.6, -.5, .55, .95, 2.4])
    z = np.where(r < 2.6, -3.4, z)
    return z+.015*np.sin(x*.8)*np.cos(y*.9)*(r > 3.4)


def build():
    s = Site("gallery")
    g = lambda x, y: float(ground(x, y))
    F = .95
    for i in range(5):          # the long arm
        side = ("panel" if i in (0, 3) else "rail", "plank" if i != 2 else "panel")
        s.put(f"Gal{i}", lambda i=i, side=side: burnt.gallery(3 if i in (1, 2, 3) else 2, side, gates={1: [(1, 1.2), (2, 1.2)], 2: [(0, 1.2)]}.get(i, ()), roof="eave" if i == 2 else True, ends=("rail" if i == 0 else None, None), seed=i, doors=(None, 1.2 if i == 1 else None), last=i == 4), (B*i, Y0, F), 0, f"gallery bay {i}", kind="building")
    s.put("GalTurn", lambda: burnt.gallery(2, ("rail", "plank"), (None, "panel"), seed=9), (B*5+.3, Y0, F), 0, "gallery, its turn", kind="building")
    for i in range(3):          # the short arm, turned
        s.put(f"GalT{i}", lambda i=i: burnt.gallery(1 if i == 2 else 2, ("panel" if i == 1 else "rail", "panel" if i != 1 else "rail"), (None, None), seed=12+i, last=True), (B*5+.3+1.2, -1.8-B*i, F), -math.pi/2, f"gallery, the short arm {i}", kind="building")
    s.put("Casing", lambda: burnt.casing(5.4, 1.75, doors=((0, -math.pi/2), (U, 0.)), seed=2), (-2.6, .1, F), 0, "the casing with a stair in it", kind="building")
    s.put("CaseStep", lambda: frame.deck(1.2, 2.4, who=BURNER, seed=4), (-.55, 0, F+U-.02), 0, "step from the casing to the upper gallery")
    s.put("StepA", lambda: frame.stair(F-.45, .6, 1.8, BURNER, ""), (B*2.5-.0, -2.1-.05, .47), math.pi/2, "step up from the yard")
    s.put("StepB", lambda: frame.deck(1.8, .6, who=BURNER, beams=False), (B*2.5, -1.7, F-.03), 0, "sill of the gallery")
    hx, hy = B*1.5, Y0+burnt.DEEP/2+1.8+.05
    s.put("BurntHouse", lambda: outside(BURNT), (hx, hy, F), math.pi, "a room behind the gallery", kind="building")
    s.put("HouseLegs", lambda: frame.piles([(hx+x, hy+y) for x in (-2.3, 0, 2.3) for y in (-1.6, 1.6)], g, BURNER, -9., top=F-.2, brace=False), (0, 0, 0), 0, "its legs")
    d = BURNT.doors()[0][1]
    s.door("gallery/room", "BurntRoom", "LeafBurnt", lambda: leaf(BURNER, 1.1), (hx-d[0], hy-d[1]-.12, F+.01), 0., "the door off the gallery", out=1.2)
    s.put("Headframe", lambda: burnt.headframe(7.4, 5.0), (9.6, -9.0, g(9.6, -5.5)), 0, "the headframe over the shaft", kind="building")
    s.put("Basket", lambda: burnt.firebasket(2.6, .5), (9.6+.54, -9.0, g(9.6, -5.5)+7.3), 0, "the basket of fire")
    s.put("ShaftRim", rim, (9.6, -9.0, g(9.6, -5.5)), 0, "the rim of the shaft", kind="building")
    for i in range(9):          # the fence of burnt stakes along the water
        a, b = -8.+3.2*i, -8.+3.2*(i+1)
        if i != 3:
            s.put(f"Burnt{i}", lambda a=a, b=b, i=i: burnt.pales([(x, y, g(x, y)) for x, y in ((b, -15.2+.5*math.sin(b*.5)), ((a+b)/2, -15.2+.5*math.sin((a+b)*.25)), (a, -15.2+.5*math.sin(a*.5)))], 1.8, seed=i, every=.34), (0, 0, 0), 0, f"burnt stakes {i}")
    s.put("JettyB", lambda: works.jetty([(0, 0), (0, -5.6)], 1.8, burnt.SEAR, REED, z=.75, start=False, foot=-2.2, post=burnt.pile), (3.2, -14.6, 0), 0, "the landing")
    def ramp():          # from the landing's boards down to the yard: two bearers let into a sill on the ground, planks across them with a foot-batten nailed to every other
        m, low = Mesh(), g(3.2, -12.5)
        a, b = V(0, -.06, .70), V(0, 2.1, low+.06)
        n = unit(np.cross(V(1, 0, 0), b-a))
        craft.member(m, V(-1.15, 2.12, low-.02), V(1.15, 2.12, low-.02), .24, .20, burnt.SEAR, "beam0", arris=.02, col=.85)
        craft.member(m, V(-1.0, .10, low+.02), V(1.0, .10, low+.02), .22, .18, burnt.SEAR, "beam1", arris=.02, col=.8)
        for x in (-.70, .70):
            craft.member(m, a+V(x, 0, -.10), b+V(x, 0, -.02), .13, .15, burnt.SEAR, "beam1", arris=.012, col=.85, seed=int(x*9))
            craft.member(m, V(x, .10, low), V(x, .10, .62), .15, .15, burnt.SEAR, "beam0", arris=.012, col=.85)
        k = 11
        for i in range(k):
            p = a+(b-a)*(i+.5)/k+n*.02
            craft.member(m, p+V(-.90+.05*(i*3 % 4)*.5, 0, 0), p+V(.90-.05*(i*5 % 3)*.5, 0, 0), .185, .045, WOOD, works.BOARDS[i % 4], arris=.007, up=n, col=np.array([.60, .44, .31])*(.75+.13*(i*7 % 4)), seed=i)
            if i % 2:
                craft.member(m, p+V(-.6, .03, .03), p+V(.6, .03, .03), .05, .035, WOOD, "beam0", arris=.004, up=n, col=.5)
        m.hull([a+V(x, 0, z) for x in (-.9, .9) for z in (-.2, .04)]+[b+V(x, 0, z) for x in (-.9, .9) for z in (-.2, .04)])
        return m
    s.put("RampB", ramp, (3.2, -14.6, 0), 0, "the landing's ramp down to the yard")
    s.put("CanoeB", lambda: handworn.dim(water.boat(4.8, 1.15, .50, WOOD, "lapped", seats=2, seed=8, deep=.12), (1.05, .70, .47), ("SrWood",)), (5.0, -18.6, -.02), 1.5, "a canoe")
    for i, (x, y) in enumerate(((-1.6, -7.4), (-.4, -8.0), (.8, -7.2))):
        s.put(f"GraveB{i}", lambda i=i: burnt.marker((2.3, 2.8, 2.0)[i], .15, i+2), (x, y, g(x, y)), i, f"a burnt grave-post {i}")
    s.put("LampB", lambda: gear.lamp(BURNER, "post"), (4.7, -13.6, g(4.7, -13.6)), 0, "lamp at the landing")
    s.put("HearthB", lambda: gear.hearth(1.5, 1.2, BURNER, seed=5), (3.4, -5.8, g(3.4, -5.8)), 0, "the street's fire")
    s.put("SeatB", lambda: gear.seat(1.8, .36, .44, BURNER, "plank"), (3.4, -4.5, g(3.4, -4.5)), 0, "a plank to sit on")
    s.put("SeatB", None, (1.7, -5.9, g(1.7, -5.9)), 1.5, "a plank to sit on, west")
    for i, (x, y, z) in enumerate(((1.25, .4, F), (9.7, .4, F), (5.6, .4, F+U))):
        s.put("LampRope", lambda: gear.lamp(BURNER, "rope", drop=.35), (x, y, z+U-.40), 0, f"a lamp hung in the gallery {i}")
    s.put("HamB", lambda: gear.hammock(2.5, who=BURNER, posts=True), (B*3.4, .55, F+U+.01), 0, "a net bed in the upper gallery")
    import extra
    extra.gallery(s, g)
    base.jungle(s, ground, [(-9, -30, 19, 6.5)], 18, near=9., trees=110, low=150)
    return s


def rim():
    """The mouth of the old shaft: charred cribbing down into the dark, a kerb to stop a foot."""
    m = Mesh()
    for k in range(9):
        z = .16-.40*k
        r = 2.3
        for i in range(8):
            a, b = i*math.pi/4+.2+.06*(k % 2), (i+1)*math.pi/4+.2+.06*(k % 2)
            p, q = V(r*math.cos(a), r*math.sin(a), z), V(r*math.cos(b), r*math.sin(b), z)
            e = unit(q-p)*.12
            craft.member(m, p-e, q+e, .26, .36, burnt.BLACK, f"beam{(i+k) % 2}", col=max(.16, 1.-.15*k), seed=i+k, arris=.02 if k < 3 else 0)
            if k == 0:
                m.solid((p+q)/2, (np.linalg.norm(q-p), .28, .5), math.atan2(*(q-p)[1::-1]))
    return m


ROOMS = {}
HOUR = "dusk"
EXPOSURE = 1.1
VIEWS = dict(water=((2, -26, 1.8), (6, 0, 3.6), 22), yard=((-3, -11, 2.3), (8, -2, 3.4), 18), street=((.6, .3, 2.6), (10, -.2, 2.3), 18), shaft=((16.5, -14, 2.4), (8, -6, 3), 20), up=((11.2, .2, 5.2), (0, .1, 4.9), 18), back=((-6, 14, 3.0), (5, 0, 3), 20), air=((26, -28, 20), (6, -3, 1), 26))
