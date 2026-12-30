"""The quick drawer on a small room of arrays: no Blender."""
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import quick  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which('g++') or quick.embree() is None, reason='no compiler or no Embree')
G = np.linspace(-14, 8, 64)
TABLE = np.stack(np.meshgrid(*[np.clip(np.exp2(G), 0, 1)**(1/2.2)*255]*3, indexing='ij'), -1).astype('u1')


def quad(a, b, c, d): return np.array([(a, b, c), (a, c, d)], 'f4')


def floor(D, k, s=5., z=0.):
    D.mesh(k, quad((-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)), quad((0, 0), (4, 0), (4, 4), (0, 4)), None, np.tile([0, 0, 1.], (2, 3, 1)))


def look(D, at=(0, -4, 3), aim=(0, 0, 0), **k): return D.render(at, aim, 28, (96, 64), **k).astype(int)


def test_a_block_throws_a_shadow_and_its_back_is_not_drawn():
    D = quick.Drawing(TABLE); k = D.material((.6, .3, .2)); floor(D, k); D.mesh(k, quad((-1, -.3, 2), (1, -.3, 2), (1, 1.5, 2), (-1, 1.5, 2))[:, ::-1]); D.build()
    a = look(D, sun=((0, .1, .995), (1, 1, 1)), sky=((.1, .1, .1),)*3)
    assert a[40, 48].sum() > 1.3*a[24:34, 48].sum(-1).min() and a[40, 48, 0] > a[40, 48, 2]          # lit red clay before it; the shade under it; and the plate, seen from its back, hides nothing


def test_a_lamp_lights_what_is_near_and_a_cut_sheet_has_holes():
    s = np.zeros((8, 8, 4), 'u1'); s[..., 1] = 200; s[:, :4, 3] = 255
    D = quick.Drawing(TABLE); floor(D, D.material((.5, .5, .5))); D.mesh(D.material((1, 1, 1), cut=True, both=True, sheet=s), quad((-1, -1, 0), (1, -1, 0), (1, -1, 2), (-1, -1, 2)), quad((.02, 0), (.98, 0), (.98, 1), (.02, 1))); D.build()
    a = look(D, at=(0, -4, 1), aim=(0, 0, 1), inside=True, lamps=[[0, -3, 1.5, 3, 3, 3, 1, 0, .1, 0, 0, -1, 0]])
    green = (a[..., 1] > a[..., 0]+20); assert green[32, 30:46].all() and not green[32, 52:66].any()
    b = look(D, at=(0, -4, 3), inside=True, lamps=[[-2, -1, 1, 1, 1, 1, 1, 0, .1, 0, 0, -1, 0]]); assert b[34, 10].sum() > b[34, 90].sum()+30


def test_a_second_scene_does_not_hold_the_first():
    D = quick.Drawing(TABLE); floor(D, D.material((1., 0, 0))); D.build(); D = quick.Drawing(TABLE); floor(D, D.material((0, 1., 0))); D.build(); a = look(D, sun=((0, 0, 1), (1, 1, 1)))
    assert a[40, 48, 1] > a[40, 48, 0]+50
