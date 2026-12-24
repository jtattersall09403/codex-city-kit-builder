"""Every model of Teel-Fen, made once and remembered: what has not changed in its own files is not made again."""
import hashlib
import math
import pickle
import sys

import numpy as np

from stock import HERE, MOSS, MUD, ROOT, SKIN, STRAND, close, mesh  # noqa: F401

MAPS = HERE/"draft"/"maps"
FILES = dict(people=("stock", "hands", "people"), last=("stock", "hands", "people", "last"), beast=("stock", "beast"), egg=("stock", "egg"))


def make(k):
    import beast
    import egg
    import last
    import people
    return dict(people=people.pieces, last=last.pieces, beast=lambda: dict(Beast=beast.near()[0]),
                egg=lambda: dict(House=egg.house(), Hearth=egg.hearth(), Mouth=egg.mouth(), Gap=egg.gap(), Rest=egg.rest()))[k]()


def remembered(k, files, f):
    MAPS.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha1(b"".join((HERE/f"{q}.py").read_bytes() for q in files)+(ROOT/"kits/root-and-sap/grown.py").read_bytes()).hexdigest()[:12]
    p = MAPS/f"{k}.pkl"
    old = pickle.loads(p.read_bytes()) if p.exists() else (None, None)
    if old[0] != sig:
        old = (sig, {n: (m.parts, m.boxes, m.hulls) for n, m in f().items()})
        p.write_bytes(pickle.dumps(old))
        print("made", k, file=sys.stderr)
    out = {}
    for n, (a, b, c) in old[1].items():
        m = mesh.Mesh()
        m.parts, m.boxes, m.hulls = {q: list(v) for q, v in a.items()}, list(b), list(c)
        out[n] = m
    return out


def pieces():
    out = {}
    for k, files in FILES.items():
        out.update(remembered(k, files, lambda k=k: make(k)))
    return out


def eyes(P, high=1.65, turn=0.):
    """Where people stand to look: round every piece, in the egg and in the beast."""
    import plan
    out = []
    for k, x, y, a, z, _ in plan.seated():
        if k in P:
            lo, hi = P[k].bounds()
            r = max(1.6, float(np.hypot(*np.maximum(abs(lo), abs(hi))[:2]))+1.2)
            for t in np.linspace(0, 2*math.pi, 8, endpoint=False)+turn:
                e = np.array([x+r*math.cos(t), y+r*math.sin(t)])
                out.append((*e, float(plan.ground(*e))+high))
    hx, hy, _ = plan.HOUSE
    for q in ((hx, hy), (hx+.8, hy+.6), (hx-.6, hy+.8), (-124.4, -8), (-124.4, -14), (-124.4, -20), (-127, -14), (-126, -18)):
        out.append((*q, float(plan.ground(*q))+high))
    return np.array(out)


def finished():
    """The models with their corner shade, damp foot and moss in vertex colour, each shaded where it stands."""
    import plan
    from lite import shade, weather
    P = pieces()
    seat = plan.seated()
    where = {}
    for k, x, y, a, z, _ in seat:
        where.setdefault(k, []).append((x, y, a, z))
    n = sum(close(P, eyes(P, h, t), where) for h, t in ((1.65, 0.), (1.2, .39), (1.9, .2)))
    print(n, "thin faces are closed from behind")
    place = {k: (x, y, a, z) for k, x, y, a, z, _ in seat}
    place["LastFaced"] = place["Last"]
    order = {k: i for i, (k, *_) in enumerate(plan.line())}
    n = len(order)
    kinds = {STRAND: "old", SKIN: "timber", MUD: "rough", MOSS: "leaf"}
    for k, m in P.items():
        age = order.get(k, 14 if k == "Figure07c" else 0)/n if k != "Beast" else 1.
        C = weather.Climate(damp=.55, foot=.42, green=.30+.35*age, runs=.15, moss=.12+.85*age, dust=0, bleach=.10, depth=1.25)
        weather.apply(m, C, kinds, foot=0.)
    refs = [(k, np.array([x, y, z]), a, 1., "") for k, x, y, a, z, _ in seat if k in P]
    x0, y0, s, Z = plan.grid()
    X, Y = np.meshgrid(x0+np.arange(Z.shape[1])*s, y0+np.arange(Z.shape[0])*s)
    Q = np.stack([X, Y, Z], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    land = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
    faced = P.pop("LastFaced", None)
    shade.place(P, refs, extra=[land], low=.42, reach=1.6, skip=(MOSS,), store=MAPS/"shade.pkl")
    if faced is not None:
        r = [q for q in refs if q[0] == "Last"][0]
        shade.place(dict(LastFaced=faced), [("LastFaced", *r[1:])], extra=[land], low=.42, reach=1.6, store=MAPS/"shade2.pkl")
        P["LastFaced"] = faced
    return P


def far():
    """The far model of each piece over 512 units (7.3 metres), and of the egg: meshed again from the same masses, coarse."""
    import beast
    import egg
    return remembered("far", ("stock", "beast", "egg"), lambda: dict(Beast=beast.far(), House=egg.house_far(), Mouth=egg.mouth_far()))
