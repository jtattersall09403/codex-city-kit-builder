"""What the studies asked of each scene's outside: a second rank of decks, cargo, washing, lamps, what grows and what rots. Each scene's build() calls its own at the end."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import hang
import fittings
import mason
import weave


def potplants(s, name, spots, z, seed=0):
    """Pots on a deck's edge with something green in each: spots (x, y)."""
    R = chance(("pots", name, seed))
    for i, (x, y) in enumerate(spots):
        k = i % 3
        s.put(f"Y_Pot{k}", lambda k=k: hang.pot(("jar", "bowl", "bowl")[k], (.15, .19, .16)[k], k), (x, y, z), i*1.3, f"a pot with a plant in it {name} {i}")
        s.plant(R.choice(["leafy", "fern", "leafy"]), (x, y, z+(.30 if k == 0 else .10)), round(R.uniform(.45, .8), 2), "in a pot", i*1.1)


def weir(s, g):
    s.put("Y_FishMend", lambda: hang.line(3.2, ["fish", "fish", "gourd", "fish"], 15, 3), (12, -2.85, 2.2+2.12), 0, "fish under the mending roof")
    s.put("Y_FloatMend", lambda: hang.line(3.0, ["float", "float", "gourd"], 14, 5, False, .16), (9.98, -.9, 2.2+2.05), math.pi/2, "floats under the mending roof")
    s.put("Y_WashWeir", lambda: hang.washing(2.6, 5, 4), (6.4, -5.06, 2.2+1.35), 0, "washing on the walk's rail")
    s.put("Y_Mat", lambda: hang.garment(.9, .8, "sail", (1.05, .82, .52), 3), (.6, -5.08, 2.2+1.02), 0, "a blanket airing on the rail")
    # what the river and the work leave: weed and shell on the piles, creels and floats where they were put down, sticks at the bank
    for i, (x, y) in enumerate([(sx, sy) for sy in (-8.3, -10.6, -13.15) for sx in (-8.25, -6.15)]):
        s.put(f"Y_Growth{i % 3}", lambda i=i: riverside.growth(.150, i), (x, y, 0), i*1.1, f"weed and shell on a pile of the landing {i}")
    for i, (x, y) in enumerate(((-10.3, -6.3), (-7, -6.3), (-3.7, -6.3), (1.6, -5.2), (3.6, -5.2), (8.6, -4.9), (13.4, -4.9), (9.9, -3.0), (14.1, -3.0))):
        s.put(f"Y_GrowthP{i % 3}", lambda i=i: riverside.growth(.125, i+5, .30, 40), (x, y, 0), i*.9, f"weed and shell on a leg {i}")
    ties = lambda r, n, rope, z: base.many([lambda m: craft.bind(m, (0, 0, z), Z, r, n, REED, rope, sides=9)])
    for i, (x, y) in enumerate([(sx, sy) for sy in (-10.6, -13.15) for sx in (-8.25, -6.15)]):          # rope made fast round the piles, turn on turn
        s.put(f"Y_PileTie{i % 2}", lambda i=i: ties(.151, (10, 13)[i % 2], .021, 1.46), (x, y, 0), i*1.3, f"rope round a pile of the landing {i}")
    for i, (x, y) in enumerate(((-10.3, -6.3), (-7, -6.3), (-3.7, -6.3), (1.6, -5.2), (3.6, -5.2), (8.6, -4.9), (13.4, -4.9), (9.9, -3.0), (14.1, -3.0))):
        s.put(f"Y_LegTie{i % 2}", lambda i=i: ties(.141, (8, 11)[i % 2], .020, 1.40), (x, y, 0), i*1.3, f"rope round a leg {i}")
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
    s.put("Y_PostHank", lambda: base.many([lambda m: [fittings.rope_hank(m, V(0, -.05, 0), .15, .60, 7, .016, 1., 2), fittings.rope_hank(m, V(.42, -.05, -.06), .12, .48, 6, .013, .8, 3)]]), (2.65, .94, 4.6+1.75), 0, "lines on their pegs")
    s.put("Y_PostTrap", lambda: base.many([lambda m, k=k: m.add(riverside.creel((.58, .48)[k], (.21, .18)[k], k+30, .62), (.46*k, 0, 0)) for k in range(2)]), (.25, .62, 4.6), .2, "creels against the wall")
    for i, (x, y, h) in enumerate(((-3.35, -6.75, .30), (4.1, -5.7, .26), (9.2, -5.4, .30), (13.0, -5.6, .24), (-8.9, -9.3, .22), (-5.3, -9.7, .26), (6.6, -3.0, .30), (10.4, -3.6, .24))):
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
    s.put("Y_NetFrame", lambda: hang.frame_net(1.8, 1.5, 9), (13.7, .2, 2.2), -math.pi/2, "a net on its frame")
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
    import mire          # the way from the jaw to the skull and the camp, trodden to mud
    whole = (9.6, -23.4, 22.2, -5.4)

    def low(x, y):          # it lies lower where the planks from the jaw run over it
        t = min(1, max(0, ((x-14.8)*7.6+(y+10.0)*2.35)/(7.6**2+2.35**2)))
        return g(x, y)-.17*max(0, min(1, (1.25-math.hypot(x-14.8-7.6*t, y+10.0-2.35*t))/.4))
    ways = [[(13.6, -16.6), (16.0, -13.4), (18.4, -10.6), (21.0, -8.0)], [(12.4, -14.8), (15.2, -15.0), (18.2, -14.0), (20.8, -14.8)], [(17.0, -18.0), (17.4, -14.5), (18.8, -11.6), (19.6, -7.4)], [(13.4, -17.8), (15.4, -16.4), (17.6, -16.2)]]
    for i in range(3):
        for j in range(4):
            q = (9.6+4.2*i, -23.4+4.5*j, 13.8+4.2*i, -18.9+4.5*j)
            s.put(f"Y_Mire{i}{j}", lambda q=q: mire.tile(low, *q, ways, 3, whole), (0, 0, 0), 0, f"mud trodden between the jaw and the skull {i} {j}")
    camp = (11.2, -6.9, 20.0, 2.9)          # and on past the planks to the ribs
    for i in range(2):
        for j in range(2):
            q = (11.2+4.4*i, -6.9+4.9*j, 15.6+4.4*i, -2.0+4.9*j)
            s.put(f"Y_MireN{i}{j}", lambda q=q: mire.tile(g, *q, [[(12.6, -5.6), (16.0, -4.4), (19.4, -4.6)], [(13.0, 1.4), (15.6, -1.2), (18.9, -3.6)]], 5, camp, .12), (0, 0, 0), 0, f"mud trodden between the planks and the ribs {i} {j}")
    q = chance("tufts")
    spots = []
    while len(spots) < 390:          # it keeps to where nobody walks
        x, y = q.uniform(12.5, 21.8), q.uniform(-20.6, -9.5)
        if min(math.hypot(x-(a[0]+(b[0]-a[0])*t), y-(a[1]+(b[1]-a[1])*t)) for w in ways for a, b in zip(w, w[1:]) for t in np.linspace(0, 1, 9)) > .42:
            spots += [(x+q.gauss(0, .16), y+q.gauss(0, .16), q.uniform(.10, .19)*(1.35 if x > 20.6 else 1.)) for _ in range(q.choice((1, 2, 3)))]
    for i in range(14):
        s.put(f"Y_MireGrass{i}", lambda i=i: mire.tufts(g, spots[i::14], i, 38, (.20, .38, .14)), (0, 0, 0), 0, f"grass in the mud {i}")
    def boulder():
        m = Mesh()
        with weave.seen(True):
            mire.boulder(m, (0, 0, .10), (.50, .40, .33), 7, col=(.62, .62, .56), moss=.08)
        m.hull([V(x, y, z) for x in (-.4, .4) for y in (-.3, .3) for z in (-.2, .4)])
        return m
    s.put("Y_Boulder", boulder, (16.15, -13.35, g(16.15, -13.35)+.05), .4, "a stone with moss on it, by the way from the jaw")
    s.put("Y_MireLitter", lambda: mire.litter(g, 11., -18., 20.6, -6.5, 4), (0, 0, 0), 0, "stones, sticks and roots in the mud")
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
    s.put("Y_LoftDeck", lambda: frame.deck(6.0, 6.0, who=COAST, edges="new", seed=12), (-4.2, 16.6, ZR), 0, "the net loft's floor")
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
        if i != 1:
            for e in (-1, 1):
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
            brick = k % 3
            mason.stone(m, (x, -R.uniform(.1, 1.1), -.42+R.uniform(0, .20)), (R.uniform(.2, .5), R.uniform(.2, .45), R.uniform(.25, .5)) if not brick else (.24, .12, .5), R.uniform(0, 3), R.uniform(-.2, .2), mason.STONE if not brick else mason.CLAYS, (lambda P: old._weather(P, .1)) if not brick else R.choice(mason.RED)*.7, k)
        return m
    s.put("Y_Rubble", rubble, (0, -4.9, 0), 0, "what has fallen from the villa's wall")
    # the footings of the street that stood here: just out of the water at the ebb
    ftone = lambda P: old._weather(P, .16)
    for i, (line, x, y, a, top) in enumerate(((((0, 4.6), (0, 0), (7.4, 0)), -4.9, -17.4, .04, .36), (((0, 0), (3.2, 0), (3.2, 2.4)), -10.4, -15.0, .10, .08), (((0, 2.6), (0, 0), (3.6, 0)), 7.6, -16.2, -.12, .36))):
        s.put(f"Y_Footing{i}", lambda i=i, line=line, top=top: mason.footing(line, -.48, top, .54, col=ftone, seed=i+2, gone=.14, course=.28, long=(.40, .78)), (x, y, 0), a, f"the footing of a drowned house {i}")

    def boulders():
        m = Mesh()
        R = chance("boulders")
        for k in range(9):
            w = R.uniform(.35, .95)
            mason.rock(m, (R.gauss(0, 1.0), R.gauss(0, .6), -.52), (w*.8, w*R.uniform(.45, .7), .46+w*R.uniform(.04, .24)), R.uniform(0, 3), (R.uniform(-.28, .28), R.uniform(-.28, .28)), ftone, k, 4, R.uniform(5., 9.), .20)
        return m
    for i, (x, y, a) in enumerate(((-1.2, -19.6, 0), (-8.6, -18.4, 2.), (5.9, -18.6, 1.))):
        s.put("Y_Boulders", boulders, (x, y, 0), a, f"fallen blocks {i}")
    def sunkroof():          # what makes a drowned roof a roof: its ridge, a hole with the rafters bare, tiles that slid, weed
        m = Mesh()
        R = chance("sunk")
        ware = craft.Stock("SrClay", dict(all=(.05, .3)), 4., "stone")
        for k in range(19):
            if k in (6, 7, 13):
                continue
            y = -4.0+.42*k
            craft.turned(m, V(R.uniform(-.03, .03), y, .02), V(R.uniform(-.05, .05), 1, R.uniform(-.04, .06)), [(0, .135), (.05, .145), (.40, .115), (.46, .12)], ware, "all", sides=9, col=np.array([1., .62, .46])*R.uniform(.55, .95))
        for k in range(34):
            x, y = R.uniform(-1.6, 1.6), R.uniform(-3.8, 3.8)
            z = -.10-abs(x)*.50
            craft.member(m, V(x-.12, y, z+.05), V(x+.12, y+.04, z+R.uniform(.02, .12)), .22, .03, ware, "all", arris=.006, col=np.array([1., .60, .44])*R.uniform(.5, 1.))
        m.add(hang.roots(3.0, 26, .7, 71), V(.6, 0, -.05))
        return m
    s.put("Y_SunkRoof", sunkroof, (-9.2, 3.4, .92), 0, "the ridge of the drowned roof")
    def moored():          # a slack line from each skiff to the nearest post
        m = Mesh()
        for a, b, sag in (((6.15, -9.75, .42), (7.7, -9.1, 1.7), .42), ((15.75, -9.9, .40), (13.9, -9.1, 1.7), .45), ((5.0, -13.7, .40), (-.4+3.3, -13.6, .6), .30)):
            craft.rope(m, craft.sag(a, b, sag, 9), .024, REED, sides=5, col=(1., .84, .60))
            craft.bind(m, V(*b), Z, .15, 4, REED, .022, sides=9)
        return m
    s.put("Y_Moored", moored, (0, 0, 0), 0, "mooring lines")
    s.put("Y_JarsRose", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, "ware0", (.95, .80, .88)[k], .30, seed=k+23), (.62*k, .06*(k % 2), 0)) for k in range(2)]), (-12.0, -.75, ZR), 0, "the merchant's oil jars at the end of her deck")
    s.put("Y_NetRose", lambda: water.net([(-1.5, 0, 0), (1.5, 0, 0), (1.3, .15, -1.7), (-1.2, .15, -1.5)], sag=.12, cell=.26, r=.013, seed=5), (-10.6, -1.42, ZR+.95), 0, "a net over her rail")
    s.put("Y_CasesLow", lambda: fittings.cases([(0, 0, 0, .1, (.68, .50, .46)), (.02, .02, .48, -.1, (.6, .46, .38))], 21), (10.25, -8.95, ZL), .2, "cases on the water boards")
    s.put("Y_NetLow", lambda: fittings.netheap(1.2, .85, .38, 7, .15, 7, r=.010), (8.7, -8.3, ZL), 1., "a net on the water boards")
    s.put("Y_StepsW", lambda: frame.stair(2.4, 2.6, 3.0, COAST, "", seed=14), (10.6, -12.2, ZL-2.4), math.pi/2, "steps from the water boards down into the water")
    def treads():          # closed boards under each tread: the flight is seen from the water
        m = Mesh()
        for k in range(10):
            craft.member(m, V(.13+.26*k, -1.45, .12+.24*k), V(.13+.26*k, 1.45, .12+.24*k), .03, .22, WOOD, works.BOARDS[k % 4], up=(1, 0, 0), arris=0, col=.62)
        return m
    s.put("Y_Treads", treads, (10.6, -12.2, ZL-2.4), math.pi/2, "the boards behind the treads")
    # statues to the waist in the water
    for i, (x, y, z, a) in enumerate(((-6.9, -10.2, -1.05, .30), (-8.4, -13.8, -1.10, .45))):
        s.put(f"Y_Statue{i}", lambda i=i: hang.statue(3.1, i+8), (x, y, z), a, f"a statue of the drowned street {i}")
        s.put("Y_Plinth", lambda: base.many([lambda m: [m.box("SrWhite", (0, 0, -1.9), (1.2, 1.2, 1.95), col=(.55, .66, .52)), m.solid((0, 0, -.95), (1.2, 1.2, 1.9))]]), (x, y, z), a, f"its plinth {i}")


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
    s.put("Y_WashR", lambda: hang.washing(4.6, 9, 40), (X0+BAYW*3.25, .75, RZ+2.05), 0, "washing over the roof road")
    for e in (-1, 1):
        s.put("Y_WashPoleR", lambda: base.many([lambda m: works.pole(m, (0, 0, -2.05), (0, 0, .15), .035, WOOD, sides=6)]), (X0+BAYW*3.25+e*2.3, .75, RZ+2.05), 0, f"washing pole {e}")
    potplants(s, "roof", ((X0+1.2, .6), (X0+9.4, .6), (X0+14.6, .6), (X0+20.4, .6), (X0+23.2, .6)), RZ)
    # cargo on the quay
    s.put("Y_AwnQuay", lambda: works.canopy(2.8, 2.0, DYES, "sail", WOOD, REED, high=2.6, bury=.02), (X0+2.4, -1.35, QZ), 0, "an awning over a store's door")
    s.put("Y_BalesQ", lambda: base.many([lambda m, k=k: m.add(hang.bale(.85, .55, .46, k+4), ((0, .92, .45, 1.8)[k], (0, .05, 0, 0)[k], (0, 0, .47, 0)[k]), .05*k) for k in range(4)]), (X0+7.3, -.55, QZ), 0, "bales off a prize")
    s.put("Y_JarsQ", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, ("ware0", "ware1")[k % 2], .7+.08*(k % 3), .24, lid=WOOD, seed=k+3), (.56*(k % 4), .52*(k//4), 0)) for k in range(7)]), (X0-3.9, -3.2, QZ), .05, "sealed jars that go below")
    s.put("Y_CoilQ", lambda: hang.coil(.36, 6, .03, 5), (X0+8.4, -2.9, QZ), 0, "a mooring cable")
    for i in range(5):
        x = X0+BAYW*i
        s.put(f"Y_Weed{i % 2}", lambda i=i: hang.roots(3.4, 22, 1.0, i+60), (x+2.4, -.12, QZ-.10 if i > 1 else RZ-.35), 0, f"weed and roots on the brick {i}")
    s.put("Y_StepsV", lambda: old.waterstair(1.5, QZ-.02, -3.), (-12.6, -2.45, 0), 0, "steps from the landing down into the water")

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
    s.put("Y_RigNet", lambda: water.net([(-3.5, 0, 0), (3.5, 0, -.5), (3.0, -.5, -2.3), (-2.9, -.6, -2.0)], sag=.9, cell=.34, r=.030, seed=10), (16.4, .9, g(16.4, 1.1)+5.6), -.13, "a hauling net hung up between the masts")
    for i, x in enumerate((1.5, 3.5)):
        s.put("Y_AwnQuayB", lambda: works.canopy(2.7, 1.7, DYES, "sail", WOOD, REED, high=2.5, bury=.02), (X0+BAYW*x+2.4 if i else X0+BAYW+2.75, -1.25, QZ), 0, f"an awning over a store's door {i}")
    s.put("Y_CasesW", lambda: fittings.cases([(0, 0, 0, 0, (1.0, .62, .55)), (1.06, .04, 0, .1, (.85, .6, .5)), (.45, 0, .57, -.08, (.9, .55, .45))], 9), (-12.6, -.55, QZ), 0, "cases for the store")
    s.put("Y_CasesW2", lambda: fittings.cases([(0, 0, 0, 0, (.95, .62, .60)), (.98, .02, 0, -.05, (.8, .58, .48))], 15), (-6.9, -.52, QZ), 0, "cases by the last door")
    s.put("Y_JarsW", lambda: base.many([lambda m, k=k: m.add(wares.jar(hang.GOODS, ("ware0", "ware1")[k % 2], .74-.10*(k % 2), .25, lid=WOOD, seed=k+13), ((0, .55, .28)[k], (0, .05, -.45)[k], 0)) for k in range(3)]), (-3.9, -.55, QZ), 0, "oil jars, sealed")
    s.put("Y_NetW", lambda: fittings.netheap(1.3, .8, .40, 6, .16, 7, r=.010), (-8.2, -.85, QZ), .1, "a net on the landing")
    s.put("Y_BarrelQ", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, seed=5), (-14.9, -.75, QZ), 0, "a barrel on the landing")
    s.put("Y_BarrelQ", None, (-14.2, -.60, QZ), 1.1, "a second barrel")
    s.put("Y_BalesW", lambda: base.many([lambda m, k=k: m.add(hang.bale(.8, .5, .44, k+11), ((0, .88, .42)[k], 0, (0, 0, .45)[k]), .05*k) for k in range(3)]), (-9.4, -.62, QZ), 0, "bales for the hoist")
    for i in (2, 3, 4):
        s.plant("fern", (X0+BAYW*i+.55, -.16, RZ-.22), .7, "it has rooted in the brick", i*1.3)
        s.plant("leafy", (X0+BAYW*i-.5, -.15, .5), .6, "it grows where the tide leaves the pier", i*2.)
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
        s.put("Y_NetHeap", lambda: fittings.netheap(2.1, 1.5, .62, 4, .17, 9, (1., .90, .70), .015, folds=8., rough=.16), (x, y, g(x, y)-.03), a, f"a seine thrown down to dry {i}")
    s.put("Y_CasesE", lambda: fittings.cases([(0, 0, 0, .1, (1.1, .7, .6)), (1.2, .1, 0, -.2, (.9, .65, .55)), (.5, .05, .62, .05, (.9, .6, .5)), (-1.0, .3, 0, .6, (.8, .6, .5))], 3), (17.2, 1.8, g(17.2, 1.8)-.02), .35, "cases off the last lighter")
    s.put("Y_Slip2", lambda: ship.slip(7.0, 2.3, 1.75, 3), (6.9, -3.7, -.52), .40, "the slip up to the house: beams, planks and stakes")
    s.put("Y_Weed3", lambda: base.many([lambda m: mason.weed(m, (.5, -.02), (BAYW-.5, -.02), .22, 34, .34, 3)]), (X0+BAYW*2, 0, 0), 0, "weed at the tide's edge")
    for i in (3, 4):
        s.put("Y_Weed3", None, (X0+BAYW*i, 0, 0), 0, f"weed at the tide's edge {i}")

    def moor():          # the slip boat's line to its post
        m = Mesh()
        b = V(15.3, -7.5, g(15.3, -7.5))
        works.pole(m, b-Z*.5, b+Z*.95, .09, DARK, sides=7)
        craft.rope(m, craft.sag(V(13.45, -9.0, .52), b+Z*.62, .30, 9), .022, REED, sides=5, col=(1., .84, .60))
        craft.bind(m, b+Z*.62, Z, .10, 4, REED, .020, sides=9)
        return m
    s.put("Y_Moor", moor, (0, 0, 0), 0, "a boat's line")
    for i, (x, y, t) in enumerate(((-1.7, 2.2, 1.2), (-1.3, 4.0, 1.4), (-.9, 6.0, 1.2), (8.6, -7.2, 1.2), (8.9, -10.4, 1.3), (9.0, .9, 1.))):
        s.plant(("leafy", "reed", "leafy", "reed", "reed", "reed")[i], (x, y, max(g(x, y), -.5)-.03), t, "the bank grows over", i*1.7)
    for i, (x, y, k, a) in enumerate(((-1.35, 1.0, 1.25, .4), (9.9, -7.0, .9, 1.9), (10.3, -13.4, 1.15, 3.1), (9.7, 5.4, 1., 4.4))):          # the bank's own growth, where the tide has washed the mud from it
        s.put(f"Y_Props{i}", lambda i=i, k=k: fittings.proproots(8+i % 3, 1.45*k, 1.35*k, i+5), (x, y, max(g(x, y), -.75)-.05), a, f"mangrove roots at the water's edge {i}")
    for i, (x, y) in enumerate(((13.6, -9.9), (17.6, 3.4), (12.9, 8.2))):
        s.put(f"Y_Stake{i % 2}", lambda i=i: bone.totem(2.3+.3*(i % 2), .19, SOUL, "stake", i+3), (x, y, g(x, y)-.1), i*1.3, f"a carved post on the shore {i}")
    s.put("Y_WashE", lambda: hang.washing(4.2, 8, 41), (11.2, 2.6, 2.9), .5, "washing between the masts")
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
    s.put("Y_Strakes", None, (24.6, -7.6, g(24.6, -7.6)), 1.9, "her planks, sorted, by the slip")


def gallery(s, g):
    F, U, B = .95, burnt.UP, burnt.BAY
    for i, (x, y, a) in enumerate(((-3.2, -16.2, .2), (8.4, -16.0, 2.4), (.4, -16.4, 1.1), (12.6, -16.1, .7))):
        s.put("Y_DriftB", lambda: riverside.driftwood(1.8, 9), (x, y, max(g(x, y), 0)-.03), a, f"driftwood at the stakes' foot {i}")
    s.put("Y_TubB", lambda: riverside.tub(.34, .46, 6), (.3, -7.3, g(.3, -7.3)), .4, "water by the fire")
    for i, (x, y) in enumerate(((7.2, -5.2), (3.9, -3.2), (6.9, -4.2))):
        s.put("Y_SticksB", lambda: riverside.sticks(13, 1.05, .11, 5), (x, y, g(x, y)-.02), i*1.4, f"split props for the fire {i}")
    for i, (x, y) in enumerate(((2.15, -20.0), (4.25, -20.0))):
        s.put("Y_GrowthB", lambda: riverside.growth(.150, 3, .26), (x, y, 0), i*2., f"weed and shell on the landing's piles {i}")
    s.put("Y_WatchFire", lambda: burnt.firebasket(1.15, .40), (B*2.5+.75, -.35, F+3*U+2.62), 0, "the watch's fire, in a basket under the roof")
    for i, x in enumerate((B*1.2, B*2.5, B*3.8)):
        s.put("Y_LampTop", lambda: gear.lamp(BURNER, "rope", drop=.35), (x, .3, F+3*U-.42), 0, f"a lamp in the third gallery {i}")

    # the water's edge: rushes that stand in clumps on their own mud, sticks the flood left, pads on the still water
    spots = ((-6.3, -16.4), (-4.4, -17.3), (-1.2, -16.8), (1.1, -17.9), (.9, -15.9), (6.6, -16.5), (8.2, -17.6), (10.6, -16.6), (12.9, -17.4), (15.2, -16.5), (17.3, -17.0))
    for i, (x, y) in enumerate(spots):
        s.put(f"Y_Tussock{i % 3}", lambda i=i: riverside.tussock((1.15, .9, 1.3)[i % 3], i), (x, y, max(g(x, y), -.12)), i*2.1, f"a tussock at the water {i}")
        for k in range(3):
            a = i*1.9+k*2.1
            s.plant("reed", (x+.22*math.cos(a), y+.22*math.sin(a), max(g(x, y), -.12)+.03), (1.75, 1.35, 2.1)[(i+k) % 3], "rushes at the water's edge", a)
    for i, (x, y, h) in enumerate(((-3.0, -18.4, .30), (-5.6, -18.2, .26), (-.3, -19.0, .24), (9.6, -18.8, .30), (11.6, -18.6, .26), (7.4, -19.2, .22), (13.8, -19.0, .28))):
        s.plant("lily", (x, y, .045), h, "pads on the still water", i*1.7)
    for i, (x, y, a) in enumerate(((-2.6, -18.0, .5), (-6.4, -17.6, 2.2), (10.2, -17.9, 2.7), (12.4, -18.3, .3))):
        s.put(f"Y_DriftW{i % 2}", lambda i=i: riverside.driftwood(2.3, 20+i, .045), (x, y, .0), a, f"a drowned branch {i}")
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
        s.put(f"Y_StreetCord{i % 3}", lambda: hang.cords(.34, 1.3), (x, -.55 if i % 2 else .55, F+lv*U+2.02), .1*i, f"its cords {i}")
    for i, x in enumerate((B*1.75, B*3.35)):
        s.put("Y_StreetTools", lambda: hang.tools(1.0, 9, ("tongs", "saw", "mallet", "adze", "tongs")), (x, 1.12, F+1.72), 0, f"tools on the street's wall {i}")
        s.put("Y_StreetCoil", lambda: hang.hung_coil(.20, 6, .016, .8, 19), (x+.95, 1.12, F+1.62), 0, f"a line on its peg {i}")
    for i, (x, y) in enumerate(((-2.5, -2.5), (2.5, -2.5), (2.5, 2.5), (-2.5, 2.5))):
        s.put("Y_Footing", lambda: base.many([lambda m: [m.box("SrBrick", (0, 0, -2.2), (.85, .85, 2.25), col=(.42, .38, .36)), m.box("SrWhite", (0, 0, .03), (.70, .70, .14), col=.55), m.solid((0, 0, -1.0), (.85, .85, 2.3))]]), (9.6+x, -9.0+y, g(9.6, -5.5)), i*math.pi/2, f"footing of the headframe {i}")
    s.put("Y_ShaftDeck", lambda: frame.ring(2.45, 4.0, BURNER, seed=61, edge=False), (9.6, -9.0, g(9.6, -5.5)+.10), 0, "boards laid round the shaft's mouth")
    for i, (x, a_) in enumerate(((B*1.35, 0.), (B*3.0, 0.))):
        s.put("Y_StreetBench", lambda: gear.seat(1.7, .34, .44, BURNER, "plank"), (x, .92, F), a_, f"a bench along the street {i}")
    s.put("Y_StreetBale", lambda: base.many([lambda m, k=k: m.add(hang.bale(.75, .5, .42, k+61), ((0, .82, .4)[k], 0, (0, 0, .43)[k]), .05*k) for k in range(3)]), (B*4.45, .85, F), 0, "bales at the street's end")
    s.put("Y_StreetCloth", lambda: hang.hanging(1.3, 1.6, "blood", 1.7, 63), (B*4.95, 0, F+2.05), -math.pi/2, "a cloth over the street's end")
    s.put("Y_WatchDeck", lambda: frame.deck(4.8, 3.0, who=BURNER, edges="nesw", gaps=[("s", 3.4, 4.6)], seed=31), (B*2.5, .1, F+3*U+.80), 0, "the floor of the street's watch")
    s.put("Y_WatchLegs", lambda: frame.piles([(B*2.5+x, .1+y) for x in (-2.2, 2.2) for y in (-1.3, 1.3)], F+3*U-.1, BURNER, -9., top=F+3*U+.55, brace=False, r=.10), (0, 0, 0), 0, "its legs")
    s.put("Y_Watch", lambda: house.shelter(4.0, 2.5, 2.1, BURNER, "flare", 33, 1.1), (B*2.5, .15, F+3*U+.80), 0, "the watch, under a roof of tarred reed", kind="building")
    s.put("Y_WatchLamp", lambda: gear.lamp(BURNER, "rope", drop=.35), (B*2.5, .1, F+3*U+2.9), 0, "the watch's lamp")
    s.put("Y_LadA", lambda: works.ladder(U, WOOD, REED, past=.8), (B*3.3, -1.75, F+U), 0, "a ladder up the street's face")
    s.put("Y_LadB", lambda: works.ladder(U+.8, WOOD, REED, past=.8), (B*2.5+1.6, -1.75, F+2*U), 0, "the watch's ladder")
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
