"""Where everything stands at Highwater. Metres from the place's anchor, x east, y north, z over the water.

    python cities/highwater/plan.py        # draft/refs.jsonl and the rest; reads draft/heights.json

Every model of the leaves is made where it stands, so its place in the world is the anchor plus its own middle and its turn is 0.
"""
import json
import math

import numpy as np

from stock import HERE

ANCHOR = (-112000., 166185.)
U = 70.
SECTION = "Highwater"


def heights():
    return json.loads((HERE/"draft"/"heights.json").read_text())


_G = heights()
_Z = np.array(_G["z"], float)
HOLE = (14., 12.6, 2.45, 0., -1.)        # the mouth's middle, x, y, its floor; the side of it where the basket's line is
RILL = [(15.6, 6.6, 2.32), (14.5, 9.6, 2.36), (14., 12.4, 2.40)]      # the bed that the water cut as it ran out, down to which the ground is worn


LEVEL = [(-38.6, 1.6, 2.3, 1.7), (10.7, 10.3, 2.3, 1.5)]      # trodden level: where the catch is gutted, where the basket's line is; x, y, how wide, the slope round it


def cut(Z):
    """The ground worn down under the throat and along the bed that leads to it; nowhere else. Its edges are wide enough for the game's own ground, 1.83 m from corner to corner."""
    import throat
    X, Y = np.meshgrid(_G["x0"]+np.arange(Z.shape[1])*_G["step"], _G["y0"]+np.arange(Z.shape[0])*_G["step"])
    way, k = throat.spiral(14, 0., 1.12)
    way = np.concatenate([[(*p[:2], p[2]) for p in RILL], way[1:]+np.array([HOLE[0], HOLE[1], HOLE[2]-.12])])
    wide = np.r_[1.0, 1.5, 2.2, np.full(len(way)-3, 2.75)]
    best = Z.copy()
    for a, b, u, v in zip(way, way[1:], wide, wide[1:]):
        d = b-a
        t = np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/max(d[0]**2+d[1]**2, 1e-9), 0, 1)
        far = np.hypot(X-a[0]-d[0]*t, Y-a[1]-d[1]*t)-(u+(v-u)*t)
        k = np.clip(far/1.7, 0, 1)
        k = k*k*(3-2*k)
        best = np.minimum(best, np.where(k < 1, (a[2]+d[2]*t)*(1-k)+Z*k, Z))
    for x, y, r, s in LEVEL:
        k = np.clip(1-(np.hypot(X-x, Y-y)-r)/s, 0, 1)
        k = k*k*(3-2*k)
        i, j = round((y-_G["y0"])/_G["step"]), round((x-_G["x0"])/_G["step"])
        best = best*(1-k)+best[i, j]*k
    return best


_Z = cut(_Z)


def ground(x, y):
    i, j = (x-_G["x0"])/_G["step"], (y-_G["y0"])/_G["step"]
    a, b = int(i), int(j)
    f, g, z = i-a, j-b, _Z
    return float(z[b][a]*(1-f)*(1-g)+z[b][a+1]*f*(1-g)+z[b+1][a]*(1-f)*g+z[b+1][a+1]*f*g)


def land():
    """The ground as triangles."""
    X, Y = np.meshgrid(_G["x0"]+np.arange(_Z.shape[1])*_G["step"], _G["y0"]+np.arange(_Z.shape[0])*_G["step"])
    Q = np.stack([X, Y, _Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


def world(x, y, z):
    return [round(ANCHOR[0]+U*x, 1), round(ANCHOR[1]+U*y, 1), round(U*z, 1)]


def origin(key):
    """A piece's own middle, so that each stands in the cell of the world where it is seen and its corners stay close to its zero."""
    import leaves
    k = key[-1]
    if key.startswith("Planks"):
        p, q = [leaves.AT[int(c)] for c in key[-2:]]
        return round((p[0]+q[0])/2, 2), round((p[1]+q[1])/2, 2), leaves.DECK
    if k.isdigit():
        return (*leaves.AT[int(k)], leaves.DECK)
    return 0., 0., 0.


def site():
    """piece, x, y, turn, z, what it is. What is made in the place's own metres stands at its own middle, unturned."""
    out = [(f"Leaf{n}", w) for n, w in WHAT.items()]+[(f"Stalk{n}", f"the stalk of the {ORDER[n]} leaf") for n in WHAT]
    out += [("Moss9", "the curtain of moss on the broken leaf")]
    out += [(f"Treads{n}", f"the treads up the {ORDER[n]} leaf") for n in (2, 9)]
    out += [(f"Planks{k}", f"the planks from the {ORDER[int(k[0])]} leaf to the {ORDER[int(k[1])]}") for k in ("12", "23", "45", "56", "67", "78", "89")]
    out = [(k, *origin(k)[:2], 0., origin(k)[2], w) for k, w in out]
    x, y, z = FLOWER
    out.append(("Flower", x, y, 0., z, "the dried flower, the wardens' home"))
    import throat
    out.append(("Hole", *HOLE[:2], 0., HOLE[2], "the hole that the lake went down, a stone shell"))
    at, turn, _ = throat.way_down()
    out.append(("HoleDark", *(float(v) for v in HOLE[:2]+at[:2]), turn, float(HOLE[2]+at[2]), "the dark in the throat: the way down"))
    x, y, z, a = BOAT
    out.append(("BoatBed", x, y, a, z, "the boat's bed of reeds, its tilt and its rope"))
    out += [(k, *at, w) for k, *at, w in DRESS()]
    return out


def DRESS():
    """What is built out of doors, each on what it stands on: piece, x, y, turn, z, what."""
    import leaves
    r = leaves.rim(1, -78, .96)
    d = leaves.DECK
    g = lambda x, y: round(ground(x, y), 3)
    return [("Fireside", -41.6, -19.4, math.radians(20), d, "the wardens' cook fire on its clay tray"), ("SmokeRack", -41.9, -22.6, math.radians(118), d, "the eel smoke rack"),
            ("Cane", float(r[0]), float(r[1]), math.radians(192-0.), d, "a cane over the rim, its line down to the pool"),
            ("NetStand", 40.6, -5.6, math.radians(-28), d, "a stand of poles where a net is dried"), ("Bundles", 52.2, -18.0, math.radians(125), d, "cut reed, tied and put by"),
            ("Gutting", -38.6, 1.9, math.radians(12), g(-38.6, 1.9), "the gutting stone at the foot of the ramp"), ("ShrinePost", -28.4, 1.6, math.radians(46), g(-28.4, 1.6), "the post of the small shrine")]


ORDER = ("", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth")
WHAT = {1: "the first leaf, the wardens'", 2: "the second leaf, the way up", 3: "the third leaf, with the boat", 4: "the fourth leaf, at the bank", 5: "the fifth leaf", 6: "the sixth leaf", 7: "the seventh leaf", 8: "the eighth leaf", 9: "the ninth leaf, the broken one"}
FLOWER = (-50.2, -17.8, 6.4)
BOAT = (-19.7, -15.8, 6.4, math.radians(12))      # its middle, the leaf under it, where its bow points


def ponds():
    """Rain that stands on a leaf: middle x, y, its level, its radius."""
    import leaves
    out = []
    for n, s in leaves.SHAPE.items():
        if "pond" in s:
            x, y, r = s["pond"]
            p = leaves.on(n, x, y, -.045)
            out.append((*[round(float(v), 3) for v in p], round(r*1.24, 2)))
    return out


def lamps():
    """Lamps as (x, y, z, watts for the preview, colour)."""
    x, y, z = FLOWER
    return [(x, y, z+2.9, 160., (1., .62, .42))]


def main():
    import hashlib
    import spots
    d = HERE/"draft"
    rows = []
    for key, x, y, a, z, what in site():
        rows.append(dict(id="highwater/"+hashlib.sha1(what.encode()).hexdigest()[:16], key="ARGHig"+key, section=SECTION, pos=world(x, y, z), turn=round(-a, 6), scale=1, what=what))
    if len({r["id"] for r in rows}) != len(rows):
        raise SystemExit("two pieces share one description")
    (d/"refs.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    S = [dict(id=i, need=PLACE, kind=k, at=world(x, y, z), turn=round(math.remainder(a, math.tau), 4), metres=[round(v, 3) for v in (x, y, z)], **{"for": w}) for i, k, x, y, z, a, w in spots.rows()]
    (d/"spots.json").write_text(json.dumps(S, indent=1)+"\n")
    W = [dict(id=f"highwater/pond-{i+1}", what="rain on a leaf", at=world(x, y, z), radius=round(r*U, 1), squash=round(1/1.15, 3)) for i, (x, y, z, r) in enumerate(ponds())]
    (d/"water.json").write_text(json.dumps(W, indent=1)+"\n")
    x, y, z = FLOWER
    P = ponds()
    R = [dict(id="highwater/hist-shoot", role="hist", at=world(-28.45, 1.68, ground(-28.45, 1.68)), turn=.8, height=round(1.5*U), footprint=[round(.3*U)]*2, what="the cut shoot of a Hist, bound to the shrine's post: held, never made"),
         *[dict(id=f"highwater/frogs-{i+1}", role="creature", at=world(q[0]+q[3]*.8, q[1], q[2]+.05), what="a frog or two at the edge of a leaf's rain pond: the game's own") for i, q in enumerate(P)],
         *[dict(id=f"highwater/bones-{i+1}", role="held", at=world(bx, by, ground(bx, by)), turn=t, what=w) for i, (bx, by, t, w) in enumerate(BONES)]]
    (d/"reservations.json").write_text(json.dumps(R, indent=1)+"\n")
    for name in ("lights", "occlusion"):
        (d/f"{name}.json").write_text("[]\n")
    x, y = _G["x0"]+np.arange(_Z.shape[1])*_G["step"], _G["y0"]+np.arange(_Z.shape[0])*_G["step"]
    np.savez_compressed(d/"LAND.npz", x=ANCHOR[0]+U*x, y=ANCHOR[1]+U*y, z=U*_Z)
    print(int((np.abs(_Z-heights()["z"]) > .005).sum()), "corners of the ground worn down at the hole;", len(rows), "pieces,", len(S), "spots,", len(W), "ponds")


# old white bones at the pool's end, held; half in the water, none beside a leaf's stalk
BONES = [(98.9, 9.2, .6, "a rib cage of a deer or a guar, half in the mud"), (100.6, 8.0, 2.1, "a long bone and a skull beside it"), (96.4, 7.4, 4.0, "a few small bones, picked clean"), (92.0, 9.6, 1.2, "the leavings of other days: fish bones")]
PLACE = "outpost-m11-m63"

if __name__ == "__main__":
    main()
