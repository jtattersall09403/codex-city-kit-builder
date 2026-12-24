"""python cities/ysan/build.py     Every model of Ysan as a game file, its bases and its own sheets; what has not changed is not made again.

NIFLY names nifly's folder. Tsonac's sheets it uses are already among the game's own copies: draft/Data holds only Ysan's own.
"""
import json
import math

import far
import models
import paint
from stock import HERE, LOOKS
from lite import dds, nif

SPACE = "Ysan"
DOOR = {"ArchDoor", "SeatLid"}


def main():
    P = models.pieces()
    d = HERE/"draft"
    looks = {**LOOKS, "glow": dict(gloss=30, spec=.3, glow=1.1)}
    n = nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/"Tsonac"/f"ARGYsa{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, big=k in ("GiantTrunk", "GiantLegs", "GiantArm", "Head")) for k, m in P.items()], r"Argonia\Tsonac", looks)
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles")
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B["ARGYsa"+k] = dict(model=rf"Argonia\Tsonac\ARGYsa{k}.nif", sig="DOOR" if k in DOOR else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    L = far.pieces()       # the far models, one for each piece over 512 units
    f = nif.write([dict(path=d/"Data"/"LOD"/"meshes"/"Argonia"/"Tsonac"/f"ARGYsa{k}_lod_0.nif", name=f"ARGYsa{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], r"Argonia\Tsonac", looks)
    (d/"lod").mkdir(exist_ok=True)
    (d/"lod"/"lod.json").write_text(json.dumps([dict(model=B["ARGYsa"+k]["model"], lod=rf"Argonia\Tsonac\ARGYsa{k}_lod_0.nif", triangles=m.count) for k, m in L.items()], indent=1)+"\n")
    print(len(f), "far models,", sum(m.count for m in L.values()), "triangles")
    (d/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    paint.main([])
    t = d/"Data"/"textures"/"Argonia"/"Tsonac"
    want = [k for k in paint.OWN if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (paint.OUT/f"{k}_d.png").stat().st_mtime]
    if want:
        print(dds.pack(paint.OUT, t, want, {k: 1024 if k in ("YsaFibre", "YsaCloth") else 2048 for k in want}, 1))


if __name__ == "__main__":
    main()
