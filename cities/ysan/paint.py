"""python cities/ysan/paint.py [name ...]     Every sheet Ysan shows, into draft/maps; a sheet already there is left. TSONAC: a checkout of build/tsonac-interior, for the previews of the sheets that are already in the game."""
import os
import sys
from pathlib import Path

import sheet
from stock import HERE
from sheets import fibre, field

OUT = HERE/"draft"/"maps"
OWN = dict(YsaStone=sheet.limestone, YsaSea=sheet.sea, YsaScale=sheet.scales,
           YsaFibre=lambda: fibre.fibre(fibre.Fibre(straw=(168, 146, 104), cane=(140, 116, 78), rope=(156, 134, 98), age=.5, wet=.15, seed=16)))


def main(want):
    OUT.mkdir(parents=True, exist_ok=True)
    for k, f in OWN.items():
        if k in want or not want and not (OUT/f"{k}_d.png").exists():
            r = f()
            field.save(OUT, k, *r[:3], 2. if k == "YsaFibre" else 4.)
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
