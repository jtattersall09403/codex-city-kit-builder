"""python cities/ysan/inside/rooms.py     Writes Ysan's insides down: draft/rooms/DrownedHall and draft/rooms/HeadHall (room.json, furnish.json, solids.json), draft/rooms/interactions.json, and reads the furniture check. Seconds."""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import figures  # noqa: E402
import hall  # noqa: E402
import head  # noqa: E402
import headroom  # noqa: E402
import insides  # noqa: E402
import models  # noqa: E402
import plan  # noqa: E402
from furnish import check  # noqa: E402

D = HERE.parent/"draft"/"rooms"
U = 70.
I3 = np.eye(3)
A, FLOOR, UP = hall.AXIS, hall.FLOOR, hall.UP
SHUT = "nobody"
it = lambda i, piece, role, why, **put: dict(id=i, piece=piece, role=role, put=put, why=why)


def rot(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def boxed(m, at=(0, 0, 0), a=0.):
    """A mesh's collision as boxes: a slanted hull becomes a row of upright slices."""
    R, at, out = rot(a), np.asarray(at, float), []
    for b in m.boxes:
        out.append((tuple(R @ np.array(b[:3])+at), tuple(b[3:6]), rot(b[6]+a)))
    for h in m.hulls:
        h = np.asarray(h, float)
        size = np.ptp(h, 0)
        climb = [abs(np.dot(h[:, i]-h[:, i].mean(), h[:, 2]-h[:, 2].mean()))/size[i] for i in (0, 1)]
        k = int(climb[1] > climb[0] if max(climb) > .01 else size[1] > size[0])       # along the way it climbs, or its length
        n = max(4, math.ceil(size[2]/.2))
        E = np.linspace(h[:, k].min(), h[:, k].max(), n+1)
        for lo, hi in zip(E, E[1:]):
            c = (lo+hi)/2
            q = [p+(r-p)*(c-p[k])/(r[k]-p[k]) for i, p in enumerate(h) for r in h[i+1:] if (p[k]-c)*(r[k]-c) < 0]
            if not q:
                continue
            q = np.array(q)
            q0, q1 = q.min(0), q.max(0)
            q0[k], q1[k] = lo, hi
            if min(q1-q0) > .005:
                out.append((tuple(R @ ((q0+q1)/2)+at), tuple(q1-q0), R))
    return out


def ref(room, key, at, a, slot=None, sig="STAT", scale=1.):
    name = hashlib.sha1(f"{room} {key} {np.round(at, 1).tolist()}".encode()).hexdigest()[:16]
    return dict(id="ysan/"+name, mesh="ARGYsa"+key, type=sig, slot=slot, position=[round(v*U, 3) for v in at], yaw=round(-a, 5), scale=scale, section="ysan/"+room)


def write(name, room, furnish, solids, shell):
    f = D/name
    f.mkdir(parents=True, exist_ok=True)
    (f/"room.json").write_text(json.dumps(room, indent=1)+"\n")
    (f/"furnish.json").write_text(json.dumps(furnish, indent=1)+"\n")
    check.write_solids(f/"solids.json", solids)
    np.save(f/"shell.npy", shell.astype("f4"))
    print("==", name)
    check.main([str(f), "--plan", str(HERE.parent/"draft"/"maps"/f"{name}.png")])


def tris(P, refs):
    return np.concatenate([np.concatenate([v[0].reshape(-1, 3) for v in P[k].merged().values()]) @ rot(a).T+np.asarray(at) for k, at, a in refs]).reshape(-1, 3, 3)


# the round room's pottery: its place on the ring (degrees from east), how far out, the piece and its reason
RING = [(1, "great urn", "water was carried up to the eye in it"), (2, "woven urn", "stands where it was last set down"), (3, "painted urn", "oil for the lamps that stood round the block"), (4, "woven urn", "one of three in a row"), (5, "woven urn", "the second of the row"), (6, "murk jar", "a small offering, left at the block's foot"), (7, "murk jar", "another beside it"), (8, "wide basket", "its reeds have gone grey; whatever was in it is dust")]
SPOT = {1: (64, 2.80), 2: (38, 2.95), 3: (138, 2.95), 4: (-62, 2.95), 5: (-42, 2.95), 6: (205, 1.32), 7: (222, 1.38), 8: (-118, 2.90)}


def drowned():
    P = {k: f()[0] for k, f in hall.ROOMS.items()}
    P.update(figures.pieces(), ArchDoor=models.pieces(["works"])["ArchDoor"])
    refs = [(k, (0., 0., 0.), 0.) for k in hall.ROOMS]+hall.placed()
    door = {"ArchDoor": "ysan/hall/slab", "HallLid": "ysan/hall/shaft"}
    S = [q for k, at, a in refs for q in boxed(P[k], at, a)]
    cx, cy, cz = hall.CELL
    bx, by = hall.BLOCK
    x, y, r = hall.CH
    h = FLOOR+hall.BENCH[0]
    y2 = hall.HY[1]+hall.THICK
    res = lambda i, role, p, a, e, built=False, **k: dict(id=i, role=role, position=[round(v, 3) for v in p]+[round(a, 4)], extent=list(e), built=built, **k)
    spots = [dict(id="ysan.hall.eye", kind="item", at=[x, y, round(UP+figures.BOWL, 3)], turn=.5, **{"for": "the giant's other eye, an item of ours, lies in the bowl between the two carved lids. The bowl is 0.86 m across and 0.11 deep. Nothing of the kit's stands in it"}),
             dict(id="ysan.hall.beast-water", kind="beast", at=[-18.4, A, FLOOR], turn=round(math.pi/2, 4), **{"for": "a beast of the water, in the open channel between the two rows; 5.4 m wide, the water 1.05 deep"}),
             dict(id="ysan.hall.beast-dry", kind="beast", at=[x+.5, y+2.0, UP], turn=-1.2, **{"for": "a beast on the dry floor, out of sight of the stair's head"})]
    room = dict(
        shell="DrownedHall", slot="DrownedHall", title="The Drowned Hall", turn=0,
        about="The old temple under the giant. A stair and a passage under water lead to a long hall where twelve small seated figures all look at one empty block. Past the block a stair goes up to a dry round room, and from there steps climb the shaft to the giant's seat.",
        turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", water=0.,
        water_says="one level water at z 0, the sea's own height: the first room, the hall and the side cell's doorway stand in it, the passage runs under it, the round room and the shaft are above it",
        built={"for": "a temple older than Tsonac", "by": "Saxhleel", "holder": SHUT, "sleeps": 0},
        gives=dict(who=SHUT, before="temple under the sea", use="temple, hostile", open="always", lock="none; the lid of the shaft opens from below only",
                   gives=[dict(kind="treasure", what="the giant's other eye, on its block in the dry round room", new=False, at=["eye"]), dict(kind="treasure", what="the place's reward, in the chest in the side cell", new=True, at=["cell-chest"]),
                          dict(kind="way", what="a dry way out at the giant's seat, which stays open once it has been used", new=False, at=["shaft"])],
                   why="docs/briefs/ysan.md, the drowned hall", made=""),
        lives=[], arrival=[0., -1.25, FLOOR, round(math.pi, 4)],
        doors=[dict(slot="ysan/hall/slab", base="ARGYsaArchDoor", kind="entry", leaves=1, partner="ysan/last-arch", position=[0., .06, FLOOR, round(math.pi, 4)], hinge="its west side", arrival=[0., -1.25, FLOOR, round(math.pi, 4)], clear=[1.2, 1.72],
                    says="out to Ysan"),
               dict(slot="ysan/hall/shaft", base="ARGYsaHallLid", kind="trap", leaves=1, partner="ysan/seat-lid", position=[round(hall.LID[0], 3), A, hall.LID[2], 0.], hinge="lifted off", arrival=[round(hall.LID[0], 3), A, hall.STAND, round(-math.pi/2, 4)], clear=[1.28, 1.28],
                    says="out to Ysan")],
        bounds=dict(lo=[-43.4, -7.5, DEEP()], hi=[1.4, round(y2+3., 3), 7.6]),
        zones=[dict(zone="A", lo=[-1.3, -3.9, FLOOR], hi=[1.3, 0., 1.35], headroom=2.4), dict(zone="P", lo=[-11.2, A-1.15, hall.DEEP], hi=[-4.1, A+1.15, -.45], headroom=2.55),
               dict(zone="H", lo=[hall.HX[0], hall.HY[0]+hall.BENCH[1], FLOOR], hi=[hall.HX[1], hall.HY[1]-hall.BENCH[1], 5.], headroom=6.05),
               dict(zone="C", lo=[cx-1.35, y2+.96, cz], hi=[cx+1.35, y2+3., cz+2.05], headroom=2.05), dict(zone="U", lo=[x-2.6, y-3.45, UP], hi=[x+2.6, y+3.45, UP+2.4], headroom=2.4)],
        checks={"behind-the-slab": [0., -2., FLOOR], "pocket": [-7.7, A, hall.DEEP], "channel": [-19., A, FLOOR], "block": [bx+1.9, A, FLOOR], "cell": [cx, round(y2+1.5, 3), cz], "round-room": [x+1.6, y-1.2, UP], "shaft": [round(hall.LID[0], 3), A, hall.STAND]},
        routes=dict(swim=[[0, -2, FLOOR], [-1.3, A, FLOOR], [-4.1, A, hall.DEEP], [-11.2, A, hall.DEEP], [-13.44, A, FLOOR], [-16, A, FLOOR]], up=[[-28.55, A, FLOOR], [-31.7, A, UP]], out=[[x-3.7, A, UP], [round(hall.LID[0]+.7, 3), A, hall.STAND]]),
        views={k.split("/")[1]: [*map(list, v[:2]), v[2]] for k, v in insides.VIEWS.items() if k.startswith("DrownedHall")},
        uses=[dict(use="enter", at=[0., -2.2, FLOOR], size=[2.4, 2.6], serves=["way in"]), dict(use="pray", at=[bx+2.6, A, FLOOR], size=[3., 4.], serves=["the empty block"]), dict(use="store", at=[cx, round(y2+2.2, 3), cz], size=[2.4, 1.5], serves=["reward"]),
              dict(use="pray 2", at=[x, y, UP], size=[4.6, 4.6], serves=["the eye"])],
        serves=[],
        reserves=[res("eye", "item", (x, y, UP+figures.BOWL), .5, (.86, .86, .6), True), res("cell-chest", "chest", (cx, y2+2.62, cz), math.pi, (1.3, .7, .8)), res("beast-water", "beast", (-18.4, A, FLOOR), math.pi/2, (3., 3., 2.)), res("beast-dry", "beast", (x+.5, y+2., UP), -1.2, (1.6, 1.6, 1.6)),
                  res("cell-w", "store", (cx-.95, y2+1.55, cz), math.pi/2, (.8, .75, 1.)), res("cell-e", "store", (cx+.95, y2+1.75, cz), -math.pi/2, (.8, .75, 1.)),
                  *[res(f"ring-{i}", "store", (x+q*math.cos(math.radians(d)), y+q*math.sin(math.radians(d)), UP), math.radians(d+90), (1.25, 1.25, 1.6) if i == 1 else (.8, .8, 1.2)) for i, (d, q) in SPOT.items()],
                  res("empty-block", "top", (bx, by, FLOOR+1.24), 0., (1.1, 1.1, 1.), True)],
        spots=spots, walls=[], windows=[], plants=[], fires=[],
        lights=[dict(kind="well", at=[bx, by, 4.5], radius=9., strength=2.0, colour=[.55, .92, .72], shadow=True, fixture="the shaft over the block, open to the day through a man's height of water; at night a third as strong"),
                dict(kind="well", at=[round(hall.LID[0]+.1, 3), A, 5.0], radius=3.5, strength=1.2, colour=[.80, .95, .90], shadow=False, fixture="day round the edges of the shaft's lid"),
                dict(kind="well", at=[-39.3, A, 2.95], radius=6., strength=1.2, colour=[.80, .95, .90], shadow=False, fixture="the same day, at the foot of the shaft")],
        dark="the passage and the side cell have no light of their own, and are meant to have none", mostLightsAtOneSpot=2, people=[],
        faults=[])
    room["refs"] = [ref("DrownedHall", k, at, a, door.get(k), "DOOR" if k in door else "STAT") for k, at, a in refs]
    room["cost"] = dict(triangles=sum(P[k].count for k, *_ in refs), draws=sum(len(P[k].merged()) for k, *_ in refs), placed=len(refs), models=len({k for k, *_ in refs}), solids=len(S))
    parts = dict(passage=("HallPassage", "ArchDoor"), hall=("HallNave", "HallBlock", "HallSleeper", "HallLintel"), cell=("HallCell",), chamber=("HallChamber", "HallEyeBlock", "HallLid"))
    room["cost"]["rooms"] = {n: sum(P[k].count for k, *_ in refs if k.startswith(q)) for n, q in parts.items()}
    print(room["cost"])
    left = lambda i, at, why, **k: dict(id=i, at=at, why=why, **k)
    things = [dict(id="chest", piece="saxhleel log chest", role="container", put=dict(fills="cell-chest"), owner="free", contents="the place's reward", lock=3, must=True, why="the one chest of the drowned hall, on the dry floor of the side cell; its lock has no key"),
              it("cell-urn", "woven urn", "store", "a temple jar, still stopped", fills="cell-w"), it("cell-urn-2", "painted urn", "store", "another, empty", fills="cell-e"),
              *[it(f"urn-{i}", p, "store", w, fills=f"ring-{i}") for i, p, w in RING]]
    furnish = dict(room="DrownedHall", kind="temple", about="a temple nobody has used since the sea came in; pottery stands where it was left on the dry floors, and nothing loose is left in the water", no_loose="the sea took whatever was loose: only what is too heavy to float still stands, and the one chest holds what was put away", things=things,
                   left_free=[left("eye", "eye", "the giant's other eye lies here, an item of ours"), left("dark-way", "enter", "the first room has no light of its own; it is the dark the player walks into"), left("dark-cell", "store", "the side cell is found by carrying a light"), left("block", "empty-block", "nothing stands on it: that is what the twelve figures are looking at"), left("water", "zone:H", "a flooded floor; whatever could float or rot is gone"),
                              left("first", "zone:A", "waist deep in the sea"), left("deep", "zone:P", "under water"), *[left(f"wall-{z}{w}", "zone:"+z, "bare temple stone; the carving is on the three lintels", wall=w) for z in "AHCU" for w in "nesw"]])
    write("DrownedHall", room, furnish, S, tris(P, refs))
    return room


def DEEP():
    return hall.DEEP


def headhall():
    """The home in the giant's head, written in the place's own metres (x east, y north) with its floor at 0, as the outdoor spaces are."""
    P = {**models.pieces(["head"]), "HeadBoards": headroom.boards()}
    if hasattr(head, "climb"):       # the steps need headroom that only the head's own shell can give (asked for on pull request 10)
        P["HeadSteps"] = headroom.steps()
    hx, hy, ha, hz = plan.HEAD
    z0 = hz+headroom.DECK
    refs = [(k, (hx, hy, hz-z0), ha) for k in ("Head", "HeadHall", "HeadBoards", "HeadSteps") if k in P]
    S = [q for k, at, a in refs for q in boxed(P[k], at, a)]
    w = lambda u, v, z=0.: [round(q, 3) for q in (*plan.at(plan.HEAD, u, v)[:2], z)]
    put = lambda i, role, u, v, b, e, built=False: dict(id=i, role=role, position=[*w(u, v), round(ha+b, 4)], extent=list(e), built=built)
    H = math.pi/2
    C = np.array([w(u, v)[:2] for u in (-2.5, 2.5) for v in (-5.1, -.3)])
    DIVER, BOAT = "Tsatva-Ru the diver", "the boatman"
    res = [put("berth-1", "berth", 1.90, -3.30, H, (2.1, .95, 1.3)), put("berth-2", "berth", -.95, -4.66, 0., (2.1, .95, 1.3)), put("back", "chest", .60, -4.72, 0., (1.2, .65, .8)), put("board", "table", 1.90, -.98, H, (1.4, .95, .9)),
           put("jars", "store", 1.80, -4.72, 0., (.75, .6, 1.2)), put("steps", "way", -2.08, -1.7, 0., (.9, 3.2, 3.), True), put("aisle", "floor", .15, -2.5, H, (2.0, 1.02, .1)), put("foot", "store", -1.15, -.62, math.pi, (.6, .6, .6)), put("oils", "store", 1.30, -4.85, 0., (.32, .32, .4)), put("floats", "store", -1.33, -1.85, -H, (.5, .5, .6)), put("line", "store", -1.33, -1.25, -H, (.5, .5, .3))]
    room = dict(
        shell="HeadHall", slot="HeadHall", title="The Giant's Mouth", outdoors=True, world=[plan.ANCHOR[0], plan.ANCHOR[1], round(z0*U, 1)], turn=0,
        about="The divers' home, inside the giant's head. You walk in over the tongue. Two pallets lie at the back, a table with the week's finds stands by the jaw, and steps of spare blocks go up to the empty eye and out over the brow.",
        turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", built={"for": "the giant's head", "by": "Saxhleel", "holder": DIVER, "sleeps": 2},
        gives=dict(who=DIVER, before="the giant's head", use="home, open to anyone who walks in", open="always", lock="none", gives=[dict(kind="knowledge", what="the diver tells what lies under the last arch", new=False, at=["board"]), dict(kind="way", what="up the steps and out through the empty eye onto the brow", new=True, at=["steps"])],
                   why="docs/briefs/ysan.md, the head", made=""),
        lives=[dict(who=DIVER, use="berth", at="berth-1"), dict(who=BOAT, use="berth", at="berth-2")], operator=DIVER, arrival=[*w(0, 1.6), round(ha+math.pi, 4)],
        doors=[dict(slot="the mouth", kind="way in", position=[*w(0, 1.6), round(ha+math.pi, 4)], arrival=[*w(0, 1.6), round(ha+math.pi, 4)])],
        bounds=dict(lo=[*np.round(C.min(0), 3).tolist(), 0.], hi=[*np.round(C.max(0), 3).tolist(), 3.5]), zones=[dict(zone="A", lo=[*np.round(C.min(0), 3).tolist(), 0.], hi=[*np.round(C.max(0), 3).tolist(), 3.5], floor=24., headroom=3.4)],
        checks={"middle": w(.2, -2.6), "steps-foot": w(-2.05, -3.62)}, routes=dict(eye=[w(-2.05, -3.5), w(-2.05, -.6, headroom.TOP-headroom.DECK), w(-2.8, .25, 3.04)]),
        views={k.split("/")[1]: [w(*v[0][:2], v[0][2]-headroom.DECK), w(*v[1][:2], v[1][2]-headroom.DECK), v[2]] for k, v in insides.VIEWS.items() if k.startswith("HeadHall")},
        uses=[dict(use="sleep", at=w(.6, -4.2), size=[1.8, 4.4]), dict(use="eat", at=w(1.5, -1.2), size=[1.8, 1.8])], serves=[], reserves=res, spots=[], walls=[], windows=[], plants=[],
        fires=[dict(id="hall-lamp", kind="lantern", at=w(0, -2.2, round(4.47-.59-headroom.DECK, 3)), light=True, fixture="HeadHall", same_as="the row of ARGYsaHeadHall in draft/fires.json: one lamp, written once in the game")], lights=[], mostLightsAtOneSpot=1,
        people=[dict(who=DIVER, at="board-1", side="front", does="sorts what she brought up")], faults=[])
    room["cost"] = dict(triangles=sum(P[k].count for k in ("HeadHall", "HeadBoards", "HeadSteps") if k in P), solids=len(S))
    print(room["cost"])
    bed = lambda i, who, spot, why: dict(id=i, piece="sleeping pallet", role="bed", put=dict(fills=spot), user=who, must=True, why=why)
    things = [bed("bed-1", DIVER, "berth-1", "she sleeps along the jaw, her head to the back"), bed("bed-2", BOAT, "berth-2", "he sleeps across the back, out of the draught"),
              dict(id="chest", piece="household chest", role="container", put=dict(fills="back"), owner=DIVER, contents="household", lock=1, must=True, why="dry clothes for two and what she will not sell; the key is on her belt"),
              it("board-1", "small table", "table", "what came up this week is sorted here, by the light from the mouth", fills="board"),
              dict(id="finds", role="goods", put=dict(on="board-1"), goods="household", owner=DIVER, amount="full", items=["ArgonianLakeHouse.esl:00000B", "ArgonianLakeHouse.esl:00000B", "Skyrim.esm:0AEBF7", "Here There Be Monsters - Curse of Cipactli.esp:0FA8E5", "Here There Be Monsters - Curse of Cipactli.esp:0FA8E5", "Here There Be Monsters - Curse of Cipactli.esp:800BD9", "ccBGSSSE025-AdvDSGS.esm:000BC6", "King of the Murkmire.esp:0B7A9B", "King of the Murkmire.esp:098ECC"], why="two cups, a cooked fish and his bone flute; beside them her catch: opened oysters with the knife, a shell and a lump of raw amber, all from the bight"),
              it("seat-1", "stool", "seat", "hers, with her back to the light", at="board-1", side="front", gap=.04, slide=0), it("seat-2", "stool", "seat", "his", at="board-1", side="right", gap=.04),
              it("nets", "net basket", "store", "the bag she brings things up in, still wet", fills="foot"),
              it("jar", "tall jar", "store", "fresh water", fills="jars"), it("oil", "murk jar", "store", "oil for the skin, against the cold of the water", fills="oils"),
              it("rug", "rush rug", "dressing", "always damp", fills="aisle"), it("basket", "lidded basket", "store", "net floats and line", fills="floats"), it("rope", "rope coil", "store", "the line tied to a diver's waist", fills="line")]
    furnish = dict(room="HeadHall", kind="home", about="a home for two who work the water, with no door to shut; the steps to the eye are the coolest seat in Ysan", things=things,
                   left_free=[dict(id="way", at="steps", why="the way up to the empty eye"), dict(id="mouth", at="door-1", why="the open mouth"), *[dict(id="wall-"+q, at="zone:A", wall=q, why="the inside of a carved head: nobody would drive a peg into it") for q in "nesw"]])
    write("HeadHall", room, furnish, S, tris(P, refs))
    return room


def main():
    r = drowned()
    headhall()
    rows = [dict(slot=d["slot"], sig="DOOR", base=d["base"], building="the drowned hall", role="way out", kind=d["kind"], partner=d["partner"], locks=False, starts="shut", hinge=d["hinge"], room="rooms/DrownedHall",
                 position=next(q["position"] for q in r["refs"] if q["slot"] == d["slot"]), yaw=next(q["yaw"] for q in r["refs"] if q["slot"] == d["slot"]), arrival=[round(v*U, 1) for v in d["arrival"][:3]]) for d in r["doors"]]
    rows[1]["opens"] = "from below only"
    (D/"interactions.json").write_text(json.dumps(rows, indent=1)+"\n")


if __name__ == "__main__":
    main()
