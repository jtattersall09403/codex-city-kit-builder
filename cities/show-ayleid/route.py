"""Sample the routes on both the made faces and their collision, in local metres.

Run python cities/show-ayleid/route.py followed by a scene name. This checks
the kit sources. The final NIF walk and in-game placement of held goods are separate.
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
    def __init__(self, rows, kind, water=()):
        self.water = water
        self.swims = {}
        self.kind = kind
        self.names = np.repeat([r["name"] for r in rows], [len(r[kind]) for r in rows])
        self.scene = walked._scene(np.concatenate([r[kind] for r in rows]))
        self.issues = []
        self.rise = 0
        self.headroom = np.inf
        self.metres = 0.

    def leg(self, name, start, end, width=WIDTH, dry_above=None):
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
        if dry_above is not None and levels.min() <= dry_above:
            self.issues.append(f"{name}: wet tread at {xyz(feet[np.argmin(levels)])}")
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

    def swim(self, name, points, level, exits=(0, -1), float_depth=None):
        """Test a swimmer from the last wet tread. Points give the bottom of
        an upright metre-wide clearance, even when the swimmer dives prone.
        Water must connect across every throat, including between hall outlines.
        """
        from shapely import Polygon, union_all
        pools = union_all([Polygon(np.asarray(row["outline"])+row["at"][:2])
                           for row in self.water if abs(row["at"][2]-level) < .001])
        offsets = np.linspace(-WIDTH/2, WIDTH/2, math.ceil(WIDTH/PITCH)+1)
        def across(delta):
            return np.array([-delta[1], delta[0], 0])/np.linalg.norm(delta[:2])

        for i in exits:
            side = across(np.subtract(points[1 if i == 0 else -2], points[i]))
            step = points[i]+offsets[:, None]*side
            drop, hit = walked._drop(self.scene, step, STEP+.001)
            if (hit < 0).any():
                self.issues.append(f"{name}: cannot reach wet step at {xyz(step[hit < 0][0])}")
            elif float_depth is not None:
                rise = step[:, 2]-drop-(level-float_depth)
                if rise.max() > STEP+.001:
                    self.issues.append(f"{name}: {rise.max():.3f} m climb from surface at {xyz(step[rise.argmax()])}")
        for start, end in zip(points, points[1:]):
            delta = np.subtract(end, start)
            length = np.linalg.norm(delta)
            self.swims[name] = self.swims.get(name, 0.)+length
            side = across(delta)
            centres = np.linspace(start, end, math.ceil(length/PITCH)+1)
            feet = (centres[:, None]+offsets[None, :, None]*side).reshape(-1, 3)
            strip = Polygon(feet[[0, len(offsets)-1, -1, -len(offsets)], :2])
            if not pools.covers(strip):
                gap = strip.difference(pools).representative_point()
                self.issues.append(f"{name}: missing water at {xyz((gap.x, gap.y, level))}")
            if feet[:, 2].max() >= level:
                self.issues.append(f"{name}: swim above water at {xyz(feet[feet[:, 2].argmax()])}")
            # Vertical rays detect slabs and fallen stones. Sweep a full
            # cross-section along the dive as well, to catch vertical grilles.
            heights = np.linspace(0, HEAD, math.ceil(HEAD/PITCH)+1)
            section = (start+offsets[:, None, None]*side+heights[None, :, None]*[0, 0, 1]).reshape(-1, 3)
            for origins, direction, limit in ((feet, [0, 0, 1], HEAD), (section, delta/length, length)):
                r = self.scene.run(origins.astype("f4"), np.tile(direction, (len(origins), 1)).astype("f4"), output=1)
                bad = (r["geomID"] >= 0) & (r["tfar"] < limit)
                if bad.any():
                    i = np.flatnonzero(bad)[0]
                    point = origins[i]+np.multiply(direction, r["tfar"][i])
                    self.issues.append(f"{name}: swim meets {self.names[r['primID'][i]]} at {xyz(point)}")
                    break

    def door(self, d):
        """Approach from arrival to activation range with the leaf closed."""
        at = np.asarray(d["at"])
        direction = np.array([-math.sin(d["turn"]), math.cos(d["turn"]), 0])
        self.path(d["slot"], [at+.55*direction, at+1.3*direction], 1.22)

    def report(self):
        print(f"{self.kind}: {self.metres:.1f} m, highest step {self.rise:.3f} m, least headroom {self.headroom:.2f} m")
        if self.swims:
            detail = ", ".join(f"{name} {d:.1f}" for name, d in self.swims.items())
            print(f"  {sum(self.swims.values()):.1f} m swimming ({detail})")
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
        w.path("guard and nave", [(9, 12.4, -6), (9, 28.5, -6), (9, 34.5, -9), (9, 37.5, -7.5), (9, 55.5, -7.5),
                                 (9, 58.5, -6), (9, 61, -6)])
        w.path("last keystone", [(9, 51, -7.5), (10.27, 51.7, -7.5)])
        w.path("Enchanter", [(9, 61, -6), (11.55, 61.8, -6)])
        w.path("coffer", [(9, 61, -6), (6.6, 61, -6), (6.6, 62.1, -6), (6.05, 62.45, -6)])


def sculptor(w, outside):
    """Check the shaft flights, the sorting bench and both galleries of the court."""
    import works_ay as W
    ap = W.SIDES_OF[12]

    def arc(x, y, angle, r, z):
        a = math.radians(angle)
        return (x+r*math.cos(a), y+r*math.sin(a), z)

    def steps(x, y, angle, sweep, base):
        # Two guide points per tread. The actual height comes from the mesh.
        return [arc(x, y, angle-i*sweep/60, 4.62, base+4.5-i*.075) for i in range(61)]

    if outside:
        top = steps(0, 0, 105, 180, .2)
        x0, y0 = ground.AT["sculptor"]
        walk_in = [(-1.2, y, float(ground.ground(x0-1.2, y0+y))) for y in range(18, 13, -1)]
        w.path("ward-stakes to crown", [*walk_in, (-1.2, 11.35, 4.62),
                                       (-1.2, 9.5, 4.72), arc(0, 0, 115, 6.8, 4.72),
                                       arc(0, 0, 115, 4.62, 4.72), top[0]], 1.2)
        w.path("upper spiral", top)
        w.path("well threshold", [top[-1], (0, -4.2, .2), (0, -ap+1.05, .2)])
        w.path("sorting bench", [(0, -4.2, .2), (0, -.35, .2), (-1.85, -.35, .2)])
    else:
        y = 1.5-ap
        lower = steps(6, y, 255, 150, 0)
        w.path("return landing", [(6, y-ap+1.05, 4.5), (6, y-4.62, 4.5), arc(6, y, 262.5, 4.62, 4.5), lower[0]])
        w.path("lower spiral", lower)
        w.path("shaft to drain", [lower[-1], (6, .5, 0), (6, 3, 0), (6, 15, 0)])
        w.path("workbench", [(6, 15, 0), (6, 31.1, 0)])
        for side, x in (("west", -3.98), ("east", 15.98)):
            w.path(side+" gallery", [(x, 9, 0), (x, 15, 0), (x, 21, 0)])
        w.path("court and tomb stair", [(-3.98, 15, 0), (19.5, 15, 0), (22.5, 15, -1.5),
                                       (26.4, 15, -1.5)])
        w.path("lord's chest", [(25.5, 15, -1.5), (25.5, 17.52, -1.5), (29.52, 17.52, -1.5), (29.52, 18.5, -1.5)])


def bath(w, outside):
    from bath import LEVEL, Y0
    if outside:
        def rim(degrees, r=12.75, z=Y0+1):
            a = math.radians(degrees)
            return r*math.cos(a), r*math.sin(a), z
        x0, y0 = ground.AT["bath"]
        road = [(x, y, float(ground.ground(x0+x, y0+y)))
                for x, y in np.linspace((3.4, -19.5), (0., -16.), 7)]
        w.path("approach", road)
        for a in (-90, 45):
            w.path(f"stairs {a}", [rim(a, 16, Y0), rim(a, 15.37, Y0), rim(a, 13.45), rim(a)])
        w.path("basin rim", [rim(a) for a in range(-90, 271, 3)])
        w.path("altar", [rim(180), (-14.55, 0, Y0+1.02)])
        w.path("porch", [rim(-45), rim(-45, 13.45), rim(-45, 15.37, .55), rim(-45, 16, .55)])
        w.path("pool stair", [rim(-90), (0, -12, 1.5), (0, -10.05, .2)])
        w.swim("open basin", [(0, -10.05, .4), (0, -9, -.2), (0, -2, -.8)], Y0+.8, exits=(0,))
        return
    w.path("robing stair", [(0, -.6, 0), (0, 1.5, 0), (0, 7.5, -3), (0, 9.25, -3)])
    # Stop within reach of furniture at each end. Every ledge returns to
    # its own submerged flight, including the last one beside the chest.
    for name, x, y, left, right in (("robing", 0, 9.25, -5.85, 5.25),
                                    ("warm", 0, 35.45, -5.93, 4.35),
                                    ("cold", 18, 35.6, 15, 21),
                                    ("sluice", 33, 35.55, 30.78, 36)):
        lip, sign = (10.5, 1) if name == "robing" else (34.5, -1)
        w.leg(name+" ledge", (left, y, -3), (right, y, -3), dry_above=LEVEL)
        w.path(name+" climb", [(x, y, -3), (x, lip, -3), (x, lip+sign*1.85, -4.15)])
    w.leg("Bather's Ring", (.12, 35.45, -3), (.12, 36.8, -3), dry_above=LEVEL)
    w.leg("mistress's chest", (36, 35.55, -3), (36, 36.05, -3), dry_above=LEVEL)

    w.swim("robing to warm", [(0, 12.35, -3.97), (0, 14.55, -4.06), (0, 16, -5.5), (0, 19.5, -6.5), (0, 22, -8.0),
                              (0, 24, -8.0), (0, 27, -6.5), (0, 29.38, -5.5), (0, 30.53, -4.06), (0, 32.65, -3.97)], LEVEL)
    w.swim("warm to cold", [(0, 32.65, -3.97), (0, 30.38, -4.09), (1.91, 29.99, -4.81), (4.4, 30, -5.8),
                            (6, 30, -6.5), (15, 30, -6.5), (18, 29.32, -5.5), (18, 30.51, -4.08), (18, 32.65, -3.97)], LEVEL)
    w.swim("cold to sluice", [(18, 32.65, -3.97), (18, 30.31, -4.06), (19.93, 30., -5.5), (21, 30, -6.5), (30, 30, -6.5),
                              (33, 29.37, -5.5), (33, 30.34, -4.06), (33, 32.65, -3.97)], LEVEL)


def library(w, outside):
    if outside:
        from library import heap, G
        from library_ay import trail
        x0, y0 = ground.AT["library"]

        def surface(x, y):
            return x, y, max(float(ground.ground(x+x0, y+y0)), G+heap(x, y))

        track = [surface(trail(y), y) for y in np.arange(-16., .1, .5)]
        w.path("trodden path", track)
        w.path("tunnel door", [track[0], surface(3, -14), surface(5.45, -10.7), surface(6.58, -8.85)])
        shelf = [surface(5.86*math.cos(a), 5.86*math.sin(a)) for a in np.linspace(.35, 2.8, 25)]
        w.path("reading table", [track[-1], surface(-1.25, 1.3), surface(-1.25, 4.9), shelf[12]])
        w.path("east approach", [track[-1], surface(2.65, .5), shelf[0]])
        w.path("five shelves", shelf)
        return

    # Use the crests and toes as guides. Actual risers are sampled from
    # the kit, including both seams between the three kinds of buried books.
    w.path("book tunnel", [(0, -25.6, 5), (0, -22, 5), (0, -19.9, 4.1), (0, -17.1, 4.1),
                           (0, -10.9, 1.4), (0, -8.1, 1.4), (0, -4.9, 0), (0, 1.5, 0)])
    w.path("old reading room", [(0, -18.5, 4.1), (-9.4, -18.5, 4.1), (-9.4, -16.8, 4.1)])
    w.path("second press", [(-9.4, -18.5, 4.1), (-10.95, -18.5, 4.1)])
    w.path("reader", [(-8.42, -18.5, 4.1), (-8.42, -20, 4.1)])
    w.path("brothers' packs", [(0, -9.5, 1.4), (10.45, -9.5, 1.4)])
    w.path("pack fronts", [(10.45, -10.4, 1.4), (10.45, -8.6, 1.4)])
    w.path("finished hall", [(0, 1.5, 0), (0, 12, 0), (0, 21, 0)])
    w.path("masons' hall", [(0, 12, 0), (6, 12, 0), (11.4, 12, 0), (13.4, 12, 0)])
    w.path("throne", [(0, 21, 0), (0, 29.90, 0)])
    for side, y in ((-1, 13.5), (1, 14.25)):
        w.path("captains", [(0, y, 0), (side*1.7, y, 0)])
        w.path("court seats", [(0, 25, 0), (side*2.65, 25, 0)])
    w.path("Fenlord's chest", [(0, 29.90, 0), (1.55, 29.90, 0), (1.55, 32.72, 0), (0., 32.72, 0)])


def gemin(w, outside):
    if outside:
        w.path("round stones to cleft", [(0, 13.2, .14), (0, 10.56, .14), (0, 1, .14)])
        w.path("ruin warden", [(0, 10.56, .14), (4, 10.56, .46), (6, 10.56, .46), (6, 8, .46)])
        w.leg("west rock shelf", (-4.1, 7.05, 1.84), (-4.1, 6.18, 2.19), width=.9)
        return

    w.path("first level", [(0, .9, 0), (0, -7, 0), (4, -7, 0)])
    w.path("drip niche", [(0, -7, 0), (-2.5, -7, 0)])
    w.path("second level", [(4, -7, 0), (11, -7, -3), (15, -7, -3), (15, -11, -3)])
    w.path("falling water niche", [(15, -7, -3), (15, -4.55, -3)])
    w.path("third level", [(15, -11, -3), (15, -18, -6), (15, -22, -6), (11, -22, -6)])
    w.path("Orma shoes", [(15, -22, -6), (15, -24.6, -6)])
    w.path("stair to water", [(11, -22, -6), (4, -22, -9)])

    def chamber(x, z=-9.):
        return x, -22., z

    water = -9.4
    for a, b in ((4, 0), (-6, -9), (-15, -18)):
        w.leg("dry landing", chamber(a), chamber(b), dry_above=water)

    # Start on the last wet tread. Leave room to drop vertically beside
    # the step before passing beneath the low stone. Repeat in reverse
    # so that each bank is tested as a climb out and both faces as a dive.
    for pool, lip in enumerate((0, -9), 1):
        dive = [chamber(lip-x, z) for x, z in
                ((1.43, -10.05), (1.88, -10.55), (2.35, -13), (3.65, -13),
                 (4.12, -10.55), (4.57, -10.05))]
        east = [chamber(lip), chamber(lip-1.43, -10.29)]
        west = [chamber(lip-6), chamber(lip-4.57, -10.29)]
        for way, entry, swim, exit_steps in (("west", east, dive, west), ("east", west, dive[::-1], east)):
            name = f"pool {pool} {way}"
            w.path(name+" descent", entry)
            w.swim(name, swim, water, float_depth=1.15)  # Explorer keeps the feet this far below water.
            w.path(name+" climb", exit_steps[::-1])

    w.path("fifth level sill", [chamber(-18), chamber(-19.4, -8.4), chamber(-20.4, -8.4), chamber(-22.15, -9.15)])
    w.leg("Conclave chest", chamber(-22.15, -9.15), chamber(-30, -9.15), dry_above=water)
    w.leg("fifth niche", chamber(-27.15, -9.15), (-27.15, -18.65, -9.15), dry_above=water)
    w.leg("tablets and pack", chamber(-27.15, -9.15), (-27.15, -24.92, -9.15), dry_above=water)


def arches(w, outside):
    """Two doors to the same home. Follow each stair through its landing."""
    if outside:
        def yard(x, y, z=.75):
            return x, y, z

        front = yard(0, -10.27)
        w.path("yard approach", [yard(-1.24, -15.9), yard(0, -14), front])
        w.path("front steps", [front, yard(0, -5.2), yard(0, -4.82, .89), yard(0, -4.44, 1.03),
                               yard(0, -3.53, 1.03)])
        w.path("jetty", [front, yard(-8.25, -10.27), yard(-8.25, -5.2), yard(-14.8, -5.2)])
        w.path("market yard", [front, yard(9.95, -10.27)])
        w.path("drum table", [yard(5.65, -10.27), yard(5.65, -8.22)])
        w.path("cooking fire", [yard(9, -10.27), yard(9, -7.7)])
        w.path("counter", [yard(2.97, -10.27), yard(2.97, -5.05), yard(5.65, -5.05), yard(5.65, -4.7)])
        w.path("stair foot", [yard(9.95, -10.27), yard(9.95, -12.7), yard(11.68, -12.7),
                              yard(11.68, -12.05)])
        w.path("road stair", [yard(11.68, -12.05), yard(11.68, -2.8, 6.58), yard(11.68, 0, 6.58),
                              yard(10.79, 0, 6.58)])
        return

    # The route under the arches turns round the pier into the store.
    w.path("common room", [(0, -1.55, 0), (0, 0, 0), (0, 1.25, 0)])
    w.path("kitchen", [(0, 0, 0), (-6.3, 0, 0), (-6.3, .82, 0)])
    w.path("hearth seats", [(-2.04, 0, 0), (-2.04, 1.14, 0)])
    w.path("east seat", [(2.04, 0, 0), (2.04, 1.14, 0)])
    w.path("store", [(0, 0, 0), (3.88, 0, 0), (3.88, -1.84, 0), (8.05, -1.84, 0), (8.05, 2.55, 0)])
    w.path("cellar", [(8.05, 2.55, 0), (8.05, 8.55, -3), (8.05, 16.05, -3)])
    w.path("cellar press", [(8.05, 16.05, -3), (5.46, 15.37, -3)])
    w.path("loft stair", [(5.08, -1.84, 0), (5.08, -1.21, 0), (5.08, 1.35, 2.775), (5.08, 1.95, 2.775),
                          (6.44, 1.95, 2.775), (6.44, 1.35, 2.775), (6.44, -1.21, 5.55), (6.44, -1.84, 5.55)])
    w.path("loft door", [(6.44, -1.84, 5.55), (8.05, -1.84, 5.55), (8.05, 0, 5.55), (8.4, 0, 5.55)])
    w.path("sleeping loft", [(6.44, -1.84, 5.55), (3.65, -1.84, 5.55), (3.65, 0, 5.55), (-6.3, 0, 5.55)])


def fit(place, rows=None):
    """Check the furniture tops against the made mesh and the held dimensions.

    A good individual fit still leaves arrangement and pose to the intake.
    """
    import record
    folder = ground.KIT.parent/"core"/"furnish"
    # Same fallback as Explorer props.measure for titles without their own bounds.
    measures = {json.loads(line)["id"]: (.26, .32, .06)
                for line in (folder/"books.jsonl").read_text().splitlines()}
    for line in (folder/"measures.jsonl").read_text().splitlines():
        item = json.loads(line)
        if item["kind"] in ("weapon", "armour", "book", "loose", "ingredient", "food or potion"):
            measures[item["id"]] = np.subtract(item["hi"], item["lo"])
    measures.update({key: item["size"] for key, item in json.loads((folder/"held.json").read_text())["things"].items()})
    for item in json.loads((ground.KIT/"items.json").read_text()):
        key = f"{ground.KIT.name}:{item['id']}"
        measures[key] = item["size"]
        for name,x,y,z,angle in place.refs:
            if "ARG"+name != item["model"]:
                continue
            row, = (r for r in place.loose if key in r["items"])
            host, = (t for t in place.things if t["id"] == row["put"]["on"])
            w,d,height = host["top"]
            def rotation(a):
                return np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
            vertices=np.concatenate([part[0].reshape(-1,3) for part in place.PIECES[name].merged().values()])
            local=vertices[:,:2]@rotation(angle)+[x,y]-host["at"][:2]
            local=local@rotation(-host["turn"])
            if np.any(abs(local)>[w/2,d/2]) or abs(z+vertices[:,2].min()-host["at"][2]-height)>.001:
                raise ValueError(f"{key} misses its bearing on {host['id']}")
    tops, bad = {}, []
    if getattr(place, "shelf_tops", []):
        # For built-in boards, test the complete turned surface against the placed
        # triangles. The side aisles turn twice before the shelf reaches the room.
        scene = walked._scene(np.concatenate([r["drawn"] for r in (rows or surfaces(place))]))
        for shelf in place.shelf_tops:
            width,depth,height=shelf["extent"]
            x,y,z,a=shelf["position"]
            c,s=math.cos(a),math.sin(a)
            points=np.array([(x+u*c-v*s,y+u*s+v*c,z+height+.1)
                             for u in np.linspace(.005-width/2,width/2-.005,23)
                             for v in np.linspace(.005-depth/2,depth/2-.005,7)])
            drop,_=walked._drop(scene,points,.18)
            if not np.all(np.abs(drop-.1)<.025):
                bad.append(f"{shelf['id']}: check bearing on the shelf or stock above it")
            tops[shelf["id"]]=(np.array([width,depth]),None)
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


ROUTES = {"theatre": theatre, "sculptor": sculptor, "bath": bath, "library": library, "gemin": gemin, "arches": arches}


def main(scene):
    module = importlib.import_module(scene)
    count = 0
    for outside in (True, False):
        place = module.outside() if outside else module.inside()
        rows = surfaces(place, scene if outside else None)
        print(place.name)
        count += fit(place,rows)
        for kind in ("drawn", "solid"):
            walk = Walk(rows, kind, place.water)
            for d in place.doors:
                walk.door(d)
            ROUTES[scene](walk, outside)
            count += walk.report()
    return int(count > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=ROUTES, nargs="?", default="theatre")
    raise SystemExit(main(parser.parse_args().scene))
