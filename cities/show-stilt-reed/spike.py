"""Scene 2: two peoples face each other over a channel. West, a Hutan-Tzel post: a mast of black bone, huts on bone posts, a hedge that does not welcome. East, a Naga band under a dead leviathan."""
import base  # noqa: F401
from base import *  # noqa: F403

LOW = House(SPIKE, round_(5.4), [Door(0, .7, wide=1.0), Win(4, .7, wide=.6, high=.5, sill=1.2, prop=False), Win(8, .7, wide=.6, high=.5, sill=1.2, prop=False)], roof="tent", high=2.2, seed=11)
HIGH = House(SPIKE, round_(5.4), [Door(0, .7, wide=1.0), Win(3, .7, wide=.6, high=.5, sill=1.2, prop=False), Win(9, .7, wide=.6, high=.5, sill=1.2, prop=False)], roof="tent", high=2.2, seed=12, wall="croc", wash=(1., .70, .46))
MAST = (-21., 1.)
A, ZA, TA = (-13.5, -7.5), 3.4, .55          # the low hut: where, how high over the water, its turn
B, ZB, TB = (-14.0, 9.5), 5.8, math.pi-.55
RIBS = 24.                                   # the spine's line
SKULL = (24., -12.4)
BANK = 1.2


def ground(x, y):
    w = np.interp(x+1.2*np.sin(y*.11), [-46, -30, -12, -8.5, -5, 0, 5, 9, 12, 18, 32, 46], [2.0, 1.6, 1.25, .9, -.6, -1.9, -1.7, -.35, .25, .55, .56, 1.2])
    return w+.02*np.sin(x*.9+y*.6)*np.cos(y*.7)


def turned(p, a, at):
    c, s = math.cos(a), math.sin(a)
    return at[0]+c*p[0]-s*p[1], at[1]+s*p[0]+c*p[1]


def build():
    s = Site("spike")
    g = lambda x, y: float(ground(x, y))
    # the mast, its stair and the look-out half way up it
    zm = g(*MAST)
    s.put("Mast", lambda: bone.mast(15.5, .40, 2.4, seed=2, driven=False, face=.4), (*MAST, zm), 0, "the storm mast", kind="building")
    s.put("MastStair", lambda: frame.spiral(.40, 4.8, 1.15, SPIKE, turn=1.25, start=-.9), (*MAST, zm), 0, "the stair round the mast")
    e = math.degrees(-.9+1.25*2*math.pi) % 360
    s.put("MastRing", lambda: frame.lookout(.50, 2.75, 1.68, (e-238, e+4), SPIKE, seed=3), (MAST[0], MAST[1], zm+4.8), 0, "the look-out on the mast")
    s.put("RingProps", lambda: base.many([lambda m, k=k: works.pole(m, V(.36*math.cos(k*1.05), .36*math.sin(k*1.05), 3.3), V(2.35*math.cos(k*1.05), 2.35*math.sin(k*1.05), 4.6), .07, DARK, sides=6, seed=k) for k in range(6)]), (*MAST, zm), 0, "props of the look-out")
    # two huts, each on its own post of leg bones
    for n, (h, at, z, a, tint) in enumerate(((LOW, A, ZA, TA, 0), (HIGH, B, ZB, TB, 1))):
        name = ("Low", "High")[n]
        gz = g(*at)
        s.put(f"Hut{name}", lambda h=h: outside(h), (*at, z), a, f"the {name.lower()} hut", kind="building")
        s.put(f"HutRing{name}", lambda n=n: frame.deck(7.8, 7.8, who=SPIKE, rnd=True, seed=n), (*at, z-.02), a, f"the {name.lower()} hut's floor")
        s.put(f"HutRail{name}", lambda n=n: base.many([lambda m: frame.rail(m, [(3.75*math.cos(t), 3.75*math.sin(t)) for t in np.linspace(-1.20, 4.34, 13)], SPIKE, every=2.2, seed=n)]), (*at, z), a, f"rail of the {name.lower()} hut")
        s.put(f"Post{name}", lambda z=z, gz=gz, n=n: bone.bonepost(z-gz-.26, .42, n), (*at, gz), .3, f"the bone post of the {name.lower()} hut", kind="building")
        for k in range(3):
            q = turned((2.7*math.cos(k*2.09+1.57), 2.7*math.sin(k*2.09+1.57)), a, at)
            s.put(f"PostS{name}{k}", lambda q=q, z=z, k=k: bone.bonepost(z-g(*q)-.26, .20, k+3, collar=False), (*q, g(*q)), k, f"a lesser post {name} {k}")
        d = h.doors()[0][1]
        p = turned(d[:2], a, at)
        s.door(f"spike/{name.lower()}", f"Hut{name}", "LeafHide"+name, lambda h=h: leaf(h.who if h.wall is None else base.stockof(h), 1.0, kind="hide"), (*p, z+.01), a+d[3], f"the {name.lower()} hut's hide", out=.75)
        foot = turned((0, -3.75), a, at)          # its stair comes up to the gallery before the door
        dirn = a-math.pi/2
        run = (z-gz)*1.0
        s.put(f"HutStair{name}", lambda z=z, run=run, at=at, a=a: frame.stair(z-g(*turned((0, -3.75-run), a, at)), run, 1.1, SPIKE, seed=5), (*turned((0, -3.75-run), a, at), g(*turned((0, -3.75-run), a, at))), dirn+math.pi, f"the {name.lower()} hut's stair")
    # the hedge, the gate that does not welcome, the totems
    R = 17.5
    arcp = lambda t0, t1, n: [(MAST[0]+4+R*math.cos(t), MAST[1]+.6+R*math.sin(t)*.98) for t in np.linspace(t0, t1, n)]
    gate = math.radians(112)
    for i, (t0, t1) in enumerate(((62, 84), (84, 107), (117, 140), (140, 163), (163, 186), (186, 209), (209, 232), (232, 255), (255, 278), (278, 298))):
        line = [(x, y, g(x, y)) for x, y in arcp(math.radians(t1), math.radians(t0), 4)]
        s.put(f"Hedge{i}", lambda line=line, i=i: bone.stakes(line, 2.1, SPIKE, seed=i, every=.36), (0, 0, 0), 0, f"the hedge {i}")
    gx, gy = arcp(gate, gate, 1)[0]
    s.put("BoneGate", lambda: bone.bonegate(2.6, 3.2), (gx, gy, g(gx, gy)), gate, "the gate of bone")
    s.put("Baffle", lambda: bone.stakes([(-1.7, 0), (1.7, 0)], 1.7, SPIKE, seed=31, every=.26, bones=.4), (gx+2.3*math.cos(gate), gy+2.3*math.sin(gate), g(gx, gy+2)), gate-math.pi/2, "stakes before the gate, to be stepped round")
    for i, (dx, k) in enumerate(((-2.5, False), (2.5, False))):
        x, y = gx+dx*math.sin(gate)+1.1*math.cos(gate), gy-dx*math.cos(gate)+1.1*math.sin(gate)
        s.put(f"Totem{i}", lambda i=i: bone.totem(3.6+.5*i, .25, SPIKE, "beast", i), (x, y, g(x, y)), gate, f"totem at the gate {i}")
    for i, (x, y, a) in enumerate(((-8.6, -13.5, -.2), (-8.8, 2.4, 0), (-8.2, 15.0, .3))):
        s.put("TotemSplit" if i == 1 else f"TotemW{i}", lambda i=i: bone.totem(4.2, .27, SPIKE, "beast", i+7, split=i == 1), (x, y, g(x, y)), a, f"totem at the water {i}")
    s.put("Willow", lambda: bone.willow([(0, 0), (4.4, .5), (8.6, 0)], 3.3), (-9.6, -3.4, g(-9, 1)), math.pi/2-.05, "the trained willow at the water")
    # the yard: fire, racks, bones to be worked, the cellar's lid
    for key, make, x, y, a, what in (
            ("HearthYard", lambda: gear.hearth(1.5, 1.2, SPIKE, seed=4), -17.0, -1.6, .3, "the yard's fire"),
            ("SeatBlack", lambda: gear.seat(kind="vertebra", who=SPIKE), -17.6, -3.2, 0, "a joint to sit on"),
            ("SeatBlack", None, -15.2, -1.4, 2, "a joint to sit on, by the fire"),
            ("SeatBlack", None, -16.0, .4, 4, "a joint to sit on, north"),
            ("BenchRubber", lambda: gear.bench_(1.9, .7, .86, SPIKE, "rubber"), -20.6, -6.6, 1.2, "the rubber bench"),
            ("TableBone", lambda: gear.table(1.7, .85, who=SPIKE, kind="bone"), -24.6, 5.6, -.6, "the bone-cutter's table"),
            ("LeanWork", lambda: bone.lean(4.2, 2.8, 2.3, SPIKE, "scale", 2), -25.4, 7.4, -.6, "the bone-cutter's shelter"),
            ("TrophyBlack", lambda: bone.trophies(2.6, 2.4, 3, SPIKE), -23.4, -4.6, .9, "bones hung to dry"),
            ("LampYard", lambda: gear.lamp(SPIKE, "post"), -16.4, 4.4, 0, "lamp in the yard")):
        s.put(key, make, (x, y, g(x, y)), a, what)
    cx, cy = -18.4, -11.4
    s.put("CellarLid", cellarhead, (cx, cy, g(cx, cy)), .2, "the clay head of the cellar")
    s.door("spike/cellar", "ClayCellar", "LeafCellar", lambda: leaf(SPIKE, 1.0, 1.92, "plank", 3), turned3((0, -1.02), .2, (cx, cy), g(cx, cy)-.02), .2, "the cellar's door", out=1.2)
    s.put("LandWest", lambda: works.jetty([(0, 0), (4.6, 0)], 1.8, DARK, REED, z=.9, foot=-2.6), (-7.6, 5.2, 0), 0, "the Hutan-Tzel's landing")
    s.put("Canoe3", lambda: water.boat(5.0, 1.1, .44, DARK, "smooth", seats=2, seed=5), (-4.4, 3.4, -.06), .1, "a bark canoe")
    naga(s, g)
    import extra
    extra.spike(s, g)
    base.jungle(s, ground, [(-34, -17, -4, 20), (8, -20, 31, 15), (-26, 19, -20, 27)], 8, near=10., trees=130, low=190)
    return s


def turned3(p, a, at, z):
    return (*turned(p, a, at), z)


def cellarhead():
    """A low hump of baked clay with a door in it: the head of the cellar where the bone posts end."""
    m = Mesh()
    n = 16
    A = np.linspace(0, 2*math.pi, n+1)
    P = np.array([[V(r*math.cos(a), r*math.sin(a)*.95, z) for a in A] for r, z in ((2.0, -.3), (1.88, .6), (1.60, 1.45), (1.05, 2.02), (.36, 2.24), (.0, 2.26))])
    keep = np.ones((5, n), bool)
    for j in range(n):
        if abs((((A[j]+A[j+1])/2+math.pi/2+math.pi) % (2*math.pi))-math.pi) < .28:
            keep[:3, j] = False
    for i in range(5):
        for j in range(n):
            if keep[i, j]:
                q = [P[i, j], P[i, j+1], P[i+1, j+1], P[i+1, j]]
                c = .52+.10*(i % 2)
                m.quad("SrClay", *q, [(A[j]*.4, i*.2), (A[j+1]*.4, i*.2), (A[j+1]*.4, i*.2+.2), (A[j]*.4, i*.2+.2)], np.array([1., .92, .85])*c)
                m.hull(q+[p*(.86, .86, .9) for p in q])
    for z, r in ((.12, 1.96), (.64, 1.88), (1.36, 1.64)):          # the rings it was coiled in
        S = [a for a in np.linspace(-math.pi/2+.36, 1.5*math.pi-.36, 15)]
        craft.rope(m, [V(r*math.cos(a), r*math.sin(a)*.95, z) for a in S], .07, craft.Stock("SrClay", dict(all=(.0, .06)), 4., "stone"), "all", sides=5, col=.45, tail=False)
    for x in (-.55, .55):
        beasts.bone(m, [V(x, -1.05, -.2), V(x, -1.0, 1.98)], [.12, .11], BEAST, "black", 7, knob=(None, 1.3))
        for z0, z1 in ((0, 1.92),):
            q = [V(x*1.05, -1.0, z0), V(x*1.3, -1.72, z0), V(x*1.25, -1.45, z1), V(x*1.05, -1.0, z1)]
            for f in (1, -1):
                m.poly("SrClay", q[::f], None, .40)
    beasts.bone(m, [V(-.8, -1.05, 2.02), V(.8, -1.05, 2.04)], [.11, .11], BEAST, "black", 7, knob=(1.3, 1.3), seed=4)
    return m


def naga(s, g):
    """The Naga's side: ribs, a street under the spine, hides between, a skull for the leader, the losers' spears."""
    z0 = .45
    n = 6
    for i in range(n):
        y = -7.2+2.4*i*1.15
        k = [.80, .95, 1., 1., .92, .80][i]
        for side in (-1, 1):
            s.put(f"Rib{i}{'EW'[side < 0]}", lambda k=k, side=side, i=i: bone.rib(6.6*k, 3.9*k, .30, i+side+2, 1.0, side), (RIBS, y, z0), 0, f"rib {i} {'east' if side > 0 else 'west'}")
    for i, (y, z, p) in enumerate(((-9.4, 5.6, 0), (-4.0, 6.3, 0), (1.4, 6.2, 0))):
        s.put(f"Spine{i}", lambda i=i: bone.spine(5.4, .46, i, walk=False), (RIBS, y, z+.35), math.pi/2, f"backbone {i}")
    T = [V(RIBS, 6.75, 6.50), V(RIBS+.02, 9.1, 5.35), V(RIBS+.12, 11.5, 3.35), V(RIBS+.32, 13.7, .55)]          # the tail, joint on joint down from the backbone into the mud
    for i, (a, b) in enumerate(zip(T, T[1:])):
        e = b-a
        flat = math.hypot(e[0], e[1])
        s.put(f"Tail{i}", lambda i=i, e=e, flat=flat: bone.spine(math.hypot(flat, e[2])+.10, (.40, .32, .24)[i], 9+i, walk=False, down=math.atan2(-e[2], flat)), tuple(a), math.atan2(e[1], e[0]), f"tail bone {i}")
    zs = z0+.40
    s.put("Skull", lambda: bone.skull(), (*SKULL, zs), -math.pi/2, "the leviathan's skull", kind="building")
    for a, side in (("E", 1), ("W", -1)):
        s.put("SkullTeeth"+a, lambda side=side: bone.skull(part="teeth", seed=side), (*SKULL, zs), -math.pi/2, "the skull's teeth", kind="building")
    p = (SKULL[0], SKULL[1]+8.4*.42-.04)
    s.door("spike/skull", "SkullRoom", "LeafSkull", lambda: leaf(NAGA, 1.08, 1.90, "hide", 5), (*p, zs), math.pi, "the hide at the back of the skull", out=1.2)
    s.put("SkullStep", lambda: frame.deck(2.4, 1.2, who=NAGA, seed=8), (p[0], p[1]+.75, zs-.02), 0, "step before the skull")
    s.put("Jaw", lambda: bone.jaw(6.4, 3.4), (13.4, -11.5, .22), math.pi+.35, "the jaw, their landing")
    for i in range(5):          # the street: planks on the mire
        s.put(f"Street{i % 2}", lambda i=i: frame.deck(2.4, 3.0, who=NAGA, seed=20+i, beams=False), (RIBS, -6.2+2.95*i, z0+.32-.01*(i % 2)), 0, f"the street under the spine {i}")
    for i, x in enumerate((15.6, 18.0, 20.4)):
        s.put("Street0", None, (x+.6, -9.6+.8*(i), z0+.12), .3, f"planks from the jaw {i}")
    for i in range(n-1):          # hides laced from rib to rib: whole on the weather side, three on the other
        y = -7.2+2.76*i
        if i < 4:
            s.put(f"HideE{i}", lambda i=i: bone.hidewall(2.76, 3.3, .3, ("scraped", "croc", "scraped", "scale")[i], i), (RIBS+3.95, y, z0), math.pi/2, f"hide wall east {i}")
        if i in (1, 2):
            s.put(f"HideW{i}", lambda i=i: bone.hidewall(2.76, 3.0, .25, "scraped", i+5), (RIBS-3.95, y+2.76, z0), -math.pi/2, f"hide wall west {i}")
    for key, make, x, y, a, what in (
            ("FireNaga", lambda: gear.hearth(1.6, 1.3, NAGA, seed=7), RIBS, 1.6, 0, "the band's fire"),
            ("SeatYard", lambda: bone.stool(sides=9), RIBS-1.7, 2.6, 1, "a joint to sit on"),
            ("SeatYard", None, RIBS+1.8, .7, 3, "a joint to sit on, east"),
            ("SeatYard", None, RIBS-1.6, .3, 5, "a joint to sit on, west"),
            ("Sling", lambda: gear.slingbed(2.05, .9, NAGA), RIBS+2.8, -3.2, math.pi/2, "a sling bed"),
            ("Sling", None, RIBS+2.8, -5.9, math.pi/2, "a sling bed, south"),
            ("LeanA", lambda: bone.lean(3.8, 2.6, 2.2, NAGA, "scraped", 4), 17.2, 5.4, 2.3, "a hide shelter"),
            ("LeanB", lambda: bone.lean(3.4, 2.6, 2.1, NAGA, "croc", 5), 18.6, 11.2, 1.5, "a hide shelter, north"),
            ("Trophy", lambda: bone.trophies(2.6, 2.5, 1, NAGA), 19.3, -2.6, 1.45, "what they have beaten"),
            ("TrophyB", lambda: bone.trophies(2.2, 2.6, 6, NAGA), RIBS+1.2, 9.6, .1, "what they have beaten, north"),
            ("LampNaga", lambda: gear.lamp(NAGA, "post"), 19.9, -6.2, 0, "lamp by the way in")):
        s.put(key, make, (x, y, max(g(x, y), z0-.1) if key not in ("FireNaga", "SeatYard") else z0+.32*(key == "FireNaga")), a, what)
    c = (17.6, 3.2)
    for i in range(4):
        A0 = math.radians(95+42*i)
        line = [(c[0]+8.4*math.cos(t)*1.05, c[1]+11.5*math.sin(t)*.95) for t in np.linspace(A0, A0+math.radians(40), 5)]
        s.put(f"Spears{i}", lambda line=line, i=i: bone.spears([(x, y, g(x, y)) for x, y in line], 2.7, i, .52), (0, 0, 0), 0, f"the losers' spears {i}")


ROOMS = {}
HOUR = "storm"
EXPOSURE = 1.3
VIEWS = dict(channel=((1.5, -24, 1.7), (-1, 6, 5), 20), post=((-3.5, -9, 1.8), (-18, 2, 6), 22), gate=((-23.5, 24.5, 3.0), (-18, 4, 5), 22), yard=((-11.5, -1, 2.9), (-22, 1, 3.5), 20), ribs=((11, 1, 2.0), (25, -4, 3.6), 22), street=((24.0, 6.6, 2.4), (24, -8, 2.2), 20), skull=((14.5, -17, 1.8), (24, -11, 2.2), 26), air=((-2, -46, 26), (2, 0, 2), 26))
