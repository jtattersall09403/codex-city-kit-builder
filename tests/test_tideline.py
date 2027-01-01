import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kits"/"core"))
from lite import craft, mesh, tideline  # noqa: E402

SKIN = craft.Stock("TlStone", dict(all=(0., 1.)), 4., "stone")
LEAF = craft.Stock("TlReed", dict(bark=(.2, .3)), 2., "fibre")


def points(m, mat):
    return np.concatenate([np.asarray(P, float).reshape(-1, 3) for P, *_ in m.parts[mat]])


def faces(m, mat):
    for P, _, _, N in m.parts[mat]:
        P, N = np.asarray(P, float).reshape(-1, 3, 3), np.asarray(N, float).reshape(-1, 3, 3)
        yield np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]), N.mean(1)


def test_growth_lies_on_the_pile_as_a_skin():
    m = mesh.Mesh()
    tideline.pile(m, (3, -2, 0), .16, .45, SKIN, LEAF, seed=2)
    p = points(m, "TlStone")-[3, -2, 0]
    up = p[p[:, 2] > .05]
    assert np.hypot(up[:, 0], up[:, 1]).max() < .16+.06          # 3 cm of moss and a shell on it
    assert np.hypot(up[:, 0], up[:, 1]).min() > .16-.02
    assert p[:, 2].max() < .45*1.35
    assert m.count < 3600


def test_it_follows_a_pile_that_is_thicker_on_one_side():
    m = mesh.Mesh()
    tideline.pile(m, (0, 0, 0), lambda a, z: .20+.08*math.cos(a), .40, SKIN, LEAF, shells=0, moss=0, weed=0, drift=0)
    p = points(m, "TlStone")
    p = p[p[:, 2] > .02]
    assert p[:, 0].max() > .28 and p[:, 0].min() > -.20


@pytest.mark.parametrize("out", [(0, -1), (0, 1)])
def test_a_wall_faces_the_way_it_is_told(out):
    m = mesh.Mesh()
    tideline.wall(m, (0, 0, 0), (1, 0), out, 2., .3, SKIN, LEAF, weed=0, drift=0, moss=0)
    p = points(m, "TlStone")
    assert (p[:, 1]*out[1]).min() > -.02 and p[:, 0].min() > -.05 and p[:, 0].max() < 2.05


def test_triangles_wind_with_their_normals():
    m = mesh.Mesh()
    tideline.pile(m, (0, 0, 0), .2, .4, SKIN, LEAF, seed=5)
    tideline.wall(m, (1, 0, 0), (0, 1), (1, 0), 1.5, .3, SKIN, LEAF, seed=5)
    for c, n in faces(m, "TlStone"):
        assert ((c*n).sum(1) > -1e-9).mean() > .97
