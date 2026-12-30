"""python cities/show-ayleid/look.py SCENE [outside|inside] [view ...]     A scene by its own light, into draft/look. SIZE and SPP set the picture."""
import importlib
import os
import sys
from pathlib import Path

import ground
import view_ay

OUT = ground.HERE/"draft"/"look"


def land(scene, P):
    m = ground.patch(scene)
    return dict(land=m, grass=view_ay.grass(m, [P.world()]))


def main(scene, side="", want=()):
    M = importlib.import_module(scene)
    size = tuple(int(v) for v in os.environ.get("SIZE", "840x520").split("x"))
    spp, made = int(os.environ.get("SPP", "10")), []
    for s in ([side] if side else [k for k in M.VIEWS]):
        out = s == "outside"
        P = M.outside() if out else (M.inside() if s == "inside" else getattr(M, s)())
        if out:
            P.water.append(ground.water(scene))
            if os.getenv("CLEAN"):
                # Hand-over pictures omit the tree proxies used to plan shade.
                P.plants = [p for p in P.plants if p["kind"] not in {"tree", "slim", "banana", "tallpalm"}]
        V = {k.replace(" ", "-"): v for k, v in M.VIEWS[s].items() if not want or k.replace(" ", "-") in want}
        print(s, len(P.refs), "placed", sum(view_ay.Place.PIECES[r[0]].count for r in P.refs), "triangles")
        view_ay.shots(P, V, OUT/scene, M.HOUR if out else "day", not out, size, spp, getattr(M, "EXPOSURE", {}).get(s, .3 if out else 1.0), land(scene, P) if out else None)
        made += [OUT/scene/f"{k}.jpg" for k in V]
        view_ay.sheet([OUT/scene/f"{k}.jpg" for k in V], OUT/f"{scene}-{s}.jpg", 2, 700)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3:])
