"""The held pieces that stand with Ysan's own: [(what, base, kind, x, y, z, turn from above, scale, why)]. python cities/ysan/held.py > ops.json"""
import json
import math

import stock  # noqa: F401
import yards
import plan

TENT = "ArgonianLakeHouse.esl:00001F"


def rows():
    out = []
    for n, q in yards.TENTS.items():
        x, y, a, z = yards.SEAT[q["on"]]
        p = yards.turn((0, yards.BACK), a)
        out.append(("tent "+n, TENT, "static", x+p[0], y+p[1], z+.42, a+math.pi, yards.TENT, "a woven reed tent on its platform, open to the lane: "+q["about"]))
    x, y, a, z = yards.SEAT["the landing's cook fire"]
    out.append(("pot", "Skyrim.esm:1010B3", "furniture", x, y, z+.40, a, 1., "the landing's one pot, hung by its ears from the bar over its own fire"))
    return out


def ops():
    out = []
    for what, base, kind, x, y, z, a, s, why in rows():
        i = "ysan."+"".join(c for c in what.upper() if c.isalnum())+"PLACE"
        pos = plan.world(x, y, z)
        out.append(dict(op="ref.add", space="exterior", call="fault", ref=dict(id=i, base=base, kind=kind, pos=pos, rot=[0., 0., round(-a % math.tau, 5)], scale=s, layer="place", flags=[], seat=dict(mode="free", dz=0.), why=why, tier="AGENT_INVENTED")))
    return out


if __name__ == "__main__":
    print(json.dumps(ops(), indent=1))
