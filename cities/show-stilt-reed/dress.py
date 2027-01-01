"""What hangs, leans and covers in each room: the layer that brings it to its study (docs/identities/stilt-reed/studies). rooms.py calls dress.ROOMS[id](r) before it writes."""
import math

import base  # noqa: F401
from base import *  # noqa: F403
import carved
import finery
import trove
import fittings
import galley
import handworn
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

    def hits(self, at, way):
        """How far it is from a spot to the first face of the room's own shell, straight along a way (None where there is none)."""
        if not hasattr(self, "shell"):
            k = "In"+self.r.id[3:] if self.r.id.startswith("Hut") else None
            self.shell = np.concatenate([q[0].reshape(-1, 3, 3) for q in self.r.site.made[k].merged().values()]) if k in self.r.site.made else None
        if self.shell is None:
            return None
        T, o, d = self.shell, np.asarray(at, float), weave.unit(way)
        a, e, f = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]
        h_ = np.cross(d, f)
        k = (e*h_).sum(1)
        k = np.where(np.abs(k) < 1e-12, np.nan, k)
        s_ = o-a
        u, q = (s_*h_).sum(1)/k, np.cross(s_, e)
        v, t = (q @ d)/k, (f*q).sum(1)/k
        t = t[(u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > 1e-3)]
        return float(t.min()) if len(t) else None

    def onwall(self, a, z, w=.3, high=.3, off=0.):
        """A spot with its back on the wall itself, wherever the hide or a post really is over a width and a height, `off` before it: (x, y, z), and the turn. a: the bearing in degrees."""
        t = math.radians(a)
        o, s_ = V(math.cos(t), math.sin(t), 0), V(-math.sin(t), math.cos(t), 0)
        D_ = [self.hits(s_*i*w/2+Z*(z+j*high/2), o) for i in (-1, -.5, 0, .5, 1) for j in (-1, 0, 1)]
        D_ = min(q for q in D_ if q)-off
        return (o[0]*D_, o[1]*D_, z), t-P2

    def pegged(self, key, make, a, z, w, back=.16, what=None):
        """A line on a wall, its pole laid on two pegs that go back into the wall."""
        at, t = self.onwall(a, z, w, .06, back)
        self(key, make, at, t, what)
        self(key+"Pegs", lambda: hang.pegs(w*.80, back), at, t, "its pegs")

    def over(self, key, make, x, y, z, yaw=0., w=.5, what=None):
        """A line or a net under the roof at z, with the two cords that hold it."""
        top = under(self.h, x, y)
        up = [self.hits((x+s_*math.cos(yaw)*w/2, y+s_*math.sin(yaw)*w/2, z), Z) for s_ in (-1, 1)]
        if all(up):
            top = z+max(up)-.07
        self(key, make, (x, y, z), yaw, what)
        if top-z > .12:
            self(key+"Cords", lambda: hang.cords(top-z+.10, w), (x, y, z), yaw, "its cords")

    def lamp(self, key, who, at, drop=.45, reach=None):
        """A lamp of the people's own on a rope, lit, its rope's top at `at`."""
        self(key, lambda: gear.lamp(who, "rope", drop=drop), at, 0, "a lamp")
        m = self.r.site.made[f"D{self.r.id}{key}"]
        for k, f in enumerate(m.fires):
            self.r.rec["fires"].append(dict(id=f"{key.lower()}-{k+1}", **{**f, "at": self.r.site.to(at, 0, f["at"])}))

    def light(self, key, make, at, yaw=0., what="a lamp", below=None):
        """A lamp of our own with its `fires` (finery.cage, hidelamp, armlamp). below: how far under its lowest fire the light leaves it, when its own foot would stand in the way."""
        self(key, make, at, yaw, what)
        m = self.r.site.made[f"D{self.r.id}{key}"]
        for k, f in enumerate(m.fires):
            row = dict(id=f"{key.lower()}-{k+1}", **{**f, "at": self.r.site.to(at, yaw, f["at"])})
            if below and f["light"]:
                row["light_at"] = [row["at"][0], row["at"][1], row["at"][2]-below]
            self.r.rec["fires"].append(row)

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
    d.shelf("ShelfNE", 1.25, 8, RIVER, (2.02, 3.82, 1.50), -math.pi/4, "baskets and bowls", ['basket', 'bowl', 'basket#2', 'beaker#2', 'bottle'], 'household')
    d("BlankN", lambda: lodge.blanket(1.95, .90, .60, .34, 31, ((.62, .44, .22), (.56, .38, .18), (.60, .42, .21)), 1., .24, rumple=2.4), (0, 4.22, .50), 0, "her blanket")
    d("BlankW", lambda: lodge.blanket(1.95, .90, .64, .34, 32, ((.20, .36, .34), (.17, .31, .31), (.34, .44, .38), (.19, .34, .33)), 1., .26, rumple=2.4), (2.38, 1.75, .50), E, "his and his wife's blanket")
    d("ThrowN", lambda: base.many([lambda m: drape.throw(m, drape.lying((0, 0, 0), 0, .98, (-1,), 3, .035), YARN, (1.25, 1.15), (.52, .38, .20), .62, "wool", 4, .038, [(.08, .14, (.22, .13, .08)), (.82, .9, (.22, .13, .08))], .02, .06, (18, 18))]), (-.30, 4.17, .55), 0, "a second blanket, thrown off in the night")
    d("ThrowW", lambda: base.many([lambda m: drape.throw(m, drape.lying((0, 0, 0), 0, .98, (-1,), 6, .035), YARN, (1.2, 1.1), (.20, .34, .32), -.55, "wool", 9, .038, [(.1, .16, (.55, .45, .28)), (.8, .86, (.55, .45, .28))], .02, .06, (18, 18))]), (2.33, 1.35, .55), E, "the one they fight over")
    d("MatDoor", lambda: lodge.canemat(1.7, 1.25, 1, .0125, (1., .90, .70)), (-.55, -3.55, 0), .06, "a mat by the door")
    # round the water hole: what wet feet bring up, caked and trodden, and plain reed mats laid in it to stand on
    N_, S_ = (-1.10, 1.02, 1.45, .78, P2+.06), (-1.18, -1.70, 1.45, .86, .16)
    for k, (x, y, w, l, a) in enumerate(((-.92, .70, 1.35, 2.5, .0), (-1.30, -1.42, 2.3, 1.75, .10), (-.55, -.45, 1.5, 1.7, .7), (-2.15, -1.25, 1.3, 1.35, 2.1))):          # two or three over each other, so that it has no outline
        d(f"Mire{k}", lambda w=w, l=l, k=k: base.many([lambda m: cover.mire(m, (0, 0, 0), w, l, MIRE, 0, k+2, .014, (.58, .54, .50), n=20, clods=.014)]), (x, y, .001+.0015*k), a, "mud trodden up from the pool")
    d("MatHole", lambda: lodge.canemat(N_[2], N_[3], 21, col=(.82, .80, .72)), (N_[0], N_[1], .024), N_[4], "a reed mat at the water hole")
    d("MatHoleS", lambda: lodge.canemat(S_[2], S_[3], 22, col=(1.5, 1.46, 1.3), lost=.02), (S_[0], S_[1], .024), S_[4], "another, half in the mud")
    d("MatHearth", lambda: lodge.canemat(1.35, .85, 2, .0125, (.80, .74, .62)), (-.12, .42, 0), -.04, "a mat by the fire")
    d("MatBed", lambda: lodge.canemat(1.6, .85, 5, .0125, (.80, .74, .62)), (.1, 3.28, 0), .03, "a mat by her bed")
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
    d.store("Store", (2.86, .10, 0), E, "what they sell, and what they keep", [("household", ["basket", "bucket", "basket#2"]), ("for sale", ["ripper eel scales", "argonia mullet", "lizard tooth", "swamp ray meat cooked", "argonia mullet#2", "ripper eel scales#2"]), ("household", ["basket#3", "pot", "basket#4", "bowl"]), ("household", ["ewer", "beaker", "bottle", "King of the Murkmire.esp:9849CB", "beaker#3", "bottle#2", "bowl#2"])], h=1.86, seed=3, amount="full")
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
    c_ = "skull" if high else "crow"
    for i, (a, k, z) in enumerate(((20, "teeth", 2.42), (160, "teeth", 2.42), (55, ["joint", "skull", c_, "skull", "joint"], 2.50), (125, ["skull", "joint", c_, "joint", "skull"], 2.50))):
        (x, y), t = d.ring(a, 1.55)
        d.over(f"Line{i}", lambda k=k, i=i: hang.line(1.1, k, 16 if k == "teeth" else 7, i, False, .16, None, 1.25), x, y, z, t, 1.1, "teeth and joints on a cord")
    for i, (a, k) in enumerate(((75, "feather"), (105, "feather"), (270, "feather")) if not high else ()):
        (x, y), t = d.ring(a, 1.0)
        d.over(f"Feather{i}", lambda i=i: hang.line(.34, "crow", 3, i+3, True), x, y, 2.75, t, .3, "hackwing feathers, one bunch for each storm")
    return d, R


def _paint(h):
    """White marks on the posts and the wall plate of a round hut: chevrons in twos, and strokes in threes, laid thin with a finger: they fail at their ends and the wood shows in them."""
    m = Mesh()
    p = np.asarray(h.plan, float)
    c = p.mean(0)
    q_ = chance("paint")

    def ink(P, w, off):
        n = len(P)
        e = np.sin(np.linspace(.25, 2.89, n))**.30
        W_ = w*e*np.array([q_.uniform(.80, 1.12) for _ in range(n)])
        t = np.array([[[q_.uniform(.58, 1.)]*3 for _ in (0, 1)] for _ in range(n)])*np.array([.66, .61, .51])
        weave.ink(m, P, W_, hang.STONE, "all", t, off)
    for i in range(len(p)):
        q, w = V(*p[i], 0), V(*c, 0)
        f = weave.unit(w-q)
        q = q+f*.03
        s_ = np.cross(Z, f)
        for z, up in ((1.16, 1), (1.235, 1), (1.31, 1), (.96, -1), (.885, -1), (.50, 0), (.43, 0), (.36, 0), (1.44, 0), (1.66, 0), (1.73, 0)):          # chevrons, and bands that go right round
            A_ = np.linspace(-1.5, 1.5, 15)
            P = [q+Z*(z+up*.085*(1-abs(a)/1.5)+.0015*math.sin(9*a+z*40))+(f*math.cos(a)+s_*math.sin(a))*.0950 for a in A_]
            T = np.array([[[q_.uniform(.80, 1.)]*3 for _ in (0, 1)] for _ in A_])*np.array([.74, .69, .58])
            G_ = np.array([[p+Z*k*.0145 for k in (-1, 1)] for p in P])+np.array([f*math.cos(a)+s_*math.sin(a) for a in A_])[:, None]*.0015
            m.grid(hang.STONE.mat, G_, np.array([[(.30+a*.03, float(hang.STONE.v("all", .4+.1*k))) for k in (0, 1)] for a in A_]), T, True, flip=bool(np.cross(G_[7, 1]-G_[7, 0], G_[8, 0]-G_[7, 0]) @ f < 0))
        for k in range(3):          # a row of finger ends between them
            a = (k-1)*.55
            u = f*math.cos(a)+s_*math.sin(a)
            o = q+Z*1.055+u*.0935
            t = np.cross(Z, u)
            ink([o-t*.011, o-t*.004, o+t*.004, o+t*.011], .022, u*.0014)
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
        at, t = d.onwall(a, z, w*.9, h_*.9)
        d(f"Mend{i}", lambda i=i, w=w, h_=h_: hang.patch(w, h_, col, "dark" if i % 2 else "tan", i), at, t, "a mend in the wall")


def HutLow(r):
    d, R = _hut(r, spike.LOW, False)
    at, t = d.onwall(170, 1.75, 0.7, 0.06, 0.01)
    d("Tools", lambda: hang.tools(.8, 1, ("awl", "mallet", "awl", "saw", "awl")), at, t, "what she cuts and stitches with")
    d.pegged("Bags", lambda: hang.line(.9, ["gourd", "joint", "pouch", "skull"], 6, 12), 8, 1.75, .9, .15, "gourds and bones over the bed")
    d.lay("rubber", (-.55, 1.95, 0), 0., .9, .4, "for sale", ["argonian-stilt-reed:raw-rubber"], "sheets of raw rubber", amount="full")
    d("Sap", lambda: gear.bowl(.235, .15, seed=1), (.68, -.42, 0), .5, "sap she is thickening by the fire, and its stick")
    for i, (a, c) in enumerate(((104, AMBER*.80), (115, hang.TAR*1.4), (126, AMBER*.45), (137, AMBER*.65))):
        at, t = d.onwall(a, 1.78, .40, .10, .01)
        d(f"Sheet{i}", lambda c=c, i=i: hang.sheet(c, 1.05+.14*(i % 3), .44, i), at, t, "a sheet of rubber as long as a person, pinned up to cure")
    d.lay("boots", (-1.42, 1.62, 0), 0., .8, .5, "for sale", ["boot", "boot#2", "boot#3"], "boots that she has dipped")
    d("Gloves", lambda: hang.line(1.05, "glove", 7, 4), (0, R-.13, 1.42), N, "the wooden hands she dips, on their pegs")
    at, t = d.onwall(58, 1.55, 0.3, 0.5, -0.012)
    d("Mask", lambda: hang.mask(.36, .56, "beast", "black", 1), at, t, "the face that keeps the storm out, cut in the post's own wood")
    at, t = d.onwall(198, 1.62, 0.24, 0.38, -0.012)
    d("Mask2", lambda: hang.mask(.28, .42, "plain", "black", 2), at, t, "her mother's face, cut in the post")
    d("Hide", lambda: gear.hiderug(1.30, .92, seed=5), (-.04, -.70, 0), .08, "a spotted hide for whoever has come to buy")
    at, t = d.onwall(48, 1.82, 0.02, 0.02, 0.03)
    d("CordsA", lambda: hang.knots(.52, 3, 3), at, t, "the storms of her life, a knot for each")
    at, t = d.onwall(69, 1.80, 0.02, 0.02, 0.03)
    d("CordsB", lambda: hang.knots(.44, 3, 4), at, t, "the storms of her mother's")
    d("Paint", lambda: _paint(spike.LOW), (0, 0, 0), 0, "her mother's marks, painted on the posts")

    d("PaintedPot", lambda: hang.paintedpot(.17, .39, 1), (.40, 1.98, 0), 0, "water from the hedge")
    d("Spark", lambda: hang.sparkjar(.12, .25, 1), (.66, 1.72, 0), 0, "splinters of a struck bone in a jar: they hold the charge for years")
    d("Bench", lambda: hang.benchwork(.62, .60, 3), (-1.45, .24, .705), P2, "hides rolled and tied, her awls and her scraps")
    d("Scatter", lambda: hang.scatter(.66, 1.15, 210, 4), (-1.42, .55, .706), 0, "scales, chips and parings, where they fell")
    d("Bench2", lambda: hang.benchwork(.60, .58, 8), (-1.45, .86, .705), P2-.1, "more of the same: scales to be sewn and bones to sew with")
    _mends(d, R-.075, ((32, .98, .34, .30), (148, 1.02, .30, .36), (328, 1.2, .36, .30)), (.60, .54, .48))
    r.glow("spark", (.66, 1.55, .42), (.45, .68, 1.), 1.7, .8, "struck bone in a jar")


def HutHigh(r):
    d, R = _hut(r, spike.HIGH, True)
    d.pegged("Bags4", lambda: hang.line(.8, ["roll", "pouch", "roll"], 3, 24, s=1.15), 42, 1.92, .8, .17, "bedding slung out of the way")
    d("Gaffs", lambda: hang.gaffs(5, 1.15, 1.9, 4), (0, R-.10, 0), N, "eel rakes and hooked poles, tied in the rail")
    d("SnailBowl", lambda: gear.bowl(.15, .11, None, 6), (-.66, 1.22, 0), 0, "a bowl")
    d.lay("snails", (-.66, 1.22, .06), 0., .22, .22, "kitchen", ["snail meat", "snail meat#2"], "snails for the watch", amount="full")
    d("BoxB", lambda: fittings.case(.52, .34, .27, 8, True, np.array([.62, .50, .42])), (1.46, -.08, 0), P2+.06, "a box under his bed")
    d("Drum", lambda: hang.drum(.23, .60, 2), (1.02, 1.66, 0), .3, "the drum that wakes the lower hut")
    d.lay("spears", (0., 1.98, 0), 0., 1.25, .42, "tools", ["King of the Murkmire.esp:1C1C5F", "King of the Murkmire.esp:1AD5D1"], "a guard's bone spear, and a pot")
    for i, (a, z, row) in enumerate(((62, 1.72, "scraped"), (63, .98, "scale"), (118, 1.66, "croc"))):
        at, t = d.onwall(a, z, .5, .5, -.022)
        d(f"Shield{i}", lambda row=row, i=i: hang.shield(.33-.03*i, row, True, i, col=((.62, .50, .42), (.66, .56, .48), (.58, .50, .44))[i]), at, t, "a face painted on hide, its hoop sewn to the wall")
    for i, (a, L) in enumerate(((3, .34), (177, .30))):          # a torn hide let down over the watch windows
        at, t = d.onwall(a, 1.72, .5, .04, .035)
        d(f"Flap{i}", lambda i=i, L=L: hang.sheet(np.array([.52, .44, .36]), L, .70, i+20), at, t, "a torn hide let down over the window")
    d("Game", lambda: hang.game(2), (-.88, -.18, 0), P2+.06, "a game of bone men, left in the middle")
    for i, a in enumerate((8, 172)):
        d.pegged(f"Bags{i}", lambda i=i: hang.line(1.0, ["pouch", "teeth", "pouch", "skull", "pouch"], 5, i+7, s=1.2), a, 1.78, 1.0, .17, "each guard's own things over his bed")
    over = lambda: bone.cloak(.62, .86, .34, seed=5, col=(1., 1., 1.), dye=(.150, .118, .088), fringe=.055, sag=.058)
    d("OverA", over, (1.75, .98, .475), E, "a cloth hung over the end of his bed")
    d("OverA", None, (-1.75, .98, .475), P2, "a cloth hung over the end of his bed")
    d("ThrownA", lambda: hang.thrown(.62, .92, .13, "sack", (.20, .19, .185), 4), (1.74, .84, .455), .2, "a cloth thrown over it")
    d("BlankB", lambda: hang.thrown(.74, .80, .10, "sack", (.20, .185, .18), 9), (-1.74, .84, .455), -.3, "a cloth thrown over his bed")
    d("BlankF", lambda: hang.fold(.50, .42, .115, "sack", (.19, .18, .18), 3, 6, .9), (-1.72, -.12, .425), -1.25, "a blanket folded")
    d("Skin", lambda: hang.pouch(.125, .40, 7, (.90, .74, .60)), (1.27, .02, .44), .4, "a water skin, slung from the bed")

    def stake():
        m = Mesh()
        craft.turned(m, (-.45, 0, .062), (1, 0, 0), [(0, .052), (.02, .058), (.62, .056), (.70, .052), (.86, .026), (.96, .003)], WOOD, "beam0", sides=9, col=np.array([1., .88, .70]))
        q = chance("shavings")
        for k in range(58):          # each curls as the blade left it
            a, r_, t = q.uniform(0, 6.3), q.uniform(.012, .026), q.uniform(3.6, 8.5)
            p, u, w = V(q.uniform(-.15, .80), q.uniform(-.28, .28), .003), V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)*q.uniform(.008, .017)
            n_ = 9
            P = np.array([[p+u*(r_*math.sin(b_)+.006*b_)+w*(.5*b_)+Z*(r_*(1-math.cos(b_)))+w*s_ for s_ in (-1, 1)] for b_ in np.linspace(0, t, n_)])
            for f in (False, True):
                m.grid(WOOD.mat, P, np.array([[(.05*i, float(WOOD.v("beam0", .3+.1*j))) for j in (0, 1)] for i in range(n_)]), np.array([1., .90, .70])*q.uniform(.75, 1.), True, flip=f)
        return m
    d("Stake", stake, (.55, 1.0, 0), -.6, "a stake he is carving, and the shavings")
    d("Mat", lambda: gear.matfloor(1.5, .85, 6, SPIKE, "cane", 1.15, (.60, .46, .31), .14), (.12, -1.02, 0), .05, "a mat at the door")
    d("MatG", lambda: gear.matfloor(1.25, .62, 8, SPIKE, "cane", 1.15, (.60, .48, .33), .13), (-.90, .10, 0), P2+.06, "a long mat by his bed")
    _mends(d, R-.075, ((32, .98, .34, .30), (148, 1.02, .30, .36), (150, .62, .30, .22), (28, .60, .26, .24), (328, 1.2, .36, .30)), (.66, .58, .48))
    d("Eggs", lambda: gear.bowl(.17, .12, None, 3), (-1.02, -.86, 0), 0, "a bowl for what they take from the nests")
    d.lay("nest-eggs", (-1.02, -.86, .095), 0., .26, .26, "kitchen", ["bird egg", "hackwing egg", "bird egg#2"], "eggs out of the hedge", amount="full")


def ClayCellar(r):
    d = D(r)
    for i, (x, y, z, t) in enumerate(((-1.90, -.92, .80, .1), (-1.88, -.90, .845, -.2), (-1.86, -.52, .80, .3))):
        d("RawRubber", lambda: hang.slabs(.34, .26, 1, 1), (x, y, z), P2+t, "a sheet of raw rubber", item="argonian-stilt-reed:raw-rubber")
    for i, (a, q) in enumerate(((.5, 1.7), (2.5, 1.6), (1.5, 1.9))):
        x, y = q*math.cos(a), q*math.sin(a)
        d(f"Foot{i}", lambda i=i: bone.footing(.40, 7, i), (x, y, .0), i, "earth heaped about the post, and the roots in it")
    for i, (x, y, n, w, long) in enumerate(((-.7, .35, 9, .45, .52), (.95, -.35, 8, .50, .54), (.1, 1.25, 5, .30, .34))):
        d(f"Roots{i}", lambda x=x, y=y, n=n, w=w, long=long, i=i: bone.rootfall((x, y), n, w, long, i+3), (x, y, bone.claydome(x, y)), 0, "roots through the roof")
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
        craft.turned(m, (0, 0, .16), (1, .2, .1), [(.24, .175), (.12, .185), (.02, .10), (.016, .004)], hang.GOODS, "ware0", sides=26, col=.45, cap=False)
        craft.turned(m, (0, 0, .16), (-1, -.2, -.1), [(-.02, .118), (.006, .112), (.010, .09), (.004, .004)], hang.GOODS, "ware0", sides=26, col=.72, cap=False)
        R = chance("sherds")
        for k in range(7):          # its sherds: pieces of the same round wall, thick, lying on their backs or their faces
            a, q, t, up = R.uniform(-.9, 1.1), R.uniform(.28, .52), R.uniform(0, 6.3), R.choice((-1, 1))
            r, w = R.uniform(.15, .19), R.uniform(.05, .11)/.17
            c, e = V(q*math.cos(a), q*math.sin(a), 0), R.uniform(.035, .075)
            ring = [(w*math.cos(b)*R.uniform(.72, 1.1), e*math.sin(b)*R.uniform(.72, 1.1)) for b in np.linspace(0, math.tau, 7)[:-1]]
            at = lambda s, l, d: c+V(*((spin(t) @ V((r+d)*math.sin(s), l, 0))[:2]), .008+(r*(1-math.cos(s)) if up > 0 else (r*(1-math.cos(w))-r*(1-math.cos(s))))+d*.9)
            for side, d in ((1, .009), (-1, 0.)):
                T = [(at(*ring[i], d), at(*ring[(i+1) % 6], d), at(0, 0, d)) for i in range(6)]
                T = [x if (np.cross(x[1]-x[0], x[2]-x[0])[2] > 0) == (side > 0) else (x[1], x[0], x[2]) for x in T]
                m.tris("SrClay", T, [[(p[0]/2, p[1]/2) for p in x] for x in T], np.array([1., .66, .50])*(.85 if side > 0 else .5))
            for i in range(6):
                x = [at(*ring[i], 0.), at(*ring[(i+1) % 6], 0.), at(*ring[(i+1) % 6], .009), at(*ring[i], .009)]
                o = (x[0]+x[1])/2-c
                x = x if np.cross(x[1]-x[0], x[2]-x[0]) @ o > 0 else x[::-1]
                m.quad("SrClay", *x, None, np.array([1., .58, .42]))
        return m
    d("Broken", broken, (1.15, -.30, 0), .7, "a jar that nobody swept up")


def SkullRoom(r):
    d = D(r)
    d.lay("taken", (.66, -.52, 0), -1.5, .7, .5, "stores", ["chitin plate", "Skyrim.esm:0135B8", "Skyrim.esm:013982", "Skyrim.esm:01397E"], "what the beaten carried, in a heap, waiting to be shared out")
    d.lay("supper-back", (-.62, -1.60, .748), math.pi, 1.06, .39, "household", ["wedl cyrodilic brandy", "Skyrim.esm:098620", "Skyrim.esm:03199A", "bread", "beaker"], "her drink and what she eats from, pushed back against the wall", amount="some")
    d.lay("supper", (-.64, -1.25, .748), math.pi, 1.20, .31, "household", ["crocodile meat cooked", "beaker", "iron dagger", "bread", "beaker#4", "coin", "trogfish meat cooked", "oyster meat", "coin"], "her supper, among coins and a dagger with another man's mark", amount="some")
    d("Blanket", lambda: bone.cloak(1.05, .90, .30, seed=3, sag=.055), (-.86, 1.62, .485), 0, "a Legion cloak for a blanket")
    d("MatA", lambda: bone.rushmat(1.6, .85, 7), (-.95, .72, 0), .05, "a mat by the bed")
    d("MatB", lambda: bone.rushmat(1.35, .8, 8), (-1.78, -.52, 0), 1.45, "a mat by the way in")
    d("TrophyMask", lambda: base.many([lambda m: [m.add(hang.mask(.20, .29, "stone", "black", 5), tint=np.array([.26, .58, .36])), m.add(hang.cords(.26, 0), (0, -.02, .14))]]), (.90, -.50, 1.14), E, "a face of green stone, taken from somebody's wall")
    for y, z in ((.61, 1.63), (-.70, 1.67)):
        d("TrophyHelm", lambda: base.many([lambda m: hang.helmet(m, (0, 0, 0), .098, .55)]), (.915, y, z), E, "a beaten soldier's helmet, riveted to its cord")
    d("MatC", lambda: bone.rushmat(1.35, .84, 10), (-.62, -.72, 0), .10, "a mat under the table and the seat")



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
    d("StatueS", lambda: carved.roped(1.86, (.84, .88, .76)), (3.00, -4.16, 0), -.7, "somebody's ancestor")
    def roperail(X=(-1.05, 0, 1.05)):
        m = Mesh()
        for k, x in enumerate(X):
            works.pole(m, (x, 0, 0), (x, 0, 1.0), .045, WOOD, sides=9, seed=k)
        for z, drop in ((.90, .27), (.50, .20)):
            for a, b in zip(X, X[1:]):
                craft.rope(m, craft.sag(V(a, -.01, z), V(b, -.01, z), drop, 13), .027, REED, sides=8, tail=False, col=(1., .86, .62))
            for x in X:
                weave.lash(m, (x, 0, z), Z, .056, 3, .017, 0, per=10, sides=5, col=(1., .86, .62))
        return m
    d("RopeRail", roperail, (-1.62, 2.66, 0), P2, "a rope rail at the stair")
    d("RopeEnd", lambda: roperail((-.42, .42)), (-1.72, .28, 0), 0, "the rail's end, before the stair's head")
    d.over("Herb3", lambda: hang.line(1.6, ["herb", "fish", "onion", "poppy", "fish", "rush"], 13, 27), .9, -.5, 2.85, .4, 1.4, "herbs and fish")
    d.over("BagA", lambda: hang.netbag(.20, .55, 1., 4), -.9, -.9, 2.9, 0, .1, "floats in a bag")
    d.over("BagB", lambda: hang.netbag(.17, .50, .8, 5), 2.2, -.6, 2.8, 0, .1, "floats in a bag")

    def band(i):
        m = Mesh()
        for a, b in free(h, i, 0, 2.02, 2.32):
            _shells(m, a, b, 2.22, i)
        return m
    for i in range(4):
        d(f"Band{i}", lambda i=i: band(i), (0, 0, 0), 0, "a band of shells along a wall of the hall")
    d.over("NetA", lambda: trove.floats(2.6, 1.7, .60, 1), 1.4, -2.05, 3.35, .15, 2.4, "a net with its glass floats")
    d.over("NetB", lambda: trove.floats(2.0, 1.4, .60, 2, ((.45, .40, .11),)), -1.75, 1.0, 3.25, 1.2, 1.8, "a net with its glass floats")
    for i, (x, y, z, n) in enumerate(((-1.05, -1.75, 2.95, 1), (1.55, -2.35, 2.95, 1), (-1.25, .55, 2.95, 1), (1.35, .55, 2.9, 2))):
        d.over(f"Globe{i}", lambda i=i, n=n: hang.globes(n, .155 if i < 2 else .13, .28, i), x, y, z, .4*i, .1 if n == 1 else .5, "a net-maker's float")
    d.over("Herb4", lambda: hang.line(1.5, ["rush", "herb", "garlic", "poppy"], 8, 31), 2.45, -1.3, 2.75, P2, 1.3, "herbs drying over the food")
    d.over("Fish", lambda: hang.line(1.4, ["herb", "onion", "rush", "poppy"], 8, 6), -1.35, -1.55, 3.0, P2, 1.2, "herbs, floats and onions")
    d.over("Herbs", lambda: hang.line(1.5, ["poppy", "herb", "rush", "garlic", "herb"], 9, 7), 1.9, .9, 2.9, 0, 1.3, "herbs over the counter")
    d.over("Fish2", lambda: hang.line(1.6, ["fish", "poppy", "fish", "rush", "herb"], 11, 16), .3, -.75, 2.95, .1, 1.4, "fish over the long table")
    d.over("Herb2", lambda: hang.line(1.4, ["rush", "onion", "herb"], 8, 17), -.6, 2.2, 2.9, .3, 1.2, "herbs and onions")
    d("Pot", lambda: hang.cauldron(.27, .30), (.2, .7, 1.14), .4, "the stew")
    for i, y in enumerate((-.95, -3.25)):
        d(f"CurtainL{i}", lambda i=i: finery.curtain(2.05, 1.12, "teal" if i else "coral", .36, i), (-2.50, y, 1.40), P2, "a curtain for whoever sleeps")
        d(f"CurtainR{i}", lambda i=i: finery.curtain(2.05, 1.12, "coral" if i else "teal", (.33, .22)[i], i+3, rod=False, face=1), (-2.50, y, 1.40), -P2, "the curtain's other half")
        d(f"BlankT{i}", lambda i=i: trove.mattress(2.0, .90, .185, i), (-3.0, y, .282), P2, "a mattress of ticking, slept flat")
        d(f"BlankL{i}", lambda i=i: trove.throw(.98, .84, (.17, .12)[i], i+1, "rose" if i else "indigo", .95), (-3.0, y-.34, .462), P2, "a blanket, kicked down")
        d(f"BlankQ{i}", lambda i=i: hang.cushion(.44, .70, .17, "all", .95, trove.TICK, seed=i+8, full=.34), (-3.0, y+.70, .455), P2, "a pillow in the lower berth")
        d(f"BlankM{i}", lambda i=i: trove.mattress(1.96, .86, .125, i+5), (-3.0, y, 1.53), P2, "a mattress stuffed with reed")
        d(f"BlankU{i}", lambda i=i: trove.throw(1.05, .82, .14, i+3, "rose" if i == 0 else "indigo", .95), (-3.0, y-.26, 1.648), P2, "a blanket on the upper berth")
        d(f"BlankP{i}", lambda i=i: hang.cushion(.42, .68, .15, "all", .95, trove.TICK, seed=i+4, full=.30), (-3.0, y+.70, 1.645), P2, "a pillow")
    d("WellSide", lambda: trove.lining(1.16, 4.06, .74, .33), (-2.8, 2.25, -.05), 0, "boards round the stair hole, and how high the flood came")

    def smoke(P):          # thirty years of stew: black at the hood's mouth, in tongues up its faces, brown to the roof
        q = np.clip((P[:, 2]-1.85)/1.7, 0, 1)
        t = np.sin(P[:, 0]*6.1+P[:, 1]*5.3)*.5+np.sin(P[:, 0]*13+P[:, 2]*3.1+P[:, 1]*9)*.3
        k = np.clip(.20+.52*q**.7+.13*t*(1-q*.5), .10, .80)[:, None]
        return k*np.array([.60, .47, .41])
    mason.stain(r.site.made["HearthHall"], hang.CLAY, smoke, step=.46, where=lambda P: P[:, 2] > 1.7)
    for k in range(4):
        d("Carving", lambda: carved.front(Mesh(), (0, 0, 0), 0., .735, .84, (.86, .80, .68)), (.375+.75*k, 2.7-.35-.055, .03), 0, "a carved stone off a villa's court, set into the counter's front")
    def chains():          # what carries the hood, and the two nets
        m = Mesh()
        for x, y, z0, z1 in ((-.62, .02, 2.16, 4.3), (1.02, .02, 2.16, 4.3), (-.62, 1.38, 2.16, 4.3), (1.02, 1.38, 2.16, 4.3)):
            craft.chain(m, [V(x, y, z0), V(x, y, z1)], hang.IRON, "bar", link=.095, bar=.013, col=.8)
            craft.turned(m, (x, y, z0-.05), Z, [(0, .020), (.006, .030), (.050, .030), (.056, .016)], hang.IRON, "plate", 8, .8)
        return m
    d("HoodChains", chains, (0, 0, 0), 0, "chains that carry the hood")
    for i, (x, y) in enumerate(((-2.44, -2.10), (3.28, -2.02))):
        d("CarvedPost", lambda: finery.bandpost(2.84, .115, .0, 4), (x, y, 0), 0, f"a carved post of the hall {i}")
    for i, (x, y, z) in enumerate(((-2.0, -2.35, 3.05), (.55, -1.05, 3.55), (.9, 1.95, 3.1))):
        d.light(f"Hide{i}", lambda: trove.hidelamp(.46, .175, .42), (x, y, z), .2*i, "a lantern of hide in the hall", below=.95)
        up = under(h, x, y)-z+.06
        d(f"HideCord{i}", lambda up=up: base.many([lambda m: craft.rope(m, [V(0, 0, -.045), V(.006, 0, up/2), V(0, 0, up)], .012, REED, "bark", sides=6, tail=False, col=.8)]), (x, y, z), 0, "the cord it hangs by")
    d.lay("under-trestle", (2.35, -2.75, .03), 0., .8, .6, "household", ["basket"], "a basket of the cook's under the trestle")
    d("HangN2", lambda: hang.hanging(1.1, 1.5, "indigo", 1.3, 44), (-2.35, 4.66, 2.10), N, "blue cloth behind the ancestor")
    d("StatueS", None, (-2.55, 4.22, 0), .35, "somebody's ancestor")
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
    d("Bust", lambda: carved.bust(base.Mesh(), tall=.80, col=(.96, .92, .84)), (-1.80, -.28, 1.052), W*.62, "a small god of the old town, mortared in")
    d.shelf("ShelfW2", 1.05, 22, COAST, (-1.98, -1.86, 1.66), W, "vases with the weed still on", ["ewer", "beaker#3", "bottle#3", "ewer"], "for sale")
    d("Rack", lambda: trove.case(1.30, .42, 1.84, 5, 6), (-.60, 2.60, 0), N, "a dealer's bookcase: what the water gave back, for sale")
    JUG, FLASK, JAR, SLIM, SQUAT = "bottle", "potent shein", "King of the Murkmire.esp:9849BD", "mead", "sujamma poisoned"          # five shapes; none taller than a shelf is high
    SHELVES = (((JUG, "beaker", "dye#2", "ink"), ("book", "dye", "candle"), ("shell", "beaker#2", SLIM, "dye")),
               (("book", "ink", "beaker"), (FLASK, SLIM+"#2", "beaker", "mortar", "dye"), ("doll turtle", "dye#2", "beaker")),
               ((SQUAT, SLIM, "dye#2", "beaker", "gem garnet"), ("amber bee", "candle", "dye", "beaker"), ("book", "beaker", "ink")),
               (("shell", "beaker", "dye#2"), (JUG, "ink", "mortar", "beaker", SLIM), (FLASK, "amber spriggan doll", "dye", "beaker")),
               (("ewer", "beaker#2", "dye"), ("ewer", "bottle#3", "mortar"), ("crock#2",)))          # each shelf in three reaches, so that none stands bare behind one big jar
    for i, (z, row) in enumerate(zip(trove.levels(1.84, 5), SHELVES)):
        for k, items in enumerate(row):
            d.lay(f"on-rack-{i+1}{'abc'[k]}", (-.60+(k-1)*.41, 2.60-.205, z), N, .44, .42, "for sale", list(items), "what the water gave back, for sale", "full")
    d("HooksB", lambda: hang.line(2.2, ["gourd", "skull", "float", "feather", "joint"], 9, 14), (-.55, .02, 2.40), .05, "what hangs from her beams")

    for q in r.site.made["InRose"].parts["SrRose"]:          # a dry room keeps its rose: the street's has bleached
        q[2][...] = np.asarray(q[2])*(1., .83, .73)
    for q in r.site.made["InRose"].parts["SrWood"]:          # the bed's floor from below: limed once, so that each board and joint of it reads
        P = np.asarray(q[0]).reshape(-1, 3, 3)
        up = (np.abs(P[..., 2]-2.55) < .03).all(1)
        if up.any():
            C = np.broadcast_to(np.asarray(q[2], float), P.shape).copy() if np.ndim(q[2]) else np.full(P.shape, float(q[2]))
            C[up] *= np.array([2.5, 2.4, 2.2])
            q[2][...] = np.clip(C, 0, 1.2).reshape(np.shape(q[2]))

    def trod(P):          # each tread pale where it is trodden, its nose rubbed to a bright edge; what stands up is dark
        n = max(3, round(2.6/.24))
        k = np.round(P[:, 2]/(2.6/n))
        top = np.abs(P[:, 2]-k*2.6/n-.009) < .022
        nose = np.abs(P[:, 0]-(2.06*(k-.5)/n+.04)+.10) < .035
        t = (.66+.55*np.exp(-(P[:, 1]/.24)**2)+.05*np.sin(P[:, 1]*23+k*2))*(1+.22*nose)
        return np.where(top, t, .40)[:, None]*np.array([1., .95, .86])
    mason.stain(r.site.made["StairRose"], "SrWood", trod, step=.27)

    def head():          # the stair's newel, squared and turned, and the turned drops under the hatch; the joist's end dressed round
        from lite import joinery
        m = Mesh()
        W_ = WOOD
        for y, z0, z1 in ((-.19, 0, 1.06), (1.985, 2.34, 3.55)):
            x = .865
            joinery.beam(m, V(x, y, z0), V(x, y, z1), .078, .078, W_, "beam0", up=(1, 0, 0), col=1.05, seed=int(z1*7), hewn=.7)
            for z in (z0+.16, z1-.14):
                craft.turned(m, V(x, y, z), Z, [(0, .050), (.008, .058), (.022, .058), (.030, .050)], W_, "beam1", 12, .95)
            joinery.finial(m, V(x, y, z1), Z, W_, "bud", .052, .17, col=1.1)
            finery.rifts(m, V(x, y, z0+.2), V(x, y, z1-.2), (0, -1, 0), .07, 3, 4, W_, off=.041)
            if z0:
                joinery.finial(m, V(x, y, z0), -Z, W_, "bud", .050, .16, col=1.1)
            else:
                m.solid((x, y, .55), (.09, .09, 1.1))
        craft.turned(m, V(1.70, -.10, 2.47), (0, 1, 0), [(0, .084), (.022, .084), (.045, .070), (.058, .044), (.062, .002)], W_, "end", 16, .9)
        finery.web(m, (.84, -.70, 2.545), (-1, 0, 0), (0, 0, -1), .34, 3, 1.5)
        finery.web(m, (-2.02, 2.50, 2.54), (1, 0, 0), (0, 0, -1), .50, 4, 1.5)
        finery.web(m, (-.58, -.70, 2.54), (-1, 0, 0), (0, 0, -1), .30, 5, 1.4)
        return m
    d("Head", head, (0, 0, 0), 0, "the stair's newel and what the spiders have")
    KEY = ((0, 1, .17, .28, 0), (.0, .13, .17, .83, 0), (0, .83, .72, .83, 0), (.70, .83, .38, .83, 0), (.30, .83, .38, .49, 0), (.30, .43, .38, .60, 0))          # the running key: one line that never lifts from the wall

    def frets():          # painted in her plaster, not on it: the wall that is there says where the cracks run
        m = Mesh()
        P, U = r.site.made["InRose"].merged()["SrRose"][:2]
        for i in range(4):
            for a, b in free(h, i, 0, 1.18, 1.48, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 1.20, .27, cols=((.17, .42, .27), (.72, .30, .20)), ground=(1., .86, .40), mat="SrRose", wall=(P, U), piece=.15, key=KEY, gaps=.10)
            for a, b in free(h, i, 1, 1.95, 2.2, .16):
                off = V(*(unit(np.array([-(b-a)[1], (b-a)[0]]))*.075), 0)
                hang.frieze(m, V(*a, 0)+off, V(*b, 0)+off, 2.6+1.98, .20, cols=((.72, .40, .36), (1., .94, .60)), mat="SrRose", wall=(P, U), piece=.4)
        for L in m.parts.values():          # two hundred years of sleeves: the paint is thin in clouds, and more so low down
            for q in L:
                P_ = np.asarray(q[0], float).reshape(-1, 3)
                k = np.clip(.80+.26*np.sin(P_[:, 0]*5.3+P_[:, 1]*4.1+2*np.sin(P_[:, 2]*9))+.16*np.sin(P_[:, 0]*17-P_[:, 1]*13+P_[:, 2]*31), .42, 1.15)[:, None]
                q[2][...] = np.clip(np.asarray(q[2], float).reshape(-1, 3)*k+(1-k).clip(0, .5)*np.array([.20, .13, .09]), 0, 1).reshape(np.shape(q[2]))
        return m
    d("Frets", frets, (0, 0, 0), 0, "a painted band of stepped frets")
    d("Hooks", lambda: finery.corded(1.5, ["gourd", "skull", "joint"], 6, 3), (-.75, 1.45, 2.36), 0, "what is not for sale yet")

    d("StringsB", lambda: finery.strings(1.1, 4, 3), (-.22, -.80, 2.285), 0, "shells on their strings, from the beam over the shop")
    d("Niche", lambda: mason.aedicule(.60, 1.12, 1.05, .27, 0, .12), (-1.98, -.28, 0), W, "a niche off a villa's wall")
    d("Torso", lambda: carved.figure(base.Mesh(), tall=.80, col=(.86, .82, .70)), (2.15, -.55, 0), -.05, "a small god that lost its head")
    d("CarpetE", lambda: finery.leant(1.06, .105), (1.72, -1.06, 0), E, "a carpet, rolled, by the post")

    def frames():
        m = Mesh()
        for k, (w, q) in enumerate(((.56, .88), (.48, .70), (.36, .50))):
            f, t = finery.gilt(w, q, ((.58, .50, .46), (.68, .57, .50), (.50, .42, .38))[k], k), (.05, .15, .25)[k]
            M = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
            for g, L in f.parts.items():
                for P, U, C, N_ in L:
                    m.tris(g, np.asarray(P) @ M+V((-.02, -.10, .05)[k], (-.05, -.15, -.25)[k], .012), U, C, None if N_ is None else np.asarray(N_) @ M)
        return m
    d("Frames", frames, (1.98, -.44, 0), E, "picture frames without pictures")

    d("CarpetsN", lambda: base.many([lambda m: [m.add(finery.leant(*q), V(x, y, 0)) for q, x, y in (((1.40, .10, .09, 5), 0, 0), ((1.12, .08, .07, 6), -.22, -.02))]]), (1.80, 2.58, 0), N, "carpets, rolled")
    d("Crate", lambda: finery.crate(.62, .46, .32, 2, jars=0), (-1.70, -.36, 0), -P2, "a crate with straw in it")
    d("Trunk", lambda: fittings.trunk(.80, .50, .50, 4, col=np.array([.88, .70, .52])), (-1.70, -1.31, 0), W, "a strapped chest she cannot open")
    d.lay("trunk-top", (-1.70, -1.31, .505), W, .74, .40, "for sale", ["_ResourcePack.esl:000118", "Skyrim.esm:0C5348"], "two jars that came with the chest")
    d.lay("crate-top", (-1.70, -.36, .262), -P2, .44, .40, "for sale", ["Skyrim.esm:0C5348"], "jars out of a villa, in their straw")
    d("MatRug", lambda: finery.carpet(1.35, 1.95, 3), (-.52, -.95, 0), .06, "the carpet a buyer stands on")

    def frame_():          # two posts and the beam they carry, kneed and plated: they hold the bed over the shop
        m = Mesh()
        for x in (-1, 1):
            craft.member(m, (x*1.875, 0, 0), (x*1.875, 0, 2.42), .15, .15, WOOD, "beam0", arris=.018, col=.80, seed=x+3)
            craft.member(m, (x*1.875, 0, .05), (x*1.875, 0, .0501+.06), .19, .19, WOOD, "beam1", arris=.012, col=.75)
            fittings.brace(m, (x*1.80, 0, 1.72), (x*1.30, 0, 2.30), (0, 1, 0), .11, curve=.10, col=.82, forged=True)
            craft.rope(m, [V(x*1.875+.088*a_, .088*b_, 1.50+.028*(k+j/4)) for k in range(4) for j, (a_, b_) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))], .014, REED, sides=6, col=(.80, .68, .48))          # a lashing where the lamp's line is tied off
            finery.web(m, (x*1.79, -.085, 2.29), (-x, 0, 0), (0, 0, -1), .46, x, 1.5)
            for o_, k in (((0, -1, 0), 5), ((-x, 0, 0), 4)):
                finery.rifts(m, V(x*1.875, 0, .15), V(x*1.875, 0, 2.3), o_, .14, k, x+k, WOOD, (.35, 1.1), (.004, .009), .0765)
        craft.member(m, (-1.95, 0, 2.38), (1.95, 0, 2.38), .15, .17, WOOD, "beam0", arris=.018, col=.80, seed=9)
        finery.rifts(m, V(-1.8, 0, 2.38), V(1.8, 0, 2.38), (0, -1, 0), .15, 7, 3, WOOD, (.5, 1.4), (.004, .009), .0765)
        for x in (-.9, -.2, .55):          # forged hooks along it
            finery.hook(m, (x, .045, 2.292), .12, .007, 1.3)
        for x in (-1, 1):
            m.solid((x*1.875, 0, 1.2), (.15, .15, 2.4))
        return m
    d("Frame", frame_, (0, -.80, 0), 0, "posts and knees under the bedroom")

    d("HangS", lambda: hang.hanging(.62, 1.05, "indigo", 1.1, 15), (.52, 2.62, 1.98), N, "a cloth from the coast, for sale")
    d("Seat", lambda: finery.bench(1.15, .40, .46, 3), (.58, -.62, 0), W, "a seat for buyers")
    d.shelf("ShelfW", 1.15, 21, COAST, (1.98, -1.86, 1.72), E, "vases with the weed still on", ['ewer', 'beaker#3', 'bottle#3'], 'household')

    d("Scales", lambda: finery.scales(high=.58, wide=.46, stout=1.45, laden=True), (-1.36, .60, .95), .45, "scales for gold, screwed to the counter")

    d("Tray", lambda: trove.tray(.38, .27, 2), (-.86, .72, .95), .06, "a sorting tray")
    d.lay("in-tray", (-.86, .72, .966), .06, .33, .22, "for sale", ["coin", "gem garnet", "coin leg", "coin", "gem emerald", "coin", "teeth"], "what came up this week, not priced yet", "full")

    d("HangB", lambda: hang.hanging(.8, 1.2, "rose", 1.1, 5), (-1.98, -1.99, 2.6+1.88), W, "a cloth over her stock")
    d("LineB", lambda: hang.line(1.4, ["joint", "feather"], 4, 8, False, .1), (.2, 2.62, 2.6+2.25), N, "shells")


def Vault(r):
    d = D(r)
    d.lay("arms", (1.62, 3.72, 0), 0., .8, .7, "for sale", ["Skyrim.esm:0135B8", "Skyrim.esm:01397E"], "blades off three ships")
    d("HoistB", lambda: finery.beamhoist(3.4, .75, 2), (0., -1.05, 2.42), 0, "the beam and hook that lift from the quay door")
    d("Hoist", lambda: finery.beamhoist(2.6, .9, 1), (-1.0, 1.0, 2.40), 0, "the hoist over the hatch")
    d("Chain", lambda: hang.hung_coil(.20, 3, .016, .8, 3), (2.03, -.62, 1.62), E, "a sling for the hoist")
    d("Coils", lambda: hang.hung_coil(.17, 5, .013, 1., 6), (2.03, -.95, 1.62), E, "a line")
    d("Tally", lambda: hang.tally(.72, .92, 1.22, 2), (2.05, -1.62, 0), E, "what has come up, in fives")
    d("BaleA", lambda: hang.bale(.85, .55, .46, 1), (-1.66, -3.55, 0), .08, "raw cloth")
    d("BaleB", lambda: hang.bale(.75, .52, .42, 2), (-1.68, -3.50, .47), -.10, "raw cloth")

    d("Catch", lambda: finery.catch(1.9, .50, .56, 5), (1.72, -2.10, 0), E, "this morning's shell under its net")
    def watergate():
        m = Mesh()
        stone = np.array([.61, .75, .62])
        mason.arch(m, (0, 0, 1.50), 1.07, .87, .24, .38, .19, 15, out=(0, 1, 0), col=stone, seed=8)
        for side in (-1, 1):
            for i in range(5):
                x = side*1.20
                craft.member(m, (x, .04, .30*i+.005), (x, .04, .30*i+.297), .31, .32, old.STONE, "all", up=(0,1,0), arris=.02, col=stone*(.65+.08*i), seed=i+4)
            for y in (1.68, 5.04):
                for i in range(8):
                    x = side*2.05
                    craft.member(m, (x, y, .38*i+.004), (x, y, .38*i+.376), .26 if i in (0,7) else .17, .42 if i in (0,7) else .33, old.STONE, "all", up=(0,1,0), arris=.015, col=stone*(.64+.05*i), seed=i)
        return m
    d("WetGate", watergate, (0, -4.2, -4.2), 0, "the submerged arch and the feet of the ribs")
    d("NetHeap", lambda: finery.netted(1.10, .90, .13, 5, lean=(.08, -.06)), (1.24, -.93, 0), .9, "a wet net where it was dropped")
    d("CoilF", lambda: hang.coil(.30, 5, .024), (1.05, -3.35, 0), 0, "a cable")
    d.light("LampA", lambda: finery.cage(.54, .172, .58), (-.28, -1.95, 2.93), 0, "a ship's lantern in its cage", below=.66)
    d.light("LampB", lambda: finery.cage(.46, .150, .16), (.55, .84, 2.44), 0, "a ship's lantern in its cage", below=.62)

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

    def grime():          # what a store's wall feet gather
        m = Mesh()
        R = chance("grime")
        for s in (-1, 1):          # a few low tufts where a joint of the brick holds water; the damp itself is in the brick's own colour, below
            for k in range(7):
                y, w = -3.8+1.22*k+R.uniform(-.35, .35), R.uniform(.16, .30)
                finery.patch(m, (s*2.1, y, w*.30), (-s, 0, 0), (w, w*.62), "damp", col=np.array([.62, .66, .58])*R.uniform(.45, .75), off=.006)
        finery.patch(m, (-1.35, -2.9, 0), Z, .9, "straw", up=(0, 1, 0), turn=1., off=.008, col=.55)
        for s in (-1, 1):          # sand, straw and shell crumbs swept to the walls and under the bench
            for k in range(9):
                y = -4.0+.52*k+R.uniform(-.1, .1)
                finery.patch(m, (s*(1.98-R.uniform(0, .14)), y, 0), Z, (R.uniform(.45, .75), R.uniform(.16, .30)), "grit", up=(0, 1, 0), turn=P2+R.uniform(-.2, .2), off=.010+k*.0003, col=np.array([1., .88, .70])*R.uniform(.7, 1.1))
        for x, y in ((1.55, -2.9), (1.25, -1.7), (-1.3, -1.9), (1.0, -2.6)):
            finery.patch(m, (x, y, 0), Z, R.uniform(.34, .52), "straw", up=(0, 1, 0), turn=R.uniform(0, 6), off=.0135, col=.62)
        for k in range(110):          # crumbs of shell
            s = R.choice((-1, 1, 1))
            x, y, a, r_ = s*(2.02-R.random()**2*.95), R.uniform(-4., .4), R.uniform(0, 6.3), R.uniform(.006, .017)
            o, e, f = V(x, y, .014), V(math.cos(a), math.sin(a), 0)*r_, V(-math.sin(a), math.cos(a), .25)*r_*.6
            m.quad(finery.PLAIN.mat, o-e, o-f*.8, o+e*.8, o+f, [(.5, float(finery.PLAIN.v("plain", .5)))]*4, np.array([(1., .92, .80), (.72, .60, .52), (.42, .44, .52)][k % 3])*R.uniform(.7, 1.))
        for k in range(12):          # what boots bring in, lodged along the joints and the walls' feet
            x, y = R.uniform(-1.9, 1.9), -4.0+4.6*R.random()**1.3
            finery.patch(m, (x, y, 0), Z, (R.uniform(.3, .6), R.uniform(.10, .20)), "grit", up=(0, 1, 0), turn=R.uniform(-.25, .25), off=.009+k*.0004, col=np.array([.50, .42, .32])*R.uniform(.7, 1.2))
        for s in (-1, 1):          # low moss where the brick meets the boards
            m.add(trove.moss((s*2.075, -4.0, .02), (s*2.075, .6, .02), (-s, 0, 0), 100+90*(s > 0), 31+s, (.025, .07+.07*(s > 0)), (.20, .27, .10), (.012, .026), 2))
        return m

    def damp(P):          # wet climbs the brick from its foot, in tongues, and greens where it stays
        x = P[:, 1]+P[:, 0]*.7
        up = .55+.30*(P[:, 0] > 0)+.26*np.sin(x*1.7+1)+.16*np.sin(x*4.3)+.10*np.sin(x*9.1+2)
        t = np.clip(1.15-P[:, 2]/np.maximum(up, .12), 0, 1)[:, None]**.8
        g = np.clip(1.-P[:, 2]/np.maximum(up*.55, .1), 0, 1)[:, None]
        g = g*(.55+.45*np.sin(x*3.1+P[:, 2]*5))[:, None].clip(0, 1)
        return (1-t)+t*np.array([.27, .27, .21])*(1-g*.45)+g*t*(1+.9*(P[:, :1] > 0))*np.array([-.03, .12, -.05])
    mason.stain(r.site.made["InVault"], "SrBrick", damp, below=.95, step=.34, where=lambda P: (P[:, 2] > -.3) & (np.abs(P[:, 0]) > 2.0))
    d("WetGrime", grime, (0, 0, 0), 0, "damp up the wall's foot, lime that lifts")
    d.shelf("ShelfDesk", .95, 41, ARCHON, (2.05, 0, 1.36), E, "what the factor writes with", ["ink", "book"], "papers", .26)
    d("Scales", lambda: finery.scales(high=.52, wide=.42, stout=1.5), (1.90, -.34, 1.385), E, "the Company's scales, screwed to her shelf")
    r.glow("hatchlight", (-1.4, 2.1, -.45), (.34, .86, .86), 3.4, 1.9, "the harbour's light, up through the hatch")
    d("MossA", lambda: hang.roots(1.6, 12, .5, 7), (0, 1.5, -.42), 0, "weed under the floor")


# Turn the flue into the space between the first two laths, clear of the hip.
ROOF_STOVE = lodge.parted(lambda: lodge.range_(.85, .58, .70, 3.1, (-.25, -.40), 3), ("SrBrick", "SrClay"))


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
    d("StoveBrick", ROOF_STOVE[1], (1.86, -1.86, 0), -P2, "the brick it stands in")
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
    d("LineC", lambda: hang.line(1.35, ["lean", "bulb", "biltong", "onionpale", "herb", "lean"], 6, 21), (.10, -.92, 2.55), .34, "supper for a month")
    d("LineCords", lambda: hang.cords(.76, 1.1), (.10, -.92, 2.55), .34, "its cords")
    d("CoilH", lambda: base.many([lambda m: [m.add(hang.hung_coil(.19-.02*k, 5, .016, .20, k), (-.42+.42*k, 0, 0)) for k in range(3)], lambda m: works.pole(m, (-.75, -.02, .06), (.75, -.02, .06), .024, DARK, sides=6, col=.7)]), (-.9, -1.72, 1.85), S, "lines on a bar, one for each job")
    d("CoilK", lambda: hang.coil(.26, 4, .026, 4), (-1.95, -.35, 0), 0, "hauling cable")
    d("BagA", lambda: galley.netload(.20, .58, 6), (.02, 1.02, 2.80), 0, "gourds and onions in a net")
    d("BagB", lambda: galley.netload(.17, .48, 7, neck=.22, n=12, rows=12, stuff=6, big=.075), (1.75, .42, 2.98), 0, "a net of what keeps")
    d.lay("splice", (-.25, .08, .76), 0, .7, .4, "tools", ["hammer", "King of the Murkmire.esp:03B71C", "leather strips", "chisel"], "what she is splicing with")
    def stove(part):          # the coals are a model of their own: a hundred and ninety of them cost as much as the hearth
        m = fittings.hearth(1.28, .84, .80, .40, 2.66, (.34, -.42), 1, through=(0, -.66, -.75), coals=190)
        m.parts = {k: v for k, v in m.parts.items() if ("coals" if k in ("SrRiver", "SrCoals") else "bricks" if k in ("SrBrick", "SrHearth") else "pipe" if k == "SrFlue" else "gear") == part}
        if part != "bricks":
            m.boxes, m.hulls, m.fires = [], [], m.fires if part == "coals" else []
        return m
    d("Stove", lambda: stove("bricks"), (-1.05, 1.72, 0), 0, "the ship's galley hearth, bricked in again")
    d("StoveIron", lambda: stove("gear"), (-1.05, 1.72, 0), 0, "its kerb, its irons and its wood")
    d("StovePipe", lambda: stove("pipe"), (-1.05, 1.72, 0), 0, "its pipe, out through her planks")
    d("StoveCoals", lambda: stove("coals"), (-1.05, 1.72, 0), 0, "its coals")
    d.lay("stove-top", (-1.42, 1.94, .83), 0, .36, .30, "household", ["beaker", "bowl"], "what they eat from, kept warm")
    d.lay("stove-pots", (-.66, 1.93, .83), 0, .48, .46, "kitchen", ["saxhleel metal pot"], "the pot that is never quite empty")
    d.lay("stove-ledge", (-.60, 1.50, .43), 0, .40, .30, "kitchen", ["bowl"], "what the fish is turned in")
    d("Wash", lambda: handworn.clothes(1.72, ("shirt", "breeches", "shirt"), 0, .13), (.34, 1.20, 2.08), -.72, "washing over the stove's warmth")
    d("WashCords", lambda: hang.cords(.90, 1.70), (.34, 1.20, 2.08), -.72, "the cords it hangs by, from her ribs")
    d("NetA", lambda: galley.netload(.27, .95, 5, n=15, rows=15, knots=2, stuff=9, big=.10, full=.5, spread=.31), (.42, .48, 3.02), .3, "the long net, hauled up out of the way with its corks in it")
    d("Onions", lambda: hang.line(1.1, ["lean", "onionpale", "biltong", "herb"], 4, 3), (2.15, -.35, 2.72), .1, "onions and fish, out of the rats' reach")
    d("OnionCords", lambda: hang.cords(.47, 1.0), (2.15, -.35, 2.72), .1, "its cords")
    d("Curtain", lambda: handworn.curtain(1.0, 1.72, .72, 7, (.76, .70, .58), 9), (1.92, 1.32, 1.95), -P2, "sailcloth between the berth and the bow")
    d("Curtain2", lambda: handworn.curtain(1.0, 1.72, .68, 6, (.74, .68, .57), 9), (1.92, -1.30, 1.95), -P2, "the same")
    d("Blank", lambda: handworn.bedding(1.94, .86, (.34, .25, .17), 12, pushed=.56, tick=(.60, .50, .37), sheet=(.58, .50, .38), fall=.24), (.6, 1.72, .285), math.pi, "the hauler's bed: a straw tick, a pillow, a brown blanket pushed back")
    d.lay("ledge", (-1.48, 1.955, .815), 0., .32, .30, "kitchen", ["saxhleel metal pot"], "the stew pot, off the fire")
    d.lay("ledge-2", (-.62, 1.955, .815), 0., .34, .30, "kitchen", ["pot#2", "bowl"], "a pot and a bowl on the warm end")
    d("LowBed", lambda: handworn.bedding(1.9, .82, (.42, .28, .18), 15, pushed=.34, tick=(.56, .46, .34), sheet=(.58, .50, .38), boards=.16, fall=.20), (1.25, -1.28, 0), 0, "the grandmother's, on boards by the warm end")
    d("MatA", lambda: galley.runner(1.5, .8, 11), (.75, .98, 0), 0, "a mat")
    d("MatCobbles", lambda: handworn.flags(1.50, .62, 3), (-.98, .99, .002), 0, "a floor of flat stones where sparks fall")
    d("MatCrumbs", lambda: base.many([lambda m: handworn.crumbs(m, 3.2, 1.3, 4, 90, straw=.12)]), (-1.1, .35, 0), .1, "what falls from a basket of kindling")
    d("MatB", lambda: galley.runner(1.8, .75, 12), (-.6, -.95, 0), .04, "a mat")
    d("Cask", lambda: wares.barrel("salt", WOOD, hang.GOODS, hang.IRON, seed=5), (2.72, -1.22, 0), .4, "salt fish, behind the post")
    d("CoilA", lambda: hang.coil(.33, 7, .027), (-1.66, -1.52, 0), 0, "hauling cable, by the chest")
    d("CoilT", lambda: hang.coil(.19, 5, .016, 7), (-.42, .02, .76), 0, "the line that is being spliced")
    d("CoilU", lambda: hang.coil(.24, 4, .022, 8), (-.62, -.02, 0), 0, "cable under the table")
    d("Hanks", lambda: base.many([lambda m, k=k: fittings.rope_hank(m, (.30*k, 0, 0), .10, .46-.05*k, 3, .013, .62-.1*k, k) for k in range(2)]+[lambda m, k=k: works.pole(m, (.30*k, -.03, .015), (.30*k, .34, -.02), .016, DARK, sides=6, col=.8) for k in range(2)]), (.55, -1.97, 1.62), S, "small stuff, made up")

    def lantern_window():          # the stern window
        m = Mesh()
        n = 24
        A = np.linspace(0, 2*math.pi, n+1)
        ring = lambda r, x: np.array([V(x, r*math.cos(a), r*math.sin(a)) for a in A])
        import shapely
        hole, E = shapely.Polygon([(.29*math.cos(a), .29*math.sin(a)) for a in A[:-1]]), (-.30, -.145, 0., .145, .30)
        for i in range(4):          # sixteen small panes, the day in each, none quite of its neighbour's tone or set quite true
            for j in range(4):
                c = shapely.box(E[i], E[j], E[i+1], E[j+1]).intersection(hole)
                if c.area < 1e-4:
                    continue
                q = np.array(shapely.orient_polygons(c).exterior.coords)[:-1]
                k, lean = .62+.30*((i*7+j*5) % 4)/3, (((i*3+j) % 3)-1)*.05
                P = [V(.012+lean*(y-E[i]), y, z) for y, z in q][::-1]
                m.poly("SrDay", P, [(.1+.05*p[1], .10+.05*p[2]) for p in P], np.array([.70, .84, .92])*k*np.array([[1-.35*(abs(p[1]-(E[i]+E[i+1])/2) > .05)*(p[2] < (E[j]+E[j+1])/2)] for p in P]))
        R_ = np.array([ring(r, x) for r, x in ((.272, .020), (.272, -.045), (.300, -.062), (.345, -.055), (.372, -.030), (.378, .030))])          # a cast frame: a reveal, a round lip, a flange on the boards
        m.grid(hang.IRON.mat, R_, np.stack(np.broadcast_arrays((A*.3/hang.IRON.metres)[None], np.asarray(hang.IRON.v("plate", np.linspace(.1, .9, 6)))[:, None]), -1), fittings.BLACKED*np.array([.4, .8, 1.1, .9, .7, .4])[:, None, None]*np.ones((6, n+1, 1)), True, flip=True)
        for k in range(8):
            a = (k+.5)*math.tau/8
            craft.turned(m, V(-.044, .352*math.cos(a), .352*math.sin(a)), (-1, 0, 0), [(0, .020), (.012, .014), (.014, .003)], hang.IRON, "bar", sides=6, col=fittings.BLACKED*.9)
        for y in (-.145, 0, .145):
            h = math.sqrt(.285**2-y*y)
            works_ = dict(sides=7, tail=False, col=fittings.BLACKED*.75)
            craft.rope(m, [(-.022, y, -h), (-.022, y, h)], .0145, hang.IRON, "bar", **works_)
            craft.rope(m, [(-.030, -h, y), (-.030, h, y)], .0125, hang.IRON, "bar", **works_)
        return m
    d("Port", lantern_window, (4.72, 0, 1.32), 0, "a round light from her stern")

    def bulkhead():          # boarded across her bow, each board cut to her skin; two shelves on it round the light
        m = Mesh()
        at = ship.lines(harbour.HULL["l"], harbour.HULL["b"], harbour.HULL["d"])
        x = 4.80
        s_ = x/.985/harbour.HULL["l"]+.5
        q = [at(s_, t) for t in np.linspace(0, 1, 25)]
        Y, T = [p[1]*.93 for p in q], [harbour.HULL["post"]+(harbour.HULL["d"]-p[2])*.965 for p in q]
        top = lambda y: float(np.interp(abs(y), Y, T)) if abs(y) < Y[-1] else 0
        n = 11
        W_ = Y[-1]-.02
        for i in range(n):
            a, b = -W_+2*W_*i/n, -W_+2*W_*(i+1)/n
            z = max(top((a+b)/2), harbour.HULL["post"])+.02
            craft.member(m, V(x+.008*(i % 2), (a+b)/2, -.01), V(x+.008*(i % 2), (a+b)/2, z), b-a-.008, .04, DARK, works.BOARDS[i % 4], arris=.006, up=(1, 0, 0), col=.72+.1*(i*3 % 4), seed=i)
        for z, w, dp in ((.60, 1.9, .30), (.93, 1.7, .28), (1.76, 1.15, .22)):
            cover.boards(m, (x-.02-dp, -w/2), (0, 1), (1, 0), w, dp, z, DARK, wide=.16, thick=.032, seed=int(z*9), col=.95)
            for y in (-w*.40, w*.40):
                craft.member(m, V(x-.02, y, z-.05), V(x-.02-dp*.9, y, z-.05), .045, .05, DARK, "beam0", arris=0, col=.8)
                craft.member(m, V(x-.02, y, z-.26), V(x-.02-dp*.75, y, z-.06), .035, .04, DARK, "beam1", arris=0, col=.7)
            craft.rope(m, [V(x-.02-dp, -w/2, z+.06), V(x-.025-dp, 0, z+.045), V(x-.02-dp, w/2, z+.06)], .008, REED, sides=4, tail=False, col=.8)
        m.solid((x, 0, 1.3), (.06, 2*W_, 2.6))
        return m
    d("Bulkhead", bulkhead, (0, 0, 0), 0, "her bow boarded off, with the shelves her master had")
    d.lay("bow-low", (4.62, .28, .60), E, 1.2, .26, "household", ["jug", "food gourd", "bowl"], "what the bow holds")
    d.lay("bow-mid", (4.64, .0, .93), E, 1.5, .24, "household", ["bottle", "beaker", "bottle#3", "ewer", "beaker#2"], "bottles under the light")
    d.lay("bow-high", (4.67, .0, 1.76), E, 1.0, .18, "household", ["beaker#3", "bowl", "beaker"], "cups over it")
    r.rec["lights"].append(dict(kind="daylight", id="port", at=[4.3, 0, 1.35], radius=3.2, strength=.9, colour=[.75, .82, 1.], shadow=False, fixture="the round light in the bow"))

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
    d("FloatCords", lambda: hang.cords(.76, .8), (-2.1, -1.35, 2.0), .15, "their cords")


def BurntRoom(r):
    d = D(r, gallery.BURNT)
    d("Tools", lambda: hang.tools(1.0, 2, ("tongs", "mallet", "tongs", "awl", "adze")), (2.32, .72, 1.95), E, "the splitter's tools")
    d.lay("knives", (-2.12, -.10, 0), W, .8, .4, "for sale", ["Skyrim.esm:0139A6", "obsidian"], "a knife of black glass, and the stone it came from")
    d.lay("offerings", (-1.05, 1.18, 0), 0., .7, .3, "household", ["beaker", "teeth"], "a cup and a tooth for the mine")
    d.lay("chest-top", (-.32, -1.42, .425), math.pi, .6, .3, "household", ["bowl", "beaker#2", "obsidian"], "a bowl, a cup and a piece of black glass")
    d("Blanket", lambda: handworn.bedding(1.94, .86, (.40, .085, .045), 7, pushed=.66, tick=(.66, .53, .34), sheet=(.74, .68, .56), fall=.27), (1.15, -1.25, .285), 0, "a straw tick, a pillow and a rust-red blanket")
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

    HANG = (-1.70, -.52, .74, 1.80)          # where the chain is stapled to the beam

    def chain():
        m = Mesh()
        handworn.hewn(m, (-2.2, 0, .10), (2.2, 0, .10), .080, DARK, sides=10, seed=4, steps=5, taper=.92, bow=.006, rough=.10, rows=("bark", "beam0") if "bark" in DARK.rows else ("beam0",), col=np.array([1.3, 1.08, .88]), head=False)
        for x in HANG:
            handworn.staple(m, (x, 0, .025))
        return m

    lie = lambda a, b, s: [V(a+(b-a)*t, -.004, -.018-4*s*t*(1-t)) for t in np.linspace(0, 1, 15)]
    over = lambda x, k: [V(x+.055*q/(2*math.pi), -.104*math.cos(q), .10+.104*math.sin(q)) for q in np.linspace(0, 2*math.pi*k, round(10*k)+1)]          # wound round the beam where it changes hands
    def slack(k):          # three lengths of it, each from staple to staple; the middle one is wound once round the beam where it starts
        m = Mesh()
        for p in ((lie(HANG[0], HANG[1], .24),), (over(HANG[1]+.07, 1), lie(HANG[1], HANG[2], .32)), (lie(HANG[2], HANG[3], .21),))[k]:
            handworn.links(m, p)
        return m
    d.over("Chain", chain, 0, -.72, 2.30, 0, 3.6, "a rail and a chain out of the mine")
    d.over("ChainL", lambda: slack(0), 0, -.72, 2.30, 0, 3.6, "the chain out of the mine")
    d.over("ChainR", lambda: slack(1), 0, -.72, 2.30, 0, 3.6, "the chain out of the mine")
    d.over("ChainE", lambda: slack(2), 0, -.72, 2.30, 0, 3.6, "the chain out of the mine")

    def block():          # a round off a burnt tree: bark on it, its top cut to and fro, a flake left standing in it
        m = Mesh()
        g = np.random.default_rng(6)
        n = 26
        A = np.linspace(0, math.tau, n+1)
        flare = .172*(1+.035*np.sin(3*A+1)+.025*np.sin(5*A))
        ridge = np.where(np.arange(n+1) % 2, .012, 0)*g.uniform(.5, 1.3, n+1)
        ridge[-1] = ridge[0]
        G = np.array([[V((q*k+e*o)*math.cos(a), (q*k+e*o)*math.sin(a), z+w*e) for a, q, e in zip(A, flare, ridge)] for z, k, o, w in ((0, 1.10, 1.6, 0), (.05, 1.02, 1.5, 0), (.13, .99, 1.5, 0), (.170, .97, 1.2, .3))])
        bark = np.where(np.arange(n+1) % 2, 1., .45)[None, :, None]*np.array([1.25, 1.02, .82])*np.array([.6, .9, 1., 1.])[:, None, None]
        m.grid(DARK.mat, G, np.stack([G[..., 2]/DARK.metres+.3, np.broadcast_to(np.asarray(DARK.v("beam0", np.linspace(.02, .98, n+1))), G.shape[:2])], -1), bark, True)
        R_ = np.array([[V(q*k*math.cos(a), q*k*math.sin(a), z) for a, q in zip(A, flare)] for z, k in ((.168, .985), (.1785, .945), (.1815, .90), (.1800, .45), (.1815, .003))])          # bark, a pale ring of sapwood, the rings
        uv = np.stack([.25*WOOD.tall("end")/WOOD.metres*2+R_[..., 0]/.19*WOOD.tall("end")/WOOD.metres*.47, np.asarray(WOOD.v("end", (.5+R_[..., 1]/.19*.47).clip(0, 1)))], -1)
        m.grid(WOOD.mat, R_, uv, np.array([.5, 1.25, 1.15, 1.05, .9])[:, None, None]*np.array([1.12, .86, .60])*np.ones((5, n+1, 1)), True)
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
    d("Sticks", lambda: handworn.kindling(13, .95, .075, 3), (-.88, -1.63, 0), 0, "split props tied for the fire")
    d("Tub", lambda: handworn.quench(.25, .32, 5), (-2.02, -.42, 0), .4, "the quenching tub")
    d.over("Herbs", lambda: hang.line(.9, ["fish", "onion", "herb"], 5, 11), 1.35, .15, 2.25, .3, .7, "herbs")

    d("Apron", lambda: handworn.apron(.46, .80, seed=2), (-.28, -1.76, 1.62), S, "his apron, on its nail")

    def ore():
        m = Mesh()
        q = chance("glass")
        for k in range(7):
            p = V(q.uniform(-.24, .24), q.uniform(-.15, .15), .13)
            craft.turned(m, p, (q.uniform(-.4, .4), q.uniform(-.4, .4), 1), [(0, .03), (.03, .065), (.08, .05), (.11, .008)], BEAST, "black", sides=5, col=(.8, .45, .35))
        return m
    d("Ore", ore, (-1.55, -1.15, 0), 0, "black glass warming in the coals")


import gallery  # noqa: E402
import harbour  # noqa: E402
import spike  # noqa: E402
import steps  # noqa: E402
import weir  # noqa: E402

ROOMS = dict(WeirHouse=WeirHouse, PostHouse=PostHouse, HutLow=HutLow, HutHigh=HutHigh, ClayCellar=ClayCellar, SkullRoom=SkullRoom, StiltHall=StiltHall, RoseHouse=RoseHouse, Vault=Vault, RoofHouse=RoofHouse, HullHouse=HullHouse, BurntRoom=BurntRoom)
