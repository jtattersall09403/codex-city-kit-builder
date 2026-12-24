"""work/bvenv/bin/python cities/teel-fen/room_look.py OUT [view ...] [--big]     Clean pictures of the room of hands, from where a person stands."""
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"core"))
from lite.inside import Inside  # noqa: E402

a = [q for q in sys.argv[1:] if q != "--"]
big = "--big" in a
out, *want = [q for q in a if q != "--big"]
D = pickle.loads((HERE/"draft"/"maps"/"room.pkl").read_bytes())
S = Inside(D["skins"], D["maps"], ambient=1., tone=(.86, .93, 1.), lit="RooAmber", glow=2.6)
for k, m in D["pieces"].items():
    S.piece(k, {q: [np.frombuffer(v[0], "f4").reshape(v[1]) for v in vs] for q, vs in m.items()})
    S.place(k, (0, 0, 0), 0, 1)
for q in D["lights"]:
    x, y, z = q["at"]
    if q["kind"] == "daylight":
        L = S.b.data.lights.new("beam", "SPOT")
        L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = 2600, (.86, .95, .88), .95, .7, .12
        o = S.b.data.objects.new("beam", L)
        o.location = (x, y, z+.1)
        S.s.collection.objects.link(o)
        S.lamp((x, y, 1.1), (.80, .92, .84), 190, .5, False)
    else:
        S.lamp((x, y, z), tuple(q["colour"]), 110*q["strength"], .5, False)
for x, y, _ in D["line"]:          # the even low light a room of the game has everywhere
    S.lamp((x, y, 1.7), (.80, .84, .80), 115, .8, False)
for n, (eye, aim, lens) in D["views"].items():
    if not want or n in want:
        S.shoot(Path(out)/f"r_{n}.jpg", eye, aim, lens, size=(1280, 803) if big else (760, 477), spp=24 if big else 10)
