"""A cut-out sheet has no foreign colour under its holes: it would show along every edge of a leaf."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"kits"/"core"))
from sheets import field  # noqa: E402


def test_what_is_cut_away_takes_the_nearest_colour(tmp_path):
    n = 32
    c, a = np.zeros((n, n, 3), "f4"), np.zeros((n, n), "f4")
    c[8:24, 8:16], c[8:24, 16:24], a[8:24, 8:24] = (.1, .6, .1), (.6, .1, .1), 1.
    field.save(tmp_path, "leaf", c, np.zeros((n, n), "f4"), np.zeros((n, n), "f4"), 1., alpha=a)
    q = np.asarray(Image.open(tmp_path/"leaf_d.png")).astype(int)
    assert q[..., :3].sum(-1).min() > 200                   # nothing is black
    assert q[16, 2, 1] > q[16, 2, 0] and q[16, 29, 0] > q[16, 29, 1]
    assert (q[8:24, 8:24, 3] == 255).all() and q[0, 0, 3] == 0
