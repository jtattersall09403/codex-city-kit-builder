"""What hangs, leans and covers in each room: the layer that brings it to its study (docs/identities/stilt-reed/studies). rooms.py calls dress.ROOMS[id](r) before it writes."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import fittings
import hang
import lodge
import weave
import mason
import sculpt
from hang import AMBER, CHALK
from house import free, under
from lite import basketry, drape
from stock import CLAY, PLASTER, BEAST, WHITE, MIRE, REED, YARN  # noqa: F401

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

    def lay(self, id, at, yaw, w, deep, kind, items, why, amount="some", **k):
        """What a player can take, on a top of ours that is no furniture: its middle at `at`, its back where the turn says."""
        self.r.rec["reserves"].append(dict(id=id, role="top", position=[float(at[0]), float(at[1]), float(at[2])-.03, float(yaw)+math.pi], extent=[w, deep, .03], built=True))
        self.r.goods(id+"-goods", dict(on=id), kind, items, why, amount, **k)

    def shelf(self, key, w, seed, who, at, yaw, why, items, kind="household", deep=.30, amount="some"):
        """A plank on pegs with the house's own things on it, each an item."""
        self(key, lambda: hang.shelf(w, seed, who, (), 0., deep), at, yaw, "a shelf: "+why)
        c, s_ = math.cos(yaw), math.sin(yaw)
        self.lay("on-"+key.lower(), (at[0]+s_*deep/2, at[1]-c*deep/2, at[2]+.02), yaw, w-.06, deep-.02, kind, items, why, amount)

    def store(self, key, at, yaw, why, rows, w=1.1, d=.36, h=1.62, seed=0, who=RIVER, amount="some"):
        """A rack of shelves on a wall with the house's things on it. rows: from the lowest shelf up, each (kind, items)."""
        self(key, lambda: riverside.store(w, d, h, len(rows), seed, who, back=True), at, yaw, "a rack: "+why)
        c, s_ = math.cos(yaw), math.sin(yaw)
        for i, (z, row) in enumerate(zip(riverside.store_levels(h, len(rows)), rows)):
            self.lay(f"on-{key.lower()}-{i+1}", (at[0]+s_*d/2, at[1]-c*d/2, at[2]+z), yaw, w-.10, d-.06, row[0], row[1], why, amount)

    def hank(self, key, at, yaw, r=.12, long=.5, n=6, t=.013, col=1., seed=0, what="a line made up on its peg"):
        """Rope made up and hung on a peg of its own."""
        def make():
            m = Mesh()
            hang.loop(m, V(0, -.050, .012), long, r*.62, n, t, col, seed, True, long*.18)
            craft.pin(m, V(0, .02, -.005), V(0, -.13, .02), .014, WOOD, "beam0", heads=(False, True), head=1.15)
            craft.turned(m, V(0, .01, -.005), (0, -1, .17), [(0, .016), (.13, .013), (.14, .004)], WOOD, "beam0", sides=7, col=.8)
            return m
        self(key, make, at, yaw, what)

    def ring(self, a, r):
        """A spot on a round wall at a bearing in degrees, and the turn of a thing with its back to it."""
        t = math.radians(a)
        return (r*math.cos(t), r*math.sin(t)), t-P2


def WeirHouse(r):
    d = D(r, weir.WEIR)
    d("Straw0", lambda: house.straw(weir.WEIR, 17., lambda p: p[1] < -.9), (0, 0, 0), 0, "straws that have worked loose overhead")
    d("Straw1", lambda: house.straw(weir.WEIR, 11., lambda p: p[1] >= -.9), (0, 0, 0), 0, "straws that have worked loose overhead")
    for k, e in enumerate(((5, 6), (7, 0), (1, 2), (3, 4))):          # the weave that stands out of their walls
        d(f"Ribs{k}", lambda e=e, k=k: house.ribs(weir.WEIR, e, seed=k), (0, 0, 0), 0, "the withies of the walls")
    d("PoolCoil", lambda: hang.hung_coil(.19, 6, .015, .8, 31), (-2.97, 2.2, -.62), W, "a wet line over the ledge")
    d("PoolGaffs", lambda: hang.gaffs(3, .55, 1.55, 32), (-2.92, -1.3, -2.04), W, "gaffs and a rake for the pool")
    d("PoolBag", lambda: hang.netbag(.17, .5, .9, 33), (-2.45, .55, -.35), 0, "floats over the pool")
    d("PoolBag2", lambda: hang.netbag(.19, .55, .8, 34), (2.35, -2.2, -.35), 0, "a keep-net")
    d("PoolTrap", lambda: base.many([lambda m, k=k: m.add(water.trap(1.0, .21, k, 0), (0, .05*k, .22+.38*k), .1*k) for k in range(2)]), (2.42, 2.6, -2.04), P2, "gar traps, drying")
    d("PoolLine", lambda: hang.line(2.2, ["float", "shell", "float"], 13, 35, False, .2), (-2.86, -3.2, -.55), W, "floats on the wall")
    d.over("BagA", lambda: hang.netbag(.19, .55, .8, 1), 2.3, -.2, 2.05, 0, .1, "a bag of floats")
    d.over("BagB", lambda: hang.netbag(.16, .48, .6, 2), -2.0, .9, 2.0, 0, .1, "a bag of floats")
    d.hank("CoilD", (-2.90, .92, 1.78), W, .15, .62, 6, .015, .9, 8, "a wet line")
    d.hank("CoilE", (-2.90, 1.28, 1.70), W, .12, .48, 6, .011, 1.1, 9, "a mending line")
    d.over("FishA", lambda: hang.line(1.15, "fish", 9, 1), -.05, 1.15, 2.72, .1, .9, "split fish in the smoke")
    d.over("FishB", lambda: hang.line(1.0, "fish", 8, 2), .45, 1.95, 2.80, -.05, .8, "more of the same")
    d("Pot", lambda: hang.cauldron(.21, .34), (.25, 1.5, 1.14), .6, "the pot on its chain")
    d("NetFrame", lambda: lodge.netframe(1.5, 1.42, 3, twine=.0058, mesh=.118, col=(.66, .54, .38)), (-2.02, 3.80, 0), math.pi/4, "a net that is being mended")
    d.shelf("ShelfN", 1.5, 3, RIVER, (.0, 4.70, 1.45), N, "her pots", ['ewer', 'King of the Murkmire.esp:9849CB', 'bottle#3', 'beaker#2', 'beaker#3'], 'household')
    d.shelf("ShelfNE", 1.25, 8, RIVER, (2.02, 3.82, 1.50), -math.pi/4, "bowls", ['beaker', 'beaker#2', 'bottle', 'ewer'], 'household')
    d("BlankN", lambda: lodge.blanket(1.95, .90, .60, .34, 31, ((.62, .44, .22), (.56, .38, .18), (.60, .42, .21)), 1., .24, rumple=2.4), (0, 4.22, .50), 0, "her blanket")
    d("BlankW", lambda: lodge.blanket(1.95, .90, .64, .34, 32, ((.20, .36, .34), (.17, .31, .31), (.34, .44, .38), (.19, .34, .33)), 1., .26, rumple=2.4), (2.38, 1.75, .50), E, "his and his wife's blanket")
    d("ThrowN", lambda: base.many([lambda m: drape.throw(m, drape.lying((0, 0, 0), 0, .98, (-1,), 3, .035), YARN, (1.25, 1.15), (.52, .38, .20), .62, "wool", 4, .038, [(.08, .14, (.22, .13, .08)), (.82, .9, (.22, .13, .08))], .02, .06, (18, 18))]), (-.30, 4.17, .55), 0, "a second blanket, thrown off in the night")
    d("ThrowW", lambda: base.many([lambda m: drape.throw(m, drape.lying((0, 0, 0), 0, .98, (-1,), 6, .035), YARN, (1.2, 1.1), (.20, .34, .32), -.55, "wool", 9, .038, [(.1, .16, (.55, .45, .28)), (.8, .86, (.55, .45, .28))], .02, .06, (18, 18))]), (2.33, 1.35, .55), E, "the one they fight over")
    d("MatDoor", lambda: lodge.canemat(1.7, 1.25, 1, .0125, (1., .90, .70)), (-.55, -3.55, 0), .06, "a mat by the door")
    # round the water hole: what wet feet bring up, caked and trodden, and plain reed mats laid in it to stand on
    N_, S_ = (-1.10, 1.02, 1.45, .78, P2+.06), (-1.18, -1.70, 1.45, .86, .16)
    for k, (x, y, w, l, a) in enumerate(((-.92, .70, 1.35, 2.5, .0), (-1.30, -1.42, 2.3, 1.75, .10), (-.55, -.45, 1.5, 1.7, .7), (-2.15, -1.25, 1.3, 1.35, 2.1))):          # two or three over each other, so that it has no outline
        d(f"Mire{k}", lambda w=w, l=l, k=k: base.many([lambda m: cover.mire(m, (0, 0, 0), w, l, MIRE, 0, k+2, .014, (.58, .54, .50), n=20, clods=.014)]), (x, y, .001+.0015*k), a, "mud trodden up from the pool")
    d("MatHole", lambda: lodge.canemat(N_[2], N_[3], 21), (N_[0], N_[1], .024), N_[4], "a reed mat at the water hole")
    d("MatHoleS", lambda: lodge.canemat(S_[2], S_[3], 22, col=(1.5, 1.46, 1.3), lost=.02), (S_[0], S_[1], .024), S_[4], "another, half in the mud")
    d("MatHearth", lambda: lodge.canemat(1.35, .85, 2, .0125, (1., .80, .52)), (-.12, .42, 0), -.04, "a mat by the fire")
    d("MatBed", lambda: lodge.canemat(1.6, .85, 5, .0125, (1., .80, .52)), (.1, 3.28, 0), .03, "a mat by her bed")
    d("LampChain", lambda: base.many([lambda m: craft.chain(m, [V(0, 0, 0), V(0, 0, under(weir.WEIR, .9, -1.1)-2.60)], hang.IRON, "bar", .07, .010, col=.7)]), (.9, -1.1, 2.725), 0, "the lantern's chain")
    d("Traps", lambda: base.many([lambda m, k=k: m.add(riverside.creel((.60, .72)[k], (.19, .22)[k], k), (0, .50*k, 0)) for k in range(2)]), (-2.55, 2.45, 0), 0, "eel creels")
    d.over("Tray", lambda: riverside.tray(.62, .72, 1, .10), -1.30, 1.55, 2.62, .15, .5, "a tray of split reed, for drying")
    d("FloatHeap", lambda: riverside.floatheap(20, 3, .24, True), (1.62, -2.62, 0), .3, "floats off a net")
    d("FloatLine", lambda: riverside.floats([(-.75, 0, .10), (0, -.03, -.12), (.75, 0, .08)], 9, .058, 2), (-2.88, -3.45, 1.95), W, "cork wheels on their line")
    d("Floats", lambda: hang.line(1.1, ["float", "float", "gourd"], 9, 4, False, .10), (2.02, -3.80, 1.62), -3*math.pi/4, "floats on a line")
    d("HanksB", lambda: lodge.hanks(1.05, 7, 5, (.44, .68), 1.88), (-2.90, -1.48, 0), W, "lines and bridles, more of them")
    d("TableCoil2", lambda: hang.coil(.060, 3, .007, 8, (.55, .95, .80)), (1.14, -.62, .722), 1., "and the metal one")
    d("TableCoil", lambda: hang.coil(.085, 4, .009, 3), (.80, -1.62, .722), 0, "the cord she is mending with")
    d.hank("CoilB", (-2.90, 2.50, 1.72), W, .10, .42, 6, .009, (.55, .95, .80), 2, "metal rope of the Kothringi")
    d("Oars", lambda: hang.oars(3, 2.15, 1), (-2.05, -3.78, 0), 3*math.pi/4, "two oars and a gaff")
    d("Chime", lambda: water.chimes(.55, 5, 3, (.10, .24)), (2.88, -1.52, 1.76), P2, "chimes in the window")
    d.over("Herbs", lambda: hang.line(.9, ["fish", "herb", "fish", "fish"], 7, 5), -1.35, -.35, 2.42, P2, .7, "herbs for the pot")
    d("Hang", lambda: hang.hanging(.55, .95, "sail", (1.1, .72, .40), 1), (-2.90, 1.98, 1.95), W, "a cloth in the family's ochre")
    d.store("Store", (2.86, .10, 0), E, "what they sell, and what they keep", [("household", ["basket", "bucket", "basket#2"]), ("household", ["basket#3", "pot", "basket#4"]), ("for sale", ["ripper eel scales", "argonia mullet", "lizard tooth", "swamp ray meat cooked", "argonia mullet#2", "ripper eel scales#2"]), ("household", ["ewer", "beaker", "bottle", "bowl", "beaker#3", "bottle#2", "bowl#2"]), ("household", ["bottle#3", "King of the Murkmire.esp:9849CB", "beaker#2", "leather strips", "resin", "ewer#2"])], h=1.86, seed=3, amount="full")
    d("Baskets", lambda: base.many([lambda m, k=k: basketry.basket(m, ((0, .43)[k], (0, -.03)[k], 0), REED, (.20, .18)[k], (.66, .46)[k], "creel" if k else "belly", (1., .82, .58), (.55, .66, (.42, .20, .12)), lid=True, seed=k+3, yaw=.4+k) for k in range(2)]), (1.36, 3.86, 0), -.9, "two lidded baskets by the bed, for meal and for wool")
    d.lamp("LampN", RIVER, (-.95, 3.05, 2.95), .55)
    for f in r.rec["fires"]:          # six lights are the most the game shows at one spot: the pool has the lane's daylight
        f["light"] = f["light"] and f["id"] != "pool-lamp"
    r.glow("hatch", (-2.22, .6, -.95), (.60, .82, .72), 1.3, 1.3, "daylight off the pool, up through the hatch")


def PostHouse(r):
    d = D(r, weir.POST)
    d("Straw0", lambda: house.straw(weir.POST, 17., lambda p: True), (0, 0, 0), 0, "straws that have worked loose overhead")
    for k, e in enumerate(((0, 1), (2, 3))):
        d(f"Ribs{k}", lambda e=e, k=k: house.ribs(weir.POST, e, .125, seed=k+5), (0, 0, 0), 0, "the withies of the walls")
    d("MatFloor", lambda: lodge.rug(1.75, 1.15, 9), (-.18, -.34, 0), .10, "a rug for cold feet")
    d.over("Bag", lambda: hang.netbag(.15, .42, .7, 3), 1.05, 1.1, 2.15, 0, .1, "a bag of floats")
    d("TrapsB", lambda: base.many([lambda m, k=k: m.add(riverside.creel((.56, .52)[k], (.17, .20)[k], k+4), ((0, .02)[k], (0, -.42)[k], 0)) for k in range(2)]), (1.48, 1.30, 0), 0, "two eel creels")
    d("Fish", lambda: hang.line(1.05, "fish", 5, 3, False, .10), (1.10, 1.96, 2.12), 0, "a string of fish")
    d("Gourds", lambda: riverside.floats([(-.55, 0, .12), (-.1, -.02, -.02), (.55, 0, .16)], 8, .062, 6), (1.71, .90, 2.10), E, "cork wheels on their line")
    d.hank("Coil", (1.74, 1.12, 1.50), E, .16, .58, 7, .016, 1., 4)
    d.shelf("ShelfE", .74, 5, RIVER, (1.75, 1.36, 1.66), E, "all they want within reach", ["beaker#2", "lizard tooth", "leather strips", "resin", "beaker"], "tools", .24, "full")
    d("Hooks", lambda: riverside.hooks(.34, 2, 1), (1.74, 1.52, 1.44), E, "hooks for the big ones")
    d.hank("Coil2", (-1.74, 1.10, 1.78), W, .10, .44, 6, .010, (.55, .95, .80), 5, "metal rope")

    def gate():
        m = Mesh()
        m.add(riverside.pulley(.125), (0, -.10, 2.68), 1.15)          # turned so that the wheel is seen in its slot
        w = [V(.108*math.cos(a)*math.cos(1.15), -.10+.108*math.cos(a)*math.sin(1.15), 2.355+.108*math.sin(a)) for a in np.linspace(math.pi*1.06, -.06*math.pi, 9)]          # over the wheel, in its groove
        craft.rope(m, [V(-.42, .30, 1.10), V(-.22, .02, 1.86), *w, V(.30, .08, 1.80), V(.50, .20, 1.16)], .0125, REED, sides=6, tail=False)
        craft.turned(m, V(.50, .20, 1.17), -Z, [(0, .03), (.10, .035), (.16, .004)], WOOD, "beam0", sides=6)
        return m
    d("Gate", gate, (-.35, 1.70, 0), 0, "the rope that drops the gate")
    d("Chime", lambda: water.chimes(.4, 4, 8, (.10, .20)), (1.66, .30, 1.72), P2, "chimes in the window")
    d("Teeth", lambda: hang.line(.9, "teeth", 14, 9, False, .10, None, 1.3), (-.95, 2.0, 2.05), N, "a tooth of every fish worth the telling")
    d.over("Herb", lambda: hang.line(.55, "herb", 4, 2), 1.15, .2, 2.05, .4, .4, "herbs against the flies")
    r.glow("slot", (.1, .60, -.22), (.58, .82, .70), 1.1, 1.0, "the water through the slot they watch by")

    def slot():
        m = Mesh()
        w, l = 1.04, .74
        E = [V(-w/2, -l/2, 0), V(w/2, -l/2, 0), V(w/2, l/2, 0), V(-w/2, l/2, 0)]
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):          # the shaft, lined with boards, and its kerb
            for k in range(6):
                craft.member(m, E[a]-Z*(.12+.26*k), E[b]-Z*(.12+.26*k), .05, .25, WOOD, works.BOARDS[k % 4], arris=0, up=(0, 0, 1), col=np.array([.7, .85, .72])*(.8-.09*k))
            craft.member(m, E[a]-Z*.02, E[b]-Z*.02, .08, .05, WOOD, "beam1", col=.8)
        for x in (-.18, .20):
            works.pole(m, (x, -l/2, .0), (x, l/2, .0), .020, WOOD, sides=6, col=.7)
        m.solid((0, 0, -.03), (w, l, .06))
        return m
    d("Slot", slot, (.1, .65, 0), 0, "the slot they watch the lane through")


def _hut(r, h, high):
    d = D(r, h)
    R = 2.50
    for i, (a, k, z) in enumerate(((20, "teeth", 2.42), (160, "teeth", 2.42), (55, ["joint", "skull", "shell", "feather", "joint"], 2.50), (125, ["skull", "joint", "feather", "joint", "shell"], 2.50))):
        (x, y), t = d.ring(a, 1.55)
        d.over(f"Line{i}", lambda k=k, i=i: hang.line(1.1, k, 16 if k == "teeth" else 7, i, False, .16, None, 1.25), x, y, z, t, 1.1, "teeth and joints on a cord")
    for i, (a, k) in enumerate(((75, "feather"), (105, "feather"), (270, "feather"))):
        (x, y), t = d.ring(a, 1.0)
        d.over(f"Feather{i}", lambda i=i: hang.line(.34, "feather", 3, i+3, True), x, y, 2.75, t, .3, "hackwing feathers, one bunch for each storm")
    return d, R


def _paint(h):
    """White marks on the posts and the wall plate of a round hut: chevrons in twos, and strokes in threes, laid thin with a finger: they fail at their ends and the wood shows in them."""
    m = Mesh()
    p = np.asarray(h.plan, float)
    c = p.mean(0)
    q_ = chance("paint")

    def ink(P, w, off):
        n = len(P)
        e = np.sin(np.linspace(.35, 2.79, n))**.55
        W_ = w*e*np.array([q_.uniform(.80, 1.12) for _ in range(n)])
        t = np.array([[[q_.uniform(.58, 1.)]*3 for _ in (0, 1)] for _ in range(n)])*np.array([.86, .80, .68])
        weave.ink(m, P, W_, hang.STONE, "all", t, off)
    for i in range(len(p)):
        q, w = V(*p[i], 0), V(*c, 0)
        f = weave.unit(w-q)
        q = q+f*.03
        s_ = np.cross(Z, f)
        for z, up in ((1.17, 1), (1.24, 1), (1.31, 1), (.94, -1), (.87, -1)):
            for lo, hi in ((-1.15, 0.), (0., 1.15)):
                P = [q+Z*(z+up*.055*(1-abs(a)/1.15)+q_.uniform(-.002, .002))+(f*math.cos(a)+s_*math.sin(a))*.0935 for a in np.linspace(lo, hi, 7)]
                a = (lo+hi)/2
                ink(P, .021, (f*math.cos(a)+s_*math.sin(a))*.0022)
        for k in range(3):          # a row of finger ends between them
            a = (k-1)*.55
            u = f*math.cos(a)+s_*math.sin(a)
            o = q+Z*1.055+u*.0935
            t = np.cross(Z, u)
            ink([o-t*.011, o-t*.004, o+t*.004, o+t*.011], .022, u*.0025)
        r = V(*p[(i+1) % len(p)], 0)
        L = np.linalg.norm(r-V(*p[i], 0))
        u = (r-V(*p[i], 0))/L
        o = np.cross(Z, u)
        o = o if o @ (w-q) > 0 else -o
        for t in (.30, .70):
            for k in (-1, 0, 1):
                b = V(*p[i], h.high-.02)+u*(L*t+k*.050)
                E_ = np.linspace(-.80, .58, 7)
                P = [b+u*.022*math.sin(2.2*(j/6-.5))+(o*math.cos(e)+Z*math.sin(e))*.0728 for j, e in enumerate(E_)]
                for a, z in ((0, 4), (3, 7)):
                    e = E_[a:z].mean()
                    ink(P[a:z], .024, (o*math.cos(e)+Z*math.sin(e))*.0025)
    return m


def _mends(d, R, places, col):
    """Holes in the hide walls, each mended with a piece sewn over it."""
    for i, (a, z, w, h_) in enumerate(places):
        (x, y), t = d.ring(a, R)
        d(f"Mend{i}", lambda i=i, w=w, h_=h_: hang.patch(w, h_, col, "scraped", i), (x, y, z), t, "a mend in the wall")


def HutLow(r):
    d, R = _hut(r, spike.LOW, False)
    (x, y), t = d.ring(170, R-.09)
    d("Tools", lambda: hang.tools(.8, 1, ("awl", "mallet", "awl", "saw", "awl")), (x, y, 1.75), t, "what she cuts and stitches with")
    (x, y), t = d.ring(28, R-.2)
    d("Bags", lambda: hang.line(.9, ["gourd", "joint", "herb", "skull"], 6, 12), (x, y, 1.75), t, "herbs and gourds over the bed")
    d.lay("rubber", (-.55, 1.95, 0), 0., .9, .4, "for sale", ["argonian-stilt-reed:raw-rubber"], "sheets of raw rubber", amount="full")
    d("Sap", lambda: gear.bowl(.235, .15, seed=1), (.68, -.42, 0), .5, "sap she is thickening by the fire, and its stick")
    for i, (a, c) in enumerate(((104, AMBER*.80), (115, hang.TAR*1.4), (126, AMBER*.45), (137, AMBER*.65))):
        (x, y), t = d.ring(a, R-.05)
        d(f"Sheet{i}", lambda c=c, i=i: hang.sheet(c, 1.05+.14*(i % 3), .44, i), (x, y, 1.78), t, "a sheet of rubber as long as a person, pinned up to cure")
    d.lay("boots", (-1.42, 1.62, 0), 0., .8, .5, "for sale", ["boot", "boot#2", "boot#3"], "boots that she has dipped")
    d("Gloves", lambda: hang.line(1.05, "glove", 7, 4), (0, R-.13, 1.42), N, "the wooden hands she dips, on their pegs")
    (x, y), t = d.ring(58, R-.10)
    d("Mask", lambda: hang.mask(.36, .56, "beast", "black", 1), (x, y, 1.55), t, "the face that keeps the storm out, cut in the post's own wood")
    (x, y), t = d.ring(198, R-.10)
    d("Mask2", lambda: hang.mask(.28, .42, "plain", "black", 2), (x, y, 1.62), t, "her mother's face, cut in the post")
    d("Hide", lambda: gear.hiderug(1.30, .92, seed=5), (-.04, -.78, 0), .08, "a spotted hide for whoever has come to buy")
    (x, y), t = d.ring(48, R-.08)
    d("CordsA", lambda: hang.knots(.52, 3, 3), (x, y, 1.82), t, "the storms of her life, a knot for each")
    (x, y), t = d.ring(69, R-.08)
    d("CordsB", lambda: hang.knots(.44, 3, 4), (x, y, 1.80), t, "the storms of her mother's")
    d("Paint", lambda: _paint(spike.LOW), (0, 0, 0), 0, "her mother's marks, painted on the posts")

    d("PaintedPot", lambda: hang.paintedpot(.17, .39, 1), (.40, 1.98, 0), 0, "water from the hedge")
    d("Spark", lambda: hang.sparkjar(.12, .25, 1), (.66, 1.72, 0), 0, "splinters of a struck bone in a jar: they hold the charge for years")
    d("Bench", lambda: hang.benchwork(.80, .58, 3), (-1.45, .36, .705), P2, "hides rolled and tied, her awls and her scraps")
    d.lay("work", (-1.45, .95, .70), P2, .36, .58, "for sale", ["resin", "ripper eel scales", "leather strips"], "sap, and scales to be sewn", amount="full")
    _mends(d, R-.075, ((32, .98, .34, .30), (148, 1.02, .30, .36), (328, 1.2, .36, .30)), (.40, .33, .28))
    r.glow("spark", (.66, 1.55, .42), (.45, .68, 1.), 1.7, .8, "struck bone in a jar")


def HutHigh(r):
    d, R = _hut(r, spike.HIGH, True)
    d("Bags3", lambda: hang.line(1.0, ["pouch", "gourd", "herb", "joint"], 7, 23), (0, 2.28, 2.05), N, "what the watch has dried")
    (x, y), t = d.ring(42, R-.2)
    d("Bags4", lambda: hang.line(.8, ["roll", "pouch", "roll"], 3, 24, s=1.15), (x, y, 1.92), t, "bedding slung out of the way")
    d("Gaffs", lambda: hang.gaffs(5, 1.15, 1.9, 4), (0, R-.10, 0), N, "eel rakes and hooked poles, tied in the rail")
    d("SnailBowl", lambda: gear.bowl(.15, .11, None, 6), (-.66, 1.22, 0), 0, "a bowl")
    d.lay("snails", (-.66, 1.22, .06), 0., .22, .22, "kitchen", ["snail meat", "snail meat#2"], "snails for the watch", amount="full")
    d("BoxB", lambda: fittings.case(.52, .34, .27, 8, False, .85), (1.66, -.02, 0), P2, "a box under his bed")
    d("Drum", lambda: hang.drum(.23, .50, 2), (1.02, 1.66, 0), .3, "the drum that wakes the lower hut")
    d.lay("spears", (0., 1.98, 0), 0., 1.25, .42, "tools", ["King of the Murkmire.esp:1C1C5F", "King of the Murkmire.esp:1AD5D1"], "a guard's bone spear, and a pot")
    for i, (a, z, row) in enumerate(((62, 1.72, "scraped"), (63, .98, "scale"), (118, 1.66, "croc"))):
        (x, y), t = d.ring(a, R-.07)
        d(f"Shield{i}", lambda row=row, i=i: hang.shield(.33-.03*i, row, True, i, col=((.80, .52, .34), (1.4, 1.25, 1.1), (.8, .75, .6))[i]), (x, y, z), t, "a face painted on hide, its hoop sewn to the wall")
    d("Game", lambda: hang.game(2), (-.88, -.18, 0), P2+.06, "a game of bone men, left in the middle")
    for i, a in enumerate((8, 172)):
        (x, y), t = d.ring(a, R-.22)
        d(f"Bags{i}", lambda i=i: hang.line(1.0, ["pouch", "herb", "pouch", "skull", "pouch"], 5, i+7, s=1.2), (x, y, 1.78), t, "each guard's own things over his bed")
    d("BlankA", lambda: hang.blanket(1.7, .74, "blood", .44, .16, .80, 4, plain=True), (1.75, .42, .435), E, "a blanket")
    d("ThrownA", lambda: hang.thrown(.62, .92, .13, "sack", (.62, .50, .44), 4), (1.72, .78, .47), .2, "a cloth thrown over it")
    d("BlankB", lambda: hang.thrown(.74, .80, .10, "sack", (.60, .50, .44), 9), (-1.74, .80, .445), -.3, "a cloth thrown over his bed")
    d("BlankF", lambda: hang.fold(.50, .42, .15, "sack", .74, 3, 6, 1.6), (-1.72, -.12, .425), -1.25, "a blanket folded")
    d("Skin", lambda: hang.pouch(.095, .34, 7, (.62, .40, .26)), (1.29, .02, .44), .4, "a water skin, slung from the bed")

    def stake():
        m = Mesh()
        craft.turned(m, (-.45, 0, .062), (1, 0, 0), [(0, .052), (.02, .058), (.62, .056), (.70, .052), (.86, .026), (.96, .003)], WOOD, "beam0", sides=9, col=np.array([1., .88, .70]))
        q = chance("shavings")
        for k in range(30):          # each curls as the blade left it
            a, r_, t = q.uniform(0, 6.3), q.uniform(.012, .026), q.uniform(2.2, 5.2)
            p, u, w = V(q.uniform(-.15, .80), q.uniform(-.28, .28), .003), V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)*q.uniform(.008, .016)
            n_ = 5
            P = np.array([[p+u*(r_*math.sin(b_)+.012*b_)+Z*(r_*(1-math.cos(b_)))+w*s_ for s_ in (-1, 1)] for b_ in np.linspace(0, t, n_)])
            for f in (False, True):
                m.grid(WOOD.mat, P, np.array([[(.05*i, float(WOOD.v("beam0", .3+.1*j))) for j in (0, 1)] for i in range(n_)]), np.array([1., .90, .70])*q.uniform(.75, 1.), True, flip=f)
        return m
    d("Stake", stake, (.55, 1.0, 0), -.6, "a stake he is carving, and the shavings")
    d("Mat", lambda: gear.matfloor(1.5, .85, 6, SPIKE, "cane", 1.15, (.92, .72, .48)), (.12, -1.02, 0), .05, "a mat at the door")
    d("MatG", lambda: gear.matfloor(1.25, .62, 8, SPIKE, "cane", 1.15, (.86, .68, .46), .07), (-.90, .10, 0), P2+.06, "a long mat by his bed")
    _mends(d, R-.075, ((32, .98, .34, .30), (148, 1.02, .30, .36), (150, .62, .30, .22), (28, .60, .26, .24), (328, 1.2, .36, .30)), (.66, .44, .26))
    d("Eggs", lambda: gear.bowl(.17, .12, None, 3), (-1.02, -.86, 0), 0, "a bowl for what they take from the nests")
    d.lay("nest-eggs", (-1.02, -.86, .095), 0., .26, .26, "kitchen", ["bird egg", "hackwing egg", "bird egg#2"], "eggs out of the hedge", amount="full")


def ClayCellar(r):
    d = D(r)
    for i, (x, y, z, t) in enumerate(((-1.90, -.92, .80, .1), (-1.88, -.90, .845, -.2), (-1.86, -.52, .80, .3))):
        d("RawRubber", lambda: hang.slabs(.34, .26, 1, 1), (x, y, z), P2+t, "a sheet of raw rubber", item="argonian-stilt-reed:raw-rubber")
    for i, (a, q) in enumerate(((.5, 1.7), (2.5, 1.6), (1.5, 1.9))):
        x, y = q*math.cos(a), q*math.sin(a)
        d(f"Scorch{i}", lambda i=i: hang.scorch(.75, 8, i), (x, y, .0), i, "where the lightning went into the clay")
        d(f"Sparks{i}", lambda i=i: hang.sparks(.21, 1.9, 4, i), (x*.95, y*.95, 0), i*2., "blue fire on the bone")
    for i, (x, y, n, w) in enumerate(((-.7, .35, 9, .45), (.95, -.35, 11, .50), (.1, 1.25, 5, .30))):
        d(f"Roots{i}", lambda x=x, y=y, n=n, w=w, i=i: bone.rootfall((x, y), n, w, .78, i+3), (x, y, bone.claydome(x, y)), 0, "roots through the roof")
    d("Moulds", lambda: bone.dipped(1.25, 3, 1.62, 2, 1), (-2.10, -.25, 0), W, "hands and feet of wood, dipped and hung to dry")

    def dish():          # what the flame stands on
        m = Mesh()
        clay = craft.Stock("SrClay", dict(all=(0, .06)), 4., "stone")
        craft.turned(m, (0, 0, 0), (0, 0, 1), [(0, .045), (.004, .060), (.018, .074), (.021, .070), (.009, .055), (.008, 0)], clay, "all", sides=18, col=.50, cap=False)
        craft.turned(m, (0, 0, .007), (0, 0, 1), [(0, .040), (.004, .030), (.012, .020), (.045, .017), (.050, .014), (.046, 0)], BEAST, "bone", sides=12, col=np.array([1., .90, .66]), cap=False)
        return m
    d("CandleDish", dish, (-1.57, .30, .802), 0, "a dish with a stub of tallow")
    r.rec["fires"].append(dict(id="clay-lamp", kind="candle", at=[-1.57, .30, .86], light=True, fixture="held: the candle on the bench", light_at=[-1.35, .20, 1.25]))

    def broken():
        m = Mesh()
        craft.turned(m, (0, 0, .16), (1, .2, .1), [(0, .12), (.12, .20), (.24, .19)], hang.GOODS, "ware0", sides=26, col=.9, cap=False)
        craft.turned(m, (0, 0, .16), (1, .2, .1), [(.24, .175), (.12, .185), (0, .10)], hang.GOODS, "ware0", sides=26, col=.45, cap=False)
        for k in range(4):
            a = k*1.4
            p = V(.36+.12*math.cos(a), .16*math.sin(a), .012)
            beasts.cutout(m, [p, p+V(.09, .02, .02), p+V(.05, .08, 0)], [0, 1, .5], BEAST, "horn", (1.1, .62, .42), .012)
        return m
    d("Broken", broken, (1.15, -.30, 0), .7, "a jar that nobody swept up")


def SkullRoom(r):
    d = D(r)
    d.lay("taken", (-2.95, -1.15, 0), .5, 1.2, .7, "tools", ["Skyrim.esm:0135B8", "Skyrim.esm:013982", "Skyrim.esm:01397E"], "what the beaten carried, in a heap, waiting to be shared out")
    d("Blanket", lambda: bone.cloak(1.25, .90, .30, seed=3), (-1.02, 1.62, .485), 0, "a Legion cloak for a blanket")
    d("MatA", lambda: bone.rushmat(1.6, .85, 7), (-.95, .72, 0), .05, "a mat by the bed")
    d("MatB", lambda: bone.rushmat(1.35, .8, 8), (-1.78, -.52, 0), 1.45, "a mat by the way in")



def _shells(m, a, b, z, seed=0):
    """A band along a wall: a plaited strip between two withies with a bed of shells sewn close on it."""
    a, b = V(*a[:2], z), V(*b[:2], z)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    o = np.cross(Z, u)
    R = chance(("shells", seed, round(L, 2)))
    S = np.linspace(0, L, max(2, round(L/.5))+1)
    cover.mat_over(m, [[a+u*x+o*.036+Z*k*.10 for x in S] for k in (1, 0, -1)], REED, fringe=0, hem=False, thick=.010, col=.82, out=o, seed=seed)
    for k in (-1, 1):
        works.pole(m, a+o*.045+Z*k*.108, b+o*.045+Z*k*.108, .020, WOOD, sides=6, seed=seed+k, col=.85)
    n = max(1, round(L/.155))
    for i in range(n):
        big = i % 3 == 0
        p = a+u*L*(i+.5)/n+o*.042+Z*(R.uniform(-.008, .008) if big else (.028 if i % 3 == 1 else -.028))
        hang.scallop(m, p, o, (.060 if big else .042)*R.uniform(.9, 1.12), R.uniform(.74, 1.), 6 if big else 5, R.uniform(-.3, .3)+(math.pi if i % 3 == 2 else 0))


def StiltHall(r):
    h = steps.HALL
    d = D(r, h)
    d("WetNet", lambda: hang.netdrape(2.2, 1.6, .55, 41, 3), (1.6, -1.6, -.45), .3, "a net hung to dry over the water")
    d("WetBag", lambda: hang.netbag(.20, .6, .9, 42), (-1.2, -2.0, -.45), 0, "a keep-net")
    d("WetCoil", lambda: hang.hung_coil(.22, 6, .018, .7, 43), (3.30, .2, -1.55), E, "a mooring line")
    d("WetGaffs", lambda: hang.gaffs(4, .8, 1.9, 44), (3.32, -1.4, -3.30), E, "gaffs, for what floats in")
    d("WetShells", lambda: hang.line(1.8, ["float", "shell", "gourd", "float"], 11, 45, False, .15), (3.32, 1.9, -1.35), E, "floats and shells")
    d("StatueS", lambda: hang.statue(1.72, 2), (3.02, -4.20, 0), -.7, "somebody's ancestor")
    def roperail():
        m = Mesh()
        X = (-1.05, 0, 1.05)
        for k, x in enumerate(X):
            works.pole(m, (x, 0, 0), (x, 0, 1.0), .045, WOOD, sides=9, seed=k)
        for z, drop in ((.90, .16), (.50, .11)):
            for a, b in zip(X, X[1:]):
                craft.rope(m, craft.sag(V(a, -.01, z), V(b, -.01, z), drop, 9), .022, REED, sides=7, tail=False, col=(1., .86, .62))
            for x in X:
                weave.lash(m, (x, 0, z), Z, .056, 3, .017, 0, per=10, sides=5, col=(1., .86, .62))
        return m
    d("RopeRail", roperail, (-1.62, 2.66, 0), P2, "a rope rail at the stair")
    d.over("Herb3", lambda: hang.line(1.6, ["herb", "fish", "onion", "herb", "fish"], 14, 27), .9, -.5, 2.85, .4, 1.4, "herbs and fish")
    d.over("BagA", lambda: hang.netbag(.20, .55, 1., 4), -.9, -.9, 2.9, 0, .1, "floats in a bag")
    d.over("BagB", lambda: hang.netbag(.17, .50, .8, 5), 2.2, -.6, 2.8, 0, .1, "floats in a bag")

    def band(i):
        m = Mesh()
        for a, b in free(h, i, 0, 2.02, 2.32):
            _shells(m, a, b, 2.22, i)
        return m
    for i in range(4):
        d(f"Band{i}", lambda i=i: band(i), (0, 0, 0), 0, "a band of shells along a wall of the hall")
    d.over("NetA", lambda: hang.netdrape(2.6, 1.7, .60, 1, 0, .15), 1.2, -2.0, 3.35, .15, 2.4, "a net with its glass floats")
    d.over("NetB", lambda: hang.netdrape(2.0, 1.4, .66, 2, 0, .14), -1.75, 1.0, 3.25, 1.2, 1.8, "a net with its glass floats")
    for i, (x, y, z, n) in enumerate(((-1.05, -1.75, 2.95, 1), (1.55, -2.35, 2.95, 1), (-1.25, .55, 2.95, 1), (1.35, .55, 2.9, 2))):
        d.over(f"Globe{i}", lambda i=i, n=n: hang.globes(n, .155 if i < 2 else .13, .28, i), x, y, z, .4*i, .1, "a net-maker's float")
    d.over("Herb4", lambda: hang.line(1.5, "herb", 8, 31), 2.45, -1.3, 2.75, P2, 1.3, "herbs drying over the food")
    d.over("Fish", lambda: hang.line(1.4, ["fish", "fish", "onion"], 9, 6), -1.35, -1.55, 3.0, P2, 1.2, "fish and onions")
    d.over("Herbs", lambda: hang.line(1.5, "herb", 9, 7), 1.9, .9, 2.9, 0, 1.3, "herbs over the counter")
    d.over("Fish2", lambda: hang.line(1.6, ["fish", "herb", "fish", "float"], 12, 16), .3, -.75, 2.95, .1, 1.4, "fish over the long table")
    d.over("Herb2", lambda: hang.line(1.4, ["herb", "onion", "herb"], 9, 17), -.6, 2.2, 2.9, .3, 1.2, "herbs and onions")
    d("Pot", lambda: hang.cauldron(.27, .30), (.2, .7, 1.14), .4, "the stew")
    for i, y in enumerate((-.95, -3.25)):
        d(f"CurtainL{i}", lambda i=i: hang.curtain(2.05, 1.12, "sail", .42, (.40, .72, .72) if i else (.84, .56, .50), i, figured=False, trim=(.92, .80, .58)), (-2.50, y, 1.40), P2, "a curtain for whoever sleeps")
        d(f"CurtainR{i}", lambda i=i: hang.curtain(2.05, 1.12, "sail", .26, (.84, .56, .50) if i else (.40, .72, .72), i+3, figured=False, trim=(.92, .80, .58)), (-2.50, y, 1.40), -P2, "the curtain's other half")
        d(f"BlankL{i}", lambda i=i: hang.blanket(1.95, .82, "rose" if i else "sail", .6, .10, 1.05, i+9), (-3.0, y, .44), W, "a blanket")
        d(f"BlankM{i}", lambda i=i: hang.cushion(1.96, .84, .13, "sail", .85, seed=i), (-3.0, y, 1.53), P2, "a mattress stuffed with reed")
        d(f"BlankU{i}", lambda i=i: hang.blanket(1.90, .80, "rose" if i == 0 else "indigo", .66, .13, .95, i+13), (-3.0, y, 1.645), W, "a blanket on the upper berth")
        d(f"BlankP{i}", lambda i=i: hang.cushion(.36, .62, .12, "sail", .95, seed=i+4), (-3.0, y+.74, 1.65), P2, "a pillow")
    d("HangN2", lambda: hang.hanging(1.1, 1.5, "indigo", 1.3, 44), (-2.35, 4.66, 2.10), N, "blue cloth behind the ancestor")
    d("Statue", lambda: hang.statue(1.72, 2), (-2.6, 4.35, 0), 2.6, "somebody's ancestor")
    d("Mosaic", lambda: hang.mosaic(1.5, 2.3, 2), (.30, -1.35, 0), 0, "a piece of a villa's floor")
    d("HangN", lambda: hang.hanging(.85, 1.35, "rose", 1.1, 2), (3.10, 4.66, 2.02), N, "rose cloth of the coast")
    d("HangE", lambda: hang.hanging(.90, .98, "indigo", 1.6, 3), (3.46, -1.15, 2.02), E, "blue cloth of the coast")
    d("HangE2", lambda: hang.hanging(.75, .95, "rose", 1., 4), (3.46, 1.45, 2.02), E, "a cloth given for a debt")
    d.shelf("ShelfE", 1.5, 12, COAST, (3.46, .25, 1.62), E, "gourds and jugs", ['ewer', 'King of the Murkmire.esp:9849BE', 'King of the Murkmire.esp:A98EB8', 'bottle', 'beaker#3'], 'household')
    d.shelf("Mugs", 1.7, 15, COAST, (.30, 4.66, 1.86), N, "cups", ['beaker', 'beaker#2', 'beaker#3'], 'household')
    d("Coil", lambda: hang.coil(.26, 4), (2.2, -4.25, 0), 0, "a diver's line")

    r.rec["fires"].append(dict(id="bar-candles", kind="candle", at=[2.45, 2.62, 1.12], light=True, fixture="held: the candle on the counter", light_at=[2.45, 2.40, 1.35]))
    r.glow("stairhole", (-2.8, 3.0, -2.1), (.35, .85, .70), 3.0, .7, "green light up the stair")


def RoseHouse(r):
    h = steps.ROSE
    d = D(r, h)
    d("Bust", lambda: hang.bust(.72), (-1.86, -.02, 1.07), W*.55, "a small god of the old town, mortared in")
    d.shelf("ShelfW2", 1.05, 22, COAST, (-1.98, -1.86, 1.66), W, "vases with the weed still on", ["ewer", "beaker#3", "bottle#3", "ewer"], "for sale")
    d("HooksB", lambda: hang.line(2.2, ["shell", "gourd", "skull", "float", "feather", "joint"], 13, 14), (-.55, .02, 2.40), .05, "what hangs from her beams")

    def frets():          # painted in her plaster, not on it: the wall that is there says where the cracks run
        m = Mesh()
        P, U = r.site.made["InRose"].merged()["SrRose"][:2]
        for i in range(4):
            for a, b in free(h, i, 0, 1.18, 1.48, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 1.20, .27, cols=((.30, .62, .50), (.80, .42, .30)), ground=(1., .92, .56), mat="SrRose", wall=(P, U), piece=.15)
            for a, b in free(h, i, 1, 1.95, 2.2, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 2.6+1.98, .20, cols=((.72, .40, .36), (1., .94, .60)), mat="SrRose", wall=(P, U), piece=.4)
        return m
    d("Frets", frets, (0, 0, 0), 0, "a painted band of stepped frets")
    d("Hooks", lambda: hang.line(1.5, ["shell", "gourd", "skull", "joint"], 8, 4), (-.75, 1.45, 2.36), 0, "what is not for sale yet")

    d("Niche", lambda: hang.niche(empty=True), (-1.98, -.02, 0), W, "a niche off a villa's wall")
    d("Urn", lambda: sculpt.urn(base.Mesh(), h=.62, seed=1), (1.58, -.58, 0), 0, "a garden urn off a drowned terrace, its lip broken")

    def frames():
        m = Mesh()
        for k, (w, q) in enumerate(((.62, .80), (.50, .62), (.70, .52))):
            t = .16+.05*k
            A = [V(-w/2, -.10-.09*k, 0), V(w/2, -.10-.09*k, 0), V(w/2, -.10-.09*k+q*t, q), V(-w/2, -.10-.09*k+q*t, q)]
            for a, b in zip(A, A[1:]+A[:1]):
                e, c = unit(b-a), (np.array([1., .70, .34]), np.array([.80, .58, .36]), np.array([.92, .60, .30]))[k]
                o = unit(sum(A)/4-(a+b)/2)          # gilt, in three steps down to the picture
                for t_, w_, h_, f in ((.0, .050, .030, .72), (.034, .034, .052, 1.), (.062, .026, .024, .55)):
                    craft.member(m, a+o*t_+e*(t_-.024), b+o*t_-e*(t_-.024), w_, h_, WOOD, "beam1", arris=.006, up=unit(np.cross(e, o)), col=c*f)
            if k == 1:
                m.poly("SrRose", A, None, (.55, .62, .60))
        return m
    d("Frames", frames, (1.98, .02, 0), E, "picture frames without pictures")

    def roll():
        m = Mesh()
        for (x, y), l, rad, lean, k in (((0, -.13), 1.40, .105, (.05, .06), 0), ((.21, -.14), 1.12, .080, (-.03, .06), 1)):
            t = fittings.rolled(l, rad, seed=k, field=(.54, .17, .14) if k == 0 else (.22, .30, .36))
            f, u, v = craft.frame((0, 0, 0), (*lean, 1.))
            M = np.array([u, np.cross(f, u), f])
            for g, L in t.parts.items():
                for P, U, C, N_ in L:
                    m.tris(g, P @ M+V(x, y, .02), U, C, None if N_ is None else N_ @ M)
        return m
    d("Rolls", roll, (1.88, 2.42, 0), N, "carpets, rolled")
    d("Crate", lambda: fittings.packed(.62, .46, .32, 2), (-1.70, -.36, 0), -P2, "a crate with straw in it, and jars out of a villa")
    d("Trunk", lambda: base.many([lambda m: [m.add(fittings.trunk(.80, .50, .50, 4, col=np.array([.88, .70, .52]))), fittings.amphora(m, (-.24, .06, .50), Z, .40, .105, (.86, .60, .44), 11), fittings.amphora(m, (.10, .06, .50), Z, .29, .092, (.56, .74, .64), 10), [craft.rope(m, [V(x+q*math.cos(a), .06+q*math.sin(a), .514+z) for a in np.linspace(0, math.tau, 13)], .014, REED, sides=5, tail=False, col=(.95, .84, .62)) for x, q, z in ((-.24, .062, 0), (-.24, .066, .024), (.10, .056, 0))]]]), (-1.70, -1.31, 0), W, "a strapped chest she cannot open, and two jars that came with it")
    d("MatRug", lambda: fittings.carpet(1.35, 1.95, 3), (-.52, -.95, 0), .06, "the carpet a buyer stands on")

    def frame_():          # two posts and the beam they carry, kneed and plated: they hold the bed over the shop
        m = Mesh()
        for x in (-1, 1):
            craft.member(m, (x*1.875, 0, 0), (x*1.875, 0, 2.42), .15, .15, WOOD, "beam0", arris=.018, col=.80, seed=x+3)
            craft.member(m, (x*1.875, 0, .05), (x*1.875, 0, .0501+.06), .19, .19, WOOD, "beam1", arris=.012, col=.75)
            fittings.brace(m, (x*1.80, 0, 1.72), (x*1.30, 0, 2.30), (0, 1, 0), .11, curve=.10, col=.82)
            craft.hoop(m, (x*1.875, 0, 1.55), (0, 0, 1), .155, .155, .05, hang.IRON, "strap", col=fittings.RUST)
            fittings.web(m, (x*1.79, .03, 2.30), (-x, 0, 0), (0, 0, -1), .26, x)
        craft.member(m, (-1.95, 0, 2.38), (1.95, 0, 2.38), .15, .17, WOOD, "beam0", arris=.018, col=.80, seed=9)
        for x in (-.9, -.2, .55):          # forged hooks along it
            craft.rope(m, [V(x, -.02, 2.30), V(x, -.02, 2.20), V(x, -.05, 2.16), V(x, -.085, 2.18), V(x, -.09, 2.21)], .007, hang.IRON, "bar", sides=5, tail=False)
        for x in (-1, 1):
            m.solid((x*1.875, 0, 1.2), (.15, .15, 2.4))
        return m
    d("Frame", frame_, (0, -.80, 0), 0, "posts and knees under the bedroom")

    d("Seat", lambda: hang.locker(.93, .40, .44, 3, "blood", False, who=COAST), (.58, -.62, 0), W, "a seat for buyers")
    d.shelf("ShelfW", 1.15, 21, COAST, (1.98, -1.86, 1.72), E, "vases with the weed still on", ['ewer', 'beaker#3', 'bottle#3'], 'household')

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
    d("Scales", scales, (-1.38, .62, .95), .5, "scales for gold, screwed to the counter")

    d("HangB", lambda: hang.hanging(.8, 1.2, "rose", 1.1, 5), (-1.98, -1.35, 2.6+1.88), W, "a cloth over her stock")
    d("LineB", lambda: hang.line(1.4, ["shell", "feather"], 4, 8, False, .1), (.2, 2.62, 2.6+2.25), N, "shells")


def Vault(r):
    d = D(r)
    d.lay("arms", (1.62, 3.72, 0), 0., .8, .7, "for sale", ["Skyrim.esm:0135B8", "Skyrim.esm:01397E"], "blades off three ships")
    d("HoistB", lambda: hang.hoist(3.4, .75, 2), (0., -1.05, 2.42), 0, "the beam and hook that lift from the quay door")
    d("Hoist", lambda: hang.hoist(2.6, .9, 1), (-1.0, 1.0, 2.40), 0, "the hoist over the hatch")
    d("Chain", lambda: hang.hung_coil(.20, 3, .016, .8, 3), (2.03, -.62, 1.62), E, "a sling for the hoist")
    d("Coils", lambda: hang.hung_coil(.17, 5, .013, 1., 6), (2.03, -.95, 1.62), E, "a line")
    d("Tally", lambda: hang.tally(.72, .92, 1.22, 2), (2.05, -1.62, 0), E, "what has come up, in fives")
    d("BaleA", lambda: hang.bale(.85, .55, .46, 1), (-1.66, -3.55, 0), .08, "raw cloth")
    d("BaleB", lambda: hang.bale(.75, .52, .42, 2), (-1.68, -3.50, .47), -.10, "raw cloth")

    def catch():
        m = gear.table(1.9, .55, .60, ARCHON, "hatch")
        m.add(fittings.catch(1.0, .46, .15, 5, 35), (.22, 0, .625))
        m.add(hang.coil(.21, 5, .021, 3), (-.66, 0, .625))
        return m
    d("Catch", catch, (1.72, -2.10, 0), E, "this morning's shell under its net")
    d("NetHeap", lambda: fittings.netheap(1.25, .84, .20, 5, .082, 9, (.66, .60, .47), .0045), (1.40, -.60, 0), .9, "a wet net where it was dropped")
    d("CoilF", lambda: hang.coil(.30, 5, .024), (1.05, -3.35, 0), 0, "a cable")
    d.lamp("LampA", ARCHON, (-.28, -1.95, 2.93), .62)
    d.lamp("LampB", ARCHON, (.55, .84, 2.44), .20)

    def rail():          # an iron rail on hangers under the second rib
        m = Mesh()
        craft.rope(m, [V(x, 0, 2.44) for x in np.linspace(-1.72, 1.72, 9)], .017, hang.IRON, "bar", sides=7, tail=False, col=fittings.RUST)
        for x in (-1.0, 0, 1.0):
            z = 1.7+1.3*math.sqrt(max(0, 1-(x/2.1)**2))-.12
            craft.rope(m, [V(x, 0, 2.44), V(x, 0, z)], .012, hang.IRON, "bar", sides=6, tail=False, col=fittings.RUST)
            craft.turned(m, (x, 0, z-.02), Z, [(0, .02), (.004, .055), (.02, .055), (.022, .02)], hang.IRON, "plate", 10, fittings.RUST)
            craft.turned(m, (x-.022, 0, 2.44), (1, 0, 0), [(0, .017), (.002, .030), (.042, .030), (.044, .017)], hang.IRON, "worn", 8, .8)
        for x in (-1, 1):
            craft.turned(m, (x*1.71, 0, 2.44), (x, 0, 0), [(0, .02), (.004, .065), (.02, .065), (.022, .02)], hang.IRON, "plate", 10, fittings.RUST)
        return m
    d("Rail", rail, (0, .84, 0), 0, "a rail for lamps and slings")

    def lime():          # what is left of a wash that was to keep the damp out
        m = Mesh()
        import shapely
        for k, (a, b_) in enumerate((((-2.1, -4.1), (-2.1, 4.1)), ((2.1, 4.1), (2.1, -4.1)))):
            g = shapely.unary_union([mason.blob(x, z, w_, h_, 7*k+i, .3) for i, (x, z, w_, h_) in enumerate(((1.4, 1.15, .22, .16), (2.9, .62, .30, .10), (4.4, .30, .5, .10)))])
            mason.coat(m, a, b_, g, .0, .005, WHITE, (.62, .54, .44))
        return m
    d("Lime", lime, (0, 0, 0), 0, "lime wash, most of it fallen")

    r.glow("hatchlight", (-1.4, 2.1, -.45), (.34, .86, .86), 3.4, 1.9, "the harbour's light, up through the hatch")
    d("MossA", lambda: hang.roots(1.6, 12, .5, 7), (0, 1.5, -.42), 0, "weed under the floor")


def RoofHouse(r):
    d = D(r, harbour.ROOF_IN)
    d("Straw0", lambda: house.straw(harbour.ROOF_IN, 14., lambda p: True), (0, 0, 0), 0, "straws that have worked loose overhead")
    d.lay("stove-top", (1.80, -1.945, .745), E, .24, .24, "household", ["pot#2"], "her pot, always warm")
    d.shelf("ShelfE", 1.1, 33, ARCHON, (2.32, -.95, 1.70), E, "what she trades for", ["bottle#2", "ewer", "beaker#2", "shell"])
    d("ToolsS", lambda: hang.tools(.8, 7, ("awl", "saw", "mallet", "awl")), (.35, -2.32, 1.72), S, "for mending a boat")
    d("CoilS", lambda: hang.hung_coil(.18, 6, .014, .8, 17), (.30, -2.30, 1.18), S, "a sounding line")
    d("BagR", lambda: hang.netbag(.17, .5, .9, 12), (1.45, -.75, 2.35), 0, "a bag of floats")
    d("LineR", lambda: hang.line(1.2, ["herb", "fish", "onion", "herb"], 9, 26), (.3, -2.0, 2.45), 0, "fish and herbs from the harbour")
    d("Chart", lambda: lodge.chart(1.20, None, 1.66, 1), (2.34, 1.38, 0), E, "soundings of the harbour, corrected every year")
    def worn():          # where a pole has rubbed through the weave, and nobody has mended it
        m = Mesh()
        R = chance("worn")
        A = np.linspace(0, math.tau, 15)[:-1]
        E_ = [V(.105*math.cos(a)*(1+R.uniform(-.25, .2)), -.005, .070*math.sin(a)*(1+R.uniform(-.25, .2))) for a in A]
        m.poly("SrMud", E_, [(p[0], p[2]) for p in E_], .30)
        for k in range(22):          # the splints, snapped off at its edge and curled out of the wall
            s, z = R.choice((-1, 1)), R.uniform(-.08, .08)
            e = .105*math.sqrt(max(.05, 1-(z/.085)**2))
            L = R.uniform(.02, .075)
            P = [V(s*(e+.030), -.004, z), V(s*e, -.008, z+R.uniform(-.003, .003)), V(s*(e-L*.6), -.012-R.uniform(0, .012), z+R.uniform(-.008, .004)), V(s*(e-L), -.014-R.uniform(0, .026), z-R.uniform(0, .020))]
            craft.rope(m, P, R.uniform(.0030, .0048), REED, "bark", sides=4, tail=False, col=np.array([1.1, .86, .58])*R.uniform(.6, 1.15))
        for x in (-.05, .06):          # the stakes it was woven on, bare
            craft.rope(m, [V(x, -.007, -.085), V(x+.006, -.011, 0), V(x-.002, -.007, .085)], .0075, REED, "bark", sides=5, tail=False, col=.6)
        return m
    d("Worn", worn, (-1.02, 2.29, 2.02), N, "a hole worn in the weave")
    d("PegRail", lambda: lodge.hanks(.74, 3, 7, (.46, .62), 0., 3, 1.9), (2.32, 1.46, 1.15), E, "sounding lines, and the leads that take them down")
    d.shelf("ShelfN", .95, 31, ARCHON, (1.52, 2.32, 1.75), N, "her jars", ['ewer', 'King of the Murkmire.esp:9849C0', 'King of the Murkmire.esp:9849BD', 'beaker', 'bottle#2'], 'household')

    d("Pot", lambda: hang.pot("bowl", .105, 5, fill=hang.TAR), (2.22, .27, 1.0), 0, "a pot of earth set into the sill, planted")
    for i, x in enumerate((-.24, .01, .27)):
        d(f"PotN{i}", lambda i=i: hang.pot("bowl", (.078, .068, .080)[i], 6+i, fill=hang.TAR), (x, 2.33, 1.0), i*1.1, "a pot of earth on the sill over her bed, planted")
    for i, (x, y) in enumerate(((2.22, .27), (-.24, 2.33), (.01, 2.33), (.27, 2.33))):
        r.rec["plants"].append(dict(kind="leafy", id=f"sill-{i}", at=[x, y, 1.04], tall=(.40, .36, .30, .38)[i], turn=i*1.3, why="what grows on a pilot's sill"))
        r.rec["plants"].append(dict(kind="leafy", id=f"sill-b{i}", at=[x+.02, y-.01, 1.03], tall=(.28, .25, .34, .26)[i], turn=i*1.3+2.1, why="and more of it in the same pot"))
    d("StoveBrick", lodge.parted(lambda: lodge.range_(.85, .58, .70, 3.1, (0, -.15), 3), ("SrBrick", "SrClay"))[1], (1.86, -1.86, 0), -P2, "the brick it stands in")
    d("Boat", lambda: hang.sailboat(.50, 3), (2.22, -.12, 1.0), P2+.1, "the boat the hatchling is making")
    d("Wood", lambda: lodge.splitlogs(.46, .40, 3, 4), (2.02, -1.14, 0), E, "split wood for the stove")
    d("Kindling", lambda: lodge.kindling(.42, 26, 2), (1.34, -1.36, 0), .5, "kindling, dropped where it is wanted")
    d("Irons", lambda: hang.fireirons(.56, 0, 1.35, 1.5), (1.47, -1.56, .655), E, "her shovel and tongs")
    d("BlankR", lambda: lodge.blanket(2.46, 1.46, .72, .53, 21, posts=(.125, .13)), (.05, 1.533, .625), 0, "her blanket, striped as her mother wove it")
    d("MatR", lambda: gear.matfloor(2.5, 1.75, 22, ARCHON, "mat", 1.15), (.05, -.42, 0), .03, "a mat plaited in the harbour's pattern")
    d("Kettle", lambda: hang.kettle(.14), (1.815, -1.673, .742), 1.1, "a kettle on the hob")
    d("EggBowl", lambda: gear.bowl(.16, .11, None, 5), (-1.36, 1.02, 0), 0, "a bowl by the nest")
    d.lay("egg", (-1.36, 1.02, .085), 0., .22, .22, "household", ["bird egg"], "an egg that did not hatch")
    d("Nest", lambda: lodge.mossnest(.37, .24, 3), (-1.80, 1.62, 0), .9, "the hatchling's nest, with half of the egg in it")
    d("Shells", lambda: hang.line(.8, "shell", 7, 12, False, .10), (-1.60, 2.30, 1.55), N, "shells for the hatchling to look at")
    d("Dado", lambda: base.many([lambda m: [craft.member(m, V(*a, .055), V(*b, .055), .03, .11, DARK, "beam1", col=.7) for i in range(4) for a, b in free(harbour.ROOF, i, 0, 0, .1, .1)]]), (0, 0, 0), 0, "a skirting board")


def HullHouse(r):
    d = D(r)
    d("LineC", lambda: hang.line(1.5, ["onion", "fish", "gourd", "herb", "fish"], 11, 21), (.35, -.75, 2.70), .1, "supper for a month")
    d("CoilH", lambda: base.many([lambda m: [m.add(hang.hung_coil(.19-.02*k, 5, .016, .26, k), (-.42+.42*k, 0, 0)) for k in range(3)], lambda m: works.pole(m, (-.75, -.02, .06), (.75, -.02, .06), .024, DARK, sides=6, col=.7)]), (-.9, -1.72, 1.85), S, "lines on a bar, one for each job")
    d("CoilK", lambda: hang.coil(.26, 4, .026, 4), (-1.95, -.35, 0), 0, "hauling cable")
    d("BagA", lambda: hang.netbag(.21, .62, 1., 6), (.15, .95, 2.75), 0, "a bag of floats")
    d("BagB", lambda: hang.netbag(.17, .50, .7, 7), (.55, -.95, 2.65), 0, "a bag of floats")
    d.lay("splice", (-.25, .08, .76), 0, .7, .4, "tools", ["hammer", "King of the Murkmire.esp:03B71C", "leather strips", "chisel"], "what she is splicing with")
    d("Stove", lambda: fittings.hearth(1.28, .84, .80, .40, 2.66, (.0, -.42), 1, through=(0, -.66, -.75)), (-1.05, 1.72, 0), 0, "the ship's galley hearth, bricked in again")
    d.lay("stove-top", (-.62, 1.94, .83), 0, .36, .30, "household", ["beaker", "bowl"], "what they eat from, kept warm")
    d("Wash", lambda: hang.washing(1.5, 5, 2), (.62, 1.30, 2.10), .02, "washing over the stove's warmth")
    d("NetA", lambda: hang.netdrape(1.3, .8, .55, 5, 1), (1.35, .75, 2.60), .2, "a net full of nothing")
    d("Onions", lambda: hang.line(1.2, ["onion", "fish", "herb", "onion", "gourd"], 8, 3), (.95, -.55, 2.62), .1, "onions and fish, out of the rats' reach")
    d("Curtain", lambda: hang.curtain(1.0, 1.75, "sail", .45, 1.15, 5), (1.92, 1.32, 1.95), P2, "sailcloth between the berth and the bow")
    d("Curtain2", lambda: hang.curtain(1.0, 1.75, "sail", .40, .95, 6), (1.92, -1.30, 1.95), -P2, "the same")
    d("Blank", lambda: hang.blanket(1.9, .84, "sail", .66, .16, (1.1, .80, .50), 12), (.6, 1.72, .44), 0, "the hauler's blanket")
    d("MatA", lambda: gear.matfloor(1.6, .8, 11, SOUL), (.6, 1.0, 0), 0, "a mat")
    d("MatB", lambda: gear.matfloor(1.8, .75, 12, SOUL), (-.6, -.95, 0), .04, "a mat")
    d("CoilA", lambda: hang.coil(.33, 7, .027), (-1.66, -1.52, 0), 0, "hauling cable, by the chest")
    d("CoilT", lambda: hang.coil(.19, 5, .016, 7), (-.42, .02, .76), 0, "the line that is being spliced")
    d("CoilU", lambda: hang.coil(.24, 4, .022, 8), (-.62, -.02, 0), 0, "cable under the table")
    d("Hanks", lambda: base.many([lambda m, k=k: fittings.rope_hank(m, (.30*k, 0, 0), .10, .46-.05*k, 3, .013, 1.-.12*k, k) for k in range(2)]), (.55, -1.90, 1.62), S, "small stuff, made up")

    def lantern_window():          # the stern window
        m = Mesh()
        A = np.linspace(0, 2*math.pi, 17)
        P = [V(0, .30*math.cos(a), .30*math.sin(a)) for a in A]
        for f in (1, -1):
            m.poly("SrGlass", P[:-1][::f], [(.5+.2*math.cos(a), .30+.012*math.sin(a)) for a in A[:-1]][::f], (.36, .44, .56))
        craft.rope(m, [p*1.10 for p in P], .050, hang.IRON, "bar", sides=8, tail=False, col=fittings.BLACKED*.9)
        for y in (-.15, 0, .15):
            craft.member(m, (-.01, y, -.29), (-.01, y, .29), .026, .030, hang.IRON, "bar", arris=0, col=fittings.BLACKED*.6)
            craft.member(m, (-.01, -.29, y), (-.01, .29, y), .026, .030, hang.IRON, "bar", arris=0, col=fittings.BLACKED*.6)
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
    d("Boat", lambda: hang.line(.9, ["float", "float", "shell"], 5, 8), (-2.1, -1.35, 2.0), .15, "floats")


def BurntRoom(r):
    d = D(r, gallery.BURNT)
    d("Tools", lambda: hang.tools(1.0, 2, ("tongs", "mallet", "tongs", "awl", "adze")), (2.32, .72, 1.95), E, "the splitter's tools")
    d.lay("knives", (-2.12, -.10, 0), W, .8, .4, "for sale", ["Skyrim.esm:0139A6", "obsidian"], "a knife of black glass, and the stone it came from")
    d.lay("offerings", (-1.05, 1.18, 0), 0., .7, .3, "household", ["beaker", "teeth"], "a cup and a tooth for the mine")
    d.lay("chest-top", (-.32, -1.42, .425), math.pi, .6, .3, "household", ["bowl", "beaker#2", "obsidian"], "a bowl, a cup and a piece of black glass")
    d("Blanket", lambda: hang.blanket(1.95, .86, "blood", .62, .20, 2.0, 7), (1.15, -1.25, .50), math.pi, "a rust-red blanket")
    d.shelf("ShelfS", 1.05, 41, BURNER, (.62, -1.74, 1.50), S, "clay cups", ['beaker', 'King of the Murkmire.esp:A98EB6', 'King of the Murkmire.esp:9849B9', 'beaker#2', 'bottle#3'], 'household')

    def shrine():
        m = Mesh()
        craft.turned(m, (0, 0, 0), Z, [(0, .075), (.9, .068), (1.12, .055), (1.34, .003)], DARK, "beam0", sides=8, col=.55)
        for z in (.55, .85):
            craft.bind(m, (0, 0, z), Z, .072, 4, REED, .012, col=.6)
        for k in range(5):
            beasts.bone(m, [V(0, 0, .15+.12*k), V(.10*math.cos(k*2.), .10*math.sin(k*2.), .22+.12*k)], [.010, .003], BEAST, "horn", 4, col=(.5, .3, .2))
        return m
    d("Shrine", shrine, (-1.05, 1.50, 0), N, "a burnt stake, for the mine they came out of")

    def chain():
        m = Mesh()
        works.pole(m, (-2.2, 0, .10), (2.2, 0, .10), .085, burnt.BLACK, seed=4, sides=9, col=1., taper=.9)
        for a, b, s in ((-1.7, -.5, .34), (-.5, .75, .42), (.75, 1.8, .30)):
            craft.chain(m, [V(a+(b-a)*t, -.05, .02-4*s*t*(1-t)) for t in np.linspace(0, 1, 13)], hang.IRON, "bar", .085, .013, col=.8)
        for x in (-.5, .75):          # thrown over the beam where it changes hands, an end left hanging
            craft.rope(m, [V(x+.012*math.sin(3*a), .100*math.cos(a), .10+.100*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11)], .015, hang.IRON, "bar", sides=5, tail=False, col=.7)
            craft.chain(m, [V(x, -.09, .08), V(x+.01, -.10, -.32)], hang.IRON, "bar", .085, .013, col=.8)
        return m
    d.over("Chain", chain, 0, -.72, 2.30, 0, 3.6, "a rail and a chain out of the mine")

    def block():          # a round off a burnt tree: bark on it, its top cut to and fro, a flake left standing in it
        m = Mesh()
        g = np.random.default_rng(6)
        A = np.linspace(0, math.tau, 15)
        rr = .185*(1+g.uniform(-.05, .06, 15))
        rr[-1] = rr[0]
        G = np.array([[V(r_*k*math.cos(a), r_*k*math.sin(a), z) for a, r_ in zip(A, rr)] for z, k in ((0, 1.04), (.09, .98), (.168, 1.), (.182, .95))])
        m.grid(WOOD.mat, G, np.stack([G[..., 2]/WOOD.metres+.3, np.broadcast_to(np.asarray(WOOD.v("beam0", np.linspace(.02, .98, 15))), G.shape[:2])], -1), np.array([.45, .62, .75, 1.])[:, None, None]*np.array([1., .86, .70])*np.where(np.arange(15) % 2, 1., .7)[None, :, None], True)
        craft.turned(m, (0, 0, .180), Z, [(0, .178), (.002, .165)], WOOD, "end", sides=14, col=(1., .84, .64))
        for t, x in ((.3, -.03), (1.5, .04), (2.3, .0), (.9, .06)):          # the cuts
            u = V(math.cos(t), math.sin(t), 0)
            craft.member(m, V(x, x*.6, .1815)-u*.09, V(x, x*.6, .1815)+u*.09, .007, .004, DARK, "beam0", arris=0, col=.3)
        beasts.cutout(m, [V(-.05, .02, .17), V(.035, .0, .17), V(.05, .01, .25), V(.01, .03, .33), V(-.045, .03, .27)], [.2, .5, .8, .5, .3], BEAST, "black", (.7, .7, .85), .012)
        q = chance("chips")
        for k in range(26):
            p = V(q.uniform(-.55, .45), q.uniform(-.22, .22), .012 if abs(q.random()) else 0)
            a, s = q.uniform(0, 6.3), q.uniform(.012, .035)
            beasts.cutout(m, [p, p+V(s*math.cos(a), s*math.sin(a), .008), p+V(s*math.cos(a+1.3), s*math.sin(a+1.3), .014)], [.2, .4, .7], BEAST, "black", (.5, .5, .6), .002)
        return m
    d("Block", block, (1.95, 1.12, .84), .4, "the splitting block, and chips")
    d.lay("bench-end", (1.98, .36, .84), E, .42, .44, "for sale", ["obsidian", "blade", "charcoal"], "flakes sorted by size, and the blade they go on")
    d("Mat", lambda: gear.matfloor(1.6, .9, 14, BURNER), (.35, -.25, 0), .05, "a mat")
    d("Sticks", lambda: riverside.sticks(12, .95, .06, 3), (-.88, -1.63, 0), 0, "split props tied for the fire")
    d("Tub", lambda: riverside.tub(.25, .32, 5), (-2.02, -.42, 0), .4, "the quenching tub")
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
