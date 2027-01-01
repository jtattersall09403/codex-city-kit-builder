"""What the studies asked of each scene's outside: a second rank of decks, cargo, washing, lamps, what grows and what rots. Each scene's build() calls its own at the end."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import hang
import lodge
import fittings
import mason
import trove
import carved
from lite import joinery  # noqa: E402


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

    for i, (x, y) in enumerate(((19.4, -9.6), (20.0, 3.8), (28.9, -9.4), (-24.6, -2.2))):
        s.put("Y_Bones", bone.bonepile, (x, y, g(x, y)), i*1.4, f"bones thrown out {i}")
    s.put("Y_RackN", lambda: water.rack(2.6, 2.1, NAGA, seed=9), (18.9, 1.2, .45), 1.3, "meat in the smoke")
    s.light("spike/cheek", (18.6, -12.2, 1.4), (1., .46, .18), 6., .6, "firelight through the hide in the skull's cheek")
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
            mason.stone(m, (x, -R.uniform(.1, 1.1), -.42+R.uniform(0, .20)), (R.uniform(.2, .5), R.uniform(.2, .45), R.uniform(.25, .5)) if not brick else (.24, .12, .5), R.uniform(0, 3), R.uniform(-.2, .2), mason.STONE if not brick else mason.CLAYS, (lambda P: old._weather(P, .1)) if not brick else R.choice(mason.RED)*.7, k)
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
