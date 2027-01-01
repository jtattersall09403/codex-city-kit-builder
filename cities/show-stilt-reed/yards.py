"""The lived-in spaces out of doors, furnished as rooms are: held pieces on spots that were left for them, goods on tops, who works there. python cities/show-stilt-reed/yards.py [Space ...]
Each is written about its own floor in the scene's metres; `place.py` says where the scene lies."""
import json
import sys

import base  # noqa: F401
from base import *  # noqa: F403
from room import Room, solids
from furnish import check

import gallery
import harbour
import lakefront
import spike
import steps
import weave
import weir

HERE = base.HERE
SCENES = dict(lake=(lakefront, (400.,200.)), weir=(weir, (0., 0.)), spike=(spike, (200., 0.)), steps=(steps, (0., 200.)), harbour=(harbour, (200., 200.)), gallery=(gallery, (400., 0.)))
ANCHOR, U = (140000., 140000.), 70.          # no real spot: the show stands nowhere in the world
_S = {}


def site(k):
    if k not in _S:
        with weave.seen(False):
            _S[k] = SCENES[k][0].build()
    return _S[k]


class Yard(Room):
    def __init__(self, id, scene, title, whose, box, z, use, for_, kind="works", way=None, wide=1.2, **k):
        super().__init__(id, f"outdoors/{id}", title, whose, kind=kind, about=for_, **k)
        self.scene, self.box, self.z, self.use_, self.for_, self.way, self.wide = scene, box, z, use, for_, way, wide
        self.zone("A", (box[0], box[1], 0), (box[2], box[3], 3.6))
        self.g = lambda x, y: float(SCENES[scene][0].ground(x, y))
        self.ground = abs(self.g((box[0]+box[2])/2, (box[1]+box[3])/2)-z) < .02
        for side in "nsew":
            self.free("open-"+side, "zone:A", "out of doors: there is no wall there to hang a thing on", wall=side)

    def at(self, id, piece, role, x, y, a, why, size=None, dz=0., **more):
        """A held piece on a spot chosen for it: x, y in the scene's metres, a the way it looks, as degrees from north, counter-clockwise."""
        w, d = size or (2.6, 2.6)
        if self.ground:
            dz = min(self.g(x+i, y+j) for i in (-.3, 0, .3) for j in (-.3, 0, .3))-self.z
        self.reserve(f"spot-{id}", "store", (x, y, dz), math.radians(a), (w, d, 3.5))
        self.held(id, piece, role, dict(fills=f"spot-{id}"), why, **more)

    def top(self, id, x, y, a, size, z=0.):
        self.rec["reserves"].append(dict(id=id, role="top", position=[x, y, z, a], extent=list(size), built=True))

    def lay(self, id, x, y, kind, items, why, amount="some", w=.8, dz=None, **more):
        """Goods on a stretch of floor."""
        if dz is None:
            dz = self.g(x, y)-self.z if self.ground else 0.
        self.reserve(f"floor-{id}", "store", (x, y, dz), 0., (w, .6, .02))
        self.goods(id, dict(on=f"floor-{id}"), kind, items, why, amount, **more)

    def close(self, folder):
        o = SCENES[self.scene][1]
        x0, y0, x1, y1 = self.box
        s = site(self.scene)
        near = Site(self.id)
        near.made = s.made
        near.refs = []
        for r in s.refs:
            lo, hi = self.to(s, r)
            if lo[0] < x1+3 and hi[0] > x0-3 and lo[1] < y1+3 and hi[1] > y0-3 and lo[2] < self.z+5 and hi[2] > self.z-1.5:
                near.refs.append(dict(r, at=(r["at"][0], r["at"][1], r["at"][2]-self.z)))
        S = [q for q in solids(near) if q[0][2] < 4.5]
        g = SCENES[self.scene][0].ground
        T = []
        for gx in np.arange(x0-2, x1+2, .75):
            for gy in np.arange(y0-2, y1+2, .75):
                h = float(g(gx, gy))-self.z
                if h > -1:
                    S.append((np.array([gx, gy, h-.05]), np.array([.75, .75, .1]), np.eye(3)))
                    T += [[[gx-.4, gy-.4, h], [gx+.4, gy-.4, h], [gx+.4, gy+.4, h]], [[gx-.4, gy-.4, h], [gx+.4, gy+.4, h], [gx-.4, gy+.4, h]]]
        for r in near.refs:
            c, q = math.cos(r["yaw"]), math.sin(r["yaw"])
            R = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]])
            for v in s.made[r["key"]].merged().values():
                P = (np.asarray(v[0], float).reshape(-1, 3) @ R+r["at"]).reshape(-1, 3, 3)
                m = P.mean(1)
                T += P[(m[:, 0] > x0-2) & (m[:, 0] < x1+2) & (m[:, 1] > y0-2) & (m[:, 1] < y1+2)].tolist()
        T = np.array(T, "f4")
        a, b = self.way[0], self.way[-1]
        n = math.atan2(-(b[0]-a[0]), b[1]-a[1])
        self.rec.update(outdoors=True, world=[round((o[0])*U+ANCHOR[0], 2), round((o[1])*U+ANCHOR[1], 2), round(self.z*U, 2)], arrival=[*a, 0., n], doors=[dict(slot="the way in", kind="way in", position=[*a, 0., n], arrival=[*a, 0., n])], bounds=dict(lo=[x0-1, y0-1, -.2], hi=[x1+1, y1+1, 5.]))
        d = folder/self.id
        d.mkdir(parents=True, exist_ok=True)
        check.write_solids(d/"solids.json", S)
        np.save(d/"shell.npy", T)
        faults, room = check.check(self.rec, self.fur, S, drawn=T) if "drawn" in check.check.__code__.co_varnames else check.check(self.rec, self.fur, S)
        for row in self.fur["things"]:
            t = room.things.get(row["id"])
            if t is not None and row.get("piece"):
                row["pose"], row["form"] = [round(float(v), 3) for v in t.pose], t.piece["form"]
        (d/"room.json").write_text(json.dumps(self.rec, indent=1, default=float)+"\n")
        (d/"furnish.json").write_text(json.dumps(self.fur, indent=1, default=float)+"\n")
        W = lambda x, y, z=0.: [round((x+o[0])*U+ANCHOR[0], 1), round((y+o[1])*U+ANCHOR[1], 1), round((z+self.z)*U, 1)]
        self.space = dict(id=self.id, name=self.rec["title"], use=self.use_, **{"for": self.for_}, holder=self.whose, outline=[W(x, y)[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], ground=round(self.z*U, 1), ways_in=[dict(at=W(*a), **{"from": "the way in"}, main=True)], ways=[dict(line=[W(*p) for p in self.way], wide=self.wide, **{"for": "people"})],
                          pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=W(*a, 1.72), target=W((x0+x1)/2, (y0+y1)/2, 1.))])
        return faults, check.fullness(room, self.fur["kind"])

    @staticmethod
    def to(s, r):
        lo, hi = s.made[r["key"]].bounds()
        q = np.array([s.to(r["at"], r["yaw"], (x, y, z), r["scale"]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        return q.min(0), q.max(0)


def WeirDeck():
    r = Yard("WeirDeck", "weir", "The cutting deck", "the weir-keepers", (-10.6, -6.6, -3.4, -1.9), 2.2, "yard", "the catch is gutted, split and hung in the smoke here", way=[(-9.8, -4.2), (-3.4, -4.2)],
             people=[dict(who="the gar-keeper's wife", at="spot-tub", side="front", does="splits fish")])
    r.top("bench", -4.4, -5.6, math.pi/2+math.pi, (1.9, .65, .86))
    r.at("tub", "store barrel", "container", -5.6, -6.1, 0, "salt", contents="stores", owner="the weir-keepers")
    r.at("basket", "fish basket", "store", -5.2, -2.6, 180, "the morning's catch")
    r.at("wood", "short firewood", "store", -10.1, -3.0, -90, "for the smoke")
    r.at("jar", "murk jar", "store", -6.5, -6.2, 0, "brine")
    r.at("rope", "rope coil", "store", -7.9, -2.5, 180, "a trap's line")
    r.goods("cut", dict(on="bench"), "for sale", ["trogfish meat", "argonia mullet", "iron dagger", "swamp ray meat"], "trogfish, ray and the knife", "full")
    r.lay("pail", -4.0, -4.9, "tools", ["bucket", "bucket#2"], "two buckets, one for the gars")
    return r


def MendRoof():
    r = Yard("MendRoof", "weir", "The mending roof", "the weir-keepers", (9.8, -3.0, 14.2, 1.3), 2.2, "yard", "nets are mended here, out of the rain, and whoever waits for a boat lies in the net bed", way=[(12., -3.4), (12., -1.0)],
             people=[dict(who="the grandmother's sister", at="spot-stool", side="front", does="mends a net")])
    r.at("stool", "mending seat", "seat", 11.0, -1.4, 0, "she sits here from the first light", user="the grandmother's sister", size=(.8, .8))
    r.at("net", "net basket", "store", 10.4, -.4, 0, "nets that wait")
    r.at("rope", "rope and net on a post", "store", 13.6, -2.4, 0, "what is mended")
    r.at("box", "small crate", "store", 13.7, -1.2, 90, "floats and lead")
    r.at("jar", "wide jar", "store", 10.3, .6, 0, "pitch")
    r.lay("tools", 13.4, -.3, "tools", ["chisel", "leather strips", "resin"], "a needle's worth of cord and resin")
    r.lay("sit", 12.4, -.6, "household", ["basket#2", "beaker", "bread"], "a basket, a beaker and the end of a loaf")
    return r


def WeirLanding():
    r = Yard("WeirLanding", "weir", "The weir's landing", "the weir-keepers", (-8.1, -13.3, -6.2, -8.2), 1.0, "quay", "boats tie up here; traps wait to go down", way=[(-7.4, -13.0), (-7.4, -8.6)], wide=1.0)
    r.at("crate", "small crate", "store", -6.6, -9.1, 90, "for Umpholo", size=(.6, .6))
    r.lay("on", -6.7, -9.9, "stores", ["argonia mullet", "food gourd"], "a mullet and a gourd for the journey")
    return r


def SpikeYard():
    z = float(spike.ground(-19.6, -3.8))
    r = Yard("SpikeYard", "spike", "The post's yard", "the Hutan-Tzel", (-24., -7.4, -15.2, -.2), z, "yard", "hides are cured, bone is cut and the fire is watched under the mast", way=[(-19.4, -.4), (-19.2, -5.2)],
             people=[dict(who="the hide-worker", at="spot-frame", side="front", does="scrapes a hide")])
    r.top("bench", -20.6, -6.6, 1.2+math.pi, (1.9, .7, .86))
    r.at("frame", "hide frame", "store", -22.6, -2.4, -60, "a wamasu's back, scraped")
    r.at("frame-2", "hide frame", "store", -23.2, -6.4, -60, "its belly")
    r.at("jar", "tall jar", "store", -21.9, -6.9, 0, "sap")
    r.at("jar-2", "wide jar", "store", -19.5, -7.0, 0, "sap, setting")
    r.at("wood", "firewood", "store", -15.5, -3.2, 60, "willow, a year dry")
    r.at("pot", "murk jar", "store", -18.6, -.6, 0, "water, well back from the mast")
    r.at("basket", "lidded basket", "store", -16.0, -4.4, 0, "smoked meat")
    r.at("offcuts", "deep basket", "store", -20.4, -1.4, 0, "horn and bone to burn")
    r.at("wood-2", "short firewood", "store", -15.6, -2.2, 60, "kindling")
    r.goods("work", dict(on="bench"), "tools", ["resin", "resin#2", "gwar hide", "bone meal"], "sap, a hide and bone meal to dust the roller", "full")
    r.lay("fire", -18.1, -2.3, "kitchen", ["bowl", "an wamasu meat cooked", "claw"], "a bowl, meat and a claw to eat it with")
    return r


def BoneTable():
    z = float(spike.ground(-25.3, 6.75))
    r = Yard("BoneTable", "spike", "The bone-cutter's shelter", "the Hutan-Tzel", (-28., 4., -22.6, 9.5), z, "yard", "wamasu bone is cut here into knives that still sting", way=[(-22.8, 3.6), (-24., 4.6)], people=[dict(who="the bone-cutter", at="table", side="front", does="cuts bone")])
    r.top("table", -24.6, 5.6, -.6+math.pi, (1.7, .85, .76))
    r.at("block", "half-carved block", "store", -26.8, 5.0, -40, "a totem's head, begun")
    r.at("basket", "deep basket", "store", -26.6, 6.0, -40, "offcuts")
    r.at("jar", "murk jar", "store", -22.9, 5.4, 0, "water for the saw")
    r.at("wood", "short firewood", "store", -25.6, 4.6, -40, "bone too cracked to cut")
    r.at("net", "tall jar", "store", -23.0, 8.6, 0, "bone in lye")
    r.at("sack", "tied sack", "store", -26.3, 4.2, -40, "bone meal, for the rubber")
    r.goods("bones", dict(on="table"), "tools", ["an wamasu scales", "tusk", "teeth", "claw", "iron dagger"], "teeth, a tusk and claws, and the only iron in the camp", "full")
    return r


def RibStreet():
    r = Yard("RibStreet", "spike", "The street under the spine", "the band's leader", (20.6, -7.6, 27.4, 6.4), .555, "street", "the band eats, sleeps and quarrels here", way=[(24., 6.2), (24., 3.2)],
             people=[dict(who="a raider", at="spot-cask", side="front", does="drinks"), dict(who="a raider", at="spot-sack", side="front", does="sharpens a spear")])
    r.at("cask", "stack of small casks", "store", 26.6, 4.6, 90, "a trader's brandy")
    r.at("sack", "tied sack", "store", 21.6, 3.2, -90, "rice")
    r.at("chest", "store barrel", "container", 26.5, 2.0, 90, "what they eat", contents="food", owner="the band's leader")
    r.at("wood", "firewood", "store", 21.4, 1.4, -90, "a boat's ribs")
    r.at("pallet", "sleeping pallet", "bed", 22.1, -1.6, -90, "for whoever lost his sling", user="a raider")
    r.at("jar", "tall jar", "store", 26.8, -.4, 90, "water, when there is no brandy")
    r.at("basket", "deep basket", "store", 21.2, 4.6, -90, "bones for the cords")
    r.at("wood-2", "short firewood", "store", 21.2, .2, -90, "oars")
    r.at("cask-2", "stack of small casks", "store", 21.5, -5.6, -90, "wine, from a boat that was not asked")
    r.at("sack-2", "tied sack", "store", 21.4, -3.85, -90, "meal")
    r.at("jar-2", "wide jar", "store", 21.7, -2.98, -90, "oil")
    r.lay("meal", 23.35, 3.3, "kitchen", ["crocodile meat cooked", "ale", "bowl"], "crocodile and stolen ale", dz=.76-r.z-.02)
    r.lay("loot", 25.7, -1.2, "stores", ["boot", "horn", "cloak", "chitin plate"], "boots, a horn, a cloak, a plate", w=1.2, amount="full")
    return r


def HallSquare():
    r = Yard("HallSquare", "steps", "The square before the tavern", "the tavern-keeper", (-4.6, -9.4, 4.6, -5.0), 3.6, "court", "people wait here for the tavern, the stair and each other", way=[(-4.4, -7.2), (4.4, -7.2)], wide=1.8,
             people=[dict(who="a lighter-man", at="spot-bench", side="front", does="waits for a fare")])
    r.at("bench", "bench", "seat", -3.6, -8.8, 0, "it has the sun until dusk", user="a lighter-man", size=(2.6, .8))
    r.at("casks", "stack of small casks", "store", 3.7, -5.5, 180, "empty: they go down with the morning boat")
    r.at("crates", "stack of crates", "store", -3.7, -5.6, 180, "bottles")
    r.at("line", "drying line between posts", "store", 3.2, -8.9, 0, "the tavern's cloths", size=(2.2, .6))
    r.at("jar", "tall jar", "store", 2.9, -5.4, 180, "rain")
    r.lay("cups", -2.0, -8.9, "household", ["beaker", "bottle", "saxhleel bone flute"], "a beaker, a bottle and somebody's flute")
    return r


def ShellStall():
    r = Yard("ShellStall", "steps", "The shell-seller's boards", "the shell-seller", (7.4, -9.4, 14.2, -5.0), 1.2, "market", "whatever divers bring up is sold here before it is dry", way=[(7.4, -7.6), (10.4, -5.2)], people=[dict(who="the shell-seller", at="counter", side="back", does="sells")])
    r.top("counter", 12.4, -7.0, math.pi, (2.4, .7, .95))
    r.at("basket", "net basket", "store", 13.6, -8.4, 90, "clams")
    r.at("basket-2", "fish basket", "store", 11.0, -8.7, 0, "crabs")
    r.at("stool", "stool", "seat", 13.0, -5.9, 180, "hers", user="the shell-seller", size=(.7, .7))
    r.at("crate", "crate", "store", 11.9, -5.5, 180, "shell, sorted by size")
    r.goods("shells", dict(on="counter"), "for sale", ["shell", "oyster meat", "turtle shell", "food clam meat", "turtle young shell"], "oysters, clams and turtle shell", "full")
    r.lay("gear", 9.3, -9.0, "tools", ["rope" if False else "bucket", "shovel", "basket"], "a bucket, a shovel and a basket")
    return r


def RoseStall():
    r = Yard("RoseStall", "steps", "The merchant's deck", "the antiquary", (-12.4, -1.1, -5.4, 1.3), 6.0, "yard", "the things that are too large for the shop, or too dull", way=[(-6.0, -1.1), (-9.4, -.2)], people=[dict(who="the antiquary's boy", at="stall", side="back", does="calls out")])
    r.top("stall", -7.0, .8, -math.pi/2+math.pi, (2.0, .65, .95))
    r.at("urn", "tall jar", "store", -9.3, 1.0, 180, "a villa's: it leaks")
    r.at("urn-2", "painted urn", "store", -11.95, .35, -90, "it does not match the other")
    r.at("bench", "short street bench", "seat", -10.0, -.75, 0, "for customers who need to think", user="a customer", size=(1.2, .6))
    r.goods("pieces", dict(on="stall"), "for sale", ["glazed bowl", "candle", "old velothi scrap", "ewer", "coin"], "a glazed bowl, a candle and scraps", "full")
    return r


def SquatVilla():
    r = Yard("SquatVilla", "steps", "The squatters' villa", "the squatters", (8.6, 5.2, 16.0, 11.6), 1.2, "yard", "salvagers without a licence live in the one upstairs that is dry", kind="home", way=[(10.2, 5.4), (11.6, 7.2)],
             people=[dict(who="a squatter", at="spot-stool", side="front", does="watches the door"), dict(who="a squatter", at="spot-bed", side="front", does="sleeps off the night")], gives=[dict(kind="treasure", what="a diver's bag behind the hatch-cover table, with a merchant's seal in it")])
    r.top("table", 9.6, 10.3, .1+math.pi, (1.5, .8, .76))
    r.at("bed", "sleeping pallet", "bed", 14.4, 6.5, 90, "under the sail", user="a squatter", size=(.95, 2.1))
    r.at("stool", "stool", "seat", 9.4, 7.4, -90, "it faces the door", user="a squatter", size=(.7, .7))
    r.at("crate", "crate", "store", 15.2, 8.3, 90, "tiles, to sell back")
    r.at("casks", "stack of small casks", "store", 14.9, 11.0, 180, "nobody asks")
    r.at("wood", "short firewood", "store", 13.0, 9.4, 90, "a door")
    r.at("sack", "tied sack", "store", 9.0, 8.8, -90, "rice")
    r.at("barrel", "store barrel", "container", 15.3, 5.7, 90, "rain, and a fish in it", contents="stores", owner="the squatters")
    r.at("crates", "stack of crates", "store", 11.2, 11.1, 180, "a merchant's: the seals are whole")
    r.at("coil", "rope coil", "store", 13.9, 10.3, 0, "a diver's line")
    r.at("urn", "painted urn", "store", 13.0, 11.2, 180, "the family's that lived here")
    r.goods("spread", dict(on="table"), "household", ["lockpick", "coin", "food wine bottle", "gem garnet", "chart", "King of the Murkmire.esp:781FDA"], "picks, a coin, wine, a chart of the villas and the notice that told people to leave", "full")
    r.lay("pot", 11.6, 9.0, "kitchen", ["bowl", "foul fish soup", "ladle"], "soup, by the smell of it")
    r.lay("clothes", 13.2, 6.2, "household", ["boot", "hat", "clothes", "bottle"], "boots, a hat and yesterday's shirt", w=1.)
    r.lay("salvage", 15.2, 9.6, "stores", ["ewer", "hinge", "nail", "candle"], "hinges, an ewer and a candle", w=1.)
    return r


def Quay():
    r = Yard("QuaySide", "harbour", "The quay before the arcade", "the dockers", (-30.6, -4.2, -16.6, -.3), 1.2, "quay", "goods wait here for the hoist or the stair", way=[(-30.2, -2.4), (-16.8, -2.4)], wide=1.8, people=[dict(who="a docker", at="spot-crates", side="front", does="counts crates")])
    r.at("crates", "stack of crates", "store", -24.9, -.75, 180, "Thorn's mark")
    r.at("casks", "stack of small casks", "store", -21.3, -.7, 180, "greef")
    r.at("crate", "crate", "store", -18.2, -3.4, 0, "for the hoist")
    r.at("cart", "handcart on its legs", "store", -27.9, -1.0, 180, "the dockers'")
    r.at("sack", "tied sack", "store", -20.0, -.65, 180, "rice")
    r.at("rope", "rope coil", "store", -22.9, -3.5, 0, "a stern line")
    r.at("bench", "short street bench", "seat", -26.0, -3.6, 0, "", user="a docker", size=(1.2, .6)) if False else None
    r.at("net", "net basket", "store", -28.6, -3.6, 0, "crabs, live")
    r.lay("on", -17.3, -3.4, "stores", ["horn", "certificate", "potent shein"], "a bill, a horn and a jar of shein")
    r.lay("idle", -25.4, -3.5, "household", ["beaker", "bread", "saxhleel bone flute"], "a docker's bread and his flute")
    return r


def PearlRoof():
    r = Yard("PearlRoof", "harbour", "The roof road", "the pearl-seller", (-10.6, .3, -2.4, 5.6), 4.4, "market", "a jeweller works here in the light and sells pearls to ships' officers", way=[(-10.4, 4.6), (-5.0, 4.4)], people=[dict(who="the pearl-seller", at="counter", side="back", does="drills a pearl")])
    r.top("counter", -7.28, 1.9, math.pi, (2.2, .7, .95))
    r.at("stool", "high stool", "seat", -7.3, 3.0, 0, "hers", user="the pearl-seller", size=(.6, .6))
    r.at("chest", "small chest", "container", -5.9, 2.9, 180, "pearls by weight", contents="valuables", owner="the pearl-seller", lock=3, size=(.8, .6))
    r.at("jar", "wide jar", "store", -8.6, 3.0, 180, "clams in sea water")
    r.at("bench", "bench", "seat", -4.2, 4.9, 180, "it looks on the harbour", user="a guest", size=(2.6, .8))
    r.at("line", "drying line between posts", "store", -6.6, 5.3, 180, "the pilot's washing", size=(2.2, .6))
    r.at("urn", "tall jar", "store", -9.6, 1.0, 0, "rain")
    r.at("basket", "net basket", "store", -9.4, 3.1, 180, "waste shell, for the makers of lime")
    for i, (x, y, w) in enumerate(((-4.9, .85, "deep basket"), (-4.05, .8, "net basket"), (-3.25, .9, "deep basket"))):
        r.at(f"roof-{i}", w, "store", x, y, 180, "washing and dried fish, brought up by the roof road")
    r.goods("pearls", dict(on="counter"), "for sale", ["shell", "ingot silver", "oyster meat", "gem amethyst", "napkin"], "pearl shell, silver wire and an amethyst on a napkin", "full")
    return r


def ShipSmithy():
    g = harbour.ground
    x, y = 26.4, 8.6
    r = Yard("ShipSmithy", "harbour", "The smith under the hull", "the smith", (23.8, 5.6, 28.8, 12.6), float(g(26.4, 9.2)), "yard", "chains, hooks and foreign blades are mended under half a ship", way=[(25.4, 4.6), (26.0, 6.6)], people=[dict(who="the smith", at="spot-anvil", side="front", does="hammers a hook")])
    r.at("anvil", "anvil", "station", 26.2, 8.2, 20, "", user="the smith")
    r.at("bench", "armour bench", "station", 27.0, 11.0, 90, "for foreign mail", user="the smith")
    r.at("wheel", "grindstone", "station", 24.6, 9.4, -70, "a boat's wheel turns it", user="the smith")
    r.at("fire", "brazier", "light", 25.0, 7.4, 0, "the sea's own coal")
    r.at("tub", "store barrel", "container", 28.2, 6.6, 0, "water", contents="stores", owner="the smith")
    r.at("wood", "firewood", "store", 24.0, 12.8, 180, "charred on purpose")
    r.at("pile", "tied sack", "store", 27.8, 9.2, 90, "sand for the mail")
    r.at("scrap", "deep basket", "store", 25.4, 12.0, 180, "nails drawn out of planks")
    r.at("crate", "crate", "store", 28.6, 12.6, 180, "hooks")
    r.lay("iron", 26.4, 9.4, "for sale", ["ingot iron", "ingot steel", "tong", "hammer"], "iron, steel, tongs and a hammer", "full")
    for t in r.fur["things"]:
        t["why"] = t["why"] or "it is what he works at"
    return r


def ShipYard():
    g = harbour.ground
    r = Yard("ShipYard", "harbour", "The haulers' yard", "the haulers' family", (17.6, 2.4, 22.6, 7.), float(g(20.1, 4.7)), "yard", "the haulers eat here, out of the dark of the hull", way=[(17.0, 1.6), (19.4, 3.8)], people=[dict(who="a hauler", at="table", side="front", does="eats")])
    r.top("table", 21.0, 5.2, .5+math.pi, (1.6, .8, .76))
    r.at("wood", "firewood", "store", 22.3, 5.6, 60, "ribs")
    r.at("rope", "rope coil", "store", 22.4, 3.4, 60, "cable")
    r.at("barrel", "store barrel", "container", 19.2, 5.2, 30, "water", contents="stores", owner="the haulers' family")
    r.at("jar", "murk jar", "store", 20.2, 6.7, 0, "tar")
    r.at("crate", "crate", "store", 21.6, 3.0, 20, "sheaves")
    r.goods("meal", dict(on="table"), "kitchen", ["bread", "red snapper meat cooked", "ale", "food cabbage", "bowl"], "snapper, cabbage and bread", "full")
    for i, (x, y, w) in enumerate(((20.6, 2.7, "deep basket"), (22.2, 4.3, "net basket"))):
        r.at(f"stack-{i}", w, "store", x, y, -90, "the haulers' goods, off the boat and not yet sold")
    return r


def BurntYard():
    g = gallery.ground
    r = Yard("BurntYard", "gallery", "The yard by the shaft", "the elders", (-1., -8.5, 6.8, -3.4), float(g(2.9, -5.95)), "yard", "the street's families cook here and nobody lets the fire go out", way=[(3.2, -10.), (5.4, -4.)], people=[dict(who="the tender of the fire", at="spot-wood", side="front", does="feeds the fire")])
    r.at("wood", "firewood", "store", 5.4, -6.6, 90, "from the old workings")
    r.at("jar", "tall jar", "store", 5.2, -7.6, 90, "water")
    r.at("ore", "crate", "store", .2, -4.4, -90, "ore out of the pit")
    r.at("ore-2", "short firewood", "store", .2, -5.8, -90, "props that did not burn")
    r.at("basket", "deep basket", "store", 1.6, -7.6, 0, "herbs, planted in the old buckets")
    r.at("rack", "drying line between posts", "store", 1.0, -3.7, 180, "wet cloths, for a torch", size=(2.2, .6))
    r.lay("iron", 1.2, -4.6, "stores", ["bog iron", "obsidian", "ingot iron", "hammer"], "bog iron, black glass and a hammer")
    r.lay("pot", 2.6, -7.0, "kitchen", ["bowl", "mud chowder", "beaker", "ladle"], "chowder, a ladle and a beaker")
    return r


def LakeQuay():
    r = Yard("LakeQuay","lake","Where the ferry ties up","the ferryman",(-4.8,-6.,0.,-3.6),.6,
             "quay","rice and tackle wait for a porter",way=[(-2.4,-5.72),(-2.4,-3.84)],wide=1.35)
    r.at("sack","tied sack","store",-4.32,-4.10,0,"rice for the taproom")
    r.at("basket","net basket","store",-3.88,-5.16,0,"fresh crabs")
    r.at("line","rope coil","store",-.81,-4.91,0,"a spare painter")
    r.lay("meal",-1.,-4.12,"household",["bread","beaker","ale"],"the ferryman's breakfast")
    return r


def LakeMarket():
    r = Yard("LakeMarket","lake","The daylight market","the quay merchant",(-11.6,4.8,11.6,7.45),6.,
             "market","samples brought to the doors",way=[(-11.,5.76),(11.,5.76)],wide=1.38)
    for i,(x,piece,why) in enumerate([(-9.1,"tied sack","salt"),(-5.92,"crate","writing reeds"),
                            (.75,"rope coil","a bolt rope"),(3.81,"net basket","roots"),(10.6,"stack of small casks","oysters")]):
        r.at("sample"+str(i),piece,"store",x,7.,180,why)
    r.lay("tools",2.37,7.,"stores",["hinge","nail","certificate","blade"],"hardware and its bill")
    return r


def UpperGallery():
    F = .95+burnt.UP
    r = Yard("UpperGallery", "gallery", "The upper gallery", "the smith's family", (.4, -1.2, 11.6, 1.2), F, "street", "families put out here what has no room indoors", kind="home", way=[(.6, -.6), (11.4, -.6)], wide=1.0, people=[dict(who="a child", at="spot-box", side="front", does="looks down the shaft")])
    r.at("box", "small crate", "store", 3.4, .95, 180, "numbered tags, a child's", size=(.6, .5))
    r.at("jar", "murk jar", "store", 4.4, .95, 180, "water", size=(.5, .5))
    r.at("basket", "small wide basket", "store", 5.4, .95, 180, "reed for the panels", size=(.5, .5))
    r.at("bench", "short street bench", "seat", 10.6, .9, 180, "over the yard", user="the smith's family", size=(1.2, .6))
    r.at("shelf", "stack of jars", "store", 1.4, .9, 180, "oil", size=(1., .5))
    r.at("wood", "short firewood", "store", 4.9, .95, 180, "for the wet months", size=(.7, .5))
    r.lay("toys", 2.6, .9, "household", ["doll spriggan", "coin", "charcoal"], "a doll, a tag and charcoal")
    return r


ALL = dict(LakeQuay=LakeQuay, LakeMarket=LakeMarket, WeirDeck=WeirDeck, MendRoof=MendRoof, WeirLanding=WeirLanding, SpikeYard=SpikeYard, BoneTable=BoneTable, RibStreet=RibStreet, HallSquare=HallSquare, ShellStall=ShellStall, RoseStall=RoseStall, SquatVilla=SquatVilla, QuaySide=Quay, PearlRoof=PearlRoof, ShipSmithy=ShipSmithy, ShipYard=ShipYard, BurntYard=BurntYard, UpperGallery=UpperGallery)


def main(argv):
    bad = 0
    out = []
    for k in argv or ALL:
        r = ALL[k]()
        faults, (n, lo, hi) = r.close(HERE/"draft"/"outdoors")
        out.append(r.space)
        bad += len(faults)
        print(f"{k}: {n} pieces ({lo:.0f} to {hi:.0f}), {len(faults)} faults")
        for f in faults:
            print("   ", *f)
    if not argv:
        (HERE/"draft"/"spaces.json").write_text(json.dumps(dict(spaces=out), indent=1)+"\n")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
