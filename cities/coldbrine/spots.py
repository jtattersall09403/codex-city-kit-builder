"""python cities/coldbrine/spots.py     The spots the quests need, both places: draft/spots.json of each. Inside spots are in the metres of their room."""
import json
import math

import land
from land import HERE, ground, hedge, world


def face(a, b):
    return math.atan2(b[1]-a[1], b[0]-a[0])-math.pi/2


def local(n, p, q):
    x, y, a, z = land.YARD[n]
    c, s = math.cos(a), math.sin(a)
    return x+p*c-q*s, y+p*s+q*c


def coldbrine():
    g = ground
    out = []

    def put(i, kind, p, at, why, z=None, room=None):
        p = (float(p[0]), float(p[1]), float(g(*p[:2]) if z is None and len(p) < 3 else p[2] if z is None else z))
        out.append(dict(id=i, kind=kind, p=p, turn=at if isinstance(at, float) else face(p, at), why=why, room=room))
    put("road.clear", "area", (0., 0.), (15, 18), "main quest 7: the whole width of the road and 1.5 metres each side, from (64, 95) to the hedge: nothing of the kit stands in it")
    put("npc.overseer", "stand", (-4.6, -5.0), (0, 0), "by the headframe, facing the road; clear for 2 metres round")
    x, y, a, z = land.YARD["Shed"]
    put("shed.door", "door", local("Shed", *DOORS["Shed"]), local("Shed", DOORS["Shed"][0], -9), "the lock and the bar are on this side", z)
    m = land.HOLLOW
    p = (m["at"][0]+1.2, m["at"][1]-2.3)
    put("npc.neeja", "stand", (*p, m["floor"]), (m["at"][0]+9*math.cos(m["turn"]), m["at"][1]+9*math.sin(m["turn"])), "in the hollow beside the crab's hole; clear for 2 metres round")
    import pans
    for n, (q, look) in enumerate(pans.work_spots(), 1):
        put(f"works.{n}", "work", q, look, "where a digger rakes")
    try:
        import inside
    except ImportError:
        return out
    for i, kind, p, at, why, room in inside.spots():
        put(i, kind, p, at, why, room=room)
    return out


DOORS = dict(PanHouse=(5.6, -3.5), Hut=(-1.2, 2.3), Shed=(1.2, -2.6))       # the middle of each doorway in its building's own metres


def marshgate():
    G = land.GAP
    out = []

    def put(i, kind, p, at, why):
        p = tuple(float(v) for v in p)
        out.append(dict(id=i, kind=kind, p=p, turn=face(p, at), why=why, room=None))
    on = lambda s, u: hedge(s, u, ground(*hedge(s, u)[:2]))
    put("npc.warden-bar", "stand", on(G-3.2, 11.4), on(G, 11.4), "beside the open bar on the north side, facing the road: he stops the player and speaks first")
    put("npc.sergeant", "stand", hedge(G-1.45, -1.1, 2.2), hedge(G+1, -1.1), "on the bridge's south side by the rail")
    put("signpost", "thing", on(G-4.6, -22.), on(G, -22), "15 metres past the gap on the road's south side: an arm for Ysan, an arm for Thorn, the boards plain")
    try:
        import sys
        sys.path.insert(0, str(HERE.parent/"marshgate"))
        import house
    except ImportError:
        return out
    for i, kind, p, at, why in house.spots():
        put(i, kind, p, at, why)
    return out


def main():
    for name, place, rows in (("coldbrine", "mine-28-m65", coldbrine()), ("marshgate", "outpost-29-m66", marshgate())):
        d = HERE.parent/name/"draft"
        d.mkdir(parents=True, exist_ok=True)
        S = []
        for r in rows:
            p = [round(v, 3) for v in r["p"]]
            q = dict(id=r["id"], need=place, kind=r["kind"], at=[round(v*70, 1) for v in p] if r["room"] else world(*p), turn=round(math.remainder(r["turn"], math.tau), 4), metres=p, **{"for": r["why"]})
            if r["room"]:
                q["room"] = r["room"]
            S.append(q)
        (d/"spots.json").write_text(json.dumps(S, indent=1)+"\n")
        print(name, len(S), "spots")


if __name__ == "__main__":
    main()
