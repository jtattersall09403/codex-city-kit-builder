"""python cities/show-red-clay/record.py [space ...]     Each space's record beside its furniture: room.json, furnish.json, solids.json; then the shared check says every fault in a few lines."""
import contextlib
import importlib
import io
import json
import math
import sys

from base import DEG, HERE, np
import goods
import insides
import takes
from stock import spin
check = importlib.import_module('furnish.check')
D = HERE/'draft'
F3 = lambda p: [round(float(v), 3) for v in p]


def solids_of(meshes):
    """Upright boxes and the slices of leaned solids: (middle, size, turn)."""
    out = []
    for m in meshes:
        out += [(b[:3], b[3:6], spin(b[6])) for b in m.boxes]
        for h in m.hulls:
            h = np.asarray(h, float); zs = np.unique(np.round(h[:, 2], 2)); lo, hi = h.min(0), h.max(0)
            if len(zs) <= 2 and len(h) >= 8:          # a prism or a leaned one: a few squares of its plan
                from scipy.spatial import ConvexHull
                import shapely
                g = shapely.Polygon(h[ConvexHull(h[:, :2]).vertices, :2]); q = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e = q[1]-q[0], q[2]-q[1]; w = [float(np.hypot(*v)) for v in e]
                if min(w) < .7: out.append(((*q.mean(0), (lo[2]+hi[2])/2), (w[0], w[1], hi[2]-lo[2]), spin(math.atan2(e[0][1], e[0][0])))); continue          # a piece of a wall, as it stands turned
                n = max(1, int(max(hi[:2]-lo[:2])/.8)); X = np.linspace(lo[0], hi[0], n+1); Y = np.linspace(lo[1], hi[1], n+1)
                for a, b in zip(X, X[1:]):
                    for c, d in zip(Y, Y[1:]):
                        q = g & shapely.box(a, c, b, d)
                        if q.area > .02: x0, y0, x1, y1 = q.bounds; out.append((((x0+x1)/2, (y0+y1)/2, (lo[2]+hi[2])/2), (x1-x0, y1-y0, hi[2]-lo[2]), np.eye(3)))
            else:          # a slope: slices across it, along the way it runs
                import shapely
                g = shapely.MultiPoint(h[:, :2]).minimum_rotated_rectangle
                if g.geom_type != 'Polygon': continue
                q = np.array(g.exterior.coords)[:4]; e = q[1]-q[0], q[2]-q[1]; c = q.mean(0)
                tilt = [abs(np.corrcoef((h[:, :2]-c) @ (v/np.linalg.norm(v)), h[:, 2])[0, 1]) if np.ptp(h[:, 2]) > 1e-6 else 0 for v in e]; v = e[int(np.argmax(tilt))]; a = math.atan2(v[1], v[0]); M = spin(a); H = (h-[*c, 0]) @ M; E = np.linspace(H[:, 0].min(), H[:, 0].max(), max(4, int(np.ptp(H[:, 0])/.15))+1)
                for lo_, hi_ in zip(E, E[1:]):
                    x = (lo_+hi_)/2; q = [p+(r-p)*(x-p[0])/(r[0]-p[0]) for i, p in enumerate(H) for r in H[i+1:] if (p[0]-x)*(r[0]-x) < 0]
                    if q: q0, q1 = np.min(q, 0), np.max(q, 0); q0[0], q1[0] = lo_, hi_; out.append((M @ ((q0+q1)/2)+[*c, 0], np.maximum(q1-q0, .01), M))
    return out


def write(folder, room, furnish, solids):
    folder.mkdir(parents=True, exist_ok=True); (folder/'room.json').write_text(json.dumps(room, indent=1)+chr(10)); check.write_solids(folder/'solids.json', solids); (folder/'furnish.json').write_text(json.dumps(furnish, indent=1)+chr(10)); say = io.StringIO()
    with contextlib.redirect_stdout(say):
        try: check.main([str(folder), '--plan', str(D/'maps'/f'{folder.name}.png')])
        except SystemExit as e: e.code and print(e)
    return say.getvalue().rstrip()


def room(name):
    s = insides.ALL[name](); s, P = insides.lifted(s, s.finish(s.tris)); W = goods.ROOMS[name]; lo, hi = (np.array(v) for v in zip(*[m.bounds() for m in P.values()])); lo, hi = lo.min(0), hi.max(0)
    door = s.doors[0]; turn = door['face']-math.pi/2; Z = [dict(zone='ABCDEFGHJ'[i], lo=F3((c[0]-r, c[1]-r, z)), hi=F3((c[0]+r, c[1]+r, z+2.6)), floor=round(math.pi*r*r*.92, 1), headroom=2.6) for i, (c, r, z, _) in enumerate(s.chambers)]
    for q, (_, _, z, g) in zip(Z, s.chambers):
        if g is not None: g = np.array(g); q.update(lo=F3((*g.min(0), z)), hi=F3((*g.max(0), z+3.4)), floor=round(float(np.prod(np.ptp(g, axis=0))), 1), headroom=3.4)
    q = np.array(door['inward']); Z.append(dict(zone='ABCDEFGHJKL'[len(Z)], lo=F3((*np.minimum(q[:2]-.8, q[:2]+(np.array(door['at'])-q)[:2]*.5), q[2])), hi=F3((*np.maximum(q[:2]+.8, q[:2]+(np.array(door['at'])-q)[:2]*.5), q[2]+2.6)), floor=2.5, headroom=2.4))
    sides = {k: v for k, v in dict(n=90, e=0, s=-90, w=180).items()}; del sides
    R = dict(ref_frame='metres-ccw', shell=name, slot=door['id'], title=W['title'], turn=0, turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y', about=W['about'], ambient=dict(up=[.05*getattr(s, 'ambient', .6)/.6]*3, down=[.03]*3, sides=[.04]*3), built={'by': W['by'], 'for': W['for'], 'holder': W['holder'], 'sleeps': len(W['lives'])},
             gives=W['gives'], lives=W['lives'], operator=W['holder'], arrival=[*F3(door['inward']), round(turn, 4)], doors=[dict(slot=d['id'], base='ARGRc'+d['key'], kind='entry', leaves=1, partner=d['id'].replace('/in', '/out'), position=[*F3(d['at']), round(d['face']-math.pi/2, 4)], arrival=[*F3(d['inward']), round(d['face']-math.pi/2, 4)], clear=d['clear']) for d in s.doors],
             bounds=dict(lo=F3(lo), hi=F3(hi)), zones=Z, checks={f'zone {z["zone"]}': F3((*((np.array(z['lo'])+z['hi'])/2)[:2]+W.get('off', (0, 0)), z['lo'][2])) for z in Z}, routes={}, views={k: [F3(v[0]), F3(v[1]), v[2]] for k, v in s.views.items()}, uses=[], serves=W['serves'], reserves=s.reserves+W.get('reserves', []), spots=s.spots+W.get('spots', []), held=W.get('held', []), walls=[], windows=[], plants=[], fires=s.fires, lights=s.lights, waters=s.waters, **({'water': round(max(w['z'] for w in s.waters), 3)} if s.waters else {}), people=W.get('people', []), faults=[])
    R['refs'] = [dict(id=f'red-clay/{name}/{k}', mesh='ARGRc'+k, type='STAT', slot=None, position=[0., 0., 0.], yaw=0., scale=1., section=f'red-clay/{name}') for k in P]+[dict(id=d['id'], mesh='ARGRc'+d['key'], type='DOOR', slot=d['id'], position=F3(d['at']), yaw=round(d['yaw'], 5), scale=1., section=f'red-clay/{name}') for d in s.doors]
    R['refs'] += [dict(id=f'red-clay/{name}/take-{i}', mesh='ARGRc'+k, type='MISC' if not k.startswith(('Bunch', 'Hung')) else 'FLOR', slot=None, position=F3(p), yaw=round(a, 4), scale=q, section=f'red-clay/{name}', item=takes.item(k)) for i, (k, p, a, q) in enumerate(getattr(s.m, 'take', ()))]          # what a player takes: one row a thing
    R['cost'] = dict(triangles=sum(m.count for m in P.values()), draws=sum(len(m.parts) for m in P.values()), solids=sum(len(m.boxes)+len(m.hulls) for m in P.values()))
    furnish = dict(room=name, kind=W['kind'], whose=W.get('whose', W['holder']), about=W['about'], things=W['things'], left_free=W.get('left_free', []), **({'fixed': W['fixed']} if W.get('fixed') else {})); S = solids_of(P.values()); print(f'== {name}:', R['cost'], len(S)); print(write(D/'rooms'/name, R, furnish, S))


if __name__ == '__main__':
    for n in sys.argv[1:] or goods.ROOMS: room(n)
