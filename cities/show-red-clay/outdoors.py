"""python cities/show-red-clay/outdoors.py     The yards, quays and markets of the four scenes: draft/outdoors/<space>/ and draft/spaces.json, each checked as a room is."""
import importlib
import json
import math
import sys

import shapely

from base import DEG, HERE, np
import freewall
import goods
import record
from stock import spin
U = 70
D = HERE/'draft'


def about(sc, c, r, z):
    """What is solid near a place, over its floor."""
    out = []
    for k, p, a, s in sc.refs:
        if k not in sc.pieces: continue
        for m, q, R in record.solids_of([sc.pieces[k]]):
            w = spin(a) @ np.asarray(m)*s+p
            if math.hypot(w[0]-c[0], w[1]-c[1]) < r+max(q[:2])/2 and z-1. < w[2]+q[2]/2 and w[2]-q[2]/2 < z+4: out.append((w-[0, 0, z], q, spin(a) @ np.asarray(R)))
    for x in np.arange(c[0]-r, c[0]+r+.1, 1.): out += [((x, y, -.05), (1., 1., .1), np.eye(3)) for y in np.arange(c[1]-r, c[1]+r+.1, 1.)]
    return out


def make(name, scenes):
    Y = goods.YARDS[name]; sc = scenes[Y['scene']]; z = Y['z']; (cx, cy), (hx, hy) = Y['at'], Y['half']; S = about(sc, Y['at'], math.hypot(hx, hy)+2, z); res, things = [], []
    T = [shapely.Point(x, y).buffer(r) for x, y, r in Y['keep']]+[shapely.LineString(Y['way']).buffer(.65)]; solid = shapely.union_all([shapely.Polygon([(np.asarray(m)+np.asarray(R) @ (i*q[0]/2, j*q[1]/2, 0))[:2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for m, q, R in S if m[2]+q[2]/2 > .15 and m[2]-q[2]/2 < 1.6])
    for id, (x, y, a), (w, d, h) in Y.get('built', ()): res.append(dict(role='top', id=id, position=[x, y, 0., round(a*DEG, 4)], extent=[w-.1, d-.1, h], built=True)); T.append(freewall.rect((x, y), a*DEG, w, d+1.6))
    for id, w, role, who, why, (x, y, a), k in Y['put']:
        ex = freewall.size(w); best = None
        for r in np.arange(0, 3.2, .2):          # as near as it can stand to where it is wanted, on free ground
            for t in np.arange(0, 360, 30) if r else (0,):
                p = (x+r*math.cos(t*DEG), y+r*math.sin(t*DEG)); g = freewall.rect(p, a*DEG, ex[0], ex[1], .8 if role == 'table' else .1)
                if not any(g.intersects(q) for q in T) and not g.buffer(.05).intersects(solid): best = p, g; break
            if best: break
        if not best: print(name, 'no ground for', id); continue
        T.append(best[1]); res.append(dict(role=role, id=id+'-spot', position=[round(best[0][0], 3), round(best[0][1], 3), 0., round(a*DEG, 4)], extent=[round(v, 3) for v in ex], built=False)); things.append(goods.box(id, w, 'stores', who, why, fills=id+'-spot') if 'barrel' in w else goods.it(id, w, role, who, why, fills=id+'-spot'))
    (x0, y0), (x1, y1) = Y['way']; t = math.atan2(-(x1-x0), y1-y0); arr = [round(x0+(x1-x0)*.35, 3), round(y0+(y1-y0)*.35, 3), 0., round(t, 4)]; o = sc.at
    zone = dict(zone='A', lo=[cx-hx, cy-hy, 0.], hi=[cx+hx, cy+hy, 3.6], floor=round(4*hx*hy, 1), headroom=3.); fires = [{**f, 'at': [*f['at'][:2], round(f['at'][2]-z, 3)], **({'light_at': [*f['light_at'][:2], round(f['light_at'][2]-z, 3)]} if 'light_at' in f else {})} for f in sc.fires if math.hypot(f['at'][0]-cx, f['at'][1]-cy) < math.hypot(hx, hy) and f['at'][2] < z+4]
    R = dict(shell=name, title=Y['name'], outdoors=True, about=Y['about'], world=[round(o[0]*U, 1), round(o[1]*U, 1), round(z*U, 1)], turn=0, operator=Y['whose'], arrival=arr, doors=[dict(slot='the way in', kind='way in', position=arr, arrival=arr)], checks={}, views={}, lights=[], fires=fires, reserves=res, zones=[zone], uses=[], serves=[], walls=[], built=dict(by='Argonian'), people=[dict(who=a, at=b, side=c, does=e) for a, b, c, e in Y['people']])
    F = dict(room=name, kind='works', whose=Y['whose'], about=Y['about'], things=things+Y['goods'], left_free=[dict(id='open', at='zone:A', why='people and carts cross it'), *[dict(id=q['id']+'-bare', at=q['id'], why='kept clear to work on') for q in things if q['role'] == 'table' and not any(g['put'].get('on') == q['id'] for g in Y['goods'])]], **({} if Y['goods'] else {'no_loose': 'open to the weather and to every passer: what is small is carried in at night'}))
    print('==', name, len(S)); print(record.write(D/'outdoors'/name, R, F, S)); w = lambda p, h=z: [round((p[0]+o[0])*U, 1), round((p[1]+o[1])*U, 1), round(h*U, 1)]
    return dict(id=name, name=Y['name'], use=Y['use'], **{'for': Y['about']}, holder=Y['whose'], ground=round(z*U, 1), outline=[w(p)[:2] for p in ((cx-hx, cy-hy), (cx+hx, cy-hy), (cx+hx, cy+hy), (cx-hx, cy+hy))], ways_in=[dict(at=w(Y['way'][0]), **{'from': 'the road'}, main=True)], ways=[dict(line=[w(p) for p in Y['way']], wide=1.2, **{'for': 'people'})], pitches=[dict(role='stall', at=w(p[:2]), turn=round(-p[2]*DEG, 4), size=[2.6, 1.8], trade='mixed', built=True) for _, p, _ in Y.get('built', ())], walls=[], edges=[], cover=[], seams=[], outside=True, serves=[], views=[dict(eye=w(Y['way'][0], z+1.7), target=w(Y['at'], z+1.))])


if __name__ == '__main__':
    names = sys.argv[1:] or list(goods.YARDS); scenes = {n: importlib.import_module(n).make() for n in {goods.YARDS[k]['scene'] for k in names}}; rows = [make(n, scenes) for n in names]
    if not sys.argv[1:]: (D/'spaces.json').write_text(json.dumps(dict(spaces=rows), indent=1)+'\n')
