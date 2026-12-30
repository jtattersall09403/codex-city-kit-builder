"""python cities/show-xanmeer/bench.py OUT name:args ...     Kit pieces in a row, in daylight, at 1 to a person's height. For work only."""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'kits/xanmeer-stone'), str(ROOT/'kits/drowned-xanmeer')]
import xanlook as look                                             # noqa: E402
from lite.show import Stage                             # noqa: E402


def main(out, eye, aim, lens, *P, size=(1300, 760)):
    """P: (mesh, at, yaw)."""
    S = Stage(look.SKINS, look.CUT, ROOT/'work/xanmeer/maps', sun=(42, 215)); S.skins['ground'] = (1, (.16, .17, .10), 10, .1)
    from lite.mesh import Mesh
    g = Mesh(); g.quad('ground', (-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)); S.piece('g', g.merged()); S.place('g')
    for i, (m, at, yaw) in enumerate(P): S.piece(f'p{i}', m.merged()); S.place(f'p{i}', at, yaw)
    S.shoot(out, eye, aim, lens, size, 16)
