"""The outdoor spaces of the show scenes, furnished by the same check as the rooms: decks are level floors, open ground is taken as level and every thing let down to it after."""
import json
import math

import numpy as np

from place import D, HELD, PRE, U, check, held, rk  # noqa: F401
import dress
from rooms import Room, S, axis_box, solids_of


class Yard(Room):
    def __init__(s, P, name, title, use, whose, line, centre, half, z, deck=False, tall=3.4):
        super().__init__(name, title, "works", whose, line, P.scene)
        s.P_, s.use, s.c, s.half, s.z, s.deck = P, use, np.array([*centre, z], float), half, z, deck
        s.zone(0, -half[0], -half[1], half[0], half[1], tall)

    def at(s, i, x, y, look, w=.8, d=.7, h=1.2):
        """A spot in the scene's own metres."""
        return s.spot(i, x-s.c[0], y-s.c[1], 0, look, w, d, h)

    def solids(s):
        out = []
        for k, x, y, z, a, _ in s.P_.refs:
            m = s.P_.P.get(k)
            if m is None or math.hypot(x-s.c[0], y-s.c[1]) > max(s.half)+14:
                continue
            c, w = math.cos(a), math.sin(a)
            for q in solids_of(m, np.array([[c, -w, 0], [w, c, 0], [0, 0, 1.]]), np.array([x, y, z])-s.c):
                p, sz = np.array(q[0]), np.array(q[1])
                if (abs(p[:2]) < np.array(s.half)+sz[:2].max()/2).all() and p[2]+sz[2]/2 > .12 and p[2]-sz[2]/2 < 2.6:
                    out.append(q)
        return [axis_box((0, 0, -.2), (2*s.half[0]+3, 2*s.half[1]+3, .4))]+out

    def finish(s, arrive, look):
        """arrive, look: where one comes in and what one sees first, in the scene's metres."""
        P = s.P_
        a = np.array(arrive[:2], float)-s.c[:2]
        s.sol = s.solids()
        f = D/"outdoors"/s.name
        f.mkdir(parents=True, exist_ok=True)
        t = math.atan2(look[1]-arrive[1], look[0]-arrive[0])-S
        room = dict(shell=s.name, title=s.title, outdoors=True, scene=s.scene, world=P.w(s.c), turn=0, operator=s.whose, arrival=[*a.round(3).tolist(), 0, round(t, 4)], doors=[dict(slot="the way in", kind="way in", position=[*a.round(3).tolist(), 0, round(t, 4)], arrival=[*a.round(3).tolist(), 0, round(t, 4)])],
                    checks={}, views={}, lights=[], fires=[], reserves=s.res, zones=s.zones, uses=[], serves=s.serves, walls=[], people=s.people, gives=s.gives, held=s.held, built=dict(by="Saxhleel"))
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", s.sol)
        walls = [dict(id=f"open-{w}", at="zone:A", wall=w, why="open to the marsh") for w in "nesw"]
        (f/"furnish.json").write_text(json.dumps(dict(room=s.name, kind="works", whose=s.whose, about=s.line, things=s.things, left_free=s.free+[dict(id="way", at="zone:A", why="the way through is kept clear")]+walls), indent=1)+"\n")
        print("==", s.name)
        check.main([str(f)])
        if not s.deck:
            s.seat(f/"furnish.json")
        hx, hy = s.half
        cs = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        g = lambda x, y: float(P.g(x, y)) if not s.deck else s.z
        return dict(id=s.name, name=s.title, use=s.use, **{"for": s.line}, holder=s.whose, ground=P.w(s.c)[2], outline=[P.w((s.c[0]+x, s.c[1]+y, 0))[:2] for x, y in cs],
                    ways_in=[dict(at=P.w((arrive[0], arrive[1], s.z)), **{"from": "the way in"}, main=True)], ways=[dict(line=[P.w((*arrive[:2], g(*arrive[:2]))), P.w((*look[:2], g(*look[:2])))], wide=1.2, **{"for": "people"})],
                    pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=s.serves, views=[dict(eye=P.w((arrive[0], arrive[1], g(*arrive[:2])+1.65)), target=P.w((*look[:2], s.z+1.0)))])

    def seat(s, f):
        r = json.loads(f.read_text())
        T = json.loads((D.parents[2]/"kits/core/furnish/table.json").read_text())["pieces"]
        drop = {}
        for t in r["things"]:
            if not t.get("pose") or t.get("piece") not in T:
                continue
            x, y, z, a = t["pose"]
            on = t["put"].get("on")
            if on in drop:
                t["pose"][2] = round(z+drop[on], 3)
                drop[t["id"]] = drop[on]
                continue
            w, d = T[t["piece"]]["size"][:2]
            c, q = math.cos(a), math.sin(a)
            P = [(x+c*u*w/2-q*v*d/2, y+q*u*w/2+c*v*d/2) for u in (-1, 0, 1) for v in (-1, 0, 1)]
            drop[t["id"]] = min(float(s.P_.g(s.c[0]+u, s.c[1]+v)) for u, v in P)-s.c[2]-.01
            t["pose"][2] = round(z+drop[t["id"]], 3)
        f.write_text(json.dumps(r, indent=1)+"\n")


def ring_spot(y, i, a, r, w=.8, d=.6):
    """A spot on a ring deck at angle a, r from its middle, its back to the trunk."""
    return y.at(i, y.c[0]+r*math.cos(a), y.c[1]+r*math.sin(a), a, w, d)


def piece(i, p, spot, why, role="store", **k):
    return dict(id=i, piece=p, role=role, put={"fills": spot}, why=why, **k)


def goods(i, put, kind, items, who, why, amount="some", **k):
    return dict(id=i, role="goods", put=put, goods=kind, items=items, owner=who, amount=amount, why=why, **k)


def built_bench(y, *rows):
    """The bench that was built in the scene, as a top of this yard."""
    q = dict(y.P_.bench)
    q["position"] = [round(q["position"][0]-y.c[0], 3), round(q["position"][1]-y.c[1], 3), round(q["position"][2]-y.c[2], 3), q["position"][3]]
    y.res.append(q)
    return q["id"]


def house_deck(P):
    y = Yard(P, "HouseDeck", "The deck before the hollow tree's door", "yard", "the trapper", "Whoever comes up the root is met here, and the skins that are dry are looked over before they go in.", (0, -5.4), (4.9, 1.5), 4.4, True)
    who = "the trapper"
    y.dress([piece("bench", "short street bench", y.at("s1", 2.35, -5.1, -S+.42, 1.0, .4), "the old man sits here to see who comes", "seat", user=who), piece("jar", "tall jar", y.at("s2", 3.35, -4.6, -S+.6, .55, .55), "rain water, caught from the broken head"), piece("wood", "small firewood stack", y.at("s3", 1.35, -5.15, -S+.2, .55, .4), "never more than a day's worth up here"),
             piece("basket", "deep basket", y.at("s4", -4.2, -4.5, -S-.75, .5, .5), "tails and claws"), piece("rope", "rope coil", y.at("s5", -1.55, -5.2, -S-.2, .5, .5), "for hauling a carcass up"), piece("jug", "murk jar", y.at("s6", 3.95, -4.15, -S+.7, .4, .4), "oil for the lamps"), piece("tray", "saxhleel small table", y.at("s7", .5, -5.15, -S, .56, .56), "where a skin is laid out for a buyer", "table", user=who), goods("dry", {"on": "tray"}, "for sale", dress.Dress("root-folk", 71).items(["leather", "leather strips", "claw"]), who, "leather, strips and a claw", "few")])
    return y.finish((-3.1, -5.9), (0, -5.6))


def smoking_floor(P):
    z = float(P.g(6.2, -12.6))
    y = Yard(P, "SmokingFloor", "The smoking floor by the landing", "yard", "the daughter-in-law", "All that burns is kept down here on the mud. The catch is smoked, the pot is on, and boats are met.", (6.0, -12.8), (4.4, 4.0), z)
    d = dress.Dress("root-folk", 73)
    who = "the daughter-in-law"
    y.dress([piece("pot", "cooking pot", y.at("pot-spot", 4.2, -13.2, -S, .55, .55), "over the ring of clay, on its bar", "station", user=who) if False else piece("fish", "fish frame", y.at("s1", 3.4, -10.6, -S, 2.5, 2.7, 2.5), "eels and trodh over a slow smoke", "dressing"),
             piece("table", "work table", y.at("s2", 7.6, -11.5, -S+.1, 1.4, .9), "where the catch is opened", "table", user=who), goods("catch", {"on": "table"}, "for sale", d.items(["argonia fresh trodh", "argonia mullet", "ripper eel scales", "iron dagger", "bowl"]), who, "a knife, a bowl and two trodh for sale"),
             piece("tub", "wide jar", y.at("s10", 2.4, -12.2, 0, .55, .55), "brine"), piece("sit2", "stool", y.at("s11", 5.7, -13.4, 3.0, .45, .5), "for whoever minds the fire", "seat", user=who), piece("barrel", "store barrel", y.at("s3", 9.7, -10.1, 3.9, .7, .7), "salt, shut against the damp"), piece("net", "rope and net on a post", y.at("s4", 9.3, -13.2, 3.1, .55, .35), "to be mended", "dressing"), piece("basket", "wicker basket", y.at("s5", 5.9, -10.4, -S, .9, .8), "for the next boat"),
             piece("log", "firewood", y.at("s6", 2.7, -14.6, .4, 1.0, .45), "split willow"), piece("seat", "stool", y.at("s7", 5.3, -14.6, 2.2, .45, .5), "low, by the fire", "seat", user=who), piece("jars", "stack of jars", y.at("s8", 8.9, -14.4, 2.4, 1.0, .4), "oil from the livers"),
             goods("stores", {"fills": "s8"} if False else {"on": "jars"}, "stores", d.items(["bottle", "beaker"]), who, "a bottle and a beaker to sell it by") if False else piece("crate", "crate", y.at("s9", 6.3, -16.0, 1.4, .7, .5), "for the boat to Helstrom")])
    y.people = [dict(who=who, at="table", side="front", does="sells")]
    y.gives = [dict(kind="trade", what="smoked fish", at=["table"]), dict(kind="station", what="a pot over the fire", at=["hearth"])]
    return y.finish((3.0, -16.2), (6., -12.6))


def tapping_yard(P):
    z = float(P.g(8.5, -2.6))
    y = Yard(P, "TappingYard", "The yard under the tapped root", "yard", "the gatherers", "Jars and coils lie where the gatherers left them, and somebody has lit the fire since.", (8.6, -2.4), (5.6, 4.2), z)
    d = dress.Dress("root-folk", 75)
    who = "the gatherers"
    y.dress([piece("bed-1", "sleeping pallet", y.at("s1", 9.4, -1.2, -S+.35, .95, 2.1), "slept in last night", "bed", user="a zealot"), piece("chest", "small chest", y.at("s2", 10.8, -.5, -S+.35, .75, .5), "rings and knives, each with a name scratched off", "container", owner="the zealots", contents="household", lock=2),
             goods("bench-work", {"on": built_bench(y)}, "tools", d.items(["@carve:3", "@sap:3"]), who, "taps to be cut, and cups of sap"), piece("crate", "crate", y.at("s9", 11.6, -4.6, 2.2, .7, .5), "prised open"), piece("hides", "wicker basket", y.at("s10", 3.9, -.4, .3, .9, .8), "hides for the shelters"), piece("tallj", "tall jar", y.at("s11", 9.6, 1.1, -S, .55, .55), "sealed with pitch, and still full"), piece("sack", "tied sack", y.at("s12", 13.3, -.6, 3.2, .5, .45), "rice"), piece("stool", "stool", y.at("s13", 8.3, -5.4, 2.6, .45, .5), "kicked back from the fire", "seat", user="a zealot"), piece("jars", "stack of jars", y.at("s3", 12.4, -3.6, 2.8, 1.0, .4), "empty, and stacked with care"), piece("stone", "saxhleel small table", y.at("s14", 10.6, -5.9, 2.2, .56, .56), "set like an altar, between the fire and the river", "table", user="a zealot"), goods("amber", {"on": "stone"}, "offerings", d.items(["@sap:3", "ingot amber"]), "the zealots", "amber, laid out in a row, and nobody touches it"), piece("rope", "rope coil", y.at("s4", 4.9, -3.2, 0, .5, .5), "for letting a gatherer down over the head"), piece("log", "short street bench", y.at("s5", 7.0, -6.0, S, 1.0, .4), "drawn up to the fire", "seat", user="a zealot"),
             piece("wood", "short firewood", y.at("s6", 5.1, -4.9, .3, .65, .4), "root is never burnt here, only driftwood"), piece("basket", "wide basket", y.at("s7", 12.9, -1.9, 3.1, .45, .45), "bone taps, pulled out one by one"),
             goods("flakes", {"on": "rope"} if False else {"fills": "s8"} if False else {"at": "jars", "side": "front"} if False else {"on": "chest"}, "offerings", d.items(["@sap:3"]), "the zealots", "amber, laid out in a row") if False else piece("pot", "murk jar", y.at("s8", 8.2, .9, -S, .4, .4), "flakes of old sap")])
    return y.finish((5.4, -7.0), (8., -2.6))


def warden_camp(P):
    z = float(P.g(8.6, 5.2))
    y = Yard(P, "WardenCamp", "The Sedge-Wardens' weaving ground", "yard", "the Sedge-Wardens", "Cut sedge is dried, split and woven here between the lodge and the young Hist.", (9.0, 5.0), (4.8, 5.2), z)
    d = dress.Dress("sedge-wardens", 77)
    who = "the Sedge-Wardens"
    y.dress([piece("half", "unfinished basket", y.at("s1", 8.6, 2.6, -1.0, .45, .45), "as big as its maker's arms can reach", "dressing"), piece("seat", "stool", y.at("s2", 9.6, 3.1, -1.2, .45, .5), "at the screen", "seat", user=who), piece("bales", "stack of crates", y.at("s3", 11.6, 6.4, 3.3, 1.0, .45), "mats for the boats") if False else piece("bales", "tied sack", y.at("s3", 11.9, 5.2, 3.3, .5, .5), "sedge seed"),
             piece("line", "drying line between posts", y.at("s4", 6.2, 7.6, 0, 1.9, .4), "dyed weft, still dripping", "dressing"), piece("table", "narrow workbench", y.at("s5", 11.4, 2.6, 2.6, 1.15, .65), "for splitting cane", "table", user=who), goods("cane", {"on": "table"}, "tools", d.items(["@weave:4", "dye"]), who, "cut cane, a blade and a pot of dye"),
             piece("lid", "lidded basket", y.at("s10", 12.3, 6.3, 3.3, .5, .55), "needles of bone"), piece("tall", "murk jar", y.at("s11", 5.5, 3.6, 0, .4, .4), "black dye"), piece("fish", "net basket", y.at("s12", 12.6, 4.0, 3.2, .6, .6), "supper"), piece("crate", "small crate", y.at("s13", 7.4, 9.0, -S, .45, .35), "salt from the coast"), piece("mat", "rush rug", y.at("s6", 8.9, 6.3, S, 2.05, 1.05), "where three can sit and plait", "dressing"), piece("jar", "wide jar", y.at("s7", 5.6, 4.9, 0, .55, .55), "water for soaking"), piece("wood", "small firewood stack", y.at("s8", 6.2, 2.2, 1., .55, .4), "alder"), piece("bask", "deep basket", y.at("s9", 11.2, 8.4, 3.6, .5, .5), "finished, and good enough to give away")])
    return y.finish((5.0, .6), (9., 5.))


def root_bank(P):
    z = float(P.g(-14.6, -3.6))
    y = Yard(P, "RootBank", "Under the root's hump", "yard", "the egg-minder", "The hunter who feeds the egg-minders dries his skins between their room and the root.", (-14.6, -3.6), (3.0, 2.2), z)
    y.dress([piece("frame", "hide frame", y.at("s1", -15.4, -2.4, -S, 1.6, 1.56), "a swamp-cat's skin", "dressing"), piece("jar", "tall jar", y.at("s2", -13.6, -2.0, -S, .55, .55), "for the pool"), piece("basket", "wicker basket", y.at("s3", -16.9, -4.3, 0, .9, .82), "new moss"), piece("tray", "saxhleel small table", y.at("s6", -12.3, -2.4, -2.4, .56, .56), "where a skin is scraped", "table", user="the hunter"), goods("knife", {"on": "tray"}, "tools", held("iron dagger", "bone meal"), "the hunter", "a knife and bone meal for the hide"), piece("rack", "fish basket", y.at("s5", -16.9, -5.3, .3, .9, 1.05), "eels for the pool"), piece("log", "short street bench", y.at("s4", -14.6, -5.2, S, 1.0, .4), "worn by waiting fathers", "seat", user="whoever waits")])
    return y.finish((-11.9, -5.6), (-15., -3.2))


def landing(P):
    z = float(P.g(1.0, -6.2))
    y = Yard(P, "CapsShore", "The shore under the great cap", "quay", "the lodging-keeper", "Crews leave here what they will not carry up the stair.", (1.0, -6.4), (4.6, 1.7), z)
    d = dress.Dress("chime-keeper boatmen", 79)
    y.dress([piece("barrel", "store barrel", y.at("s1", 4.5, -6.6, 3.0, .7, .7), "river salt"), piece("crates", "stack of crates", y.at("s2", 3.2, -7.4, S, 1.0, .45), "cargo for Blackrose"), piece("net", "net basket", y.at("s3", -2.6, -7.2, .6, .6, .6), "floats and eel line"), piece("rope", "rope coil", y.at("s4", -1.6, -7.5, .8, .5, .5), "spare mooring"), piece("bench", "short street bench", y.at("s5", 1.4, -7.6, S, 1.0, .4), "for taking boots off", "seat", user="a boatman"), piece("till", "saxhleel small table", y.at("s7", -.4, -7.7, S, .56, .56), "where the keeper weighs salt", "table", user="the lodging-keeper"), goods("till-goods", {"on": "till"}, "for sale", d.items(["@river:2", "salt"]), "the lodging-keeper", "a shell and a bag of salt"), piece("sack", "sack", y.at("s6", 4.0, -5.3, 3.3, .6, .85), "rice, and nobody is watching it")])
    return y.finish((-3.0, -6.0), (2., -6.))


def shaping_yard(P):
    z = float(P.g(-3.4, -6.4))
    y = Yard(P, "ShapingYard", "The shaping yard by the long trunk", "yard", "the bow-shaper", "Timber is split, bent over steam and left to season against the trunk.", (-3.6, -6.4), (4.8, 3.0), z)
    d = dress.Dress("root-folk", 81)
    who = "the bow-shaper"
    y.dress([goods("bench-work", {"on": built_bench(y)}, "tools", d.items(["@bow:4", "saw"]), who, "a saw, a chisel and a stave's worth of feathers"), piece("rib", "boat's rib on trestles", y.at("s2", -1.2, -7.6, S, 1.5, .6), "being bent for the boatmen", "dressing"),
             piece("block", "chopping block", y.at("s3", -7.6, -6.4, -S, .75, .75), "for splitting", "station", user="her son"), piece("offcuts", "heap of offcuts", y.at("s4", -5.6, -8.4, 1.2, .55, .35), "nothing is wasted", "dressing"), piece("grind", "grindstone", y.at("s5", .4, -5.6, 3.1, .6, 1.7), "its trough filled at dawn", "station", user=who), piece("wood", "firewood", y.at("s6", -7.4, -4.8, 0, 1.0, .45), "for the steam"),
             piece("jar", "wide jar", y.at("s7", -.9, -4.4, -S, .55, .55), "pitch"), piece("shav", "heap of shavings", y.at("s9", -3.3, -7.2, 0, .55, .42), "raked up at dusk", "dressing"), piece("rope", "rope coil", y.at("s10", -7.9, -5.7, 0, .5, .5), "for binding a split"), piece("barrel", "store barrel", y.at("s11", 1.55, -4.0, -S, .7, .7), "water, for the steam"), piece("carve", "half-carved block", y.at("s8", -2.7, -8.6, 1.4, .55, .5), "a heron, or it will be", "dressing")])
    y.gives = [dict(kind="station", what="a grindstone", at=["grind"])]
    return y.finish((1.0, -8.8), (-4., -6.4))


ALL = {"village": (house_deck, smoking_floor), "rootroad": (tapping_yard,), "eggbank": (warden_camp, root_bank), "caps": (landing,), "fallen": (shaping_yard,)}
