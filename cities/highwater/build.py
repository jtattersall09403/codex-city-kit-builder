"""python cities/highwater/build.py     Every model as a game file, its bases and its own sheets; check.py, below_check.py and backs.py must pass first. NIFLY names nifly's folder."""
import json
import math
import sys

import backs
import below_check
import check
import far
import models
import paint
from stock import DARK, HERE, LOOKS, OWN
from lite import dds, nif

DOOR = {"HoleDark", "CaveDark"}
# over 6,000 triangles, by the lead's word of 24 December: the flower, the house afloat, the cavern; and with them the leaves, which are the ground of this place, and its stone
BIG = {*(f"Leaf{n}" for n in range(1, 10)), "Flower", "FloatHouse", "Cavern", "CaveThroat", "CaveStones", "CaveDrops", "CaveStalks", "CavePads", "Hole", "BoatBed"}
FOLDER = "Argonia\\Highwater"


def main():
    if check.main()+below_check.main()+backs.main() and "--anyway" not in sys.argv:
        raise SystemExit("not written")
    P = models.pieces()
    over = [f"{k} {m.count:,}" for k, m in P.items() if m.count > 6000 and k not in BIG]       # the cost check reads the outside's pieces only
    if over:
        raise SystemExit("not written: over 6,000 triangles and not in BIG: "+", ".join(over))
    d = HERE/"draft"
    n = {}
    for dark in (False, True):
        n |= nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/"Highwater"/f"ARGHig{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **({"big": True} if k in BIG else {})) for k, m in P.items() if k.startswith("Cave") == dark], "Argonia", DARK if dark else LOOKS)
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles")
    L = far.pieces()
    f = nif.write([dict(path=d/"Data"/"LOD"/"meshes"/"Argonia"/"Highwater"/f"ARGHig{k}_lod_0.nif", name=f"ARGHig{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], "Argonia", LOOKS)
    (d/"lod").mkdir(exist_ok=True)
    (d/"lod"/"lod.json").write_text(json.dumps([dict(model=rf"{FOLDER}\ARGHig{k}.nif", lod=rf"{FOLDER}\ARGHig{k}_lod_0.nif", triangles=m.count) for k, m in L.items()], indent=1)+"\n")
    print(len(f), "far models,", sum(m.count for m in L.values()), "triangles")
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
