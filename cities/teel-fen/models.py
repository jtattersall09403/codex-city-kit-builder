"""Every model of Teel-Fen, made once and remembered: what has not changed in its own files is not made again."""
import hashlib
import pickle
import sys

import numpy as np

from stock import HERE, MOSS, MUD, ROOT, SKIN, STRAND, mesh  # noqa: F401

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


def finished():
    """The models with their corner shade, damp foot and moss in vertex colour, each shaded where it stands."""
    import plan
    from lite import shade, weather
    P = pieces()
    seat = plan.seated()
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
