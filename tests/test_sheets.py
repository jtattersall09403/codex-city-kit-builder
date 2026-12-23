"""The shared painters and the packer: every sheet tiles, holds its form, and reaches the game the right way up."""
import sys
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
from lite import dds
from sheets import cloth, fibre, field, glass, leaf, masonry, metal, roof, wood


def seam(a):
    """The step across the wrap beside the biggest step anywhere inside. Over 1 is a line you can see."""
    a = a.reshape(*a.shape[:2], -1).astype('f8')
    return max(np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean((1, 2)).max(), np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean((0, 2)).max())


def whole(r, n):
    c, h, s, m = r[:4]
    assert c.shape == (n, n, 3) and h.shape == (n, n) and m > 0
    assert np.isfinite(c).all() and np.isfinite(h).all() and 0 <= np.min(s) and np.max(s) <= 1
    assert 0 <= c.min() and c.max() <= 1 and .005 < c.mean() < .6
    assert .0002 < h.std() < .05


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


def grains(monkeypatch):
    """The CC0 photographs are not in the repository: stand in for them."""
    monkeypatch.setattr(field, 'grain', lambda name, folder=None: (1 + .1 * field.noise(3, 20, 200, .5), field.noise(4, 20, 200, .5)))


def test_two_cities_are_told_apart_by_more_than_colour(monkeypatch):
    grains(monkeypatch)
    a = masonry.stone(masonry.Stone(high=(.4, .7), long=(.6, 1.5), split=.3, moss=.4, runs=.7), 256)
    b = masonry.stone(masonry.Stone(high=(.26, .34), long=(.4, .7), tool='margin', flush=.4, seed=2), 256)
    c = masonry.stone(masonry.Stone(lay='slabs', wet=.8, worn=.4, seed=3), 256)
    d = masonry.plaster(masonry.Plaster(brush=1., ribs=.3), 256)
    for r in (a, b, c, d):
        whole(r, 256)
        assert max(seam(r[0]), seam(r[1])) <= 1.05
    joints = [np.abs(np.diff(r[1].mean(1))) for r in (a, b)]
    assert (joints[1] > joints[1].mean() * 2).sum() != (joints[0] > joints[0].mean() * 2).sum()


@pytest.mark.parametrize('shape', ['barrel', 'scale', 'slate', 'pan'])
def test_roof(shape):
    r = roof.roof(roof.Roof(shape=shape, glaze=.5 if shape == 'scale' else 0), 256)
    whole(r, 256)
    assert seam(r[1]) <= 1.05


def test_metal_keeps_its_two_halves_apart():
    r = metal.pair(metal.of(metal.IRON, rust=.5), metal.of(metal.BRONZE, green=.5), 256)
    whole((r[0], r[1] + 1e-3 * np.random.default_rng(1).normal(size=r[1].shape), r[2], r[3]), 256)
    top, low = r[0][:128].mean((0, 1)), r[0][128:].mean((0, 1))
    assert low[0] > 1.5 * top[0]
    assert metal.half(0)[1] < .5 < metal.half(1)[0]


@pytest.mark.parametrize('look', [metal.IRON, metal.BRONZE, metal.of(metal.IRON, rust=.6), metal.of(metal.BRONZE, green=.6)])
def test_metal_takes_light_as_skyrims_does(look):
    c, h, shine, _ = metal.metal(look, 512)
    lum = c @ np.array([.2126, .7152, .0722])
    low, mid, top = np.percentile(shine, (25, 50, 97)) * 255
    assert mid < 65 and top > 60 and top > 2 * mid                          # dull nearly everywhere, bright where rubbed
    assert np.corrcoef(lum.ravel(), shine.ravel())[0, 1] > .6               # and it is the bright metal that shines
    a, b = [int(v * 512) for v in metal.ROWS['strap']]
    assert shine[a:a + 5].mean() > 1.4 * shine[a + 30:b - 30].mean()        # a strap's edge is its brightest part


@pytest.mark.parametrize('weave', ['twill', 'plain', 'lozenge'])
def test_fibre(weave):
    r = fibre.fibre(fibre.Fibre(weave=weave, dye=(120, 50, 40), wet=.4), 256)
    whole(r, 256)
    u = r[0]
    assert np.abs(u[:, 0] - u[:, -1]).mean() < 3 * np.abs(np.diff(u, axis=1)).mean()
    assert abs(fibre.rows()['bark'][1] - 1) < .01


@pytest.mark.parametrize('pattern', ['lozenge', 'square', 'round', 'scale', 'step'])
def test_the_bars_of_a_window_give_no_light(pattern):
    c, h, s, m, g = glass.window(glass.Window(pattern=pattern, panes=(4, 4), bar=.02), 256)
    whole((c, h, s, m), 256)
    v = g.max(-1)
    assert (v < .004).mean() > .03 and v.max() > .2


def test_cut_outs_keep_colour_under_the_cut():
    for r in (cloth.cloth(cloth.Cloth(), 256), leaf.leaf(leaf.Leaf(), 256)):
        whole(r[:4], 256)
        a = r[4]
        assert .15 < (a > .5).mean() < .95
        assert np.abs(r[0][a < .5].mean(0) - r[0][a > .5].mean(0)).max() < .15
    assert len(leaf.CELLS) == 8 and all(0 <= v <= 1 for c in leaf.CELLS.values() for v in c)


def test_develop_gives_a_flat_pale_sheet_skyrims_depth_and_keeps_its_hue():
    h = field.noise(3, 4, 60, 1.2, shape=(256, 256)) * .0008
    c = np.full((256, 256, 3), (.45, .36, .25), 'f4') * (1 + .04 * field.noise(4, 4, 60, shape=(256, 256)))[..., None]
    s = np.full((256, 256), .13, 'f4')
    for kind, (want, lean, cap) in field.LIKE.items():
        c2, h2, s2 = field.develop(c, h, s, 2., kind)
        y = c2 @ np.array([.2126, .7152, .0722])
        t = 1.055 * np.maximum(y, .0031308) ** (1 / 2.4) - .055
        assert np.median(t) * 255 <= cap + 2 and t.std() / t.mean() > .45 * want
        assert h2.std() >= h.std() and s2.std() > .01
        assert np.abs(c2 / y[..., None] - c / (c @ np.array([.2126, .7152, .0722]))[..., None]).max() < .02
        assert seam(c2) <= 1.3
        assert field.develop(c, h, s, 2., kind, 0)[0] is c


def test_stone_gets_its_depth_at_the_size_of_a_block():
    h = field.noise(5, 2, 100, 1.6, shape=(512, 512)) * .0009
    out = field.swell(h, 4.)
    f = np.hypot(np.fft.fftfreq(512, 1 / 512)[:, None], np.fft.rfftfreq(512, 1 / 512)[None]) / 4
    def lean(a, lo, hi):
        b = np.fft.irfft2(np.fft.rfft2(a) * ((f > 1000 / hi) & (f <= 1000 / lo)), s=a.shape)
        return np.sqrt((np.gradient(b, axis=0) ** 2 + np.gradient(b, axis=1) ** 2).mean()) * 512 / 4
    for lo, hi, want in field.WALL:
        assert lean(out, lo, hi) >= .95 * lean(h, lo, hi) and lean(out, lo, hi) > min(.6 * want, 2 * lean(h, lo, hi))
    assert seam(out) <= 1.3
    assert np.allclose(field.swell(h, 4., 0), h, atol=1e-7)


def test_a_tool_mark_can_be_left_on_some_blocks():
    a = masonry.stone(masonry.Stone(tool='margin', tooled=1, seed=2), 256)[1]
    b = masonry.stone(masonry.Stone(tool='margin', tooled=.4, seed=2), 256)[1]
    c = masonry.stone(masonry.Stone(tool='margin', tooled=0, seed=2), 256)[1]
    assert np.abs(a - c).mean() > np.abs(b - c).mean() > 0
