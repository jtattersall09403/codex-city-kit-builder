"""Small sheets moved to one sheet: every point of every face still has the colour it had, and the same picture for each metre."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import strip


def pick(im, uv):
    h, w = im.shape[:2]
    return im[np.floor((1-uv[:, 1])*h).astype(int) % h, np.floor(uv[:, 0]*w).astype(int) % w].astype(int)


def test_the_picture_stays_where_it_was(tmp_path):
    r = np.random.default_rng(4)
    for k, n in (('a', 256), ('b', 128)):
        for e in ('', '_n', '_g')[:3 if k == 'b' else 2]:
            Image.fromarray(np.repeat(np.repeat(r.integers(0, 255, (n//32, n//32, 4 if e == '_n' else 3), 'u1'), 32, 0), 32, 1)).save(tmp_path/f'{k}{e}.png')
    S = strip.Strip('small', 1024, dict(a=(256, .5), b=(128, 1.))); S.paint(tmp_path)
    old = {k: np.asarray(Image.open(tmp_path/f'{k}.png')) for k in 'ab'}; new = np.asarray(Image.open(tmp_path/'small.png'))
    for k in 'ab':
        v = np.zeros((40, 3, 11)); v[..., :3] = r.uniform(0, 2, (40, 3, 3)); v[..., 6:8] = r.uniform(-1.4, 2.3, (40, 3, 2))
        got = S.put({k: v, 'stone': v})
        assert set(got) == {'small', 'stone'}
        g = got['small']; area = lambda t: np.linalg.norm(np.cross(t[:, 1, :3]-t[:, 0, :3], t[:, 2, :3]-t[:, 0, :3]), axis=1).sum()
        assert abs(area(g)-area(v)) < 1e-6*area(v)
        for t in v[:12]:                       # a point inside the old face is looked for in the cut faces that lie on it
            M = np.linalg.pinv(np.vstack((t[:, :3].T, np.ones(3))))
            for q in g:
                w = r.dirichlet((2, 2, 2), 8); p = w@q[:, :3]; b = np.c_[p, np.ones(8)]@M.T
                if np.abs(b@t[:, :3]-p).max() > 1e-6 or b.min() < 0: continue
                a, c = pick(old[k], b@t[:, 6:8]), pick(new, w@q[:, 6:8]); assert (np.abs(a-c).max(1) == 0).mean() > .7      # a point on the line between two squares may round either way
    n = np.asarray(Image.open(tmp_path/'small_n.png')); y = S.rows['a'][0]; assert abs(n[y, 0, 3]-.5*np.asarray(Image.open(tmp_path/'a_n.png'))[0, 0, 3]) <= 1
