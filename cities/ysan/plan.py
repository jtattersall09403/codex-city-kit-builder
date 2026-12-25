"""Where everything stands at Ysan. Metres from the place's anchor (its world_x, world_y), x east, y north, z over the water.

    python cities/ysan/plan.py        # draft/refs.jsonl, fires.json and the rest; reads draft/heights.json

Two masses with a wide gap between them: the giant on the root of the spit, its head on the spit's end. The kiln, the shed and the
cook fire stand in the gap. The stone waits in low piles along the two shores, in lanes. The jetty runs dead straight out to the
east for 38 m, and nothing stands on that side of it.
"""
import hashlib
import json
import math
from pathlib import Path

import numpy as np

import giant
from giant import PALM
from works import ARCH, HALF

HERE = Path(__file__).resolve().parent
ANCHOR = (224378.9, 134717.4)
U = 70.
H = math.pi/2
JY = 4.3                       # the jetty's middle line
JX = -4.5                      # its shore end
GIANT = (-60., -21., math.radians(-95), 1.80)       # it faces east over the water: from the road its whole back, both shoulders and the arm it leans on; from the jetty its belly, knees and hand; from both, sky between it and its head
HEAD = (-9.5, 14.8, math.radians(-50), .35)         # its chin on the shore beside the jetty's root; turned half away from road and jetty alike, so that both see its snout and its open jaw from the side


def at(frame, x, y, z=0.):
    """From the giant's or the head's own metres to the place's."""
    c, s = math.cos(frame[2]), math.sin(frame[2])
    return frame[0]+c*x-s*y, frame[1]+s*x+c*y, frame[3]+z


_lid, _bench, _next = at(GIANT, *giant.LID), at(GIANT, 15.6, 6.0), at(GIANT, 14.4, -.6)
# piece, x, y, turn (from above, against the clock), z (None: the lowest ground under it), what it is
LITTER = (-64., 26.)          # the middle of the piles: what lies about their feet is one model, on the real ground
SITE = [
    *[(k, *GIANT[:2], GIANT[2], GIANT[3], w) for k, w in (("GiantTrunk", "the giant, its trunk, neck and stump"), ("GiantLegs", "the giant, its legs, its lap and the stairs"), ("GiantArm", "the giant, its arm and hand"), ("HandShop", "the stone-seller's awning, mats and idols in the giant's hand"), ("GiantTail", "the giant, its tail"))],
    ("SeatLid", _lid[0], _lid[1], GIANT[2], _lid[2], "the lid of the shaft at the giant's seat"),
    *[(k, *HEAD[:2], HEAD[2], HEAD[3], w) for k, w in (("Head", "the giant's head"), ("HeadHall", "the hall in the giant's head"), ("HeadLife", "the divers' mat, cords and floats at the giant's lip"), ("Tongue", "the giant's tongue, the way up into its mouth"))],
    *[(k, *at(GIANT, 0, 0)[:2], GIANT[2], GIANT[3], w) for k, w in (("FallenA", "what has come down round the giant, by its hand"), ("FallenB", "what has come down round the giant, by its tail"))],
    ("Litter", *LITTER, 0, 0., "chips and broken blocks at the feet of the piles"),
    ("Scaffold", *at(GIANT, 0, 0)[:2], GIANT[2], GIANT[3], "the scaffold and the ramp at the unfinished arm"),
    ("PileGreat", -58.5, 31.0, H, None, "north shore, west pile"),
    ("PileLow", -40.4, 21.6, 0, None, "north shore, east pile"),
    ("PileStair", -74.5, 21.8, H, None, "north shore, the pile with the stair"),
    ("PileMiddle", -60.0, 20.8, 2*H, None, "north shore, middle pile"),
    ("PileSmall", -74.0, 33.8, 0, None, "north shore, the last pile"),
    ("Timbers", -82.0, 3.0, 1.2, None, "hewn timber for the scaffold"),
    ("Lintel", -37.5, 6.4, .4, None, "a finished lintel on its sledge"),
    ("Hearth", -28.0, 3.2, 0, None, "the landing's cook fire"),
    ("Banker", _bench[0], _bench[1], GIANT[2]-.1, None, "the mason's bench"),
    ("OddA", _next[0], _next[1], GIANT[2]+4.20, None, "the next stones for the arm"),
    ("OddA", -37.8, -16.0, 1.9, None, "blocks set down by the water"),
    ("OddB", -53.4, 15.6, .5, None, "blocks set down before the piles"),
    ("OddB", -86.5, 15.4, .2, None, "blocks set down where the road comes in"),
    ("OddB", -22.0, .2, .1, None, "blocks set down on the way to the jetty"),
    ("Kiln", -24.4, 15.0, 0, None, "the lime kiln"),
    ("Lime", -20.6, 11.9, .4, None, "baskets of lime by the draw mouth"),
    ("Shed", -32.6, 17.6, 0, None, "the loading shed"),
    ("Platform", -85.5, 27.6, 1*H, None, "the buyer's platform"),
    ("Platform", -48.8, 27.4, 0, None, "the lime-burner's platform"),
    ("JettyRoot", JX, JY, 0, 0., "jetty, its shore end"),
    ("JettySteps", JX+10, JY, 0, 0., "jetty, the water steps"),
    ("JettyHoist", JX+20, JY, 0, 0., "jetty, the shear legs"),
    ("JettyEnd", JX+30, JY, 0, 0., "jetty, its outer end"),
    ("ArchDoor", JX+30+ARCH["x"]-ARCH["door"][0]/2, JY+HALF-ARCH["deep"]+.13, 0, ARCH["floor"], "the slab in the last arch"),
]
# where each held tent stands: x, y, the turn of its open front (which looks along -y at 0), the floor under it, its scale
TENTS = dict(Trader=(*at(GIANT, PALM[0]+.2, PALM[1]-.1)[:2], GIANT[2]+math.pi, GIANT[3]+.70, 1.25), Mason=(*at(GIANT, .45, 4.4)[:2], GIANT[2]+math.pi, GIANT[3]+giant.LAP, 1.1),
             Buyer=(-85.5, 27.6, H, None, 1.25), Burner=(-48.8, 27.4, 0., None, 1.25))
FOOT = dict(Pile=3.45, Timbers=(3.3, 1.8), Lintel=(1.7, .7), Kiln=2.4, Lime=.6, Hearth=(1.1, .6), Banker=.7, OddA=.9, OddB=.7, Spoil=1.1, Chips=.4, Split=.8, Raised=(1.1, .5), Levers=(1., .6), Shed=(2.7, 1.9), Platform=(3.2, 3.2))
LANE = (-67.3, 27.2)          # the open middle of the lane of piles
SECTION = "Ysan"


def heights():
    """The real ground, {"x0","y0","step","z":[[...]]} in metres, made level where the giant's hand, its feet and the lid behind its seat lie on it."""
    G = json.loads((HERE/"draft"/"heights.json").read_text())
    z = np.array(G["z"], float)
    X, Y = np.meshgrid(G["x0"]+np.arange(z.shape[1])*G["step"], G["y0"]+np.arange(z.shape[0])*G["step"])
    for u, v, r, up in ((PALM[0], PALM[1]+.5, 9.5, .16), (0, 16., 15., .12), (giant.LID[0], giant.LID[1]-1.5, 6.5, 0.)):
        x, y, _ = at(GIANT, u, v)
        k = .5-.5*np.cos(math.pi*np.clip((r-np.hypot(X-x, Y-y))/(.45*r), 0, 1))
        k = k*(z > .8)
        z = z*(1-k)+(GIANT[3]+up)*k
    x, y, _ = at(HEAD, 0, 3.)       # the sand the tide has heaped under the chin, so that it lies on it and the tongue comes down to wet sand
    k = .5-.5*np.cos(math.pi*np.clip((10.5-np.hypot(X-x, Y-y))/4.5, 0, 1))
    z = np.where(z < .22, z*(1-k)+.22*k, z)
    G["z"] = z.tolist()
    return G


def ground(G, x, y):
    i, j = (x-G["x0"])/G["step"], (y-G["y0"])/G["step"]
    a, b = int(i), int(j)
    f, g, z = i-a, j-b, G["z"]
    return z[b][a]*(1-f)*(1-g)+z[b][a+1]*f*(1-g)+z[b+1][a]*(1-f)*g+z[b+1][a+1]*f*g


def seated():
    import haul
    G, out = heights(), []
    for key, x, y, a, z, what in SITE+haul.places(G):
        if key in haul.ROUTES:       # made where it lies: its height is its first point's
            z = haul.haulway(key, G)[1][2]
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


def tents():
    """Each tent's x, y, turn, floor and scale; one on a platform takes its platform's height."""
    on = {(round(x, 1), round(y, 1)): z+.42 for k, x, y, _a, z, *_ in seated() if k == "Platform"}
    return {n: (x, y, a, on[round(x, 1), round(y, 1)] if z is None else z, s) for n, (x, y, a, z, s) in TENTS.items()}


def world(x, y, z):
    return [round(ANCHOR[0]+U*x, 1), round(ANCHOR[1]+U*y, 1), round(U*z, 1)]


def main():
    from works import FIRES
    from doors import DOORS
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
    (d/"interactions.json").write_text(json.dumps(DOORS(world), indent=1)+"\n")
    for name in ("reservations", "lights", "occlusion"):       # the plants are green.py's
        (d/f"{name}.json").write_text("[]\n")
    print(len(rows), "pieces,", len(fires), "fires")


if __name__ == "__main__":
    main()
