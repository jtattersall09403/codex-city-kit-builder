"""The shared painters and the packer: every sheet tiles, holds its form, and reaches the game the right way up."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
from lite import dds
from sheets import field, wood


def seam(a):
    """The step across the wrap beside the usual step between neighbours."""
    a = a.reshape(*a.shape[:2], -1).astype('f8')
    return max(np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean(), np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean())


def whole(r, n):
    c, h, s, m = r[:4]
    assert c.shape == (n, n, 3) and h.shape == (n, n) and m > 0
    assert np.isfinite(c).all() and np.isfinite(h).all() and 0 <= np.min(s) and np.max(s) <= 1
    assert 0 <= c.min() and c.max() <= 1 and .005 < c.mean() < .6
    assert .0002 < h.std() < .03


def test_wood_is_whole_and_changes_with_the_city():
    a = wood.timber(wood.Wood(), 256)
    b = wood.timber(wood.Wood(base=(92, 52, 36), smoke=.4, tool='adze', seed=2), 256)
    whole(a, 256), whole(b, 256)
    assert np.abs(a[0].mean((0, 1)) - b[0].mean((0, 1))).max() > .01
    r = wood.rows()
    assert r['board0'][0] == 0 and abs(r['end'][1] - 1) < 1e-9
    u = a[0][:, [0, -1]]                                    # along the grain a member runs through the wrap
    assert np.abs(u[:, 0] - u[:, 1]).mean() < 3 * np.abs(np.diff(a[0], axis=1)).mean()


def test_green_is_read_and_turned(tmp_path):
    h = field.noise(5, 2, 24, 1.6, shape=(256, 256)) * .008
    c = np.full((256, 256, 3), .2, 'f4')
    field.save(tmp_path / 'up', 'a', c, h, .2, 2.)          # the painter writes green up
    (tmp_path / 'up/a_d.png').rename(tmp_path / 'up/a.png')
    im = Image.open(tmp_path / 'up/a_n.png')
    assert dds.green(im) < -.8
    q = np.asarray(im).copy(); q[..., 1] = 255 - q[..., 1]
    (tmp_path / 'down').mkdir()
    Image.fromarray(q).save(tmp_path / 'down/a_n.png'); (tmp_path / 'down/a.png').write_bytes((tmp_path / 'up/a.png').read_bytes())
    for k in ('up', 'down'):
        got = dds.sheets({'a': 128}, tmp_path / k, tmp_path / (k + 'out'))
        assert set(got) == {'a.dds', 'a_n.dds'} and Image.open(tmp_path / (k + 'out') / 'a.dds').width == 128
        assert dds.green(Image.open(tmp_path / (k + 'out') / 'a_n.dds')) > .5, k
