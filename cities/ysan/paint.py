"""python cities/ysan/paint.py [name ...]     Every sheet Ysan shows, into draft/maps; a sheet already there is left. TSONAC: a checkout of build/tsonac-interior, for the previews of the sheets that are already in the game."""
import os
import sys
from pathlib import Path

import bands
import sheet
from stock import HERE
from sheets import cloth, fibre, field

OUT = HERE/"draft"/"maps"
OWN = dict(YsaStone=sheet.limestone, YsaSea=sheet.sea, YsaScale=sheet.scales, YsaBand=bands.bands,
           YsaFibre=lambda: fibre.fibre(fibre.Fibre(straw=(168, 146, 104), cane=(140, 116, 78), rope=(156, 134, 98), age=.5, wet=.15, seed=16)))


CLOTHS = cloth.Cloth(cells=dict(rust=((158, 78, 42), (104, 50, 34), 'fringe:band'), ochre=((178, 128, 66), (118, 72, 42), 'dagged:plain'), bleached=((184, 164, 124), (128, 84, 56), 'scallop:step'), madder=((126, 58, 44), (176, 136, 84), 'dagged:stripe')), fade=.45, dirt=.55, folds=.5, seed=21)
OWN["YsaCloth"] = lambda: cloth.cloth(CLOTHS)


def main(want):
    OUT.mkdir(parents=True, exist_ok=True)
    for k, f in OWN.items():
        if k in want or not want and not (OUT/f"{k}_d.png").exists():
            r = f()
            field.save(OUT, k, *r[:3], 2. if k == "YsaFibre" else 4., alpha=r[4] if len(r) > 4 else None)
            (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
            print("painted", k)
    t = Path(os.environ.get("TSONAC", ""))
    if os.environ.get("TSONAC") and not (OUT/"TsoIn_slab.png").exists():
        import subprocess
        tmp = OUT/"tso"
        subprocess.run([sys.executable, str(t/"cities/tsonac/interior/paint.py"), str(tmp), "slab", "rubble", "paving", "timber", "trim"], check=True)
        for f in tmp.glob("*.png"):
            n = f.stem
            base = n.split("_")[0]
            (OUT/f"{'TsoIn_' if base in ('slab', 'rubble', 'paving', 'timber') else ''}{n.removesuffix('_d')}.png").write_bytes(f.read_bytes())


if __name__ == "__main__":
    main(sys.argv[1:])
