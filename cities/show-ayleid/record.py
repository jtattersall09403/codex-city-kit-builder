"""A room of the show as the game's side reads it: room.json, furnish.json and solids.json, written from its Place. python cities/show-ayleid/record.py [scene ...] writes and checks them."""
import importlib
import json
import math
import sys

import numpy as np
import shapely

import ground
from halls import Place, write

sys.path.append(str(ground.HERE.parents[1]/"kits"/"core"))
from furnish import check  # noqa: E402

ROOMS = dict(theatre="KeystoneHall", sculptor="SculptorsCourt", bath="BathHalls", library="BookTunnels", gemin="VaultsOfGemin", arches="ArchHouse")
SPACES = dict(gemin=("WardenBank", "warden", "ring", "The ruin-warden visits the bank at the foot of the cleft."), bath=("WestSpring","spring","ring","The flower altar and its offerings on the west rim."), sculptor=("ShaftFoot", "foot", "ring", "Rain jars and a bench for the carriers of silver."), theatre=("StageFloor", "stage", "ring", "A keystone stands between the benches of the singers and players."), library=("ReadingFloor", "reading floor", "ring", "scholars read here, under the half dome"), arches=("ArchYard", "yard", "works", "the family cooks, eats and dries its washing here"))
KIND = dict(theatre="temple", sculptor="works", bath="temple", library="temple", gemin="temple", arches="home")
GIVES = dict(theatre="a power from the last keystone; the lord's chest; the Enchanter's table", sculptor="the Sculptor's Knife; silver rods; the lord's chest", bath="the Bather's Ring on its hook; the bath-mistress's chest", library="three teaching volumes on dry-board for Alteration, Enchanting and Illusion, an Adept Alteration tome on the reading stand, the brothers' packs and the Fenlord's chest",
             gemin="the Orma Shoes, the scholars’ tablets and the Conclave’s chest", arches="two beds to let, elven things for sale, beer")


def r4(v):
    return [round(float(x), 4) for x in v]


def outline_layers(T):
    """Slice the made mesh. Project its clipped edges per band, keeping separate feet."""
    a = T.reshape(-1, 3)
    b = np.roll(T, -1, axis=1).reshape(-1, 3)
    height = float(a[:, 2].max())
    cuts = [z for z in (0, .05, .3, .6, .9, 1.2, 1.6, 2.0) if z < height-.01] + [height]
    layers = []
    for low, high in zip(cuts, cuts[1:]):
        # Include horizontal edges and cut each sloping one on the two planes.
        mask = (np.minimum(a[:, 2], b[:, 2]) < high + 1e-5) & (np.maximum(a[:, 2], b[:, 2]) >= low)
        p, q = a[mask], b[mask]
        if not len(p):
            continue
        dz = q[:, 2] - p[:, 2]
        planes = np.clip(np.column_stack((p[:, 2], q[:, 2])), low, high)
        u = (planes - p[:, 2, None]) / np.where(abs(dz) > 1e-8, dz, 1)[:, None]
        u[abs(dz) <= 1e-8] = [0, 1]
        lines = p[:, None, :2] + u[:, :, None] * (q-p)[:, None, :2]
        paths = shapely.linestrings(lines)
        connected = shapely.union_all(shapely.buffer(paths, .011, quad_segs=2))
        outlines = [np.round(part.convex_hull.simplify(.004).exterior.coords[:-1], 4).tolist()
                    for part in shapely.get_parts(connected)]
        layers.append(dict(z=r4([low, high]), outlines=outlines))
    return layers


def measure(t):
    """Build a furnishing-table entry from the kit's own triangles, never from a held asset."""
    key = t["key"]
    # Co-located carvings and fittings belong to this furnishing. Include
    # every triangle in the measured layers, even across export boundaries.
    parts = [Place.PIECES[k] for k in (key, *t.get("fittings", ()))]
    T = np.concatenate([r[0].reshape(-1, 3, 3) for mesh in parts
                        for rows in mesh.parts.values() for r in rows])
    lo, hi = T.min((0, 1)), T.max((0, 1))
    kind = {"dressing": "store", "light": "store"}.get(t["role"], t["role"])
    entry = dict(form="ayleid-white:ARG"+key, kind=kind, size=r4(hi-lo), middle=r4((hi+lo)[:2]/2),
                 front="+y", layers=outline_layers(T), tops=[], suits="Ayleid ruins")
    if t["top"]:
        width, depth, z = t["top"]
        y, head = 0., None
        if key in ("AyCabinet", "AyTomePress"):
            # The cabinet is authored from the back. Board one lies between its half columns.
            y = .25
            if key == "AyCabinet":
                width, depth, z, head = 1.48, .4, .595, .385
            else:
                head = .418
            entry["kind"] = "shelf"
        entry["tops"] = [dict(z=z, head=head, outline=[[i*width/2, y+j*depth/2] for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])]
    if kind in ("container", "table") or entry["kind"] == "shelf":
        entry["use"] = [dict(side="+y", stand=[0., round(float(hi[1]+.36), 3)])]
    if kind == "seat":
        entry["enter"] = [dict(side="+y", stand=[0., round(float(hi[1]+.36), 3)])]
    return entry


def word(t):
    # Some benches are reserved exclusively for sitting. Other benches have
    # different lengths of clear bearing. Their table entries must not collide.
    top = " ".join(f"{v:g}" for v in t["top"]) if t["top"] else ""
    # An attached lock or tool changes the measured footprint of the
    # assembly. A plain chest must keep its own entry in the shared table.
    assembly="+".join([t["key"],*t.get("fittings",())])
    return f"ayleid {assembly} {top}".rstrip()


def register(P, name):
    # The kit supplies the rendered models. For the furnishing proof separate them
    # from the shell so that each outline is checked against its neighbours once.
    pieces = {}
    shell = Place(name)
    # Pickups are checked against the bearing separately in route.py.
    items={r["model"] for r in json.loads((ground.KIT/"items.json").read_text())}
    shell.refs = [r for r in P.refs if "ARG"+r[0] not in items]
    # The ring and its hook occupy the same hanging position. Resolve
    # the goods against the supporting wall, then test the hook at its eye.
    if name=="BathHalls":
        shell.refs=[r for r in shell.refs if r[0]!="AyRingHook"]
    for t in P.things:
        for key in (t["key"], *t.get("fittings", ())):
            # Require the exact shared datum. Only the check's shell is
            # separated. The exported room retains every reference.
            shell.refs.remove((key, *t["at"], t["turn"]))
        if word(t) not in pieces:
            pieces[word(t)] = measure(t)
    if pieces:
        path = ground.KIT.parent/"core"/"furnish"/"made"/f"ayleid-{name}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dict(pieces=pieces), separators=(",", ":"))+"\n")
    return shell, pieces


def furniture(P):
    rows = []
    for t in P.things:
        row = dict(id=t["id"], piece=word(t), made=f"{t['key']}, tried {t['tried']}",
                   fixed="Stonework set into the floor", role=t["role"], put=dict(fills=t["id"]+"-foot"),
                   why=t["why"], owner=t["owner"])
        if t["role"] == "container":
            row.update(contents="household" if t["owner"] != "free" else "treasure", lock=t["lock"])
        rows.append(row)
    return rows+[dict(r, must=r.get("must", False)) for r in P.furn]+P.loose


def record(scene, P, name, kind, outdoor=None, pieces=None):
    zones = [z for z in P.zones if not outdoor or z["zone"] == outdoor
             or (outdoor=="yard" and z["zone"].startswith("porch-"))]
    Z = [dict(zone=z["zone"], lo=r4(z["lo"]), hi=r4(z["hi"]), floor=round((z["hi"][0]-z["lo"][0])*(z["hi"][1]-z["lo"][1]), 1), headroom=round(z["hi"][2]-z["lo"][2], 2)) for z in zones]
    T = P.world() if not outdoor else np.array([z["lo"] for z in zones]+[z["hi"] for z in zones])[:, None]
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    doors = []
    for i, d in enumerate(P.doors if not outdoor else []):
        t = d["turn"]
        a = [d["at"][0]-math.sin(t)*1.3, d["at"][1]+math.cos(t)*1.3, d["at"][2], t]
        doors.append(dict(slot=d["slot"], base="ARG"+d["base"], kind="entry", leaves=1, partner=d["slot"][:-3] if d["slot"].endswith("/in") else d["slot"]+"/in", position=r4([*d["at"], t]), arrival=r4(a), clear=[1.4, 2.5], says=d["says"]))
    if doors:
        arrival = doors[0]["arrival"]
    elif outdoor == "yard":
        arrival = r4([5.65, -9.15, lo[2], 0.])
    elif outdoor == "warden":
        arrival = r4([4.9, 10.56, lo[2], -math.pi/2])
    elif outdoor == "spring":
        arrival = r4([hi[0]-.35, 0., lo[2], math.pi/2])
    elif outdoor == "reading floor":
        arrival = r4([-1.25, .6, lo[2], 0.])
    elif outdoor == "stage":
        # Enter from the tiers, facing the screen. The centre has the upright.
        arrival = r4([(lo[0]+hi[0])/2, hi[1]-.9, lo[2], math.pi])
    else:
        arrival = r4([*np.mean([zones[0]["lo"][:2], zones[0]["hi"][:2]], 0), zones[0]["lo"][2], 0])
    res = list(getattr(P, "shelf_tops", []))
    for t in P.things:
        piece = pieces[word(t)] if pieces else measure(t)
        role = dict(seat="seat", container="chest").get(t["role"], "store")
        x, y, z = t["at"]
        turn = t["turn"]
        dx, dy = piece["middle"]
        c, s = math.cos(turn), math.sin(turn)
        res.append(dict(id=t["id"]+"-foot", role=role, position=r4([x+c*dx-s*dy, y+s*dx+c*dy, z, turn]),
                        extent=piece["size"], built=True))
    lights = [dict(kind="daylight" if any(w in q["fixture"] for w in ("day", "sun")) else "glow", id=q["id"], at=r4(q["at"]), radius=q["radius"], strength=round(min(1.6, q["watts"]/110), 2), colour=q["colour"], shadow=q["shadow"], fixture=q["fixture"]) for q in P.lights]
    return dict(shell=name, ref_units_per_metre=70, ref_turns="clockwise radians", slot=f"ayleid/{scene}", title=name, turn=0, turns="counter-clockwise seen from above, radians; a turned thing looks along its own +y", built=dict(by="the kit ayleid-white", holder=""), gives=GIVES[scene],
                arrival=arrival, doors=doors, bounds=dict(lo=r4(lo), hi=r4(hi)), zones=Z, reserves=res, uses=[], serves=[], spots=[], held=[], walls=[], windows=[], plants=P.plants if not outdoor else [],
                fires=P.fires, lights=lights, waters=[dict(outline=[r4(p) for p in w["outline"]], level=round(w["at"][2], 3), what=w.get("what", "")) for w in P.water], views={}, people=[], refs=[dict(id=f"ayleid/{name}/{i}", mesh="ARG"+k, type="DOOR" if k in ("AyLeaf", "AyWellDoor", "AyOakLeaf", "AyBookDoor", "AyGeminDark") else "STAT", position=r4((70*x, 70*y, 70*z)), yaw=round(-a, 5)) for i, (k, x, y, z, a) in enumerate(P.refs)] if not outdoor else [])


def fold(scene, P, name, kind, sort="rooms", outdoor=None, quiet=False):
    d = ground.HERE/"draft"/sort/name
    d.mkdir(parents=True, exist_ok=True)
    shell, pieces = register(P, name)
    rec = record(scene, P, name, kind, outdoor, pieces)
    # A preview reference for a pickup has the item id at intake, not a
    # second static copy on the same surface.
    for item in json.loads((ground.KIT/"items.json").read_text()):
        for ref in rec["refs"]:
            if ref["mesh"] == item["model"]:
                ref["item"] = f"{ground.KIT.name}:{item['id']}"
                row, = (r for r in P.loose if ref["item"] in r["items"])
                ref["goods"] = row["id"]
    if getattr(P,"moving_water",None):
        rec["moving_water"]=P.moving_water
    if scene == "gemin" and not outdoor:
        if P.lights or P.fires or rec.get("windows"):
            raise ValueError("There is no fixed light in the Orma vaults")
        rec["visitor_light"] = True
        rec["sound_sockets"] = P.sound_sockets
    if scene in ("bath", "gemin") and not outdoor:
        # One connected cell. The water plane also passes through the dive tunnels.
        rec["water"], = {w["level"] for w in rec["waters"]}
        rec["dive"] = True
    if outdoor:
        rec["world"] = [round((ground.AT[scene][0])*70, 1), round(ground.AT[scene][1]*70, 1), 0.]
        z = next(z for z in P.zones if z["zone"] == outdoor)
        m = (np.array(z["lo"][:2])+z["hi"][:2])/2
        sol = [s for s in shell.world(True) if np.hypot(*(s[0][:2]-m)) < 12]
    else:
        sol = shell.world(True)
    np.save(d/"shell.npy", shell.world())
    write(d/"room.json", rec)
    check.write_solids(d/"solids.json", sol)
    rows = furniture(P)
    body = dict(room=name, kind=kind, about=SPACES[scene][3] if outdoor else rec["gives"], things=rows, left_free=P.free)
    if any(t["key"] == "AyBowlStand" for t in P.things):
        body["fixed"] = dict(ARGAyBowlStand="The basin, stem and foot form one piece of carved stone.")
    if name == "BookTunnels":
        body.setdefault("fixed", {})["ARGAyBookDoor"] = "Salvaged shelf boards hang from hinges in the arch at the foot of the fallen dome."
    if scene == "bath" and name == "BathHalls":
        body.setdefault("fixed", {})["ARGAyWelkyndCup"] = "The fluted stone foot is mortared to the warm ledge beneath the ring hook."
    write(d/"furnish.json", body)
    return d


def shapes(d):
    rec, fur = json.loads((d/"room.json").read_text()), json.loads((d/"furnish.json").read_text())
    s = d/"shell.npy"
    f, room = check.check(rec, fur, check.read_solids(d/"solids.json"), drawn=np.load(s) if s.exists() else None)
    return f, room


def main(want, plans=False):
    faults = 0
    for s in want or ROOMS:
        M = importlib.import_module(s)
        todo = [(M.inside(), ROOMS[s], KIND[s], "rooms", None)]
        if s in SPACES:
            todo.append((M.outside(), SPACES[s][0], "home" if SPACES[s][2] == "yard" else SPACES[s][2], "outdoors", SPACES[s][1]))
        for P, name, kind, sort, out in todo:
            d = fold(s, P, name, kind, sort, out)
            print("==", name)
            # A local plan also shows the footprints reserved for held furniture.
            folder = ground.HERE.parents[1]/"work"/"scratch"/"ayleid-plans"
            folder.mkdir(parents=True, exist_ok=True)
            faults += check.main([str(d)]+(["--plan",str(folder/(name+".png"))] if plans else []))
            if name == "BathHalls":
                import bathhall_ay as B
                # Explorer hangs a single object 20 mm forward of the pose.
                things = json.loads((d/"furnish.json").read_text())["things"]
                ring, = [t for t in things if "Skyrim.esm:0877AB" in t.get("items", [])]
                hook, = [r for r in P.refs if r[0] == "AyRingHook"]
                _, x, y, z, a = hook
                eye = (x-B.EYE_PROJECTION*math.sin(a), y+B.EYE_PROJECTION*math.cos(a),
                       z-B.EYE_DROP-B.EYE_RADIUS)
                if not ring.get("pose"):
                    print("No resolved hanging position for the Bather's Ring")
                    faults += 1
                    continue
                u, v, h, b = ring["pose"]
                top = (u-.02*math.sin(b), v+.02*math.cos(b), h+.02)
                if math.dist(top, eye) > .006 or ring["wide"] != .32:
                    print("Bather's Ring misses the eye", top, eye)
                    faults += 1
    return int(bool(faults))


if __name__ == "__main__":
    status = main([s for s in sys.argv[1:] if s!="--plan"], "--plan" in sys.argv)
    print(len(Place.PIECES), "pieces")
    sys.exit(status)
