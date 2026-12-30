"""A room of the show as the game's side reads it: room.json, furnish.json and solids.json, written from its Place. python cities/show-ayleid/record.py [scene ...] writes and checks them."""
import importlib
import json
import math
import sys

import numpy as np

import ground
from halls import Place, write

sys.path.append(str(ground.HERE.parents[1]/"kits"/"core"))
from furnish import check  # noqa: E402

ROOMS = dict(theatre="KeystoneHall", sculptor="SculptorsCourt", bath="BathHalls", library="BookTunnels", gemin="VaultsOfGemin", arches="ArchHouse")
SPACES = dict(library=("ReadingFloor", "reading floor", "library", "scholars read here, on top of the heap"), arches=("ArchYard", "yard", "yard", "the family cooks, eats and dries its washing here"))
KIND = dict(theatre="temple", sculptor="works", bath="temple", library="store", gemin="temple", arches="home")
GIVES = dict(theatre="a power from the last keystone; the lord's chest; the Enchanter's table", sculptor="the Sculptor's Knife; silver rods; the lord's chest", bath="the Bather's Ring on its hook; the bath-mistress's chest", library="spell tomes; the brothers' packs; the Fenlord's chest",
             gemin="the way itself, learned by touch; the Orma's chest", arches="two beds to let, elven things for sale, beer")


def r4(v):
    return [round(float(x), 4) for x in v]


def furniture(P):
    """The rows of furnish.json: what the kit made (it stands already), what is held, and the loose things."""
    made = [dict(id=t["id"]+"-made", made=f"{t['key']}: {t['size'][0]} by {t['size'][1]}, {t['size'][2]} high. Tried first: {t['tried']}", fixed="part of the building, cut or set with it", role=t["role"], put=dict(fills=t["id"]), why=t["why"], owner=t["owner"], **(dict(contents="household" if t["owner"] != "free" else "treasure", lock=t["lock"]) if t["role"] == "container" else {})) for t in P.things]
    held = [dict(r, must=r.get("must", False)) for r in P.furn]
    return made+held+P.loose


def record(scene, P, name, kind, outdoor=None):
    zones = [z for z in P.zones if not outdoor or z["zone"] == outdoor]
    Z = [dict(zone=z["zone"], lo=r4(z["lo"]), hi=r4(z["hi"]), floor=round((z["hi"][0]-z["lo"][0])*(z["hi"][1]-z["lo"][1]), 1), headroom=round(z["hi"][2]-z["lo"][2], 2)) for z in zones]
    T = P.world() if not outdoor else np.array([z["lo"] for z in zones]+[z["hi"] for z in zones])[:, None]
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    doors = []
    for i, d in enumerate(P.doors if not outdoor else []):
        s = 1. if d["base"] != "AyOakLeaf" else 1.
        t = d["turn"]
        a = [d["at"][0]-math.sin(t)*1.3*s, d["at"][1]+math.cos(t)*1.3*s, d["at"][2], t]
        doors.append(dict(slot=d["slot"], base="ARG"+d["base"], kind="entry", leaves=1, partner=d["slot"][:-3] if d["slot"].endswith("/in") else d["slot"]+"/in", position=r4([*d["at"], t]), arrival=r4(a), clear=[1.4, 2.5], says=d["says"]))
    res = []
    for t in P.things:
        role = "top" if t["top"] else dict(seat="seat", container="chest", store="store").get(t["role"], "store")
        w, d, h = (t["top"][0], t["top"][1], .5) if t["top"] else t["size"]
        res.append(dict(id=t["id"], role=role, position=r4([*t["at"][:2], t["at"][2]+(t["top"][2] if t["top"] else 0), t["turn"]]), extent=r4([w, d, h]), built=True))
    lights = [dict(kind="daylight" if any(w in q["fixture"] for w in ("day", "sun")) else "glow", id=q["id"], at=r4(q["at"]), radius=q["radius"], strength=round(min(1.6, q["watts"]/110), 2), colour=q["colour"], shadow=q["shadow"], fixture=q["fixture"]) for q in P.lights]
    return dict(shell=name, slot=f"ayleid/{scene}", title=name, turn=0, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", built=dict(by="the kit ayleid-white", holder=""), gives=GIVES[scene],
                arrival=doors[0]["arrival"] if doors else r4([*np.mean([zones[0]["lo"][:2], zones[0]["hi"][:2]], 0), zones[0]["lo"][2], 0]), doors=doors, bounds=dict(lo=r4(lo), hi=r4(hi)), zones=Z, reserves=res, uses=[], serves=[], spots=[], held=[], walls=[], windows=[], plants=P.plants if not outdoor else [],
                fires=P.fires, lights=lights, waters=[dict(outline=[r4(p) for p in w["outline"]], level=round(w["at"][2], 3), what=w.get("what", "")) for w in P.water], views={}, people=[], refs=[dict(id=f"ayleid/{name}/{i}", mesh="ARG"+k, type="DOOR" if k in ("AyLeaf", "AyOakLeaf", "AyBookDoor", "AyGeminDark") else "STAT", position=r4((x, y, z)), yaw=round(a, 5)) for i, (k, x, y, z, a) in enumerate(P.refs)] if not outdoor else [])


def fold(scene, P, name, kind, sort="rooms", outdoor=None, quiet=False):
    d = ground.HERE/"draft"/sort/name
    d.mkdir(parents=True, exist_ok=True)
    rec = record(scene, P, name, kind, outdoor)
    if outdoor:
        rec["world"] = [round((ground.AT[scene][0])*70, 1), round(ground.AT[scene][1]*70, 1), 0.]
        z = next(z for z in P.zones if z["zone"] == outdoor)
        m = (np.array(z["lo"][:2])+z["hi"][:2])/2
        sol = [s for s in P.world(True) if np.hypot(*(s[0][:2]-m)) < 12]
    else:
        sol = P.world(True)
        np.save(d/"shell.npy", P.world())
    write(d/"room.json", rec)
    check.write_solids(d/"solids.json", sol)
    rows = furniture(P)
    body = dict(room=name, kind=kind, about=rec["gives"], things=rows, left_free=P.free)
    write(d/"furnish.json", body)
    return d


def shapes(d):
    rec, fur = json.loads((d/"room.json").read_text()), json.loads((d/"furnish.json").read_text())
    s = d/"shell.npy"
    f, room = check.check(rec, fur, check.read_solids(d/"solids.json"), drawn=np.load(s) if s.exists() else None)
    return f, room


def main(want):
    for s in want or ROOMS:
        M = importlib.import_module(s)
        todo = [(M.inside(), ROOMS[s], KIND[s], "rooms", None)]
        if s in SPACES:
            todo.append((M.outside(), SPACES[s][0], "home", "outdoors", SPACES[s][1]))
        for P, name, kind, sort, out in todo:
            d = fold(s, P, name, kind, sort, out)
            print("==", name)
            check.main([str(d)])


if __name__ == "__main__":
    main(sys.argv[1:])
    print(len(Place.PIECES), "pieces")
