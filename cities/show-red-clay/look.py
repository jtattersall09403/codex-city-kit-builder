"""python cities/show-red-clay/look.py OUT SCENE [view ...]     A scene from a walker's eye, as designed: its hour, its fires, its lamps. SIZE, SPP and JOBS as the environment says."""
import importlib
import math
import os
import subprocess
import sys

from base import DEG, HERE, Path, np
import stock
from lite import fire
from lite.mesh import Mesh, TILE
from lite.show import Stage

HOURS = {'day': dict(sun=(46, 215), sky=1., power=5.0, tone=(1., .90, .76), exposure=.0, lamp=.5), 'morning': dict(sun=(17, 118), sky=.62, power=3.6, tone=(1., .74, .50), exposure=.35, lamp=.7),
         'forenoon': dict(sun=(34, 150), sky=.75, power=4.4, tone=(1., .86, .68), exposure=.1, lamp=.6), 'dusk': dict(sun=(15, 236), sky=.42, power=2.5, tone=(1., .70, .48), exposure=.75, lamp=1.), 'night': dict(sun=(40, 120), sky=.05, power=.22, tone=(.5, .65, 1.), exposure=1.5, lamp=.8), 'mist': dict(sun=(40, 200), sky=.9, power=1.6, tone=(1., .93, .80), exposure=.35, lamp=.8)}


def stage(hour):
    h = HOURS[hour]; skins = {k: (1, (.4, .3, .2), v.get('gloss', 30), v.get('spec', .3)) for k, v in stock.LOOKS.items()}; skins[stock.DARK] = (1, (.05, .03, .02), 5, .05); skins.update(ground=(1, (.12, .10, .04), 8, .05), mud=(1, (.10, .07, .045), 60, .35), water=(1, (.020, .026, .018), 400, .5), dye=(1, (1., 1., 1.), 300, .5))
    S = Stage(skins, cutout=[k for k, v in stock.LOOKS.items() if v.get('cutout')], maps=HERE/'draft/maps', sun=h['sun'], sky=h['sky'], both=('water', 'ground', 'dye')); L = S.b.data.lights['sun']; L.energy, L.color, L.angle = h['power'], h['tone'], .02 if hour != 'mist' else .4
    base = S.material
    def material(k):
        new = k not in S.mats; m = base(k); g = S.maps/f'{k}_g.png'
        if new and g.exists(): n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = S.b.data.images.load(str(g)); l.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2.4*h['lamp'] if hour != 'day' else .15
        return m
    S.material = material; return S, h


def lamps(S, rows, unit=1., scale=1.):
    for r in rows:
        L = S.b.data.lights.new('fire', 'POINT'); L.energy = scale*26*(r['radius']/3.7)**2*r.get('strength', 1.); L.color = r['colour']; L.shadow_soft_size = .12; o = S.b.data.objects.new('fire', L); o.location = r['at']; o.visible_glossy = False; S.s.collection.objects.link(o)


def land(sc, half=70, step=.45):
    """The ground of a picture: grass, and trodden earth where the scene says people walk. The game has its own."""
    X = np.arange(-half, half+step, step); x, y = np.meshgrid(X, X, indexing='ij'); z = sc.ground(x, y); P = np.stack((x, y, z), -1); i = np.arange(x.size).reshape(x.shape); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = np.concatenate((q[:, [0, 1, 2]], q[:, [0, 2, 3]])); V = P.reshape(-1, 3); C = V[T].mean(1); d = sc.bare(C[:, 0], C[:, 1])+.14*np.sin(C[:, 0]*1.7+np.sin(C[:, 1]*1.3)*2)*np.sin(C[:, 1]*1.9); m = Mesh()
    for k, mask, tile in ((sc.soil, d > .5, 4.), ('ground', d <= .5, 3.)): t = V[T[mask]]; m.tris(k, t, t[..., :2]/tile, np.clip(.72+.16*np.sin(t[..., :1]*.9+np.sin(t[..., 1:2]*.7)*2)*np.sin(t[..., 1:2]*1.1), 0, 1)*np.ones(3), np.broadcast_to([0, 0, 1.], t.shape))
    return m


def main(out, name, want):
    sc = importlib.import_module(name).make(); V = sc.views; want = want or list(V); jobs = int(os.environ.get('JOBS', '1'))
    S, h = stage(sc.hour); import houses
    for k, kind, a in (('Leaf', 'plank', {}), ('LeafLow', 'plank', dict(w=1.3, h=2.05)), ('LeafMat', 'mat', {})):
        if k in {r[0] for r in sc.refs}: sc.pieces.setdefault(k, houses.leaf(kind, **a))
    for k, m in sc.pieces.items(): S.piece(k, m.merged())
    for k, p, a, s in sc.refs: S.place(k, p, a, s)
    S.piece('_land', land(sc).merged()); S.place('_land')
    if sc.waters: m = Mesh(); [m.poly('water', [(*p, z) for p in ring]) for ring, z, *c in sc.waters if not c]; S.piece('_water', m.merged()); S.place('_water')
    fire.draw(S.b, sc.fires, scene=S.s); lamps(S, fire.lights(sc.fires, outside=True)+sc.lights, scale=1.6*h['lamp'])
    size = tuple(int(v) for v in os.environ.get('SIZE', '1100x690').split('x')); print(sum(sc.pieces[r[0]].count for r in sc.refs), 'triangles', len(sc.refs), 'placed')
    for v in want: e, t, lens, *more = V[v]; S.shoot(Path(out)/f'{name}-{v}.jpg', e, t, lens, size=size, spp=int(os.environ.get('SPP', '14')), exposure=h['exposure']+sum(more))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
