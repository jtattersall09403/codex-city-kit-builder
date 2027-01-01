"""The kit imperial-above: what its walls must do on any arrangement, not only the show's."""
import sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/imperial-above'), str(ROOT/'kits/imperial-workings'), str(ROOT/'kits/core')]
stone = pytest.importorskip('stone'); villa = pytest.importorskip('villa')
import tower                                                                           # noqa: E402
from lite.mesh import Mesh                                                             # noqa: E402


@pytest.mark.parametrize('r, n', [(3.75, 84), (7., 120), (5.1, 96)])
def test_a_wall_all_of_brick_gets_its_bricks(r, n):
    """A mesh with no stone in it was passed over, and its bricks stayed painted."""
    m = Mesh(); tower.ringwall(m, r, 1., 3.4, 'iwbrick', True, n=n); before = m.count; stone.faced_round(m, r, -1, 6, tol=.03, brick=True)
    assert m.count > before+2*np.pi*r*2.4*60 and 'iwdress' in m.parts


@pytest.mark.parametrize('high, r', [(2.4, .165), (3.8, .24), (6.2, .3)])
def test_a_columns_head_bears_its_cap(high, r):
    m = villa.column(high, r, 3); Z = np.unique(np.round(np.concatenate([np.asarray(p[0], float).reshape(-1, 3)[:, 2] for v in m.parts.values() for p in v]), 3)); cap = high-.15
    assert Z[Z < cap-1e-3].max() > cap-.14 and ((Z > cap-.03) & (Z < cap+.05)).any()
