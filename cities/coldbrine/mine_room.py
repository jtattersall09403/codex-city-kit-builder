"""The mine as a room: what the viewer draws and what the export writes, from mine.py's forms."""
import hashlib
import pickle

import mine
from stock import HERE, mesh

WARM = (1., .58, .28)
DAY = [dict(id="shaft-day", at=(1.5, 0., 13.4), colour=(.78, .90, 1.), watts=42000., beam=.62, radius=16., shadow=True, fixture="the day that falls down the main shaft"),
       dict(id="pool-light", at=(1.5, 0., .9), colour=(.66, .84, .95), watts=1100., soft=1.2, radius=11., shadow=False, fixture="the day thrown up by the black water"),
       dict(id="stair-day", at=(16.5, -5.3, 10.6), colour=(.80, .90, 1.), watts=300., soft=.5, radius=7., shadow=False, fixture="the day at the head of the stair"),
       dict(id="older-day", at=(-46.4, 33.6, 4.6), colour=(.80, .90, 1.), watts=330., soft=.5, radius=8., shadow=False, fixture="the day at the older shaft's mouth"),
       dict(id="older-top", at=(-36., 27.6, 8.4), colour=(.72, .84, .95), watts=900., soft=.6, radius=9., shadow=True, fixture="a crack of day over the fallen shaft"),
       dict(id="hole-day", at=(-43., -.4, 1.9), colour=(.76, .92, .92), watts=110., soft=.5, radius=7., shadow=False, fixture="the day at the crab's hole"),
       dict(id="lair-glint", at=(-32., 5.4, 2.5), colour=(.66, .86, .86), watts=210., soft=.8, radius=6., shadow=False, fixture="what the clear salt lets through"),
       dict(id="nine", at=(-21., .8, 3.2), colour=(.70, .86, .95), watts=420., soft=.8, radius=8.5, shadow=False, fixture="what the clear salt lets through")]
AMBIENT = ((.13, .15, .17), (.075, .078, .080), (.105, .115, .125))


def models():
    """Every piece, and the lamps' places; made again only when a source has changed."""
    sig = hashlib.sha1(b"".join((HERE/f"{f}.py").read_bytes() for f in ("mine", "mine_solid", "salt", "stock", "yard"))).hexdigest()
    f = HERE/"draft"/"maps"/"mine.pkl"
    if f.exists():
        s, q = pickle.loads(f.read_bytes())
        if s == sig:
            return q
    P = mine.pieces()
    q = dict(parts={k: (m.parts, m.boxes, m.hulls) for k, m in P.items()}, lamps=[tuple(float(v) for v in p) for p in mine.LAMPS])
    f.write_bytes(pickle.dumps((sig, q)))
    return q


def meshes():
    out = {}
    for k, (a, b, c) in models()["parts"].items():
        m = out[k] = mesh.Mesh()
        m.parts, m.boxes, m.hulls = a, b, c
    import mend
    E = [v[0] for k, v in mine.VIEWS.items() if k != "plan"]+[(*p, z+1.65) for *p, z in EYES]
    import cutup
    return cutup.room(mend.mend(out, [(*q, 1.) for q in mine.standing(out)], E, "mine"), E, ("GalleryDoor",))


# where people stand, beside the views: x, y and the floor
EYES = [(14.5, -7., 8.2), (13., -13., 6.), (4., -14.4, 4.), (-8.2, -3., .45), (-8.2, 4., .45), (-13., 9.5, .5), (-17., 15., .5), (-16.5, 20.5, .56), (-26., 14.5, .5), (-34., 24., .9), (-37., 29., 1.6), (-42., 32.5, 2.4), (-32., 5.3, .42), (-38., 1.5, .5), (-24., 0., .4), (-18., 1.5, .4), (-17.5, -2., .4)]


def fires():
    return [dict(id=f"lamp-{i+1}", kind="candle", at=[round(v, 3) for v in p], light=True, fixture="built in") for i, p in enumerate(models()["lamps"])]


def scene(room):
    x, y, a = mine.DOOR
    P = {k: m.merged() for k, m in meshes().items()}
    lights = DAY+[dict(at=(p[0], p[1], p[2]+.22), colour=WARM, watts=95., soft=.09, radius=5.) for p in models()["lamps"]]
    return dict(pieces=P, placed=mine.standing(P), fires=fires(), lights=lights, ambient=AMBIENT, water=[(-9.8, -9.8, 9.8, 9.8, 0.)], views=mine.VIEWS, haze=.006, exposure=1.5)
