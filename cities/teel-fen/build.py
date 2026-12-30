"""python cities/teel-fen/build.py [KEY ...]     Every model of Teel-Fen as a game file, its bases, its far models and the family's sheets. NIFLY names nifly's folder.

The sheets belong to the Root and Sap family, so they go to its own folder; the models go to Teel-Fen's.
"""
import json
import math
import sys

import models
import room
import room_scene
from stock import AMBER, HERE, LOOKS, MOSS, MUD, SKIN, STRAND, hanging
from lite import dds, nif

DOOR = {"Gap"}
OUT = HERE/"draft"
SHEETS = {STRAND: 2048, SKIN: 1024, MUD: 1024, MOSS: 1024, AMBER: 512}


def main(want):
    hanging()
    P = {k: m for k, m in {**models.finished(), **(room_scene.shaded(room.pieces()) if not want or any(k.startswith("Hands") for k in want) else {})}.items() if not want or k in want}
    n = nif.write([dict(path=OUT/"Data"/"meshes"/"Argonia"/"TeelFen"/f"ARGTeel{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls, big=k in ("Beast", "House", "Last", "LastFaced", "Mouth") or k.startswith("Hands")) for k, m in P.items()], r"Argonia\RootAndSap", LOOKS)
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles")
    f = OUT/"bases.json"
    B = json.loads(f.read_text()) if want and f.exists() else {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B["ARGTeel"+k] = dict(model=rf"Argonia\TeelFen\ARGTeel{k}.nif", sig="DOOR" if k in DOOR else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    f.write_text(json.dumps(B, indent=1)+"\n")
    if want:
        return
    room.write()
    L = models.far()
    nif.write([dict(path=OUT/"Data"/"LOD"/"meshes"/"Argonia"/"TeelFen"/f"ARGTeel{k}_lod_0.nif", name=f"ARGTeel{k}_lod_0", far=True, parts=m.merged()) for k, m in L.items()], r"Argonia\RootAndSap", LOOKS)
    (OUT/"lod").mkdir(exist_ok=True)
    (OUT/"lod"/"lod.json").write_text(json.dumps([dict(model=B["ARGTeel"+k]["model"], lod=rf"Argonia\TeelFen\ARGTeel{k}_lod_0.nif", triangles=m.count) for k, m in L.items()], indent=1)+"\n")
    print(len(L), "far models,", sum(m.count for m in L.values()), "triangles")
    t = OUT/"Data"/"textures"/"Argonia"/"RootAndSap"
    old = [k for k in SHEETS if not (t/f"{k}.dds").exists() or (t/f"{k}.dds").stat().st_mtime < (models.MAPS/f"{k}.png").stat().st_mtime]
    if old:
        print(dds.pack(models.MAPS, t, old, {k: SHEETS[k] for k in old}, 1))


if __name__ == "__main__":
    main(sys.argv[1:])
