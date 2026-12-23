"""Eye-height pictures of named spaces, each from its longest clear way in: tour.py TAG SPACE... -> one contact sheet."""
import json, os, sys
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Point, Polygon, shape
import scene, skins, plan
from lite import faces as back


def eyes(d, p, keep=()):
    """{space: (eye, aim)}: stand at one end of the space's longest free line and look along it."""
    solid = sh.union_all([shape(q['footprint']) for q in d['plots'].values()]+[shape(d['wall'])]+[Polygon([e['a'][:2] for e in l['edges']]) for b in plan.buildings().values() for l in b['lots']]+[Point(*r[1][:2]).buffer(3.4 if r[0].startswith('Stall') else 9. if r[0] == 'GreatGate' else 1.5) for r in p.refs if r[0].startswith(('Stall', 'Tree', 'Shrub', 'Bloom', 'Pot', 'Stele', 'Well', 'GreatGate', 'Bench', 'LampPost', 'FireBowl', 'Pergola', 'Pavilion', 'Crane', 'Planter', 'Pot'))]); free = sh.union_all([shape(s['footprint']).buffer(.1) for s in d['spaces'].values()]).buffer(-.85); sh.prepare(free); out = {}; r = np.random.default_rng(2)
    T = np.concatenate([p.pieces[r[0]].parts and back._put(q[0], r) for r in p.refs for k_, rows in p.pieces[r[0]].parts.items() if k_ not in ('leaf', 'cloth') for q in rows]); S = back._scene(T)
    def seen(P):          # an eye that meets the backs of things stands inside a wall, not in a street
        e = np.column_stack((P, plan.street_level(*P.T)+1.7)); ok = back.clear(S, T, e); ok = np.array([(np.abs(ok-q).sum(1) < 1e-9).any() if len(ok) else False for q in e]); t = np.arange(12)*np.pi/6
        for z in (0., -.6): O = np.repeat(e+[0, 0, z], 12, 0).astype('f4'); D = np.tile(np.column_stack((np.cos(t), np.sin(t), 0*t)), (len(e), 1)).astype('f4'); ok &= S.run(O, D, query='DISTANCE').reshape(-1, 12).min(1) > .75          # room to stand: no bowl or post at the elbow
        return ok
    def reach(o, u):          # metres to the first thing ahead and to each side, measured on the real triangles
        D = np.array([[np.cos(np.arctan2(u[1], u[0])+w), np.sin(np.arctan2(u[1], u[0])+w), 0] for w in (0, -.55, .55)], 'f4'); O = np.repeat([[*o, float(plan.street_level(*o))+1.7]], 3, 0).astype('f4'); h = S.run(O, D, query='DISTANCE'); return np.minimum(h, 42)
    for k, s in d['spaces'].items():
        if keep and k not in keep: continue
        g = shape(s['footprint']).buffer(-.6)
        if g.is_empty: continue
        a, b, c, e = g.bounds; P = r.uniform((a, b), (c, e), (400, 2)); P = P[sh.contains_xy(g, *P.T)][:60]; P = P[seen(P)] if len(P) else P; best = (0, None)
        for o in P:
            for t in np.arange(16)*np.pi/8:
                u = np.array([np.cos(t), np.sin(t)]); l = LineString([o, o+u*42]) & free; l = next((q for q in sh.get_parts(l) if q.distance(Point(o)) < .01), None)
                if l is None: continue
                v = min(l.length, 42); q = reach(o, u) if v+12 > best[0] else (0, 0, 0); v = min(v, q[0])+3*min(4., q[1], q[2])
                if v > best[0]: best = (v, o, u)
        if best[1] is not None: o, u = best[1:]; z = float(plan.street_level(*o)); q = o+u*min(max(best[0]-12, 5), 16); out[k] = ((*o, z+1.7), (*q, max(float(plan.street_level(*q)), z)+3.2))
    return out


if __name__ == '__main__':
    big = 2 if '--big' in sys.argv else 1; tag, *names = [q for q in sys.argv[1:] if q not in ('--big', '--kept')]; p = scene.kept() if '--kept' in sys.argv else scene.assemble(); E = eyes(scene.district(), p, names); W = str(scene.SITE.parents[1]/'work/Thorn'); f = [f'{W}/shots/t_{n}.jpg' for n in names]
    scene.show(p, [dict(name='t_'+n, eye=E[n][0], aim=E[n][1], lens=22) for n in names], W+'/shots', W+'/maps', size=(640*big, 400*big), spp=5+3*big)
    from PIL import Image, ImageDraw; c = 3; I = Image.new('RGB', (c*644, -(-len(f)//c)*404))
    for i, q in enumerate(f): I.paste(Image.open(q).resize((640, 400)), (i % c*644, i//c*404)); ImageDraw.Draw(I).text((i % c*644+8, i//c*404+6), names[i], fill=(255, 255, 255))
    I.save(f'{W}/shots/tour{tag}.jpg', quality=88)
