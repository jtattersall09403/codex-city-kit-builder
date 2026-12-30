"""How dressed a street looks: the measure itself, and every street and yard that says it meets Skyrim's own."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
pytest.importorskip('embreex')
from shapely import box  # noqa: E402

from lite import dressed  # noqa: E402


def quad(a, b, c, d): return np.array([(a, b, c), (a, c, d)], float)


def street(green):
    """A lane 20 m by 4 between two walls, its paving, and creepers on both walls up to 3 m over `green` of their length."""
    T, on = [quad((-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0))], [False]
    for y, a, b in ((0, 20, 0), (4, 0, 20)): T.append(quad((a, y, 0), (b, y, 0), (b, y, 5), (a, y, 5))); on.append(False)          # each looks into the lane
    if green:
        for y in (.05, 3.95): T.append(quad((0, y, 0), (20*green, y, 0), (20*green, y, 3), (0, y, 3))); on.append(True)
    return np.concatenate(T), np.repeat(on, 2)


def test_bare_is_blank_and_green_is_not():
    o = box(0, 0, 20, 4); T, D = street(0); r = dressed.measure(T, D, o, 'street'); assert r['dressed'] == 0 and r['blank'] == 1 and not r['good'] and r['stands'] == 20
    T, D = street(1); r = dressed.measure(T, D, o, 'street'); assert r['dressed'] > .3 and r['blank'] < .1 and r['good']


def test_a_thing_past_the_reach_counts_for_nothing():
    T, D = street(0); far = quad((-15, -9, 0), (-15, 9, 0), (-15, 9, 9), (-15, -9, 9)); T, D = np.concatenate((T, far)), np.r_[D, True, True]
    q, *_ = dressed.looks(dressed.scene(T), D, np.array([[1., 2, 0]])); assert np.nanmax(q) == 0


def test_nobody_stands_inside_a_solid_block():
    from lite import dressed as d
    T, D = street(0); v = np.array([(x, y, z) for x in (4, 12) for y in (1, 3) for z in (0, 3)], float)
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]; T = np.concatenate([T, *[quad(*v[list(f)]) for f in F]]); D = np.r_[D, np.zeros(12, bool)]
    P = np.array([[8., 2, 0], [16., 2, 0]]); assert d.outdoors(d.scene(T), T, D, P).tolist() == [False, True]


def test_a_long_street_is_cut_in_lengths():
    assert [round(q.bounds[2]-q.bounds[0]) for q in dressed.lengths(box(0, 0, 60, 4))] == [30, 30] and len(dressed.lengths(box(0, 0, 4, 30))) == 1


@pytest.mark.parametrize('path', sorted(ROOT.glob('cities/*/draft/dressed.json')), ids=lambda p: p.parts[-3])
def test_every_street_that_was_measured_meets_the_bar(path):
    rows = json.loads(path.read_text())['rows']; bad = {k: (v['dressed'], v['blank']) for k, v in rows.items() if v['dressed'] < dressed.BAR[v['kind']][0] or v['blank'] > dressed.BAR[v['kind']][1]}
    assert rows and not bad, bad
