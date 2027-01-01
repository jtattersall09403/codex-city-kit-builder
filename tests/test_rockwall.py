"""Carved rock over a face: it looks into the room, keeps out of an opening and a stretch left bare, and has real depth."""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import rockwall  # noqa: E402
from lite.mesh import Mesh  # noqa: E402


def laid(f, **k):
    m = rockwall.over(Mesh(), f, 0, 9., 'CbRock', **k); return [np.concatenate([np.asarray(c[i]) for c in m.parts['CbRock']]) for i in range(4)]


def test_a_flat_wall_looks_into_the_room_and_leaves_its_door_open():
    for way in (1., -1.):                           # the room before it, or behind it
        P, UV, C, N = laid(lambda s, v, d: np.stack([s, d*way, v], -1), holes=[box(4, 0, 5, 2)], keep=[(6.5, 7.5)])
        face = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); big = np.linalg.norm(face, axis=1) > 1e-6
        assert np.median(face[big, 1]*way) < 0 and np.ptp(P[..., 1]) > .25 and np.abs(P[..., 1]).max() < .8
        c = P.mean(1); assert not ((c[:, 0] > 4.05) & (c[:, 0] < 4.95) & (c[:, 2] > .05) & (c[:, 2] < 1.9)).any() and not ((c[:, 0] > 6.5) & (c[:, 0] < 7.5)).any()
        assert np.isfinite(N).all() and np.isfinite(UV).all() and 0 <= C.min() and C.max() <= 1 and len(P) < 9*700


def test_a_round_room():
    P, _, _, N = laid(lambda s, v, d: np.stack([(4+d)*np.cos(s/4), (4+d)*np.sin(s/4), v], -1))
    c, n = P.mean(1), N.mean(1); assert ((c[:, :2]*n[:, :2]).sum(1) < .2).mean() > .6 and np.hypot(*c[:, :2].T).min() > 3.4
