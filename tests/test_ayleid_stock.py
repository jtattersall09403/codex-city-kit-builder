"""The same physical stock must survive different wear, colour and receiving widths."""
import sys
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture(scope="module")
def kit():
    # The show runs with its own stock, bays and works modules.
    location = Path(__file__).resolve().parents[1] / "kits" / "ayleid-white"
    paths = sys.path[:]
    names = ("stock", "bays", "works_ay", "reach_ay", "spring_ay","sets","halls")
    old = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    try:
        sys.path.insert(0, str(location))
        import stock
        import works_ay
        yield stock, works_ay
    finally:
        sys.path[:] = paths
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(old)


@pytest.mark.parametrize("span,gap", [(7.32, 3.), (3.66, 1.96), (9., 4.5)])
def test_foreign_sill(kit, span, gap):
    stock, _ = kit
    part = stock.shoulder(span, gap)
    p = part.merged()[stock.WHITE][0]
    assert np.isclose(p[..., 2].max(), 0.)
    assert np.isclose(abs(p[..., 0]).max(), span/2)
    # No face or solid bridges the opening.
    assert np.all(np.abs(p[..., 0].mean(1)) >= gap/2 - 1e-6)
    for x, _, _, w, *_ in part.boxes:
        assert np.isclose(abs(x) - w/2, gap/2)


def test_palette_does_not_repaint_neighbours(kit):
    stock, works = kit
    part = works.column(6., .31, broken=3.4)
    before = part.merged()[stock.WHITE]
    tint = [.66, .92, .84]
    second = stock.finish(lambda: part, colours={stock.WHITE: tint})
    after = second.merged()[stock.WHITE]
    np.testing.assert_allclose(after[2], np.clip(before[2]*tint, 0., 1.), atol=1e-6)
    np.testing.assert_array_equal(part.merged()[stock.WHITE][2], before[2])
    np.testing.assert_allclose(after[0], before[0])
    np.testing.assert_allclose(after[1], before[1])
    np.testing.assert_allclose(part.boxes, second.boxes)
    with pytest.raises(ValueError):
        stock.finish(lambda: part, colours={stock.WHITE: [-1, 0, 1]})


def test_spent_keystones_share_the_socket(kit):
    _, works = kit
    live = works.keystone(True, oval=True)
    for chip in range(3):
        spent = works.keystone(False, oval=True, chip=chip)
        np.testing.assert_allclose(spent.bounds(), live.bounds())
        np.testing.assert_allclose(spent.boxes, live.boxes)
        assert works.WELK not in spent.parts
        assert works.WELK in live.parts


def test_seat_runner_stays_in_broken_wedge(kit):
    _, works = kit
    for seed in range(3):
        runner = works.cascade(seed, rows=8, r0=9.1)
        points = np.concatenate([r[0].reshape(-1,3) for r in runner.merged().values()])
        assert np.max(np.abs(np.arctan2(points[:,1],points[:,0]))) < np.pi/24
        assert np.ptp(points, axis=0).max() < 7.
        assert not runner.boxes and not runner.hulls


def test_light_crowd_limits_spill(kit):
    from types import SimpleNamespace
    import reach_ay
    _, works = kit
    lamps = [dict(at=(3.*np.cos(a),3.*np.sin(a),2.), radius=6.5)
             for a in np.arange(7)*np.pi*2/7]
    hall = SimpleNamespace(lights=lamps, fires=[], refs=[("post",0.,0.,0.,0.)],
                           PIECES={"post":works.column(4.5,.35)})
    assert reach_ay.crowd(lamps)
    assert list(reach_ay.reaching(hall))
    reach_ay.fit(hall)
    assert not reach_ay.crowd(lamps)
    assert not list(reach_ay.reaching(hall))
    assert all(1. <= q["radius"] <= 6.5 for q in lamps)


def test_offering_apron_and_crystal_socket(kit):
    stock, _ = kit
    import spring_ay
    for rise, width in ((1.,6.),(.6,4.5)):
        apron = spring_ay.apron(width=width, rise=rise)
        np.testing.assert_allclose(apron.bounds()[1], (width/2,1.9,rise))
    for height,point in ((1.02,1.25),(.82,.9)):
        flower = spring_ay.flower(height=height,point=point)
        tip = flower.merged()[stock.WELK][0].reshape(-1,3)[:,2].max()
        assert tip == pytest.approx(height+.21+point)
        assert flower.bounds()[0][2] == pytest.approx(0.)


def test_loose_goods_fit_their_stated_bearing(kit):
    import json
    root = Path(__file__).resolve().parents[1]
    held = json.loads((root/"kits/core/furnish/held.json").read_text())["things"]
    import sets
    for name, group in sets.SETS.items():
        for key, items, _, _ in group:
            if not items:
                continue
            top = sets.PIECES[key][4]
            for item in items:
                x, y, z = held[item]["size"]
                assert all(a <= b for a,b in zip(sorted((x,y)),sorted(top[:2]))), (name,key,item)
                if key == "press":
                    assert z <= .385, (name,item)
