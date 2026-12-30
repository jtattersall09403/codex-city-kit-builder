"""What hangs, leans and covers in each room: the layer that brings it to its study (docs/identities/stilt-reed/studies). rooms.py calls dress.ROOMS[id](r) before it writes."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import hang
from hang import AMBER, CHALK
from house import free, under
from stock import CLAY, PLASTER, BEAST, WHITE  # noqa: F401

P2 = math.pi/2
N, S, W, E = 0., math.pi, P2, -P2          # the turn of a thing whose back is to that wall


class D:
    """r's room, and a hand to put fixed things in it: d('key', make, at, yaw, what)."""
    def __init__(self, r, h=None):
        self.r, self.h, self.n = r, h, 0

    def __call__(self, key, make, at, yaw=0., what=None, **k):
        self.n += 1
        self.r.site.put(f"D{self.r.id}{key}", make, at, yaw, f"{self.r.id}: {what or key.lower()} {self.n}", dressing="lies" if key.startswith(("Blank", "Mat", "Hide", "Mosaic", "Wet", "Scorch", "Cloak")) else "hangs", **k)

    def over(self, key, make, x, y, z, yaw=0., w=.5, what=None):
        """A line or a net under the roof at z, with the two cords that hold it."""
        top = under(self.h, x, y)
        self(key, make, (x, y, z), yaw, what)
        if top-z > .12:
            self(key+"Cords", lambda: hang.cords(top-z+.10, w), (x, y, z), yaw, "its cords")

    def lamp(self, key, who, at, drop=.45, reach=None):
        """A lamp of the people's own on a rope, lit, its rope's top at `at`."""
        self(key, lambda: gear.lamp(who, "rope", drop=drop), at, 0, "a lamp")
        m = self.r.site.made[f"D{self.r.id}{key}"]
        for k, f in enumerate(m.fires):
            self.r.rec["fires"].append(dict(id=f"{key.lower()}-{k+1}", **{**f, "at": self.r.site.to(at, 0, f["at"])}))

    def ring(self, a, r):
        """A spot on a round wall at a bearing in degrees, and the turn of a thing with its back to it."""
        t = math.radians(a)
        return (r*math.cos(t), r*math.sin(t)), t-P2


def WeirHouse(r):
    d = D(r, weir.WEIR)
    d.over("FishA", lambda: hang.line(1.15, "fish", 9, 1), -.05, 1.15, 2.72, .1, .9, "split fish in the smoke")
    d.over("FishB", lambda: hang.line(1.0, "fish", 8, 2), .45, 1.95, 2.80, -.05, .8, "more of the same")
    d("Pot", lambda: hang.cauldron(.21, .34), (.25, 1.5, 1.14), .6, "the pot on its chain")
    d("NetFrame", lambda: hang.frame_net(1.4, 1.35, 3), (-2.02, 3.80, 0), math.pi/4, "a net that is being mended")
    d("ShelfN", lambda: hang.shelf(1.5, 3, RIVER), (.0, 4.70, 1.45), N, "her pots")
    d("ShelfNE", lambda: hang.shelf(1.25, 8, RIVER, ("bowl", "stack", "jar")), (2.02, 3.82, 1.50), -math.pi/4, "bowls")
    d("BlankN", lambda: hang.blanket(1.95, .86, "sail", .60, .20, (1.1, .86, .50), 1), (0, 4.22, .44), 0, "her blanket")
    d("BlankW", lambda: hang.blanket(1.95, .86, "indigo", .62, .20, 1.15, 2), (2.38, 1.75, .44), E, "his and his wife's blanket")
    d("MatDoor", lambda: gear.matfloor(1.7, 1.25, 1, RIVER), (-.55, -3.55, 0), .06, "a mat by the door")
    d("MatHearth", lambda: gear.matfloor(2.0, 1.25, 2, RIVER), (-.80, .25, 0), -.04, "a mat by the fire")
    d("Traps", lambda: base.many([lambda m, k=k: m.add(water.trap(1.0, .21, k, 0), (0, .05*k, .22+.38*k), .12*k) for k in range(2)]), (1.20, -3.55, 0), .35, "eel traps")
    d("Floats", lambda: hang.line(1.1, ["float", "float", "gourd"], 9, 4, False, .10), (2.02, -3.80, 1.62), -3*math.pi/4, "floats on a line")
    d("CoilA", lambda: hang.hung_coil(.17, 5, .013, 1., 1), (-2.90, -2.72, 1.55), W, "a hauling line")
    d("CoilB", lambda: hang.hung_coil(.13, 6, .009, (.55, .95, .80), 2), (-2.90, 2.35, 1.62), W, "metal rope of the Kothringi")
    d("Oars", lambda: hang.oars(3, 2.15, 1), (-2.05, -3.78, 0), 3*math.pi/4, "two oars and a gaff")
    d("Chime", lambda: water.chimes(.55, 5, 3, (.10, .24)), (2.88, -1.52, 1.76), P2, "chimes in the window")
    d.over("Herbs", lambda: hang.line(.9, "herb", 6, 5), 1.35, -.55, 2.42, P2, .7, "herbs for the pot")
    d("Hang", lambda: hang.hanging(.55, .95, "sail", (1.1, .72, .40), 1), (-2.90, 1.98, 1.95), W, "a cloth in the family's ochre")
    d.lamp("LampN", RIVER, (-.95, 3.05, 2.95), .55)
    for f in r.rec["fires"]:          # six lights are the most the game shows at one spot: the pool has the lane's daylight
        f["light"] = f["light"] and f["id"] != "pool-lamp"
    r.glow("hatch", (-2.22, .6, -.55), (.36, .86, .66), 2.2, 1.6, "daylight off the pool, up through the hatch")


def PostHouse(r):
    d = D(r, weir.POST)
    d("Spears", lambda: hang.spears(4, 1.05, 1.85, "bone", 3), (1.72, -1.22, 0), E, "fish spears and gaffs")
    d.over("Fish", lambda: hang.line(.75, "fish", 7, 3), .85, 1.72, 2.05, 0, .6, "a string of fish")
    d("Gourds", lambda: hang.line(.9, ["gourd", "float"], 6, 6, False, .12), (1.70, .95, 2.12), E, "gourds")
    d("Coil", lambda: hang.hung_coil(.16, 5, .012, 1., 4), (1.72, 1.35, 1.62), E, "a line")
    d("Coil2", lambda: hang.hung_coil(.12, 5, .010, (.55, .95, .80), 5), (-1.72, 1.10, 1.70), W, "metal rope")

    def gate():
        m = Mesh()
        craft.turned(m, (0, -.05, 2.42), (0, 1, 0), [(0, .10), (.02, .075), (.05, .075), (.07, .10)], WOOD, "beam0", sides=12, col=1.1)
        craft.rope(m, [V(0, -.02, 2.75), V(0, -.02, 2.50)], .014, REED, sides=5, tail=False)
        craft.rope(m, [V(-.09, -.02, 2.42), V(-.30, .22, 1.86), V(-.42, .33, 1.10)], .012, REED, sides=5, tail=False)
        craft.rope(m, [V(.09, -.02, 2.42), V(.42, .16, 1.70), V(.50, .20, 1.16)], .012, REED, sides=5, tail=False)
        craft.turned(m, V(.50, .20, 1.17), -Z, [(0, .03), (.10, .035), (.16, .004)], WOOD, "beam0", sides=6)
        return m
    d("Gate", gate, (-.35, 1.70, 0), 0, "the rope that drops the gate")
    d("Blanket", lambda: hang.fold(.62, .40, .10, "sail", (1.1, .85, .52), 2, 1), (.18, 1.45, .56), .2, "a blanket in the net")
    d("ShelfW", lambda: hang.shelf(.85, 5, RIVER, ("jar", "cup", "bowl")), (-1.72, -.02, 1.92), W, "cups and hooks")
    d("Chime", lambda: water.chimes(.4, 4, 8, (.10, .20)), (1.66, .30, 1.72), P2, "chimes in the window")
    d("Teeth", lambda: hang.line(.9, "teeth", 14, 9, False, .10, None, 1.3), (-.95, 2.0, 2.05), N, "a tooth of every fish worth the telling")
    d.over("Herb", lambda: hang.line(.55, "herb", 4, 2), -1.05, -.9, 2.05, .4, .4, "herbs against the flies")
    r.glow("slot", (.1, .55, .12), (.36, .86, .62), 1.8, .9, "the water through the slot they watch by")

    def slot():
        m = Mesh()
        w, l = 1.04, .46
        G = np.array([V(-w/2-.5, -l/2-.5, -1.6), V(w/2+.5, -l/2-.5, -1.6), V(w/2+.5, l/2+.5, -1.6), V(-w/2-.5, l/2+.5, -1.6)])
        m.quad("SrGlass", *G, [(.0, .05), (.3, .05), (.3, .07), (.0, .07)], np.array([.10, .42, .28]))
        E = [V(-w/2, -l/2, 0), V(w/2, -l/2, 0), V(w/2, l/2, 0), V(-w/2, l/2, 0)]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):          # the shaft, lined with boards, and its kerb
            for k in range(6):
                craft.member(m, E[a]-Z*(.12+.26*k), E[b]-Z*(.12+.26*k), .05, .25, WOOD, works.BOARDS[k % 4], arris=0, up=(0, 0, 1), col=np.array([.7, .85, .72])*(.8-.09*k))
            craft.member(m, E[a]+Z*.01, E[b]+Z*.01, .08, .07, WOOD, "beam1", col=.8)
        for x in (-.26, 0, .26):
            works.pole(m, (x, -l/2, .015), (x, l/2, .015), .022, WOOD, sides=6, col=.7)
        m.solid((0, 0, -.03), (w, l, .06))
        return m
    d("Slot", slot, (.1, .63, 0), 0, "the slot they watch the lane through")


def _hut(r, h, high):
    d = D(r, h)
    R = 2.50
    for i, (a, k, z) in enumerate(((20, "teeth", 2.42), (160, "teeth", 2.42), (55, "joint", 2.50), (125, "joint", 2.50))):
        (x, y), t = d.ring(a, 1.55)
        d.over(f"Line{i}", lambda k=k, i=i: hang.line(1.1, k, 16 if k == "teeth" else 7, i, False, .16, None, 1.25), x, y, z, t, 1.1, "teeth and joints on a cord")
    for i, (a, k) in enumerate(((75, "feather"), (105, "feather"), (270, "feather"))):
        (x, y), t = d.ring(a, 1.0)
        d.over(f"Feather{i}", lambda i=i: hang.line(.34, "feather", 3, i+3, True), x, y, 2.75, t, .3, "hackwing feathers, one bunch for each storm")
    return d, R


def HutLow(r):
    d, R = _hut(r, spike.LOW, False)
    for i, (a, row, c) in enumerate(((110, "horn", AMBER*.80), (121, "horn", hang.TAR), (132, "horn", AMBER*.45))):
        (x, y), t = d.ring(a, R-.05)
        d(f"Coat{i}", lambda row=row, c=c, i=i: hang.coat(row, c, 1.02, .42, i), (x, y, 1.72), t, "a rubber coat for sale")
    for i, (a, c) in enumerate(((112, AMBER*.8), (119, hang.TAR), (126, AMBER*.5), (133, hang.TAR))):
        (x, y), t = d.ring(a, R-.28)
        d(f"Boots{i}", lambda c=c, i=i: hang.boots(c, "horn", i), (x, y, 0), t, "rubber boots for sale")
    d("Gloves", lambda: hang.line(1.05, "glove", 7, 4), (0, R-.13, 1.42), N, "gloves for sale")
    (x, y), t = d.ring(58, R-.10)
    d("Mask", lambda: hang.mask(.36, .56, "beast", "black", 1), (x, y, 1.55), t, "the face that keeps the storm out")
    (x, y), t = d.ring(198, R-.10)
    d("Mask2", lambda: hang.mask(.28, .42, "plain", "black", 2), (x, y, 1.62), t, "her mother's face")
    d("Sap", lambda: hang.pot("dish", .24, 3, fill=AMBER*1.1), (.66, -.42, 0), 0, "warm sap in a dish")
    d("Slabs", lambda: hang.slabs(.44, .30, 4, 2), (-.62, 1.95, 0), .3, "sheets of rubber")
    d("Hide", lambda: gear.matfloor(1.5, 1.0, 5, SPIKE), (0., -1.30, 0), .1, "a mat for whoever has come to buy")
    d("Blanket", lambda: hang.fold(.42, .40, .09, "blood", 1.1, 2, 3), (1.75, -.38, .50), P2, "a blanket for the guest")

    def spark():
        m = Mesh()
        m.add(hang.pot("dish", .15, 6))
        for k in range(9):
            a = k*2.4
            beasts.bone(m, [V(.02*math.cos(a), .02*math.sin(a), .03), V(.11*math.cos(a), .11*math.sin(a), .10+.02*(k % 4))], [.011, .003], BEAST, "bone", 4, col=(.75, 1.3, 2.2))
        return m
    d("Spark", spark, (.50, 1.95, 0), 0, "splinters of a struck bone in a jar: they hold the charge for years")
    r.glow("spark", (.50, 1.80, .35), (.45, .68, 1.), 1.7, .8, "struck bone in a jar")


def HutHigh(r):
    d, R = _hut(r, spike.HIGH, True)
    d("Spears", lambda: hang.spears(5, 1.2, 1.95, "bone", 6), (0, R-.10, 0), N, "the guards' spears")
    for i, (a, z, row) in enumerate(((62, 1.72, "scraped"), (63, .98, "scale"), (118, 1.66, "croc"))):
        (x, y), t = d.ring(a, R-.07)
        d(f"Shield{i}", lambda row=row, i=i: hang.shield(.33-.03*i, row, True, i, col=((.80, .52, .34), (1.4, 1.25, 1.1), (.8, .75, .6))[i]), (x, y, z), t, "a hide shield with a face on it")
    d("Drum", lambda: hang.drum(.25, .52), (.98, 1.78, 0), 0, "the drum that wakes the lower hut")
    d("Game", lambda: hang.game(2), (-.78, -.42, 0), .5, "a game of bone men, left in the middle")
    for i, a in enumerate((8, 172)):
        (x, y), t = d.ring(a, R-.22)
        d(f"Bags{i}", lambda i=i: hang.line(1.0, ["gourd", "herb", "skull"], 5, i+7), (x, y, 1.72), t, "each guard's own things over his bed")
    d("BlankA", lambda: hang.blanket(1.9, .80, "blood", .5, .12, 1.2, 4), (1.75, .35, .47), E, "a blanket")
    d("BlankB", lambda: hang.fold(.46, .42, .10, "sail", (.8, .62, .45), 2, 5), (-1.75, -.35, .50), W, "a blanket, folded")

    def bow():
        m = Mesh()
        T = np.linspace(-1, 1, 11)
        craft.rope(m, [V(.20*(1-t*t)-.02, -.05, .80+.78*t) for t in T], .017, WOOD, "beam0", sides=6, tail=False, col=(1.2, .95, .62))
        craft.rope(m, [V(-.02, -.05, .02), V(-.02, -.05, 1.58)], .004, REED, sides=3, tail=False)
        return m
    for i, a in enumerate((104, 78)):
        (x, y), t = d.ring(a+(16 if i == 0 else -4), R-.06)
        d("Bow", bow, (x, y, .30), t, "a willow bow")

    def stake():
        m = Mesh()
        craft.turned(m, (-.45, 0, .07), (1, 0, 0), [(0, .06), (.70, .058), (.96, .004)], WOOD, "beam0", sides=7, col=1.15)
        q = chance("shavings")
        for k in range(16):
            a, l = q.uniform(0, 6.3), q.uniform(.04, .10)
            p = V(q.uniform(-.1, .75), q.uniform(-.28, .28), .01)
            m.poly(WOOD.mat, [p, p+V(l*math.cos(a), l*math.sin(a), .012), p+V(l*math.cos(a+.5), l*math.sin(a+.5), .02)], [(0, .1), (.05, .1), (.05, .13)], (1.4, 1.2, .9))
        return m
    d("Stake", stake, (.55, 1.0, 0), -.6, "a stake he is carving, and the shavings")
    d("Snails", lambda: hang.pot("bowl", .15, 4, fill=(.6, .5, .4)), (-1.05, -1.18, 0), 0, "snails")
    d("Mat", lambda: gear.matfloor(1.5, .9, 6, SPIKE), (.1, -1.72, 0), .05, "a mat at the door")


def ClayCellar(r):
    d = D(r)
    for i, (a, q) in enumerate(((.5, 1.7), (2.5, 1.6), (1.5, 1.9))):
        x, y = q*math.cos(a), q*math.sin(a)
        d(f"Scorch{i}", lambda i=i: hang.scorch(.75, 8, i), (x, y, .0), i, "where the lightning went into the clay")
        d(f"Sparks{i}", lambda i=i: hang.sparks(.21, 1.9, 4, i), (x*.95, y*.95, 0), i*2., "blue fire on the bone")
    d("RootsA", lambda: hang.roots(1.2, 10, .55, 1), (-.7, .3, 2.16), 0, "roots through the roof")
    d("RootsB", lambda: hang.roots(1.0, 8, .45, 2), (.9, -.7, 2.02), 1, "roots through the roof")
    d("Moulds", lambda: hang.moulds(1.3, 5, 1.55, 1), (-2.22, -.25, 0), W, "hands and feet of wood, dipped and hung to dry")
    d("Slabs", lambda: hang.slabs(.40, .30, 6, 1), (-1.86, -.95, .80), P2, "sheets of rubber")
    d("Bowl", lambda: hang.pot("dish", .17, 1, fill=AMBER*1.1), (-1.68, .10, .80), 0, "sap to dip in")
    d("Bowl2", lambda: hang.pot("bowl", .13, 2, fill=hang.TAR*1.5), (-1.60, -.25, .80), 0, "soot for the black ones")

    def lamp():
        m = hang.pot("dish", .08, 7)
        craft.rope(m, [V(0, 0, .02), V(.05, 0, .045)], .006, REED, sides=3)
        return m
    d("Lamp", lamp, (-1.62, .30, .80), 0, "a clay lamp")
    r.rec["fires"].append(dict(id="clay-lamp", kind="candle", at=[-1.57, .30, .86], light=True, fixture="the clay lamp on the bench", light_at=[-1.35, .20, 1.25]))

    def wet():
        m = Mesh()
        A = np.linspace(0, 2*math.pi, 21)[:-1]
        P = [V((.62+.12*math.sin(3*a)+.08*math.sin(5*a+1))*math.cos(a), (.42+.08*math.sin(2*a+2)+.05*math.sin(6*a))*math.sin(a), .012) for a in A]
        beasts.cutout(m, P, [.5+.3*math.sin(a) for a in A], BEAST, "horn", (.30, .20, .13), .004)
        for k in range(4):
            a = k*1.7
            p = V(.3*math.cos(a), .2*math.sin(a), .02)
            beasts.bone(m, [p, p+V(.05, .02, .012), p+V(.10, -.01, 0)], [.012, .018, .006], BEAST, "black", 5, col=.7)
        return m
    d("Wet", wet, (.35, -.15, 0), .4, "a puddle, and what lives in it")

    def broken():
        m = Mesh()
        craft.turned(m, (0, 0, .16), (1, .2, .1), [(0, .12), (.12, .20), (.24, .19)], hang.GOODS, "ware0", sides=11, col=.9, cap=False)
        craft.turned(m, (0, 0, .16), (1, .2, .1), [(.24, .175), (.12, .185), (0, .10)], hang.GOODS, "ware0", sides=11, col=.45, cap=False)
        for k in range(4):
            a = k*1.4
            p = V(.36+.12*math.cos(a), .16*math.sin(a), .012)
            beasts.cutout(m, [p, p+V(.09, .02, .02), p+V(.05, .08, 0)], [0, 1, .5], BEAST, "horn", (1.1, .62, .42), .012)
        return m
    d("Broken", broken, (1.15, -.30, 0), .7, "a jar that nobody swept up")


def SkullRoom(r):
    d = D(r)
    d("Captured", lambda: hang.captured(1.45, 2), (.93, 0, 1.92), E, "what the beaten wore")
    d("Blanket", lambda: hang.blanket(1.95, .86, "blood", .58, .26, 1.9, 6), (-.75, 1.62, .50), 0, "a Legion cloak for a blanket")
    d("MatA", lambda: gear.matfloor(1.5, .8, 7, NAGA), (-.95, .72, 0), .05, "a mat by the bed")
    d("MatB", lambda: gear.matfloor(1.3, .75, 8, NAGA), (-2.35, -.15, 0), 1.5, "a mat by the way in")
    for i, (x, w) in enumerate(((-2.5, 1.7), (-1.5, 2.0), (.2, 2.0))):
        d(f"Teeth{i}", lambda i=i, w=w: hang.line(w, "teeth", 22, i+5, False, .24, None, 1.7), (x, 0, 2.62 if i else 2.5), P2, "teeth of the beaten and of what they ate")

    def ridge():
        m = Mesh()
        for k in range(9):          # the cords and joints of the crown, seen from within
            x = -2.9+k*.42
            bone.vertebra(m, V(x, 0, 2.98+.04*math.sin(k)), V(x+.40, 0, 2.98+.04*math.sin(k+1)), .26, k, wings=False, col=.72)
            if k % 2:
                craft.bind(m, V(x, 0, 3.02), (1, 0, 0), .22, 3, REED, .018, sides=8, col=.6)
        return m
    d("Ridge", ridge, (0, 0, 0), 0, "the crown of the skull, corded where it cracked")

    def heap():
        m = Mesh()
        for i, (x, y, a, q) in enumerate(((0, 0, .2, .13), (.26, .06, 1.2, .125), (.12, .24, 2.4, .12))):
            n = Mesh()
            hang.helm(n, V(0, 0, .34), q, .8+.1*i, i == 1)
            m.add(n, (x, y, -.03), a)
        m.add(hang.shield(.30, "scraped", False, 4, False, (.45, .50, .62)), (.42, .22, .30), .5)
        hang.blade(m, V(-.2, -.12, .03), V(.55, -.28, .05))
        return m
    d("Heap", heap, (-3.0, -1.05, 0), .6, "armour in a heap, waiting to be shared out")
    L, WI, HI = 8.4, 5.2, 3.5

    def hands():
        m = Mesh()

        def wall(side):
            def P(u, v):
                x = -2.7+2.9*u
                z = .75+.75*v
                s = x/L+.42
                w, h = bone._skull(s, L, WI, HI)
                t = min(.98, z/(h*.955))
                k = (1-t**(1/.80*2))**.5 if t < 1 else 0
                y = side*w*.94*max(.2, k)**.82
                o = V(0, -side, -.35*t)
                return V(x, y, z)+o*.05, unit(o)
            return P
        hang.handprints(m, wall(1), 4, 3, (.30, .10, .07))
        hang.handprints(m, wall(-1), 4, 4, (.30, .10, .07))
        return m
    d("Hands", hands, (0, 0, 0), 0, "a hand on the bone for each boat")


def _shells(m, a, b, z, seed=0):
    """A board along a wall with shells let into it."""
    a, b = V(*a[:2], z), V(*b[:2], z)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    o = np.cross(Z, u)
    craft.member(m, a+o*.05, b+o*.05, .17, .035, WOOD, "board1", up=o, arris=0, col=.95)
    n = max(1, round(L/.24))
    for i in range(n):
        p = a+u*L*(i+.5)/n+o*.068
        craft.turned(m, p, o, [(0, .068), (.018, .055), (.030, .012)], BEAST, "shell", sides=7, col=.80 if i % 2 else .66)


def StiltHall(r):
    h = steps.HALL
    d = D(r, h)

    def band():
        m = Mesh()
        for i in range(4):
            for a, b in free(h, i, 0, 2.02, 2.32):
                _shells(m, a, b, 2.22, i)
        return m
    d("Band", band, (0, 0, 0), 0, "a band of shells round the hall")
    d.over("NetA", lambda: hang.netdrape(2.6, 1.7, .5, 1, 4), 1.2, -2.0, 3.35, .15, 2.4, "a net with its glass floats")
    d.over("NetB", lambda: hang.netdrape(2.0, 1.4, .42, 2, 3), -1.75, 1.0, 3.25, 1.2, 1.8, "a net with its glass floats")
    d.over("Fish", lambda: hang.line(1.4, ["fish", "fish", "onion"], 9, 6), -1.35, -1.55, 3.0, P2, 1.2, "fish and onions")
    d.over("Herbs", lambda: hang.line(1.5, "herb", 9, 7), 1.9, .9, 2.9, 0, 1.3, "herbs over the counter")
    d.over("Fish2", lambda: hang.line(1.6, ["fish", "herb", "fish", "float"], 12, 16), .2, -3.2, 2.95, .1, 1.4, "fish over the long table")
    d.over("Herb2", lambda: hang.line(1.4, ["herb", "onion", "herb"], 9, 17), -.6, 2.2, 2.9, .3, 1.2, "herbs and onions")
    d("Pot", lambda: hang.cauldron(.27, .30), (.2, .7, 1.14), .4, "the stew")
    for i, y in enumerate((-.95, -3.25)):
        d(f"CurtainL{i}", lambda i=i: hang.curtain(2.05, 1.12, "indigo" if i else "rose", .42, .78, i), (-2.50, y, 1.40), P2, "a curtain for whoever sleeps")
        d(f"CurtainU{i}", lambda i=i: hang.curtain(2.05, .55, "rose" if i else "indigo", .30, .78, i+3), (-2.50, y, 2.02), P2, "a curtain for whoever sleeps above")
        d(f"BlankL{i}", lambda i=i: hang.blanket(1.95, .82, "rose" if i else "sail", .6, .10, 1.05, i+9), (-3.0, y, .44), W, "a blanket")
        d(f"BlankU{i}", lambda i=i: hang.fold(.7, .5, .12, "sail" if i else "indigo", 1., 2, i), (-3.0, y+.4, 1.57), W, "blankets")
    d("Statue", lambda: hang.statue(1.72, 2), (3.02, -4.20, 0), -.7, "somebody's ancestor, with hats on")
    d("Cloak", lambda: hang.garment(.52, .85, "blood", 1.3, 2), (2.94, -4.10, 1.36), -.7, "a coat on the ancestor")
    d("Mosaic", lambda: hang.mosaic(1.5, 2.3, 2), (.30, -1.35, 0), 0, "a piece of a villa's floor")
    d("HangN", lambda: hang.hanging(.85, 1.35, "rose", 1.1, 2), (3.10, 4.66, 2.02), N, "rose cloth of the coast")
    d("HangE", lambda: hang.hanging(.90, .98, "indigo", 1.6, 3), (3.46, -1.15, 2.02), E, "blue cloth of the coast")
    d("HangE2", lambda: hang.hanging(.75, .95, "rose", 1., 4), (3.46, 1.45, 2.02), E, "a cloth given for a debt")
    d("ShelfE", lambda: hang.shelf(1.5, 12, COAST), (3.46, .25, 1.62), E, "gourds and jugs")
    d("Mugs", lambda: hang.shelf(1.7, 15, COAST, ("cup", "cup", "stack", "bowl")), (.30, 4.66, 1.86), N, "cups")
    d("Coil", lambda: hang.coil(.26, 4), (2.2, -4.25, 0), 0, "a diver's line")

    def candles():
        m = hang.pot("dish", .09, 3)
        for k in range(3):
            a = k*2.1
            craft.turned(m, V(.035*math.cos(a), .035*math.sin(a), .02), Z, [(0, .02), (.05+.04*k, .019), (.055+.04*k, .004)], BEAST, "horn", sides=7, col=(1.6, 1.5, 1.2))
        return m
    d("Candles", candles, (2.45, 2.62, .95), 0, "candles in a dish")
    r.rec["fires"].append(dict(id="bar-candles", kind="candle", at=[2.45, 2.62, 1.12], light=True, fixture="candles on the counter", light_at=[2.45, 2.40, 1.35]))
    r.glow("stairhole", (-2.8, 2.6, -.5), (.35, .85, .70), 3.0, 1.2, "green light up the stair")


def RoseHouse(r):
    h = steps.ROSE
    d = D(r, h)

    def frets():
        m = Mesh()
        for i in range(4):
            for a, b in free(h, i, 0, 1.18, 1.48, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 1.20, .27)
            for a, b in free(h, i, 1, 1.95, 2.2, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 2.6+1.98, .20, cols=((.80, .42, .34), (1.05, .82, .46)))
        return m
    d("Frets", frets, (0, 0, 0), 0, "a painted band of stepped frets")
    d("Hooks", lambda: hang.line(1.5, ["shell", "gourd", "skull", "joint"], 8, 4), (-.75, 1.45, 2.36), 0, "what is not for sale yet")

    def helm_():
        m = Mesh()
        hang.helm(m, V(0, 0, 0), .15, .95, True)
        return m
    d("Niche", lambda: hang.niche(), (-1.98, -.02, 0), W, "a niche off a villa's wall")
    d("Helm", helm_, (.35, -.25, 2.38), .5, "a centurion's helmet out of the canal")
    d("Statue", lambda: hang.statue(1.0, 5), (1.72, -.95, 0), -1.2, "a small ancestor with barnacles")

    def frames():
        m = Mesh()
        for k, (w, q) in enumerate(((.62, .80), (.50, .62), (.70, .52))):
            t = .16+.05*k
            A = [V(-w/2, -.10-.09*k, 0), V(w/2, -.10-.09*k, 0), V(w/2, -.10-.09*k+q*t, q), V(-w/2, -.10-.09*k+q*t, q)]
            for a, b in zip(A, A[1:]+A[:1]):
                craft.member(m, a, b, .06, .035, hang.COPPER if k == 0 else WOOD, "bar" if k == 0 else "beam1", arris=.004, col=1.1)
            if k == 1:
                m.poly("SrRose", A, None, (.55, .62, .60))
        return m
    d("Frames", frames, (1.98, .02, 0), E, "picture frames without pictures")

    def roll():
        m = Mesh()
        craft.turned(m, (0, -.12, .02), unit(V(.05, .06, 1)), [(0, .10), (1.35, .10)], hang.DYES, "rose", sides=10, col=1.)
        craft.turned(m, (.20, -.13, .02), unit(V(-.03, .06, 1)), [(0, .075), (1.10, .075)], hang.DYES, "indigo", sides=10, col=1.1)
        return m
    d("Rolls", roll, (1.88, 2.42, 0), N, "carpets, rolled")
    d("Crate", lambda: wares.crate("roots", WOOD, hang.GOODS, .70, .50, .36, 2), (1.70, -1.78, 0), P2, "a crate with straw in it")

    def amphora():
        m = Mesh()
        craft.turned(m, (0, 0, 0), (.96, .1, .26), [(0, .02), (.12, .09), (.30, .13), (.46, .10), (.54, .045), (.64, .04), (.66, .06), (.67, .03)], craft.Stock(CLAY, dict(all=(.05, .3)), 4., "stone"), "all", sides=11, col=(1., .84, .70))
        for s in (-1, 1):
            craft.rope(m, [V(.42, s*.09, .12), V(.54, s*.13, .16), V(.60, s*.04, .17)], .013, craft.Stock(CLAY, dict(all=(.05, .3)), 4., "stone"), "all", sides=5, tail=False)
        return m
    d("Amphora", amphora, (1.70, -2.06, .40), P2, "wine that has been under water for a hundred years")
    d("Seat", lambda: hang.locker(1.15, .42, .44, 3, "blood", who=COAST), (-1.76, -.62, 0), W, "a seat for buyers")
    d("ShelfW", lambda: hang.shelf(1.15, 21, COAST, ("jar", "gourd", "jar", "dish")), (1.98, -1.62, 1.72), E, "vases with the weed still on")

    def scales():
        m = Mesh()
        C = hang.COPPER
        craft.turned(m, (0, 0, 0), Z, [(0, .06), (.02, .05), (.03, .012), (.36, .010), (.38, .018), (.40, .003)], C, "bar", sides=8, col=1.2)
        craft.member(m, (-.17, 0, .35), (.17, 0, .37), .012, .016, C, "bar", arris=0, col=1.2)
        for s in (-1, 1):
            p = V(s*.17, 0, .36+s*.01)
            for k in range(3):
                a = k*2.1
                craft.rope(m, [p, p+V(.05*math.cos(a), .05*math.sin(a), -.18)], .003, C, "bar", sides=3, tail=False)
            craft.turned(m, p-Z*.19, Z, [(0, .02), (.012, .055), (.014, .05), (.006, .003)], C, "bar", sides=9, col=1.2)
        return m
    d("Scales", scales, (-1.38, .62, .95), .5, "scales for gold")

    def tray():
        m = Mesh()
        craft.member(m, (-.20, 0, .012), (.20, 0, .012), .26, .02, DARK, "board0", arris=0)
        m.poly("SrCloth", [(-.17, -.11, .026), (.17, -.11, .026), (.17, .11, .026), (-.17, .11, .026)], [(0, .80), (.1, .80), (.1, .84), (0, .84)], 1.4)
        q = chance("rings")
        for k in range(12):
            craft.turned(m, V(-.14+.055*(k % 6), -.055+.10*(k//6), .028), Z, [(0, .011), (.006, .012), (.008, .006)], hang.COPPER, "bar", sides=7, col=q.choice([(1.6, 1.3, .6), (1.4, 1.4, 1.4)]))
        return m
    d("Tray", tray, (-.62, .42, .95), .1, "rings on red cloth, made fast")
    d("HangB", lambda: hang.hanging(.8, 1.2, "rose", 1.1, 5), (-1.98, -1.35, 2.6+1.88), W, "a cloth over her stock")
    d("LineB", lambda: hang.line(1.4, ["shell", "feather"], 7, 8, False, .1), (.2, 2.62, 2.6+2.25), N, "shells")


def Vault(r):
    d = D(r)
    d("Hoist", lambda: hang.hoist(2.6, .9, 1), (-1.0, 1.0, 2.40), 0, "the hoist over the hatch")
    d("Chain", lambda: hang.hung_coil(.20, 3, .016, .8, 3), (2.03, -.62, 1.62), E, "a sling for the hoist")
    d("Coils", lambda: hang.hung_coil(.17, 5, .013, 1., 6), (2.03, -.95, 1.62), E, "a line")
    d("Tally", lambda: hang.tally(.72, .92, 1.22, 2), (2.05, -1.62, 0), E, "what has come up, in fives")
    d("BaleA", lambda: hang.bale(.85, .55, .46, 1), (-1.66, -3.55, 0), .08, "raw cloth")
    d("BaleB", lambda: hang.bale(.75, .52, .42, 2), (-1.68, -3.50, .47), -.10, "raw cloth")

    def catch():
        m = gear.table(1.5, .55, .60, ARCHON, "hatch")
        q = chance("catch")
        for k in range(26):
            p = V(q.uniform(-.42, .42), q.uniform(-.17, .17), .63+q.uniform(0, .09))
            craft.turned(m, p, (q.uniform(-1, 1), q.uniform(-1, 1), 1.2), [(0, .05), (.018, .042), (.030, .008)], BEAST, "shell" if k % 3 else "black", sides=7, col=(.72, .60, .56) if k % 3 else (1.6, 1.4, 1.5))
        m.add(water.net([(-.62, -.26, .78), (.62, -.26, .76), (.55, .26, .74), (-.55, .26, .79)], sag=-.02, cell=.10, r=.004, seed=3, floats=False))
        return m
    d("Catch", catch, (1.72, -3.05, 0), E, "live shell in a wet net")
    d("CoilF", lambda: hang.coil(.30, 5, .024), (.95, -2.35, 0), 0, "a cable")

    def arms():
        m = Mesh()
        for x in (-.55, .55):
            craft.member(m, (x, -.03, .35), (x, -.03, 1.55), .06, .06, DARK, "beam0")
        for z in (.55, 1.40):
            craft.member(m, (-.62, -.07, z), (.62, -.07, z), .05, .06, DARK, "beam1")
        for k in range(5):
            x = -.44+k*.22
            hang.blade(m, V(x, -.12, 1.52), V(x+.02, -.10, .50-.03*(k % 2)), .04+.012*(k % 3), .15, 1.+.1*(k % 2))
        return m
    d("Arms", arms, (2.05, 2.6, .42), E, "blades off three ships, made fast until they are paid for")
    r.glow("hatchlight", (-1.4, 2.1, -.45), (.34, .86, .86), 3.4, 1.9, "the harbour's light, up through the hatch")
    d("MossA", lambda: hang.roots(1.6, 12, .5, 7), (0, 1.5, -.42), 0, "weed under the floor")


def RoofHouse(r):
    d = D(r, harbour.ROOF)
    d("Chart", lambda: hang.chart(.95, .72, 1.62, 1), (2.32, 1.38, 0), E, "soundings of the harbour, corrected every year")
    d("CoilA", lambda: hang.hung_coil(.13, 6, .008, 1., 7), (2.32, 2.05, 1.20), E, "a sounding line, knotted")
    d("ShelfN", lambda: hang.shelf(.95, 31, ARCHON, ("jar", "cup", "bowl")), (1.52, 2.32, 1.75), N, "her jars")

    def boat():
        m = Mesh()
        m.add(works.boat(.62, .15, .07, WOOD, "smooth", REED, seats=2, oars=False), (0, 0, .03))
        works.pole(m, (.05, 0, .05), (.05, 0, .42), .006, WOOD, sides=5)
        beasts.cutout(m, [V(.045, .0, .12), V(-.20, .0, .14), V(.045, 0, .40)], [.1, .5, .9], BEAST, "scraped", 1.4, .003)
        return m
    d("Boat", boat, (-2.12, 0., 1.03), P2, "a boat her father carved")
    for i, (x, y) in enumerate(((2.22, -.25), (2.22, .02), (2.22, .27))):
        d("Pot", lambda: hang.pot("bowl", .085, 5), (x, y, 1.0), i, "a broken pot with something growing in it")
        r.rec["plants"].append(dict(kind="leafy", id=f"sill-{i}", at=[x, y, 1.05], tall=.24, turn=i*1.3, why="what grows on a pilot's sill"))
    d("Coat", lambda: hang.coat("horn", hang.TAR*1.1, 1.0, .44, 5), (-2.30, -.72, 1.78), W, "oilskins")
    d("Coat2", lambda: hang.coat("scraped", (.52, .46, .36), .8, .36, 6), (-2.30, .82, 1.78), W, "a coat")

    def nest():
        m = Mesh()
        craft.turned(m, (0, 0, 0), Z, [(0, .26), (.10, .34), (.20, .37), (.22, .34), (.10, .26), (.07, .003)], REED, "mat", sides=14, col=1.)
        q = chance("moss")
        for k in range(26):
            a, s = q.uniform(0, 6.3), q.uniform(0, .25)
            p = V(s*math.cos(a), s*math.sin(a), .10)
            craft.turned(m, p, Z, [(0, .07), (.04, .055), (.06, .01)], REED, "thatch", sides=5, col=(.55, .70, .36))
        craft.turned(m, (.05, .02, .13), (.5, .2, .8), [(0, .02), (.05, .07), (.10, .078), (.15, .05), (.165, .035)], BEAST, "shell", sides=10, col=1.3, cap=False)
        return m
    d("Nest", nest, (-1.85, 1.90, 0), 0, "the hatchling's nest, with half of the egg in it")
    d("Shells", lambda: hang.line(.8, "shell", 7, 12, False, .10), (-1.60, 2.30, 1.55), N, "shells for the hatchling to look at")
    d("Glass", lambda: base.many([lambda m: [craft.turned(m, V(0, 0, 0), unit(V(1, .2, .1)), p, hang.COPPER, "bar", sides=9, col=1.25) for p in ([(0, .028), (.16, .028)], [(.15, .022), (.30, .022)], [(.29, .017), (.42, .018)])]]), (1.75, .62, .80), .8, "a brass glass, screwed down")
    d("Dado", lambda: base.many([lambda m: [craft.member(m, V(*a, .055), V(*b, .055), .03, .11, WOOD, "beam1", col=.7) for i in range(4) for a, b in free(harbour.ROOF, i, 0, 0, .1, .1)]]), (0, 0, 0), 0, "a skirting board")


def HullHouse(r):
    d = D(r)
    d("Stove", lambda: hang.stove(1.25, .66, .74, 2.55, (.0, -.35), 1), (-1.05, 1.78, 0), 0, "the ship's galley stove, bricked in again")
    d("Wash", lambda: hang.washing(1.5, 5, 2), (.62, 1.30, 2.10), .02, "washing over the stove's warmth")
    d("NetA", lambda: hang.netdrape(1.3, .8, .55, 5, 1), (1.35, .75, 2.60), .2, "a net full of nothing")
    d("Onions", lambda: hang.line(1.2, ["onion", "fish", "herb", "onion", "gourd"], 8, 3), (.95, -.55, 2.62), .1, "onions and fish, out of the rats' reach")
    d("Curtain", lambda: hang.curtain(1.0, 1.75, "sail", .45, 1.15, 5), (1.92, 1.32, 1.95), P2, "sailcloth between the berth and the bow")
    d("Curtain2", lambda: hang.curtain(1.0, 1.75, "sail", .40, .95, 6), (1.92, -1.30, 1.95), -P2, "the same")
    d("Blank", lambda: hang.blanket(1.9, .84, "sail", .66, .16, (1.1, .80, .50), 12), (.6, 1.72, .44), 0, "the hauler's blanket")
    d("MatA", lambda: gear.matfloor(1.6, .8, 11, SOUL), (.6, 1.0, 0), 0, "a mat")
    d("MatB", lambda: gear.matfloor(1.8, .75, 12, SOUL), (-.6, -.95, 0), .04, "a mat")
    d("CoilA", lambda: hang.coil(.30, 5, .026), (-2.35, -1.05, 0), 0, "hauling cable")
    d("CoilB", lambda: hang.coil(.17, 4, .016), (-.25, .02, .77), 0, "a cable she is splicing")

    def fid():
        m = Mesh()
        craft.turned(m, (0, 0, .02), (1, .1, 0), [(0, .022), (.24, .003)], BEAST, "bone", sides=6)
        craft.turned(m, (.05, .12, .025), (1, -.3, 0), [(0, .03), (.10, .03), (.11, .012), (.30, .012)], WOOD, "beam0", sides=7, col=1.1)
        return m
    d("NetB", lambda: hang.netdrape(1.1, .9, .6, 6, 7), (-1.9, -1.15, 2.40), .3, "a net hung up to dry")
    d("HerbB", lambda: hang.line(1.1, ["fish", "herb", "onion", "fish"], 9, 13), (-2.0, .25, 2.55), P2, "fish in the stove's smoke")
    d("Fid", fid, (-.95, .18, .77), .3, "a fid and a mallet")

    def lantern_window():          # the stern window
        m = Mesh()
        A = np.linspace(0, 2*math.pi, 17)
        P = [V(0, .30*math.cos(a), .30*math.sin(a)) for a in A]
        for f in (1, -1):
            m.poly("SrGlass", P[:-1][::f], [(.5+.2*math.cos(a), .30+.012*math.sin(a)) for a in A[:-1]][::f], (.75, .85, 1.))
        craft.rope(m, [p*1.08 for p in P], .045, hang.COPPER, "bar", sides=6, tail=False, col=1.1)
        for y in (-.10, .10):
            craft.member(m, (-.01, y, -.29), (-.01, y, .29), .02, .025, hang.COPPER, "bar", arris=0)
            craft.member(m, (-.01, -.29, y), (-.01, .29, y), .02, .025, hang.COPPER, "bar", arris=0)
        return m
    d("Port", lantern_window, (4.72, 0, 1.32), 0, "a round light from her stern")
    r.rec["lights"].append(dict(kind="daylight", id="port", at=[4.3, 0, 1.35], radius=3.2, strength=1.2, colour=[.75, .82, 1.], shadow=False, fixture="the round light in the bow"))

    def lady():
        m = Mesh()
        beasts.bone(m, [V(0, 0, 0), V(.05, 0, .55), V(.12, 0, 1.0), V(.10, 0, 1.22)], [.15, .19, .15, .07], WOOD, "beam0", 10, col=(1.1, .95, .75))
        craft.turned(m, V(.13, 0, 1.22), (.3, 0, 1), [(0, .06), (.08, .10), (.17, .10), (.24, .05), (.26, .004)], WOOD, "beam0", sides=10, col=(1.15, .95, .72))
        beasts.bone(m, [V(.24, 0, 1.36), V(.30, 0, 1.33)], [.035, .015], WOOD, "beam0", 6, col=1.1)
        for s in (-1, 1):
            beasts.bone(m, [V(.12, s*.17, .98), V(.24, s*.20, .74), V(.34, s*.06, .82)], [.05, .045, .035], WOOD, "beam0", 6, col=(1.05, .92, .75))
        return m
    d("Lady", lady, (4.30, -.55, 0), math.pi-.5, "her figurehead, brought in out of the rain")
    d("Boat", lambda: hang.line(.9, ["glove", "float"], 5, 8), (-2.1, -1.35, 2.0), .15, "mitts and floats")


def BurntRoom(r):
    d = D(r, gallery.BURNT)
    d("Blanket", lambda: hang.blanket(1.95, .86, "blood", .62, .20, 2.0, 7), (1.15, -1.25, .44), math.pi, "a rust-red blanket")
    d("ShelfS", lambda: hang.shelf(1.05, 41, BURNER, ("cup", "bowl", "cup")), (.62, -1.74, 1.50), S, "clay cups")

    def points():
        m = Mesh()
        wares_ = hang.hanging(.95, .62, "blood", 1.7, 7, fringe=False)
        m.add(wares_)
        for i in range(4):
            for j in range(9):
                p = V(-.38+j*.095, -.055, -.10-i*.13)
                m.poly("SrGlass", [p+V(-.018, 0, .05), p+V(0, 0, -.045), p+V(.018, 0, .05), p+V(0, 0, .035)], [(.5, .33), (.51, .33), (.51, .335), (.5, .335)], (.10, .10, .12))
        return m
    d("Points", points, (2.32, .72, 1.98), E, "arrowheads of black glass sewn to a red cloth")

    def knives():
        m = Mesh()
        craft.member(m, (-.42, -.03, 0), (.42, -.03, 0), .05, .09, DARK, "beam1", up=(0, 0, 1))
        for k in range(6):
            x = -.34+k*.136
            works.pole(m, (x, -.06, .10), (x, -.06, -.02), .013, WOOD, sides=6)
            P = [V(x-.020, -.062, -.02), V(x-.026, -.062, -.16), V(x+.004, -.062, -.27-.02*(k % 2)), V(x+.022, -.062, -.14), V(x+.018, -.062, -.02)]
            beasts.cutout(m, P, [.2, .1, .5, .9, .8], BEAST, "black", (.35, .36, .42), .012)
        return m
    d("Knives", knives, (-2.32, -.18, 1.72), W, "knives of black glass, made fast")

    def shrine():
        m = Mesh()
        craft.turned(m, (0, 0, 0), Z, [(0, .075), (.9, .068), (1.12, .055), (1.34, .003)], DARK, "beam0", sides=8, col=.55)
        for z in (.55, .85):
            craft.bind(m, (0, 0, z), Z, .072, 4, REED, .012, col=.6)
        for i, (x, y) in enumerate(((.17, -.12), (-.18, -.10), (.02, -.24))):
            m.add(hang.pot("bowl" if i else "cup", .06, i+3, fill=(1.1, .5, .3)), (x, y, 0))
        for k in range(5):
            beasts.bone(m, [V(0, 0, .15+.12*k), V(.10*math.cos(k*2.), .10*math.sin(k*2.), .22+.12*k)], [.010, .003], BEAST, "horn", 4, col=(.5, .3, .2))
        return m
    d("Shrine", shrine, (-1.05, 1.50, 0), N, "a burnt stake, for the mine they came out of")
    d("Apron", lambda: hang.coat("scraped", (.36, .25, .19), .85, .40, 3), (-.55, -1.74, 1.70), S, "a leather apron")

    def chain():
        m = Mesh()
        craft.member(m, (-2.2, 0, .06), (2.2, 0, .06), .06, .08, hang.IRON, "strap", arris=.004, col=.7)
        for a, b, s in ((-1.5, -.6, .28), (-.6, .5, .36), (.9, 1.6, .22)):
            craft.chain(m, [V(a+(b-a)*t, 0, .0-4*s*t*(1-t)) for t in np.linspace(0, 1, 9)], hang.IRON, "bar", .09, .012, col=.8)
        return m
    d.over("Chain", chain, 0, .95, 2.52, 0, 3.6, "a rail and a chain out of the mine")

    def block():
        m = Mesh()
        craft.turned(m, (0, 0, 0), Z, [(0, .19), (.18, .18), (.20, .16)], WOOD, "beam0", sides=11, col=.9)
        beasts.bone(m, [V(-.05, -.02, .24), V(.10, .03, .25)], [.05, .05], craft.Stock("SrWhite", dict(all=(.01, .115)), 4., "stone"), "all", 7, knob=(1.1, 1.1), col=.6)
        works.pole(m, (.02, .0, .24), (.06, -.34, .23), .016, WOOD, sides=6)
        q = chance("chips")
        for k in range(26):
            p = V(q.uniform(-.55, .45), q.uniform(-.22, .22), .012 if abs(q.random()) else 0)
            a, s = q.uniform(0, 6.3), q.uniform(.012, .035)
            beasts.cutout(m, [p, p+V(s*math.cos(a), s*math.sin(a), .008), p+V(s*math.cos(a+1.3), s*math.sin(a+1.3), .014)], [.2, .4, .7], BEAST, "black", (.5, .5, .6), .002)
        return m
    d("Block", block, (1.95, 1.12, .84), .4, "the splitting block, its hammer, and chips")
    d("Mat", lambda: gear.matfloor(1.6, .9, 14, BURNER), (.35, -.25, 0), .05, "a mat")
    d.over("Herbs", lambda: hang.line(.9, ["herb", "gourd"], 5, 11), 1.35, .15, 2.25, .3, .7, "herbs")

    def ore():
        m = Mesh()
        q = chance("glass")
        for k in range(7):
            p = V(q.uniform(-.28, .28), q.uniform(-.18, .18), .24)
            craft.turned(m, p, (q.uniform(-.4, .4), q.uniform(-.4, .4), 1), [(0, .03), (.03, .065), (.08, .05), (.11, .008)], BEAST, "black", sides=5, col=(.8, .45, .35))
        return m
    d("Ore", ore, (-1.55, -1.15, 0), 0, "black glass warming in the coals")


import gallery  # noqa: E402
import harbour  # noqa: E402
import spike  # noqa: E402
import steps  # noqa: E402
import weir  # noqa: E402

ROOMS = dict(WeirHouse=WeirHouse, PostHouse=PostHouse, HutLow=HutLow, HutHigh=HutHigh, ClayCellar=ClayCellar, SkullRoom=SkullRoom, StiltHall=StiltHall, RoseHouse=RoseHouse, Vault=Vault, RoofHouse=RoofHouse, HullHouse=HullHouse, BurntRoom=BurntRoom)
