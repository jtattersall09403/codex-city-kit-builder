"""Sample the routes on both the made faces and their collision, in local metres.

Run python cities/show-ayleid/route.py theatre. This is a design check on the
kit sources. The final NIF walk and the game's placement of held goods are separate.
"""
import argparse
import importlib
import json
import math
import numpy as np

import ground
from lite import collide, walked

HEAD = 1.85
STEP = .30
WIDTH = 1.
PITCH = .06


def surfaces(place, land=None):
    """Make matching tables of actual triangles. Keep each reference identifiable."""
    rows = []
    cache = {}
    for ref in place.refs:
        key = ref[0]
        if key not in cache:
            m = place.PIECES[key]
            drawn = np.concatenate([r[0].reshape(-1, 3, 3) for parts in m.parts.values() for r in parts])
            solid = collide.surface(m.boxes, m.hulls)
            cache[key] = drawn, np.concatenate(solid) if solid else drawn[:0]
        rows.append(walked.stand(key, *cache[key], ref))
    if land:
        terrain = ground.patch(land)
        tri = np.concatenate([r[0].reshape(-1, 3, 3) for parts in terrain.parts.values() for r in parts])
        rows.append(dict(name="ground", drawn=tri, solid=tri, earth=True))
    return rows


def xyz(p):
    return "(%.2f, %.2f, %.2f)" % tuple(p)


class Walk:
    def __init__(self, rows, kind):
        self.kind = kind
        self.names = np.repeat([r["name"] for r in rows], [len(r[kind]) for r in rows])
        self.scene = walked._scene(np.concatenate([r[kind] for r in rows]))
        self.issues = []
        self.rise = 0
        self.headroom = np.inf
        self.metres = 0.

    def leg(self, name, start, end, width=WIDTH):
        """A ribbon at foot level. Heights guide rays to the right storey on a flight."""
        dx, dy, _ = np.subtract(end, start)
        length = math.hypot(dx, dy)
        side = np.array([-dy, dx, 0])/length
        along = np.linspace(start, end, math.ceil(length/PITCH)+1)
        across = np.linspace(-width/2, width/2, math.ceil(width/(2*PITCH))*2+1)
        p = (along[:, None] + across[None, :, None]*side).reshape(-1, 3)
        self.metres += length
        # A pair of nearby bearings under a foot bridges cracks between flags.
        drop, hit = walked._drop(self.scene, p+[0, 0, .4], .8)
        for d in (.025, -.025):
            ix = np.flatnonzero((hit < 0) | (drop > .7))
            if not len(ix):
                break
            alt, on = walked._drop(self.scene, p[ix]+[d, d, .4], .8)
            take = alt < drop[ix]
            drop[ix[take]], hit[ix[take]] = alt[take], on[take]
        if (hit < 0).any():
            self.issues.append(f"{name}: no tread at {xyz(p[hit < 0][0])}")
        feet = p.copy()
        feet[:, 2] += np.where(hit < 0, 0, .4-drop)
        levels = feet[:, 2].reshape(len(along), -1)
        rise = np.abs(np.diff(levels, axis=0))
        self.rise = max(self.rise, rise.max())
        if rise.max() > STEP+.001:
            i = np.argmax(rise)
            self.issues.append(f"{name}: {rise.max():.3f} m step at {xyz(feet[i])} on {self.names[hit[i]]}")
        # Probe the crown vertically, then cross every slice horizontally for
        # thin upright walls that a ray straight up would miss.
        q = self.scene.run((feet+[0, 0, .31]).astype("f4"),
                           np.tile([0., 0., 1.], (len(feet), 1)).astype("f4"), output=1)
        head = np.where(q["geomID"] < 0, np.inf, q["tfar"]+.31)
        self.headroom = min(self.headroom, head.min())
        if head.min() < HEAD:
            i = np.argmin(head)
            self.issues.append(f"{name}: {head[i]:.2f} m headroom at {xyz(feet[i])} under {self.names[q['primID'][i]]}")
        for h in (.42, .95, 1.45, 1.83):
            left = feet[::len(across)]+[0., 0., h]
            r = self.scene.run(left.astype("f4"), np.tile(side, (len(left), 1)).astype("f4"), output=1)
            bad = (r["geomID"] >= 0) & (r["tfar"] < width-.001)
            if bad.any():
                i = np.flatnonzero(bad)[0]
                self.issues.append(f"{name}: {self.names[r['primID'][i]]} crosses path at {xyz(left[i]+side*r['tfar'][i])}")
                break

    def path(self, name, points, width=WIDTH):
        for a, b in zip(points, points[1:]):
            self.leg(name, a, b, width)

    def door(self, d):
        """Approach from arrival to activation range with the leaf closed."""
        at = np.asarray(d["at"])
        direction = np.array([-math.sin(d["turn"]), math.cos(d["turn"]), 0])
        self.path(d["slot"], [at+.55*direction, at+1.3*direction], 1.22)

    def report(self):
        print(f"{self.kind}: {self.metres:.1f} m, highest step {self.rise:.3f} m, least headroom {self.headroom:.2f} m")
        for issue in dict.fromkeys(self.issues):
            print(" ", issue)
        return len(self.issues)


def theatre(w, outside):
    if outside:
        for i in (2, 9):
            a = (i+.5)*math.pi/12
            stair = [(r*math.cos(a), r*math.sin(a), z)
                     for r, z in ((16.1, 8.8), (15.1, 8.8), (7.1, 4.6), (6.7, 4.6))]
            w.path("tier stair "+str(i), stair)
            x, y, z = stair[-1]
            w.path("stage", [(x, y, z), (x, -1.1, z), (8.3, -1.1, z), (8.3, -3., z)])
        w.path("broken grille", [(8.3, -3, 4.6), (8.3, -6.8, 4.6), (7.5, -8, 4.6), (7.5, -10.35, 4.6)])
    else:
        w.path("singers' stair", [(0, -.45, 0), (0, 1.5, 0), (0, 4.5, -1.5), (0, 7.5, -1.5),
                                 (0, 10.5, -3), (0, 12.4, -3), (1.5, 12.4, -3), (7.5, 12.4, -6), (9, 12.4, -6)])
        w.path("guard and nave", [(9, 12.4, -6), (9, 31.5, -6), (9, 34.5, -7.5), (9, 55.5, -7.5),
                                 (9, 58.5, -6), (9, 61, -6)])
        w.path("last keystone", [(9, 51, -7.5), (6.65, 51, -7.5)])
        w.path("Enchanter", [(9, 61, -6), (11.55, 61.8, -6)])
        w.path("coffer", [(9, 61, -6), (6.6, 61, -6), (6.6, 62.1, -6), (6.05, 62.45, -6)])


def fit(place):
    """Check the furniture tops against the made mesh and the held dimensions.

    A good individual fit still leaves arrangement and pose to the intake.
    """
    import record
    folder = ground.KIT.parent/"core"/"furnish"
    measures = {}
    for line in (folder/"measures.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item["kind"] in ("weapon", "armour", "book", "loose", "ingredient", "food or potion"):
            measures[item["id"]] = np.subtract(item["hi"], item["lo"])
    measures.update({key: item["size"] for key, item in json.loads((folder/"held.json").read_text())["things"].items()})
    tops, bad = {}, []
    for t in place.things:
        if t["role"] == "container" and not 0 <= t["lock"] <= 5:
            bad.append(f"{t['id']}: lock is outside 0 to 5")
        if not t.get("top"):
            continue
        top = record.measure(t)["tops"][0]
        corners = np.array(top["outline"])
        tops[t["id"]] = np.ptp(corners, axis=0), top["head"]
        mesh = place.PIECES[t["key"]]
        tris = np.concatenate([r[0].reshape(-1, 3, 3) for parts in mesh.parts.values() for r in parts])
        # Check under the whole working area, inset 5 mm from the edge.
        x, y = np.linspace(corners.min(0)+.005, corners.max(0)-.005, 13).T
        samples = np.array([(u, v, top["z"]+.1) for u in x for v in y])
        drop, _ = walked._drop(walked._scene(tris), samples, .2)
        if np.max(abs(drop-.1)) > .025:
            bad.append(f"{t['id']}: top misses its stone by more than 25 mm")
    for row in place.loose:
        host = row["put"].get("on")
        for item in row["items"]:
            if item not in measures:
                bad.append(f"{row['id']}: unknown loose item {item}")
            elif host in tops:
                surface, head = tops[host]
                x, y, z = measures[item]
                if np.any(np.sort(surface)+.001 < sorted((x, y))) or head is not None and z > head:
                    bad.append(f"{host}: no room for {item} on {surface} m")
    print(f"{len(tops)} made tops and {len(place.loose)} goods groups, {len(bad)} faults")
    for issue in bad:
        print(" ", issue)
    return len(bad)


ROUTES = {"theatre": theatre}


def main(scene):
    module = importlib.import_module(scene)
    count = 0
    for outside in (True, False):
        place = module.outside() if outside else module.inside()
        rows = surfaces(place, scene if outside else None)
        print(place.name)
        count += fit(place)
        for kind in ("drawn", "solid"):
            walk = Walk(rows, kind)
            for d in place.doors:
                walk.door(d)
            ROUTES[scene](walk, outside)
            count += walk.report()
    return int(count > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=ROUTES, nargs="?", default="theatre")
    raise SystemExit(main(parser.parse_args().scene))
