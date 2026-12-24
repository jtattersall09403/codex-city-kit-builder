"""Where everything stands at Ysan. Metres from the place's anchor (its world_x, world_y), x east, y north, z over the water.

    python cities/ysan/plan.py        # draft/refs.jsonl, fires.json and the rest; reads draft/heights.json

The town of stone fills the root of the spit: four lanes between ten piles, no two neighbours of a height, the highest
over the middle. People live in the gaps. The spit is left open for the kiln, the shed and the walk to the jetty, which
runs dead straight out to the east for 38 m.
"""
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANCHOR = (224378.9, 134717.4)
U = 70.
H = math.pi/2
JY = 4.3                       # the jetty's middle line
JX = -4.5                      # its shore end
# piece, x, y, turn (from above, against the clock), z (None: the lowest ground under it), what it is
SITE = [
    ("PileSmall", -62.5, 20.5, 0, None, "north row, west pile"),
    ("PileGreat", -52.0, 21.5, H, None, "north row, middle pile, the trader's back wall"),
    ("PileMiddle", -63.0, 9.5, H, None, "the pile at the road's north side"),
    ("PileTall", -40.5, 14.0, 0, None, "the highest pile, over the way to the jetty"),
    ("PileLow", -65.0, -17.5, 0, None, "the pile at the road's south side"),
    ("PileMiddle", -50.0, -17.5, 2*H, None, "south row, middle pile"),
    ("PileTally", -40.0, -14.5, H, None, "the tally pile with its stair"),
    ("PileGreat", -61.0, -28.5, 0, None, "far south row, west pile"),
    ("PileSmall", -46.0, -31.0, 2*H, None, "far south row, east pile"),
    ("Timbers", -62.4, 1.2, 0, None, "hewn timber for Thorn"),
    ("Lintel", -33.2, .4, .12, None, "the finished lintel on its sledge"),
    ("Hearth", -46.2, 6.2, 0, None, "the landing's cook fire"),
    ("Banker", -53.6, 2.4, .25, None, "the mason's bench"),
    ("OddA", -48.6, -.2, .3, None, "blocks set down at the street's side"),
    ("OddA", -43.6, -22.6, 1.9, None, "blocks set down behind the tally pile"),
    ("OddB", -34.9, 8.6, .5, None, "blocks set down by the highest pile"),
    ("OddB", -57.0, 15.6, 1.2, None, "blocks set down in the north lane"),
    ("OddB", -66.0, -5.9, .2, None, "blocks set down where the road comes in"),
    ("OddB", -7.6, 1.0, .1, None, "blocks set down at the jetty's root"),
    ("Kiln", -29.5, 13.6, 0, None, "the lime kiln"),
    ("Lime", -26.0, 9.6, .4, None, "baskets of lime by the draw mouth"),
    ("Shed", -21.0, 13.0, 0, None, "the loading shed"),
    ("Platform", -51.8, 11.2, 0, None, "the trader's platform"),
    ("Platform", -57.6, -17.3, 2*H, None, "the broker's platform"),
    ("Platform", -53.7, -29.0, 2*H, None, "the burners' platform"),
    ("Platform", -11.6, 9.3, 0, None, "the divers' platform"),
    ("JettyRoot", JX, JY, 0, 0., "jetty, its shore end"),
    ("JettySteps", JX+10, JY, 0, 0., "jetty, the water steps"),
    ("JettyHoist", JX+20, JY, 0, 0., "jetty, the shear legs"),
    ("JettyEnd", JX+30, JY, 0, 0., "jetty, its outer end"),
]
FOOT = dict(Pile=3.45, Timbers=(3.3, 1.8), Lintel=(1.7, .7), Kiln=2.4, Lime=.6, Hearth=(1.1, .6), Banker=.7, OddA=.9, OddB=.7, Shed=(2.7, 1.9), Platform=(3.2, 3.2))
SECTION = "Ysan"


def heights():
    return json.loads((HERE/"draft"/"heights.json").read_text())      # {"x0","y0","step","z":[[...]]}, metres


def ground(G, x, y):
    i, j = (x-G["x0"])/G["step"], (y-G["y0"])/G["step"]
    a, b = int(i), int(j)
    f, g, z = i-a, j-b, G["z"]
    return z[b][a]*(1-f)*(1-g)+z[b][a+1]*f*(1-g)+z[b+1][a]*(1-f)*g+z[b+1][a+1]*f*g


def seated():
    G, out = heights(), []
    for key, x, y, a, z, what in SITE:
        if z is None:
            w = FOOT["Pile" if key.startswith("Pile") else key]
            w, d = w if isinstance(w, tuple) else (w, w)
            c, s = math.cos(a), math.sin(a)
            under = [ground(G, x+c*u-s*v, y+s*u+c*v) for u in (-w, 0, w) for v in (-d, 0, d)]
            z = min(under)+(.06 if key != "Platform" else .10) if key != "Platform" else sum(under)/9+.02
            spread = max(under)-min(under)
        else:
            spread = 0
        out.append((key, x, y, a, round(z, 3), what, round(spread, 2)))
    return out


def world(x, y, z):
    return [round(ANCHOR[0]+U*x, 1), round(ANCHOR[1]+U*y, 1), round(U*z, 1)]


def main():
    from works import FIRES
    d = HERE/"draft"
    rows, fires = [], []
    for key, x, y, a, z, what, _ in seated():
        i = "ysan/"+hashlib.sha1(what.encode()).hexdigest()[:16]
        rows.append(dict(id=i, key="ARGYsa"+key, section=SECTION, pos=world(x, y, z), turn=round(-a, 6), scale=1, what=what))
        for n, f in enumerate(FIRES.get(key, ())):
            c, s = math.cos(a), math.sin(a)
            put = lambda p: world(x+c*p[0]-s*p[1], y+s*p[0]+c*p[1], z+p[2])
            q = {**f, "id": f"{i}/fire{n}", "at": put(f["at"])}
            if "light_at" in f:
                q["light_at"] = put(f["light_at"])
            fires.append(q)
    if len({r["id"] for r in rows}) != len(rows):
        raise SystemExit("two pieces share one description")
    (d/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    (d/"fires.json").write_text(json.dumps(fires, indent=1)+"\n")
    for name in ("reservations", "interactions", "lights", "plants", "occlusion"):
        (d/f"{name}.json").write_text("[]\n")
    print(len(rows), "pieces,", len(fires), "fires")


if __name__ == "__main__":
    main()
