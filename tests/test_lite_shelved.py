"""Goods laid on a kit's piece stay where they are drawn: every top is solid as its own board, and no box fills a niche."""
import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core/lite'))
import shelved


def slab(x0, x1, y0, y1, z0, z1):
    P = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    return P[np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])]


def niche():
    """A wall 1.8 m long with a recess 0.4 deep, two shelves in it and a sill that stands out 0.1."""
    return np.concatenate([slab(0, .2, 0, .5, 0, 3), slab(1.6, 1.8, 0, .5, 0, 3), slab(.2, 1.6, .4, .5, 0, 3), slab(.2, 1.6, 0, .4, 2.2, 3), slab(.15, 1.65, -.1, .4, 0, .5), slab(.2, 1.6, .02, .4, 1.0, 1.06), slab(.2, 1.6, .02, .4, 1.55, 1.61)])


BLOCK = [[.9, .25, 1.5, 1.8, .5, 3, 0.]]


def test_one_block_over_a_niche_is_cured_board_by_board():
    T = niche(); assert [z for z, *_ in shelved.fallen(T, BLOCK, [])] == [.5, 1.06, 1.61]
    b, h = shelved.shelved(T, BLOCK, []); assert not shelved.fallen(T, b, h) and len(b) <= 9
    boxes = np.array(b); wall = (boxes[:, 5] > 2.9); assert wall.sum() >= 3                      # its sides and its back still stop a body


def test_a_turned_niche_is_cured_in_its_own_frame():
    a = .5; R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); c = np.array(BLOCK[0][:3]) @ R
    b, h = shelved.shelved(niche() @ R, [[*c, 1.8, .5, 3, a]], []); assert len(b) > 4 and not any(o for *_, o in shelved.fallen(niche() @ R, b, h))


def test_a_tray_and_a_basket_with_nothing_solid():
    tray = slab(-.3, .3, -.2, .2, 0, .03); b, _ = shelved.shelved(tray, [], []); assert len(b) == 1 and not shelved.fallen(tray, b, [])
    t = np.concatenate([slab(-.3, .3, -.3, .3, 0, .02), slab(-.3, -.27, -.3, .3, 0, .5), slab(.27, .3, -.3, .3, 0, .5), slab(-.3, .3, -.3, -.27, 0, .5), slab(-.3, .3, .27, .3, 0, .5)])
    b, _ = shelved.shelved(t, [], []); assert len(b) == 5 and not shelved.fallen(t, b, []) and min(q[2]-q[5]/2 for q in b) >= -1e-9


def test_a_right_piece_and_a_face_shut_inside_are_left_alone():
    t = slab(-.4, .4, -.4, .4, 0, .8); b = [[0, 0, .4, .8, .8, .8, 0.]]; assert shelved.shelved(t, b, []) == (b, [])
    shut = np.concatenate([t, slab(-.3, .3, -.3, .3, .1, .4)]); assert shelved.shelved(shut, b, []) == (b, [])


def test_which_pieces():
    assert shelved.carries(dict(path='a/ArgNicheWorkShelf21.nif')) and shelved.carries(dict(path='DeepBasket.nif')) and not shelved.carries(dict(path='ArgSledge.nif')) and not shelved.carries(dict(path='ArgStairStand.nif'))
    assert not shelved.carries(dict(path='ArgWall.nif')) and shelved.carries(dict(path='ArgWall.nif', goods=True)) and not shelved.carries(dict(path='DeepBasket.nif', goods=False))


def test_the_writer_stops_at_a_piece_that_drops_its_goods(monkeypatch):
    import nif
    P = niche(); q = dict(path='ArgNicheShelf.nif', parts={'stone': (P, P[:, :, :2], P, P)}, boxes=BLOCK); b, h = nif.standing(q); assert not shelved.fallen(P, b, h)
    monkeypatch.setattr(shelved, 'shelved', lambda T, b, h: (b, h))
    with pytest.raises(ValueError, match='would fall in the game'): nif.standing(q)
