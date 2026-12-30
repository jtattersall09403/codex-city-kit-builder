"""Solids follow what is drawn: nobody stands on air beside a rock or a ring of steps, and nobody falls into one."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits/core'), str(ROOT/'cities/tsonac/exterior')]
from lite import collide, walked


def apart(drawn, hulls, pitch=.1):
    """(square metres of solid top with nothing drawn within .45 under it, square metres of drawn top a foot sinks .45 into)."""
    A = np.asarray(drawn, 'f4').reshape(-1, 3, 3); S = np.concatenate(collide.surface([], hulls)).astype('f4'); both = np.concatenate((A, S)); lo, hi = both.min((0, 1)), both.max((0, 1))
    X = np.stack(np.meshgrid(np.arange(lo[0], hi[0], pitch), np.arange(lo[1], hi[1], pitch), indexing='ij'), -1).reshape(-1, 2); P = np.column_stack((X, np.full(len(X), hi[2]+1))).astype('f4'); top = []
    for T in (A, S): d, t = walked._drop(walked._scene(T), P, 99); top += [np.where(t >= 0, hi[2]+1-d, -9.), (t >= 0) & (walked._up(T)[0][np.maximum(t, 0)] > .64)]
    za, ua, zs, us = top; return float((us & (zs > -.1) & (za < zs-.45)).sum())*pitch**2, float((ua & (za > 0) & (zs < za-.45)).sum())*pitch**2


def test_a_form_with_a_hollow_is_not_bridged():
    g = [np.arange(-2.2, 2.21, .1)]*3; X, Y, Z = np.meshgrid(*g, indexing='ij'); block = lambda x0, x1, z1: np.max([x0-X, X-x1, abs(Y)-1, -1-Z, Z-z1], 0)
    F = np.minimum(block(-2, -.7, 1.5), np.minimum(block(.7, 2, 1.5), block(-2, 2, -.4)))          # two towers on one foot
    H = collide.follow_form(F, g); assert 3 <= len(H) <= 8
    for q in H: assert not (q[:, 2].max() > .5 and q[:, 0].min() < -.8 and q[:, 0].max() > .8)
    assert len(collide.follow_form(block(-2, 2, 1), g)) == 1          # what is convex stays one


@pytest.mark.filterwarnings('ignore')
def test_every_rock_of_tsonac():
    pytest.importorskip('fast_simplification'); pytest.importorskip('skimage'); import ts_rocks
    for k, m in ts_rocks.shapes().items():
        air, hole = apart(m.arrays()['rock'][..., :3], m.hulls); assert air < .05, (k, air); assert hole < 1.1, (k, hole); assert len(m.hulls) <= 18
