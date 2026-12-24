"""python cities/coldbrine/build.py     Every model of both places as a game file, inside and out, with its far model, its bases and its own sheets; check.py must pass first. NIFLY names nifly's folder."""
import json
import math
import shutil
import sys

from PIL import Image

import check
import far
import mine_room
import models
import paint
import rooms
from furnishing import PLACE
from place import PRE
from stock import LOOKS, OWN
from lite import dds, nif

NAME = dict(coldbrine="Coldbrine", marshgate="Marshgate")
DOOR = {"Dark", "PanHouseDoor", "HutDoor", "ShedDoor", "GalleryDoor"}
# whole buildings, whole pans and lengths of the hedge, each one model: over 6,000 triangles and under 40,000
BIG = {*(f"PanWall{i}" for i in range(1, 8)), "PanFloor7", "PanHouse", "Headframe", "Hut", "Shed", "Hollow", "Adit", "HedgeA", "HedgeB", "HedgeC", "HedgeTip", "HedgeJambW", "HedgeJambE", "House",
       "PanHouseInside", "ShedInside", "HutInside", "MinePool", "MineGalleries", "MineBurrow", "MineCrust", "MineTimber", "MineBroken"}


def inside():
    """The models that stand in rooms alone."""
    out = dict(mine_room.meshes())
    for n in ("PanHouse", "Hut", "Shed"):
        for k, m in rooms.meshes(n).items():
            out.setdefault(k, m)
    return out


def main():
    if check.main() and "--anyway" not in sys.argv:
        raise SystemExit("not written")
    for place, d in PLACE.items():
        P = models.pieces(place)
        if place == "coldbrine":
            P = {**inside(), **P}
        pre, N = PRE[place], NAME[place]
        folder = f"Argonia\\{N}"
        old = d/"Data"/"meshes"
        if old.exists():
            shutil.rmtree(old)                              # our own last export, ignored by git: a model that has gone may not stay
        (d/"cost.json").unlink(missing_ok=True)
        n = nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/N/f"{pre}{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, **({"big": True} if k in BIG else {})) for k, m in P.items()], "Argonia", LOOKS)
        L = far.pieces(place)
        nif.write([dict(path=d/"Data"/"LOD"/"meshes"/"Argonia"/N/f"{pre}{k}_lod_0.nif", name=f"{pre}{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], "Argonia", LOOKS)
        (d/"lod").mkdir(exist_ok=True)
        (d/"lod"/"lod.json").write_text(json.dumps([dict(model=rf"{folder}\{pre}{k}.nif", lod=rf"{folder}\{pre}{k}_lod_0.nif", triangles=m.count) for k, m in L.items()], indent=1)+"\n")
        B = {}
        for k, m in P.items():
            lo, hi = m.bounds()
            B[pre+k] = dict(model=rf"{folder}\{pre}{k}.nif", sig="DOOR" if k in DOOR else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
        (d/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
        print(place, len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles;", len(L), "far models,", sum(m.count for m in L.values()), "triangles")
        if "--no-sheets" in sys.argv:
            continue
        paint.main([])
        t = d/"Data"/"textures"/"Argonia"/N
        want = [k for k in OWN[place] if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (paint.OUT/f"{k}_d.png").stat().st_mtime]
        if want:
            print(dds.pack(paint.OUT, t, want, {k: Image.open(paint.OUT/f"{k}_d.png").width for k in want}, 3))


if __name__ == "__main__":
    main()
