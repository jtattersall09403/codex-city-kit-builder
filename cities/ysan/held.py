"""The held pieces that stand with Ysan's own: [(what, base, kind, x, y, z, turn from above, scale, why)]. python cities/ysan/held.py   writes draft/held.json"""
import json
import math

import stock  # noqa: F401
import yards
import plan

TENT = "ArgonianLakeHouse.esl:00001F"


def rows():
    out = []
    for n, (x, y, a, z, k) in plan.tents().items():
        p = yards.turn((0, yards.BACK*k/1.25), a)
        if n == "Trader":       # she has our own awning over her: her lantern and her herbs hang from the bar between its poles
            import life
            for what, base, kind, v, tall, why in (("lamp "+n, "King of the Murkmire.esp:0CC2AD", "clutter", -.9, .755, "a lantern hung from the bar of her awning"), ("herbs", "Skyrim.esm:034D2D", "plant", .5, 1.035, "elves ear drying, for the pot and for sale")):
                t = (v+2.75)/5.3
                q = plan.at(plan.GIANT, plan.PALM[0]+2.9+(3.15-2.9)*t, plan.PALM[1]+v, life.BAR-tall-.01)
                out.append((what, base, kind, *q, a, 1., why))
            continue
        out.append(("tent "+n, TENT, "static", x+p[0], y+p[1], z, a+math.pi, k, "a woven reed tent, open at the front: "+yards.TENTS[n]["about"]))
        # hung from the ridge pole, whose underside was measured from the tent's triangles at 1.25 of its size
        hung = [("lamp "+n, "King of the Murkmire.esp:0CC2AD", "clutter", 1.1, 3.37, .755, "a lantern hung from the ridge pole")]
        for name, base, kind, back, under, tall, why in hung:
            p = yards.turn((0, back*k/1.25), a)
            out.append((name, base, kind, x+p[0], y+p[1], z+under*k/1.25-tall-.01, a, 1., why))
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
    (plan.HERE/"draft"/"held.json").write_text(json.dumps(ops(), indent=1)+"\n")
