"""kits/core/lite/sculpt.py, place: a baked piece laid in a model."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kits"/"core"))
from lite import mesh, sculpt  # noqa: E402


@pytest.fixture
def slab(tmp_path):
    """A plate 2 wide, .2 deep and 2 high, that looks to -y, in 8 by 8 squares."""
    from PIL import Image
    g = np.linspace(-1, 1, 9)
    T = []
    for y, w in ((-.1, 1), (.1, -1)):
        for a, b in zip(g, g[1:]):
            for c, d in zip(g, g[1:]):
                q = [(a, y, c+1), (b, y, c+1), (b, y, d+1), (a, y, d+1)][::w]
                T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    P = np.array(T)
    n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    N = np.repeat((n/np.linalg.norm(n, axis=1)[:, None])[:, None], 3, 1)
    np.savez(tmp_path/"s.npz", p_P=P, p_N=N, p_U=(P[..., [0, 2]]+(1, 0))/2)
    Image.new("RGB", (64, 64), (120, 100, 80)).save(tmp_path/"s_d.jpg")
    return tmp_path


def laid(folder, **k):
    m = mesh.Mesh()
    sculpt.place(m, folder, "s", "p", "rock", solid=False, **k)
    (name, (P, UV, C, N)), = m.merged().items()
    out = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    assert (np.einsum("ij,ij->i", out, N.mean(1)) > -1e-9).mean() > .99, "a face turned inside out"
    return name, P.reshape(-1, 3), np.asarray(UV).reshape(-1, 2), N.reshape(-1, 3)


def test_it_stands_on_its_foot_at_its_height(slab):
    _, P, _, _ = laid(slab, at=(3, 4, 5), tall=3.)
    assert np.allclose(P.min(0)[[0, 2]], (1.5, 5)) and np.isclose(P[:, 2].max(), 8)


@pytest.mark.parametrize("roll", (1, 2, 3))
def test_a_rolled_slab_keeps_its_face_and_its_foot(slab, roll):
    _, P, _, N = laid(slab, roll=roll)
    assert np.isclose(P[:, 2].min(), 0) and np.allclose(N[P[:, 1] < 0].mean(0), (0, -1, 0), atol=1e-6)


@pytest.mark.parametrize("lay, up", ((1, 1), (-1, -1)))
def test_laid_down_its_face_is_the_floor_or_the_roof(slab, lay, up):
    _, P, _, N = laid(slab, lay=lay)
    face = P[:, 2] > .1 if up > 0 else P[:, 2] < .1
    assert np.allclose(N[face].mean(0), (0, 0, up), atol=1e-6)


def test_its_rim_goes_back_into_the_wall(slab):
    _, P, _, _ = laid(slab, edge=.3)
    rim, mid = np.abs(P[:, 0]) > .99, (np.abs(P[:, 0]) < .3) & (np.abs(P[:, 2]-1) < .3)
    assert P[rim, 1].min() > .15 and np.isclose(P[mid, 1].min(), -.1)


def test_a_sheet_of_its_own_lies_at_its_own_scale(slab):
    name, P, UV, _ = laid(slab, tall=8., tile=("bark", 2.))
    assert name == "bark" and np.isclose(np.ptp(UV[:, 1]), 4)


def test_what_is_cut_off_keeps_the_scale_of_the_whole(slab):
    _, P, _, _ = laid(slab, tall=8., below=.3)
    assert np.isclose(P[:, 2].max(), 2.) and np.isclose(np.ptp(P[:, 0]), 8.)
