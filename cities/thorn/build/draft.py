"""The hand-over to skyrim-argonia: draft records, land, spaces and far cuts. Records are committed; models are not.

draft.py [--models]   records to cities/thorn/draft; with --models also NIF and DDS to work/Thorn/Data.
"""
import argparse, hashlib, json, math, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, shape
import skins, coarse, harbour, paddies, plan, scene, dress, signs, uses
from ground import G, SITE, district, relief
from lite.mesh import Mesh

PRE = 'ARGTho'; U = 70.; CELL = 4096; OUT = SITE/'draft'; WORK = SITE.parents[1]/'work/Thorn'
ANCHOR = np.array(json.loads((SITE/'terrain/trial.json').read_text())['anchor_units'])
STAND_IN = ('Hist',)


def world(p): p = np.asarray(p, float); return [round(float(p[0]*U+ANCHOR[0]), 2), round(float(p[1]*U+ANCHOR[1]), 2), *( [round(float(p[2]*U), 2)] if len(p) > 2 else [])]
def turn(yaw): return round(float(-yaw % math.tau), 5)     # Skyrim turns clockwise seen from above
def cell(p): return [math.floor(p[0]/CELL), math.floor(p[1]/CELL)]
def wid(*a): return 'thorn-'+hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest()[:14]


def even(p):
    """Skyrim scales a placed thing evenly, so an uneven one becomes a model of its own size."""
    out = []; made = {}
    for name, at, yaw, sc, own in p.refs:
        if np.ndim(sc):
            sc = tuple(round(float(v)*20)/20 for v in sc); k = name+''.join(f'_{round(v*100)}' for v in (sc[0], sc[2]))
            if k not in p.pieces: p.pieces[k] = Mesh().add(p.pieces[name], (0, 0, 0), 0., sc)
            name, sc = k, 1.
        out.append((name, at, yaw, sc, own))
    p.refs = out


def save(name, rows):
    f = OUT/name; f.write_text(''.join(json.dumps(r, separators=(',', ':'))+'\n' for r in rows) if name.endswith('l') else json.dumps(rows, indent=1)+'\n')


def records(p):
    even(p); B = plan.city(); door = {}; home = {}
    for b in B.values():
        for l in b['lots']:
            home[l['id']] = b['id']
            for d in l['doors']: door[d['id']] = (b['id'], l['id'])
    door['SaltriceQueen.door'] = ('SaltriceQueen', 'SaltriceQueen.0')
    bases = {}; refs = []; doors = []; seen = Counter()
    for r in sorted(p.refs, key=lambda r: (r[4], r[0], r[1])):
        name, at, yaw, sc, own = r
        if name in STAND_IN: continue
        slot = own.split('|')[1] if '|' in own else None; k = (own, name); seen[k] += 1; key = PRE+name; pos = world(at); one = p.pieces[name]; lo, hi = one.bounds(); leaf = name.startswith(('Door', 'Gate')) and slot
        bases[key] = dict(edid=key, sig='DOOR' if leaf else 'STAT', model=f'Argonia\\Thorn\\{key}.nif', obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)])
        i = wid('door', slot) if leaf else wid(own, name, seen[k]); row = dict(id=i, key=key, pos=pos, turn=turn(yaw), scale=round(float(sc), 3), cell=cell(pos), section=own.split('|')[0]); refs.append(row)
        if leaf: b, l = door.get(slot, (None, None)); doors.append(dict(slot=slot, id=i, building=b, lot=l, kind='entry' if b else 'swing', role='entry' if b else 'gate', pos=pos, turn=turn(yaw), cell=cell(pos), key=key))
    return bases, refs, doors


def land():
    """Height patch in the game's own grid: 128 units, rows from the north, 8-unit steps, with a soft outer edge."""
    x, y, z = scene.land(); wx, wy = x*U+ANCHOR[0], y*U+ANCHOR[1]; h = np.round(z*U/8)*8; base = relief().z; d = np.abs(h-base) > 4; from_edge = np.minimum.reduce(np.meshgrid(np.r_[0:len(x)], np.r_[0:len(y)])+np.meshgrid(np.r_[len(x)-1:-1:-1], np.r_[len(y)-1:-1:-1]))
    from scipy.ndimage import distance_transform_edt
    w = np.clip(1-(distance_transform_edt(~d)-2)/8, 0, 1)*np.clip(from_edge/8, 0, 1); a, b = np.abs(np.diff(h, axis=0)).max(), np.abs(np.diff(h, axis=1)).max(); np.savez_compressed(OUT/'land.npz', z=h.astype('f4'), weight=w.astype('f4'), x=np.round(wx, 2), y=np.round(wy, 2))
    t = json.loads((SITE/'terrain/trial.json').read_text()); return dict(changed=int(d.sum()), steepest_step=float(max(a, b)), limit=1016., cut_from=dict(source=t['source'], sample_sha256=t['sample_sha256']))


def paint():
    """Ground texture strokes by symbolic name; the intake names the held land texture."""
    rows = []; add = lambda g, kind, why, edge=1.5: rows.extend(dict(polygon=[world(q) for q in np.array(sh.orient_polygons(v).exterior.coords)[:-1]], ground=kind, edge=edge, grass=False, why=why) for v in sh.get_parts(g) if v.geom_type == 'Polygon' and v.area > 2)
    add(scene.field()[3].simplify(.5), 'packed earth', 'under the city paving'); add(paddies.roads().simplify(.5), 'cart road', 'the toll road and the south road'); r_ = np.random.default_rng(3); [add(Polygon([(x+(r+r_.uniform(-.7, .7))*math.cos(a), y+(r+r_.uniform(-.7, .7))*math.sin(a)) for a in np.linspace(0, math.tau, 15)[:-1]]), 'trodden earth', w, .9) for x, y, r, w in ((*uses.SHELTER[:2], 3.7, 'worn bare under the shelter and before it'), (-84.8, -164.6, 2.6, 'the way from the road to the shelter'))]
    [add(q, 'flooded mud', f'rice bed, {c}', .5) for q, _, c in scene.rice()]; [add(q.buffer(2.2).difference(q), 'wet bank', 'rice bank', .8) for q, _, _ in scene.rice()]; return rows


ROLE = dict(Market=('market', 'the market about the stele', 'Vicecanons'), Hearing=('court', 'public release and disputes', 'Vicecanons'), Cistern=('court', 'water, and rest beside it', 'the water carriers'), NineCourt=('shrine', 'imperial worship', 'the Nine'), SmithYard=('yard', 'the smith', 'the smith'), ShrineCourt=('shrine', 'Velothi rites about the pool', 'the shrines'), WeighYard=('yard', 'weighing grain', 'the grain porters'), GrainYard=('yard', 'grain in and out of the granary', 'the grain porters'), StoneQuay=('quay', "the stone market's landing", 'the stone market'), ShipQuay=('quay', 'ships and cargo', 'the ship masters'), Arrival=('quay', 'boatman and wagons', 'the boatman'), HideYard=('yard', 'tanning', 'the tanners'), Coldbrine=('gate', 'field wagons in and out', 'the gate watch'), WaterGate=('gate', 'the quay gate', 'the gate watch'), SaltCourt=('court', 'the salt exchange', 'the salt traders'), Petitioners=('street', 'scriveners and petitioners', 'the scriveners'))


def spaces(p, B):
    """What each open space offers to be dressed with (docs/spaces-for-dressing.md)."""
    d = district(); out = []; stalls = defaultdict(list)
    polys = {k: shape(s['footprint']) for k, s in d['spaces'].items()}; joined = lambda a, b: polys[a].buffer(.25).intersection(polys[b].buffer(.25)); lv = lambda q: float(plan.street_level(*q))
    for n, at, yaw, sc, own in p.refs:
        if n.startswith('Stall'): stalls[min(polys, key=lambda k: polys[k].distance(sh.Point(at[:2])))].append((n, at, yaw))
    for k, g in polys.items():
        use, why, holder = ROLE.get(k, ('street', d['spaces'][k].get('focus', ''), 'the ward')); c = np.array(g.representative_point().coords[0]); ways_in = []; ring = sh.orient_polygons(g if g.geom_type == 'Polygon' else max(sh.get_parts(g), key=lambda q: q.area))
        for o in polys:
            if o == k: continue
            j = joined(k, o)
            if j.is_empty or j.area < .35: continue
            q = np.array(j.centroid.coords[0]); ways_in.append(dict(at=world([*q, lv(q)]), **{'from': o}, main=j.area > 1.6))
        gate = min(((np.hypot(*(np.array(v)-c)), n, v) for n, v in d['gates'].items()), default=None)
        if k in ('Coldbrine', 'FortRoad', 'WaterGate'): n = dict(Coldbrine='Coldbrine', FortRoad='West', WaterGate='Quay')[k]; q = np.array(d['gates'][n]); ways_in.append(dict(at=world([*q, lv(q)]), **{'from': 'outside the '+n+' gate'}, main=True))
        walls = []
        for b in B.values():
            for l in b['lots']:
                for i, e in enumerate(l['edges']):
                    if e['faces'] != k or e['length'] < 1.: continue
                    A, E = np.array(e['a']), np.array(e['b']); ds = [x for x in l['doors'] if x['edge'] == i]; cuts = [0.]
                    for x in ds: cuts += [x['t']-(x['width']/2+.3)/e['length'], x['t']+(x['width']/2+.3)/e['length']]
                    cuts.append(1.)
                    for s, t in zip(cuts[::2], cuts[1::2]):
                        if (t-s)*e['length'] >= 1.: walls.append(dict(a=world(A+(E-A)*s), b=world(A+(E-A)*t), ground=round(float(np.mean(e['ground']))*U, 1), **(dict(door=ds[0]['id']) if ds else {}), belongs=b['name'] if 'name' in b else b['id']))
        views = [dict(eye=[*w['at'][:2], round(w['at'][2]+1.7*U, 1)], target=world([*c, lv(c)+1.5])) for w in ways_in]
        ways = [dict(line=[w['at'], world([*c, lv(c)])], wide=3.0 if w['main'] and k in dress.CARTS else 1.2, **{'for': 'carts' if w['main'] and k in dress.CARTS else 'people'}) for w in ways_in]
        out.append(dict(id=k, name=k, use=use, **{'for': why}, holder=holder, outline=[world(q) for q in np.array(ring.simplify(.15).exterior.coords)[:-1]], ground=round(lv(c)*U, 1), ways_in=ways_in, ways=ways, pitches=[dict(role='stall', at=world(at), turn=turn(yaw), size=[3.2, 1.8], frame=PRE+n) for n, at, yaw in stalls.get(k, [])], walls=walls,
            edges=[dict(kind='water', line=[world([*q, lv(q)]) for q in np.array(ring.exterior.coords)])] if use == 'quay' else [], cover=[], seams=[], views=views, serves=uses.serves(k)))
    return out+[r for r in uses.grounds(world, scene.height) if r['id'] not in plan.AWAY_SPACES]


def pools(p):
    """Still water in basins: the held water surface goes at this level."""
    out = []
    for r in p.refs:
        q = p.pieces[r[0]].merged().get('water')
        if q is None: continue
        P = q[0]; n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); P = P[n[:, 2] > .9*np.linalg.norm(n, axis=1)]
        if len(P): v = P.reshape(-1, 3); out.append(dict(role='water', key=PRE+r[0], at=world(np.array(r[1])+[*(v[:, :2].min(0)+v[:, :2].max(0))/2, v[:, 2].max()]), size=(np.ptp(v[:, :2], axis=0)*r[3]).round(2).tolist()))
    return out


APART = 19.          # metres between lights. docs/cost.md allows 8.4; at 19 the heaviest view holds about 30 lights, as a walled city of the game does (24 to 30)


def choose_lights(p, lamps):
    """Every lamp glows; one casts a light only while no model near it would take more than four. The reach is the shared table's."""
    from lite import fire; near = lambda l: fire.lights([{**l, 'light': True}], U, outside=True)[0]['radius']*U
    B = []
    for r in p.refs:
        if r[0] in STAND_IN: continue
        lo, hi = p.pieces[r[0]].bounds(); c, s = math.cos(r[2]), math.sin(r[2]); k = np.broadcast_to(r[3], 3); X = (np.array([(a, b) for a in (lo[0], hi[0]) for b in (lo[1], hi[1])])*k[:2]) @ np.array([[c, s], [-s, c]])+np.array(r[1][:2]); B.append((*world([*X.min(0), r[1][2]+lo[2]*k[2]]), *world([*X.max(0), r[1][2]+hi[2]*k[2]])))
    B = np.array(B); n = np.zeros(len(B), int); rank = {PRE+'FireBowl': 0, PRE+'LampPost': 1}
    for l in sorted(lamps, key=lambda l: (rank.get(l['fixture'], 2), l['at'])):
        q = np.array(l['at']); hit = np.linalg.norm(np.maximum(np.maximum(B[:, :3]-q, q-B[:, 3:]), 0), axis=1) < near(l); apart = min((float(np.linalg.norm(np.array(o['at'])-q)) for o in lamps if o.get('light')), default=1e9); l['light'] = bool((n[hit] < 4).all()) and apart >= APART*U; n[hit] += l['light']
        if not l['light']: l['why'] = f'a light stands within {APART:g} m, or four already reach a wall beside it; its panes glow'
    L = [l for l in lamps if l['light']]; A = np.array([l['at'] for l in L]); R = np.array([near(l) for l in L]); return len(L), int(n.max()), max(int((np.linalg.norm(A-q, axis=1) < R).sum()) for q in A)


def occluders(B, count=64):
    """Upright planes wholly inside solid walls, longest first: the curtain and the biggest house rows."""
    import walls; out = []
    for w in walls.runs():
        if w['L'] < 6: continue
        a, b = (np.array(w[k])-np.array(w['n'])*1.1 for k in 'ab'); e = (b-a)/w['L']; a, b = a+e*.6, b-e*.6; z0, z1 = w['low']-.4, w['crest']-1.6; out.append((a, b, z0, z1, 'curtain'))
    for b_ in B.values():
        for l in b_['lots']:
            g = Polygon([e['a'][:2] for e in l['edges']]).buffer(-.6); c = g.centroid if g.geom_type == 'Polygon' else None
            if c is None or g.is_empty: continue
            best = max((sh.get_parts(sh.LineString([(c.x-30*math.cos(t), c.y-30*math.sin(t)), (c.x+30*math.cos(t), c.y+30*math.sin(t))]) & g) for t in np.arange(12)*math.pi/12), key=lambda q: max((v.length for v in q), default=0)); v = max(best, key=lambda q: q.length); a, b = np.array(v.coords[0]), np.array(v.coords[-1]); out.append((a, b, l['floor']+.1, l['eave']-.4, l['id']))
    out = [o for o in out if o[3]-o[2] > 2.4 and np.hypot(*(o[1]-o[0])) > 4]; out.sort(key=lambda o: -np.hypot(*(o[1]-o[0]))*(o[3]-o[2]))
    return [dict(at=world([*(a+b)/2, (z0+z1)/2]), turn=turn(math.atan2(*(b-a)[::-1])), wide=round(float(np.hypot(*(b-a)))*U, 1), high=round((z1-z0)*U, 1), inside=k) for a, b, z0, z1, k in out[:count]]


def far(p):
    """Far cuts of what is over 512 units long."""
    with coarse.mode():
        q = scene.assemble(shaded=False); even(q)
    names = {r[0] for r in p.refs if r[0] not in STAND_IN}; out = {}
    for k in sorted(names):
        lo, hi = p.pieces[k].bounds()
        if np.ptp(np.stack([lo, hi]), 0).max()*U <= 512 or k not in q.pieces or k.startswith(('Pave', 'Paddy', 'Rill_', 'TollRoad', 'SouthRoad')): continue
        m = coarse.trim(q.pieces[k])
        if m.count: out[k] = m
    from lite import faces
    ring = np.array([(-60+q*math.cos(t), -85+q*math.sin(t), h) for q in (260, 420) for t in np.arange(40)*math.tau/40 for h in (6, 40, 130)]); print('far faces', faces.repair(out, [r for r in p.refs if r[0] in out], ring, rays=2500)); return out


def dressing(p):
    """What our own wares stand where, what each counter still wants of the game's loose things, and the game's sets each space asks for, by relation."""
    q = {k: [] for k in dress.BOOK['spaces']}; [q[r['space']].append(r) for r in p.dressing]; out = []
    for k, row in dress.BOOK['spaces'].items():
        out.append(dict(space=k, palette='thorn street', holder=row['holder'], why=row['why'], **({'left_free': row['left_free']} if 'left_free' in row else {}), things=[dict(set=s, id=f"{k.lower()}.{s.replace(' ', '-').replace("'", '')}", holder=row['holder']) for s in dict.fromkeys(row['held'])],
                        counters=[dict(id=r['id'], at=world((*r['at'][:2], r['at'][2]+.812)), turn=round(math.degrees(-r['yaw'])%360, 1), size=[3.2, .75], bare='the end third and the front edge', goods=r['goods']) for r in q[k] if 'goods' in r],
                        built=[dict(id=r['id'], set=r['set'], at=world(r['at']), turn=round(math.degrees(-r['yaw'])%360, 1), size=r['size'], holder=r['holder']) for r in q[k]]))
    return dict(about='docs/spaces-for-dressing.md gives the ground; this says what each space holds. `things` are sets of the game project\'s outdoor code, to be placed by it round our own `built` wares; everything a visitor can pick up comes from these and from `counters`.', spaces=out)


def run(models=False):
    t = time.time(); OUT.mkdir(exist_ok=True); import pickle; scene.Place.__module__ = '__main__'; p = scene.assemble(); __import__('__main__').Place = scene.Place; p = scene.one_sided(p); scene.KEPT.write_bytes(pickle.dumps(p)); from lite import leaves; shut = leaves.hidden(p.pieces, p.refs, lambda r: r[0].startswith('Door')); assert not shut, ('a door stands behind something', shut); B = plan.city(); bases, refs, doors = records(p); save('bases.json', bases); save('refs.jsonl', refs); save('plants.json', [{'id': wid('plant', *np.round(q['at'], 1)), **q, 'at': world(q['at'])} for q in p.plants]); save('interactions.json', doors); g = land(); save('ground-intent.json', dict(rows=paint(), land=g)); sp = spaces(p, B); save('spaces.json', dict(spaces=sp)); save('dressing.json', dressing(p))          # the scene is kept, so a picture is always of what was last exported
    hist = next(r for r in p.refs if r[0] == 'Hist'); d = district(); save('reservations.json', [dict(role='hist', key=PRE+'Hist', stand_in=True, at=world(hist[1]), turn=0, footprint=[8., 8.], crown=44., height=24., why='the great Hist by the toll road'), *[dict(role='berth', name=k, outline=[world(q) for q in np.array(shape(v).exterior.coords)[:-1]]) for k, v in d['outer_reserves'].items()], *signs.rows(p, world, turn), *pools(p)])
    lamps = [dict(id=wid('fire', f['fixture'], *np.round(f['at'], 2)), kind=f['kind'], at=world(f['at']), **({'width': f['width']} if 'width' in f else {}), fixture=PRE+f['fixture'] if f['fixture'] in ('FireBowl', 'LampPost') else 'built in', belongs=f['belongs']) for f in scene.fires(p)]; lit, most, spot = choose_lights(p, lamps); save('fires.json', lamps); print(lit, 'of', len(lamps), 'fires cast light; most on one model', most, ', at one spot', spot)
    sp_ = uses.spots(p, scene.height, world, turn); save('spots.json', sp_); import outdoors; print('outdoors', outdoors.write(p, sp, sp_, ANCHOR)); occ = occluders(B); save('occluders.json', occ)
    lod = far(p); save('lod.json', {PRE+k: dict(full=p.pieces[k].count, far=m.count, shapes=len(m.parts)) for k, m in lod.items()}); a, b = sum(p.pieces[k].count for k in lod), sum(m.count for m in lod.values())
    n = dict(anchor=ANCHOR.tolist(), units_per_metre=U, bases=len(bases), placements=len(refs), plants=len(p.plants), climbers=len(p.climbers), doors=len(doors), lamps=len(lamps), lights=lit, spaces=len(sp), spots=len(sp_), pitches=sum(len(s['pitches']) for s in sp), occluders=len(occ), far_models=len(lod), far_share=round(b/a, 3), ground_strokes=len(paint()), land=g, collision=dict(boxes=sum(len(p.pieces[k[len(PRE):]].boxes) for k in bases if k != PRE+'Hist'), hulls=sum(len(p.pieces[k[len(PRE):]].hulls) for k in bases if k != PRE+'Hist')))
    save('counts.json', n); print(json.dumps(n)); print(round(time.time()-t, 1), 's')
    if models:
        import files, shutil; files.write(p, lod, bases); shutil.copy(files.WORK/'cost.json', OUT/'cost.json')
    return p, lod


if __name__ == '__main__': a = argparse.ArgumentParser(); a.add_argument('--models', action='store_true'); run(a.parse_args().models)
