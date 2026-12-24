"""python cities/ysan/build.py     Every model of Ysan as a game file, its bases and its one sheet of its own; seconds.

NIFLY names nifly's folder. Tsonac's sheets it uses are already among the game's own copies: draft/Data holds only YsaFibre and YsaStone.
"""
import json
import math

import works
import stacks
from stock import HERE, LOOKS
from lite import dds, nif
from sheet import limestone
from sheets import fibre, field


def sheet():
    m = HERE/"draft"/"maps"
    if not (m/"YsaFibre_d.png").exists():
        m.mkdir(parents=True, exist_ok=True)
        c, h, s, _ = fibre.fibre(fibre.Fibre(straw=(168, 146, 104), cane=(140, 116, 78), rope=(156, 134, 98), age=.5, wet=.15, seed=16))[:4]
        field.save(m, "YsaFibre", c, h, s, 2.)
    if not (m/"YsaStone_d.png").exists():
        field.save(m, "YsaStone", *limestone())
    if not (HERE/"draft"/"Data"/"textures"/"Argonia"/"Tsonac"/"YsaStone.dds").exists():
        print(dds.pack(m, HERE/"draft"/"Data"/"textures"/"Argonia"/"Tsonac", ["YsaFibre", "YsaStone"], {"YsaFibre": 1024, "YsaStone": 1024}, 1))


def main():
    P = {**stacks.pieces(), **works.pieces()}
    d = HERE/"draft"
    looks = {**LOOKS, "glow": dict(gloss=30, spec=.3, glow=1.1)}
    print(nif.write([dict(path=d/"Data"/"meshes"/"Argonia"/"Tsonac"/f"ARGYsa{k}.nif", parts=m.merged(), boxes=m.boxes, hulls=m.hulls) for k, m in P.items()], r"Argonia\Tsonac", looks))
    B = {}
    for k, m in P.items():
        lo, hi = m.bounds()
        B["ARGYsa"+k] = dict(model=rf"Argonia\Tsonac\ARGYsa{k}.nif", sig="STAT", obnd=[*(math.floor(v*70) for v in lo), *(math.ceil(v*70) for v in hi)])
    (d/"bases.json").write_text(json.dumps(B, indent=1)+"\n")
    sheet()


if __name__ == "__main__":
    main()
