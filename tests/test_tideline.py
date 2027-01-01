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
    assert m.count < 4400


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


def test_the_painted_growth_is_a_film_that_ends_in_nothing():
    crust = craft.Stock("TlTide", dict(band0=(.75, 1.), band1=(.5, .75), band2=(.25, .5), float=(0., .25)), 2., "soil")
    m = mesh.Mesh()
    tideline.pile(m, (1, 2, 0), .18, .45, leaf=LEAF, crust=crust, seed=4)
    p = points(m, "TlTide")-[1, 2, 0]
    r = np.hypot(p[:, 0], p[:, 1])
    film = p[:, 2] > .012
    assert r[film].min() > .18 and r[film].max() < .18+.016          # on the wood, and never in it
    assert p[:, 2].max() > .45          # above where anything is painted
    for f, n in faces(m, "TlTide"):
        assert ((f*n).sum(1) > 0).all()
    assert m.count < 1900
    w = mesh.Mesh()
    tideline.wall(w, (0, 0, 0), (1, 0), (0, -1), 2., .30, leaf=LEAF, crust=crust)
    q = points(w, "TlTide")
    assert q[:, 1].max() <= 0 and w.count < 1900


def test_the_sheet_goes_to_nothing_upward():
    from sheets import tide
    c, h, k, metres, a = tide.tide(512)
    assert c.shape == (512, 512, 3) and np.isfinite(c).all() and np.isfinite(h).all()
    for lo, hi in list(tide.ROWS.values())[:3]:
        b = a[round((1-hi)*512)+2:round((1-lo)*512)-2]
        assert b[-20:].mean() > .75 > .12 > b[:6].mean()
    f = a[384:]
    assert f[:8].mean() > .4 and f[-20:].mean() < .1
