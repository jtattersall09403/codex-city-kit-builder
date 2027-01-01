"""What the studies asked of each scene's outside: a second rank of decks, cargo, washing, lamps, what grows and what rots. Each scene's build() calls its own at the end."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import galley
import hang
import lodge
import handworn
import shore
import fittings
import mason
from lite import drape, tideline
from stock import YARN
import trove
import carved
from lite import joinery  # noqa: E402
import weave


def potplants(s, name, spots, z, seed=0):
    """Pots on a deck's edge with something green in each: spots (x, y)."""
    R = chance(("pots", name, seed))
    for i, (x, y) in enumerate(spots):
        k = i % 3
        s.put(f"Y_Pot{k}", lambda k=k: hang.pot(("jar", "bowl", "bowl")[k], (.15, .19, .16)[k], k), (x, y, z), i*1.3, f"a pot with a plant in it {name} {i}")
        s.plant(R.choice(["leafy", "fern", "leafy"]), (x, y, z+(.30 if k == 0 else .10)), round(R.uniform(.45, .8), 2), "in a pot", i*1.1)


def weir(s, g):
    s.put("Y_FishMend", lambda: hang.line(3.2, ["fish", "fish", "gourd", "fish"], 15, 3), (12, -2.85, 2.2+2.27), 0, "fish under the mending roof")
    s.put("Y_FloatMend", lambda: hang.line(3.0, ["float", "float", "gourd"], 14, 5, False, .16), (9.98, -.9, 2.2+2.20), math.pi/2, "floats under the mending roof")
    s.put("Y_WashWeir", lambda: hang.washing(2.6, 5, 4), (6.4, -5.06, 2.2+1.35), 0, "washing on the walk's rail")
    s.put("Y_Mat", lambda: hang.garment(.9, .8, "sail", (1.05, .82, .52), 3), (.6, -5.08, 2.2+1.02), 0, "a blanket airing on the rail")
    # what the river and the work leave: weed and shell on the piles, creels and floats where they were put down, sticks at the bank
    for i, (x, y) in enumerate([(sx, sy) for sy in (-8.3, -10.6, -13.15) for sx in (-8.25, -6.15)]):
        s.put(f"Y_Growth{i}", lambda i=i: riverside.growth(.158, i, .46, riverside.girth([(s.made["Jetty"], (0, 0, 0))]+[(s.made["Moor"], q) for q in ((-6.0, -12.9, 1.0), (-8.4, -10.4, 1.0))], (x, y))), (x, y, 0), 0, f"weed and shell on a pile of the landing {i}")
    for i, (x, y) in enumerate(((-10.3, -6.3), (-7, -6.3), (-3.7, -6.3), (1.6, -5.2), (3.6, -5.2), (8.6, -4.9), (13.4, -4.9), (9.9, -3.0), (14.1, -3.0))):
        s.put(f"Y_GrowthP{i}", lambda i=i: riverside.growth(.134, i+5, .42, riverside.girth([(s.made[k], (0, 0, 0)) for k in ("LegsFront", "LegsStair", "LegsEast", "LegsMend")], (x, y)), .8), (x, y, 0), 0, f"weed and shell on a leg {i}")
    ties = lambda r, n, rope, z: base.many([lambda m: craft.bind(m, (0, 0, z), Z, r, n, REED, rope, sides=9)])
    for i, (x, y) in enumerate([(sx, sy) for sy in (-10.6, -13.15) for sx in (-8.25, -6.15)]):          # rope made fast round the piles, turn on turn
        if i == 1: continue          # that pile ends under the boards
        s.put(f"Y_PileTie{i % 2}", lambda i=i: ties(.139, (5, 6)[i % 2], .0145, 1.52), (x, y, 0), i*1.3, f"rope round a pile of the landing {i}")
    for i, (x, y) in enumerate(((-10.3, -6.3), (-7, -6.3), (-3.7, -6.3), (1.6, -5.2), (3.6, -5.2), (8.6, -4.9), (13.4, -4.9), (9.9, -3.0), (14.1, -3.0))):
        s.put(f"Y_LegTie{i % 2}", lambda i=i: ties(.126, (5, 7)[i % 2], .0135, 1.46), (x, y, 0), i*1.3, f"rope round a leg {i}")
    for i, (x, y, a, k) in enumerate(((7.2, -12.6, .1, 0), (10.6, -10.2, -.2, 1), (-1.2, -12.9, .3, 1), (3.2, -7.0, .1, 0), (-3.9, -8.3, -.3, 1), (12.6, -7.0, .2, 0))):
        s.put(f"Y_Flotsam{k}", lambda k=k: riverside.flotsam((2.8, 1.9)[k], (1.3, .9)[k], k+3, (40, 26)[k]), (x, y, .0), a, f"what the slow water has gathered {i}")
    for i, (x, y) in enumerate(((-6.0, -12.9), (-8.4, -10.4))):
        s.put(f"Y_GrowthM{i}", lambda x=x, y=y, i=i: riverside.growth(.17, i+20, .44, riverside.girth([(s.made["Moor"], (x, y, 1.0))], (x, y))), (x, y, 0), 0, f"weed and shell on a mooring post {i}")
    for i, (x, y, a) in enumerate(((-7.3, -13.7, .1), (-5.2, -13.5, -.15), (-3.6, -9.6, .2), (-8.6, -14.2, .05), (2.6, -6.3, -.1), (-5.2, -16.2, .12), (9.2, -6.0, .1), (13.0, -6.2, -.1))):
        s.put(f"Y_Duckweed{i % 3}", lambda i=i: riverside.duckweed((1.9, 1.5, 2.3)[i], (.7, .5, .8)[i], i+4), (x, y, .0), a, f"green weed in a drift on the slow water {i}")
    AT = (-7., 3.)          # what the water leaves against the pens' feet, and weed up the wattle
    P = np.asarray(back(6, 9.6, 1.8), float)+np.array(AT)
    for i, (a, b) in enumerate(zip(P, np.roll(P, -1, 0))):
        u = (b-a)/np.hypot(*(b-a))
        o = np.array([u[1], -u[0]])
        if o[1] < -.3:
            for j in range(max(1, round(np.hypot(*(b-a))/2.2))):
                n = max(1, round(np.hypot(*(b-a))/2.2))
                c, L = a+(b-a)*(j+.5)/n+o*.13, float(np.hypot(*(b-a))/n)
                s.put(f"Y_Foot{i}_{j}", lambda L=L, i=i, j=j: riverside.flotsam(L, .55, i*5+j+40, 22, True), (*c, 0), math.atan2(u[1], u[0]), f"litter and weed at the pens' foot {i} {j}")
                s.put(f"Y_PenTide{i}_{j}", lambda L=L, i=i, j=j: riverside.footing(L, i*5+j, .26, shells=.25, moss=.8), (*(c-o*.05), 0), math.atan2(u[1], u[0]), f"moss and weed at the pens' foot {i} {j}")
    for i, (a, b) in enumerate((((-15.4, 1.5), (-13.4, 1.6)), ((8.0, -.45), (10.0, -.15)), ((10.4, -.1), (12.2, .2)), ((12.6, .25), (14.8, .55)))):
        a, b = np.array(a), np.array(b)
        u = (b-a)/np.hypot(*(b-a))
        s.put(f"Y_WeirFoot{i}", lambda a=a, b=b, i=i: riverside.flotsam(float(np.hypot(*(b-a))), .6, i+60, 24, True), (*((a+b)/2+np.array([u[1], -u[0]])*.13), 0), math.atan2(u[1], u[0]), f"litter and weed against the weir {i}")
        s.put(f"Y_WeirTide{i}", lambda a=a, b=b, i=i: riverside.footing(float(np.hypot(*(b-a))), i+70, .26, shells=.25, moss=.8), (*((a+b)/2+np.array([u[1], -u[0]])*.08), 0), math.atan2(u[1], u[0]), f"moss and weed on the weir's foot {i}")
    for i, (x, y, h) in enumerate(((8.3, -1.0, .8), (9.3, -.85, 1.0), (11.2, -.6, .7), (13.5, -.35, 1.0), (15.3, -.1, 1.2), (-5.6, -2.0, .6), (-8.4, -2.05, .7), (-3.3, .2, .6))):
        s.plant("reed", (x, y, max(g(x, y), -.55)-.05), h+.6, "it has seeded against the wattle", i*1.9)
    for i, (x, y, h) in enumerate(((8.8, -1.1, .30), (10.7, -.9, .34), (12.4, -.8, .28), (14.4, -.5, .32), (-7.0, -2.2, .28), (-4.3, -2.1, .30))):
        s.plant("lily", (x, y, .045), h, "drifted against the wattle", i*2.3)
    for i, (x, y, h) in enumerate(((8.9, -.85, .62), (9.6, -.70, .78), (10.9, -.62, .70), (12.0, -.45, .58), (13.0, -.35, .80), (14.3, -.20, .74), (8.1, -1.0, .70), (-5.1, -2.05, .55), (-7.7, -2.15, .60))):
        s.plant("leafy", (x, y, -.06), h, "broad leaves rooted in the silt at its foot", i*1.7)
    # traps the river sees: lying on the deck's edge, and hung over its side to drain
    for i, (x, z, a) in enumerate(((-6.35, 2.36, .2), (-5.75, 2.30, -.3), (-5.12, 2.38, .1))):
        def hung(i=i):
            m = Mesh()
            t = Mesh()
            t.add(riverside.creel((.52, .46, .56)[i], (.20, .18, .21)[i], i+20, .62), (0, 0, 0))
            m.add(t, (0, -.24, -.86-.02*i))
            for q in (-1, 1):
                craft.rope(m, [V(q*.10, -.24, -.34), V(q*.04, -.13, -.10), V(q*.02, -.02, .03), V(q*.02, .07, -.03)], .010, REED, sides=4, tail=False)
            return m
        s.put(f"Y_TrapHung{i}", hung, (x, -6.66, z+.62), a*.2, f"an eel trap hung over the rail {i}")
    # what they need by the door of the high house
    s.put("Y_PostTools", lambda: hang.tools(.8, 12, ("mallet", "adze", "awl")), (.72, .94, 4.6+1.72), 0, "tools on the high house's wall")
    s.put("Y_PostHank", lambda: base.many([lambda m: [hang.loop(m, V(0, -.05, 0), .60, .10, 7, .014, 1., 2), hang.loop(m, V(.42, -.05, -.06), .48, .08, 6, .012, .8, 3)]]), (2.65, .94, 4.6+1.75), 0, "lines on their pegs")
    s.put("Y_PostFloats", lambda: riverside.floats([(-.62, 0, .10), (0, -.03, -.10), (.62, 0, .08)], 8, .070, 21), (.68, .90, 4.6+2.02), 0, "net floats on their line by the door")
    s.put("Y_PostCloth", lambda: hang.hanging(.46, .92, "sail", (1.2, .74, .36), 4), (.24, .93, 4.6+1.62), 0, "the keepers' ochre by the door")
    s.put("Y_PostNet", lambda: lodge.netwall(.80, 1.10, 8), (3.10, 1.0, 4.6-.05), 0, "a net on its pegs")
    s.put("Y_PostRail", lambda: hang.washing(1.7, 4, 9), (.05, -.60, 4.6+1.05), 0, "washing on the high house's rail")
    for i, (x, y, k) in enumerate(((-.95, -.46, 0), (-.35, -.46, 1), (4.35, -.46, 2))):          # hung from the edge of its deck, over the water
        def under(k=k):
            m = Mesh()
            if k == 2:
                m.add(water.chimes(.5, 5, 9, (.30, .62)), (0, 0, -.10))
            elif k == 1:
                m.add(hang.netbag(.20, .60, .55, 12), (0, 0, -.02))
            else:
                m.add(riverside.creel(.70, .25, 44, .62), (0, 0, -1.25))
                for q in (-1, 1):
                    craft.rope(m, [V(q*.10, 0, -.57), V(q*.03, 0, -.3), V(0, 0, .02)], .010, REED, sides=4, tail=False)
            return m
        s.put(f"Y_PostUnder{k}", under, (x, y, 4.6-.24), .3*i, "what hangs under the high house's deck")
    s.put("Y_PostTrap", lambda: base.many([lambda m, k=k: m.add(riverside.creel((.58, .48)[k], (.21, .18)[k], k+30, .62), (.46*k, 0, 0)) for k in range(2)]), (.25, .62, 4.6), .2, "creels against the wall")
    for i, (x, y, h) in enumerate(((-3.35, -6.75, .30), (4.1, -5.7, .26), (9.2, -5.4, .30), (13.0, -5.6, .24), (-10.6, -9.0, .22), (-3.5, -9.0, .26), (6.6, -3.0, .30), (10.4, -3.6, .24))):
        s.plant("lily", (x, y, .045), h, "it drifts in and stays among the piles", i*1.7)
    for i, (x, y, h) in enumerate(((13.9, -5.4, 2.0), (14.6, -4.2, 2.4), (15.0, -5.6, 1.8), (-13.2, -6.6, 2.2), (-13.9, -7.4, 1.8), (-12.9, -7.8, 2.0))):
        s.plant("reed", (x, y, g(x, y)-.05), h, "the river's edge", i*1.3)
    s.put("Y_CreelA", lambda: riverside.creel(.62, .22, 1), (-6.45, -2.25, 2.2), 0, "a creel on the deck")
    s.put("Y_CreelB", lambda: base.many([lambda m, k=k: m.add(water.trap(.8, .19, k+3, 0), ((0, .06, .03)[k], (0, .40, .20)[k], (0, 0, .33)[k]), .1*k) for k in range(3)]), (-8.0, -6.15, 2.2), .1, "eel traps in a heap")
    s.put("Y_CreelA", None, (-5.05, -6.2, 2.2), 1.7, "another by it")
    s.put("Y_FloatHeap", lambda: riverside.floatheap(12, 5), (-7.55, -9.6, 1.0), .4, "net floats on the landing")
    s.put("Y_Tray", lambda: riverside.tray(.7, .8, 3, .06), (-8.7, -1.98, 2.2+1.55), 0, "a reed tray hung on the house")
    for i, (x, y, a) in enumerate(((13.6, -12.5, .3), (-14.6, -12.2, 1.2), (15.0, -7.6, 2.0))):
        s.put("Y_Drift", lambda: riverside.driftwood(1.9, 4), (x, y, max(g(x, y), 0)-.03), a, f"what the river left {i}")
    s.put("Y_CoilW", lambda: hang.coil(.30, 5), (-7.8, -12.6, 1.0), 0, "a line on the landing")
    s.put("Y_CoilG", lambda: hang.coil(.22, 6, .014, 3, (.55, .95, .80)), (-5.2, -5.9, 2.2), 0, "metal rope of the Kothringi")
    s.put("Y_OarsW", lambda: hang.oars(3, 2.6, 5), (-5.0, -1.92, 2.2), 0, "oars by the wall")
    s.put("Y_NetFrame", lambda: lodge.netframe(1.8, 1.5, 9), (13.7, .2, 2.2), -math.pi/2, "a net on its frame")
    s.put("Y_ChimeMaze", lambda: base.many([lambda m: [works.pole(m, (0, 0, -2.5), (0, 0, 2.1), .06, RIVER.wood, sides=6), works.pole(m, (0, 0, 2.0), (1.1, 0, 2.1), .03, RIVER.wood, sides=5), m.add(water.chimes(.9, 7, 4, (.2, .6)), (.60, 0, 2.04))]]), (6.2, 3.6, 0), .4, "chimes that say when a gar has come in")
    for i, (x, y) in enumerate(((-13.0, -9.0), (15.4, -16.5), (-14.2, 8.8), (15.2, 9.5))):
        s.plant("mangrove tree", (x, y, g(x, y)-.3), (9.5, 11., 12.5, 10.)[i], "it stood here before the weir", i*2.)
    potplants(s, "weir", ((-3.9, -6.2), (-10.2, -2.3), (9.9, -3.1)), 2.2)


def spike(s, g):
    RIBS, z0 = 24., .45
    for i, (x, y, a) in enumerate(((RIBS-3.0, -4.6, math.pi/2), (RIBS+2.9, 2.6, -math.pi/2))):
        s.put(f"Y_Taken{i}", lambda i=i: hang.line(2.0, ["skull", "joint", "feather", "teeth", "joint"], 15, i+4, True, 0, None, 1.4), (x, y, z0+2.75), a, f"what the beaten wore, hung between the ribs {i}")
        s.put(f"Y_TakenCords{i}", lambda: hang.cords(1.1, 1.7), (x, y, z0+2.75), a, f"its cords {i}")
    for i, y in enumerate((-5.6, -.4, 4.4)):
        s.put(f"Y_Swag{i}", lambda i=i: hang.line(6.2, ["teeth", "joint", "teeth", "skull"], 26, i, False, .7, None, 1.8), (RIBS, y, z0+4.9), 0, f"teeth strung from rib to rib {i}")

    def sling():          # a line made fast from rib to rib over the street, and what they took hung along it
        m = Mesh()
        p, q = V(-3.28, -1.38, 0), V(3.78, 1.38, .25)
        for k, drop in enumerate((.62, .95)):
            L = craft.sag(p-Z*.12*k, q-Z*.10*k, drop, 15)
            craft.rope(m, L, .020, REED, sides=5, tail=False, col=np.array([.62, .52, .42]))
            for t, h, what in ((3, .55, "skull"), (6, .40, "shield"), (10, .5, "bag")) if k == 0 else ((4, .35, "jaw"), (8, .6, "pot"), (12, .4, "skull")):
                o = np.asarray(L[t], float)
                craft.rope(m, [o+Z*.02, o-Z*h*.5+V(.01, .01, 0), o-Z*h], .011, REED, sides=4, tail=False, col=.55)
                at = o-Z*h
                if what == "shield":
                    m.add(hang.shield(.33, "scraped", True, 5, col=(.8, .45, .34)), at-Z*.33)
                elif what == "bag":
                    m.add(hang.netbag(.17, .45, .02, 5), at)
                elif what == "jaw":
                    bone.jawhung(m, at, .34, 3)
                elif what == "pot":
                    craft.turned(m, at-Z*.30, Z, [(0, .05), (.03, .13), (.10, .17), (.19, .15), (.25, .09), (.30, .10)], DARK, "beam0", sides=12, col=.45)
                else:
                    bone.beastskull(m, at-Z*.10, V(-.5, -.8, -.3), L=.30, seed=t)
        return m
    s.put("Y_RibSling", sling, (RIBS, -5.82, z0+3.0), 0, "a line from rib to rib with what they took hung on it")
    for i, (x, y) in enumerate(((19.4, -9.6), (20.0, 3.8), (28.9, -9.4), (-24.6, -2.2))):
        s.put("Y_Bones", bone.bonepile, (x, y, g(x, y)), i*1.4, f"bones thrown out {i}")
    s.put("Y_RackN", lambda: water.rack(2.6, 2.1, NAGA, seed=9), (18.9, 1.2, .45), 1.3, "meat in the smoke")
    import slough          # the way from the jaw to the skull and the camp, trodden to mud
    whole = (9.6, -23.4, 22.2, -5.4)

    def low(x, y):          # it lies lower where the planks from the jaw run over it
        t = min(1, max(0, ((x-14.8)*7.6+(y+10.0)*2.35)/(7.6**2+2.35**2)))
        return g(x, y)-.17*max(0, min(1, (1.25-math.hypot(x-14.8-7.6*t, y+10.0-2.35*t))/.4))
    ways = [[(13.6, -16.6), (16.0, -13.4), (18.4, -10.6), (21.0, -8.0)], [(12.4, -14.8), (15.2, -15.0), (18.2, -14.0), (20.8, -14.8)], [(17.0, -18.0), (17.4, -14.5), (18.8, -11.6), (19.6, -7.4)], [(13.4, -17.8), (15.4, -16.4), (17.6, -16.2)]]
    for i in range(3):
        for j in range(4):
            q = (9.6+4.2*i, -23.4+4.5*j, 13.8+4.2*i, -18.9+4.5*j)
            s.put(f"Y_Slough{i}{j}", lambda q=q: slough.tile(low, *q, ways, 3, whole), (0, 0, 0), 0, f"mud trodden between the jaw and the skull {i} {j}")
    camp = (11.2, -6.9, 20.0, 2.9)          # and on past the planks to the ribs
    for i in range(2):
        for j in range(2):
            q = (11.2+4.4*i, -6.9+4.9*j, 15.6+4.4*i, -2.0+4.9*j)
            s.put(f"Y_SloughN{i}{j}", lambda q=q: slough.tile(g, *q, [[(12.6, -5.6), (16.0, -4.4), (19.4, -4.6)], [(13.0, 1.4), (15.6, -1.2), (18.9, -3.6)]], 5, camp, .12), (0, 0, 0), 0, f"mud trodden between the planks and the ribs {i} {j}")
    q = chance("tufts")
    spots = []
    while len(spots) < 390:          # it keeps to where nobody walks
        x, y = q.uniform(12.5, 21.8), q.uniform(-20.6, -9.5)
        if min(math.hypot(x-(a[0]+(b[0]-a[0])*t), y-(a[1]+(b[1]-a[1])*t)) for w in ways for a, b in zip(w, w[1:]) for t in np.linspace(0, 1, 9)) > .42:
            spots += [(x+q.gauss(0, .16), y+q.gauss(0, .16), q.uniform(.10, .19)*(1.35 if x > 20.6 else 1.)) for _ in range(q.choice((1, 2, 3)))]
    for i in range(42):          # a plant's model keeps to a plant's count
        s.put(f"Y_SloughGrass{i}", lambda i=i: slough.tufts(g, spots[i::42], i, 38, (.20, .38, .14)), (0, 0, 0), 0, f"grass in the mud {i}")
    def boulder():
        m = Mesh()
        with weave.seen(True):
            slough.boulder(m, (0, 0, .10), (.50, .40, .33), 7, col=(.62, .62, .56), moss=.08)
        m.hull([V(x, y, z) for x in (-.4, .4) for y in (-.3, .3) for z in (-.2, .4)])
        return m
    s.put("Y_Boulder", boulder, (16.15, -13.35, g(16.15, -13.35)+.05), .4, "a stone with moss on it, by the way from the jaw")
    s.put("Y_SloughLitter", lambda: slough.litter(g, 11., -18., 20.6, -6.5, 4), (0, 0, 0), 0, "stones, sticks and roots in the mud")
    for i, (x, y, k, h) in enumerate(((12.9, -15.4, "fern", .9), (13.5, -14.9, "fern", .7), (12.3, -14.5, "fern", .8), (17.9, -19.3, "fern", .8), (22.4, -19.4, "leafy", .8))):
        s.plant(k, (x, y, g(x, y)-.03), h, "it grows where nobody treads", i*1.7)
    for key, make, x, y, a, what in (
            ("Y_CampTable", lambda: gear.table(1.5, .7, .70, NAGA, "bone"), 26.8, -2.6, math.pi/2, "the band's table"),
            ("Y_CampCask", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, seed=5), 26.9, .6, 0, "a cask of brine"),
            ("Y_CampCask", None, 25.9, -7.4, 2., "a cask of brine, south"),
            ("Y_CampMat", lambda: bone.rushmat(1.5, .8, 9), 22.9, -3.2, 1.45, "a mat to sit on"),
            ("Y_CampSeat", lambda: bone.stool(sides=18), 25.9, -2.7, 2., "a joint to sit on at the table"),
            ("Y_CampBales", lambda: base.many([lambda m, k=k: m.add(hang.bale(.7, .46, .36, k+7), ((0, .74, .36)[k], 0, (0, 0, .37)[k]), .07*k) for k in range(3)]), 22.3, -7.4, .5, "what they took, roped up"),
            ("Y_CampWood", lambda: hang.woodstack(.7, .5, 3, 8), 22.3, .3, .2, "wood for the fire")):
        s.put(key, make, (x, y, z0+.30 if 22.6 < x < 25.5 and key != "Y_CampBales" else max(g(x, y), z0-.02)), a, what)
    s.put("Y_Shield0", lambda: hang.shield(.40, "scraped", True, 3, col=(.9, .45, .32)), (19.86, -6.02, .45+1.6), 2.2, "a shield with the band's face on it")
    for i, (x, y, a) in enumerate(((-19.9, -3.2, 1.2), (-13.2, 4.0, -.6))):
        s.put(f"Y_Mask{i}", lambda i=i: base.many([lambda m: [works.pole(m, (0, 0, -.3), (0, 0, 2.3), .07, DARK, sides=7), m.add(hang.mask(.46, .70, "beast", "black", i+3), (0, -.07, 1.9)), m.add(hang.line(.5, "feather", 3, i+2), (0, -.05, 1.45))]]), (x, y, g(x, y)), a, f"a face on a post {i}")
    s.put("Y_Moulds", lambda: bone.dipped(1.2, 2, 1.5, 1, 4), (-22.0, -7.4, g(-22, -7.4)), .9, "rubber drying in the yard")
    s.put("Y_RackFire", lambda: water.rack(1.5, 1.75, NAGA, seed=12, deep=.7), (22.35, 1.9, z0+.10), math.pi/2, "strips drying by the band's fire")
    s.put("Y_HideFrame", lambda: bone.hideframe(1.7, 2.0, 3), (17.9, -5.2, g(17.9, -5.2)), .75, "a skin being scraped")
    s.put("Y_SpearsRow", lambda: bone.spears([(-1.3, 0), (1.3, .15)], 1.9, 21, .40, dressed=.9), (17.2, -7.2, g(17.2, -7.2)), .5, "spears of the beaten by the way in")


def steps(s, g):
    ZH, ZR, ZL = 3.6, 6.0, 1.2
    legs = lambda name, pts, z, **k: s.put(name, lambda: frame.piles(pts, g, COAST, 0., top=z-.26, **k), (0, 0, 0), 0, f"legs {name}")
    # a second rank of the town behind: open lofts on higher legs, reached over a bridge
    s.put("Y_BridgeN", lambda: frame.ropewalk(6.3, 1.1, .5, COAST, seed=3), (-8.9, 8.35, ZR), 1.02, "the bridge to the net loft")
    s.put("Y_LoftDeck", lambda: frame.deck(6.0, 6.0, who=COAST, edges="new", gaps=[("e", 3.2, 4.8)], seed=12), (-4.2, 16.6, ZR), 0, "the net loft's floor")
    legs("Y_LoftLegs", [(x, y) for x in (-6.8, -4.2, -1.6) for y in (14.0, 16.6, 19.2)], ZR)
    s.put("Y_Loft", lambda: house.shelter(4.6, 4.6, 2.5, COAST, "flare", 7, 1.15), (-4.2, 16.7, ZR), 0, "the net loft, open to the wind", kind="building")
    s.put("Y_LoftNet", lambda: hang.netdrape(3.6, 3.2, .7, 6, 4), (-4.2, 16.7, ZR+2.45), 0, "nets hung in the loft")
    s.put("Y_LoftHam", lambda: gear.hammock(2.5, who=COAST, posts=True), (-4.6, 17.6, ZR), .1, "a net bed in the loft")
    s.put("Y_LoftLamp", lambda: gear.lamp(COAST, "rope", drop=.4), (-4.2, 15.4, ZR+2.5), 0, "a lamp in the loft")
    s.put("Y_StairHigh", lambda: frame.stair(2.4, who=COAST, seed=11), (-1.2, 17.6, ZR), 0, "stair to the look-out")
    s.put("Y_HighDeck", lambda: frame.deck(3.6, 3.6, who=COAST, edges="nes", seed=13), (3.0, 17.6, ZR+2.4), 0, "the look-out's floor")
    legs("Y_HighLegs", [(x, y) for x in (1.5, 4.5) for y in (16.1, 19.1)], ZR+2.4)
    s.put("Y_High", lambda: house.shelter(2.7, 2.7, 2.3, COAST, "cone", 9, 1.25), (3.1, 17.6, ZR+2.4), 0, "the look-out over the drowned streets", kind="building")
    for i, (x, y, z) in enumerate(((-3.7, -5.62, ZH+2.55), (3.7, -5.62, ZH+2.55), (-12.6, -.4, ZR+2.3), (3.1, 16.4, ZR+2.4+2.2), (12.4, -7.9, ZL+2.35))):
        s.put("Y_LampEave", lambda: gear.lamp(COAST, "rope", drop=.35), (x, y, z), 0, f"a lamp under an eave {i}")
    # washing, cargo, pots, what hangs from eaves
    for i, (x, y, z, a, w) in enumerate(((-9.0, -1.05, ZR+1.75, 0, 5.0), (-2.6, -9.2, ZH+1.55, 0, 2.6), (13.6, 1.2, ZL+2.0, math.pi/2, 3.2))):
        s.put(f"Y_Wash{i}", lambda i=i, w=w: hang.washing(w, round(w*1.7), i+20), (x, y, z), a, f"washing {i}")
        for e in (-1, 1):
            if i == 2:          # over open water: its poles are driven into the bed
                s.put("Y_WashPoleDeep", lambda: base.many([lambda m: works.pole(m, (0, 0, -6.4), (0, 0, .15), .055, WOOD, tide=-3.1, sides=7)]), (x+e*w/2*math.cos(a), y+e*w/2*math.sin(a), z), 0, f"washing pole {i} {e}")
            else:
                s.put("Y_WashPole", lambda: base.many([lambda m: works.pole(m, (0, 0, -1.9), (0, 0, .15), .035, WOOD, sides=6)]), (x+e*w/2*math.cos(a), y+e*w/2*math.sin(a), z), 0, f"washing pole {i} {e}")
    s.put("Y_EaveA", lambda: hang.line(4.2, ["gourd", "shell", "float", "herb", "shell"], 15, 31), (1.0, -5.55, ZH+2.35), 0, "shells and gourds under the tavern's eave")
    s.put("Y_EaveB", lambda: hang.line(3.4, ["fish", "fish", "onion"], 14, 32), (4.35, -2.2, ZH+2.35), math.pi/2, "fish under the tavern's eave")
    s.put("Y_Jars", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, ("ware0", "ware1")[k % 2], .62+.1*(k % 3), .22+.03*(k % 2), seed=k), (.55*(k % 3), .5*(k//3), 0)) for k in range(5)]), (-12.0, 7.2, ZR), .1, "oil jars on the merchant's deck")
    s.put("Y_Bales", lambda: base.many([lambda m, k=k: m.add(hang.bale(.8, .5, .42, k), ((0, .85, .4)[k], 0, (0, 0, .43)[k]), .06*k) for k in range(3)]), (3.4, -8.6, ZH), .1, "bales waiting for a buyer")
    s.put("Y_Barrel", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, seed=2), (-4.4, -6.6, ZH), 0, "a barrel of salt by the door")
    potplants(s, "steps", ((-4.5, -9.3), (4.5, -9.3), (-5.6, -.9), (-12.2, -.8), (-12.2, 3.0), (-5.6, 5.0), (7.6, -5.1)), 0)
    for r, p in zip(s.refs[-7:], ((ZH,), (ZH,), (ZR,), (ZR,), (ZR,), (ZR,), (ZL,))):
        r["at"] = (r["at"][0], r["at"][1], p[0])
    for q, z in zip(s.plants[-7:], (ZH, ZH, ZR, ZR, ZR, ZR, ZL)):
        q["at"][2] += z

    def vent():          # a round light in the villa's brick, and what fell under it
        m = Mesh()
        mason.arch(m, (0, 0, 0), .24, .24, .17, .16, .05, 12, col=lambda P: old._weather(P, 0.), seed=3, key=False, a0=0., a1=2*math.pi)
        m.poly("SrDark", [V(.25*math.cos(a), -.004, .25*math.sin(a)) for a in np.linspace(0, 2*math.pi, 16)[:-1]], None, .10)
        for k in range(3):
            craft.member(m, (-.14+.14*k, -.02, -.24), (-.14+.14*k, -.02, .24), .022, .022, hang.IRON, "bar", arris=0, col=.8)
        return m
    s.put("Y_Vent", vent, (-.35, -4.8-.215, 1.35), 0, "a round light in the drowned villa's wall")

    def rubble():
        m = Mesh()
        R = chance("rubble")
        for k in range(30):
            x = R.uniform(-3.6, 3.6)
            if abs(x-.8) < 1.15:          # the villa's door is kept clear
                continue
            brick = k % 3
            mason.stone(m, (x, -R.uniform(.1, 1.1), -.42+R.uniform(0, .20)), (R.uniform(.2, .5), R.uniform(.2, .45), R.uniform(.25, .5)) if not brick else (.24, .12, .5), R.uniform(0, 3), R.uniform(-.2, .2), mason.STONE if not brick else mason.CLAYS, (lambda P: old._weather(P, .1)) if not brick else R.choice(mason.RED)*np.array([.44, .46, .42])*R.uniform(.7, 1.1), k)
        return m
    s.put("Y_Rubble", rubble, (0, -4.9, 0), 0, "what has fallen from the villa's wall")
    # the street that stood here: walls of coursed stone under the water, corner and course, one corner of each broken above it; fallen blocks and weed at their feet
    def ftone(P):          # wet and dark at the water's skin, green in the deep, dry and pale above
        P = np.asarray(P, float).reshape(-1, 3)
        n = .5+.5*np.sin(P[:, 0]*2.3+P[:, 1]*3.1+P[:, 2]*4)
        dry = np.clip((P[:, 2]-.10-.05*n)/.14, 0, 1)[:, None]
        wet = np.array([.50, .52, .46])*(1-np.array([.30, .12, .34])*np.clip(-P[:, 2]/2.2, 0, 1)[:, None])*(.80+.25*n)[:, None]
        skin = 1-.45*np.exp(-((P[:, 2]-.02)/.09)**2)[:, None]
        return (wet*(1-dry)+np.array([.86, .82, .74])*(.85+.2*n)[:, None]*dry)*skin
    ftone_ = lambda P: ftone(np.asarray(P, float).reshape(-1, 3)-V(0, 0, 3.))          # on the bed, whatever its own zero
    for i, (line, x, y, a, rise) in enumerate(((((0, 4.6), (0, 0), (7.4, 0)), -4.9, -17.4, .04, (0, .36, 0)), (((0, 0), (3.2, 0), (3.2, 2.4)), -10.4, -15.0, .10, (0, .30, 0)), (((0, 2.6), (0, 0), (3.6, 0)), 7.6, -16.6, -.12, (0, .34, 0)))):
        b_ = min(g(x, y), g(x+3, y))
        s.put(f"Y_Sunken{i}", lambda i=i, line=line, b_=b_, rise=rise: mason.sunken(line, (-.20, -.26, -.22)[i], b_, .60, i+2, ftone, rise=rise, weeds=False, body=False, stock=trove.PITTED, chips=2), (x, y, 0), a, f"the walls of a drowned house {i}")
        for k in (0, 1):
            s.put(f"Y_SunkLeg{i}{k}", lambda i=i, k=k, line=line, b_=b_: mason.sunkleg(line, k, (-.20, -.26, -.22)[i], b_, .60, i+2, ftone, stock=trove.PITTED), (x, y, 0), a, f"the wall under it, down to the bed {i} {k}")
            p, q = (np.array([*v, 0.]) for v in line[k:k+2])
            u = unit(q-p)
            o = V(u[1], -u[0], 0)
            top = (-.20, -.26, -.22)[i]-.64
            def mossy(p=p, q=q, o=o, top=top, i=i, k=k):
                m = Mesh()
                for e in (-1, 1):
                    m.add(trove.moss(p+o*e*.30+Z*top, q+o*e*.30+Z*top, o*e, 84, i*9+k*3+e, (.05, .32), (.50, .62, .28), (.020, .046), 4), (0, 0, 0))
                return m
            s.put(f"Y_Moss{i}{k}", mossy, (x, y, 0), a, f"weed on its ledges {i} {k}")

    def boulders(seed, floor, n=3):          # squared blocks that rolled: two or three stand out of the water, the rest lie on the bed
        m = Mesh()
        R = chance(("boulders", seed))
        for k in range(n):
            w = (1.15, .80, .58)[k]*R.uniform(.9, 1.1)
            x, y = ((-.15, .0), (.95, .35), (-.90, .48))[k]
            high = w*.95
            top = (.34, .18, .08)[k]
            mason.rock(m, (x, y, top-high), (w, w*R.uniform(.66, .84), high), R.uniform(0, 3), (R.uniform(-.24, .24), R.uniform(-.24, .24)), ftone, seed*10+k, 7, 15., .075, trove.PITTED)
            z = top-high+.10
            while z > floor:          # what it lies on, down to the bed
                w = w*R.uniform(1.05, 1.2)
                mason.rock(m, (x+R.uniform(-.28, .28), y+R.uniform(-.22, .22), z-.8), (w, w*.8, .92), R.uniform(0, 3), (R.uniform(-.06, .06), R.uniform(-.06, .06)), ftone, seed*70+k+int(z*9), 4, 13., .07, trove.PITTED)
                z -= .80
        for k in range(7):
            w = R.uniform(.35, .9)
            mason.rock(m, (R.gauss(0, 1.3), R.gauss(0, .8), floor-.12), (w, w*R.uniform(.6, .9), w*R.uniform(.5, .8)), R.uniform(0, 3), (R.uniform(-.3, .3), R.uniform(-.3, .3)), ftone, seed*30+k, 3, 9., .10, trove.PITTED)
        return m
    for i, (x, y, a) in enumerate(((-6.2, -19.3, .4), (6.9, -19.4, 1.1))):
        s.put(f"Y_Blocks{i}", lambda i=i, x=x, y=y: boulders(i+1, g(x, y)), (x, y, 0), a, f"fallen blocks {i}")
    for i, (x, y) in enumerate(((-2.2, -15.9), (-7.6, -13.2), (9.0, -14.9), (2.6, -15.4), (-7.4, -20.4))):
        s.put(f"Y_Kelp{i % 2}", lambda i=i: trove.weedbed(1.5, (.5, 1.5), 72, i), (x, y, g(x, y)), i*2., f"weed on the drowned floors {i}")
    for i, (x, y, a) in enumerate(((-7.25, -14.55, .10+math.pi/2+math.pi), (-4.6, -14.9, -math.pi/2), (-9.0, -15.35, .10), (-1.4, -17.75, .04), (8.9, -16.95, -.12))):
        s.put(f"Y_Tumble{i % 3}", lambda i=i: mason.tumble(2.8, 1.5, .8, i, ftone_, trove.PITTED), (x, y, g(x, y)), a, f"what came down off the drowned walls {i}")
    def sunkroof():          # what makes a drowned roof a roof: its ridge, a hole with the rafters bare, tiles that slid, weed
        m = Mesh()
        R = chance("sunk")
        ware = craft.Stock("SrClay", dict(all=(.05, .3)), 4., "stone")
        works.pole(m, (0, -4.1, -.03), (0, 4.1, -.03), .085, WOOD, sides=7, col=.5)
        for k in range(19):
            if k in (6, 7, 13):
                continue
            y = -4.0+.42*k
            craft.turned(m, V(R.uniform(-.03, .03), y, .02), V(R.uniform(-.05, .05), 1, R.uniform(-.04, .06)), [(0, .135), (.05, .145), (.40, .115), (.46, .12)], ware, "all", sides=9, col=np.array([1., .62, .46])*R.uniform(.55, .95))
        for k in range(34):
            x, y = R.uniform(-1.6, 1.6), R.uniform(-3.8, 2.6)          # the slopes end where the tiles do
            z = -.10-abs(x)*.50
            craft.member(m, V(x-.12, y, z+.03), V(x+.12, y+.04, z+R.uniform(.0, .06)), .22, .03, ware, "all", arris=.006, col=np.array([1., .60, .44])*R.uniform(.5, 1.))
        for e in (-1, 1):          # weed over the ridge, down its two sides
            mason.weed(m, (e*.13, -3.9), (e*.13, 3.9), .03, 34, .42, 71+e, (e, 0, 0), (.50, .70, .30))
        return m
    s.put("Y_SunkRoof", sunkroof, (-9.2, 3.4, .92), 0, "the ridge of the drowned roof")
    def moored():          # a slack line from each skiff to the nearest post
        m = Mesh()
        for a, b, sag in (((6.15, -9.75, .42), (7.7, -9.1, 1.7), .42), ((8.75, -12.75, .40), (7.7, -9.1, 1.7), .45), ((5.0, -13.7, .40), (-.4+3.3, -13.6, .6), .30)):
            craft.rope(m, craft.sag(a, b, sag, 9), .024, REED, sides=5, col=(1., .84, .60))
            craft.bind(m, V(*b), Z, .15, 4, REED, .022, sides=9)
        return m
    s.put("Y_Moored", moored, (0, 0, 0), 0, "mooring lines")
    s.put("Y_JarsRose", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, "ware0", (.95, .80, .88)[k], .30, seed=k+23), (.62*k, .06*(k % 2), 0)) for k in range(2)]), (-12.0, -.75, ZR), 0, "the merchant's oil jars at the end of her deck")
    s.put("Y_NetRose", lambda: water.net([(-1.5, 0, 0), (1.5, 0, 0), (1.3, .15, -1.7), (-1.2, .15, -1.5)], sag=.12, cell=.26, r=.013, seed=5), (-10.6, -1.25, ZR-.04), 0, "a net hung from the edge of her deck")
    s.put("Y_CasesLow", lambda: fittings.cases([(0, 0, 0, .1, (.68, .50, .46)), (.02, .02, .48, -.1, (.6, .46, .38))], 21), (10.25, -8.95, ZL), .2, "cases on the water boards")
    s.put("Y_NetLow", lambda: fittings.netheap(1.2, .85, .38, 7, .15, 7, r=.010), (8.7, -8.3, ZL), 1., "a net on the water boards")
    def watersteps(rise=2.4, run=2.6, w=3.0, n=10):          # thick treads, no two alike, green where the tide stands and weed on the lowest that are dry
        m = Mesh()
        R = chance("watersteps")
        for i in range(1, n+1):
            x, z = run*(i-.5)/n+.04, rise*i/n
            wet = z+ZL-rise
            c = np.array([.92, .90, .84]) if wet > .5 else np.array([.56, .66, .44]) if wet > .02 else np.array([.34, .42, .30])
            e = R.uniform(-.06, .06)
            joinery.plank(m, V(x+R.uniform(-.012, .012), -w/2-.06+e, z+R.uniform(-.008, .008)), V(x+R.uniform(-.012, .012), w/2+.06+e, z+R.uniform(-.012, .012)), .29*R.uniform(.93, 1.05), .075, WOOD, col=c*R.uniform(.86, 1.1), seed=i*7, hewn=1.5, nails=2, split=.5)
            craft.member(m, V(x+.10, -w/2+.06, z-.12), V(x+.10, w/2-.06, z-.12), .026, .13, WOOD, works.BOARDS[i % 4], up=(1, 0, 0), arris=0, col=c*.5)
            m.solid((x, 0, z-.05), (run/n+.05, w, .10))
        d = V(run, 0, rise)
        for y in (-w/2+.10, 0, w/2-.10):
            joinery.beam(m, V(-.05, y, -.16), d+V(-.02, y, -.17), .10, .24, WOOD, "beam1", col=np.array([.60, .60, .50]), seed=int(y*10)+9)
        return m
    s.put("Y_StepsW", watersteps, (10.6, -12.2, ZL-2.4), math.pi/2, "steps from the water boards down into the water")
    # statues to the waist in the water
    for i, (x, y, z, a) in enumerate(((-6.9, -10.2, -1.05, .12), (-11.6, -7.6, -1.85, 2.4))):
        s.put(f"Y_Statue{i}", lambda i=i: carved.figure(Mesh(), tall=2.9, col=(.62, .70, .52)) if i else carved.figure(Mesh(), tall=2.9, col=(.72, .74, .60)), (x, y, z), a, f"a statue of the drowned street {i}")
        s.put("Y_Plinth", lambda: base.many([lambda m: [m.box("SrWhite", (0, 0, -1.9), (1.2, 1.2, 1.95), col=(.55, .66, .52)), m.solid((0, 0, -.95), (1.2, 1.2, 1.9))]]), (x, y, z), a, f"its plinth {i}")


def soiled(m):
    """Goods that have lain on a quay: darker than the day they were sewn up."""
    return handworn.dim(m, (.62, .52, .40))


def harbour(s, g):
    import harbour as harbour_
    X0, BAYW, QZ, RZ = -26., 4.8, 1.2, 4.4
    # the town on the roof: an open loft, screens, washing, a hanging garden
    s.put("Y_ShedDeck", lambda: frame.deck(4.4, 3.6, who=ARCHON, edges="new", seed=21), (X0+BAYW*.75, 3.6, RZ+2.2), 0, "a loft's floor on the roof")
    s.put("Y_ShedLegs", lambda: frame.piles([(X0+BAYW*.75+x, y) for x in (-1.9, 1.9) for y in (2.1, 5.1)], RZ, ARCHON, -9, top=RZ+1.95, r=.10), (0, 0, 0), 0, "the loft's legs")
    s.put("Y_Shed", lambda: house.shelter(3.6, 2.9, 2.2, ARCHON, "flare", 14, 1.05), (X0+BAYW*.75, 3.7, RZ+2.2), 0, "the pilots' loft, open to the harbour", kind="building")
    s.put("Y_ShedLad", lambda: works.ladder(2.2, WOOD, REED, past=.9), (X0+BAYW*.75+2.55, 3.2, RZ), -math.pi/2, "the loft's ladder")
    s.put("Y_ShedHam", lambda: gear.hammock(2.5, who=ARCHON, posts=True), (X0+BAYW*.75, 4.2, RZ+2.2), 0, "a net bed for the watch")
    s.put("Y_ShedLamp", lambda: gear.lamp(ARCHON, "rope", drop=.35), (X0+BAYW*.75, 2.9, RZ+4.3), 0, "a lamp in the loft")
    s.put("Y_WashR", lambda: handworn.clothes(4.6, ("sheet", "shirt", "breeches", "sheet", "rag"), 40, .07), (X0+BAYW*3.25, .75, RZ+2.05), 0, "washing over the roof road")
    for e in (-1, 1):
        s.put("Y_WashPoleR", lambda: base.many([lambda m: works.pole(m, (0, 0, -2.05), (0, 0, .15), .035, WOOD, sides=6)]), (X0+BAYW*3.25+e*2.3, .75, RZ+2.05), 0, f"washing pole {e}")
    potplants(s, "roof", ((X0+1.2, .6), (X0+9.4, .6), (X0+14.6, .6), (X0+20.4, .6), (X0+23.2, .6)), RZ)
    # cargo on the quay
    for i in (0, 1):
        s.put(f"Y_BalesQ{i}", lambda i=i: base.many([lambda m, k=k: m.add(soiled(hang.bale(.85, .55, .46, k+4)), ((0, .92, .45, 1.8)[k], (0, .05, 0, 0)[k], (0, 0, .47, 0)[k]), .05*k) for k in ((0, 2), (1, 3))[i]]), (X0+7.3, -.55, QZ), 0, f"bales off a prize {i}")
    for i in (0, 1):
        s.put(f"Y_JarsQ{i}", lambda i=i: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, ("ware0", "ware1")[k % 2], .7+.08*(k % 3), .24, lid=WOOD, seed=k+3), (.56*(k % 4), .52*(k//4), 0)) for k in range(3*i, 3*i+3)]), (X0-3.9, -3.2, QZ), .05, f"sealed jars that go below {i}")
    s.put("Y_CoilQ", lambda: hang.coil(.36, 6, .03, 5), (X0+8.4, -2.9, QZ), 0, "a mooring cable")
    for i in range(5):
        x = X0+BAYW*i
        if i < 2:
            s.put(f"Y_Weed{i}", lambda i=i: shore.wallroots(3.4, 20, .9, i+60, lambda x: .15 if abs(x) < 1.35 else 0.), (x+2.4, 0, RZ-.35), 0, f"weed and roots on the brick {i}")
        else:
            s.put("Y_WeedQ", lambda: shore.wallroots(4.4, 16, .7, 62), (x+2.4, -2.79, QZ-.16), 0, f"weed and roots on the quay's face {i}")

    def rig(h, lean, yaw):          # the stays of a mast, with a net of ratlines on two of them
        m = Mesh()
        t = V(lean*h*math.cos(yaw), lean*h*math.sin(yaw), h-.4)
        F_ = [V(2.6*math.cos(a), 2.6*math.sin(a), .05) for a in (.3, .95, 2.4, 3.05, 4.6)]
        for q in F_:
            craft.rope(m, [q, (q+t)/2-Z*.12, t], .038, REED, sides=4, tail=False, col=.6)
            works.pole(m, q-Z*.4, q+Z*.35, .05, DARK, sides=6)
        for a, b in ((0, 1), (2, 3)):
            for s_ in np.linspace(.06, .74, 13):
                p, q = (F_[a]+(t-F_[a])*s_-Z*.48*s_*(1-s_), F_[b]+(t-F_[b])*s_-Z*.48*s_*(1-s_))
                craft.rope(m, [p, (p+q)/2-Z*.04, q], .018, REED, sides=3, tail=False, col=.7)
        return m
    for i, x in enumerate((1.5, 3.5)):
        s.put("Y_AwnQuayB", lambda: handworn.awning(2.9, 1.8, 2.9, .74, 2, (.84, .76, .60), 6, sag=.44, valance=.34), (X0+BAYW*x+2.4 if i else X0+BAYW+2.75, -1.25, QZ), 0, f"an awning over a store's door {i}")
    s.put("Y_CasesW", lambda: fittings.cases([(0, 0, 0, 0, (1.0, .62, .55)), (1.06, .04, 0, .1, (.85, .6, .5)), (.45, 0, .57, -.08, (.9, .55, .45))], 9), (-12.6, -.55, QZ), 0, "cases for the store")
    s.put("Y_CasesW2", lambda: fittings.cases([(0, 0, 0, 0, (.95, .62, .60)), (.98, .02, 0, -.05, (.8, .58, .48))], 15), (-6.9, -.52, QZ), 0, "cases by the last door")
    s.put("Y_JarsW", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, ("ware0", "ware1")[k % 2], .74-.10*(k % 2), .25, lid=WOOD, seed=k+13), ((0, .55, .28)[k], (0, .05, -.45)[k], 0)) for k in range(3)]), (-3.9, -.55, QZ), 0, "oil jars, sealed")
    s.put("Y_NetW", lambda: galley.seine(1.4, .9, .40, 6), (-8.2, -.85, QZ), .1, "a net on the landing")
    s.put("Y_BarrelQ", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, seed=5), (-16.05, -.62, QZ), 0, "a barrel on the landing")
    s.put("Y_BarrelQ", None, (-15.34, -.58, QZ), 1.1, "a second barrel, clear of the vault's door")
    s.put("Y_BalesW", lambda: base.many([lambda m, k=k: m.add(soiled(hang.bale(.8, .5, .44, k+11)), ((0, .88, .42)[k], 0, (0, 0, .45)[k]), .05*k) for k in range(2)]), (-9.4, -.62, QZ), 0, "bales for the hoist")
    for i in (2, 3, 4):
        s.plant("fern", (X0+BAYW*i+.55, -.16, RZ-.22), .7, "it has rooted in the brick", i*1.3)
        s.plant("leafy", (X0+BAYW*i-.5, -2.95, .35), .6, "it grows where the tide leaves the pier", i*2.)
    s.put("Y_RigA", lambda: rig(12., .10, .5), (12.4, 1.6, g(12.4, 1.6)), 0, "the stays of the first mast")
    s.put("Y_RigB", lambda: rig(9.5, -.12, .2), (20.4, .6, g(20, .6)), 0, "the stays of the leaning mast")
    for i in range(5):
        s.put("Y_LampArch", lambda: gear.lamp(ARCHON, "rope", drop=.30), (X0+BAYW*i+2.4, .20, QZ+2.45), 0, f"a lamp under the arch {i}")
    # the haulers' shore
    hx, hy = 17.4, 9.0

    def flue(x, y, z, high, r, k):          # a pipe that comes out through her side and stands up past her keel, in her own measure
        def make():
            m = Mesh()
            fittings.collar(m, (x, y+.02, z), r, hang.V(0, 1, .45), r+.10, (.74, .72, .70))
            o = V(x, y+.42, z+.02)
            fittings.pipe(m, [(x, y-.15, z), o, V(x, y+.42, high)], r, .5, (.70, .76, .80), seed=k, sheet=(mason.STONE, "all"))
            t = V(x, y+.42, high)
            craft.turned(m, t+Z*.10, Z, [(0, r*2.), (.02, r*2.1), (.17, r*.45), (.18, .003)], hang.IRON, "plate", 12, fittings.RUST)
            for a in (.3, 2.4, 4.5):
                craft.rope(m, [t+V(r*.9*math.cos(a), r*.9*math.sin(a), -.05), t+V(r*1.5*math.cos(a), r*1.5*math.sin(a), .12)], .012, hang.IRON, "bar", sides=4, tail=False)
            for h in (.42, .72):          # stays back to her planks
                q = V(x, y+.42, z+(3.2-z)*h)
                craft.member(m, q, V(x, y-.55*h, z+(3.2-z)*h), .03, .05, hang.IRON, "strap", arris=0, col=fittings.RUST)
            return m
        return make
    HT = harbour_.HTURN
    s.put("Y_Pipe", flue(1.26, 1.86, 2.42, 4.75, .15, 0), harbour_.HULLAT, HT, "the galley's pipe, out through her side")
    s.put("Y_Pipe2", flue(4.32, 1.16, 2.22, 4.05, .12, 1), harbour_.HULLAT, HT, "a second pipe, from the bow end")
    s.put("Y_Furled", lambda: fittings.furled(5.4, .20, 3), (12.4+.10*8.2*math.cos(.5)+.2*math.sin(.5), 1.6+.10*8.2*math.sin(.5)-.2*math.cos(.5), g(12.4, 1.6)+8.13), .5, "a seine rolled up on the yard")
    for i, (x, y, a) in enumerate(((11.2, 1.7, .4), (16.0, -2.4, 1.9), (13.6, -6.6, 3.0))):
        s.put("Y_NetHeap", lambda: galley.seine(2.0, 1.5, .66, 4), (x, y, g(x, y)-.03), a, f"a seine thrown down to dry {i}")
    s.put("Y_CasesE", lambda: fittings.cases([(0, 0, 0, .1, (1.1, .7, .6)), (1.2, .1, 0, -.2, (.9, .65, .55)), (.5, .05, .62, .05, (.9, .6, .5)), (-1.0, .3, 0, .6, (.8, .6, .5))], 3), (17.2, 1.8, g(17.2, 1.8)-.02), .35, "cases off the last lighter")
    s.put("Y_Slip2", lambda: shore.rungs(7.4, 2.1, 1.85, 3), (6.9, -3.7, -.52), .40, "the slip up to the house: beams, planks and stakes")
    for i in (2, 3, 4, 5):          # what the water leaves: on the quay's front, on the stairs, on the piles that stand in it
        s.put(f"Y_Tide{i}", lambda i=i: harbour_.tidequay(i > 2, i < 5, i), (X0+BAYW*i, -2.8, 0), 0, f"moss and shell at the quay's foot {i}")
    s.put("Y_TideStair", harbour_.tidestair, harbour_.STAIRAT, 0, "moss and shell on the broad stair")
    s.put("Y_TideStairW", lambda: harbour_.tidesteps(3.6, .34, 1.7, cheek=False), (X0+2.4, -4.2, 0), -math.pi/2, "moss and shell on the water stairs")
    s.put("Y_TideW", lambda: base.many([lambda m: tideline.wall(m, (0, 0, 0), (1, 0), (0, -1), 5.0, .42, crust=handworn.TIDE, leaf=REED, seed=8)]), (X0+4.55, -4.206, 0), 0, "moss and shell at the west quay's foot")
    legs = ((X0-5.6, -6.2), (X0-3.6, -6.2), (X0-5.6, -4.6))
    s.put("Y_TideLegs", lambda: harbour_.tidelegs([(frame.piles(legs, -3., ARCHON, 0., top=QZ-.26, brace=False), (0, 0, 0))], legs), (0, 0, 0), 0, "moss and shell on the legs of the quay's timber end")

    def moor():          # the slip boat's line to its post
        m = Mesh()
        b = V(15.3, -7.5, g(15.3, -7.5))
        works.pole(m, b-Z*.5, b+Z*.95, .09, DARK, sides=7)
        craft.rope(m, craft.sag(V(12.45, -9.0, .52), b+Z*.62, .30, 9), .022, REED, sides=5, col=(1., .84, .60))
        craft.bind(m, b+Z*.62, Z, .10, 4, REED, .020, sides=9)
        return m
    s.put("Y_Moor", moor, (0, 0, 0), 0, "a boat's line")
    for i, (x, y, t) in enumerate(((-1.7, 2.2, 1.2), (-1.3, 4.0, 1.4), (-.9, 6.0, 1.2), (8.6, -7.2, 1.2), (8.9, -10.4, 1.3), (9.0, .9, 1.))):
        s.plant(("leafy", "reed", "leafy", "reed", "reed", "reed")[i], (x, y, max(g(x, y), -.5)-.03), t, "the bank grows over", i*1.7)
    for i, (x, y, k, a) in enumerate(((-1.35, 1.0, 1.25, .4), (9.9, -7.0, .9, 1.9), (8.0, -14.9, 1.15, 3.1), (9.7, 5.4, 1., 4.4))):          # the bank's own growth, where the tide has washed the mud from it
        s.put(f"Y_Props{i}", lambda i=i, k=k: fittings.proproots(8+i % 3, 1.45*k, 1.35*k, i+5), (x, y, max(g(x, y), -.75)-.05), a, f"mangrove roots at the water's edge {i}")
    for i, (x, y) in enumerate(((13.6, -9.9), (17.6, 3.4), (12.9, 8.2))):
        s.put(f"Y_Stake{i % 2}", lambda i=i: bone.totem(2.3+.3*(i % 2), .19, SOUL, "stake", i+3), (x, y, g(x, y)-.1), i*1.3, f"a carved post on the shore {i}")
    s.put("Y_WashE", lambda: handworn.clothes(4.2, ("sheet", "shirt", "breeches", "sheet", "shirt"), 41, .07), (11.2, 2.6, 2.9), .5, "washing between the masts")
    s.put("Y_CoilE", lambda: hang.coil(.55, 7, .05, 6), (14.4, 1.6, g(14.4, 1.6)), 0, "hauling cable, as thick as a wrist")
    s.put("Y_CoilE2", lambda: hang.coil(.42, 5, .04, 7), (19.6, 6.6, g(19.6, 6.6)), 1, "hauling cable")
    s.put("Y_Oars", lambda: hang.oars(4, 3.0, 9), (15.2, 6.4, g(15.2, 6.4)), .42, "sweeps against her side")

    def strakes():          # planks off a wreck, sorted and stacked
        m = Mesh()
        R = chance("strakes")
        for k in range(11):
            y, z = (k % 4)*.30, .07+.11*(k//4)
            craft.member(m, (-1.7+R.uniform(-.2, .2), y, z), (1.6+R.uniform(-.3, .3), y+R.uniform(-.05, .05), z), .26, .08, DARK, works.BOARDS[k % 4], arris=.01, col=np.array([1., .95, .88])*R.uniform(.7, 1.25)*(np.array([.55, .85, .85]) if k in (3, 8) else 1.), seed=k)
        m.solid((0, .45, .2), (3.4, 1.3, .4))
        return m
    s.put("Y_Strakes", strakes, (15.4, -4.4, g(15.4, -4.4)), .5, "her planks, sorted")

    for i, (x, y, t) in enumerate(((10.4, -8.6, .9), (16.2, -8.4, 1.0), (12.4, 3.6, 1.1), (18.0, -6.6, .7), (23.4, -4.8, 1.0))):
        s.plant(("leafy", "fern", "reed")[i % 3], (x, y, g(x, y)-.03), t, "it has grown up between the wrecks", i*1.9)
    # her sides, mended; the shore a tide has been over
    s.put("Y_Patched", lambda: ship.patched(harbour_.HULL["l"], harbour_.HULL["b"], harbour_.HULL["d"], harbour_.HULL["post"],
                                            [(1, .36, .42, 1.3, .62, "plank"), (1, .44, .24, 1.0, .7, "lead"), (1, .595, .66, .9, .95, "hatch"), (1, .64, .30, 1.5, .5, "plank"), (1, .82, .45, 1.2, .6, "plank"), (1, .80, .24, .8, .5, "lead"), (1, .52, .46, .8, .4, "plank"), (-1, .5, .4, 1.2, .6, "plank")],
                                            [(1, .35, .66, .19), (1, .86, .62, .16)], 3), harbour_.HULLAT, HT, "what has been nailed over her since")
    edge = lambda y: next(x for x in np.arange(1., 16., .1) if g(x, y) > .03)          # where the bank comes out of the water
    shore_ = [(edge(y), y) for y in np.linspace(-17, 7, 23)]
    for i in range(4):
        s.put(f"Y_WrackE{i}", lambda i=i: shore.wrack([(x+.5, y) for x, y in shore_[i*5:i*5+7]], 2.0, 20+i, 32, 26, 30, g), (0, 0, 0), 0, f"what the tide left on the haulers' bank {i}")
        s.put(f"Y_WrackF{i}", lambda i=i: shore.wrack([(x+3.0, y) for x, y in shore_[i*5:i*5+7]], 3.0, 30+i, 22, 30, 70, g), (0, 0, 0), 0, f"what is trodden into the haulers' ground {i}")
    for i, (x, y, a_) in enumerate(((4.6, -9.6, .4), (5.0, -5.4, 2.2), (4.2, -12.4, 1.1), (5.6, -1.6, 4.), (2.6, -14.6, 5.2), (3.4, -7.4, 3.))):
        s.put(f"Y_PadsE{i % 3}", lambda i=i: shore.pads((1.9, 1.5, 2.4)[i % 3], (17, 12, 24)[i % 3], i % 3), (x, y, .012), a_, f"lily pads off the bank {i}")
    for i, (x, y) in enumerate(((7.4, -6.4), (7.0, -10.8), (7.8, -1.2), (7.2, 2.6), (8.0, -8.6))):
        s.put(f"Y_RushesE{i % 3}", lambda i=i: shore.rushes((.50, .38, .62)[i % 3], (1.15, .85, 1.4)[i % 3], (66, 48, 80)[i % 3], i % 3), (x, y, max(g(x, y), -.2)+.02), i*1.3, f"rushes on the bank {i}")
    # what stands about on a working quay
    for i, (x, y, z_, a_) in enumerate(((-13.15, -.62, 0, .3), (-17.35, -.55, 0, 1.2))):
        s.put("Y_BarrelBig", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, h=1.06, r=.36, seed=8), (x, y, QZ+z_), a_, f"a great cask {i}")
    for i, (x, y, a_) in enumerate(((-14.45, -.60, .2), (-12.55, -1.30, 2.6), (-2.75, -1.35, 1.9))):
        s.put("Y_BarrelSmall", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, h=.60, r=.215, seed=9), (x, y, QZ), a_, f"a keg {i}")
    for i, (x, y, a_) in enumerate(((-13.75, -1.25, .35), (-17.2, -1.45, -.3))):
        s.put("Y_BarrelLying", lambda: harbour_.lying(.86, .29, 5), (x, y, QZ), a_, f"a cask laid on its side {i}")
    s.put("Y_HandCart", harbour_.handcart, (-15.3, -1.65, QZ), .30, "a porter's cart")
    s.put("Y_BalesSack", lambda: base.many([lambda m: [drape.sack(m, (x, y, z_), YARN, .60, .22, c, seed=k, yaw=k*1.3, lean=(.03*(k % 3-1), .02)) for k, (x, y, z_, c) in enumerate(((0, 0, 0, .9), (.50, .05, 0, .72), (.24, -.42, 0, .82)))]]), (-20.3, -.62, QZ), 0, "sacks off the lighter")
    for i, (x, y) in enumerate(((-16.6, -2.1), (-12.2, -2.1))):
        s.put("Y_CoilQ", None, (x, y, QZ), i*2.+1, f"a cable let down in a coil {i}")
    s.put("Y_JarsS", lambda: base.many([lambda m: [m.add(wares.jar(hang.GOODS, w, h, r, lid=l, seed=k+31), (x, y, 0)) for k, (x, y, h, r, w, l) in enumerate(((0, 0, .98, .34, "ware0", None), (-.68, -.12, .62, .30, "ware1", None), (-.30, -.58, .44, .19, "ware1", WOOD), (.52, -.34, .56, .17, "ware0", WOOD)))]]), (-8.75, -1.15, QZ), .2, "jars of four sizes at the head of the stair")
    import mire          # the landing's ground: trodden by everyone who drags a boat over it
    whole = (2.4, -22.4, 15.2, .8)
    ways = [[(7.2, -12.0), (9.4, -10.2), (12.6, -8.8)], [(8.0, -3.4), (10.2, -4.6), (13.2, -6.2)], [(9.0, -13.4), (10.6, -9.0), (10.4, -4.0), (11.6, -1.2)], [(7.4, -7.6), (10.4, -7.0), (13.2, -4.0)], [(4.6, -15.2), (7.4, -14.2), (10.6, -12.0)], [(6.4, -18.4), (8.4, -14.6), (12.4, -11.2)]]
    clods = lambda x, y: g(x, y)+max(0., .034+.045*math.sin(x*2.9+1.3*math.sin(y*1.7))*math.cos(y*3.3+.8*math.sin(x*2.1))+.030*math.sin(x*6.1+y*2.3)*math.sin(y*5.7-x*1.9))*min(1., max(0., (15.2-x)/1.5))
    plain_, soft_ = clods, lambda x, y: .5+.25*math.sin(x*3.1+1.7*math.sin(y*2.3))+.25*math.sin(y*4.3+1.2*math.sin(x*3.7))
    spit = lambda x, y: min(1., max(0., (9.4-x)/1.2))*min(1., max(0., (-12.9-y)/.9))
    lip = lambda x, y: .15+.11*soft_(x, y)          # where the water has bitten into the bank: the height its cut edge starts at
    def clods(x, y):          # under the cut the mud has slumped and is washed thin; over it the bank stands a hand high and runs out inland
        h = plain_(x, y)
        k = spit(x, y)
        if k <= 0:
            return h
        e = min(1., max(0., (h-lip(x, y))/.055))
        return h+k*(e*(.10+.20*soft_(y*.7, x*.7))*min(1., max(0., (.95-h)/.35))-(1-e)*.05*(h > -.2))
    for i in range(3):
        for j in range(5):
            q = (2.4+12.8*i/3, -22.4+23.2*j/5, 2.4+12.8*(i+1)/3, -22.4+23.2*(j+1)/5)
            s.put(f"Y_Mire{i}{j}", lambda q=q: handworn.dim(mire.bank(clods, *q, ways, 3, whole, .125), (.70, .72, .74)), (0, 0, 0), 0, f"mud trodden on the haulers' landing {i} {j}")
    s.put("Y_MireLitter", lambda: mire.litter(g, 7.0, -15., 14.3, -.6, 4, 56, 30, 3), (0, 0, 0), 0, "stones, sticks and roots in the mud")
    s.put("Y_MireEdge", lambda: handworn.dim(mire.litter(g, 8.4, -14.8, 12.6, -8.2, 9, 64, 16, 2), 1.5, ("SrWhite",)), (0, 0, 0), 0, "stones and roots the river has washed out of the bank")
    s.put("Y_MireSpit", lambda: mire.litter(clods, 3.6, -19.5, 9.4, -12.4, 12, 24, 26, 2), (0, 0, 0), 0, "stones, sticks and roots on the spit")

    def shingle(k):          # stones of three sizes that the water has washed out of the spit: most lie under the cut, the great ones sit in it to their shoulders
        m = Mesh()
        q = base.chance(("shingle", k))
        R_, count, n = ((.27, 15, 3), (.115, 42, 2), (.050, 90, 1))[k]
        got = []
        for _ in range(9000):
            if len(got) >= count:
                break
            x, y = q.uniform(2.8, 9.2), q.uniform(-19.4, -12.9)
            h = plain_(x, y)
            d = h-lip(x, y)
            if not (-.34 < d < .05 or d >= .05 and q.random() < (.05, .035, .02)[k]) or h < -.22:
                continue
            r = R_*q.uniform(.62, 1.25)*(1.5 if k == 0 and len(got) < 3 else 1)
            if any((x-a)**2+(y-b)**2 < (r+c)**2*(.9, .7, .4)[k] for a, b, c in got):
                continue
            got.append((x, y, r))
            z = clods(x, y)
            pale = np.array([(.46, .44, .38), (.38, .36, .31), (.54, .49, .40), (.33, .34, .30)][q.randrange(4)])*q.uniform(.75, 1.15)
            skin = lambda P, pale=pale, z=z: pale*np.where(np.asarray(P).reshape(-1, 3)[:, 2:3] < .07, np.array([.48, .52, .44]), 1.)          # wet to the tide's own height
            mason.rock(m, (x, y, z-r*(.62, .42, .30)[k]), (r*2*q.uniform(.95, 1.4), r*1.75, r*q.uniform(1.3, 1.75)), q.uniform(0, 6), (q.uniform(-.25, .25), q.uniform(-.25, .25)), skin, k*300+len(got), n, 3.2, .13)
        return m
    for k in range(3):
        s.put(f"Y_Shingle{k}", lambda k=k: shingle(k), (0, 0, 0), 0, f"stones washed out of the spit {k}")

    def cutroots():          # what held the bank together, hanging out of its cut edge
        m = Mesh()
        q = base.chance("cutroots")
        n = 0
        for _ in range(20000):
            x, y = q.uniform(2.8, 9.0), q.uniform(-19.4, -12.9)
            h = plain_(x, y)
            if not .05 < h-lip(x, y) < .085 or n >= 76:
                continue
            n += 1
            gx, gy = (plain_(x+.1, y)-plain_(x-.1, y)), (plain_(x, y+.1)-plain_(x, y-.1))
            o = -V(gx, gy, 0)/max(1e-6, math.hypot(gx, gy))
            side = V(-o[1], o[0], 0)*q.uniform(-.16, .16)
            z = clods(x, y)
            l, r = q.uniform(.16, .42), q.choice((.006, .009, .009, .016, .024))
            p = V(x, y, z)
            foot = p+o*l+side*2
            foot[2] = clods(foot[0], foot[1])+r*.5
            craft.rope(m, [p-o*.22-Z*.035, p+Z*r*.6, p+o*l*.42+side-Z*.07, foot, foot+o*l*.3+side-Z*.05], r, WOOD, "beam0", sides=3, tail=False, col=np.array([.62, .48, .36])*q.uniform(.6, 1.1))
        return m
    s.put("Y_CutRoots", cutroots, (0, 0, 0), 0, "roots out of the spit's cut edge")
    west = [(next((x for x in np.arange(2., 9., .05) if plain_(x, y) > .03), 9.), y) for y in np.linspace(-19.3, -13.4, 9)]
    s.put("Y_WrackSpit", lambda: shore.wrack([(x+.12, y) for x, y in west], .55, 44, 34, 30, 26, clods), (0, 0, 0), 0, "the tide's line on the spit")

    def rocks(k):          # what the bank is made of, where the water has taken the mud from it
        m = Mesh()
        q = base.chance(("rocks", k))
        for n in range(16):
            y = (-17.5, -12.5, -6.6, -1.6)[k]+q.uniform(-2.4, 2.4)
            if abs(y+9) < 1.6 or abs(y+3.0) < 1.5:
                continue
            x, r = edge(y)+q.uniform(-.5, .8), q.uniform(.08, .19)*(1.5 if n == 4 else 1.)
            mason.rock(m, (x, y, g(x, y)+r*.10), (r*2.*q.uniform(.8, 1.3), r*1.6, r*1.3), q.uniform(0, 6), (q.uniform(-.2, .2), q.uniform(-.2, .2)), np.array([.34, .32, .27])*q.uniform(.7, 1.2), n+19*k)
        return m
    for k in range(4):
        s.put(f"Y_Rocks{k}", lambda k=k: rocks(k), (0, 0, 0), 0, f"stones at the water's edge {k}")
    # the haulers' gear, where it was let go
    for i, (x, y, a) in enumerate(((11.9, -14.4, 2.2), (13.3, -7.5, .9), (10.9, -2.0, 1.2))):
        s.put("Y_NetHeap", None, (x, y, g(x, y)-.03), a, f"a seine thrown down by the boats {i}")
    s.put("Y_Sledge", harbour_.sledge, (13.6, -10.9, g(13.6, -10.9)+.02), .35, "the sledge that nets and wood are dragged up on")
    s.put("Y_Sledge", None, (9.8, 1.6, g(9.8, 1.6)+.02), 2.1, "a second sledge by the first mast")
    s.put("Y_TrapsE", lambda: base.many([lambda m, k=k: m.add(water.trap(.8, .19, k+3, 0), ((0, .06, .03)[k], (0, .40, .20)[k], (0, 0, .33)[k]), .1*k) for k in range(3)]), (15.9, -11.2, g(15.9, -11.2)), .8, "eel traps in a heap")
    s.put("Y_CreelE", lambda: riverside.creel(.62, .22, 1), (12.1, -3.5, g(12.1, -3.5)), 0, "a creel by the rack")
    for i, (x, y) in enumerate(((12.7, -3.2), (16.4, -10.4), (11.0, -11.2), (18.9, -2.9))):
        s.put("Y_CreelE", None, (x, y, g(x, y)), 1.3+i*2., f"a creel on the bank {i}")
    def woodpile():          # split for the smoke fires: three courses between two stakes, ends to the water
        m = Mesh()
        q = base.chance("woodpile")
        for k in range(4):
            for i in range(8-k % 2):
                x, z = -.66+.19*i+.09*(k % 2)+q.uniform(-.015, .015), .02+.135*k
                handworn.splitlog(m, V(x, -.34-q.uniform(0, .07), z), V(x+q.uniform(-.02, .02), .34, z), q.uniform(.086, .104), (.5, .5, .25)[(i+k) % 3], (0., math.pi, .2)[(i*3+k) % 3], k*9+i)
        for x in (-.84, .84):
            handworn.hewn(m, (x, 0, -.3), (x*1.03, 0, .78), .04, WOOD, sides=6, seed=int(x*9)+3, steps=3)
        m.solid((0, 0, .28), (1.6, .7, .56))
        return m
    for i, (x, y, a_) in enumerate(((14.3, -6.3, -.5), (15.6, -8.9, .35), (14.4, -14.6, .2), (19.8, -.4, 1.3))):
        s.put("Y_WoodPile", woodpile, (x, y, g(x, y)), a_, f"split wood for the smoke fires {i}")
    # the quay's end, where the marsh has hold of it
    from lite import grown
    def grasp(a, b, k):
        m = Mesh()
        grown.overgrow(m, lambda a, h: (V(.14, a, h), V(1., 0, 0)), (a, b), (.1, 4.0), shore.ROOT, None, k, .085, .80, 1., .30, np.array([.80, .66, .50]))
        return m
    for i, (a, b) in enumerate(((.3, 2.7), (2.9, 5.4))):
        s.put(f"Y_Grasp{i}", lambda a=a, b=b, i=i: grasp(a, b, 5+i), (X0+BAYW*5, 0, 0), 0, f"roots over the arcade's end {i}")
    for i, (x, y, k, a) in enumerate(((-.7, 1.6, 1.5, 1.1), (-.9, 2.9, 1.5, 2.9), (-.5, 4.6, 1.3, 5.0), (-.75, .1, 1.55, 3.9), (.55, .9, 1.6, .3), (-1.05, -1.2, 1.15, 2.2), (.9, 2.3, 1.45, 4.6))):
        s.put(f"Y_PropsQ{i}", lambda i=i, k=k: fittings.proproots(13, 1.35*k, 1.30*k, i+15), (x, y, max(g(x, y), -.75)-.05), a, f"mangrove roots on the bank by the quay {i}")
    for i, (x, y, z, t) in enumerate(((-1.75, .9, 3.9, .9), (-1.75, 2.4, 4.1, 1.1), (-1.7, 4.2, 3.8, 1.), (-1.5, 1.6, 1.6, .9), (-1.2, 3.4, 1.0, 1.2))):
        s.plant(("leafy", "fern")[i % 2], (x, y, max(z, g(x, y))-.05), t, "it has come over the arcade's end", i*1.9)
    for i in (2, 3, 4):
        s.put(f"Y_ArchWeed{i % 2}", lambda i=i: shore.archweed(1.3, 1.0, 16, i, long=.20), (X0+BAYW*i+2.4, -2.88, -.34), 0, f"moss hung from the low arch {i}")
    s.put("Y_SnagE", lambda: shore.drift(3.9, .12, 11, (.60, .50, .40), 6), (6.4, -12.2, .0), 1.2, "a drowned tree by the slip")
    for i, (x, y) in enumerate(((14.9, -1.0), (18.6, -4.9))):
        s.put("Y_Camp", lambda: shore.campfire(.55, 1), (x, y, g(x, y)), i*2., f"a fire on the shore {i}")
    for i, (x, y, a_) in enumerate(((12.0, 3.6, .2), (16.4, -3.6, 1.), (13.0, -2.0, 2.))):
        s.put("Y_CasesF", lambda: fittings.cases([(0, 0, 0, .1, (.9, .58, .44)), (.95, .12, 0, -.3, (.7, .5, .38)), (.35, .05, .52, .15, (.8, .55, .42))], 21), (x, y, g(x, y)-.02), a_, f"cases above the tide {i}")
    for i, (x, y, a) in enumerate(((12.0, -6.9, 1.9), (18.9, -9.4, 2.6))):
        s.put("Y_CasesF", None, (x, y, g(x, y)-.02), a, f"cases off the boats {i}")
    for i, (x, y) in enumerate(((X0+15.9, -.60), (X0+22.9, -.62))):          # more of what a quay is for
        s.put("Y_BarrelQ", None, (x, y, QZ), i*1.4, f"a barrel against the wall {i}")
    for i, (key, x, y, a) in enumerate((("Y_BarrelQ", -11.1, -2.1, .3), ("Y_BarrelQ", -10.45, -2.25, 2.), ("Y_CasesW2", -9.5, -2.1, .1), ("Y_JarsW", -7.5, -2.05, 2.6), ("Y_BarrelQ", -6.75, -2.15, 1.),
                                        ("Y_CasesW", -6.1, -.62, 0.), ("Y_BarrelQ", -2.45, -.5, .5), ("Y_BarrelQ", -11.9, -.5, 3.), ("Y_BalesW", -5.6, -2.1, .05), ("Y_BarrelQ", -7.35, -.55, 2.2), ("Y_BarrelQ", -16.7, -3.5, 2.2), ("Y_BarrelQ", -17.35, -3.7, .2))):
        s.put(key, None, (x, y, QZ), a, f"cargo on the quay {i}")
    for i, (x, y) in enumerate(((X0+17.1, -.62), (X0+20.0, -.6))):
        s.put("Y_JarsW", None, (x, y, QZ), 1.+i, f"more oil jars {i}")
    s.put("Y_Strakes", None, (24.6, -7.6, g(24.6, -7.6)), 1.9, "her planks, sorted, by the slip")


def gallery(s, g):
    F, U, B = .95, burnt.UP, burnt.BAY
    for i, (x, y, a) in enumerate(((-3.2, -16.2, .2), (8.4, -16.0, 2.4), (.4, -16.4, 1.1), (12.6, -16.1, .7))):
        s.put("Y_DriftB", lambda: shore.drift(1.8, .030, 9), (x, y, max(g(x, y), 0)-.03), a, f"driftwood at the stakes' foot {i}")
    s.put("Y_TubB", lambda: riverside.tub(.34, .46, 6), (.3, -7.3, g(.3, -7.3)), .4, "water by the fire")
    for i, (x, y) in enumerate(((7.2, -5.2), (3.9, -3.2), (6.9, -4.2))):
        s.put("Y_SticksB", lambda: riverside.sticks(13, 1.05, .11, 5), (x, y, g(x, y)-.02), i*1.4, f"split props for the fire {i}")
    for i, (x, y) in enumerate(((2.15, -20.0), (4.25, -20.0))):
        s.put("Y_GrowthB", lambda: shore.tideweed(.158, .34, 3), (x, y, 0), i*2., f"weed and shell on the landing's piles {i}")
    s.put("Y_WatchFire", lambda: burnt.firebasket(1.15, .40), (B*2.5+.75, -.35, F+3*U+2.62), 0, "the watch's fire, in a basket under the roof")
    for i, x in enumerate((B*1.2, B*2.5, B*3.8)):
        s.put("Y_LampCord", lambda: hang.cords(.90), (x, .3, F+3*U-.47), 0, f"its cord, from the rafters {i}") if i != 1 else s.put("Y_LampCordW", lambda: hang.cords(1.18), (x, .3, F+3*U-.47), 0, "its cord, from under the watch's floor")
        s.put("Y_LampTop", lambda: gear.lamp(BURNER, "rope", drop=.35), (x, .3, F+3*U-.42), 0, f"a lamp in the third gallery {i}")

    # the water's edge: rushes that stand in clumps on their own mud, sticks the flood left, pads on the still water
    spots = ((-6.3, -16.4), (-4.4, -17.3), (-1.2, -16.8), (1.1, -17.9), (.9, -15.9), (6.6, -16.5), (8.2, -17.6), (10.6, -16.6), (12.9, -17.4), (15.2, -16.5), (17.3, -17.0))
    for i, (x, y) in enumerate(spots):
        s.put(f"Y_Tussock{i % 3}", lambda i=i: riverside.tussock((1.15, .9, 1.3)[i % 3], i), (x, y, max(g(x, y), -.12)), i*2.1, f"a tussock at the water {i}")
        if i % 2:
            s.put(f"Y_Rushes{(i+1) % 3}", lambda i=i: shore.rushes((.50, .38, .62)[(i+1) % 3], (1.15, .85, 1.4)[(i+1) % 3], (66, 48, 80)[(i+1) % 3], (i+1) % 3), (x+.1, y+.15, max(g(x, y), -.2)+.02), i*2.3, f"rushes on a tussock {i}")
    for i, (x, y, h) in enumerate(((-3.0, -18.4, .30), (-5.6, -18.2, .26), (-.3, -19.0, .24), (9.6, -18.8, .30), (11.6, -18.6, .26), (7.4, -19.2, .22), (13.8, -19.0, .28))):
        s.plant("lily", (x, y, .045), h, "pads on the still water", i*1.7)
    for i, (x, y, a) in enumerate(((-2.6, -18.0, .5), (-6.4, -17.6, 2.2), (10.2, -17.9, 2.7), (12.4, -18.3, .3))):
        s.put(f"Y_DriftW{i % 2}", lambda i=i: shore.drift((2.6, 1.9)[i % 2], (.048, .034)[i % 2], 3+i % 2), (x, y, .0), a, f"a drowned branch {i}")
        s.put(f"Y_Rushes{i % 3}", lambda i=i: shore.rushes((.50, .38, .62)[i % 3], (1.15, .85, 1.4)[i % 3], (66, 48, 80)[i % 3], i % 3), (x+.5, y-.45, max(g(x, y-.45), -.2)+.02), a*2, f"rushes that lean and break, by a branch {i}")
    for i, (x, y) in enumerate(((-7.0, -16.0), (-3.6, -16.6), (-.4, -17.5), (7.6, -16.9), (9.5, -17.5), (14.2, -17.2))):
        s.put(f"Y_Rushes{i % 3}", lambda i=i: shore.rushes((.50, .38, .62)[i % 3], (1.15, .85, 1.4)[i % 3], (66, 48, 80)[i % 3], i % 3), (x, y, max(g(x, y), -.2)+.02), i*1.3, f"rushes in the shallows {i}")
    for i, (x, y, a) in enumerate(((-4.4, -19.3, .3), (-1.4, -20.6, 2.), (7.6, -20.3, 1.1), (10.6, -19.9, 3.), (-7.2, -20.6, 4.), (13.6, -20.4, 5.), (9.0, -22.0, .5))):
        s.put(f"Y_Pads{i % 3}", lambda i=i: shore.pads((1.9, 1.5, 2.4)[i % 3], (17, 12, 24)[i % 3], i % 3), (x, y, .012), a, f"lily pads {i}")
    for i, (x, y, a) in enumerate(((-5.6, -19.0, .35), (11.4, -18.9, 2.7), (-1.6, -18.2, 3.5))):
        s.put(f"Y_Snag{i % 2}", lambda i=i: shore.drift((3.6, 2.9)[i % 2], (.085, .066)[i % 2], 11+i % 2, (.62, .53, .43), 6), (x, y, .02), a, f"a drowned tree {i}")
    for i, (x0, x1) in enumerate(((-8., -3.), (-3., 2.), (4.6, 10.), (10., 16.))):
        s.put(f"Y_Wrack{i}", lambda x0=x0, x1=x1, i=i: shore.wrack([(x, -16.15+.25*math.sin(x)) for x in np.linspace(x0, x1, 7)], 1.5, i, 40, 46, 60, g), (0, 0, 0), 0, f"what the flood left under the stakes {i}")

    def worn():          # the landing's tread: boards the fire never had, each its own length and colour, gaps that show the dark
        m = Mesh()
        q = np.random.default_rng(91)
        y = -.05
        while y > -5.62:
            w = q.uniform(.17, .29)
            z = .782+q.uniform(-.006, .012)
            l, r = -.98-q.uniform(-.05, .13), .98+q.uniform(-.05, .13)
            c = np.array([.66, .47, .33])*q.choice([.55, .8, 1., 1.2])*q.uniform(.9, 1.1)
            craft.member(m, V(l, y-w/2, z), V(r, y-w/2+q.uniform(-.012, .012), z+q.uniform(-.008, .008)), w-.020, .045, WOOD, works.BOARDS[int(q.integers(4))], arris=.007, col=c, seed=int(q.integers(999)))
            for x in (-.72, .72):
                craft.turned(m, V(x+q.uniform(-.02, .02), y-w/2+q.uniform(-.03, .03), z+.021), Z, [(0, .013), (.005, .008)], IRON, "bar", sides=5, col=.6)
            y -= w
        m.solid((0, -2.8, .78), (1.9, 5.6, .06))
        return m
    s.put("Y_Tread", worn, (3.2, -14.6, 0), 0, "the landing's boards")
    s.put("Y_Chimney", lambda: burnt.chimney(6.6, 1.05), (B*5+.3+2.95, -4.2, g(15., -4.2)), .06, "the forge's chimney, of the mine's own brick", kind="building")

    def lit():          # a reed blind with a fire behind it: somebody is at home
        m = Mesh()
        P = [V(-.95, 0, .25), V(.95, 0, .25), V(.95, 0, 1.85), V(-.95, 0, 1.85)]
        m.quad("SrGlass", *P, [(0, .1), (1.9, .1), (1.9, 1.7), (0, 1.7)], (1., .74, .48))
        for x in (-1., 0, 1.):
            works.pole(m, (x, -.02, .1), (x, -.02, 2.0), .035, DARK, sides=5, col=.6)
        for z in (.22, 1.9):
            works.pole(m, (-1.05, -.02, z), (1.05, -.02, z), .035, DARK, sides=5, col=.6)
        for x in np.linspace(-.95, .35, 5):          # a lattice of split props before it
            for a, b in ((x, x+.6), (x+.6, x)):
                works.pole(m, (a, -.045, .25), (b, -.045, 1.87), .016, DARK, sides=4, col=.5, caps=(False, False))
        return m
    for i, (x, lv) in enumerate(((B*.5, 0), (B*3.5, 0), (B*.5, 1), (B*2.5, 1), (B*4.5, 1), (B*1.5, 2), (B*3.5, 2))):
        s.put("Y_Lit", lit, (x, 1.18, F+lv*U), 0, f"a lit blind at the back of the gallery {i}")
    # the watch over the street: a roof on posts above the third gallery, its ladder, and ladders from floor to floor
    for i, (x, lv) in enumerate(((B*.75, 0), (B*1.9, 0), (B*2.9, 0), (B*1.2, 1), (B*2.3, 1), (B*3.0, 1))):          # what hangs in the street: food, tools, line
        s.put(f"Y_Street{i % 3}", lambda i=i: hang.line(1.5, (["herb", "gourd", "onion"], ["fish", "herb", "fish"], ["onion", "gourd", "herb", "joint"])[i % 3], 9, i+50), (x, -.55 if i % 2 else .55, F+lv*U+2.02), .1*i, f"food hung up in the street {i}")
        s.put(f"Y_StreetCord{i % 3}", lambda: hang.cords(.56, 1.3), (x, -.55 if i % 2 else .55, F+lv*U+2.02), .1*i, f"its cords {i}")
    for i, x in enumerate((B*1.75, B*3.35)):
        s.put("Y_StreetTools", lambda: hang.tools(1.0, 9, ("tongs", "saw", "mallet", "adze", "tongs")), (x, 1.12, F+1.72), 0, f"tools on the street's wall {i}")
        s.put("Y_StreetCoil", lambda: hang.hung_coil(.20, 6, .016, .8, 19), (x+.95, (1.395, 1.17)[i], F+1.62), 0, f"a line on its peg {i}")
    for i, (x, y) in enumerate(((-2.5, -2.5), (2.5, -2.5), (2.5, 2.5), (-2.5, 2.5))):
        s.put("Y_Footing", lambda: base.many([lambda m: [m.box("SrBrick", (0, 0, -2.2), (.85, .85, 2.25), col=(.42, .38, .36)), m.box("SrWhite", (0, 0, .03), (.70, .70, .14), col=.55), m.solid((0, 0, -1.0), (.85, .85, 2.3))]]), (9.6+x, -9.0+y, g(9.6, -5.5)), i*math.pi/2, f"footing of the headframe {i}")
    # the shaft drowned long ago: peat-black water close under its kerb, split props afloat in it
    def tarn():
        import mire
        m, q = Mesh(), np.random.default_rng(67)
        K, A = np.linspace(1, .001, 9), np.linspace(0, math.tau, 33)
        P = np.array([[V(2.28*k*math.cos(a), 2.28*k*math.sin(a), .004*math.cos(17*k+1.3*math.sin(a))) for a in A] for k in K])
        wet = np.asarray(mire.MUD.v("wet", np.clip(.5+P[..., 1]*.19, .05, .95)))
        m.grid(mire.MUD.mat, P, np.stack([P[..., 0]/mire.METRES, wet], -1), np.broadcast_to(np.array([.30, .33, .34]), P.shape)*(1-.45*K[:, None, None]), True)
        for x, y, a, l in ((-.9, .5, .5, 1.5), (-.55, .95, .9, 1.1), (1.0, -.9, 2.3, 1.3), (.5, .2, 1.7, .7)):
            d = V(math.cos(a), math.sin(a), q.uniform(-.02, .02))*l/2
            craft.member(m, V(x, y, .01)-d, V(x, y, .01)+d, q.uniform(.12, .19), .09, DARK, works.BOARDS[int(q.integers(4))], arris=.012, col=q.uniform(.8, 1.2), seed=int(q.integers(999)))
        return m
    s.put("Y_Tarn", tarn, (9.6, -9.0, .06), 0, "black water in the drowned shaft")

    def plate(long):          # the timber the boards of the back wall are nailed up to, under the floor above
        def made():
            m = Mesh()
            n = max(1, round(long/B))
            for k in range(n):
                craft.member(m, V(long*k/n-.04, 0, 0), V(long*(k+1)/n+.04, 0, 0), .15, .36, DARK, f"beam{k % 2}", arris=.02, col=[1.2, 1., .86][k % 3], seed=70+k)
            return m
        return made
    s.put("Y_PlateLow", plate(B*6), (0, 1.43, F+U-.33), 0, "the plate along the back of the street")
    s.put("Y_PlateEnd", plate(2.8), (B*6+.3, -1.4, F+U-.33), math.pi/2, "the plate over the street's closed end")
    s.put("Y_PlateHigh", plate(B*3), (B, 1.43, F+2*U-.33), 0, "the plate along the back of the upper street")
    s.put("Y_ShaftDeck", lambda: frame.ring(2.45, 4.0, BURNER, seed=61, edge=False), (9.6, -9.0, g(9.6, -5.5)+.10), 0, "boards laid round the shaft's mouth")
    for i, (x, a_) in enumerate(((B*1.35, 0.), (B*3.0, 0.))):
        s.put("Y_StreetBench", lambda: gear.seat(1.7, .34, .44, BURNER, "plank"), (x, .92, F), a_, f"a bench along the street {i}")
    s.put("Y_StreetBale", lambda: base.many([lambda m, k=k: m.add(hang.bale(.75, .5, .42, k+61), ((0, .82, .4)[k], 0, (0, 0, .43)[k]), .05*k) for k in range(3)]), (B*4.45, .85, F), 0, "bales at the street's end")
    s.put("Y_StreetCloth", lambda: hang.hanging(1.3, 1.6, "blood", 1.7, 63), (B*4.95, 0, F+2.05), -math.pi/2, "a cloth over the street's end")
    s.put("Y_WatchDeck", lambda: frame.deck(4.8, 3.0, hole=(-1.0, -1.32, .0, -.34), who=BURNER, edges="nesw", seed=31), (B*2.5, .1, F+3*U+.80), 0, "the floor of the street's watch")
    s.put("Y_WatchLegs", lambda: frame.piles([(B*2.5+x, .1+y) for x in (-2.2, 2.2) for y in (-1.3, 1.3)], F+3*U-.1, BURNER, -9., top=F+3*U+.55, brace=False, r=.10), (0, 0, 0), 0, "its legs")
    s.put("Y_Watch", lambda: house.shelter(4.0, 2.5, 2.1, BURNER, "flare", 33, 1.1), (B*2.5, .15, F+3*U+.80), 0, "the watch, under a roof of tarred reed", kind="building")
    s.put("Y_WatchLamp", lambda: gear.lamp(BURNER, "rope", drop=.35), (B*2.5+.9, .1, F+3*U+3.5), 0, "the watch's lamp")
    s.put("Y_WatchCord", lambda: hang.cords(1.25), (B*2.5+.9, .1, F+3*U+3.45), 0, "its cord, from the watch's ridge")
    s.put("Y_LadA", lambda: works.ladder(U, WOOD, REED, past=.8), (B*1.5, -1.56, F+U), 0, "a ladder up the street's face")
    s.put("Y_LadStage", lambda: frame.deck(1.8, 1.4, who=BURNER, edges="esw", seed=37), (B*1.5, -2.2, F+U-.01), 0, "the stage the ladder stands on")
    s.put("Y_LadLegs", lambda: frame.piles([(B*1.5+x, -2.8) for x in (-.8, .8)], g, BURNER, -9., top=F+U-.26, r=.09), (0, 0, 0), 0, "its legs")
    s.put("Y_LadB", lambda: works.ladder(U+.8, WOOD, REED, lean=.05, past=.8), (B*2.5-.5, -.19, F+2*U), 0, "the watch's ladder")
    s.put("Y_ClothA", lambda: hang.hanging(.9, 1.7, "blood", 1.9, 30), (B*1., -1.62, F+2*U+1.95), 0, "red cloth on the third gallery")
    s.put("Y_ClothB", lambda: hang.hanging(.9, 1.7, "blood", 1.6, 31), (B*4., -1.62, F+2*U+1.95), 0, "red cloth on the third gallery, east")

    def cart():
        m = Mesh()
        for k in range(3):
            for sd in (-1, 1):
                craft.member(m, (-.75, sd*.42, .48+.22*k), (.75, sd*.42, .48+.22*k), .04, .20, DARK, works.BOARDS[k], up=(0, 0, 1), arris=0, col=.9)
                craft.member(m, (sd*.75, -.42, .48+.22*k), (sd*.75, .42, .48+.22*k), .04, .20, DARK, works.BOARDS[k+1], up=(0, 0, 1), arris=0, col=.8)
        for x in (-.72, 0, .72):
            for sd in (-1, 1):
                craft.member(m, (x, sd*.46, .34), (x, sd*.46, 1.06), .07, .02, hang.IRON, "strap", arris=0, col=.8)
        m.box("SrDark", (0, 0, .92), (1.45, .80, .05), col=(.42, .30, .20))
        for x in (-.45, .45):
            for sd in (-1, 1):
                craft.turned(m, (x, sd*.40, .22), (0, sd, 0), [(0, .22), (.03, .24), (.05, .19), (.08, .19), (.10, .06), (.14, .05)], hang.IRON, "plate", sides=12, col=.8)
        for sd in (-1, 1):
            craft.member(m, (-2.2, sd*.40, .02), (2.2, sd*.40, .02), .05, .07, hang.IRON, "strap", arris=0, col=.7)
        for k in range(6):
            craft.member(m, (-1.9+.76*k, -.62, -.02), (-1.9+.76*k, .62, -.02), .16, .08, DARK, "beam0", arris=0, col=.6)
        m.solid((0, 0, .55), (1.5, .9, 1.0))
        return m
    s.put("Y_Cart", cart, (-4.4, -9.4, g(-4.4, -9.4)), .35, "an ore cart with a garden in it")
    for k in range(4):
        s.plant("leafy" if k % 2 else "fern", (-4.4+(-.5+.33*k)*math.cos(.35), -9.4+(-.5+.33*k)*math.sin(.35), g(-4.4, -9.4)+.9), .75, "herbs in the ore cart", k*1.7)

    s.put("Y_Peat", lambda: burnt.embers(2.2, 1.4, .55, 4), (-6.6, -6.0, g(-6.6, -6.0)), .5, "the ground still burns here")
    s.light("gallery/peat", (-6.6, -6.0, g(-6.6, -6.0)+.7), (1., .42, .14), 6., 1.2, "peat that has burned since the rising")
    s.put("Y_ChainF", lambda: base.many([lambda m: craft.chain(m, [V(-2.+4*t, 0, 1.35-.5*4*t*(1-t)) for t in np.linspace(0, 1, 13)], hang.IRON, "bar", .26, .026, col=.9)]), (-3.2, -15.45, g(-3.2, -15.2)), 0, "chain along the stakes")
