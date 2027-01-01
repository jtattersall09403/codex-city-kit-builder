"""Farm kit checks, independent of game data."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kits/velothi-stone"))
import vs_hide as hide
from lite import collide


def clear_leaf(m, y):
    # Sweep the door's full collision box (including its thickness) to the reveal.
    for faces in collide.surface(m.boxes, m.hulls):
        verts = faces.reshape(-1, 3)
        if verts[:, 2].max() <= 0 or verts[:, 2].min() >= 2.7:
            continue
        footprint = hide.sh.MultiPoint(verts[:, :2]).convex_hull
        assert footprint.disjoint(hide.box(-.69, y-.05, .69, y+.05))


@pytest.mark.parametrize("radius,height,wall", [(4.6, 4.3, 1.1), (3.95, 3.9, 1.1), (5., 5., 1.2)])
@pytest.mark.parametrize("inside", [True, False])
def test_sewn_porch(radius, height, wall, inside):
    if inside:
        m = hide.hide_room(radius, height, wall)
        y = -radius-1.
        assert m.count < 10000
    else:
        radius += .25
        m = hide.hide_dome(radius, height+.2, wall)
        y = -radius-1.1
        assert m.count < 8000
    clear_leaf(m, y+(-.16 if inside else .16))
    parts = m.merged()
    assert len(parts) <= 9
    assert np.ptp(parts[hide.FIBRE][0][..., 2]) > height*.6
    # Every exposed boundary on the sewn surface belongs to the stone
    # footing, porch front, porch cheeks or chimney. No unmatched roof edges.
    surface, uv, _, normals = parts[hide.HIDE]
    assert np.isfinite(uv).all()
    assert (normals[..., 2].mean() < 0) == inside
    edges = Counter(tuple(sorted((tuple(a), tuple(b)))) for tri in surface.round(6)
                    for a, b in zip(tri, np.roll(tri, 1, axis=0)))
    for (a, b), count in edges.items():
        if max(a[2], b[2]) > wall and min(a[1], b[1]) > y+.001 and abs(a[0])+abs(b[0]) > .73:
            assert count == 2
    if inside:
        floor = parts[hide.FLOOR][0]
        drawn = hide.sh.union_all([hide.Polygon(t[:, :2]) for t in floor])
        assert drawn.contains(hide.box(-.55, y+.001, .55, 0))
        support = hide.sh.union_all([hide.sh.MultiPoint(p[:, :2]).convex_hull
                                     for p in m.hulls if p[:, 2].max() == 0])
        assert drawn.symmetric_difference(support).area < .03


def test_barn_leaf_clear():
    m = hide.barn(8, 8, 4.2, 1.5)
    clear_leaf(m, -4+.16)
    assert m.count < 8000


def test_broken_barn_opens_to_loft():
    # The middle of the south pitch is clear through two courses.
    opening = hide.box(-.24, -3.50, .24, -2.23)
    intact = hide.barn(8, 8, 4.2, 1.5)
    broken = hide.barn(8, 8, 4.2, 1.5, holes=1, seed=21)

    def coverage(model):
        tris = model.merged()[hide.FLOOR][0]
        return hide.sh.union_all([hide.Polygon(t[:, :2]) for t in tris if t[:, 2].max() > 4.21])

    assert coverage(intact).contains(opening)
    assert coverage(broken).disjoint(opening)
    for hull in broken.hulls:
        assert hide.sh.MultiPoint(hull[:, :2]).convex_hull.disjoint(opening)
    floor, _, _, normals = broken.merged()[hide.FLOOR]
    assert ((normals[:, 0, 2] < -.8) & (floor[:, :, 2].min(1) > 4.3)).any()
    assert broken.count < 8000
