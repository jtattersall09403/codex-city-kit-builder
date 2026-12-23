"""Assemble the place: {piece: Mesh} and placements (piece, position, yaw, scale, owner). One pass, seconds."""
import json, math, sys, time
import numpy as np
import shapely as sh
from shapely.geometry import shape
import skins, plan, shell, streets, walls
from lite.mesh import Mesh
from ground import G, district, relief, field, SITE

UNIT = 70.


class Place:
    def __init__(self): self.pieces = {}; self.refs = []
    def piece(self, name, m): self.pieces[name] = m
    def put(self, name, at=(0, 0, 0), yaw=0., scale=1., owner=''): self.refs.append((name, tuple(map(float, at)), float(yaw), scale if np.ndim(scale) == 0 else tuple(map(float, scale)), owner))
    def world(self, name, m, owner=''):
        """A one-off mass authored in city metres: re-centre it so its file is local."""
        lo, hi = m.bounds(); c = np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]).round(2); q = Mesh().add(m, -c); self.piece(name, q); self.put(name, c, 0., 1., owner)


def land():
    """LAND as the game will hold it: the 128-unit grid, streets' ground sunk under the paving."""
    r = relief(); X, Y = np.meshgrid(r.east, r.north); z = r.z/70.; main = field()[3]
    inside = sh.contains_xy(main.buffer(-.9), X, Y); z = np.where(inside, G(X, Y)-.35, z)
    isl = sh.union_all([shape(s['footprint']) for k, s in district()['spaces'].items() if shape(s['footprint']).centroid.x > 20]+[shape(p['footprint']) for p in district()['plots'].values() if shape(p['footprint']).centroid.x > 20]).buffer(-1.5)
    z = np.where(sh.contains_xy(isl, X, Y), 2.1, z); return r.east, r.north, z


def landmesh():
    x, y, z = land(); m = Mesh(); X, Y = np.meshgrid(x, y); P = np.stack([X, Y, z], -1); m.grid('land', P, P[..., :2]/6., 1., True, True)
    w = 900.; m.quad('water', (-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)); return m


def assemble(coarse=False):
    p = Place(); t = time.time(); hang = []
    for b in plan.buildings().values():
        for l in b['lots']:
            if b['kind'] in ('house', 'stilt') or coarse:
                m, h = shell.shell(l if b['kind'] in ('house', 'stilt') else dict(l, roof='flat'), coarse); p.world('House_'+l['id'].replace('.', '_'), m, l['id']); hang += [dict(q, owner=l['id']) for q in h]
    o, h = streets.build(); hang += h
    for k, m in o.items(): p.world(k, m, 'streets')
    o, r = walls.build()
    for k, m in o.items(): p.world(k, m, 'curtain') if k.startswith('Curtain') else p.piece(k, m)
    for a in r: p.put(*a, owner='curtain')
    p.hang = hang
    p.refs = [x for x in p.refs if x[0] in p.pieces]
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


VIEWS = dict(
    Overview=dict(eye=(-52, -262, 98), aim=(-68, -82, 6), lens=34), Island=dict(eye=(96, -170, 40), aim=(-40, -80, 8), lens=30),
    West=dict(eye=(-300, -150, 42), aim=(-120, -80, 8), lens=30), Market=dict(eye=(-70, -114, 4.1), aim=(-60, -60, 13), lens=24),
    Merchants=dict(eye=(-108, -118, 5.2), aim=(-86, -96, 6), lens=24), Climb=dict(eye=(-61, -108, 4.1), aim=(-61, -50, 21), lens=26))


def show(p, views, out, maps=None, grey=False, size=(1500, 940), spp=20, tag=''):
    from lite.show import Stage
    s = Stage(skins.SKINS, skins.CUTOUT, maps, grey=grey); s.piece('Land', landmesh().merged()); s.place('Land'); used = {r[0] for r in p.refs}
    for k in used:
        g = p.pieces[k].merged()
        if g: s.piece(k, g)
    for k, at, yaw, sc, _ in p.refs:
        if k in s.data: s.place(k, at, yaw, sc)
    for v in views: q = dict(VIEWS[v]) if isinstance(v, str) else dict(v); name = q.pop('name', v if isinstance(v, str) else 'view'); s.shoot(f'{out}/{name}{tag}.jpg', size=size, spp=spp, **q)


if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(); a.add_argument('views', nargs='*'); a.add_argument('--coarse', action='store_true'); a.add_argument('--grey', action='store_true'); a.add_argument('--out', default='/tmp/thorn'); a.add_argument('--maps'); a.add_argument('--spp', type=int, default=16); a.add_argument('--size', default='1500x940'); a.add_argument('--tag', default=''); a = a.parse_args()
    show(assemble(a.coarse), a.views or ['Overview'], a.out, a.maps, a.grey, tuple(map(int, a.size.split('x'))), a.spp, a.tag)
