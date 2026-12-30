"""Small mesh and placement checks independent of any game data."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kits/velothi-stone"))
import vs_hall as hall
import vs_made as made
import vs_set as finish
import vs_stock as stock
import vs_tower as tower


def test_scaled_bridge_carries_its_collision():
    m = made.planks(4., rise=1.)
    n = finish.part(made.planks, 4., rise=1., scale=.8, colours={stock.PLANK: (.9, .8, .7)})
    np.testing.assert_allclose(n.bounds(), np.array(m.bounds())*.8)
    np.testing.assert_allclose(n.hulls, np.array(m.hulls)*.8, atol=.00051)
    np.testing.assert_allclose(n.merged()[stock.PLANK][2], m.merged()[stock.PLANK][2]*(.9,.8,.7))
    with pytest.raises(ValueError):
        finish.part(made.tablet, scale=0)


def test_tower_finish_preserves_snaps():
    original = tower.stack("A", 8., ["AAAD","SSSS"])
    parts, refs = finish.finish("Damp", original, {stock.WALL:(.7,.8,1.)})
    assert refs == [("Damp"+k, *pose) for k, *pose in original[1]]
    assert all(k in parts for k, *_ in refs)


@pytest.mark.parametrize("width", list(hall.SECTION))
def test_vault_has_continuous_stone_uv(width):
    m = hall.bay(width)
    p, uv, *_ = m.merged()[stock.WALL]
    roof = p[:,:,2].min(1) > hall.SPRING + .02
    assert roof.any()
    dist = lambda t: np.linalg.norm(t-np.roll(t,1,axis=1),axis=-1)
    np.testing.assert_allclose(dist(p[roof]), 4*dist(uv[roof]), atol=1e-6)


@pytest.mark.parametrize("drop", [4.7, 6.8, 10.3])
def test_silk_clears_taper(drop):
    m = made.banner(1.38, drop, torn=True)
    cloth = m.merged()[stock.CLOTH][0]
    assert (-cloth[..., 1]+.05*cloth[..., 2]).min() > .1
    assert cloth[..., 2].min() < -.9*drop
    assert m.bounds()[1][1] >= .35


def test_drift_grit_stays_at_the_floor():
    outline = [(-1.,-1.), (1.,-1.), (1.,1.), (-1.,1.)]
    depth = lambda x, y: .05*x
    bare = hall.drift(outline, depth, solid=False)
    wind = hall.drift(outline, depth, solid=False, grit=200)
    grains = wind.merged()[stock.ASH][0][bare.count:]
    assert len(grains) > 0
    assert grains[..., 2].min() >= -.015
    assert grains[..., 2].max() <= 0
    assert not wind.hulls
