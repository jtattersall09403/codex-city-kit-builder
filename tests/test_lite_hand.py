"""lite/hand.py on arrangements no kit uses."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import craft, hand, winding  # noqa: E402
from lite.mesh import Mesh  # noqa: E402
from sheets import fibre, wood  # noqa: E402

W, S, B = craft.Stock('W', wood.rows(), 2.), fibre.stock('S'), craft.Stock('B', dict(all=(0., 1.)), 2., 'bone')
points = lambda m: np.concatenate([np.asarray(r[0]).reshape(-1, 3) for v in m.parts.values() for r in v])


def test_a_root_hangs_out_of_its_wall():
    m = Mesh()
    hand.root_mass(m, (3., -2., 4.), (0, -1., 0), W, 'beam0', 1., 7)
    P = points(m)
    assert 1200 < m.count < 3000 and P[:, 1].min() < -2.2 and P[:, 1].max() < -1.75 and P[:, 2].min() < 3.4


def test_round_things_face_out():
    m = Mesh()
    hand.log(m, [(0, 0, 0), (.1, 0, 1.), (0, .1, 2.), (.2, 0, 3.)], .12, W, 'beam0', 4)
    hand.lashing(m, (0, 0, 1.5), (0, 0, 1.), .14, S, cross=(1., 0, 0))
    hand.canoe(m, (5., 0, 0), .4, 4.4, W)
    assert not winding.inward(m)


def test_an_arch_stands_on_its_line_and_a_spine_gives_its_cups():
    m, t = Mesh(), np.linspace(0, np.pi, 20)
    hand.arch_ring(m, np.column_stack([1.5*np.cos(t), 0*t, 1.5*np.sin(t)]), (0, -1., 0), 'Stone', .4, .3)
    P = points(m)
    assert np.hypot(P[:, 0], P[:, 2]).min() > 1.1 and abs(P[:, 1]).max() < .23
    a, b = hand.vertebra(Mesh(), (0, 0, 3.), (1., 0, 0), (0, 1., 0), B)
    assert a[1] < -.5 and b[1] > .5 and abs(a[2]-b[2]) < 1e-6
