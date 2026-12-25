"""Where everything stands at Teel-Fen. Metres from the place's anchor, x east, y north, z over the water.

    python cities/teel-fen/plan.py        # draft/refs.jsonl, spots.json, reservations.json and the rest; reads draft/heights.json

The tree stands at the head of the creek with the egg beside it. The line of figures goes off westward from the tree in the order
in which they were made, the newest nearest, close together at first and further apart as they get worse. At its far end, over a low
rise and beside another water, lies the great crocodile of root, a grower's first seed doll.
"""
import functools
import hashlib
import json
import math

import numpy as np

import egg
import people
from stock import HERE, V

ANCHOR = (-81000., 141066.)
U = 70.
H = math.pi/2
SECTION = "Teel-Fen"
TREE = (49.7, 4.4, 1.2)             # held: ours to leave room for, never to make
TREE_ROOM = 6.0
LAST = (50.05, -2.15, math.radians(8))       # she kneels south of the tree and looks at it over the pool
HOUSE = (54.6, 21.2, math.radians(-14))        # its doorway looks to the tree
BEAST = (-124.0, -16.4, 0.)
BEAST_Z = 1.98
ROAD_ONE = (37.6, 14.6, math.radians(-128))       # the one who stands apart, beside the road, its back to whoever comes
GATE = (-2.74, 9.06, 0.)             # the foot of the slump, behind the twentieth figure from the tree: the way in goes north
REST = (66.6, 4.4, .35)            # the cook's spears, at the head of the creek
DEEP, LONG = egg.SLUMP["deep"], egg.SLUMP["long"]
KNEEL = (42.5, 6.2, -H-.2)              # Heem-Jasa's place, west of the tree's roots


def fade(d, a, b):
    """1 inside a, 0 beyond b."""
    t = np.clip((b-d)/max(b-a, 1e-6), 0, 1)
    return t*t*(3-2*t)


@functools.lru_cache(None)
def raw():
    G = json.loads((HERE/"draft"/"heights.json").read_text())
    return G["x0"], G["y0"], G["step"], np.array(G["z"], float)


def natural(x, y):
    x0, y0, s, Z = raw()
    from scipy.ndimage import map_coordinates
    x, y = np.asarray(x, float), np.asarray(y, float)
    return map_coordinates(Z, [((y-y0)/s).ravel(), ((x-x0)/s).ravel()], order=1, mode="nearest").reshape(np.broadcast(x, y).shape)


def patched(X, Y, Z):
    """The marsh with its few changes: level under the beast and the egg, a low swell each figure is rooted in, and the slump."""
    def level(x, y, a, rx, ry, z, soft, Z):
        c, s = math.cos(a), math.sin(a)
        u, v = (X-x)*c+(Y-y)*s, -(X-x)*s+(Y-y)*c
        d = np.hypot(np.maximum(abs(u)-rx, 0), np.maximum(abs(v)-ry, 0))
        k = fade(d, .3, soft)
        return Z*(1-k)+z*k
    c, s = math.cos(BEAST[2]), math.sin(BEAST[2])
    Z = level(BEAST[0]-2.4*c+2.2*s, BEAST[1]-2.4*s-2.2*c, BEAST[2], 4.8, 15.3, BEAST_Z, 5.0, Z)          # from its claws to its back, and from the stump to the end of the tail
    Z = level(HOUSE[0]-.6, HOUSE[1]-.4, HOUSE[2], 2.8, 2.6, floor_house(), 3.2, Z)
    u, v = X-GATE[0], Y-GATE[1]
    top = float(natural(GATE[0], GATE[1]-LONG))
    along = np.clip((v+LONG)/(LONG-1.9), 0, 1)          # level for the last two metres, so that the ground lies at the sill on the game's wider grid too
    low = top-DEEP*along
    wide = np.where(v > -2.2, 2.15+.48*np.clip(-v, 0, 2.2), 3.2-1.5*np.clip((-2.2-v)/(LONG-2.2), 0, 1))
    k = fade(abs(u)-wide, .0, 1.5)*fade(v, 1.9, 3.7)*np.where(v < -LONG, 0., 1.)          # it stays low behind the opening, under the crust that the mouth's model carries
    Z = Z*(1-k)+np.minimum(Z, low)*k
    return Z


@functools.lru_cache(None)
def floor_house():
    return round(float(natural(HOUSE[0], HOUSE[1])), 3)


def ground(x, y):
    """The patched ground at any point, as the game will draw it: the patch is written on a 1 metre grid."""
    x0, y0, s, Z = grid()
    from scipy.ndimage import map_coordinates
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = map_coordinates(Z, [((y-y0)/s).ravel(), ((x-x0)/s).ravel()], order=1, mode="nearest").reshape(np.broadcast(x, y).shape)
    return float(r) if r.ndim == 0 else r


@functools.lru_cache(None)
def grid():
    x0, y0, s, Z = raw()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    return x0, y0, s, patched(X, Y, Z.copy())


# --- the line: (model, x, y, turn), from the newest to the first made
def line():
    names = [n for n, _, _ in people.WHO][::-1]
    names.remove("Figure07c")
    x, y = 41.6, -2.9
    out = []
    n = len(names)
    for i, k in enumerate(names):
        g = np.random.default_rng(700+i)
        wob = 1.25*math.sin(i*2.05+.4)+.5*math.sin(i*.9)+g.uniform(-.25, .25)
        turn = H+(.55, .10, .85, -.25, .40, 1.05, .0, .70)[i % 8]+g.uniform(-.14, .14)          # they are guards: they look outward, away from the tree and over the walk
        px, py = x, y+wob
        if k.startswith("Figure02"):       # the fork of the two shows from the walk
            turn += H+.3
        out.append((k, round(px, 2), round(py, 2), round(turn, 3)))
        x -= 1.95+(5.1-1.95)*(i/(n-1))**1.27
        y += (-.02 if i < 16 else -.30)
    return out


@functools.lru_cache(None)
def seated():
    """(model, x, y, turn, z, what it is)."""
    rows = [("Last", *LAST, ground(*LAST[:2]), "the last figure, who kneels by the pool with a smooth face"),
            ("House", *HOUSE, floor_house(), "the egg of root, the wardens' house"),
            ("Hearth", *turned(HOUSE, *egg.HEARTH), HOUSE[2], None, "the cook's fire under the egg's lip"),
            ("Beast", *BEAST, BEAST_Z, "the great wooden crocodile on its side, a grower's first seed doll; its head has rotted off"),
            ("Mouth", *GATE, None, "the foot of the slump, two roots with the dark between them"),
            ("Rest", *REST, None, "the forked rest at the creek's head where the cook's spears lean"),
            ("Figure07c", *ROAD_ONE, None, "the figure beside the road, whose knees go the wrong way")]
    for i, (k, x, y, a) in enumerate(line()):
        rows.append((k, x, y, a, None, f"figure {i+2} of the line, counted from the tree"))
    out = []
    for k, x, y, a, z, w in rows:
        if k == "Mouth":
            z = float(natural(GATE[0], GATE[1]-LONG))-DEEP
        elif k == "Hearth":
            z = ground(x, y)
        elif z is None:       # rooted a little under the lowest ground round it
            r = [ground(x+.45*math.cos(t), y+.45*math.sin(t)) for t in np.linspace(0, 6.28, 9)]
            z = (min(r)+float(np.mean(r)))/2-.015
        out.append((k, float(x), float(y), float(a), round(float(z), 3), w))
    return tuple(out)


def walked(x, y):
    """Is this point on the wardens' trodden way: from the tree and the egg along the south side of the line?"""
    if -64 < x < 44 and abs(y-(path(x))) < 1.0:
        return True
    if abs(x-GATE[0]) < 2.6 and -9 < y-GATE[1] < 3:
        return True
    return 40 < x < 60 and -4 < y < 20 and math.hypot(x-49.7, y-4.4) < 9.5


def path(x):
    """The middle of the walk along the line, clear of every arm: read once from the real triangles (yards.py writes it)."""
    f = HERE/"draft"/"walk.json"
    P = walk_rows(f.stat().st_mtime if f.exists() else 0)
    return float(np.interp(x, P[:, 0], P[:, 1]))


@functools.lru_cache(2)
def walk_rows(_stamp):
    f = HERE/"draft"/"walk.json"
    return np.array(json.loads(f.read_text())["line"])[:, :2] if f.exists() else np.array([(x, y-2.4) for _, x, y, _ in line()][::-1])


def turned(frame, x, y):
    c, s = math.cos(frame[2]), math.sin(frame[2])
    return frame[0]+c*x-s*y, frame[1]+s*x+c*y


def world(x, y, z):
    return [round(ANCHOR[0]+U*float(x), 1), round(ANCHOR[1]+U*float(y), 1), round(U*float(z), 1)]


def key(k):
    return "ARGTeel"+k


def main():
    d = HERE/"draft"
    rows = [dict(id="teel-fen/"+hashlib.sha1(w.encode()).hexdigest()[:16], key=key(k), section=SECTION, pos=world(x, y, z), turn=round(-a, 6), scale=1, what=w) for k, x, y, a, z, w in seated()]
    faced = [r for r in rows if r["key"] == key("Last")][0]
    rows.append({**faced, "id": "teel-fen/last-with-her-face", "key": key("LastFaced"), "off": True, "switch": "figure.last.faced", "what": "the last figure with her face: off until the tree is healed, when it takes the place of the one with none"})
    faced["switch"] = "figure.last"
    if len({r["id"] for r in rows}) != len(rows):
        raise SystemExit("two pieces share one description")
    (d/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    x0, y0, s, Z = grid()
    np.savez_compressed(d/"LAND.npz", x=ANCHOR[0]+U*(x0+s*np.arange(Z.shape[1])), y=ANCHOR[1]+U*(y0+s*np.arange(Z.shape[0])), z=U*Z)
    print(len(rows), "pieces; the ground is changed at", int((abs(Z-raw()[3]) > .02).sum()), "points of", Z.size)


if __name__ == "__main__":
    main()
