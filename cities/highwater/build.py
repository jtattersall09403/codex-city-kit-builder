"""python cities/highwater/build.py     Every model as a game file, its bases and its own sheets; check.py must pass first. NIFLY names nifly's folder."""
import json
import math
import sys

import check
import models
import paint
from stock import HERE, LOOKS, OWN
from lite import dds, nif

DOOR = set()
FOLDER = "Argonia\\Highwater"


def main():
    if check.main() and "--anyway" not in sys.argv:
        raise SystemExit("not written")
    P = models.pieces()
    d = HERE/"draft"
    n = nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/"Highwater"/f"ARGHig{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls) for k, m in P.items()], "Argonia", LOOKS)
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles")
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B["ARGHig"+k] = dict(model=rf"{FOLDER}\ARGHig{k}.nif", sig="DOOR" if k in DOOR else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    (d/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    paint.main([])
    t = d/"Data"/"textures"/"Argonia"/"Highwater"
    want = [k for k in OWN if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (paint.OUT/f"{k}_d.png").stat().st_mtime]
    if want:
        print(dds.pack(paint.OUT, t, want, {k: 2048 for k in want}, 3))


if __name__ == "__main__":
    main()
