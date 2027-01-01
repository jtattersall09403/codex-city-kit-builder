"""Scene 3: the Lilmoth coast. New houses on the walls of drowned villas, decks at three heights; and squatters in the one villa whose upper floor is still dry."""
import base  # noqa: F401
import finery
import handworn
from base import *  # noqa: F403

HALL = House(COAST, square(7.2, 9.6), [Door(0, 3.6, wide=1.2), Win(1, 2.0), Win(1, 7.6), Win(3, 2.45), Win(3, 7.15), Win(2, 2.0), Win(2, 5.15)], roof="flare", over=1.0, pitch=1.02, fine_eaves=True, high=2.7, seed=21, lining="twill", drawn=True, hatch=(-3.4, .2, -2.2, 4.3), smoke=True)
ROSE = House(COAST, square(4.2, 5.4), [Door(0, 1.3), Win(0, 3.15, wide=.8), Win(1, 3.45), Win(3, 2.0), Win(0, 2.1, 1, 1.4, .95), Win(1, 1.6, 1), Win(3, 3.6, 1), Win(2, 2.1, 1)], roof="flare", over=.85, pitch=1.2, high=2.6, floors=2, wall="plaster", seed=22, drawn=True, up=(.9, -.12, 1.95, 1.94))
V1, V2 = (0., 0.), (12.2, 8.4)
ZH, ZR, ZL = 3.6, 6.0, 1.2
RO = (-10.2, 4.2)
VILLA = dict(w=7.2, l=9.6, foot=-3.4, heads=(3.2, 3.2, 3.2, 3.2), wins=[(1, 2.0, -1.0, 1.0, 1.7), (1, 7.0, -1.0, 1.0, 1.7), (3, 2.6, -1.0, 1.0, 1.7), (0, 1.5, -1.0, 1.0, 1.7)], doors=[(0, 4.4, -.74, 1.3, 2.44)], floor=-.76, coats=.14)


def ground(x, y):
    r = np.hypot(x-2, y-2)
    shore = np.interp(y-.25*x+2*np.sin(x*.13), [-60, 20, 25, 31, 46], [-3.3, -3.1, -.6, .9, 2.0])
    isle = sum(h*np.exp(-((x-a)**2+(y-b)**2)/r**2) for a, b, r, h in ((-20, 13, 5.5, 4.2), (21.5, 12, 5., 4.1), (-22, -11, 4., 3.9), (23, -10, 3.6, 3.8)))          # what the mud has made of the outer streets
    return isle+np.where(shore > -1, shore, -3.4+.22*np.sin(x*.35)*np.cos(y*.31)+.004*np.clip(r-20, 0, 40))


def build():
    s = Site("steps")
    g = lambda x, y: float(ground(x, y))
    dk = lambda name, w, l, x, y, z, who=COAST, **k: s.put(name, lambda: frame.deck(w, l, who=who, **k), (x, y, z), 0, f"deck {name}")
    legs = lambda name, pts, z, **k: s.put(name, lambda: frame.piles(pts, g, COAST, 0., top=z-.26, **k), (0, 0, 0), 0, f"legs {name}")
    s.put("Villa", lambda: old.villa(seed=1, **VILLA), (*V1, 0), 0, "the villa under the hall", kind="building")
    s.put("VillaBeams", lambda: base.many([lambda m, y=y: craft.member(m, (-4.0, y, ZH-.28), (4.0, y, ZH-.28), .22, .26, WOOD, "beam0", col=.85, seed=int(y)) for y in np.linspace(-4.6, 4.6, 6)]), (0, 0, 0), 0, "beams laid on the old walls")
    s.put("StiltHall", lambda: outside(HALL), (*V1, ZH), 0, "the stilt-hall tavern", kind="building")
    s.put("HallCap", lambda: smokecap(COAST, 1.2), (0, .8, ZH+6.35), 0, "smoke cap of the hall")
    d = HALL.doors()[0][1]
    s.door("steps/hall", "StiltHall", "LeafHall", lambda: leaf(COAST, 1.2, 2.05, "plank", 1), (d[0], d[1], ZH+.01), d[3], "the tavern's door")
    # the square before the hall
    dk("DeckSquare", 9.6, 4.8, 0, -7.2, ZH, edges="s", gaps=[("s", 3.6, 5.6)], seed=1)
    legs("LegsSquare", [(x, y) for x in (-4.4, -1.5, 1.5, 4.4) for y in (-9.2, -5.6)], ZH)
    s.put("LampArm", lambda: finery.armlamp(2.35, .55, 2), (-3.05, -5.9, ZH), 0., "lamp by the tavern")
    s.put("HeadSquare", lambda: frame.mooring(1.25, 0, COAST), (2.2, -5.2, ZH), 0, "a post with its shell cap")
    # the way up to the merchant
    dk("DeckTurn", 2.4, 2.4, -6.0, -7.2, ZH, edges="sw", seed=2)
    legs("LegsTurn", [(-7.0, -8.2), (-7.0, -6.2), (-5.0, -8.2), (-5.0, -6.2)], ZH)
    s.put("StairC", lambda: frame.stair(2.4, who=COAST), (-6.0, -6.0, ZH), math.pi/2, "stair to the upper deck")
    s.put("WalkUp", lambda: frame.walk(2.4, 1.8, COAST, "s", seed=4), (-6.0, -3.6, ZR), math.pi/2, "way to the merchant's deck")
    dk("DeckRose", 7.2, 9.6, -8.9, 3.6, ZR, edges="nwe", gaps=[("e", 7.0, 8.6), ("n", 2.8, 4.4)], seed=3)
    legs("LegsRose", [(x, y) for x in (-12.2, -8.9, -5.6) for y in (-.9, 2.1, 5.1, 8.1)], ZR)
    s.put("RoseHouse", lambda: outside(ROSE), (*RO, ZR+.02), 0, "the merchant's rose house", kind="building")
    d = ROSE.doors()[0][1]
    s.door("steps/rose", "RoseHouse", "LeafPlank", lambda: leaf(COAST, 1.1, 2.05, "plank", 2), (RO[0]+d[0], RO[1]+d[1], ZR+.03), d[3], "the merchant's door", out=1.2)
    s.put("AwningRose", lambda: handworn.awning(2.6, 1.9, high=2.4, seed=7, bury=.05, col=(.88,.38,.3)), (-6.9, .8, ZR), -math.pi/2, "the merchant's awning")
    s.put("StallRose", lambda: gear.counter(2.0, .65, COAST, 3), (-7.0, .8, ZR), -math.pi/2, "the merchant's stall")
    s.put("VillaSunk", lambda: old.villa(6.6, 8.4, -3.4, (-.75, -.75, -.75, -.75), wins=[(1, 2.2, -2.4, 1., 1.3), (3, 4., -2.4, 1., 1.3)], roof=(.0, .86), seed=5), (-9.2, 3.4, 0), 0, "the villa sunk to its ridge", kind="building")
    # the bridge to a deck that a storm tipped
    s.put("BridgeCut", lambda: frame.ropewalk(9.6, 1.2, .9, COAST, cut=.62), (-5.3, 7.2, ZR), .12, "the bridge that was cut")
    s.put("DeckTipped", tipped, (6.0, 13.6, 0), .3, "a deck that a storm tipped")
    # down to the lowest boards
    s.put("StairD", lambda: frame.stair(2.4, who=COAST, seed=2), (7.2, -7.2, ZL), math.pi, "stair down to the water boards")
    dk("DeckLow", 7.2, 4.8, 10.8, -7.2, ZL, edges="", seed=5)
    legs("LegsLow", [(x, y) for x in (7.6, 10.8, 14.0) for y in (-9.2, -5.2)], ZL, brace=False)
    for i, (x, y) in enumerate(((7.7, -9.1), (13.9, -9.1))):
        s.put("MoorC", lambda: frame.mooring(1.15, -3.4, COAST), (x, y, ZL), i, f"mooring post {i}")
    s.put("MarketC", lambda: works.canopy(3.0, 2.3, DYES, "indigo", WOOD, REED, high=2.5, bury=.05), (12.4, -6.5, ZL), 0, "the shell-seller's awning")
    s.put("CounterC", lambda: gear.counter(2.4, .7, COAST, 5, "mat"), (12.4, -7.0, ZL), 0, "the shell-seller's counter")
    s.put("RackC", lambda: water.rack(2.4, 1.9, COAST, seed=4), (8.6, -5.4, ZL), 0, "a fish rack")
    s.put("Skiff", lambda: water.boat(4.8, 1.3, .5, WOOD, "lapped"), (10.9, -12.5, -.06), .14, "a lighter-man's skiff")
    s.put("Skiff2", lambda: water.boat(4.2, 1.2, .46, WOOD, "smooth", seed=4), (5.6, -11.8, -.06), 1.3, "a diver's skiff")
    s.put("WalkLow", lambda: frame.walk(4.8, 1.8, COAST, "n", seed=5), (10.2, -4.8, ZL), math.pi/2, "low way to the old villa")
    s.put("WalkLow2", lambda: frame.walk(4.8, 1.8, COAST, "", seed=6, worn=.16), (10.2, 0, ZL), math.pi/2, "low way to the old villa, its far end")
    legs("LegsWalk", [(9.5, 0), (10.9, 0), (9.5, -2.4), (10.9, -2.4), (9.5, 4.3), (10.9, 4.3)], ZL)
    s.put("LampLow", lambda: gear.lamp(COAST, "post"), (9.1, -4.9, ZL), 0, "lamp at the water boards")
    # the villa with squatters in it
    s.put("VillaDry", lambda: old.villa(8.4, 7.2, -3.4, (3.0, 1.9, 4.2, 4.0), doors=[(0, 2.2, .9, 1.5, 3.4), (0, 6.0, -3.4, 1.1, 2.5)], wins=[(3, 2.2, 1.7, 1.0, 1.3), (3, 5.0, 1.7, 1.0, 1.3), (2, 2.4, 1.7, 1.0, 1.3), (1, 2.6, -1.9, 1., 1.4)], roof=(.5, 1.), floor=1.18, seed=2, coats=.62), (*V2, 0), 0, "the villa with squatters in it", kind="building")
    s.put("Fence", fence, (V2[0]-4.2+2.2, V2[1]-3.6, 1.2), 0, "the squatters' fence")
    x, y = V2
    for key, make, dx, dy, dz, a, what in (
            ("FireOut", lambda: gear.hearth(1.2, 1.0, OUTLAW, seed=9), .4, -.4, 0, .3, "the squatters' fire"),
            ("SeatLog", lambda: gear.seat(kind="log", who=OUTLAW), -.9, -1.0, 0, 0, "a log to sit on"),
            ("SeatLog", None, 1.7, .3, 0, 2, "a log to sit on, east"),
            ("HammockOut", lambda: gear.hammock(2.6, who=OUTLAW, seed=3), 2.6, 1.9, 0, .1, "a net bed in the corner"),
            ("TableHatch", lambda: gear.table(1.5, .8, who=OUTLAW, kind="hatch"), -2.6, 1.9, 0, .1, "a table made of a hatch cover"),
            ("SailLean", sail, 2.0, -2.0, 0, 0, "a sail for a roof")):
        s.put(key, make, (x+dx, y+dy, 1.2+dz), a, what)
    # what stands out of the water
    for i, (x, y, k) in enumerate(((-3.6, -13.4, 0), (-.4, -14.2, 1), (2.8, -13.6, 2), (17.6, -4.0, 1), (19.8, 1.6, 0), (-15.6, -5.6, 1))):
        s.put(f"Col{k}", lambda k=k: old.column((4.6, 3.6, 5.2)[k], .30, k != 2, foot=-.2, tide=2.9 if k else 3.0, seed=k), (x, y, g(x, y)), i, f"a column of the old street {i}")
    s.put("ColFallen", lambda: old.column(3.6, .30, fallen=True, tide=9), (-12., -10.5, g(-12, -10.5)), .4, "a fallen column")
    s.put("LampStone", lambda: old.lampstone(1.5), (3.9, -12.6, g(4, -12)), 0, "a drowned lamp of the old street")
    s.light("steps/drownlamp", (3.9, -12.6, g(4, -12)+1.2), (.45, .95, .85), 5., .9, "the drowned lamp")
    deep = g(4.2, -9.2)-.3
    s.put("CornerPost", lambda: finery.bandpost(ZH+2.3-deep, .235, -deep-.4, 2, tide=-deep), (4.2, -9.2, deep), 0, "the carved post at the square's corner")
    import extra
    extra.steps(s, g)
    base.jungle(s, ground, [(-14, -26, 18, 21)], 12, mid=(0, 14), near=12., trees=110, low=130)
    s.pieces = None
    return s


def tipped():
    """A deck on four legs that a storm leaned over, half its boards gone, one corner under water."""
    m = Mesh()
    d = frame.deck(4.8, 4.8, who=COAST, worn=.32, seed=9)
    a, b = .30, .16
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    R = Rx @ Ry
    up = V(0, 0, 1.0)
    for k, v in d.parts.items():
        m.parts.setdefault(k, []).extend([(np.asarray(q[0]) @ R.T+up, q[1], q[2], np.asarray(q[3]) @ R.T) for q in v] if isinstance(v, list) else v)
    m.hulls = [np.asarray(h) @ R.T+up for h in d.hulls]
    for x in (-2.2, 2.2):
        for y in (-2.2, 2.2):
            t = R @ V(x, y, -.2)+up
            works.pole(m, V(x*1.15+.4, y*1.1+.7, -3.9), t+V(-.1, -.15, .5), .13, WOOD, tide=.4, seed=int(x+y*3), sides=8, taper=.9)
    return m


def fence():
    """Boards from three wrecks nailed across the villa's doorway, and a door from somebody else's house standing open in them."""
    m = Mesh()
    house.planks(m, (-.78, .02), (-.52, .02), -.1, 2.2, WOOD, 4, ragged=.2)
    house.planks(m, (.58, .02), (.80, .02), -.1, 2.5, DARK, 5, ragged=.2)
    for z, t in ((2.12, .07),):
        craft.member(m, (-.95, .035, z), (.95, .035, z+t), .04, .22, DARK if t < 0 else WOOD, "board1", up=(0, 0, 1), col=.95, seed=int(z*9))
    m.add(leaf(OUTLAW, 1.06, 2.05, "odd", 7), (-.02, .56, .02), 1.25)
    for k in range(3):
        beasts.bone(m, [V(-.7+.6*k, -.01, 2.2), V(-.68+.6*k, -.03, 1.95)], [.03, .02], BEAST, "bone", 5, knob=(1.5, 1.5), step=.2)
    m.solid((-.66, 0, 1.1), (.3, .12, 2.2))
    m.solid((.68, 0, 1.1), (.26, .12, 2.4))
    return m


def sail():
    """An old sail tied from the broken wall to a pole, over a bed."""
    m = Mesh()
    m.add(wares.cloth([V(-1.5, 1.3, 2.1), V(1.7, 1.3, 2.2), V(1.8, -1.1, 1.75), V(-1.4, -1.1, 1.5)], DYES, "sail", sag=.35, hem="raw", torn=.5, tie=REED, seed=3))
    for x, y, z in ((-1.5, 1.3, 2.15), (-1.4, -1.1, 1.55), (1.7, 1.3, 2.25), (1.8, -1.1, 1.8)):
        works.pole(m, (x, y, 0), (x, y, z), .045, WOOD, seed=int(x*3+y), sides=6)
    return m


ROOMS = {}
HOUR = "dusk"
EXPOSURE = 1.1
VIEWS = dict(sea=((3, -26, 1.8), (0, 0, 4.2), 22), east=((24, -9, 2.6), (3, 0, 4), 22), west=((-24, -6, 3.0), (-4, 1, 5), 22), square=((3.9, -9.0, 5.3), (-3, -2, 5.6), 20), low=((7.6, -9.0, 2.9), (13, 2, 2.2), 20), squat=((10.3, 1.4, 2.9), (12.6, 9, 2.2), 20), camp=((9.2, 6.1, 2.85), (13.6, 9.6, 1.9), 18), north=((-3, 24, 3.2), (2, 2, 4), 22), up=((-6.0, -3.0, 7.7), (-10, 6, 8), 20), air=((26, -30, 24), (1, 1, 2), 26))
