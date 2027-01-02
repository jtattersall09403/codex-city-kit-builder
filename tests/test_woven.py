"""The woven-reed kit on arrangements no scene uses: the outside and the room agree, the library's new calls face the way they are told, and no two rooms of a people come out alike."""
import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def kit():
    added = [str(ROOT/'kits/core'), str(ROOT/'kits/woven-reed'), str(ROOT/'kits/floating')]
    sys.path[:0] = added
    import folk, sets, woven
    from lite import craft, wares
    from sheets import cloth, fibre, glass, goods, hide, metal, wood  # noqa: F401
    P = folk.three_waters(fibre=fibre.stock('F'), wood=craft.Stock('W', wood.rows(), 2.), skin=hide.stock('S'), lit='L', earth='E', turf='T', metal=craft.Stock('M', metal.rows(0), 1., 'iron'), pane='P', glass=craft.Stock('P', dict(pane=(0, 1)), 1., 'glass'),
                          cloth=None, goods=wares.shelf(goods.Goods(), 'G'), roots='R')
    yield SimpleNamespace(P=P, W=woven, sets=sets)
    for a in added:
        sys.path.remove(a)


@pytest.mark.parametrize('kind,r,h', [('dome', 1.9, 3.0), ('cone', 3.4, 7.), ('basket', 2.4, 4.2), ('hump', 2.6, 3.1), ('lantern', 3., 4.)])
def test_a_round_room_fits_in_its_house_and_its_door_is_clear(kit, kind, r, h):
    out = kit.W.round_(kit.P, r, h, kind, doors=(.7,))
    m, ends = kit.W.round_inside(kit.P, r, h, kind, doors=(.7,))
    lo, hi = out.bounds()
    a, b = m.bounds()
    assert (a[:2] > lo[:2]-.05).all() and (b < hi+.05).all()
    (x, y, _), looks = ends[0]
    assert abs(math.atan2(y, x)-.7) < 1e-6 and looks == .7
    head = kit.W.Turn(r-.24, h-.24, kind).radius(min(2.12+.16, (h-.24)*.93))
    assert math.hypot(x, y) <= head                                                    # a head is clear of the leaning wall where the leaf stands


def test_a_run_takes_widths_and_heights_along_a_bent_path(kit):
    line = [(0, 0), (3, 1), (6, 3.5), (8, 7)]
    m = kit.W.run(kit.P, line, (3., 4., 5., 6.), (2.6, 3., 3.6, 4.4), ends=('open', 'open'))
    lo, hi = m.bounds()
    assert 4.3 < hi[2] < 5.4 and m.count < 15000 and np.isfinite(m.bounds()).all()


@pytest.mark.parametrize('side', [1, -1])
def test_a_skin_looks_the_way_it_is_told(kit, side):
    from lite import cover
    from lite.mesh import Mesh
    m = Mesh()
    ball = lambda u, t: np.array([math.cos(u*6.28)*math.cos(t*1.5), math.sin(u*6.28)*math.cos(t*1.5), math.sin(t*1.5)])
    cover.skin(m, ball, kit.P.skin, 'hide', lambda u, t: side*ball(u, t), wide=.3, high=.3)
    T = np.concatenate([q[0] for r in m.parts.values() for q in r])
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
    assert (side*(n*T.mean(1)).sum(1) > 0).mean() > .98


def test_no_two_rooms_of_a_people_are_alike_and_a_name_gives_one_room(kit):
    for people, p in kit.sets.sets().items():
        for kind in p['rooms']:
            assert kit.sets.room(people, kind, 'x') == kit.sets.room(people, kind, 'x')
    homes = {json.dumps(kit.sets.room('three-waters', 'home', i)['groups']) for i in range(100)}
    assert len(homes) == 100
