"""The files that say where everything of both places stands: refs, doors, fires, held pieces, water, plants, spaces and the ground. spaces.py calls main() when it has run whole."""
import hashlib
import json
import math

import numpy as np

import land
import models
import yard
from furnishing import PLACE, U, turn
from land import ground, hedge, world

PRE = dict(coldbrine="ARGCb", marshgate="ARGMg")
SAY = dict(PanWall="the wall round a pan", PanFloor="the floor of a pan", Heap="a raked heap of salt", Hedge="a length of the hedge", Bed="the channel's bed", Bars="iron bars between the roots", Dark="the black of a passage")
r3 = lambda q: [round(float(v), 3) for v in q]


def put(f, x):
    f.write_text(json.dumps(x, indent=1)+"\n")


def section(place, k):
    if place == "marshgate":
        return "marshgate/"+("hedge" if k.startswith(("Hedge", "Bed", "Bars")) else "house" if k in ("House", "Frame", "Stair", "Hearth", "Rope") else "gap")
    return "coldbrine/"+("pans" if k.startswith(("Pan", "Heap", "Well")) and not k.startswith("PanHouse") else "hollow" if k == "Hollow" else "older-shaft" if k == "Adit" else "yard")


def refs(place):
    rows = []
    for k, x, y, a, z, s in models.refs(place):
        i = hashlib.sha1(f"{place} {k} {round(float(x), 1)} {round(float(y), 1)} {round(float(a), 1)}".encode()).hexdigest()[:16]
        what = next((v for q, v in SAY.items() if k.startswith(q)), k)
        rows.append(dict(id=f"{place}/{i}", key=PRE[place]+k, section=section(place, k), pos=world(x, y, z), turn=round(-math.remainder(a, math.tau), 6), scale=s, what=what))
    if len({r["id"] for r in rows}) != len(rows):
        raise SystemExit("two pieces share one id")
    return rows


# ---------------------------------------------------------------- doors
def doors(rooms):
    """Outside and inside of every way in. rooms: {name: room.json}."""
    out = []
    inner = {d["slot"]: (n, d) for n, r in rooms.items() for d in r["doors"]}
    leaf = {n: (k, b, *yard.DOORS[b]) for n, k, b in (("coldbrine/panhouse", "PanHouseDoor", "PanHouse"), ("coldbrine/hut", "HutDoor", "Hut"), ("coldbrine/shed", "ShedDoor", "Shed"))}
    wide = dict(PanHouse=(yard.DW, yard.DH), Hut=(yard.HW, yard.HH), Shed=(yard.SW, yard.SHH))
    at = {r[0]: r for r in models.refs("coldbrine")}

    def row(slot, building, key, x, y, z, a, arr, h, what, partner, **k):
        return dict(id=slot, slot=slot, building=building, kind="entry", key="ARGCb"+key, pos=world(x, y, z), turn=round(-math.remainder(a, math.tau), 4), middle=world(x, y, z+h/2), arrival=world(*arr), facing=round(-math.remainder(a, math.tau), 4), what=what, partner=partner, **k)
    for slot, (k, b, u, v, *_) in leaf.items():
        q = land.YARD[b]
        side = -1 if v < 0 else 1
        s = turn((u, v+side*1.35), q[2])+q[:2]
        hx, hy, ha, hz = at[k][1:5]
        out.append(row(slot, b, k, hx, hy, hz, ha, (*s, max(ground(*s), q[3]-.3)), wide[b][1], {"PanHouse": "the pan-house door", "Hut": "the hut's door", "Shed": "the bunk shed's door: its lock and its bar are on this side"}[b], slot+"/in", **({"lock": "locked and barred outside"} if b == "Shed" else {})))
    for slot, (k, x, y, a, z, s) in yard.dark_site():
        o = turn((0, 1.45), a)
        building, _, partner = dict([("coldbrine/headframe", ("headframe", 0, "coldbrine/mine/shaft")), ("coldbrine/hollow", ("hollow", 0, "coldbrine/mine/hole")), ("coldbrine/older-shaft", ("older shaft", 0, "coldbrine/mine/older"))])[slot]
        zz = z if building == "headframe" else ground(x+o[0], y+o[1]) if building == "older shaft" else land.HOLLOW["floor"]+.05
        out.append(row(slot, building, k, x, y, z, a, (x+o[0], y+o[1], max(zz, z)), 2.2*s, "the way down into the mine: a dark passage, no leaf", partner))
    for slot, (n, d) in inner.items():
        p, r = d["position"], d["arrival"]
        t = -math.remainder(p[3], math.tau)
        out.append(dict(id=slot, slot=slot, building=n, kind=d["kind"], key=d["base"], room=f"rooms/{n}", pos=[round(v*U, 1) for v in p[:3]], turn=round(t, 4), middle=[round(v*U, 1) for v in (*p[:2], p[2]+d["clear"][1]/2)], arrival=[round(v*U, 1) for v in r[:3]], facing=round(-math.remainder(r[3], math.tau), 4), what=d["says"], partner=d["partner"]))
    return out


# ---------------------------------------------------------------- water, plants, smoke
def water():
    import pans
    import rocks
    C = [dict(id=f"coldbrine/pan-{i+1}", what=f"{land.NAMES[i]}: clear, quite still, a finger deep over a floor that has the tint. The water has no colour of its own", at=world(*np.mean(ring, 0), z), level=round(z*U, 1), depth=round(pans.DEEP*U, 1), outline=[world(*p, z)[:2] for p in ring], flow=0, kind="brine") for i, (z, ring) in enumerate(pans.waters())]
    C += [dict(id="coldbrine/hollow", what="the hollow's pool: clear brine, quite still", at=world(*np.mean(ring, 0), z), level=round(z*U, 1), outline=[world(*p, z)[:2] for p in ring], flow=0, kind="brine") for z, ring in rocks.waters()]
    C.append(dict(id="coldbrine/mine-pool", room="rooms/Mine", what="the black pool: one level water, black, quite calm, 2 metres deep", at=[0., 0., 0.], level=0., outline=[[round(v*U, 1) for v in p] for p in ((-9.8, -9.8), (9.8, -9.8), (9.8, 9.8), (-9.8, 9.8))], flow=0, kind="brine"))
    e = [hedge(s, u) for s, u in ((-1., -land.BANK), (land.HLEN+1, -land.BANK), (land.HLEN+1, land.BANK), (-1., land.BANK))]
    M = [dict(id="marshgate/channel", what="the channel under the hedge: the world's own water at height 0, black in the shade, still. Nothing to place: LAND.npz cuts its ditch", at=world(*hedge(land.HLEN/2, 0)), level=0., outline=[world(*p)[:2] for p in e], flow=0, kind="the world's")]
    return dict(coldbrine=C, marshgate=M)


def plants():
    """Mangroves and reeds, held, at the hedge's two ends and along the lake's shore, so that it passes into the country. They keep off the road, the gap and the mine."""
    import random
    from shapely.geometry import Point
    R = random.Random(11)
    out = []

    def row(kind, x, y, tall, want):
        z = float(ground(x, y))
        if any(math.hypot(x-o["_"][0], y-o["_"][1]) < (3.6 if kind == "tree" else 1.2) for o in out if o["kind"] == kind):
            return
        if land.ROADLINE.distance(Point(x, y)) < 7 or not land.XS[0]+2 < x < land.XS[-1]-2 or not land.YS[0]+2 < y < land.YS[-1]-2:
            return
        out.append(dict(id=f"marshgate/{'mangrove' if kind == 'tree' else 'reed'}-{len(out)+1}", kind=kind, at=world(x, y, z), tall=round(tall, 2), turn=round(R.uniform(0, 6.28), 2), want=want, _=(x, y)))
    M, W = "a mangrove, held, on its own legs", "a stand of reed, held"
    for s, d in ((-3.5, -1), (land.HLEN+3.5, 1)):                   # the crown comes down in steps past each end
        for i in range(60):
            t, u = abs(R.gauss(0, 7.)), R.gauss(0, 5.5)
            p = hedge(s+d*t, u)
            z = float(ground(*p[:2]))
            if -.95 < z < .9 and sum(o["kind"] == "tree" for o in out) < (7 if d < 0 else 15):
                row("tree", *p[:2], max(4., 10.5-.45*t+R.uniform(-1, 1)), M)
    n = 0
    for i in range(4000):                                          # the lake's shore, south-west of the hedge, and the edges of the ditch's two mouths
        x, y = R.uniform(-75, 60), R.uniform(-110, 20)
        z = float(ground(x, y))
        s, u = land.hedge_su(x, y)
        near = min(math.hypot(x-h[0], y-h[1]) for h in (hedge(-3, 0), hedge(land.HLEN+3, 0)))
        if -.55 < z < .12 and near < 34 and not (0 < s < land.HLEN and abs(u) < 8) and n < 60:
            k = len(out)
            row("leafy", x, y, R.uniform(1.2, 2.1), W)
            n += len(out) > k
    for o in out:
        del o["_"]
    return out


def smoke():
    q = land.YARD["PanHouse"]
    F = [dict(id=f"coldbrine/chimney-{i+1}", kind="smoke", at=world(*(turn((x, y), q[2])+q[:2]), q[3]+top+.05), fixture="ARGCbPanHouse", what="grey and slow, day and night") for i, (x, y, top) in enumerate(yard.CHIMNEYS)]
    q = land.YARD["Hut"]
    F.append(dict(id="coldbrine/hut-pipe", kind="smoke", at=world(*(turn((1.5, .55), q[2])+q[:2]), q[3]+4.72), fixture="ARGCbHut", what="thin, by night"))
    return F


def basket():
    import house
    x, y = house.BASKET
    p = hedge(land.GAP-x-.02, y)
    return dict(id="marshgate/basket", kind="brazier", at=world(*p[:2], house.ground(x, y)+house.BASKET_BED), width=.64, light=True, fixture="ARGMgBasket", what="from dusk")


# ---------------------------------------------------------------- the whole
def spaces(made, bare):
    out = dict(coldbrine=[], marshgate=[])
    for S in made.values():
        r = S.record
        x0, y0, x1, y1 = S.zone
        w = lambda u, v, z=0.: world(*S.out(u, v), S.z+z)
        ax, ay, az, at = r["arr"]
        m = ((x0+x1)/2, (y0+y1)/2)
        out[S.place].append(dict(id=S.name, name=r["title"], use="home" if S.name == "WardensHouse" else "yard", **{"for": r["about"]}, holder=r["whose"], ground=round(S.z*U, 1), outline=[w(*p)[:2] for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
                                 ways_in=[dict(at=w(ax, ay, az), **{"from": "the way"}, main=True)], ways=[dict(line=[w(ax, ay, az), w(*m)], wide=1.2, **{"for": "people"})], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[],
                                 views=[dict(eye=w(ax, ay, az+1.65), target=w(*m, .8))]))
    for b in bare:
        (x, y), (hx, hy) = b["at"], b["half"]
        a = land.HTURN if b["place"] == "marshgate" else 0.
        c = [turn((sx*hx, sy*hy), a)+(x, y) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out[b["place"]].append(dict(id=b["name"], name=b["title"], use=b["use"], **{"for": b["about"]}, holder=b["whose"], ground=round(float(ground(x, y))*U, 1), outline=[world(*p, 0)[:2] for p in c], ways_in=[], ways=[], pitches=[], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[]))
    return out


def held(made, bare):
    out = dict(coldbrine=[], marshgate=[])
    for S in made.values():
        for h in S.held:
            p = [*S.out(*h["at"][:2]), S.z+h["at"][2]]
            q = {k: v for k, v in h.items() if k not in ("at", "turn")}
            out[S.place].append({**q, "space": S.name, "id": f"{S.place}.{S.name}.{h['id']}", "pos": world(*p), "rot": [0., 0., round(-(h["turn"]+S.a) % math.tau, 5)], "metres": r3(p)})
    for b in bare:
        for h in b["held"]:
            q = {k: v for k, v in h.items() if k not in ("at", "turn")}
            out[b["place"]].append({**q, "space": b["name"], "id": f"{b['place']}.{b['name']}.{h['id']}", "pos": world(*h["at"]), "rot": [0., 0., round(-h["turn"] % math.tau, 5)], "metres": h["at"]})
    return out


def fires(made):
    out = dict(coldbrine=smoke(), marshgate=[basket()])
    for S in made.values():
        for f in S.fires:
            f = {**f, "id": f"{S.place}/{S.name}/{f['id']}", "at": world(*S.out(*f["at"][:2]), S.z+f["at"][2])}
            if f.get("light_at"):
                f["light_at"] = world(*S.out(*f["light_at"][:2]), S.z+f["light_at"][2])
            out[S.place].append(f)
    return out


def main(made, bare):
    F, H, W, S = fires(made), held(made, bare), water(), spaces(made, bare)
    P = dict(coldbrine=[], marshgate=plants())
    for place, d in PLACE.items():
        rooms = {q.parent.name: json.loads(q.read_text()) for q in sorted((d/"rooms").glob("*/room.json"))}
        rows = refs(place)
        (d/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
        D = doors(rooms) if place == "coldbrine" else []
        slots = {r["slot"]: r for r in D}
        for r in D:
            if r["partner"] and slots[r["partner"]]["partner"] != r["slot"]:
                raise SystemExit(f"{r['slot']}: its other side does not lead back")
        put(d/"interactions.json", D)
        put(d/"spaces.json", dict(spaces=S[place]))
        put(d/"held.json", H[place])
        put(d/"fires.json", F[place])
        put(d/"water.json", W[place])
        put(d/"plants.json", P[place])
        put(d/"lights.json", [])
        put(d/"occlusion.json", [])
        put(d/"reservations.json", [dict(id="coldbrine/track", role="held", at=world(-24., 10.4, 3.25), turn=0., what="nothing to add: the crab's track is modelled in the white pan's floor")] if place == "coldbrine" else [dict(id="marshgate/boat", role="held", at=next(h["pos"] for h in H[place] if h["id"].endswith(".boat")), turn=next(-h["rot"][2] for h in H[place] if h["id"].endswith(".boat")), footprint=[round(1.0*U), round(3.6*U)], height=round(.6*U), what="the smugglers' boat, held; it never moves")])
        np.savez_compressed(d/"LAND.npz", x=land.ANCHOR[0]+U*land.XS, y=land.ANCHOR[1]+U*land.YS, z=(U*land.ground(*np.meshgrid(land.XS, land.YS))).astype("f4"))
        print(place, len(rows), "pieces,", len(D), "door rows,", len(H[place]), "held,", len(F[place]), "fires,", len(P[place]), "plants,", len(W[place]), "waters,", len(S[place]), "spaces")
