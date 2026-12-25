"""Several small sheets on one, so that a model draws them together. Each keeps its own size, its pixels a metre and its repeat.

    S = strip.Strip('small', 2048, dict(cloth=(1024, .5), glow=(256, 1.), lantern=(128, 1., 1.18)))
    S.paint(maps)            # reads <name>.png, _n.png and _g.png in the folder and writes small.png, small_n.png and small_g.png beside them
    tri = S.put(tri)         # {material: (n, 3, 11)} with the picture's place in columns 6 and 7, up the picture: the small ones become one

Every sheet lies in a row across the whole width, as often as it fits, so it still repeats along the row for nothing. Up the
picture it cannot repeat, so a face that runs over the edge is cut there. A row is (its pixels, the share of its shine to keep,
the share of its glow). Between two rows stand 64 pixels of the sheet's own repeat, so no size of the picture mixes two sheets
that a player can still tell apart. Only for tiling or whole sheets without a cutout.
"""
from pathlib import Path
import numpy as np
from PIL import Image

GAP = 64


class Strip:
    def __init__(self, name, size, rows):
        self.name, self.size, self.rows, y = name, size, {}, GAP
        for k, (px, shine, *glow) in rows.items():
            assert size % px == 0 and px % 64 == 0, k
            self.rows[k] = (y, px, shine, *(glow or (1.,))); y += px+2*GAP
        assert y-GAP <= size, f'{name}: the rows need {y-GAP} pixels'

    def paint(self, folder, glow_size=1024):
        folder = Path(folder); has = lambda k, e: (folder/f'{k}{e}.png').exists()
        for e, mode, blank in (('', 'RGB', (90, 90, 90)), ('_n', 'RGBA', (128, 128, 255, 0)), ('_g', 'RGB', (0, 0, 0))):
            if not any(has(k, e) for k in self.rows): continue
            out = np.empty((self.size, self.size, len(mode)), 'u1'); out[:] = blank
            for k, (y, px, shine, glow) in self.rows.items():
                if not has(k, e): continue
                im = Image.open(folder/f'{k}{e}.png').convert(mode)
                a = np.asarray(im if im.width == px else im.resize((px, px), Image.LANCZOS)).astype('f4')
                if e == '_n': a[..., 3] *= shine
                if e == '_g': a *= glow
                a = np.tile(np.concatenate((a[-GAP:], a, a[:GAP])) if px >= GAP else a, (1, self.size//px, 1)); out[y-GAP:y+px+GAP] = a.round().clip(0, 255)
            im = Image.fromarray(out, mode); im = im.resize((glow_size, glow_size), Image.BOX) if e == '_g' and glow_size < self.size else im
            new = folder/f'{self.name}{e}.png'
            if not new.exists() or Image.open(new).size != im.size or not np.array_equal(np.asarray(Image.open(new)), np.asarray(im)): im.save(new)

    def put(self, tri):
        out = {k: v for k, v in tri.items() if k not in self.rows}; got = []
        for k, (y, px, *_) in self.rows.items():
            if k not in tri: continue
            v = np.asarray(tri[k], float).copy(); v[..., 7] -= np.floor(v[..., 7].min(1)+1e-4)[:, None]
            while len(v):
                over = v[..., 7].max(1) > 1+1e-4; w = v[~over]; w[..., 6] *= px/self.size; w[..., 7] = 1-(y+(1-w[..., 7].clip(0, 1))*px)/self.size; got.append(w)
                low, high = cut(v[over]); high[..., 7] -= 1; v = high
                if len(low): low[..., 6] *= px/self.size; low[..., 7] = 1-(y+(1-low[..., 7].clip(0, 1))*px)/self.size; got.append(low)
        got = [g for g in got if len(g)]
        if got: out[self.name] = np.concatenate(got)
        return out


def cut(v):
    """Triangles cut where the picture ends (column 7 at 1): the part below and the part above."""
    parts = [], []
    for t in v:
        for s, keep in ((-1, parts[0]), (1, parts[1])):
            p = []
            for a, b in zip(t, np.roll(t, -1, 0)):
                da, db = s*(a[7]-1), s*(b[7]-1)
                if da >= 0: p.append(a)
                if da*db < 0: p.append(a+(b-a)*(da/(da-db)))
            for i in range(1, len(p)-1):
                q = np.array((p[0], p[i], p[i+1]))
                if np.linalg.norm(np.cross(q[1, :3]-q[0, :3], q[2, :3]-q[0, :3])) > 1e-8: keep.append(q)
    return tuple(np.array(p).reshape(-1, 3, v.shape[-1] if len(v) else 11) for p in parts)
