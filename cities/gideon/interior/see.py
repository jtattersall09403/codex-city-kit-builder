"""A room with its furniture in it, from standing eyes: python cities/gideon/interior/see.py ROOM_FOLDER OUT_FOLDER [VIEW...]

Views are the room's own (`views` in room.json), or `x,y,z:x,y,z` for an eye and what it looks at. `top:A` looks down on zone A with the ceiling off.
The building is drawn from shell.npz in one flat colour a material, lit from the eye's side and shaded where it is close in. The furniture is drawn as its
outlines from the table, by kind: enough to judge where things stand, how full the room is and what a person sees first. It is no picture of the finished room."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'kits/core'))       # first: furnish.py here has the package's name
from embreex import rtcore_scene as rtcs                                 # noqa: E402
from embreex.mesh_construction import TriangleMesh                      # noqa: E402
from furnish import check as fc                                         # noqa: E402
from pack import opened                                                 # noqa: E402

FLAT = dict(oak=(.42, .29, .18), cedar=(.50, .31, .19), redcedar=(.50, .26, .17), endgrain=(.55, .42, .28), drift=(.52, .47, .40), brick=(.55, .27, .19), fired=(.60, .33, .22),
            ochre=(.74, .58, .36), plaster=(.80, .76, .66), ashlar=(.62, .60, .55), quarry=(.56, .53, .47), freestone=(.70, .66, .57), oldstone=(.50, .49, .45), flags=(.48, .46, .43),
            basalt=(.26, .27, .29), iron=(.20, .20, .21), bronze=(.45, .34, .18), smoked=(.22, .18, .15), madder=(.50, .16, .13), amber=(.85, .60, .25), rush=(.62, .56, .36),
            straw=(.70, .61, .38), wicker=(.58, .45, .27), cord=(.60, .52, .38), ivory=(.85, .81, .70), glaze=(.25, .42, .40), moss=(.32, .38, .20), earth=(.35, .27, .19))
KIND = dict(bed=(.62, .30, .28), seat=(.80, .55, .25), table=(.70, .47, .22), station=(.30, .45, .60), container=(.45, .32, .55), store=(.40, .48, .30), shelf=(.62, .52, .30),
            hung=(.28, .52, .48), over=(.88, .78, .38), rug=(.58, .42, .42), hearth=(.65, .28, .14))
SIZE = (960, 540)


def blocks(room):
    """The furniture as upright blocks: (triangles, colour of each)."""
    from shapely.geometry import Polygon
    from shapely import constrained_delaunay_triangles
    T, C = [], []
    for _, kind, o, a, b in fc.shapes(room):
        p = Polygon(o)
        r = np.array(p.exterior.coords)
        for q, w in zip(r[:-1], r[1:]):
            A, B, E, F = (*q, a), (*w, a), (*w, b), (*q, b)
            T += [(A, B, E), (A, E, F)]
        for t in constrained_delaunay_triangles(p).geoms:
            c = np.array(t.exterior.coords)[:3]
            T += [[(*x, b) for x in c], [(*x, a) for x in c]]
        C += [KIND.get(kind, (.6, .6, .6))] * (len(T) - len(C))
    return np.array(T, float).reshape(-1, 3, 3), np.array(C, float).reshape(-1, 3)


class Eye:
    def __init__(self, folder):
        folder = Path(folder)
        self.record = json.loads((folder / 'room.json').read_text())
        t, m, names = opened(folder)
        self.own = len(t)                              # the building's own faces: drawn from the front alone, as the game draws them
        c = np.array([FLAT.get(n, (.55, .52, .47)) for n in names])[m]
        f = folder / 'furnish.json'
        if f.exists():
            _, room = fc.check(self.record, json.loads(f.read_text()), fc.read_solids(folder / 'solids.json'), drawn=t)
            b, k = blocks(room)
            t, c = np.concatenate((t, b.astype('f4'))), np.concatenate((c, k))
        self.t, self.c = t, c
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        self.n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        self.s = rtcs.EmbreeScene()
        TriangleMesh(self.s, np.ascontiguousarray(t, 'f4'))

    def hit(self, o, d):
        h = self.s.run(np.ascontiguousarray(o, 'f4'), np.ascontiguousarray(d, 'f4'), output=1)
        return np.where(h['geomID'] >= 0, h['primID'], -1), h['tfar']

    def seen(self, o, d):
        """The first face each ray meets from its front: a building face turned about is a hole, and what is behind it shows."""
        i, far = self.hit(o, d)
        for _ in range(12):
            back = np.flatnonzero((i >= 0) & (i < self.own) & ((self.n[i] * d).sum(1) > 0))
            if not len(back):
                break
            j, q = self.hit(o[back] + d[back] * (far[back, None] + .002), d[back])
            i[back], far[back] = j, far[back] + .002 + q
        return i, far

    def shade(self, o, d):
        i, far = self.seen(o, d)
        ok = i >= 0
        n = self.n[i] * -np.sign((self.n[i] * d).sum(1, keepdims=True))
        p = o + d * far[:, None] + n * .01
        rng, open_ = np.random.default_rng(1), np.zeros(len(o))
        for _ in range(8):                            # how open each spot is, a metre and a half about it
            w = rng.normal(size=d.shape)
            w = n + w / np.linalg.norm(w, axis=1, keepdims=True)
            w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
            j, q = self.hit(p, w)
            open_ += np.where((j >= 0) & (q < 1.5), q / 1.5, 1) / 8
        light = .35 + .35 * np.abs((n * d).sum(1)) + .3 * (n @ np.array([.3, .2, .93]) * .5 + .5)
        return np.where(ok[:, None], self.c[i] * (light * open_ ** 1.2)[:, None], .02) ** (1 / 1.6)

    def view(self, eye, at, wide=75):
        eye, at = np.array(eye, float), np.array(at, float)
        f = (at - eye) / np.linalg.norm(at - eye)
        r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r)
        u = np.cross(r, f)
        w, h = SIZE
        x, y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2)
        k = np.tan(np.radians(wide / 2))
        d = f + x.reshape(-1, 1) * k * r + y.reshape(-1, 1) * k * h / w * u
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        return self.shade(np.tile(eye, (len(d), 1)), d).reshape(h, w, 3)

    def top(self, zone):
        z = next(q for q in self.record['zones'] if q['zone'] == zone)
        lo, hi = np.array(z['lo'][:2]) - .4, np.array(z['hi'][:2]) + .4
        k = min(SIZE[0] / (hi - lo)[0], 1000 / (hi - lo)[1])
        w, h = ((hi - lo) * k).astype(int)
        x, y = np.meshgrid(lo[0] + (np.arange(w) + .5) / k, hi[1] - (np.arange(h) + .5) / k)
        o = np.column_stack((x.ravel(), y.ravel(), np.full(w * h, z['lo'][2] + min(2.1, z['headroom'] - .1))))
        return self.shade(o, np.tile([0, 0, -1.], (len(o), 1))).reshape(h, w, 3)


def main(argv):
    e, out = Eye(argv[0]), Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for v in argv[2:] or [*e.record['views'], *(f"top:{z['zone']}" for z in e.record['zones'])]:
        if v.startswith('top:'):
            px = e.top(v[4:])
        elif ':' in v:
            px = e.view(*[[float(q) for q in s.split(',')] for s in v.split(':')])
        else:
            px = e.view(*e.record['views'][v][:2])
        f = out / (v.replace(':', '-').replace(',', '_') + '.jpg')
        Image.fromarray((np.clip(px, 0, 1) * 255).astype('u1')).save(f, quality=90)
        print(f)


if __name__ == '__main__':
    main(sys.argv[1:])
