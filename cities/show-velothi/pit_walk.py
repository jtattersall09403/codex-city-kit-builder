"""Walk the exported feeding well from its single upper arrival, at 9 cm."""
import numpy as np
from scipy.spatial import cKDTree

from place import DRAFT
from lite import walked

STEP = .09
RADIUS = .45


def verify(rows, arrival):
    # Never seed the camp or the lower turn. A disconnected landing must fail.
    seeds = [arrival]
    points, bare, steep = walked.report(rows, seeds, step=STEP)
    blocked = walked.low(rows, points)
    if not len(points) or bare or steep or blocked:
        raise ValueError(("FeedingPit", bare, steep, blocked))

    # Walk the packed collision independently. In addition to walked's head
    # clearance, sample both sides of a 90 cm passage, including the low rail.
    solids = np.concatenate([row['solid'] for row in rows if len(row['solid'])])
    scene = walked._scene(solids)

    def fits(p):
        ok = np.ones(len(p), bool)
        for h in (.36, 1.05, 1.77):
            for a in np.arange(12)*np.pi/6:
                j = np.flatnonzero(ok)
                if not len(j):
                    return ok
                origins = (p[j]+[0., 0., h]).astype('f4')
                directions = np.tile(np.array([np.cos(a), np.sin(a), 0.], 'f4'), (len(j), 1))
                ok[j] = scene.run(origins, directions, query='DISTANCE',
                                  dists=np.full(len(j), RADIUS, 'f4')) >= RADIUS*.999
        return ok

    route, _ = walked.walk(solids, seeds, step=STEP, stands=fits, within=.25)
    if not len(route):
        raise ValueError("FeedingPit has no clear standing point at arrival")
    # Check each bay on the spiral as well as its exit and the camp floor.
    goals = {"landing": arrival, "foot": (-2.76, -4.16, 0.),
             "altar": (0., 3., 0.), "pallet": (1.80, 2., 0.), "writing": (3.4, -2., 0.)}
    for i in range(1, 14):
        a = i*np.pi/8
        goals[f"ramp bay {i}"] = (5.18*np.sin(a), -5.18*np.cos(a), 6.6*(13.5-i)/13)
    for kind, samples in (("drawn", points), ("collision", route)):
        distances = cKDTree(samples).query(list(goals.values()))[0]
        for label, d in zip(goals, distances):
            if d > .25:
                raise ValueError(f"FeedingPit {kind} walk stops {d:.2f} m short of {label}")
        print(f"FeedingPit {kind}: {len(samples)} points from arrival, "
              f"all {len(goals)} targets within {max(distances):.3f} m")


def check():
    for name, rows, seeds, missing in walked.rooms(DRAFT):
        if name == "FeedingPit":
            if missing:
                raise ValueError(f"Missing FeedingPit models: {sorted(missing)}")
            return verify(rows, seeds[0])
    raise ValueError("FeedingPit is absent from the draft")


if __name__ == "__main__":
    check()
