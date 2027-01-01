"""The sheets of grown root, by the names this family's kits wear. The painters are the library's: kits/core/sheets/root.py.

    python kits/root-and-sap/sheets.py OUT [name ...]
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1]/"core")]
from sheets import field, root  # noqa: E402

MADE = dict(RooBark=lambda: root.sinew(seed=9, bark=((40, 34, 28), (98, 84, 67), (142, 126, 103)), moss=.42, cleft=1., n1=9), RooStrand=root.sinew, RooSkin=root.skin, RooMud=root.mud, RooAmber=root.amber, RooSap=lambda: root.sap(deep_=(70, 32, 4), clear=(186, 126, 20)), RooHeart=root.heart, RooHide=lambda: root.hide(2048, seams=False, stain=.8), RooWick=root.wicker)


def paint(out, want=()):
    """Every sheet that is not there yet, or those asked for. The viewer's copy has the plain name."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for k, f in MADE.items():
        if k in want or not want and not (out/f"{k}_d.png").exists():
            C, h, s, m, *more = f()
            field.save(out, k, C, h, s, m, *more)
            (out/f"{k}.png").write_bytes((out/f"{k}_d.png").read_bytes())
            print("painted", k)


if __name__ == "__main__":
    paint(sys.argv[1], sys.argv[2:])
