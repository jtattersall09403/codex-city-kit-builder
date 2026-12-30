"""A solid written as a function comes out as a light, closed mesh with its sheet, its relief facing out and its shape kept."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
pytest.importorskip('bpy')
from lite import carving as cv                                    # noqa: E402


def ball(P): return cv.join(cv.egg(P, (0, 0, .5), (.5, .5, .5)), cv.box(P, (0, 0, .06), (.9, .9, .12), .02), k=.03)


def test_a_flat_foot_costs_no_triangles():
    V, T = cv.surface(cv.Piece('b', ball, (-.6, -.6, 0), (.6, .6, 1.1), tris=900, grid=.02))
    assert len(T) <= 930 and abs(V[:, 2].max()-1.) < .03 and V[:, 2].min() > -.02
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); assert (np.unique(e, axis=0, return_counts=True)[1] == 2).mean() > .99
    q = V[T]; assert (q[:, 0]*np.cross(q[:, 1], q[:, 2])).sum()/6 > .4               # it looks outward


def test_its_sheet_shows_what_is_cut_in(tmp_path):
    p = cv.Piece('b', ball, (-.6, -.6, 0), (.6, .6, 1.1), tris=600, grid=.03, fine=lambda P, k: .01*np.sin(P[:, 2]*60), colour=lambda P, k: np.where(P[:, 2:] > .5, .6, .1)*np.ones(3))
    cv.bake(tmp_path/'s', [p], 128); from lite import sculpt; P, N, U = sculpt.figure(tmp_path, 's', 'b'); assert P.shape == N.shape and 0 <= U.min() and U.max() <= 1
    from PIL import Image
    n = np.asarray(Image.open(tmp_path/'s_n.jpg'), float)/127.5-1; d = np.asarray(Image.open(tmp_path/'s_d.jpg'), float); assert n[..., 2].mean() > .6 and n[..., :2].std() > .1 and d.std() > 30
