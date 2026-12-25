"""Write each dressed space as a folder the game project takes in: draft/outdoors/<space>/room.json, furnish.json, solids.json.

The form is docs/furnish-while-building.md with the four extra things of docs/spaces-for-dressing.md. Everything here is worked out from what dress.py
placed: the loose goods lie on our counters and crates (reserves of the role `top`), and the game's own benches, barrels and tables fill the ground kept
for them. Metres from the space's middle; the axes are the world's own. `shell.npy`, the drawn triangles for the check, is left in work/ and not committed.
"""
import json, math, shutil
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import Polygon
import dress
from ground import SITE
from lite import faces

OUT = SITE/'draft/outdoors'; U = 70.
ROLE = {'bench': 'seat', 'back bench': 'seat', 'small table': 'table', 'store barrel': 'container', 'tall jar': 'store', 'firewood': 'store', 'wide basket': 'store', 'deep basket': 'store', 'fish frame': 'store', 'hide frame': 'store', 'leaf tray': 'store', 'fish basket': 'store', 'net basket': 'store', 'grindstone': 'station'}
WHY = {'bench': 'somewhere to sit and wait', 'back bench': 'a seat out of the way, its back to the wall', 'store barrel': 'what they use through the day, kept by them', 'tall jar': 'water or oil, by the wall', 'firewood': 'fuel for tonight', 'deep basket': 'the day\'s picking, set down by the wall', 'wide basket': 'for carrying', 'fish frame': 'the catch drying', 'hide frame': 'a hide stretched to dry', 'fish basket': 'this morning\'s catch', 'net basket': 'nets put away', 'grindstone': 'edges are kept here'}
ON = {'shelf': ('for sale', 'some', 'shown on the steps outside the door'), 'crates': ('stores', 'some', 'left on the crate while the rest is carried'), 'cargo': ('stores', 'few', 'come off the boat with the rest'), 'rugs': ('for sale', 'some', 'laid out on the mat to be looked at')}


def solids(p, box, land):
    """The collision near a space as turned boxes, and the ground under it as thin tiles: (middle, size, turn matrix)."""
    x0, y0, x1, y1 = box; out = []
    for n, at, yaw, sc, own in p.refs:
        m = p.pieces[n]; k = np.broadcast_to(sc, 3); c, s = math.cos(yaw), math.sin(yaw); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        if n.startswith(('Pave', 'Dress_')): continue
        for b in m.boxes:
            q = R @ (np.array(b[:3])*k)+at; a = yaw+b[6]; r = max(b[3:5])*k.max()
            if x0-r < q[0] < x1+r and y0-r < q[1] < y1+r: ca, sa = math.cos(a), math.sin(a); out.append((q, np.array(b[3:6])*k, [[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.]]))
        for h in m.hulls:
            P = (np.asarray(h, float)*k) @ R.T+at; lo, hi = P.min(0), P.max(0)
            if hi[0] < x0 or lo[0] > x1 or hi[1] < y0 or lo[1] > y1 or hi[2]-lo[2] < .5: continue
            up = P[P[:, 2] > (lo[2]+hi[2])/2-.01]; q = sh.MultiPoint(up[:, :2]).convex_hull          # a leaning wall by its upper half, so that its foot is not drawn too thick
            if q.geom_type != 'Polygon': continue
            r = np.array(sh.minimum_rotated_rectangle(q).exterior.coords)[:4]; u, v = r[1]-r[0], r[3]-r[0]; w, d = np.hypot(*u), np.hypot(*v)
            if min(w, d) < .02: continue
            u, v = u/w, v/d; R_ = [[u[0], -u[1], 0], [u[1], u[0], 0], [0, 0, 1.]]; tall = hi[2]-lo[2]; mid = (lo[2]+hi[2])/2; k_ = 1 if q.area > .97*w*d else max(2, math.ceil(w/.5)); e = np.linspace(0, w, k_+1)
            for s0, s1 in zip(e, e[1:]):                             # one box where it is square; else strips, each no wider than the shape is there
                cut = [sh.intersection(q, sh.LineString([r[0]+u*s-v, r[0]+u*s+v*(d+1)])) for s in ((s0, s1) if k_ > 1 else ())]; t = [np.sort((sh.get_coordinates(c)-r[0]) @ v)[[0, -1]] if not c.is_empty else (0, 0) for c in cut] or [(0, d)]; t0, t1 = max(z[0] for z in t), min(z[1] for z in t)
                if t1-t0 > .05: out.append((np.array([*(r[0]+u*(s0+s1)/2+v*(t0+t1)/2), mid]), np.array([s1-s0, t1-t0, tall]), R_))
    return out


def write(p, spaces, spots, anchor):
    """Every space with something loose in it. Returns the counts."""
    import sys; sys.path.insert(0, str(SITE.parents[1]/'kits/core')); from furnish.check import write_solids
    from furnish.put import table
    digest = table()['digest']; shutil.rmtree(OUT, ignore_errors=True); mine = {}; n = dict(spaces=0, goods=0, pieces=0, people=0); import scene; T, _ = faces.world(p.pieces, p.refs, ('water',)); T = np.concatenate([T, scene.landmesh().merged()['land'][0]]); work = SITE.parents[1]/'work/Thorn/outdoors'
    for r in p.dressing: mine.setdefault(r['space'], []).append(r)
    for row in spaces:
        k = row['id']; rows = [r for r in mine.get(k, []) if 'free' in r or 'piece' in r]
        if not rows: continue
        g = np.array(row['outline'], float)[:, :2]; g = (g-anchor[:2])/U; poly = Polygon(g).buffer(0); c = np.array([*poly.centroid.coords[0], row['ground']/U]).round(2); book = dress.BOOK['spaces'][k]; rel = lambda q: [round(float(v), 3) for v in np.asarray(q, float)-c]; inn = lambda q: rel((np.array(q, float)-[*anchor[:2], 0])/U)
        res, things, people = [], [], []; use = {}
        def name(w): use[w] = use.get(w, 0)+1; return f'{w}-{use[w]}'
        for r in rows:
            who = r['holder']
            if 'free' in r:
                stall = r['set'].startswith('stall:'); i = name('stall' if stall else r['set']); x, y, z, a, w, d = r['free']; res.append(dict(role='top', id=i, position=[*rel((x, y, z)), round((a+math.pi) % math.tau, 4)], extent=[round(w, 3), round(d, 3), .5], built=True))
                kind, much, why = (r['goods']['goods'], r['goods']['amount'], 'what lies ready to hand on the counter: '+r['goods']['of']) if stall else ON[r['set']]; who = r['goods']['owner'] if stall else who; things.append(dict(id=i+'-goods', role='goods', put=dict(on=i), goods=kind, owner=who, amount=much, why=why)); n['goods'] += 1
                for j, (x, y, z, a, w, d) in enumerate(r.get('tiers', ())): b = f'{i}-tier{j+1}'; res.append(dict(role='top', id=b, position=[*rel((x, y, z)), round((a+math.pi) % math.tau, 4)], extent=[round(w, 3), round(d, 3), .22 if j == 0 else .5], built=True)); things.append(dict(id=b+'-goods', role='goods', put=dict(on=b), goods=kind, owner=who, amount='some', why='the show behind the seller')); n['goods'] += 1
                if stall: people.append({'who': who, 'at': i+'-goods', 'side': 'back', 'does': 'cooks and sells' if r['set'].endswith('cook') else 'sells'}); n['people'] += 1
            else:
                i = name(r['piece'].replace(' ', '-')); a = r['yaw']; o = np.array([math.sin(a), -math.cos(a)]); q = np.array(r['at'], float); w, d = r['size']; tab = r['piece'] == 'small table'
                if tab: q[:2] -= o*.275; d -= .55
                res.append(dict(role='stand', id=i+'-spot', position=[*rel(q), round((a+math.pi) % math.tau, 4)], extent=[w, d, 1.1], built=False)); t = dict(id=i, piece=r['piece'], role=ROLE[r['piece']], put=dict(fills=i+'-spot'), user=who, why=WHY.get(r['piece'], 'where the reckoning is done')); n['pieces'] += 1
                if t['role'] == 'container': t.update(owner=who, contents='food', lock=0)
                things.append(t)
                if tab:
                    eat = 'eating outside' in book['held'] and "clerk's table" not in book['held']; things += [dict(id=i+'-stool', piece='stool', role='seat', put=dict(at=i, side='front'), user=who, why='whoever works at the table'), dict(id=i+'-goods', role='goods', put=dict(on=i), goods='kitchen' if eat else 'papers', owner=who, amount='some', why='a meal in the open' if eat else 'the day\'s counting')]; n['goods'] += 1; n['pieces'] += 1
                    people.append({'who': who, 'at': i+'-stool', 'side': 'front', 'does': 'eats' if eat else 'writes'}); n['people'] += 1
        B_ = np.array(poly.bounds); lo, hi = B_[:2]-c[:2], B_[2:]-c[:2]; ways = row.get('ways_in') or []; doors = []
        for w in ways:
            q = np.array(inn(w['at'])); v = -q[:2]/(np.hypot(*q[:2])+1e-6); doors.append(dict(slot=w.get('from', 'way'), kind='way in', position=[*q.round(3).tolist(), 0.], arrival=[*(q[:2]+v).round(3).tolist(), float(q[2]), 0.]))
        rec = dict(shell=k, title=row.get('name', k), outdoors=True, world=[round(float(v), 2) for v in (*(c[:2]*U+anchor[:2]), c[2]*U)], turn=0, turns='counter-clockwise seen from above, radians; a turned thing looks along its own +y', operator=book['holder'], arrival=doors[0]['arrival'] if doors else [0, 0, 0, 0], doors=doors,
                   checks={s['id'].split('.')[1]: rel(s['metres']) for s in spots if poly.buffer(.5).contains(sh.Point(s['metres'][:2])) and s['kind'] in ('stand', 'sit')}, views={}, lights=[], reserves=res, zones=[dict(zone='A', lo=[*lo.round(2).tolist(), 0.], hi=[*hi.round(2).tolist(), 4.], floor=round(poly.area, 1), headroom=4.)], uses=[], serves=[], walls=[], people=people)
        F = dict(room=k, about=book['why'], table=digest, things=things, left_free=[dict(id='open', at='zone:A', why=book.get('left_free', 'people cross here'))]); f = OUT/k; f.mkdir(parents=True, exist_ok=True)
        (f/'room.json').write_text(json.dumps(rec, indent=1)+'\n'); (f/'furnish.json').write_text(json.dumps(F, indent=1)+'\n'); b = (*(B_[:2]-1.), *(B_[2:]+1.))
        near = (T[:, :, 0].max(1) > b[0]) & (T[:, :, 0].min(1) < b[2]) & (T[:, :, 1].max(1) > b[1]) & (T[:, :, 1].min(1) < b[3]); S = (T[near]-c).astype('f4'); w = work/k; w.mkdir(parents=True, exist_ok=True); np.save(w/'shell.npy', S)
        E = faces._scene(S); X, Y = np.meshgrid(np.arange(lo[0]+.25, hi[0], .5), np.arange(lo[1]+.25, hi[1], .5)); ok = sh.contains_xy(poly, X+c[0], Y+c[1]); O = np.column_stack((X[ok], Y[ok], np.full(ok.sum(), 0.)))
        O[:, 2] = [float(dress.plan.street_level(x+c[0], y+c[1]))-c[2]+1.2 if k in dress.district()['spaces'] else 1.2 for x, y in O[:, :2]]; D = np.broadcast_to(np.array([0, 0, -1], 'f4'), O.shape).copy(); z = np.min([O[:, 2]-E.run((O+[i, j, 0]).astype('f4'), D, query='DISTANCE') for i, j in ((0, 0), (.24, .24), (-.24, .24), (.24, -.24), (-.24, -.24))], 0)
        tiles = [(np.array([x, y, h-.05]), (.5, .5, .1), np.eye(3)) for (x, y, _), h in zip(O, z) if abs(h) < 9]; write_solids(f/'solids.json', tiles+[(q-c, s, R) for q, s, R in solids(p, b, None)]); n['spaces'] += 1
    return n


if __name__ == '__main__':
    import sys; from collections import Counter; sys.path.insert(0, str(SITE.parents[1]/'kits/core')); from furnish.check import check, read_solids; tot = Counter(); show = Counter()
    for f in sorted(OUT.iterdir()):
        S = np.load(SITE.parents[1]/'work/Thorn/outdoors'/f.name/'shell.npy'); F = json.loads((f/'furnish.json').read_text()); bad, room = check(json.loads((f/'room.json').read_text()), F, read_solids(f/'solids.json'), drawn=S); (f/'furnish.json').write_text(json.dumps(F, indent=1)+'\n')
        for i, w in bad:
            if i == 'room' and 'bare' in w or 'blank' in w or 'dark at night' in w: tot['asked of rooms only'] += 1; continue
            tot['faults'] += 1; print(f.name, i, w)
        tot['placed'] += len(room.things)
    print(dict(tot))
