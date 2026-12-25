"""Teel-Fen's lived-in spaces, furnished by relation, and every spot that the quests and the people need. Writes draft/spaces.json, spots.json,
held.json, fires.json, reservations.json, lights.json, plants.json, occlusion.json and draft/outdoors/<space>/. After walk.py.

    python cities/teel-fen/yards.py [space ...]
"""
import json
import math
import sys

import numpy as np

import beast
import egg
import people
import plan
import sight
from plan import BEAST, BEAST_Z, GATE, HOUSE, KNEEL, REST, TREE, floor_house, ground
from spaces import D, I3, SEAT, Space, at, near, triangles, turn, write

HEEM, PAA, HUL, TAKERS = "Heem-Jasa", "Paa-shei", "Hulzeeth", "the sap-takers"
H = math.pi/2


def it(i, piece, role, why, user, **put):
    return dict(id=i, piece=piece, role=role, put=put, user=user, why=why)


def goods(i, on, kind, why, owner, amount="few"):
    return dict(id=i, role="goods", put={"on": on}, goods=kind, owner=owner, amount=amount, why=why)


def box(i, piece, contents, lock, why, owner, **put):
    return dict(id=i, piece=piece, role="container", put=put, owner=owner, contents=contents, lock=lock, why=why)


def house():
    """The inside of the egg: three beds round the wall, the chest and the table in the gaps between them."""
    S = Space(HOUSE[0], HOUSE[1], HOUSE[2], floor_house()+.03, (2.2, 2.2), 3.6)
    S.zone["lo"][1] -= 1.7       # there is no leaf to swing: the way in begins outside the shell
    S.sol += near(HOUSE[0], HOUSE[1], 4.2, S.z, ("Hearth",), 3.4, .10, .06)
    S.floor(4.4, 4.4)
    S.floor(1.3, 2.4, 0., 0, -3.0)
    for i, x, y, t in (("berth-n", 0, 1.475, math.pi), ("berth-w", -1.475, .10, -H), ("berth-e", 1.475, .10, H)):
        S.spot(i, "berth", x, y, t, (2.1, .95, 1.))
    S.spot("by-door-w", "chest", -1.12, -1.40, -H, (.75, .5, .6))
    S.spot("by-door-e", "table", 1.12, -1.38, H, (.55, .55, .6))
    S.spot("nook-w", "store", -1.36, 1.38, -H*1.5, (.45, .45, .6))
    S.spot("nook-e", "store", 1.36, 1.38, H*1.5, (.45, .45, .6))
    things = [dict(id="bed-heem", piece="sleeping pallet", role="bed", put={"fills": "berth-w"}, user=HEEM, must=True, why="by the doorway, so that she sees the tree when she wakes"),
              dict(id="bed-paa", piece="sleeping pallet", role="bed", put={"fills": "berth-e"}, user=PAA, must=True, why="nearest to the pot outside"),
              dict(id="bed-hul", piece="sleeping pallet", role="bed", put={"fills": "berth-n"}, user=HUL, must=True, why="furthest from the light: this one sleeps by day"),
              box("chest", "small chest", "household", 0, "what the three of them have, and nobody has ever tried the lid", HEEM, fills="by-door-w"),
              it("table", "saxhleel small table", "table", "low, so that one can eat sitting on a bed", PAA, fills="by-door-e"),
              it("clothes", "deep basket", "store", "a cloak for the fog, shared", HUL, fills="nook-w"),
              it("roots", "lidded basket", "store", "roots for the pot, out of the damp", PAA, fills="nook-e"),
              it("leaf", "drying elves ear", "dressing", "leaf from the minder's bench, dried where the damp cannot get at it", HEEM, over="nook-w", where=[.5, .5], foot=1.95),
              it("hung", "hanging basket", "dressing", "bread and roots, where nothing that crawls can reach", PAA, over="nook-e", where=[.5, .5], foot=1.95),
              it("hung-2", "drying frost mirriam", "dressing", "sweet leaf against the damp", HEEM, over="by-door-w", where=[.5, .5], foot=1.95),
              goods("table-top", "table", "kitchen", "a wooden bowl, a cup and a candle", PAA)]
    lamp = at("House", 0, .02, 3.88-.02)
    return dict(round=[S.p(2.1*math.cos(t), 2.1*math.sin(t)) for t in np.linspace(0, math.tau, 16, endpoint=False)]) | S.record(HEEM, "the inside of the egg: three beds round the wall and a fire of nobody's own outside", things, (0, -4.2), (0, -5.4), "home", (0, 0), free="the middle, where all three stand up in the morning",
                    people=[], fires=[dict(id="lamp", kind="lantern", at=[round(float(lamp[0]), 3), round(float(lamp[1]), 3), 3.25], width=.12, light=True, fixture="built in")], where="the tree")


def lip():
    """Under the fold of the shell: the cook's place."""
    hx, hy, _ = at("House", *egg.HEARTH)
    S = Space(hx, hy, HOUSE[2]-1.2, ground(hx, hy)+.02, (2.6, 2.6), 2.4)
    S.zone["lo"][0] -= 1.2
    S.zone["lo"][1] -= 1.2
    S.sol += near(hx, hy, 5., S.z, ("Hearth",), 2.3)
    S.floor(9., 9.)
    S.spot("fire", "light", 0, 0, math.pi, (1.45, 1.45, .14), built=True)
    things = [it("pot", "iron cooking pot", "station", "the one pot, always on", PAA, on="fire"),
              it("wood", "short firewood", "store", "dead sedge root and drift, cut short", PAA, at="fire", side="left", gap=.15),
              it("stool", "stool", "seat", "the cook's own", PAA, at="fire", side="right", gap=.5, faces="it"),
              it("water", "wide jar", "store", "creek water, left to clear", PAA, at="wood", side="front", gap=.15),
              it("basket", "lidded basket", "store", "dried fish", PAA, at="wood", side="back", gap=.12),
              it("hides", "hide frame", "store", "a hide on the stretch, out of the rain and in the smoke", PAA, at="stool", side="back", gap=1.0),
              it("sack", "tied sack", "store", "salt", PAA, at="stool", side="right", gap=.1)]
    b = [round(float(v), 3) for v in (hx, hy, .035)]
    return S.record(PAA, "the pot and the tanning rack under the egg's lip", things, (.6, -3.6), (1.2, -5.0), "works", (0, 0), free="round the fire",
                    people=[dict(who=PAA, at="stool", side="front", does="cooks")], fires=[dict(id="pot", kind="cook", at=b, width=.9, light=False, fixture="ARGTeelHearth", why="embers that glow: the lantern in the egg, 5.0 metres off, is the light here")], where="the tree")


def kneel():
    x, y, _ = KNEEL
    S = Space(x, y, KNEEL[2]+H, ground(x, y)+.02, (2.4, 2.4), 3.)
    S.sol += near(x, y, 4.5, S.z)
    S.floor(8., 8.)
    S.spot("mat", "floor", 0, 0, H, (2.0, 1.03, .05))
    S.spot("bench", "store", 0, 1.65, math.pi, (2.0, .85, .6))
    things = [it("mat", "rush rug", "dressing", "worn through in two places, a knee apart", HEEM, fills="mat"),
              it("bench", "saxhleel low sideboard", "table", "low enough to reach from the mat", HEEM, fills="bench"),
              goods("bench-top", "bench", "for sale", "mushrooms, herbs, a jar and a mortar", HEEM, "some"),
              it("fungus", "murk jar", "store", "swamp fungus in brine", HEEM, at="bench", side="left", gap=.1),
              it("paste", "murk jar", "store", "a remedy that has to stand for a month", HEEM, at="bench", side="right", gap=.1),
              it("moss", "deep basket", "store", "moss picked off the oldest ones", HEEM, at="paste", side="right", gap=.1),
              it("herbs", "narrow herb drying frame", "store", "roots and leaf hung to dry for the remedies", HEEM, at="fungus", side="left", gap=.15),
              goods("herb-row", "herbs", "for sale", "herbs in bunches and mushrooms laid to dry", HEEM, "some"),
              it("stool", "stool", "seat", "for whoever has come to buy, or to be taught", HEEM, at="mat", side="right", gap=.5, faces="it")]
    return S.record(HEEM, "the minder's kneel on the west side of the tree, and the low bench beside it", things, (-1.9, -1.2), (-3.2, -1.6), "works", (0, 0), free="before the mat, towards the tree", people=[dict(who=HEEM, at="mat", side="right", does="kneels, trades and teaches")], where="the tree")


def creek():
    """The bank by the forked rest. It falls to the water, so each thing stands where the ground is nearly level."""
    x, y, a = REST
    S = Space(x, y, a, ground(x, y)+.02, (4.9, 3.9), 3.)
    S.sol += near(x, y, 6., S.z)
    S.floor(15., 15.)
    q = lambda X, Y: turn((X-x, Y-y), -a)
    S.spot("rest", "top", 0, 0, 0., (1.9, .3, 1.1), built=True)
    S.spot("dry", "store", *q(63.3, 2.0), .5, (2.6, 2.7, 2.6))
    S.spot("post", "store", *q(65.3, 6.9), .9, (.55, .35, 1.2))
    S.spot("catch", "store", *q(65.6, 5.7), .2, (.6, .6, .5))
    things = [it("frame", "fish frame", "store", "eels split and hung in the wind", PAA, fills="dry"),
              it("net", "rope and net on a post", "store", "the short net, out of the mud", PAA, fills="post"),
              it("catch", "net basket", "store", "for eels, still wet", PAA, fills="catch"),
              it("basket", "fish basket", "store", "what is split and ready for the pot", PAA, at="frame", side="left", gap=.15),
              it("line", "rope coil", "store", "to come back along when the fog is down", PAA, at="net", side="right", gap=.12),
              it("bench", "short street bench", "seat", "where the net is mended", PAA, at="net", side="front", gap=1.15, faces="it"),
              it("bait", "deep basket", "store", "worms and offal for the lines, with a wet cloth over", PAA, at="bench", side="left", gap=.12)]
    return S.record(PAA, "the head of the creek, where the cook leaves the spears and dries the catch", things, (0, -1.9), (0, -4.6), "ring", (0, 0), free="the bank", people=[dict(who=PAA, at="catch", side="front", does="spears fish")], where="the tree")


def body_north():
    """Inside the crocodile, behind the stump of its neck: what was taken out of the tree."""
    x, y, _ = at("Beast", 0, 6.9)
    S = Space(x, y, 0., BEAST_Z+.02, (2.0, 2.9), 3.)
    S.sol += near(x, y, 4.5, S.z, (), 3., .15, .10)
    S.floor(9., 9.)
    S.spot("crate", "store", .40, .75, H, (.7, .5, .4))
    S.spot("jars", "store", .50, -.30, H, (.35, .35, .4))
    S.spot("wall-s", "store", .66, -2.05, H, (.95, .42, .8))
    S.spot("wall-n", "store", .22, 1.75, H, (.5, .45, .7))
    things = [it("crate", "crate", "store", "turned over for a table", TAKERS, fills="crate"),
              it("jar-1", "murk jar", "store", "one of five, stopped with clay", TAKERS, fills="jars"),
              it("jar-2", "murk jar", "store", "one of five", TAKERS, at="jar-1", side="right", gap=.08), it("jar-3", "murk jar", "store", "one of five", TAKERS, at="jar-1", side="front", gap=.08),
              it("jar-4", "murk jar", "store", "one of five", TAKERS, at="jar-2", side="right", gap=.10),
              it("crates", "stack of crates", "store", "straw-packed, for carrying the jars away", TAKERS, fills="wall-s"),
              it("meal", "tied sack", "store", "the straw that is left", TAKERS, fills="wall-n")]
    lamp = at("Beast", .1, 6.2, 0)
    return S.record(TAKERS, "the north end of the hollow body, by the hole where a neck would be", things, (0, 2.6), (0, 5.4), "store", (0, 0), free="the way from the round hole down the body",
                    fires=[dict(id="lamp", kind="lantern", at=[lamp[0], lamp[1], 2.35], width=.12, light=True, fixture="lantern")], where="the round hole")


THREE = dict(sit=(-3.3, -5.4), stand=(-5.2, -4.6), sleep=(-3.0, -2.6))
MAT = (.45, -5.4)


def body_south():
    """Among the legs, at the south end: where the three keep out of the wind."""
    x, y, _ = at("Beast", -1.6, -5.0)
    S = Space(x, y, -H, BEAST_Z+.02, (3.4, 2.9), 3.)
    S.sol += near(x, y, 5., S.z, (), 3., .15, .10)
    S.floor(11., 11.)
    q = lambda u, v: turn((BEAST[0]+u-x, BEAST[1]+v-y), H)
    S.spot("mat-1", "floor", *q(*MAT), 0., (1.0, 2.0, .05), built=True)
    S.spot("mat-2", "floor", *q(*THREE["sleep"]), H, (1.0, 2.0, .05), built=True)
    S.spot("seat", "seat", *q(*THREE["sit"]), 0., (.5, .5, .5))
    S.spot("wall", "store", *q(.25, -4.7), H, (1.8, .4, 1.9))
    S.spot("wall-2", "store", *q(.72, -3.2), H, (.95, .42, .8))
    things = [it("line", "drying line between posts", "store", "wet clothes, strung along the ribs", TAKERS, fills="wall"),
              it("crates", "stack of crates", "store", "empty ones, for the next jars", TAKERS, fills="wall-2"),
              it("stool", "stool", "seat", "brought here by one who does not like the mud", TAKERS, fills="seat"),
              it("sack", "tied sack", "store", "meal and dried fish for a week", TAKERS, at="mat-1", side="left", gap=.35)]
    return S.record(TAKERS, "the south end of the hollow body, in among the legs", things, (-1.2, -2.9), (-1.2, -5.), "ring", (0, 0), free="room to stand and be seen", people=[dict(who=TAKERS, at="stool", side="front", does="sits")], where="the open side between the legs")


NAMES = dict(Egg="The egg", Lip="Under the lip", Kneel="The kneel", Creek="The creek's head", BodyNorth="Inside the body, by the round hole", BodySouth="Among the legs")
MAKE = dict(Egg=house, Lip=lip, Kneel=kneel, Creek=creek, BodyNorth=body_north, BodySouth=body_south)


def top_of(k, high=.10):
    """The crown of a figure's head: the middle of what stands within `high` of its highest skin, horns left out."""
    i = [r[0] for r in plan.seated()].index(k)
    P = triangles(i).reshape(-1, 3)
    x, y, a, z = SEAT[k]
    Q = P[np.hypot(P[:, 0]-x, P[:, 1]-y) < .30]
    h = np.sort(Q[:, 2])[-max(8, len(Q)//60)]
    return Q[abs(Q[:, 2]-h) < high].mean(0), a


def best_vision():
    """The point east of the tree from which the tree, the line and the beast's back come into one look."""
    i = [r[0] for r in plan.seated()].index("Beast")
    F = np.array([(r[1], r[2], r[4]+1.4) for r in plan.seated() if r[0].startswith("Figure")])
    out = []
    for x in np.arange(56, 76, 2.):
        for y in np.arange(-24, 34, 2.):
            z = ground(x, y)
            if z < .6 or math.hypot(x-TREE[0], y-TREE[1]) < 11 or math.hypot(x-HOUSE[0], y-HOUSE[1]) < 7:
                continue
            b = math.atan2(BEAST[1]-y, BEAST[0]-x)
            off = [math.degrees(math.remainder(math.atan2(v-y, u-x)-b, math.tau)) for u, v in ((TREE[0], TREE[1]), (50, -2.2))]
            if max(map(abs, off)) > 40:
                continue
            e = np.array([x, y, z+sight.EYE])
            s = 2*sight.share(e, i)+sight.clear(e[None], F).mean()+.5*sight.share(e, 0)
            out.append((s, x, y, z, b, max(map(abs, off))))
    s, x, y, z, b, o = max(out)
    print(f"vision {x:.0f}, {y:.0f}: score {s:.2f}, the tree {o:.0f} degrees off the beast")
    return x, y, z, b-math.radians(0)


def spots(made):
    """(id, kind, x, y, z, the way it faces with the clock from north, what for, more)"""
    S_, N_, E_, W_ = math.pi, 0., H, -H
    g = lambda x, y: (float(x), float(y), ground(x, y))
    b = lambda x, y, z=0.: tuple(map(float, at("Beast", x, y, z)))
    way = lambda x0, y0, x1, y1: math.atan2(x1-x0, y1-y0)       # the clock from one point to another
    f = lambda n, i: next(t["pose"] for t in json.loads((D/"outdoors"/n/"furnish.json").read_text())["things"] if t["id"] == i)
    bed = lambda i, who: (f"bed.{who}", "bed", *f("Egg", i)[:2], made["Egg"]["z0"], -f("Egg", i)[3], f"{who}'s bed in the egg", {})
    x0, y0, a0 = TREE
    cut = 1.75
    kx, ky = made["Kneel"]["S"](0, 0)
    vx, vy, vz, vb = best_vision()
    crate = f("BodyNorth", "crate")
    LX, LY, LA, LZ = SEAT["Last"]
    W = json.loads((D/"walk.json").read_text())["line"]
    bow = (-148., -43.)
    mid = [b(*THREE[k]) for k in ("sit", "stand", "sleep")]
    eye = (*bow, ground(*bow)+1.2)
    seen = [bool(sight.clear(eye, (m[0], m[1], m[2]+h))[0]) for m, h in zip(mid, (.9, 1.3, .35))]
    if not all(seen):
        raise SystemExit(f"bow.sedge does not see all three: {seen}")
    hat, _ = top_of("Figure12b")
    neck, na = top_of("Figure11a")
    bx, by, ba, bz = SEAT["Figure09c"]
    feet = np.array([bx, by])+turn((0, .62), ba)
    out = [
        ("arrive.road", "stand", *g(41, 14), way(41, 14, 47, 3), "on the road's side: the tree, the egg and the near figures together", {}),
        ("tree.hist", "tree", x0, y0, ground(x0, y0), a0, "the game's own young Hist stands here, sick, healed or dead, with its sap pool, eggs and nests; turn 1.2 radians as our records give it", dict(ours="held")),
        ("thing.mn03.sealed-scar", "thing", x0+cut, y0-.25, ground(x0, y0)+1.4, E_, "low on the tree's east side over the pool, 1.4 metres up: the cut closed over with grey paste", {}),
        ("stand.sealed-scar", "stand", *g(x0+6.4, y0-.6), W_, "clear ground for one to stand and look at the cut over the pool", {}),
        ("npc.mn.heem-jasa", "kneel", float(kx), float(ky), ground(kx, ky), way(kx, ky, x0, y0), "her kneel on the tree's west side, on a mat; she trades and teaches here from morning to dusk", {}),
        bed("bed-heem", "heem-jasa"), bed("bed-hul", "hulzeeth"), bed("bed-paa", "paa-shei"),
        ("work.paa-shei", "stand", *made["Lip"]["S"](0, -1.15), ground(*made["Lip"]["S"](0, -1.15)), -(HOUSE[2]-1.2), "Paa-shei at the pot under the egg's lip", {}),
        ("work.spears", "stand", *made["Creek"]["S"](0, -.9), ground(*made["Creek"]["S"](0, -.9)), -REST[2], "Paa-shei at the spear rest at the creek's head", {}),
        ("thing.spears", "thing", REST[0], REST[1], ground(*REST[:2])+1.08, -REST[2], "three held fish spears lean on the forked rest", dict(ours="held")),
        ("figure.last", "switch", LX, LY, LZ, -LA, "the last figure, her face still smooth: on until the tree is healed", dict(key="ARGTeelLast", on=True)),
        ("figure.last.faced", "switch", LX, LY, LZ, -LA, "the same figure with her face, in the same place and pose: off until the tree is healed", dict(key="ARGTeelLastFaced", on=False)),
        ("vision", "view", vx, vy, vz, math.pi/2-vb, "the tree, the wooden people and the beast's back in one look", dict(bearing=round(math.degrees(math.pi/2-vb) % 360, 1), eye=sight.EYE)),
        ("npc.mn03.sap-taker-1", "sit", *mid[0], S_, "one sits among the legs at the south end, back to the north end", dict(seat=.445)),
        ("npc.mn03.sap-taker-2", "stand", *mid[1], S_+H/2, "one stands facing south-west, back to the north end", {}),
        ("npc.mn03.sap-taker-3", "sleep", *b(*THREE["sleep"]), E_, "one is asleep on a mat, head to the hollow", {}),
        ("thing.mn.unbound-note", "thing", crate[0]-.08, crate[1]+.10, BEAST_Z+.02+.33, W_, "on the crate at the north end inside the body", dict(ours="held")),
        ("thing.mn.sap-jar", "thing", crate[0]-.55, crate[1]-.30, BEAST_Z+.02, W_, "beside the crate, with four more clay jars", dict(ours="held")),
        ("way.neck", "way", *b(.1, 11.4), S_, "the quiet way in: the round hole at the north end, a person's step from the ground, beside the crate", dict(wide=2.2, high=2.2)),
        ("way.legs", "way", *b(-2.6, -4.6), E_, "the open way in, between the first leg and the middle one", dict(wide=5.4, high=2.4)),
        ("way.legs.north", "way", *b(-2.6, 2.8), E_, "the open way in, between the middle leg and the last", dict(wide=5.4, high=2.4)),
        ("bow.sedge", "stand", *g(*bow), way(*bow, mid[1][0], mid[1][1]), "the archer's way: the rising ground south of the beast, from which all three are seen", dict(wants="tall sedge, 1.2 to 1.5 metres, 7 by 4 metres round this point: our side's plants")),
        ("way.south-east", "way", *g(57, -2), way(57, -2, 88, -40), "clear ground from the tree south-east round the creek's head", dict(line=[plan.world(*g(*p)) for p in ((57, -2), (64, -9), (76, -16), (84, -28), (88, -42))], wide=3.)),
        ("walk.line", "way", *W[-1], W_, "Hulzeeth's walk along the south side of the line to the last post, clear of every arm", dict(line=[plan.world(*p) for p in W[::-1][::4]+[W[0]]], wide=1.5, high=2.1)),
        ("walk.line.end", "stand", *W[0], way(W[0][0], W[0][1], *BEAST[:2]), "the last post: the walk ends here and turns back", {}),
        ("walk.minder", "way", *g(43.6, 8.), way(43.6, 8., *at("House", 0, -4.)[:2]), "from the kneel to the bed in the egg", dict(line=[plan.world(*g(*p)) for p in ((kx, ky+1.2), (44.0, 11.5), at("House", 0, -4.2)[:2], at("House", 0, -2.2)[:2])], wide=1.5)),
        ("way.slump", "way", GATE[0], GATE[1]-plan.LONG-.4, ground(GATE[0], GATE[1]-plan.LONG-.4), N_, "the slope down to the dark between two roots", dict(wide=1.5)),
        ("loved.hat", "thing", *map(float, hat), -SEAT["Figure12b"][2], "a straw hat on the head of one who is nearly right", dict(ours="held", on="Figure12b")),
        ("loved.scarf", "thing", float(neck[0]), float(neck[1]), float(neck[2])-.24, -na, "a scarf round the neck of the child", dict(ours="held", on="Figure11a")),
        ("loved.bowl", "thing", *g(*feet), 0., "a wooden bowl at the feet of the one whose face is on the chest", dict(ours="held", on="Figure09c")),
        ("loved.lantern", "thing", *g(W[0][0]+.5, W[0][1]-.7), 0., "Hulzeeth's second lantern, left at the last post and unlit by day", dict(ours="held")),
    ]
    return out


def held(made):
    """The held pieces that stand with ours and are no furniture: (what, base, kind, x, y, z, turn from above, why)."""
    b = lambda x, y, z=0.: at("Beast", x, y, z+.02)
    lamp, roped = "King of the Murkmire.esp:0CC2AD", "ArgonianLakeHouse.esl:00000D"
    x, y, z = at("House", 0, .02, 0)
    rows = [("lamp egg", lamp, "clutter", x, y, floor_house()+3.88-.755, HOUSE[2], "a lantern hung from the root that crosses under the smoke hole"),
            ("lamp body", roped, "clutter", *b(.1, 6.2)[:2], BEAST_Z+LAMP_TOP-2.246, 0., "the light inside the hollow body: a lantern on a rope from the root overhead"),
            ("knapsack", "Dragonborn.esm:039F87", "container", *b(.75, 8.45), .4, "a pack leant beside the crate"),
            ("mat one", "CampNewZainab.esp:000036", "furniture", *b(*MAT), 0., "a plain cloth sleeping mat"),
            ("mat two", "CampNewZainab.esp:000036", "furniture", *b(*THREE["sleep"]), H, "a plain cloth sleeping mat, slept on")]
    out = []
    for what, base, kind, x, y, z, a, why in rows:
        i = "teel-fen."+"".join(c for c in what.upper() if c.isalnum())+"PLACE"
        out.append(dict(op="ref.add", space="exterior", call="fault", ref=dict(id=i, base=base, kind=kind, pos=plan.world(x, y, z), rot=[0., 0., round(-a % math.tau, 5)], scale=1., layer="place", flags=[], seat=dict(mode="free", dz=0.), why=why, tier="AGENT_INVENTED")))
    return out


def roof(x, y):
    """The height over the beast's floor of what is overhead at a point inside it."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s = rs.EmbreeScene()
    i = [r[0] for r in plan.seated()].index("Beast")
    TriangleMesh(s, triangles(i).astype("f4"))
    p = at("Beast", x, y, 1.)
    return 1+float(s.run(np.array([p], "f4"), np.array([[0, 0, 1.]], "f4"), query="DISTANCE")[0])


LAMP_TOP = roof(.1, 6.2)-.01


def main(want):
    made = {n: f() for n, f in MAKE.items()}
    old = {s["id"]: s for s in json.loads((D/"spaces.json").read_text())["spaces"]} if (D/"spaces.json").exists() else {}
    rows = [write(n, NAMES[n], q) if not want or n in want else old[n] for n, q in made.items()]
    put = lambda k, v: (D/k).write_text(json.dumps(v, indent=1)+"\n")
    put("spaces.json", dict(spaces=rows))
    if want:
        return
    inside = json.loads((D/"rooms"/"RoomOfHands"/"spots.json").read_text()) if (D/"rooms"/"RoomOfHands"/"spots.json").exists() else []
    put("spots.json", [dict(id=i, need="teel-fen", kind=k, at=plan.world(x, y, z), turn=round(math.remainder(a, math.tau), 4), metres=[round(float(v), 3) for v in (x, y, z)], **{"for": t}, **m) for i, k, x, y, z, a, t, m in spots(made)]+inside)
    put("held.json", held(made))
    fires = []
    for n, q in made.items():
        for r in q["fires"]:
            r = {**r, "id": f"teel-fen/{n}/{r['id']}", "at": plan.world(r["at"][0], r["at"][1], q["z0"]+r["at"][2])}
            if "light_at" in r:
                r["light_at"] = plan.world(r["light_at"][0], r["light_at"][1], q["z0"]+r["light_at"][2])
            fires.append(r)
    x, y, _ = at("House", 0, 0)
    fires.append(dict(kind="smoke", at=plan.world(x, y, floor_house()+4.75), light=False, why="smoke from the cook's fire finds its way in and goes out at the top", fixture="built in", id="teel-fen/Egg/smoke"))
    put("fires.json", fires)
    x, y, a = TREE
    z = ground(x, y)
    put("reservations.json", [dict(id="teel-fen/tree", role="hist", pos=plan.world(x, y, z), turn=a, radius=round(6*70.), height=round(8.5*70), what="the game's own young Hist in its three forms: our side stands it here; nothing of the kit is within 6 metres of its middle"),
                              dict(id="teel-fen/pool", role="hist pool", pos=plan.world(x+2.2, y-2.2, z), turn=0, radius=round(3.*70), height=70, what="its sap pool, eggs and nests, on the south and east of its roots"),
                              dict(id="teel-fen/hands/body", role="held body", space="RoomOfHands", spot="body.wall", what="a held body in held clothes and boots, set by our side at body.wall")])
    for k in ("lights.json", "occlusion.json"):          # plants.json is grow.py's
        put(k, [])


if __name__ == "__main__":
    main(sys.argv[1:])
