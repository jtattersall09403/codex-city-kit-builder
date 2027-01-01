"""The soft and hung things of the stilt-reed kit at sizes and seeds no scene uses: whole numbers, one piece of the asked size, body where a card once was, within a model's limit."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/argonian-stilt-reed"), str(ROOT/"kits/core")]
LIMIT = 6000


def whole(m):
    for chunks in m.parts.values():
        assert all(np.isfinite(np.asarray(a, float)).all() for c in chunks for a in c)
    lo, hi = m.bounds()
    assert 0 < m.count <= LIMIT
    return hi-lo


@pytest.mark.parametrize("l,w,row,far", [(1.73, .78, "indigo", 0.), (2.2, 1.35, "blood", .22), (1.4, .66, "sack", .1)])
def test_a_blanket_lies_folds_and_hangs(l, w, row, far):
    import hang
    d = whole(hang.blanket(l, w, row, far=far, seed=77))
    assert max(d[:2]) > .6*l and d[2] > .15          # it hangs over the side of its bed


@pytest.mark.parametrize("w,d,h", [(.37, .61, .17), (1.7, .7, .11)])
def test_a_cushion_has_body(w, d, h):
    import hang
    e = whole(hang.cushion(w, d, h, seed=78))
    assert np.allclose(sorted(e[:2]), sorted((w, d)), atol=.09) and .7*h < e[2] < 1.6*h


@pytest.mark.parametrize("drawn", [.31, .93])
def test_a_curtain_has_folds(drawn):
    import hang
    e = whole(hang.curtain(1.3, 1.7, "sail", drawn, seed=79))
    assert min(e[:2]) > .05 and e[2] > 1.5


@pytest.mark.parametrize("kind", ["fish", "herb", "onion", "gourd"])
def test_hung_food_is_no_card(kind):
    import hang
    for k in range(3):
        assert min(whole(hang.bunch(kind, k))) > .02, (kind, k)


@pytest.mark.parametrize("l,w", [(1.62, .71), (2.4, 1.05)])
def test_a_sling_cot_sags_between_its_poles(l, w):
    import gear
    assert whole(gear.slingbed(l, w, seed=80))[2] > .3


def test_a_hearth_a_mat_and_a_far_net_keep_the_limit():
    import gear
    import hang
    for m in (gear.hearth(1.05, 1.2, seed=81), gear.hearth(.7, .7, seed=82, spit=False, kind="coals"), gear.matfloor(2.7, .9, 83), gear.hiderug(1.9, 1.2, seed=84), hang.nest(.5, .3, 85), hang.netdrape(5.1, 3.0, .8, 86, 8)):
        whole(m)


def test_a_thing_out_of_doors_is_lighter_and_hung_food_is_one_model():
    import gear
    import hang
    import weave
    makes = [lambda: gear.slingbed(1.9, .8, seed=87), lambda: gear.hearth(1.2, .9, seed=88), lambda: hang.mask(.4, .6, seed=89), lambda: hang.line(1.5, ["feather", "joint"], 6, 90)]
    near = [m().count for m in makes]
    with weave.seen(False):
        far = [m().count for m in makes]
        herb = hang.bunch("herb", 5).count
    assert all(f < .75*n for f, n in zip(far, near)), (near, far)
    assert herb == hang.bunch("herb", 5).count and weave.NEAR[0]


@pytest.mark.parametrize("w,d", [(.44, .71), (1.1, .5)])
def test_a_bed_of_coals_is_as_wide_as_asked_and_burns(w, d):
    import weave
    from stock import COAL, LOOKS, Mesh
    m = Mesh()
    weave.embers(m, w, d, .2, seed=91)
    e = whole(m)
    assert abs(e[0]-w) < .08 and abs(e[1]-d) < .08 and COAL.mat in m.parts and LOOKS[COAL.mat]["glow"] > .5


def test_there_is_one_of_each_name():
    """A second definition further down silently replaces the first."""
    import ast
    for f in ("weave", "hang", "gear"):
        names = [n.name for n in ast.parse((ROOT/f"kits/argonian-stilt-reed/{f}.py").read_text()).body if isinstance(n, ast.FunctionDef)]
        assert len(names) == len(set(names)), f


@pytest.mark.parametrize("make,least", [
    (lambda h: h.thrown(.9, 1.3, .15, "blood", 1., 92), (.7, 1., .06)),
    (lambda h: h.benchwork(1.1, .45, 93), (.8, .3, .05)),
    (lambda h: h.pegrail(1.2, 5, 94), (1.1, .04, .2)),
    (lambda h: h.modelboat(.6, 95), (.55, .1, .2)),
    (lambda h: h.knots(.7, 4, 96), (.08, .02, .4)),
    (lambda h: h.patch(.5, .2, seed=97), (.4, .02, .15)),
    (lambda h: h.paintedpot(.22, .5, 98), (.4, .4, .45)),
    (lambda h: h.sparkjar(.2, .4, 99), (.35, .35, .4)),
    (lambda h: h.woodstack(.7, .5, 4, 100), (.5, .5, .3)),
    (lambda h: h.fireirons(.8, 101), (.1, .02, .6)),
    (lambda h: h.globes(3, .2, .5, 102, .6), (1.2, .3, .5)),
    (lambda h: h.game(103), (.5, .4, .06)),
    (lambda h: h.chart(1.3, .8, 1.5, 104), (1.1, .02, .7)),
    (lambda h: h.cauldron(.4, .5), (.7, .7, .9)),
    (lambda h: h.kettle(.2), (.35, .5, .3))], ids="thrown benchwork pegrail modelboat knots patch paintedpot sparkjar woodstack fireirons globes game chart cauldron kettle".split())
def test_the_things_of_a_room_have_body_at_other_sizes(make, least):
    import hang
    assert (whole(make(hang)) >= np.array(least)).all()
