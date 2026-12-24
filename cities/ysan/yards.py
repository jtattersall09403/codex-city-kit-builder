"""Ysan's lived-in gaps, furnished by relation: four tents on their platforms, the cook fire and the loading shed. Writes
draft/spaces.json, draft/spots.json and draft/outdoors/<space>/{room,furnish,solids}.json; the poses come from
kits/core/furnish/check.py.

    python cities/ysan/yards.py [space ...]        # after plan.py
"""
import json
import math
import sys

import numpy as np

import stock  # noqa: F401  (puts kits/core on the path)
import plan
from plan import ANCHOR, HERE, U
from furnish import check  # noqa: E402

D = HERE/"draft"
I3 = np.eye(3)
TENT = 1.25                    # the held woven tent (ArgonianLakeHouse.esl:00001F) stands at this scale, a metre back from its platform's middle
BACK = 1.
SEAT = {w: (x, y, a, z) for _k, x, y, a, z, w, _s in plan.seated()}
G = plan.heights()


def h(x, y):
    return plan.ground(G, x, y)


def pallet(i, who, why, spot):
    return dict(id=i, piece="sleeping pallet", role="bed", put={"fills": spot}, user=who, must=True, why=why)


def goods(i, on, kind, why, owner, amount="few"):
    return dict(id=i, role="goods", put={"on": on}, goods=kind, owner=owner, amount=amount, why=why)


def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


TRADER, MASON, BUYER, BURNER, DIVER, BOATMAN, KEEPER = "the stone-seller", "the mason", "the Thorn buyer", "the lime-burner", "the diver", "the boatman", "the shed's keeper"
# id: platform, whose, what it is; the things. Reserves in the tent's own frame: x across, -y the open front.
TENTS = {
    "Trader": dict(on="the trader's platform", of=TRADER, about="the stone-seller's tent and shop: her goods stand on the open deck, she sleeps behind them with the mason",
                   berths=("w", "e"),
                   things=[
                       pallet("bed-1", TRADER, "she sleeps with her head to the pile at the back", "berth-w"),
                       pallet("bed-2", MASON, "his is the one with stone dust in it", "berth-e"),
                       box("chest", "household chest", "household", 1, "their clothes and the price of the last load, locked, the key on her", TRADER, fills="back"),
                       it("counter", "work table", "table", "she sells across it to whoever comes up the street", TRADER, fills="wares"),
                       goods("counter-top", "counter", "for sale", "knives, a hammer, a chisel and rope from the last boat", TRADER, "full"),
                       it("shelf", "open shelf", "store", "hides from Tsonac's hunters, and what the river brings down", TRADER, fills="store"),
                       goods("shelf-top", "shelf", "for sale", "hides, herbs and jars", TRADER, "full"),
                       it("sap", "tall jar", "store", "Hist sap from upriver, sealed", TRADER, at="shelf", side="left", gap=.12),
                       it("lamp", "hanging lantern", "light", "she trades until dark", TRADER, over="aisle", foot=1.95),
                       it("resin", "resin strings", "dressing", "resin drying, for a tree-minder's charms", TRADER, over="aisle", where=[.5, .92], foot=1.95),
                       it("herbs", "drying elves ear", "dressing", "for the pot and for sale", TRADER, over="aisle", where=[.5, .06], foot=1.95),
                       it("sack", "tied sack", "store", "meal for the week", TRADER, at="shelf", side="right", gap=.1),
                       it("basket-2", "lidded basket", "store", "feathers, sorted", TRADER, at="sap", side="left", gap=.1),
                       it("basket", "deep basket", "store", "roots and bark from the jungle", TRADER, at="counter", side="right", gap=.1),
                       it("rug", "rush rug", "dressing", "keeps the lime out of the beds", TRADER, fills="aisle"),
                   ]),
    "Buyer": dict(on="the broker's platform", of=BUYER, about="the lodging of the buyer who takes Ysan's stone for the broker in Thorn",
                  berths=("w",),
                  things=[
                      pallet("bed", BUYER, "a hired mattress, and not a good one", "berth-w"),
                      box("chest", "small chest", "stock", 2, "the broker's money for the next load, and the key never leaves the buyer", BUYER, fills="back"),
                      it("desk", "small table", "table", "where the loads are written down", BUYER, fills="desk"),
                      it("seat", "stool", "seat", "the writing is done sitting", BUYER, at="desk", side="front", gap=.05),
                      goods("desk-top", "desk", "papers", "a ledger, a quill, an inkwell and a letter from Thorn", BUYER, "some"),
                      it("lamp", "hanging lantern", "light", "the ledger is done at night", BUYER, over="aisle", foot=1.95),
                      it("salt", "tied sack", "store", "salt from Thorn, to trade against stone", BUYER, fills="store"),
                      it("salt-2", "tied sack", "store", "more of it", BUYER, at="salt", side="right", gap=.08),
                      it("rope", "rope coil", "store", "Thorn rope, which Ysan is always short of", BUYER, at="salt", side="left", gap=.15),
                      it("wine", "saxhleel small table", "table", "a table for the bottle", BUYER, fills="foot"),
                      it("cloth", "dunmer long box", "store", "cloth from Thorn, folded in its box", BUYER, fills="wares"),
                      it("jar", "murk jar", "store", "lamp oil", BUYER, at="chest", side="left", gap=.1),
                      it("bag", "deep basket", "store", "the buyer's own clothes, half unpacked", BUYER, at="chest", side="right", gap=.1),
                      goods("wine-top", "wine", "kitchen", "a bottle of wine and a cup", BUYER),
                      it("rug", "rush rug", "dressing", "brought from a room in Thorn", BUYER, fills="aisle"),
                  ]),
    "Burners": dict(on="the burners' platform", of=BURNER, about="the lime-burner's tent, with a second bed kept made up for a carver or anyone who needs it",
                    berths=("w", "e"),
                    things=[
                        pallet("bed-1", BURNER, "he sleeps when the kiln lets him", "berth-w"),
                        pallet("bed-2", "free", "a spare bed for whoever comes down with a load", "berth-e"),
                        box("chest", "saxhleel log chest", "household", 0, "nothing in it worth a lock", BURNER, fills="back"),
                        it("table", "saxhleel small table", "table", "his supper is eaten here, standing up", BURNER, fills="foot"),
                        it("wood-2", "short firewood", "store", "kindling", BURNER, at="wood", side="right", gap=.12),
                        it("jar-2", "murk jar", "store", "oil for his hands", BURNER, at="jar", side="right", gap=.1),
                        it("sack", "tied sack", "store", "meal", BURNER, at="basket", side="left", gap=.1),
                        it("rug", "rush rug", "dressing", "white with lime", BURNER, fills="aisle"),
                        goods("table-top", "table", "kitchen", "bread, a bowl and a jug of water for his throat", BURNER),
                        it("wood", "firewood", "store", "split for the kiln", BURNER, fills="wares"),
                        it("jar", "wide jar", "store", "water, for burns", BURNER, fills="store"),
                        it("basket", "wide basket", "store", "charcoal", BURNER, at="jar", side="left", gap=.12),
                        it("lamp", "hanging lantern", "light", "he comes in after midnight", BURNER, over="aisle", foot=1.95),
                    ]),
    "Divers": dict(on="the divers' platform", of=DIVER, about="the divers' tent, nearest the water: a diver and a boatman, and what the bight has given up",
                   berths=("w", "e"),
                   things=[
                       pallet("bed-1", DIVER, "the side that hears the water", "berth-e"),
                       pallet("bed-2", BOATMAN, "he sleeps through anything", "berth-w"),
                       box("chest", "household chest", "household", 0, "dry clothes for two", DIVER, fills="back"),
                       it("bench", "bench", "seat", "nets are mended here in the light", BOATMAN, fills="wares"),
                       it("nets", "net basket", "store", "the bag she brings things up in", DIVER, fills="store"),
                       it("rope", "rope coil", "store", "the line tied to a diver's waist", DIVER, at="nets", side="left", gap=.15),
                       it("fish", "fish basket", "store", "this morning's catch", BOATMAN, at="nets", side="right", gap=.15),
                       it("lamp", "saxhleel lantern", "light", "left lit when a boat is out", BOATMAN, over="aisle", foot=1.95),
                       it("table", "saxhleel small table", "table", "for what she will not sell", DIVER, fills="foot"),
                       it("jar", "murk jar", "store", "oil, against the cold of the water", DIVER, at="chest", side="left", gap=.1),
                       it("basket", "lidded basket", "store", "net floats and line", BOATMAN, at="rope", side="left", gap=.1),
                       it("rug", "rush rug", "dressing", "always damp", DIVER, fills="aisle"),
                       goods("table-top", "table", "household", "a silver cup, a plate and a shell from the wreck", DIVER),
                   ]),
}
ANG = dict(w=-math.pi/2, e=math.pi/2)


def turn(p, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([c*p[0]-s*p[1], s*p[0]+c*p[1]])


def tent(name, q):
    x, y, a, z = SEAT[q["on"]]
    c, top = np.array([x, y]), z+.42
    put = lambda u, v, b, e, role, i, built=False: dict(role=role, id=i, position=[*(c+turn((u, v), a)).round(3).tolist(), 0., round(a+b, 4)], extent=list(e), built=built)
    res = [put({"w": -1.38, "e": 1.38}[b], BACK+.32, ANG[b], (2.1, .95, 1.), "berth", "berth-"+b) for b in q["berths"]]
    res += [put(0, BACK+1.25, math.pi, (1.2, .65, .8), "chest", "back"), put(1.95, -2.55, math.pi if name == "Divers" else 0., (2.3, .9, .9), "table", "wares"),
            put(-2.35, -2.5, 0., (1.0, .6, 1.7), "store", "store"), put(0, BACK-.25, math.pi/2, (2.0, 1.02, .1), "floor", "aisle")]
    if name != "Trader":
        res.append(put(1.45 if name == "Divers" else -1.45, -.38, ANG["e" if name == "Divers" else "w"], (.6, .6, .6), "table", "foot"))
    if name == "Buyer":
        res.append(put(1.40, BACK+.25, math.pi/2, (.95, .9, .9), "table", "desk"))
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
    sol = [((x, y, -.2), (6.7, 6.8, .4), I3)]
    t = math.atan(1.3)
    L = 3.35/math.sin(t)
    for s in (-1, 1):       # the two leaning sides, and the back that leans in
        lean = np.array([[math.cos(t), 0, s*math.sin(t)], [0, 1, 0], [-s*math.sin(t), 0, math.cos(t)]])
        mid = np.array([s*1.36, BACK-.08, 1.75])
        sol.append((tuple([*(c+turn(mid[:2], a)), mid[2]]), (L, 3.3, .06), R @ lean))
    b = math.atan2(2.6, .95)
    lean = np.array([[1, 0, 0], [0, math.cos(b), math.sin(b)], [0, -math.sin(b), math.cos(b)]])
    sol.append((tuple([*(c+turn((0, BACK+1.98), a)), 1.35]), (3.2, 2.7, .06), R @ lean))
    for gx in np.arange(x-6, x+6.1, .75):
        for gy in np.arange(y-6, y+6.1, .75):
            if abs(gx-x) > 3.4 or abs(gy-y) > 3.4:
                sol.append(((gx, gy, h(gx, gy)-top-.05), (.75, .75, .1), I3))
    ar = c+turn((0, -2.9), a)
    rx, ry = abs(turn((3.3, 3.3), a))
    zone = dict(zone="A", lo=[x-rx, y-ry, 0.], hi=[x+rx, y+ry, 3.6], floor=round(4*rx*ry, 1), headroom=3.)
    face = c+turn((0, 1.), a)
    return dict(z0=top, zone=zone, reserves=res, solids=sol, arrival=[*ar.round(3).tolist(), 0., round(a, 4)], of=q["of"], about=q["about"], things=q["things"],
                step=[*(c+turn((0, -4.6), a)).tolist()], look=face, kind="home")


def fire():
    x, y, a, z = SEAT["the landing's cook fire"]
    z += .04       # its ground is made level
    res = [dict(role="hearth", id="fire", position=[x, y, 0., 0.], extent=[2.5, 1.6, .2], built=True)]

    sol = [((x, y, -.02), (1.5, 1.5, .24), I3), ((x-1.02, y, .45), (.34, .34, 1.35), I3), ((x+1.02, y, .45), (.34, .34, 1.35), I3)]
    for gx in np.arange(x-6, x+6.1, .75):
        for gy in np.arange(y-6, y+6.1, .75):
            sol.append(((gx, gy, -.05), (.75, .75, .1), I3))
    ALL = "everyone at Ysan"
    things = [it("seat-1", "bench", "seat", "carried over from the shed", ALL, at="fire", side="front", gap=.95, faces="it"),
              it("seat-2", "stool", "seat", "the mason's", MASON, at="seat-1", side="left", gap=.3, faces="same"),
              it("wood", "firewood", "store", "driftwood and offcuts of timber", ALL, at="fire", side="right", gap=.7),
              it("block", "chopping block", "station", "for the wood", ALL, at="wood", side="right", gap=.55),
              it("table", "small table", "table", "where the fish is cut up", ALL, at="fire", side="left", gap=.85, faces="it"),
              goods("table-top", "table", "kitchen", "fish, a knife, a bowl and salt", ALL, "some"),
              it("fish", "fish basket", "store", "the catch, before it is cut up", ALL, at="table", side="right", gap=.15),
              it("meal", "sack", "store", "meal from Tsonac", ALL, at="water", side="left", gap=.1),
              it("rack", "fish frame", "station", "fish split and dried for the days the boats stay in", ALL, at="seat-1", side="right", gap=.35),
              it("water", "wide jar", "store", "fresh water, from upriver", ALL, at="table", side="left", gap=.15)]
    return dict(z0=z, zone=dict(zone="A", lo=[x-3.4, y-4.0, 0.], hi=[x+3.2, y+4.2, 4.], floor=52., headroom=4.), reserves=res, solids=sol, arrival=[x+.2, y-3.6, 0., 0.],
                of=ALL, about="the cook fire of the landing, between the trader's tent and the highest pile", things=things, step=[x, y-5.6], look=np.array([x, y]), kind="works")


def shed():
    x, y, a, z = SEAT["the loading shed"]
    f = z+.08       # the ground under the roof is made level
    res = [dict(role="berth", id="mat", position=[x-1.35, y+1.05, 0., math.pi], extent=[2.1, .95, 1.], built=False),
           dict(role="floor", id="middle", position=[x, y, 0., 0.], extent=[2., 1.2, .1], built=False),
           dict(role="table", id="bench", position=[x+1.75, y+1.2, 0., math.pi], extent=[1.5, .9, .9], built=False),
           dict(role="store", id="load", position=[x+1.95, y-.40, 0., math.pi/2], extent=[1.4, .7, 1.], built=False)]
    sol = [((x+px, y+py, 1.1), (.26, .26, 2.9), I3) for px in (-2.6, 0, 2.6) for py in (-1.75, 1.75)]
    t = math.atan((3.95-2.35-.28)/1.75)
    for s in (-1, 1):
        lean = np.array([[1, 0, 0], [0, math.cos(-s*t), -math.sin(-s*t)], [0, math.sin(-s*t), math.cos(-s*t)]])
        sol.append(((x, y+s*1.3, 3.1), (6.6, 3.2, .2), lean))
    sol += [((x+q, y, 2.45), (.18, 4., .2), I3) for q in (-2.6, 0, 2.6)]
    for gx in np.arange(x-6, x+6.1, .75):
        for gy in np.arange(y-6, y+6.1, .75):
            sol.append(((gx, gy, -.05), (.75, .75, .1), I3))
    things = [pallet("mat", KEEPER, "the keeper's mat, in sight of the road and the jetty", "mat"),
              box("chest", "household chest", "household", 1, "what the keeper is paid to look after for other people", KEEPER, at="mat", side="left", gap=.12, faces="same"),
              it("bench", "work table", "table", "loads are roped and tied here", KEEPER, fills="bench"),
              goods("bench-top", "bench", "tools", "rope, a hammer, a chisel and a lantern", KEEPER, "some"),
              it("stool", "stool", "seat", "the keeper sits here most of the day", KEEPER, at="bench", side="front", gap=.1, slide=0),
              it("crate-1", "crate", "store", "iron tools, off the last boat", KEEPER, fills="load"),
              it("crate-2", "crate", "store", "cloth, off the same boat", KEEPER, at="crate-1", side="right", gap=.1),
              it("barrel", "store barrel", "container", "food for the boats' crews", KEEPER, at="crate-2", side="right", gap=.12),
              it("rope", "rope coil", "store", "slings for the shear legs", KEEPER, at="bench", side="right", gap=.15)]
    things[7].update(owner=KEEPER, contents="food", lock=0)
    return dict(z0=f, zone=dict(zone="A", lo=[x-2.9, y-2.1, 0.], hi=[x+2.9, y+2.1, 2.3], floor=24., headroom=2.3), reserves=res, solids=sol, arrival=[x-.9, y-2.0, 0., 0.],
                of=KEEPER, about="the loading shed: goods wait in it for a boat, and its keeper sleeps in it", things=things, step=[x-.9, y-4.2], look=np.array([x, y]), kind="store")


NAMES = dict(Trader="The stone-seller's deck", Buyer="The Thorn buyer's lodging", Burners="The lime-burner's tent", Divers="The divers' tent", Fire="The cook fire", Shed="The loading shed")


def main(want):
    made = {**{n: tent(n, q) for n, q in TENTS.items()}, "Fire": fire(), "Shed": shed()}
    spaces = []
    at = lambda p, z: [round(ANCHOR[0]+U*float(p[0]), 1), round(ANCHOR[1]+U*float(p[1]), 1), round(U*float(z), 1)]
    for n, q in made.items():
        z0, zn = q["z0"], q["zone"]
        ways = [at(q["step"], h(*q["step"])), at(q["arrival"][:2], z0+q["arrival"][2])]
        mid = at(q["look"], z0)
        spaces.append(dict(id=n, name=NAMES[n], use="yard", **{"for": q["about"]}, holder=q["of"], ground=round(z0*U, 1),
                           outline=[at(p, 0)[:2] for p in ((zn["lo"][0], zn["lo"][1]), (zn["hi"][0], zn["lo"][1]), (zn["hi"][0], zn["hi"][1]), (zn["lo"][0], zn["hi"][1]))],
                           ways_in=[dict(at=ways[1], **{"from": "the street"}, main=True)], ways=[dict(line=[ways[1], mid], wide=1.2, **{"for": "people"})],
                           pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=[*ways[0][:2], ways[0][2]+115], target=[*mid[:2], mid[2]+60])]))
        if want and n not in want:
            continue
        f = D/"outdoors"/n
        f.mkdir(parents=True, exist_ok=True)
        room = dict(shell=n, title=NAMES[n], outdoors=True, world=[ANCHOR[0], ANCHOR[1], round(z0*U, 1)], turn=0, operator=q["of"], arrival=q["arrival"],
                    doors=[dict(slot="the street", kind="way in", position=q["arrival"], arrival=q["arrival"])], checks={}, views={}, lights=[], reserves=q["reserves"], zones=[zn],
                    uses=[], serves=[], walls=[], people=[], built=dict(by="Argonian"))
        (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
        check.write_solids(f/"solids.json", q["solids"])
        (f/"furnish.json").write_text(json.dumps(dict(room=n, kind=q["kind"], about=q["about"], things=q["things"], left_free=[dict(id="open", at="zone:A", why="the way through")]), indent=1)+"\n")
        print("==", n)
        check.main([str(f), "--plan", str(D/"maps"/f"{n}.png")])
    spots = [("jetty-end", "stand", 32.4, 4.3, 1.25, -math.pi/2, "the outer end of the jetty"), ("cords", "stand", 29.8, 3.2, 1.25, math.pi/2, "the diver, by the rail of knotted cords")]
    (D/"spots.json").write_text(json.dumps([dict(id="ysan."+i, need="ysan", kind=k, at=at((x, y), z), turn=a, metres=[x, y, z], **{"for": f}) for i, k, x, y, z, a, f in spots], indent=1)+"\n")
    (D/"spaces.json").write_text(json.dumps(dict(spaces=spaces), indent=1)+"\n")


if __name__ == "__main__":
    main(sys.argv[1:])
