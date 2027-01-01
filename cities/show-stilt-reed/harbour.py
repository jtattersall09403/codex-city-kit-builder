"""Scene 4: two harbours face each other. West, a corner of Archon: the Company's brick arcade with its doors under water and a stilt house on its roof. East, the Topal coast: half a ship for a house, a slip, a haul-wheel, fires in the ground."""
import base  # noqa: F401
from base import *  # noqa: F403
import hang
import handworn
import shore
import mason

ROOF = House(ARCHON, square(4.8, 4.8), [Door(0, 1.3), Win(0, 3.4), Win(1, 2.4), Win(3, 2.4), Win(2, 2.4)], roof="flare", over=.9, pitch=.95, high=2.4, wall="matband", seed=31)
NB, BAYW, X0 = 5, 4.8, -26.
QZ, RZ = 1.2, 4.4
HULLAT = (17.4, 9.0, 1.3)
HTURN = math.pi+.42
HULL = dict(l=12.6, b=5.2, d=2.75, cut=.24, enddoor=0., post=.6, seed=2, lights=((1, .47, .66), (1, .73, .66), (-1, .62, .66)))


def ground(x, y):
    west = np.where(y > -.2, np.interp(y, [-.2, 0, 6.2, 9, 20, 46], [-3., -3., 1.0, 1.4, 1.9, 2.6]), -3.0)
    e = x-6.2+.9*np.sin(y*.21)
    east = np.interp(e, [-6, -1, 3, 5.6, 8.6, 28, 46], [-3.0, -2.6, -.9, .45, 1.0, 1.04, 2.0])+.02*np.sin(x*1.1)*np.cos(y*.9)
    return np.where(x < 0, np.maximum(west, np.where(x > -4, east, -9)), np.maximum(east, np.where(y > 8, np.interp(x, [0, 6], [1., -3]), -9)))


def turned(p, a, at):
    c, s = math.cos(a), math.sin(a)
    return at[0]+c*p[0]-s*p[1], at[1]+s*p[0]+c*p[1]


def build():
    s = Site("harbour")
    g = lambda x, y: float(ground(x, y))
    for i in range(NB):          # the arcade: quay before the first two bays, water before the rest
        q = i < 2
        s.put(f"Bay{'Q' if q else 'W'}{i % 2}", lambda i=i, q=q: handworn.rebrick(_pale(old.bay(seed=i % 2, lower=not q, doorleaf=True, back=True, plain=True))), (X0+BAYW*i, 0, 0), 0, f"arcade bay {i}", kind="building")
    for i in range(NB):
        s.put("Mould", mouldings, (X0+BAYW*i, 0, 0), 0, f"the mouldings of its arch {i}", kind="building")
    s.put("BayEnd", lambda: handworn.rebrick(_pale(endwall())), (X0+BAYW*NB, 0, 0), 0, "the arcade's end", kind="building")
    s.put("BayEndW", lambda: handworn.rebrick(_pale(endwall(-1))), (X0, 0, 0), 0, "the arcade's west end", kind="building")
    for i in range(2):
        s.put("Quay", lambda: handworn.rebrick(_pale(old.quay(4.8, 4.2, QZ))), (X0+BAYW*i, 0, 0), 0, f"quay {i}")
    s.put("WaterStair", lambda: _pale(old.waterstair(3.6, QZ, -3.)), (X0+2.4, -4.2, 0), 0, "the water stairs")
    vx = X0+BAYW*2.5
    s.put("DeckVault", lambda: landing(), (vx+2.4-2.4+2.4, -1.25, QZ), 0, "the timber landing before the vaults")
    s.put("LegsVault", lambda: frame.piles([(x, -2.2) for x in (vx-2.1, vx+.9, vx+3.9, vx+6.9)], -3., ARCHON, 0., top=QZ-.26), (0, 0, 0), 0, "legs of the timber landing")
    for i in range(NB):          # one door leads in; the others are stores that another place opens: here each has its leaf, and only these two are used
        x = X0+BAYW*i+2.4
        if i == 2:
            s.door("harbour/vault", "Vault", "LeafVault", lambda: leaf(ARCHON, 1.3, 2.12, "plank", 3), (x, .87, QZ+.01), 0., "the warehouse's upper door", out=1.7)
        else:
            k = (1, 0, None, 0, 1)[i]
            s.put(f"Shut{k}", lambda k=k: shut(k), (x, .84, QZ), 0, f"a store's shut door {i}")
    s.door("harbour/vault-under", "Vault", "LeafUnder", under, (vx, .86, -3.0), 0., "the warehouse's door under the water", partner="Vault/arch", out=2.4)
    for i in range(2, NB):
        if i != 2:
            s.put("LeafUnder", under, (X0+BAYW*i+2.4, .86, -3.0), 0, f"a store's door under the water {i}")
        s.put("LampStoneH", lambda: old.lampstone(1.4, 2), (X0+BAYW*i, -1.35, -3.0), i, f"lamp stone on the harbour floor {i}")
        if i % 2 == 0: s.light(f"harbour/lampstone{i}", (X0+BAYW*i, -1.3, -2.1), (.50, .95, .85), 2.4, 1.1, "the lamp stone")
    s.put("BenchFloor", lambda: old.bench(1.9, 1, shrine=True), (-8.5, -5.8, -3.0), .3, "bench and shrine on the harbour floor")
    s.put("BenchFloor2", lambda: old.bench(1.9, 2), (-13.5, -6.6, -3.0), -.2, "a bench on the harbour floor")
    s.put("StairRoof", lambda: frame.stair(4.0, 4.0, 1.2, ARCHON, "ns"), (X0-4.2, -1.2, QZ), 0, "stair to the roof road, as high as its parapet")
    s.put("StairHead", lambda: frame.deck(1.3, 2.6, who=ARCHON, edges="es", seed=12), (X0+.45, -.5, QZ+4.0), 0, "the stair's head, over the parapet")
    s.put("StairHeadRail", lambda: [m := Mesh(), frame.rail(m, [(-.56, -.55), (-.56, .75)], ARCHON, seed=4)][0], (X0+.45, 0, QZ+4.0), 0, "its rail to the west")
    s.put("StairHeadLegs", lambda: frame.piles([(X0-.05, -1.65), (X0+.95, -1.65)], QZ-.1, ARCHON, -9., top=QZ+3.74, r=.09), (0, 0, 0), 0, "its legs on the quay")
    s.put("StairDown", lambda: frame.stair(QZ+4.0-RZ, .9, 1.1, ARCHON, ""), (X0+.45, .8+.9, RZ), -math.pi/2, "steps down to the roof road")
    s.put("DeckStair", lambda: frame.deck(2.4, 2.4, who=ARCHON, edges="ws", seed=8), (X0-4.6, -1.2, QZ), 0, "landing of the roof stair")
    s.put("DeckStair2", lambda: frame.deck(2.4, 4.2, who=ARCHON, edges="", seed=9), (X0-4.6, -4.4, QZ), 0, "the quay's timber end")
    s.put("QuayEnd", lambda: handworn.rebrick(old.quay(4.8, 4.2, QZ, rings=False)), (X0-4.8+.0, 0, -.02), 0, "quay, its west end")
    s.put("LegsQuayEnd", lambda: frame.piles([(X0-5.6, -6.2), (X0-3.6, -6.2), (X0-5.6, -4.6)], -3., ARCHON, 0., top=QZ-.26, brace=False), (0, 0, 0), 0, "legs of the quay's timber end")
    # the town on the roof
    hx, hz = X0+BAYW*2.3, RZ+1.2
    s.put("RoofHouse", lambda: outside(ROOF), (hx, 3.3+.9, hz), 0, "the stilt house on the roof", kind="building")
    s.put("RoofPorch", lambda: frame.deck(4.8, 1.2, who=ARCHON, edges="", seed=3), (hx, 1.2, hz), 0, "its porch")
    s.put("RoofLegs", lambda: frame.piles([(hx+x, y) for x in (-2.2, 0, 2.2) for y in (.8, 1.9, 4.1, 5.6)], RZ, ARCHON, -9, top=hz-.2, brace=False, r=.10), (0, 0, 0), 0, "its short legs")
    s.put("RoofStair", lambda: frame.stair(1.2, 1.2, 1.1, ARCHON, "s"), (hx-2.4-1.2, 1.2, RZ), 0, "its stair")
    s.put("RoofStair", None, (hx+2.4+1.2, 1.2, RZ), math.pi, "its stair to the east, for the roof road goes over the porch")
    d = ROOF.doors()[0][1]
    s.door("harbour/roof", "RoofHouse", "LeafMat", lambda: leaf(ARCHON, 1.1), (hx+d[0], 4.2+d[1], hz+.01), d[3], "the roof house's door", out=.75)
    s.put("RoofShade", lambda: handworn.awning(3.2, 2.4, 2.7, .55, 5, (.40, .46, .50), sag=.24, valance=.34), (X0+BAYW*3.9, 2.4, RZ), 0, "an awning on the roof road")
    s.put("RoofCounter", lambda: gear.counter(2.2, .7, ARCHON, 2, "mat"), (X0+BAYW*3.9, 1.9, RZ), 0, "the pearl-seller's counter")
    s.put("RoofLamp", lambda: gear.lamp(ARCHON, "post"), (X0+BAYW*.6, .55, RZ), 0, "lamp on the roof road")
    s.put("RoofLamp", None, (X0+BAYW*4.7, .55, RZ), 0, "lamp on the roof road, east")
    s.put("Hoist", hoist, (X0+BAYW*1.18, .75, RZ), .50, "the jib crane over the quay")
    s.put("QuayLamp", lambda: gear.lamp(ARCHON, "post"), (X0+7.0, -3.4, QZ), math.pi/2, "lamp on the quay")
    for i, x in enumerate((X0+.8, X0+5.2, X0+9.2)):
        s.put("Bollard", bollard, (x, -3.75, QZ), i, f"a bollard {i}")
    s.put("Lighter", lambda: water.boat(6.4, 1.9, .7, WOOD, "lapped", seats=2), (X0+7.6, -6.0, -.06), .05, "a lighter at the quay")
    east(s, g)
    import extra
    extra.harbour(s, g)
    base.jungle(s, ground, [(7, -14, 32, 17), (-33, -12, 0, 7.5)], 15, near=9., trees=120, low=170)
    return s


def _pale(m):
    """The Company's stone is a warm buff; what the sheet has of green belongs at the tide."""
    for k in ("SrWhite",):
        if k in m.parts:
            m.parts[k] = [(P, U, np.clip(C*np.where((np.asarray(P)[..., 2:3] > .9), np.array([1.12, .96, .80]), np.array([1., .98, .86])), 0, 1.2), N) for P, U, C, N in m.parts[k]]
    return m


def landing(w=9.6, l=2.4, gap=(3.0, 4.6)):
    """The timber landing, railed like a ship's side: square posts let through the deck, a broad top rail, a mid rail, braces, each joint bound."""
    m = frame.deck(w, l, who=ARCHON, edges="", seed=2)
    y, tone = -l/2+.07, np.array([1., .92, .80])
    for k, (a, b) in enumerate(((-w/2+.08, -w/2+gap[0]), (-w/2+gap[1], w/2-.08))):
        n = max(1, round((b-a)/1.55))
        X = np.linspace(a, b, n+1)
        for i, x in enumerate(X):
            handworn.hewn(m, (x, y, -.34), (x, y, 1.10+.03*((i*7+k) % 3)), .078, WOOD, sides=6, seed=i+9*k, taper=.94, steps=3, col=tone*(.82+.10*((i*5+k) % 3)))
            craft.bind(m, (x, y, .95), Z, .078, 4, REED, .012, col=.85)
        for x0, x1 in zip(X, X[1:]):
            craft.member(m, V(x0-.06, y-.02, 1.0), V(x1+.06, y-.02, 1.0+.012*math.sin(9*x0)), .135, .085, WOOD, "beam0", arris=.012, col=tone*.95)
            craft.member(m, V(x0, y-.06, .50), V(x1, y-.06, .52), .045, .115, WOOD, "beam1", arris=.008, col=tone*.80)
        m.solid(((a+b)/2, y, .5), (b-a, .14, 1.0))
    return m


def mouldings(w=4.8, arch=2.6):
    """What a mason who was paid by the day puts round an arch: a hood over the ring with a hollow under it, a roll inside it, imposts in three steps, a keystone cut to a face of leaves. Laid on old.bay, at its own x."""
    m = Mesh()
    spring = QZ+1.60
    half, rise = arch/2, 1.0
    buff = np.array([1.12, .97, .82])
    for k, (out, tall, proud, tone) in enumerate(((.30, .055, .10, .62), (.345, .085, .19, 1.), (-.005, .060, .155, 1.04))):
        mason.arch(m, (w/2, 0, spring), half+out, rise+out, tall, .22, proud, 15, col=buff*tone, seed=40+k, key=False, e=.010, joint=None)
    for s in (-1, 1):
        x = w/2+s*(half+.17)
        for z, b, q, h in ((.02, .52, .20, .07), (-.045, .46, .165, .055), (-.10, .40, .135, .05)):
            craft.member(m, V(x-b/2, -q/2+.06, spring+z), V(x+b/2, -q/2+.06, spring+z), q+.12, h, old.STONE, "all", arris=.012, col=buff*(1.-.10*(h < .06)))
    top = spring+rise
    mason.stone(m, (w/2, -.13, top-.06), (.26, .30, .46), 0, 0, old.STONE, buff, 77, .010)
    for s in (-1, 1):
        for a, z in ((.35, .30), (.75, .19), (1.15, .09)):
            craft.member(m, V(w/2, -.285, top+z-.05), V(w/2+s*.11*math.sin(a+.3), -.30, top+z+.07), .05, .03, old.STONE, "all", up=(0, -1, 0), arris=.008, taper=.4, col=buff*1.05)
    return m


def endwall(side=1):
    m = Mesh()
    f = mesh.Face(V(0, 0, -3), V(0, 6, -3), V(0, 0, 4.4), V(0, 6, 4.4)) if side > 0 else mesh.Face(V(0, 6, -3), V(0, 0, -3), V(0, 6, 4.4), V(0, 0, 4.4))
    for a, b in ((-3, -.05), (-.05, .45), (.45, 4.4)):
        y = (0, 6) if side > 0 else (6, 0)
        P = [V(0, y[0], a), V(0, y[1], a), V(0, y[1], b), V(0, y[0], b)]
        m.quad("SrBrick", *P, f.uv(np.array([0, 6, 6, 0]), np.array([a, a, b, b])+3, "SrBrick"), np.clip(old.green(np.array(P), 0.), 0, 1))
    m.box("SrBrick", (.05*side, 3., 4.4), (.24, 6., .62), col=.9, skip="b")
    for k in range(7):
        craft.member(m, V(.05*side, -.1+.886*k+.005, 5.08), V(.05*side, -.1+.886*(k+1)-.005, 5.08), .38, .13, old.STONE, "all", arris=.02, col=.84+.14*(k*7 % 3)/2, seed=k)
    for z in (4.28, 1.08):
        for k in range(6):
            craft.member(m, V(.06*side, k+.004, z), V(.06*side, k+.996, z), .30, .18, old.STONE, "all", arris=.016, col=.84+.14*(k*5 % 3)/2, seed=k)
    for k in range(4):          # its own pier at the corner that looks at the water
        mason.stone(m, (.12*side, .30, -.45+.34*k), (.60, (.74, .56)[k % 2], .34), 0, 0, old.STONE, lambda P: old._weather(P, .1), k+30, .02)
    w = mason.blob(3., 1.6, 1.4, .6, 3).union(mason.blob(4.6, 3.6, .9, .4, 4)).union(mason.blob(1.4, 3.2, .8, .5, 5))
    import shapely
    mason.laid(m, (0, 0) if side > 0 else (0, 6), (0, 6) if side > 0 else (0, 0), 0, 4.1, keep=lambda s, h: w.contains(shapely.Point(s, h)), bed=False, seed=4, col=lambda P: old._weather(P, .1))
    m.solid((-.15*side, 3, .7), (.3, 6, 7.4))
    m.solid((.05*side, 3, 4.75), (.3, 6, .7))
    old.buttress(m, 0, 0, -3., 3.45, ring=True, seed=side+4, plain=True)
    return m


def shut(kind=0):
    """A store that is not in use, seen under its arch. 0: an iron gate with the dark behind it; 1: a planked door in iron straps; 2: a door boarded over with whatever was at hand."""
    m = Mesh()
    if kind == 0:
        m.quad("SrDark", V(-.65, .05, 0), V(.65, .05, 0), V(.65, .05, 2.12), V(-.65, .05, 2.12), None, .10)
        for i in range(8):
            x = -.56+.16*i
            craft.rope(m, [V(x, -.02, .03), V(x, -.02, 2.10)], .016, IRON, "bar", sides=6, tail=False, col=.8)
        for z in (.12, .78, 1.42, 2.0):
            craft.member(m, (-.64, -.03, z), (.64, -.03, z), .022, .065, IRON, "strap", arris=.004, col=.8)
            for i in range(8):
                craft.pin(m, V(-.56+.16*i, .0, z), V(-.56+.16*i, -.045, z), .013, IRON, "bar", heads=(False, True))
        m.box(IRON.mat, (.50, -.05, 1.0), (.14, .06, .20), col=.55)
        m.solid((0, 0, 1.06), (1.3, .1, 2.12))
        return m
    m.add(leaf(ARCHON, 1.3, 2.12, "plank", 6+kind))
    m.solid((0, 0, 1.06), (1.3, .1, 2.12))
    if kind == 1:
        for z in (.34, 1.08, 1.80):
            craft.member(m, (-.63, -.062, z), (.40, -.062, z), .014, .085, IRON, "strap", arris=.004, col=.85)
            for i in range(5):
                craft.pin(m, V(-.56+.22*i, -.03, z), V(-.56+.22*i, -.071, z), .014, IRON, "bar", heads=(False, True))
        craft.rope(m, [V(.48+.075*math.sin(a), -.09, 1.02+.075*math.cos(a)) for a in np.linspace(0, 2*math.pi, 11)], .012, IRON, "bar", sides=5, tail=False, col=.8)
    else:
        for z, t in ((.5, .09), (1.16, -.07), (1.8, .04)):
            craft.member(m, (-.80, -.10, z), (.80, -.10, z+t), .035, .20, WOOD, "board2", up=(0, 0, 1), arris=.008, col=.82, seed=int(z*9))
            for s_ in (-1, 1):
                craft.pin(m, V(s_*.66, -.08, z+t/2+s_*t/2), V(s_*.66, -.122, z+t/2+s_*t/2), .013, IRON, "bar", heads=(False, True))
    return m


def under():
    """A door for swimmers: slats with the water through them, copper straps, a ring in the middle."""
    m = Mesh()
    for i in range(9):
        x = -1.2+.30*i
        h = 1.5+.93*math.sqrt(max(0, 1-(x/1.3)**2))
        craft.member(m, (x, 0, 0), (x, 0, h-.03), .19, .05, WOOD, works.BOARDS[i % 4], arris=.006, up=(0, 1, 0), col=np.array([.55, .66, .52]), seed=i)
    for z in (.35, 1.35):
        craft.member(m, (-1.28, -.05, z), (1.28, -.05, z), .02, .12, base.COPPER_(), "strap", up=(0, 0, 1), arris=0)
    craft.rope(m, [V(.13*math.cos(a), -.10, 1.05+.13*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11)], .018, base.COPPER_(), "bar", sides=5, tail=False)
    m.solid((0, 0, 1.2), (2.6, .12, 2.4))
    return m


def bollard():
    m = Mesh()
    craft.turned(m, (0, 0, -.1), Z, [(0, .20), (.12, .21), (.40, .15), (.52, .22), (.60, .20), (.66, .05)], old.STONE, "all", sides=10, col=.95)
    craft.rope(m, [V(.20*math.cos(a), .20*math.sin(a), .22+.02*a/6.28) for a in np.linspace(0, 12.5, 22)], .024, REED, sides=5)
    m.solid((0, 0, .3), (.36, .36, .6))
    return m


def hoist():
    """A jib crane on the roof's edge: a post in a braced frame, a long jib that leans out along -y with a strut under it and two ties over it, an iron wheel at its nose, a windlass at its foot, and a pallet of goods in its sling."""
    m = Mesh()
    top, nose, foot = V(0, .35, 3.1), V(0, -4.6, 3.35), V(0, .1, .75)
    for a, b in (((-1.2, .35), (1.2, .35)), ((0, -.35), (0, 2.3))):
        craft.member(m, (*a, .13), (*b, .13), .24, .24, WOOD, "beam0", arris=.02, col=.8)
    craft.member(m, (0, .35, .2), top, .32, .32, WOOD, "beam0", arris=.03, col=.92)
    for q in ((-1.05, .35), (1.05, .35), (0, 2.1)):
        craft.member(m, (*q, .22), (q[0]*.10, .35+(q[1]-.35)*.10, 2.1), .17, .17, WOOD, "beam1", arris=.015, col=.84)
    craft.member(m, foot, nose, .24, .30, WOOD, "beam1", arris=.025, col=.98)          # the jib
    k = foot*.42+nose*.58
    craft.member(m, V(0, .3, 2.75), k+Z*.08, .15, .17, WOOD, "beam0", arris=.012, col=.84)
    for x in (-.13, .13):          # iron ties from the post's head
        craft.rope(m, [top+V(x, 0, -.08), nose+V(x*.9, .25, .12)], .022, IRON, "bar", sides=5, tail=False, col=(1., .72, .54))
    for t in (.12, .56, .93):
        craft.hoop(m, foot+(nose-foot)*t, nose-foot, .27, .33, .09, IRON, "strap", col=(1., .74, .56))
    craft.hoop(m, top-Z*.12, Z, .35, .35, .10, IRON, "strap", col=(1., .74, .56))
    c = nose+V(0, -.10, -.02)
    craft.turned(m, c-V(.06, 0, 0), (1, 0, 0), [(0, .25), (.02, .26), (.045, .20), (.075, .20), (.10, .26), (.12, .25)], IRON, "plate", sides=14, col=(1., .80, .64))
    craft.pin(m, c-V(.16, 0, 0), c+V(.16, 0, 0), .03, IRON, "bar")
    craft.turned(m, (-.55, .72, .95), (1, 0, 0), [(0, .10), (1.1, .10)], WOOD, "beam1", sides=10)
    for s_ in (-1, 1):          # the windlass's cranks
        craft.rope(m, [V(s_*.56, .72, .95), V(s_*.60, .98, 1.22), V(s_*.84, .98, 1.22)], .022, IRON, "bar", sides=5, tail=False)
    for i in range(8):
        craft.rope(m, [V(-.2+.055*i, .72+.13*math.sin(a), .95+.13*math.cos(a)) for a in np.linspace(0, 6.28, 9)], .026, REED, sides=4, tail=False)
    d = c+V(0, -.24, -2.70)
    craft.rope(m, [V(.05, .62, 1.05), V(0, .30, 1.3), foot*.5+nose*.5+Z*.20, c+V(0, .10, .24), c+V(0, -.18, .16), c+V(0, -.24, 0), d], .026, REED, sides=5, tail=False)
    craft.rope(m, [d+V(0, .02+.09*math.sin(a), -.09+.09*math.cos(a)) for a in np.linspace(.4, 5.2, 9)], .022, IRON, "bar", sides=5, tail=False)
    z = d[2]-1.25          # the pallet: three bearers, seven boards, a crate, a bale and a jar on it, four ropes to the hook
    for y in (-.5, 0, .5):
        craft.member(m, V(-.62, d[1]+y, z), V(.62, d[1]+y, z), .09, .10, WOOD, "beam1", col=.75)
    for i in range(7):
        x = -.54+.18*i
        craft.member(m, V(x, d[1]-.62, z+.07), V(x, d[1]+.62, z+.07), .165, .035, WOOD, works.BOARDS[i % 4], arris=.004, col=.80+.05*(i % 4), seed=i)
    m.add(wares.crate("roots", WOOD, GOODS, .62, .46, .42), (-.24, d[1]-.30, z+.09))
    m.add(hang.bale(.72, .46, .40, 9), (.02, d[1]+.28, z+.09))
    m.add(wares.jar(GOODS, "ware0", .46, .16, seed=4), (.38, d[1]-.34, z+.09))
    for x in (-.6, .6):
        for y in (-.56, .56):
            craft.rope(m, [V(x, d[1]+y, z-.02), V(x*.75, d[1]+y*.75, z+.62), d-Z*.17], .018, REED, sides=4, tail=False)
    for q, e in (((0, .35, 1.5), (.36, .36, 3.0)), ((0, .5, .9), (1.4, .6, .5))):
        m.solid(q, e)
    return m


def east(s, g):
    hx, hy, hz = HULLAT
    s.put("Hull", lambda: ship.hull(**HULL), (hx, hy, hz), HTURN, "half a ship, upside down", kind="building")
    s.put("HullFloor", lambda: frame.deck(10.4, 5.4, who=SOUL, seed=2), (*turned((1.2, 0), HTURN, (hx, hy)), hz-.02), HTURN, "the hull's floor")
    s.put("HullLegs", lambda: frame.piles([turned((x, y), HTURN, (hx, hy)) for x in (-3.4, -.6, 2.2, 5.0) for y in (-2.3, 2.3)], g, SOUL, 0., top=hz-.26, brace=False), (0, 0, 0), 0, "the hull's legs")
    dx = HULL["l"]*(HULL["cut"]-.5)
    p = turned((dx, 0), HTURN, (hx, hy))
    s.door("harbour/hull", "HullHouse", "LeafShip", lambda: leaf(SOUL, 1.12, 2.05, "plank", 8), (*p, hz+.01), HTURN-math.pi/2, "the door in the sawn end", out=1.3)
    s.put("HullStep", lambda: frame.deck(2.4, 2.4, who=SOUL, edges="n", seed=6), (*turned((dx-1.25, 0), HTURN, (hx, hy)), hz), HTURN, "the hull's step")
    s.put("HullStair", lambda: frame.stair(hz-.62, .9, 1.4, SOUL, ""), (*turned((dx-2.45-.9, 0), HTURN, (hx, hy)), .62), HTURN, "the hull's stair")
    s.put("SideWall", lambda: ship.hullside(4.8, 2.9, holes=[(1.5, 1.6, .24), (3.5, 1.6, .24)], seed=3), (21.6, 14.8, g(22, 15)), .1, "a ship's side for a wall")
    s.put("SideWall2", lambda: ship.hullside(4.8, 2.5, seed=4), (26.4, 15.3, g(27, 15.5)), .1, "a ship's side for a wall, east")
    s.put("HullRoof", lambda: ship.hullroof(), (26.4, 8.2, g(26.4, 8.2)), math.pi/2+.25, "the other half of the ship, a roof for the smith", kind="building")
    s.put("MastA", lambda: ship.mast(12., .22, .10, (8.2, 6.4), seed=1), (12.4, 1.6, g(12.4, 1.6)), .5, "a mast with its yard")
    s.put("MastB", lambda: ship.mast(9.5, .18, -.12, None, seed=2), (20.4, .6, g(20, .6)), .2, "a leaning mast")
    s.put("MastC", lambda: ship.mast(8.5, .17, .06, None, seed=3), (14.6, -5.0, g(14.6, -5)), 1.2, "a mast, south")
    a, b, c = (V(12.9, 2.8, 8.0), V(19.6, .4, 7.4), V(15.0, -4.7, 7.0))
    s.put("NetTent", lambda: handworn.seine([a, b], 1.35, 4, 1.07, .15, .7, every=0, col=(.66, .56, .44)), (0, 0, 0), 0, "nets hung from the masts")
    s.put("Slip", lambda: shore.rungs(8.6, 2.6, 1.75, 1, .58), (*turned((-3.6, 0), 0., (12.0, -9.0)), -.95), 0., "the slip of logs")
    x, y = turned((7.4, 0), 0., (12.0, -9.0))
    s.put("Capstan", ship.capstan, (x, y, g(x, y)), 0, "the haul-wheel")
    s.put("HaulRope", lambda: base.many([lambda m: craft.rope(m, craft.sag(V(x-.6, y, g(x, y)+.6), V(*turned((.4, 0), 0., (12.0, -9.0)), 1.05), .25, 8), .032, REED, sides=5)]), (0, 0, 0), 0, "the hauling rope")
    s.put("SlipBoat", lambda: water.boat(5.6, 1.7, .62, WOOD, "lapped", oars=True, seed=6), (*turned((-2.2, 0), 0., (12.0, -9.0)), -.06), 0., "a boat on the slip")
    for key, make, px, py, dz, a, what in (          # the shore itself: what a haulers' beach is covered with
            ("RackEast", lambda: water.rack(3.2, 2.1, SOUL, seed=9), 17.6, -1.6, 0, .5, "a fish rack on the shore"),
            ("RackEast", None, 14.0, -4.0, 0, 1.4, "a fish rack by the slip"),
            ("StallSail", lambda: handworn.awning(3.4, 2.6, 2.6, .35, 3, patches=9, bury=.3), 24.6, -2.6, 0, -.5, "the haulers' stall under a sail"),
            ("StallCounter", lambda: gear.counter(2.6, .75, SOUL, 8, "plank"), 24.5, -3.0, 0, -.5, "the haulers' counter"),
            ("Skiff3", lambda: overturned(4.4, 1.35, .5), 12.4, 6.0, .02, 1.2, "a skiff turned over to be tarred"),
            ("Skiff4", lambda: overturned(3.8, 1.2, .46, 5), 14.2, -12.6, .02, -.3, "a skiff turned over, south"),
            ("SideWall", None, 27.4, -8.6, 0, 1.9, "a ship's side for a wall, south"),
            ("SideWall2", None, 22.2, -11.6, 0, .15, "a ship's side for a wall, by the wheel"),
            ("LogPile", logs, 18.4, -12.2, 0, .2, "red gum logs waiting for a ship"),
            ("LogPile", None, 9.6, 12.6, 0, 1.3, "red gum logs by the hull"),
            ("ShelterEast", lambda: house.shelter(3.6, 3.0, 2.2, SOUL, "flare", 6, .8), 30.6, -6.0, 0, .3, "a roof over the pitch pot"),
            ("PitchFire", lambda: gear.hearth(1.2, 1.0, SOUL, seed=14), 30.6, -6.0, 0, .3, "the pitch fire"),
            ("LampSouth", lambda: gear.lamp(SOUL, "post"), 22.0, -6.2, 0, 2., "lamp by the wheel"),
            ("PlinthRow", lambda: old.column(1.0, .34, True, seed=11), 20.0, -2.2, 0, 0, "the stump of a white column")):
        s.put(key, make, (px, py, g(px, py)+dz), a, what)
    for i, (px, py, r) in enumerate(((22.6, -1.4, 0), (30.6, .4, 1), (31.5, 12.0, 2))):
        s.put(f"Embers{i}", lambda i=i: peat_bank(i) if i else shore.campfire(.9, 3), (px, py, g(px, py)-.05), r, f"a bank of peat on fire {i}")
        if i % 2 == 0: s.light(f"harbour/embers{i}", (px, py, g(px, py)+.8), (1., .36, .12), 6., 1.3, "the burning peat")
    for i, (px, py, k) in enumerate(((24.4, 2.6, 1), (27.4, -3.4, 2), (31.0, 5.4, 1), (20.6, -4.4, 0))):
        s.put(f"ColH{k}", lambda k=k: old.column((3.0, 2.2, 4.4)[k], .32, k != 2, seed=k+5), (px, py, g(px, py)), i, f"a white column {i}")
    s.put("ColFallenH", lambda: old.column(3.4, .32, fallen=True, seed=8), (26.4, -.6, g(26, 0)-.1), 1.1, "a fallen column, east")
    for key, make, px, py, a, what in (
            ("TableShip", lambda: gear.table(1.6, .8, who=SOUL, kind="hatch"), 21.0, 5.2, .5, "a hatch cover for a table"),
            ("SeatPlank", lambda: gear.seat(1.7, .36, .44, SOUL, "plank"), 20.8, 4.1, .5, "a plank to sit on"),
            ("SeatPlank", None, 21.2, 6.3, .5, "a plank to sit on, north"),
            ("FireEast", lambda: gear.hearth(1.3, 1.1, SOUL, seed=12), 18.4, 3.4, 0, "the haulers' fire"),
            ("LampEastH", lambda: gear.lamp(SOUL, "post"), 13.4, 4.8, 0, "lamp by the hull")):
        s.put(key, make, (px, py, g(px, py)), a, what)


def overturned(l, b, d, seed=2):
    """A small boat keel up on two trestles."""
    m, q = Mesh(), water.boat(l, b, d, DARK, "lapped", oars=False, seed=seed)
    flip = np.array([1., -1., -1.])
    lo, hi = q.bounds()
    for k, v in q.merged().items():
        m.tris(k, np.asarray(v[0], float)*flip+(0, 0, hi[2]+.42), np.asarray(v[1]).reshape(-1, 2), v[2], np.asarray(v[3])*flip)
    for x in (-l*.28, l*.28):
        works.pole(m, (x, -b*.62, .36), (x, b*.62, .36), .06, WOOD, sides=6)
        for s_ in (-1, 1):
            works.pole(m, (x-.25, s_*b*.5, -.1), (x+.05, s_*b*.5, .42), .045, WOOD, sides=5)
            works.pole(m, (x+.25, s_*b*.5, -.1), (x-.05, s_*b*.5, .42), .045, WOOD, sides=5)
    m.solid((0, 0, .5), (l*.86, b*.86, .8))
    return m


def logs():
    """Seven whole red gum logs, bark on, stacked three courses high against two stakes."""
    m = Mesh()
    k = 0
    for row, n in enumerate((3, 2, 1)):
        for i in range(n):
            y, z = (i-(n-1)/2)*.62, .28+row*.53
            craft.turned(m, (-2.4+.13*(k % 3), y, z), (1, .01*(k % 3-1), 0), [(0, .27), (.4, .29), (4.2, .25), (4.6, .24)], WOOD, "beam0", sides=11, col=np.array([1., .74, .60])*(.72+.08*(k % 4)))
            k += 1
    for x in (-1.6, 1.5):
        for s_ in (-1, 1):
            works.pole(m, (x, s_*1.05, -.4), (x, s_*.98, 1.0), .06, DARK, seed=int(x*3), sides=6)
    m.hull([(x, y, z) for x in (-2.4, 2.3) for y, z in ((-.95, 0), (.95, 0), (-.25, 1.6), (.25, 1.6))])
    return m


def peat_bank(i):
    return burnt.embers(2.8+.4*i, 2.0, .75, i)


ROOMS = {}
HOUR = "dusk"
EXPOSURE = 1.1
VIEWS = dict(basin=((0, -26, 2.4), (2, 4, 3.4), 17), arcade=((-1.5, -9, 1.8), (-17, 1, 2.8), 20), quay=((-27.5, -3.4, 2.9), (-14, 0, 2.6), 18), roof=((-24.5, 1.4, 6.1), (-13, 3.4, 6.2), 18), hull=((8.2, 1.6, 2.1), (19, 8.6, 2.6), 20), yard=((23.6, -1.4, 2.8), (13, 6, 2.6), 18), slip=((7.4, -14.6, 1.9), (17, -5, 1.6), 20), smith=((22.4, 1.8, 2.7), (27.4, 11, 2.4), 20), air=((4, -44, 28), (-2, 2, 1), 22))
