"""main({name: Stone}): outlines of what the painted sheets show standing out, so a model can stand it out for real.

Writes raised.json: for each band, panel and masonry sheet a list of polygons in pixels of its own sheet (2048 across), each
[outer ring, hole, hole...]. A model extrudes one from its wall with the wall's own texture coordinates, so paint and shape agree.
"""
import json
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import box
from .field import N, courses
from .masonry import METRES, _halve
from .trim import BANDS, PANELS, draw_relief, draw_trim

OUT = Path(__file__).with_name('raised.json')


def outlines(m, step=2, tol=2.2, least=500):
    """Polygons of a mask, from its row runs."""
    m = m[::step, ::step] > .5
    H, W = m.shape
    e = np.diff(np.pad(m.astype('i1'), ((0, 0), (1, 1))), axis=1)
    r0, a = np.nonzero(e == 1)
    r1, b = np.nonzero(e == -1)
    q = shapely.union_all(shapely.box(a * step, r0 * step, b * step, (r0 + 1) * step))
    q = q.simplify(tol).buffer(0)
    out = []
    for p in shapely.get_parts(q):
        if p.area < least:
            continue
        rings = [p.exterior, *(h for h in p.interiors if shapely.Polygon(h).area > least * .5)]
        out.append([[[round(x), round(y)] for x, y in r.coords[:-1]] for r in rings])
    return out


def stones(look, share=.42, pad=.018, n=N):
    """The blocks that a wall painted by masonry.stone(look) shows most proud."""
    s, ppm = look.seed * 1000, n / METRES
    ident, d, local, count = courses(s, [v * ppm for v in look.high], [v * ppm for v in look.long], warp=look.crooked * ppm, round_=look.corner * ppm, shape=(n, n))
    if look.split:
        ident, d, count = _halve(ident, d, local, count, s + 4, look.split)
    g = np.random.default_rng(s + 90)
    g.uniform(.45, 1.5, count)                           # the painter draws each block's fit first
    proud = g.uniform(-1, 1, count)                      # then how proud it stands: the same draw picks the ones that stand out
    size = np.bincount(ident.ravel(), minlength=count)
    keep = proud > np.quantile(proud[size > 0], 1 - share)
    out = []
    for k in np.nonzero(keep & (size > 0))[0]:
        m = (ident == k) & (d > pad * ppm)
        ys, xs = np.nonzero(m)
        if not len(xs) or xs.min() < 3 or xs.max() > n - 4 or ys.min() < 3 or ys.max() > n - 4:
            continue                                     # cut by the sheet's edge
        q = outlines(m, 4, 7., 4000)
        if q:
            out.append(q[0][:1])
    return out


def main(walls, share={}):
    R = {}
    m, _ = draw_trim()
    for k in ('wave', 'eye', 'glyph', 'fret', 'ripple', 'scales', 'meander'):
        y, h = BANDS[k]
        up = m['bare'] if k in ('fret',) else sum(m.values()) if k != 'meander' else m['red']
        q = np.zeros_like(up)
        i = 26 if k in ('wave', 'eye') else 12 if k == 'glyph' else 8 if k == 'fret' else 3
        q[y + i:y + h - i] = up[y + i:y + h - i]
        R[k] = outlines(q, 2, 3.4 if k in ('wave', 'eye') else 2.2)
    _, up, _ = draw_relief()
    for k, (x, y, w, h) in PANELS.items():
        q = np.zeros_like(up)
        i = 34
        q[y + i:y + h - i, x + i:x + w - i] = up[y + i:y + h - i, x + i:x + w - i]
        R['panel-' + k] = outlines(q, 2, 2.6)
    for k, look in walls.items():
        R[k] = stones(look, share.get(k, .42))
    OUT.write_text(json.dumps(R, separators=(',', ':')))
    for k, v in R.items():
        print(k, len(v), 'shapes', sum(len(r) for p in v for r in p), 'corners')

