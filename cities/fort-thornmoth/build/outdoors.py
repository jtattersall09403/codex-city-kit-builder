"""Each outdoor space in room form: draft/outdoors/<space>/room.json, furnish.json, solids.json. The rows come from yard.py; metres from the space's middle, axes the world's own.

    python outdoors.py      check every one, as the room checker does
"""
import json, math, shutil, sys
from collections import Counter
import numpy as np
import shapely as sh
from kit import *
import yard, hill
from lite import faces

OUT = SITE/'draft/outdoors'; U = 70.; TOPS = dict(CrateShut=(.74, .52, .52), CrateRope=(.3, .2, .6))


def solids(p, box):
    """The collision near a space as turned boxes: (middle, size, turn matrix)."""
    x0, y0, x1, y1 = box; out = []
    for n, at, yaw, sc, own in p.refs:
        m = p.pieces[n]; k = np.broadcast_to(sc, 3); c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        for b in m.boxes:
            q = R @ (np.array(b[:3])*k)+at; a = yaw+b[6]; r = max(b[3:5])*k.max()
            if x0-r < q[0] < x1+r and y0-r < q[1] < y1+r: ca, sa = math.cos(a), math.sin(a); out.append((q, np.array(b[3:6])*k, [[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.]]))
        for h in m.hulls:
            P = (np.asarray(h, float)*k) @ R.T+at; lo, hi = P.min(0), P.max(0)
            if hi[0] < x0 or lo[0] > x1 or hi[1] < y0 or lo[1] > y1 or hi[2]-lo[2] < .5: continue
            q = sh.MultiPoint(P[P[:, 2] > (lo[2]+hi[2])/2-.01][:, :2]).convex_hull
            if q.geom_type != 'Polygon': continue
            r = np.array(sh.minimum_rotated_rectangle(q).exterior.coords)[:4]; u, v = r[1]-r[0], r[3]-r[0]; w, d = np.hypot(*u), np.hypot(*v)
            if min(w, d) > .02: u, v = u/w, v/d; out.append((np.array([*(r[0]+u*w/2+v*d/2), (lo[2]+hi[2])/2]), np.array([w, d, hi[2]-lo[2]]), [[u[0], -u[1], 0], [u[1], u[0], 0], [0, 0, 1.]]))
    return out


def drawn(p): return np.concatenate([faces.world(p.pieces, p.refs, ('water',))[0], hill.landmesh().merged()['land'][0]])


def shell(T, g, c, k):
    """What is drawn round one space, for the checker: kept beside the build, never in the records."""
    B = np.array(g.bounds); b = (*(B[:2]-1.), *(B[2:]+1.)); near = (T[:, :, 0].max(1) > b[0]) & (T[:, :, 0].min(1) < b[2]) & (T[:, :, 1].max(1) > b[1]) & (T[:, :, 1].min(1) < b[3])
    w = WORK/'outdoors'/k; w.mkdir(parents=True, exist_ok=True); np.save(w/'shell.npy', (T[near]-c).astype('f4'))


def middle(g, lv): m = np.array(g.centroid.coords[0]); return np.array([*m, lv if lv is not None else float(hill.height(*m))+.02]).round(2)


def shells(p):
    """The shells alone, on a machine that has the records and not the build."""
    T = drawn(p); [shell(T, v[0], middle(v[0], v[1]), k) for k, v in yard.SPACES.items()]


def write(p, spots):
    from furnish.check import write_solids
    from furnish.put import table
    from records import ANCHOR, world
    digest = table()['digest']; shutil.rmtree(OUT, ignore_errors=True); n = Counter(); T = drawn(p)
    for k, (g, lv, use, why, holder, ways, free, about) in yard.SPACES.items():
        h = (lambda x, y: lv) if lv is not None else (lambda x, y: float(hill.height(x, y))+.02); c = middle(g, lv); rel = lambda q: [round(float(v), 3) for v in np.asarray(q, float)-c]; face = lambda a: round((a+math.pi) % math.tau, 4); res, things, people, use_ = [], [], [], Counter()
        def name(w): use_[w] += 1; return f"{w.replace(' ', '-').lower()}-{use_[w]}"
        for r in p.dressing[k]:
            if 'person' in r: people.append(dict(who=r['person'], position=[*rel(r['at']), face(r['yaw'])], does=r['does']))
            elif 'piece' in r:
                i = name(r['piece']); res.append(dict(role='stand', id=i+'-spot', position=[*rel(r['at']), face(r['yaw'])], extent=[round(r['size'][0], 3), round(r['size'][1], 3), round(r['high']+.05, 2)], built=False)); t = dict(id=i, piece=r['piece'], role=r['role'], put=dict(fills=i+'-spot'), user=r['user'], why=r['why']); r['role'] == 'container' and t.update(owner=r['user'], contents='food', lock=0); things.append(t); n['pieces'] += 1
                for s, w, goods, who, much, y in yard.GOODS: s == k and w == r['piece'] and things.append(dict(id=i+'-goods', role='goods', put=dict(on=i), goods=goods, owner=who, amount=much, why=y))
            else:
                n['wares'] += 1
                for s, w, goods, who, much, y in yard.GOODS:
                    if s == k and w == r['ware'] and not use_['top-'+w]: use_['top-'+w] += 1; i = name(w); a, b, z = TOPS[w]; res.append(dict(role='top', id=i, position=[*rel(np.array(r['at'])+[0, 0, z]), face(r['yaw'])], extent=[a, b, .5], built=True)); things.append(dict(id=i+'-goods', role='goods', put=dict(on=i), goods=goods, owner=who, amount=much, why=y)); n['goods'] += 1
        B = np.array(g.bounds); lo, hi = B[:2]-c[:2], B[2:]-c[:2]; doors = []
        for q, w in ways: q = np.array(rel((*q, h(*q)))); v = -q[:2]/(np.hypot(*q[:2])+1e-6); doors.append(dict(slot=w, kind='way in', position=[*q.tolist(), 0.], arrival=[*(q[:2]+v).round(3).tolist(), float(q[2]), 0.]))
        rec = dict(shell=k, title=why, outdoors=True, world=world(c), turn=0, turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y', operator=holder, arrival=doors[0]['arrival'], doors=doors, checks={s['id'].split('.')[1]: rel(s['metres']) for s in spots if g.buffer(.5).contains(sh.Point(s['metres'][:2])) and s['kind'] == 'stand' and abs(s['metres'][2]-c[2]) < 2}, views={}, lights=[], reserves=res, zones=[dict(zone='A', lo=[*lo.round(2).tolist(), 0.], hi=[*hi.round(2).tolist(), 4.], floor=round(g.area, 1), headroom=4.)], uses=[], serves=[], walls=[], people=people)
        F = dict(room=k, about=about, table=digest, things=things, left_free=[dict(id='open', at='zone:A', why=free), *[dict(id=t['id']+'-top', at=t['id'], why='its weapons are its own') for t in things if t.get('piece') == 'weapon rack']]); f = OUT/k; f.mkdir(parents=True); (f/'room.json').write_text(json.dumps(rec, indent=1)+'\n'); (f/'furnish.json').write_text(json.dumps(F, indent=1)+'\n'); b = (*(B[:2]-1.), *(B[2:]+1.)); shell(T, g, c, k)
        X, Y = np.meshgrid(np.arange(lo[0]+.25, hi[0], .5), np.arange(lo[1]+.25, hi[1], .5)); ok = sh.contains_xy(g, X+c[0], Y+c[1]); tiles = [(np.array([x, y, h(x+c[0], y+c[1])-c[2]-.05]), (.5, .5, .1), np.eye(3)) for x, y in zip(X[ok], Y[ok])]; write_solids(f/'solids.json', tiles+[(q-c, s, R) for q, s, R in solids(p, b)]); n['spaces'] += 1; n['people'] += len(people)
    return dict(n)


def said(p):
    """What stands in each space of ours and of the game's, for a reader of the whole."""
    return dict(about='The rows of draft/outdoors say where each stands; this says what each space is for and who keeps it.', spaces=[dict(space=k, holder=v[4], why=v[7], left_free=v[6], built=sorted({r['ware'] for r in p.dressing[k] if 'ware' in r}), held=[r['piece'] for r in p.dressing[k] if 'piece' in r], people=[r['person'] for r in p.dressing[k] if 'person' in r]) for k, v in yard.SPACES.items()])


if __name__ == '__main__':
    from furnish.check import check, read_solids
    tot = Counter()
    for f in sorted(OUT.iterdir()):
        F = json.loads((f/'furnish.json').read_text()); bad, room = check(json.loads((f/'room.json').read_text()), F, read_solids(f/'solids.json'), drawn=np.load(WORK/'outdoors'/f.name/'shell.npy')); (f/'furnish.json').write_text(json.dumps(F, indent=1)+'\n')
        for i, w in bad:
            if i == 'room' and any(q in w for q in ('bare', 'blank', 'dark at night')): tot['asked of rooms only'] += 1; continue
            tot['faults'] += 1; print(f.name, i, w)
        tot['placed'] += len(room.things)
    print(dict(tot))
