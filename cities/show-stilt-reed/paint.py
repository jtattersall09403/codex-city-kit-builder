"""python cities/show-stilt-reed/paint.py [name ...]     Every sheet of the kit into draft/maps; one already there is left unless it is named."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"kits"/"argonian-stilt-reed"))
from stock import PAINT  # noqa: E402
import leviathan  # noqa: E402,F401  (adds SrSkull and SrLit)
import finery  # noqa: E402,F401  (adds SrFine, SrNet and SrOak)
import carved  # noqa: E402  (adds SrCarved and SrBust)
import handworn  # noqa: E402,F401  (adds SrHearth, SrRust, SrNet and SrFlake)
import mire, slough, pelt  # noqa: E401,E402,F401  (add SrMire, SrSlough and SrPelt)
import trove  # noqa: E402,F401  (registers the hide lantern, limestone, ticking and gilding)
from sheets import field  # noqa: E402

LIT = "SrAmber", "SrGlass", "SrDay", "SrLit", "SrEmber", "SrAshes", "SrCoals"          # sheets that give light
OUT = HERE/"draft"/"maps"


def one(k, reuse=False):
    f, m = PAINT[k]
    if k in (carved.SHEET, carved.HEAD):          # baked from its solids, with the pieces it covers
        carved.bake(sheet=k, reuse=reuse)
        return k
    r = f()
    r = (r,) if not isinstance(r, tuple) else r
    n = r[0].shape[0]
    c, h, s, *rest = r
    metres = m or next((x for x in rest if isinstance(x, (int, float))), 4.)
    more = [x for x in rest if hasattr(x, "shape")]
    field.save(OUT, k, c, h, s, metres, alpha=more[0] if more and k not in LIT else None, glow=more[-1] if k in LIT and more else None)
    (OUT/f"{k}.png").write_bytes((OUT/f"{k}_d.png").read_bytes())
    return f"{k} {n} {metres} {[getattr(x, 'shape', x) for x in rest]}"


def main(want):
    OUT.mkdir(parents=True, exist_ok=True)
    def complete(k):
        suffixes = [".png", "_d.png", "_n.png"]
        if k in LIT:
            suffixes.append("_g.png")
        if k in (carved.SHEET, carved.HEAD):
            suffixes.append(".npz")
        return all((OUT/f"{k}{suffix}").is_file() for suffix in suffixes)
    todo = [k for k in PAINT if k in want or not want and not complete(k)]
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(one, todo, [not want]*len(todo)):
            print("painted", r)


if __name__ == "__main__":
    main(sys.argv[1:])
