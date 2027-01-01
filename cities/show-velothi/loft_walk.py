"""Sample the farm at 15 cm, including stair edges and the upper landing."""
from place import DRAFT
from lite import walked
from vs_farm import LEVEL


def check():
    pending = {"CalfShed", "StoneBarn", "CuringHouse", "FarmHouse"}
    for name, rows, seeds, missing in walked.rooms(DRAFT):
        if name not in pending:
            continue
        pending.remove(name)
        if missing:
            raise ValueError(missing)
        points, bare, steep = walked.report(rows, seeds, step=.15)
        blocked = walked.low(rows, points)
        if not len(points) or bare or steep or blocked:
            raise ValueError((name, bare, steep, blocked))
        print(name, len(points), "points reached from the entrance")
        if name == "CalfShed":
            upper = points[(abs(points[:,2]-LEVEL) < .06) & (points[:,1] > .1)]
            if len(upper) < 40 or max(upper[:,1]) < 2.:
                raise ValueError("Cannot walk the landing past the bed")
            print("On the loft", len(upper))
    if pending:
        raise ValueError(pending)


if __name__ == "__main__":
    check()
