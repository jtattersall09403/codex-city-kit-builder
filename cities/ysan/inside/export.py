"""NIFLY=folder python cities/ysan/inside/export.py     The insides' models as game files, their bases, the one sheet of their own, and the pieces that stand outdoors. Under a minute."""
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import figures  # noqa: E402
import hall  # noqa: E402
import head  # noqa: E402
import headroom  # noqa: E402
import plan  # noqa: E402
import sheet_deep  # noqa: E402
from stock import LOOKS  # noqa: E402
from lite import dds, nif  # noqa: E402

D = HERE.parent/"draft"


def pieces():
    P = {k: f()[0] for k, f in hall.ROOMS.items()}
    P.update(figures.pieces(), HeadBoards=headroom.boards())
    if hasattr(head, "climb"):
        P["HeadSteps"] = headroom.steps()
    return P


def main():
    P = pieces()
    sheet_deep.main()
    n = nif.write([dict(path=D/"Data"/"meshes"/"Argonia"/"Tsonac"/f"ARGYsa{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls) for k, m in P.items()], r"Argonia\Tsonac", LOOKS)
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B["ARGYsa"+k] = dict(model=rf"Argonia\Tsonac\ARGYsa{k}.nif", sig="DOOR" if k == "HallLid" else "STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    (D/"rooms"/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    x, y, a, z = plan.HEAD
    rows = [dict(id="ysan/"+hashlib.sha1(f"inside {k}".encode()).hexdigest()[:16], mesh="ARGYsa"+k, type="STAT", slot=None, position=plan.world(x, y, z), yaw=round(-a, 5), scale=1, section="Ysan") for k in P if k.startswith("Head")]
    (D/"rooms"/"outdoors.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    t = D/"Data"/"textures"/"Argonia"/"Tsonac"
    if not (t/"YsaDeep.dds").exists() or (t/"YsaDeep.dds").stat().st_mtime < (sheet_deep.OUT/"YsaDeep_d.png").stat().st_mtime:
        print(dds.pack(sheet_deep.OUT, t, ["YsaDeep"], {"YsaDeep": 2048}, 1))
    print(len(n), "models,", sum(v["triangles"] for v in n.values()), "triangles")


if __name__ == "__main__":
    main()
