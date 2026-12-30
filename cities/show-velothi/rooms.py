"""python cities/show-velothi/rooms.py [scene ...] [--room NAME]     Writes every inside and every outdoor space of the scenes and says what the shared furnishing check finds."""
import re
import sys

import place


def main(argv):
    only = argv[argv.index("--room")+1].split(",") if "--room" in argv else None
    names = [a for a in argv if not a.startswith("--") and (not only or a not in ",".join(only))]
    place.load(*names)
    want = {k for r in place.ROOMS if not only or r.name in only for k, *_ in r.refs} | {k for s in place.SITES for k, *_ in s.refs}
    P = place.models([k for k in place.PIECES if k in want])
    bad = 0
    for r in place.ROOMS:
        if only and r.name not in only:
            continue
        t = place.write_room(r, P)
        L = [q for q in t.splitlines() if q.strip()]
        print("==", r.name, len(L), "lines")
        for q in L[:26]:
            print("  ", re.sub(r"\s+", " ", q)[:230])
        bad += " 0 faults" not in t
    for s in place.SITES:
        for sp in s.spaces:
            if only and sp["id"] not in only:
                continue
            t = place.outdoor(s, sp, P)
            bad += " 0 faults" not in t
            L = [q for q in t.splitlines() if q.strip()]
            print("==", sp["id"], len(L), "lines")
            for q in L[:20]:
                print("  ", re.sub(r"\s+", " ", q)[:230])
    return bad


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
