"""python cities/coldbrine/spaces.py [name ...]     Every space people live or work in, furnished by relation, both places: the mine and three rooms; the yard, the pans, the
hollow, the older shaft's mouth; the wardens' house and the ground by the bar. Writes draft/rooms/<room>/, draft/outdoors/<space>/, spaces.json, held.json, fires.json,
interactions.json, water.json, plants.json, lights.json and reservations.json of each place. Seconds."""
import contextlib
import hashlib
import io
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import inside
import joinery
import land
import mine
import mine_room
import models
import rooms
from furnishing import H, HERE, PLACE, U, Space, box, boxed, check, goods, it, pallet, site, spin, turn, world, write
from land import ground

import house  # noqa: E402  models.py has put its folder on the path

OVER, HANDS, DIG, WARD, ALL, NEE = "the overseer", "the hired hands", "the diggers", "the wardens", "whoever passes", "Neeja"
PRE = dict(coldbrine="ARGCb", marshgate="ARGMg")
r3 = lambda q: [round(float(v), 3) for v in q]


# ---------------------------------------------------------------- the rooms
def ref(room, key, x, y, a, z, slot=None):
    name = hashlib.sha1(f"{room} {key} {round(float(x), 1)} {round(float(y), 1)}".encode()).hexdigest()[:16]
    return dict(id="coldbrine/"+name, mesh="ARGCb"+key, type="DOOR" if slot else "STAT", slot=slot, position=[round(float(v)*U, 3) for v in (x, y, z)], yaw=round(-float(a), 5), scale=1., section=f"coldbrine/{room}")


def res(i, role, x, y, a, size, z=0., built=False):
    return dict(id=i, role=role, position=[*r3((x, y, z)), round(a, 4)], extent=list(size), built=built)


def hold(i, want, x, y, z, a, why, **k):
    return dict(id=i, **({"piece": want[1:]} if want.startswith("=") else {"want": want}), at=r3((x, y, z)), turn=round(a, 4), why=why, **k)


def bed_spot(room):
    return [res(k, "berth", *p[:2], a, (2.05, .92, 1.), p[2]) for k, (r, kind, p, a, _) in inside.ROWS.items() if r == room and kind == "bed"]


def indoors(name, title, about, M, placed, slots, doors, arrival, bounds, zones, reserves, held, fires, lights, ambient, views, things, kind, whose, free, left=(), lives=(), people=(), uses=(), gives=None, extra=None):
    S = [q for k, x, y, a, z in placed for q in boxed(M[k], (x, y, z), a)]
    refs = [ref(name, k, x, y, a, z, slots.get(k)) for k, x, y, a, z in placed]
    refs += [ref(name, "Dark", *d["position"][:2], d["position"][3], d["position"][2], d["slot"]) for d in doors if d["base"] == "ARGCbDark"]
    amb = {k: list(v) for k, v in zip(("up", "down", "sides"), ambient)}
    room = dict(shell=name, slot=f"coldbrine/{name}", title=title, turn=0, about=about, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", ambient=amb, built={"for": whose, "by": "Dunmer", "holder": whose, "sleeps": sum(r["role"] == "berth" for r in reserves)},
                gives=gives or {}, lives=list(lives), operator=whose, arrival=arrival, doors=doors, bounds=dict(lo=r3(bounds[0]), hi=r3(bounds[1])), zones=zones, checks={}, routes={}, views={k: [list(map(float, v[0])), list(map(float, v[1])), v[2]] for k, v in views.items() if k != "plan"},
                uses=list(uses), serves=[], reserves=reserves, spots=inside.of(name), held=held, walls=[], windows=[], plants=[], fires=fires,
                lights=[dict(kind="daylight" if not str(q["id"]).startswith(("nine", "lair", "pool")) else "glow", id=q["id"], at=r3(q["at"]), radius=q["radius"], strength=round(q["watts"]/300, 2), colour=list(q["colour"]), shadow=bool(q.get("shadow")), fixture=q["fixture"]) for q in lights],
                mostLightsAtOneSpot=5, people=list(people), faults=[], refs=refs, cost=dict(triangles=sum(M[k].count for k, *_ in placed), draws=sum(len(M[k].merged()) for k, *_ in placed), placed=len(refs), models=len({k for k, *_ in placed}), solids=len(S)), **(extra or {}))
    d = HERE/"draft"/"rooms"/name
    furnish = dict(room=name, kind=kind, about=about, things=things, **({"fixed": {"ARGCbPanHouseDoor": "a door on its hinges", **{"ARGCb"+k: "six boiling pans riveted over their fire banks" for k in M if k != "PanHouseDoor"}}} if name == "PanHouse" else {}), left_free=[dict(id="open", at="zone:A", why=free), *left])
    d.mkdir(parents=True, exist_ok=True)
    T = np.concatenate([np.concatenate([r[0] for rows in M[k].parts.values() for r in rows]).reshape(-1, 3) @ spin(a).T+(x, y, z) for k, x, y, a, z in placed]).reshape(-1, 3, 3).astype("f4")
    np.save(d/"shell.npy", T)
    write(d, room, furnish, S, name)
    own = [(t["id"], joinery.MADE[t["piece"]][1], joinery.model(t["piece"]), t["pose"]) for t in json.loads((d/"furnish.json").read_text())["things"] if t.get("piece") in joinery.MADE and t.get("pose")]
    room["refs"] += [{**ref(name, k, p[0], p[1], p[3], p[2]), "thing": i} for i, k, _, p in own]        # what the kit has made stands where the furnishing row puts it
    room["cost"] = {k: v+sum(q) for (k, v), q in zip(room["cost"].items(), ([m.count for _, _, m, _ in own], [len(m.merged()) for _, _, m, _ in own], [1 for _ in own], [1 for _ in {k for _, k, *_ in own}], [len(m.boxes)+len(m.hulls) for _, _, m, _ in own]))}
    (d/"room.json").write_text(json.dumps(room, indent=1)+"\n")


def _whole(room):
    M = rooms.meshes(room)
    return M, rooms.placed(room, M)


def door(slot, base, partner, p, arr, w, h, says, leaves=1, kind="entry"):
    return dict(slot=slot, base=base, kind=kind, leaves=leaves, partner=partner, position=[*r3(p[:3]), round(p[3], 4)], arrival=[*r3(arr[:3]), round(arr[3], 4)], clear=[w, h], says=says)


def in_out(room):
    """A room's one door: its slot row, and where one comes in."""
    k, (side, x, w, h), Y = rooms.LEAF[room]
    a = math.pi if side > 0 else 0.                         # looking in
    return door(f"coldbrine/{room.lower()}/in", "ARGCb"+k, f"coldbrine/{room.lower()}", (x, side*(Y+.03), 0., a), (x, side*(Y-1.0), 0., a), w, h, "out to the yard")


def pan_house():
    X, Y = rooms.P_X, rooms.P_Y
    D = in_out("PanHouse")
    q = rooms.models("PanHouse")
    x0, x1, z = rooms.LOFT
    R = [*bed_spot("PanHouse"), res("bags", "store", 5.78, 2.95, math.pi, (1.6, .7, 1.1)), res("under", "store", -8.3, 1.6, -H, (1.7, .8, 1.2)), res("under-2", "store", -8.45, -.6, -H, (1.2, .7, 1.2)), res("wood", "store", -6.55, 2.95, math.pi, (1.1, .6, .8)), res("wood-2", "store", -6.55, -.2, 0., (.7, .5, .6)),
         res("rack", "store", .075, -2.985, 0., (2.05, .84, 1.7)), res("bench", "station", 2.275, -3.02, 0., (1.95, .74, 1.1)), res("bin", "store", 8.50, 1.10, H, (2.02, .90, 1.3)), res("vat", "store", 8.28, 2.86, math.pi, (1.14, 1.26, 1.05)),
         res("tubs", "store", -2.18, 3.06, math.pi, (1.96, .60, .6)), res("tubs-2", "store", 2.27, 3.06, math.pi, (1.96, .60, .6)), res("crib", "store", .20, 3.08, math.pi, (1.42, .64, 1.3)), res("table", "table", -6.30, -2.94, 0., (.95, .95, .95)), res("cart", "store", 4.15, -3.08, 0., (1.5, .5, .8)), res("casks", "store", -8.68, -2.22, -H, (1.2, .5, .8)),
         res("chest-1", "chest", -6.75, 2.72, math.pi, (.8, .55, .6), z), res("chest-2", "chest", -6.12, .35, H, (.8, .55, .6), z), res("trough", "station", 8.15, -1.2, H, (2.4, .68, .5), built=True)]
    things = [pallet("bed-1", HANDS, "nearest the stair: this one gets up to feed the fires", "hands.bed-1"), pallet("bed-2", HANDS, "over the warm end", "hands.bed-2"),
              box("chest-1", "small chest", "household", 0, "a clean shirt, a knife, wages in a sock", HANDS, fills="chest-1"), box("chest-2", "small chest", "household", 1, "the other's, and it is locked against the first", HANDS, fills="chest-2"),
              it("bags", "tied sack", "store", "dry salt, tied, for the cart", OVER, fills="bags"), it("bags-2", "tied sack", "store", "the same", OVER, at="bags", side="left", gap=.06), it("bags-3", "tied sack", "store", "the same", OVER, at="bags", side="right", gap=.07),
              it("cask", "store barrel", "store", "fine white salt, for a table", OVER, fills="under"), it("cask-2", "store barrel", "store", "grey salt, for fish", OVER, at="cask", side="left", gap=.08), it("cask-3", "store barrel", "store", "empty", OVER, fills="under-2"),
              it("wood", "firewood", "store", "mangrove, cut to the trench's length", HANDS, fills="wood"), it("wood-2", "firewood", "store", "the night's share, by the fifth fire", HANDS, at="wood", side="front", gap=.10), it("basket", "deep basket", "store", "wet salt is carried in it from pan to shelf", HANDS, at="trough", side="front", gap=.25, slide=-.6),
              it("basket-2", "wide basket", "store", "the same", HANDS, at="basket", side="left", gap=.1), it("jar", "wide jar", "store", "water to drink: nobody forgets it twice", HANDS, at="cask-3", side="left", gap=.12), it("stool", "stool", "seat", "for whoever has the night fires", HANDS, fills="wood-2"),
              it("pegs", "cloak pegs", "dressing", "two coats stiff with salt", HANDS, hung="w", height=1.35, along=.5, **{"in": "zone:L"}), it("rug", "rush rug", "dressing", "from home", HANDS, at="bed-1", side="front", gap=.12), it("loft-basket", "lidded basket", "store", "bread and dried fish, off the floor for the rats", HANDS, at="chest-2", side="left", gap=.1),
              goods("cask-top", "cask", "stores", "a heap of the fine salt, and the ladle that it is tasted from", OVER, "salt|ladle"), goods("cask-top-3", "cask-3", "household", "bread and a cup: whoever has the fires eats standing", HANDS, "bread|beaker|bowl"),
              goods("chest-top-1", "chest-1", "household", "a candle, a boot that wants mending", HANDS, "candle|boot"), goods("chest-top-2", "chest-2", "household", "a flute, a dish and a heel of bread", HANDS, "flute|bowl|bread"),
              it("rack", "coldbrine draining rack", "store", "wet salt from the pans hangs here two days in cones of cane, and the bitter water runs off along the gutters", OVER, fills="rack"),
              it("bench", "coldbrine packing bench", "table", "dry salt is pressed in moulds and sacked here, by the door and the light of it", OVER, fills="bench"), goods("bench-top", "bench", "tools", "a mallet to knock the moulds out, a bowl to fill sacks with and a block that broke", HANDS, "hammer|bowl|salt|rag", "some"),
              it("bin", "coldbrine salt bin", "store", "what is dry waits loose for the bench: grey on one side, fine on the other", OVER, fills="bin"), it("vat", "coldbrine settling vat", "store", "brine from the trough stands a day here and drops its mud before it is boiled", OVER, fills="vat"),
              it("tubs", "coldbrine tub row", "store", "under the drying shelf: what falls from it falls in salt", HANDS, fills="tubs"), it("tubs-2", "coldbrine tub row", "store", "the same, by the east pans", HANDS, fills="tubs-2"), it("crib", "coldbrine fuel crib", "store", "one night's mangrove for six fires, dry between the two stacks", HANDS, fills="crib"),
              it("table", "small table", "table", "where the two eat, under their own floor and out of the steam", HANDS, fills="table"), it("seat", "stool", "seat", "the other one sits on the stair", HANDS, at="table", side="right", gap=.06), goods("table-top", "table", "household", "two bowls, bread, and a cup with salt in the bottom of it", HANDS, "bowl|bread|beaker|candle", "some"),
              it("cart", "handcart on its legs", "store", "takes sacks from the bench to the yard", HANDS, fills="cart"), it("casks", "stack of small casks", "store", "headed and marked: the cart takes these", OVER, fills="casks"), goods("tools", None, "tools", "buckets, and a shovel white to the grip", HANDS, "bucket|shovel|broom", "some", against="s", along=1., wide=1.0, **{"in": "zone:A"}), it("sack-n", "tied sack", "store", "ash, for the road", HANDS, at="wood", side="right", gap=.08)]
    held = [hold("rake", "a long-handled rake or hoe, leaning", 7.55, -3.25, 0., math.pi, "skims the pans"), hold("bucket-1", "an iron-bound wooden bucket", 7.4, -1.9, 0., .4, "brine from the shaft"), hold("bucket-2", "an iron-bound wooden bucket", 7.5, -.6, 0., 1.4, "the other of the pair"), hold("skimmer", "a ladle or iron skimmer", -.3, -.95, .90, .3, "on the rim of the third pan")]
    indoors("PanHouse", "The pan-house", "six iron pans over their fires in one long tarred house, steam in the reed, and two hands asleep over the warm end", *_whole("PanHouse"), {"PanHouseDoor": D["slot"]}, [D], D["arrival"],
            ((-X, -Y, -.2), (X, Y, 5.6)), [dict(zone="A", lo=[-X, -Y, 0.], hi=[X, Y, 3.], floor=round(4*X*Y, 1), headroom=2.4), dict(zone="L", lo=[x0, -Y+1.12, z], hi=[x1, Y, 5.], floor=round((x1-x0)*(2*Y-1.12), 1), headroom=2.4)], R, held, q["fires"], rooms.LIGHTS["PanHouse"], rooms.AMBIENT["PanHouse"], rooms.VIEWS["PanHouse"],
            things, "works", OVER, "the stokers' way before the fires, and the rakers' behind", lives=[dict(who=HANDS, use="sleep", at="hands.bed-1"), dict(who=HANDS, use="sleep", at="hands.bed-2")], people=[dict(who=DIG, spot="works.3", does="stirs a boiling pan"), dict(who=DIG, spot="works.4", does="scrapes a pan that has boiled dry")],
            left=[dict(id="wall-"+s, at="zone:A", wall=s, why=w) for s, w in (("n", "the built drying shelves over the tubs, the crib and the two stacks have its length"), ("s", "the rack, the bench, the stair and the door have it"), ("e", "the bin and the vat"), ("w", "casks for the road, under the loft"))]+[dict(id="loft-"+s, at="zone:L", wall=s, why="the roof comes down to it") for s in "nsew"],
            gives=dict(who=HANDS, before="a warm door at night", use="work", open="by day", lock="none", gives=[dict(kind="treasure", what="the second hand's locked chest", new=False, at=["chest-2"]), dict(kind="goods", what="fine salt", new=False, at=["cask"])], why="cities/coldbrine/BRIEF.md", made=""))


def hut():
    X, Y = rooms.H_X, rooms.H_Y
    D = in_out("Hut")
    q = rooms.models("Hut")
    sx, sy = rooms.STOVE
    R = [res("overseer.bed", "berth", 1.27, -1.10, 0., (2.70, 1.70, 1.5)), res("board", "top", (-X-.55)/2, -Y+.30, 0., (X-.60, .54, .7), .79, True), res("shelf", "top", (-X-.60)/2, -Y+.16, 0., (X-.85, .24, .5), 1.64, True), res("chest", "chest", -X+.42, 1.12, -H, (1.12, .70, .7)), res("wood", "store", X-.42, 1.55, H, (.7, .5, .5)),
         res("urn", "store", .55, Y-.46, math.pi, (.76, .76, 1.1)), res("chair", "seat", -1.95, -1.26, math.pi, (.7, .7, 1.3)), res("stove", "hearth", sx, sy, H, (1.2, 1.16, 1.1), built=True)]
    things = [dict(id="bed", piece="dunmer bed", role="bed", put={"fills": "overseer.bed", "head": "left"}, user=OVER, must=True, why="House Dres sent it with him, and it is too good for the room"),
              it("chair", "dunmer chair", "seat", "from it he sees the shed's door", OVER, fills="chair"), goods("board-top", "board", "papers", "a letter that he has begun four times, a pen, ink, a cup and a candle", OVER, "certificate|pen|ink|beaker|candle", "some"), goods("shelf-top", "shelf", "household", "greef, a cup, a book with a broken back and a cake of soap", OVER, "greef|beaker|book|soap", "some"),
              box("chest", "dunmer box", "household", 2, "a coat with silver buttons, sujamma, his discharge from a better post; the key is on him", OVER, fills="chest"), it("wood", "short firewood", "store", "dry: the hands carry it in", OVER, fills="wood"), it("urn", "dunmer urn", "store", "ash from home. He says that it is an uncle", OVER, fills="urn"),
              it("rug", "woven rug", "dressing", "worn through where he turns round", OVER, middle="zone:A", faces="n"), it("small", "tied sack", "store", "white salt of the last pan: his share", OVER, at="chest", side="left", gap=.12), it("jar", "murk jar", "store", "oil", OVER, at="chest", side="right", gap=.1),
              it("lamp", "paper lantern", "light", "over the bed's foot, so that he can read", OVER, over="zone:A", where=[.56, .30], foot=1.96), it("basket", "lidded basket", "store", "washing", OVER, at="urn", side="left", gap=.12)]
    held = [hold("key", "an iron key, hung on the built hook", -2.15, Y-.13, 1.45, math.pi, "the shed's key, by itself"), hold("coat", "a hung cloak or coat", 1.15, Y-.16, 1.62, math.pi, "on the third peg"), hold("whip", "a coiled rope or strap, hung", 1.75, Y-.16, 1.62, math.pi, "on the fifth peg")]
    indoors("Hut", "The overseer's hut", "one dry boarded room with a window on the shed's door", *_whole("Hut"), {"HutDoor": D["slot"]}, [D], D["arrival"], ((-X, -Y, -.2), (X, Y, 4.3)),
            [dict(zone="A", lo=[-X, -Y, 0.], hi=[X, Y, 2.6], floor=round(4*X*Y, 1), headroom=2.5)], R, held, q["fires"], rooms.LIGHTS["Hut"], rooms.AMBIENT["Hut"], rooms.VIEWS["Hut"], things, "home", OVER, "between door, desk and bed", lives=[dict(who=OVER, use="sleep", at="overseer.bed")],
            people=[dict(who=OVER, at="board", side="front", does="sits and looks at the shed")], left=[dict(id="wall-"+s, at="zone:A", wall=s, why=w) for s, w in (("w", "the window, and his board under it"), ("n", "the built rail of pegs and the key's hook"), ("e", "the shell plate over the bed, which is the house's own"), ("s", "the built shelf"))],
            gives=dict(who=OVER, before="a locked door", use="home", open="when he is in it", lock="hard", gives=[dict(kind="key", what="the shed's key", new=True, at=["key"]), dict(kind="treasure", what="his chest", new=False, at=["chest"])], why="cities/coldbrine/BRIEF.md", made=""))


def shed():
    X, Y = rooms.S_X, rooms.S_Y
    D = in_out("Shed")
    q = rooms.models("Shed")
    R = [*bed_spot("Shed"), res("water", "store", -X+.40, -Y+.42, -H, (.55, .54, .8)), res("corner", "store", X-.42, -Y+.45, H, (.8, .6, .8)), res("lamp", "top", -.35, -Y+.42, 0., (.4, .4, .3), .47, True), res("seat", "seat", -2.05, -Y+.42, 0., (.5, .5, .5))]
    names = ("by the wall, where the reed lets the wind in", "the youngest's", "the one who sings, softly", "this one has slept here longest", "under the drip", "nearest the lock")
    things = [*[pallet(f"mat-{i+1}", DIG, w, f"digger.{i+1}") for i, w in enumerate(names)], it("water", "wide jar", "store", "one jar for six, filled at dusk", DIG, fills="water"), it("basket", "lidded basket", "store", "everything that all of them own", DIG, fills="corner"),
              it("sack", "tied sack", "store", "chaff, for whose mat has gone thin", DIG, at="basket", side="left", gap=.1), it("stool", "stool", "seat", "made from a broken crate", DIG, fills="seat"),
              goods("supper", None, "household", "a bucket, and the bowls: they are rinsed and put back by the door", DIG, "bucket|bowl|beaker|bread", "some", against="s", along=.64, wide=.95, **{"in": "zone:A"}), goods("theirs", None, "household", "a rag, a shell, a doll made of straw", DIG, "rag|shell|doll|root", "some", against="s", along=.92, wide=.75, **{"in": "zone:A"}), it("woven", "small hanging", "dressing", "six colours of thread, pulled out of six shirts", DIG, hung="w", height=1.45, along=.35, **{"in": "zone:A"})]
    held = [hold("bucket", "a wooden bucket", -X+1.15, -Y+.32, 0., .2, "the night's"), hold("doll", "a small figure of reed or bone", 3.45, 2.32, .02, math.pi, "at the head of the sixth mat")]
    indoors("Shed", "The bunk shed", "a reed shed that locks from the outside; six sleep on its floor", *_whole("Shed"), {"ShedDoor": D["slot"]}, [D], D["arrival"], ((-X, -Y, -.2), (X, Y, 3.5)),
            [dict(zone="A", lo=[-X, -Y, 0.], hi=[X, Y, 2.2], floor=round(4*X*Y, 1), headroom=2.2)], R, held, q["fires"], rooms.LIGHTS["Shed"], rooms.AMBIENT["Shed"], rooms.VIEWS["Shed"], things, "guard", OVER, "the length of the shed before the mats: they walk up and down here in the wet months",
            lives=[dict(who=DIG, use="sleep", at=f"digger.{i}") for i in range(1, 7)], left=[dict(id="wall-"+s, at="zone:A", wall=s, why="reed and poles: nobody has given them a nail") for s in "nes"],
            gives=dict(who=DIG, before="a bar and a lock on the outside", use="home", open="never", lock="average", gives=[dict(kind="quest", what="six people who can be let out", new=True, at=["door-1"])], why="cities/coldbrine/BRIEF.md", made=""))


def the_mine():
    M = mine_room.meshes()
    placed = mine.standing(M)
    from embreex import rtcore_scene as rtcs
    from embreex.mesh_construction import TriangleMesh
    scene = rtcs.EmbreeScene()
    TriangleMesh(scene, np.concatenate([np.concatenate([r[0] for rows in M[k].parts.values() for r in rows]) for k in M if k != "GalleryDoor"]).reshape(-1, 3, 3).astype("f4"))

    def f(x, y, z=2.):
        """The drawn floor under a point in the air."""
        h = scene.run(np.array([[x, y, z]], "f4"), np.array([[0, 0, -1.]], "f4"), output=1)
        return round(z-float(h["tfar"][0]), 3)
    E = mine.ENDS
    D = [door(f"coldbrine/mine/{k}", "ARGCbDark", f"coldbrine/{s}", (x+.25*math.cos(a), y+.25*math.sin(a), z, a+H), (x-1.0*math.cos(a), y-1.0*math.sin(a), f(x-1.*math.cos(a), y-1.*math.sin(a), z+1.2), a+H), 2., 2.3 if k != "hole" else 2.5, says, 0)
         for (k, (x, y, z, a)), s, says in zip(E.items(), ("headframe", "older-shaft", "hollow"), ("up to the yard", "out to the hill", "out to the hollow"))]
    dx, dy, da = mine.DOOR
    D.append(door("coldbrine/mine/gallery", "ARGCbGalleryDoor", "", (dx, dy, .39, da-H), (dx+1.2*math.cos(da), dy+1.2*math.sin(da), f(dx+1.2*math.cos(da), dy+1.2*math.sin(da)), da-H), 1.18, 2.18, "the walled gallery", 1, "swing"))
    def g(i, role, x, y, a, size, z=2., reach=.8, **k):
        """A reserve on the most level piece of floor within reach of (x, y)."""
        w = np.array([(u*size[0]/2, v*size[1]/2) for u in np.linspace(-1.15, 1.15, 13) for v in np.linspace(-1.15, 1.15, 9)])
        best = min(((float((np.abs((h := np.array([f(*(turn(q, a)+(x+dx_, y+dy_)), z) for q in w]))-np.median(h)) > .024).mean())+.4*float(np.ptp(h))+.02*math.hypot(dx_, dy_), dx_, dy_, float(np.median(h))) for dx_ in np.arange(-reach, reach+.01, .2) for dy_ in np.arange(-reach, reach+.01, .2)))
        return res(i, role, x+best[1], y+best[2], a, size, best[3], **k)
    cx, cy = mine.WORK
    R = [g("chest", "chest", *inside.ROWS["gallery.chest"][2][:2], H, (1.15, .65, .7)), g("landing", "store", -8.2, 1.4, -H, (1.4, .6, .8)), g("bench", "store", cx+1.5, cy-1.2, H, (1.2, .6, .8), 1.8, .4), g("seat", "seat", cx+.1, cy-3.2, 0., (.6, .6, .5), 1.8, .4),
         g("cask", "store", -8.1, -1.6, -H, (.8, .8, 1.), 2.), g("face-cask", "store", -15.1, 19.3, H, (.6, .6, 1.), 1.8, .2), g("bend", "store", -22.2, 14.3, math.pi, (.6, .6, 1.), 2.2, 0.), g("bend-2", "store", -13.2, 8.2, H, (.6, .6, .8), 2.2, 0.), g("older", "store", -30.6, 19.0, 0., (.6, .6, .8), 3., 0.), g("bin", "store", -8.12, 3.05, -H, (2.02, .90, 1.3), 2., 0.), g("work", "station", -17.38, 20.3, -1.77, (1.95, .74, 1.1), 1.8, 0.), g("props", "store", -20.4, 12.75, .1, (2.0, .8, .7), 2.2, .6), g("nook", "store", -22.8, 3.6, math.pi, (.8, .8, 1.), 1.8, .6)]
    things = [box("chest", "household chest", "treasure", 4, "sealed with salt and with a lock. No key is known", "nobody", fills="chest"), it("crate", "crate", "store", "hooks and spare staves for the buckets", DIG, fills="landing"), it("coil", "rope coil", "store", "what is left of the last rope", DIG, at="crate", side="left", gap=.1),
              it("sacks", "tied sack", "store", "cut salt, broken small", DIG, fills="bench"), it("sacks-2", "tied sack", "store", "the same", DIG, at="sacks", side="left", gap=.06), it("stool", "stool", "seat", "a block would do. Somebody carried this down", DIG, fills="seat"), it("basket", "deep basket", "store", "salt goes up in it on a back", DIG, at="work", side="left", gap=.12), it("jar", "murk jar", "store", "sweet water, let down for those who work here", DIG, at="work", side="right", gap=.12),
              goods("chest-top", "chest", "household", "coins laid out in a row on the lid, and a tooth: somebody paid to be let by", "nobody", "coin|teeth|candle", "some"),
              it("cask", "store barrel", "store", "lamp oil, let down on the rope", OVER, fills="cask"), goods("cask-top", "cask", "tools", "a lantern, a hammer and a cup, left where the next one down will find them", DIG, "lantern|hammer|beaker"),
              it("face-cask", "store barrel", "store", "fine crystals, kept apart from the rest", DIG, fills="face-cask"), goods("face-top", "face-cask", "tools", "a chisel, a hammer, half a loaf", DIG, "chisel|hammer|bread|salt", "some"),
              it("bin", "coldbrine salt bin", "store", "cut salt waits here for the bucket: it goes up when the overseer whistles", OVER, fills="bin"), it("work", "coldbrine packing bench", "table", "blocks are squared on it, so that nobody carries up what will be thrown away", DIG, fills="work"), goods("work-top", "work", "tools", "a hammer, two chisels, a candle burnt to its foot", DIG, "hammer|chisel|candle|salt", "some"),
              it("props", "coldbrine prop stack", "store", "squared timber for the roof of the bend, and nobody has been given the time to set it", OVER, fills="props"), it("bend", "store barrel", "store", "nails and wedges for the props, gone to rust", DIG, fills="bend"), goods("bend-top", "bend", "tools", "a saw, a nail or two and a burnt-out candle", DIG, "nail|candle|bowl"), it("bend-crate", "crate", "store", "broken small and never sent up", DIG, at="bend", side="left", gap=.2), it("bend-sack", "tied sack", "store", "cut salt", DIG, at="bend", side="right", gap=.1),
              it("bend-2", "deep basket", "store", "somebody set it down to rest and did not come back for it", DIG, fills="bend-2"), it("bend-3", "tied sack", "store", "salt, set hard as a stone", DIG, at="bend-2", side="right", gap=.12),
              it("older", "crate", "store", "from the older shaft's time: the lid has burst", DIG, fills="older"), it("older-2", "rope coil", "store", "it breaks in the hand", DIG, at="older", side="left", gap=.12),
              it("nook", "store barrel", "store", "what nine people had to drink, and it is dry", "nobody", fills="nook"), goods("nook-top", "nook", "household", "a bowl, a cup and a flute: they were not yet done with the evening", "nobody", "bowl|beaker|saxhleel bone flute", "some")]
    bones = [hold(f"nine-{i+1}", "a skeleton, whole, lying (Skyrim's own lying bones; the dead of the quest get up from here)", x, y, f(x, y, 1.6)+.04, a, "one of the nine, where the roof caught them", spot="gallery.floor") for i, (x, y, a) in enumerate(mine.NINE)]
    s = inside.ROWS
    held = [*bones, hold("ore-1", "an iron ore vein, on a wall", -27.6, 16.35, f(-27.4, 15.5)+1.0, 2.9, "in the north wall where the gallery bends"), hold("ore-2", "an iron ore vein, on a wall", -39.6, 24.6, f(-38.2, 25.6, 3.)+1.1, 1.0, "in the older shaft's side"),
            hold("satchel", "a satchel or knapsack that opens", *s["satchel"][2], s["satchel"][3], "a dead man's", spot="satchel"), hold("father", "a sack of bones", *s["bones.father"][2], 0., "at the lair's edge", spot="bones.father"), hold("shell", "broken mudcrab shell and claws", -30.0, 7.9, f(-30., 7.9, 1.7), .8, "what it has cast"), hold("shell-2", "broken mudcrab shell and claws", -34.6, 3.2, f(-34.6, 3.2, 1.7), 2.8, "the same"),
            hold("bucket-1", "an iron-bound wooden bucket", -4.9, -1.9, .53, .3, "full"), hold("bucket-2", "an iron-bound wooden bucket", -4.5, -1.5, .53, 1.9, "empty"), hold("pick-1", "a pickaxe, leaning", cx+.4, cy-2.65, f(cx+.4, cy-2.3, 1.8), math.pi, "by the way in"), hold("barrow", "a wheelbarrow", -18.0, 16.4, f(-18., 16.4), .3, "half full, on its way back"), hold("shackle", "a shackle on a short chain", -19.9, 5.6, f(-19.9, 5.2, 1.4)+.03, .9, "on the fourth's ankle: he was never let off it")]
    zones = [dict(zone="A", lo=[-9.2, -7.5, .4], hi=[-6.6, 7.5, 3.], floor=30., headroom=3.), dict(zone="F", lo=[cx-3.1, cy-2.7, .55], hi=[cx+3.1, cy+.6, 3.], floor=20., headroom=3.), dict(zone="N", lo=[-26.2, -3.6, .38], hi=[-15.8, 4.6, 3.2], floor=85., headroom=2.8), dict(zone="C", lo=[-35.4, 2.2, .4], hi=[-28.8, 8., 2.9], floor=36., headroom=2.4)]
    x, y, z, a = E["shaft"]
    views = mine.VIEWS
    indoors("Mine", "Coldbrine Mine", "a cut stair down to a black pool under a shaft of day, and galleries in clear grey salt", M, placed, {"GalleryDoor": "coldbrine/mine/gallery"}, D, D[0]["arrival"], ((-48.5, -18.6, -2.7), (19.6, 37., 13.6)), zones, R, held, mine_room.fires(), mine_room.DAY, mine_room.AMBIENT, views,
            things, "ring", OVER, "the ledge by the water, and the way from the stair to the galleries", people=[dict(who=DIG, spot="works.5", does="fills buckets under the shaft"), dict(who=DIG, spot="works.6", does="cuts salt")],
            left=[dict(id="gallery", at="zone:N", why="nine lie here; eight metres by eight are kept open, because they get up"), dict(id="lair", at="zone:C", why="the crab turns round in it"), dict(id="face", at="zone:F", why="room to swing a pick")]+[dict(id=f"wall-{n}{s_}", at=f"zone:{n}", wall=s_, why="cut rock salt, no wood in it to take a peg: what stands here stands on the floor") for n in "AFNC" for s_ in "nesw"],
            gives=dict(who="nobody", before="a stair that anybody may go down", use="works", open="always", lock="none", gives=[dict(kind="treasure", what="the sealed chest", new=True, at=["chest"]), dict(kind="ore", what="iron in two places", new=False, at=["ore-1", "ore-2"])], why="cities/coldbrine/BRIEF.md", made=""),
            extra=dict(water=0., water_says="one level water at z 0 in the round chamber, black and quite calm, 2 metres deep; its bed is ours. It stands at -9.8 to 9.8 in x and y", fog=dict(says="a thin damp haze that shows the shaft of day over the pool", near=6., far=45., most=.35, colour=[.30, .36, .40])))


ROOMS = dict(PanHouse=pan_house, Hut=hut, Shed=shed, Mine=the_mine)


# ---------------------------------------------------------------- out of doors
def built(S, i):
    """The kit's own piece that stands in this yard, as part of what is built there: its place is joinery.OUT's."""
    k = joinery.OUT[S.name][0]
    x, y, a, z = next(r for r in joinery.site() if r[0] == k)[1:5]
    lo, hi = next(joinery.model(w) for w, r in joinery.MADE.items() if r[1] == k).bounds()
    S.spot(i, "store", *S.inn(x, y), a-S.a, [round(float(v), 2) for v in hi-lo], z-S.z, built=True)


def by_fire():
    (x, y), a, z = site("coldbrine", "CookFire")
    S = Space("coldbrine", "CookFire", x, y, a, z, (-2.9, -2.6, 2.9, 2.6), 3.)
    S.spot("fire", "hearth", 0, 0, 0., (1.3, 1.2, .2), built=True)
    S.spot("jar", "store", -2.2, 1.95, -2.3, (.55, .55, .7), S.under(-2.2, 1.95))
    S.level("board", "store", -2.2, -1.5, -.9, (.7, .7, 1.))
    S.spot("wood", "store", 2.35, -2.05, .8, (1.1, .6, .6), S.under(2.35, -2.05))
    S.hold("pot", "an iron cooking pot, hung by its handle", .02, .05, 0., "on the built hook over the fire", .60)
    S.hold("bowls", "a stack of wooden bowls", .35, 1.85, .4, "on the third block of salt", S.under(.35, 1.85)+.42)
    S.fires.append(dict(id="fire", kind="cook", at=r3((0, 0, S.under(0, 0)+.05)), width=.65, light=True, fixture="ARGCbCookFire"))
    S.people += [dict(who=DIG, at="fire", side=q, does="eats") for q in ("front", "back", "left")]
    things = [it("jar", "wide jar", "store", "water", DIG, fills="jar"), it("basket", "deep basket", "store", "roots and small crabs for the pot", DIG, at="jar", side="right", gap=.12), it("board", "store barrel", "store", "roots in sand. Its head is the only table they have", DIG, fills="board"), goods("board-top", "board", "kitchen", "a ladle, bowls, a crab that nobody has yet cracked", DIG, "bowl|ladle|crab|root", "some"), it("wood", "firewood", "store", "mangrove; it smokes", DIG, fills="wood"), it("block", "chopping block", "station", "for the wood, and for the crabs", DIG, at="wood", side="left", gap=.35)]
    return S.write("The diggers' cook fire", DIG, "a fire in the open between shed and pan-house, and what six can sit on", things, ((2.6, 2.3), 2.2), "ring", "the ring round the fire, and the way through the yard", "Saxhleel")


def white_pan():
    import pans
    lv = pans.LEVEL[6]
    S = Space("coldbrine", "WhitePan", -26.5, 9.2, land.HEAPS if hasattr(land, "HEAPS") else 0., lv+.05, (1.5, -3.0, 9., 4.), 3., ground=False, reach=1.)
    p = lambda x, y: S.inn(x, y)
    w1, look = pans.work_spots()[0]
    q = p(*w1[:2])
    S.hold("rake-1", "a long wooden salt rake", *(q+(.5, 0)), 0., "the second of two, laid down on the crust where the row ends", .03)
    S.hold("rake-2", "a long wooden salt rake, leaning on a heap", *p(-31.6, 5.7), 1.2, "against the heap", .05)
    S.hold("barrow", "a wheelbarrow, loaded with salt", *p(-22.2, 9.3), 1.35, "between the rows, half loaded", .02)
    S.hold("shovel", "a wooden shovel", *p(-23.6, 9.0), .5, "beside the barrow", .03)
    S.spot("bags", "store", *p(-20.6, 9.6), 0., (1.6, .7, 1.))
    things = [it("basket", "deep basket", "store", "raked salt, to be carried up to dry", DIG, fills="bags"), it("basket-2", "wide basket", "store", "the same", DIG, at="basket", side="right", gap=.15), it("basket-3", "deep basket", "store", "the same, and it leaks", DIG, at="basket", side="left", gap=.2), it("cask", "store barrel", "store", "water to drink, with the whole pan white round it", DIG, at="basket-3", side="left", gap=.2), goods("cask-top", "cask", "household", "a cup, and bread wrapped in a rag", DIG, "beaker|bread|rag")]
    built(S, "tubs")
    S.people.append(dict(who=DIG, spot="works.1", does="rakes"))
    return S.write("The white pan", DIG, "the last pan, dry and white, raked into rows of heaps; a crab has crossed it. A row of tubs takes what is raked", things, ((7.5, -3.6, 0.), -1.2), "ring", "the crab's track and the rows between the heaps")


def carts():
    """The ground before the pan-house door: what is ready for the road."""
    (x, y), a, z = site("coldbrine", "PanHouse")
    S = Space("coldbrine", "PanYard", *(turn((9.2, -7.7), a)+(x, y)), a, None, (-3.0, -1.8, 3.0, 4.1), 3.)
    built(S, "crib")
    S.spot("load", "store", -.7, .5, 0., (1.5, .8, 1.1), S.under(-.7, .5))
    S.spot("bags", "store", 1.7, .7, 0., (1.6, .8, 1.), S.under(1.7, .7))
    things = [it("cask", "store barrel", "store", "white salt, headed up for the road", OVER, fills="load"), goods("cask-top", "cask", "tools", "a hammer and nails for the last lid, and a lump of salt to show a buyer", OVER, "hammer|nail|salt"), it("cask-2", "crate", "store", "lamps' oil, come in by the same cart", OVER, at="cask", side="left", gap=.08), it("bag", "tied sack", "store", "grey salt", OVER, fills="bags"), it("bag-2", "tied sack", "store", "grey salt", OVER, at="bag", side="right", gap=.07), it("bag-3", "tied sack", "store", "grey salt, and one has burst", OVER, at="bag", side="left", gap=.09)]
    S.hold("barrow", "a wheelbarrow, empty, tipped on its nose", 2.4, -1.4, 2.2, "put by")
    return S.write("Before the pan-house", OVER, "casks and sacks that wait for the cart, and a crib of mangrove under the eave", things, ((-2.4, -1.7), .3), "ring", "the way in to the pan-house, and room for a cart to turn")


def shaft_head():
    (x, y), a, z = site("coldbrine", "Headframe")
    q = turn((-3.8, 6.9), a)+(x, y)
    S = Space("coldbrine", "ShaftHead", *q, a, None, (-2.4, -1.4, 2.6, 2.2), 3.)
    built(S, "props")
    S.level("jar", "store", 1.7, .9, math.pi, (.7, .7, 1.), .6)
    S.spot("ropes", "store", -.6, .5, math.pi, (1.6, .7, .8), S.under(-.6, .5))
    things = [it("crate", "crate", "store", "shackle pins, wedges, a mallet", OVER, fills="ropes"), it("coil", "rope coil", "store", "new rope, and nobody has yet dared to hang it", OVER, at="crate", side="right", gap=.12), it("basket", "deep basket", "store", "empty: the next one down takes it", DIG, at="crate", side="left", gap=.15), it("jar", "store barrel", "store", "water, for the overseer", OVER, fills="jar"), goods("jar-top", "jar", "household", "his cup, and a lantern for whoever goes down", OVER, "beaker|lantern")]
    S.hold("bucket-1", "an iron-bound wooden bucket", 1.6, -.5, .3, "brine, on its way to the first pan")
    S.hold("bucket-2", "an iron-bound wooden bucket", 2.0, -.2, 1.9, "the other of the pair")
    S.people.append(dict(who=OVER, spot="npc.overseer", does="stands and is seen to stand"))
    return S.write("The head of the shaft", OVER, "ropes and buckets by the headframe, and pit timber that has not gone down yet", things, ((-2., -1.1), .4), "ring", "the way round the pit")


def shed_front():
    (x, y), a, z = site("coldbrine", "Shed")
    S = Space("coldbrine", "ShedFront", *(turn((-1.6, -4.55), a)+(x, y)), a, None, (-2.6, -1.4, 1.4, 1.2), 3.)
    S.spot("jar", "store", -1.6, .45, math.pi, (.6, .6, .8), S.under(-1.6, .45))
    S.spot("seat", "seat", -.75, .45, math.pi, (.5, .5, .5), S.under(-.75, .45))
    things = [it("jar", "store barrel", "store", "their water, outside the door and not inside", OVER, fills="jar"), goods("jar-top", "jar", "household", "one cup for six, and the bread", OVER, "beaker|bread"), it("basket", "wide basket", "store", "bread, when there is bread", OVER, at="jar", side="left", gap=.12), it("stool", "stool", "seat", "whoever has the watch sits facing the yard", HANDS, fills="seat")]
    S.hold("shackles", "three shackles on one chain, hung on the shed's post", -.55, 1.02, math.pi, "for the seventh. There were seven", 1.45)
    return S.write("Before the bunk shed", OVER, "a door that is barred on this side", things, ((1.0, -1.1), .4), "ring", "the way to the door: nothing stands before the bar")


def hut_front():
    (x, y), a, z = site("coldbrine", "Hut")
    S = Space("coldbrine", "HutFront", *(turn((1.9, 4.3), a)+(x, y)), a, None, (-1.6, -1.75, 2.4, 1.4), 3.)
    S.spot("wood", "store", .9, -1.32, 0., (1.1, .6, .6), S.under(.9, -1.32))
    things = [it("wood", "firewood", "store", "split, and dry, under his own eave", OVER, fills="wood"), it("jar", "store barrel", "store", "rain", OVER, at="wood", side="left", gap=.12), goods("jar-top", "jar", "household", "a bowl, soap, and a rag to dry on", OVER, "bowl|soap|rag"), it("bench", "back bench", "seat", "he takes off his boots here", OVER, at="wood", side="front", gap=.95, faces="away") if False else it("sack", "tied sack", "store", "peat", OVER, at="wood", side="right", gap=.08)]
    return S.write("By the hut", OVER, "the overseer's own wood and water", things, ((-1.2, .9), -1.9), "ring", "his way to the yard")


def hollow():
    h = land.HOLLOW
    S = Space("coldbrine", "Hollow", *h["at"], h["turn"], h["floor"], (-3., -3., 4.6, 3.), 3.)
    n = S.inn(h["at"][0]+1.2, h["at"][1]-2.3)
    del n
    S.spot("bag", "store", 1.5, 2.0, math.pi, (.8, .6, .7), S.under(1.5, 2.0))
    things = [it("bag", "tied sack", "store", "a night's things: whoever waits here has waited before", NEE, fills="bag"), it("jar", "store barrel", "store", "it came down on the tide, and it is a table now", NEE, at="bag", side="left", gap=.1), goods("jar-top", "jar", "household", "a loaf, a candle for a signal and a shell to drink from", NEE, "food bread a|candle|shell"), it("food", "lidded basket", "store", "bread, for more than one", NEE, at="bag", side="right", gap=.12)]
    S.hold("shell", "a broken mudcrab shell", 4.6, -1.9, .8, "cast, and rolled out of the way")
    S.people.append(dict(who=NEE, spot="npc.neeja", does="waits"))
    return S.write("The hollow", NEE, "a mouth in the slope under the last pan, a pool of brine with a white rim, and a hole at its back", things, ((4.4, .6), H), "ring", "clear for two metres round whoever waits, and the way in to the hole", "water")


def older_mouth():
    q = land.ADIT
    S = Space("coldbrine", "OlderMouth", *q["at"], q["turn"], q["floor"], (1.5, -1.6, 9., 1.6), 3.)
    S.hold("barrow", "a wheelbarrow, broken, without its wheel", 6.4, 1.0, 2.6, "left when the shaft was")
    S.spot("stuff", "store", 4.2, -.92, 0., (.9, .5, .6), S.under(4.2, -.92))
    things = [it("crate", "crate", "store", "rotten; wedges and a rusted lamp", OVER, fills="stuff"), it("coil", "rope coil", "store", "grey, and it breaks in the hand", OVER, at="crate", side="right", gap=.15), it("cask", "store barrel", "store", "empty, and white inside", OVER, at="coil", side="right", gap=.15), goods("cask-top", "cask", "tools", "a chisel, a hammer and a cold candle", OVER, "chisel|hammer|candle")]
    return S.write("The older shaft's mouth", OVER, "a cut in the hill, with bent props and nobody's tools", things, ((8.4, .1), H), "ring", "the way in")


def bare(place, name, title, whose, about, at, half, held, use="yard", people=(), by="Dunmer"):
    """A space where nothing stands on a level floor: only what lies there, held pieces with their places."""
    return dict(place=place, name=name, title=title, whose=whose, about=about, at=at, half=half, held=held, use=use, people=people)


def well():
    """The ground by the brine well, on the side of the way down."""
    (x, y), a, _ = site("coldbrine", "Well")
    S = Space("coldbrine", "Well", x, y, 0., None, (-3., -3., 3., 3.), 3.)
    S.spot("jar", "store", 2.1, -2.8, math.pi, (.7, .7, 1.), S.under(2.1, -2.8))
    S.level("basket", "store", 2.1, -1.2, -H, (.6, .6, .6), .3)
    S.hold("bucket", "a wooden bucket on a rope", -1.9, .5, .3, "beside the well's rim")
    things = [it("jar", "store barrel", "store", "sweet water, for whoever works this end: the well's is not to be drunk", DIG, fills="jar"), goods("jar-top", "jar", "household", "a cup, a rag and a cake of bread", DIG, "beaker|rag|bread"), it("basket", "wide basket", "store", "clay and moss, to stop the walls with", DIG, fills="basket")]
    return S.write("The brine well", DIG, "the old stone well over the first pan, and its trough", things, ((-.5, -2.6), 0.), "ring", "round the well, and the way down along the first wall")


def channel():
    """The tunnel in the hedge: the boat, the sunk box, the rings that hang free."""
    G = land.GAP
    s0 = G-house.ROPE_AT[0]-15.
    q = lambda i, want, s, u, z, b, why, **k: dict(id=i, want=want, at=r3(land.hedge(s, u, z)), turn=round(land.HTURN+b, 4), why=why, **k)
    held = [q("boat", "a flat reed or plank boat, 3 to 4 metres long, a metre broad", s0, .55, 0., -H+.05, "tied under the roots, fifteen metres from the rope: seated on the water at z 0. It never moves"), q("line", "a rope coil", s0+1.1, .5, .22, .4, "in the boat"), q("pole", "a long pole or oar", s0-.2, .3, .3, -H, "in the boat, along it"),
            q("basket", "a fish basket", s0-1.0, .6, .2, .5, "in the boat"), q("bribe", "a small chest or strongbox", G-house.SUNK[0], house.SUNK[1], -1.02, .6, "sunk among the roots at the rope's foot", spot="bribe.box")]
    import random
    R = random.Random(4)
    for i, s in enumerate((9., 17.5, 33., 38.5, 52., 60.5, 69., 77.)):
        d = 1 if i % 2 else -1
        held.append(q(f"shackle-{i+1}", "a shackle on a short chain, hung", s+R.uniform(-.6, .6), d*2.05, 2.35, H if d < 0 else -H, "hangs free from an inner root; ours are those that the bark has grown over. The top of its chain is here: seat it on the root's real triangles"))
    held += [q(f"weed-{i+1}", "drowned reed or pondweed, low", s, u, -1.05, i*1.3, "on the channel's bed") for i, (s, u) in enumerate(((5., -.9), (14., 1.0), (24., -1.1), (57., .9), (66., -1.), (80., .8)))]
    return bare("marshgate", "Channel", "The channel", "nobody", "black water under the hedge from end to end, roots overhead, and a boat", land.hedge(land.HLEN/2, 0)[:2], (land.HLEN/2, 1.9), held, "water")


def wardens():
    (x, y), a, _ = site("marshgate", "House")
    S = Space("marshgate", "WardensHouse", x, y, a, house.FLOOR, (house.X0, house.Y0, house.X1, house.Y1), 2.3, ground=False, reach=2.)
    for k, (u, v, b) in house.BEDS.items():
        S.spot(k, "berth", u, v, b, (2.05, .92, 1.))
    S.spot("chest", "chest", *house.CHEST, (.78, .56, .6))
    u, v = house.HEARTH
    S.spot("hearth", "hearth", u, v, math.pi, (1.25, 1.1, .3), built=True)
    S.spot("wood", "store", -1.62, 5.62, math.pi, (.7, .5, .5))
    S.spot("larder", "store", -4.05, 3.55, -H, (.6, .5, .8))
    S.spot("jar", "store", 2.0, 5.62, math.pi, (.55, .54, .7))
    names = {"bed.1": "the sergeant's, farthest from the stair", "bed.2": "a warden's", "bed.3": "a warden's: this one snores, and lies by the chest", "bed.4": "the bar's own warden: over the road, with an ear to it", "bed.free": "for a traveller, and nobody asks who"}
    things = [*[pallet(k.replace("bed.", "mat-"), WARD if k != "bed.free" else ALL, w, k) for k, w in names.items()], box("chest", "small chest", "papers", 2, "what the four send down the road: the sergeant has the key", WARD, fills="chest"),
              goods("chest-top", "chest", "household", "a book of songs with a flute laid in it for a marker, and a candle", WARD, "book|saxhleel bone flute|candle", "some"), it("wood", "short firewood", "store", "carried up by whoever loses", WARD, fills="wood"), it("larder", "lidded basket", "store", "smoked eel, rice, a hard yellow fruit", WARD, fills="larder"), it("jar", "wide jar", "store", "rain, off the roof", WARD, fills="jar"), it("larder-2", "deep basket", "store", "crabs, and they are still cross", WARD, at="larder", side="left", gap=.08),
              it("stool", "stool", "seat", "by the pot", WARD, at="hearth", side="front", gap=0.55, faces="it"), it("stool-2", "stool", "seat", "by the pot", WARD, at="stool", side="left", gap=0.6, faces="same"), it("rug", "rush rug", "dressing", "the middle of the house", WARD, middle="zone:A", faces="n"), it("oil", "murk jar", "store", "for the lamp, and for a dry skin", WARD, at="chest", side="left", gap=.08) if False else it("oil", "murk jar", "store", "for the lamp, and for a dry skin", WARD, at="jar", side="right", gap=.08)]
    S.hold("pot", "an iron cooking pot with a lid, standing", u, v, .3, "the stew pot, on the clay", .34, spot="cook.pot")
    S.hold("lamp", "=hanging lantern", 1.0, 3.65, .4, "tied to the pole over the middle, on a cord: seen from the road at night", 1.35)
    S.hold("spears", "three spears, leaning", 4.32, 5.72, 2.4, "in the corner by the stair", 0.)
    S.hold("cloaks", "a wet cloak, hung", -1.5, 5.98, math.pi, "on the post by the fire, drying", 1.75)
    S.hold("cards", "bone dice in a bowl", -1.75, 3.9, .2, "on the floor by the fire", .0)
    S.fires += [dict(id="hearth", kind="cook", at=r3((u, v-.02, .13)), width=.56, light=False, why="the lamp over the middle of the one room reaches it: two lights so near would double", fixture="ARGMgHearth"), dict(id="lamp", kind="lantern", at=[1.0, 3.65, 1.65], light=True, fixture="held: the hanging lantern")]
    S.people += [dict(who=WARD, at="hearth", side="front", does="minds the pot"), dict(who=WARD, spot="bed.4", does="sleeps by day")]
    return S.write("The wardens' house", WARD, "a room of reed and rope in the branches over the road: five mats, a clay hearth and one chest", things, ((3.4, 6.75, 0.), math.pi), "guard", "from the stair to the hearth, and to the rope at the back", "Saxhleel",
                   left=[dict(id="wall-"+s, at="zone:A", wall=s, why="mats that roll up: nothing is hung on them") for s in "nesw"])


def at_bar():
    (x, y), a, _ = site("marshgate", "Bar")
    S = Space("marshgate", "BarFoot", *(turn((5.0, 13.9), a)+(x, y)), a, None, (-1.6, -1.7, 1.5, 1.7), 3.)
    S.spot("wood", "store", .75, .45, H, (1.1, .6, .6), S.under(.75, .45))
    S.spot("jar", "store", -.9, -.9, H, (.7, .7, 1.), S.under(-.9, -.9))
    S.spot("seat", "seat", .1, -.75, H, (.5, .5, .5), S.under(.1, -.75))
    things = [it("wood", "firewood", "store", "for the basket: it burns from dusk", WARD, fills="wood"), it("seat", "stool", "seat", "the bar's warden sits when nobody comes", WARD, fills="seat"), it("jar", "store barrel", "store", "water; a stranger may drink", WARD, fills="jar"), goods("jar-top", "jar", "household", "a cup for strangers, and a torch for the basket", WARD, "beaker|torch"), it("catch", "lidded basket", "store", "crabs out of the ditch, for the pot upstairs", WARD, at="wood", side="right", gap=.12)]
    S.people.append(dict(who=WARD, spot="npc.warden-bar", does="stops whoever comes"))
    return S.write("By the bar", WARD, "the open bar, a basket of fire on a post, and a warden's seat", things, ((-1.4, 1.3), -2.2), "ring", "the way from the road to the stair", "Saxhleel")


OUT = dict(CookFire=by_fire, WhitePan=white_pan, PanYard=carts, ShaftHead=shaft_head, ShedFront=shed_front, HutFront=hut_front, Hollow=hollow, OlderMouth=older_mouth, WardensHouse=wardens, BarFoot=at_bar, Well=well)
BARE = dict(Channel=channel)


def _one(n):
    say = io.StringIO()
    with contextlib.redirect_stdout(say):
        q = {**OUT, **ROOMS}[n]()
    if n in OUT:
        q.solids = []
    return n, q if n in OUT else None, say.getvalue()


def main(want=()):
    for p in ("coldbrine", "marshgate"):
        models.pieces(p)
    names = [n for n in (*ROOMS, *OUT) if not want or n in want]
    names.sort(key=lambda n: n != "Mine")
    with ProcessPoolExecutor(4) as ex:
        got = list(ex.map(_one, names))
    print("".join(q[2] for q in got), end="")
    if not want:
        import place
        import spots
        place.main({n: q for n, q, _ in got if q}, [f() for f in BARE.values()])
        spots.main()


if __name__ == "__main__":
    main(sys.argv[1:])
