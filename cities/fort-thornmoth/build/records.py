"""The hand-over to skyrim-argonia: the fort's own draft beside Thorn's. Records are committed; models are not.

    python records.py [--models]      records to cities/fort-thornmoth/draft; with --models NIF and DDS to work/Thornmoth/Data
"""
import argparse, hashlib, json, math, pickle, shutil, time
from collections import Counter
from pathlib import Path
import numpy as np
import shapely as sh
from kit import *
import bluff, court, crown, far, gates, hill, scene, spots, yard
from lite import cost, dds, faces, fire, leaves, nif, plants, unseen
from lite.mesh import Mesh

PRE = 'ARGFtm'; U = 70.; CELL = 4096; OUT = SITE/'draft'; FOLDER = 'Argonia\\Thornmoth'; DATA = WORK/'Data'
ANCHOR = np.array(json.loads((THORN/'terrain/trial.json').read_text())['anchor_units'])
SOLID = dict(wood='wood', spar='wood', metal='metal', reed='cloth', wares='wood', leaf='cloth'); NO = ('leaf', 'land')
LOOKS = {k: dict(sheet=k, gloss=float(v[2]), spec=float(v[3]), env=v[4] if len(v) > 4 else None, cutout=k in CUTOUT, two=k in TWO, glow=0., solid=SOLID.get(k, 'stone'), tint=(1., 1., 1.)) for k, v in SKINS.items() if k not in NOTSHEETS}
LOOKS.update({k: {**LOOKS['openings'], 'glow': 1.} for k in skins.GLASS})

world = lambda p: [round(float(v*U+(ANCHOR[i] if i < 2 else 0)), 2) for i, v in enumerate(p)]
turn = lambda yaw: round(float(-yaw % math.tau), 5)          # Skyrim turns clockwise seen from above
cell = lambda p: [math.floor(p[0]/CELL), math.floor(p[1]/CELL)]
wid = lambda *a: 'thornmoth-'+hashlib.sha256('|'.join(map(str, a)).encode()).hexdigest()[:14]
near = lambda q: json.dumps(q, separators=(',', ':'))


def save(name, rows): (OUT/name).write_text(''.join(near(r)+'\n' for r in rows) if name.endswith('l') else json.dumps(rows, indent=1)+'\n')


def even(p):
    """Skyrim scales a placed thing evenly, so an uneven one becomes a model of its own size."""
    out = []
    for name, at, yaw, sc, own in p.refs:
        if np.ndim(sc):
            k = name+''.join(f'_{round(v*100)}' for v in (sc[0], sc[2]))
            if k not in p.pieces: p.pieces[k] = Mesh().add(p.pieces[name], (0, 0, 0), 0., sc)
            name, sc = k, 1.
        out.append((name, at, yaw, sc, own))
    p.refs = out; used = {r[0] for r in out}; p.pieces = {k: v for k, v in p.pieces.items() if k in used}


def eyes():
    r = np.random.default_rng(4); E = [(x, y, Z+h) for x in np.arange(-262, -227, 2.6) for y in np.arange(-52.5, -17, 2.6) for h in (1.6, 6.8)]; E += [(x+r.uniform(-1, 1), y+r.uniform(-1, 1), float(hill.height(x, y))+h) for x in np.arange(-296, -172, 6.) for y in np.arange(-94, 26, 6.) for h in (1.7, 8.) if float(hill.height(x, y)) > -1.5]
    E += [(x, y, QUAY+h) for x in np.arange(-206, -193, 1.6) for y in np.arange(-31, -10, 1.6) for h in (1.5, 3.4)]; E += [(x, -22, QUAY+1.6) for x in np.arange(-192, -178, 2.)]
    for i in range(4): a, u, n, _ = SIDES[i]; E += [(*(a+u*s-n*1.2), WALK+1.6) for s in np.arange(2, 39, 1.3)]
    E += [(*(crown.AT[k]+np.array(d)), z) for k, z in ((0, WALK+1.6), (1, WALK+1.6), (2, WALK+1.6), (3, WALK+1.6), (0, Z+10.), (1, Z+15.3), (2, Z+7.6), (3, Z+9.3)) for d in ((0, 0), (.9, .9), (-.9, .9), (.9, -.9), (-.9, -.9))]; E += [(-245+q*math.cos(t), -35+q*math.sin(t), h) for q, h in ((60, 14), (75, 34), (90, 6), (46, 46)) for t in np.arange(36)*math.tau/36]; return np.array(E)


def one_sided(p):
    """Every surface faces whoever can see it; what nobody can see is left out."""
    ground = mesh.Mesh(); ground.parts['earth'] = [tuple(v) for v in hill.landmesh().parts['land']]; own = p.refs; p.pieces['_Earth'] = ground; p.refs = own+[('_Earth', (0, 0, 0), 0., 1., 'fort')]          # the hill hides the backs of its rocks
    whole = {k: v for k, v in p.pieces.items() if k.startswith('Fallen')}; whole = pickle.dumps(whole)          # a carved stone is closed: it keeps every face
    t = time.time(); T = faces.world(p.pieces, p.refs, NO)[0]; E = faces.outside(T, eyes()); a = faces.repair(p.pieces, p.refs, E, NO); b = faces.mend(p.pieces, p.refs, E, NO); p.refs = own; del p.pieces['_Earth']; n = sum(p.pieces[r[0]].count for r in p.refs); g = unseen.drop(p.pieces, p.refs, hill.height, skip=('leaf',)); p.pieces.update(pickle.loads(whole)); print('faces turned', a, b, 'left out', n-sum(p.pieces[r[0]].count for r in p.refs), round(time.time()-t, 1), 's'); return E


ENTRY = {'MothCaptain.gate.door': ('MothCaptain', 'MothCaptain.gate')}


def records(p):
    bases, refs, doors, seen = {}, [], [], Counter()
    for r in sorted(p.refs, key=lambda r: (r[4], r[0], r[1])):
        name, at, yaw, sc, own = r; slot = own.split('|')[1] if '|' in own else None; seen[own, name] += 1; key = PRE+name; pos = world(at); lo, hi = p.pieces[name].bounds(); leaf = slot and name.startswith(('Door', 'GateLeaves'))
        bases[key] = dict(edid=key, sig='DOOR' if leaf else 'STAT', model=f'{FOLDER}\\{key}.nif', obnd=[*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)]); i = wid('door', slot) if leaf else wid(own, name, seen[own, name]); refs.append(dict(id=i, key=key, pos=pos, turn=turn(yaw), scale=round(float(sc), 3), cell=cell(pos), section=own.split('|')[0]))
        if leaf: gate = name.startswith('Gate'); b, l = (None, None) if gate else ENTRY.get(slot, (slot.split('.')[0], slot.rsplit('.', 1)[0])); doors.append(dict(slot=slot, id=i, building=b, lot=l, kind='swing' if gate else 'entry', role='gate' if gate else 'entry', pos=pos, turn=turn(yaw), cell=cell(pos), key=key, **({'stands': 'open'} if gate else {}), **({'new': 'the captain\'s own door from the wall walk to the room over the east gate'} if 'gate.door' in slot else {})))
    return bases, refs, doors


def land():
    """Our box of the height field, in the game's own grid and Thorn's own form: 128 units, rows from the north, 8-unit steps. It replaces Thorn's land inside the box and meets it at the edge."""
    x, y, z = hill.land(); j = np.flatnonzero((x > BOX[0]-2) & (x < BOX[2]+2)); i = np.flatnonzero((y > BOX[1]-2) & (y < BOX[3]+2)); s = np.ix_(i, j); h = np.round(z[s]*U/8)*8; X, Y = np.meshgrid(x[j], y[i]); w = np.clip(np.minimum.reduce([X-BOX[0], BOX[2]-X, Y-BOX[1], BOX[3]-Y])/5., 0, 1); np.savez_compressed(OUT/'land.npz', z=h.astype('f4'), weight=w.astype('f4'), x=np.round(x[j]*U+ANCHOR[0], 2), y=np.round(y[i]*U+ANCHOR[1], 2)); t = json.loads((THORN/'terrain/trial.json').read_text())
    return dict(box=[world(BOX[:2]), world(BOX[2:])], changed=int((np.abs(h-hill.thorn()[2][s]*U) > 4).sum()), steepest_step=float(max(np.abs(np.diff(h, axis=0)).max(), np.abs(np.diff(h, axis=1)).max())), limit=1016., over='cities/thorn/draft/land.npz inside this box', cut_from=dict(source=t['source'], sample_sha256=t['sample_sha256']))


def paint():
    """Ground texture strokes by symbolic name; the intake names the held land texture."""
    L = sh.LineString; g = [(L(bluff.TOLL).buffer(3.), 'cart road', 'the toll road, its verges'), (L(bluff.ROAD).buffer(3.), 'cart road', 'the road down to the jungle'), (sh.box(-224.5, -41, -215, -29).buffer(1.), 'packed earth', 'where carts stand at the toll'), (sh.box(-272, -40, -265, -29), 'packed earth', 'before the older gate'), (sh.box(X0-1.6, Y0-1.6, X1+1.6, Y1+1.6), 'packed earth', 'under the paving and along the wall foot'), (bluff.QUAYS.buffer(1.5), 'packed earth', 'under the quay'), *[(L(l).buffer(.8), 'trodden path', 'where the watch walks outside its walls') for l in hill.PATHS]]
    import rockface
    for k, (line, *_ , a) in bluff.CLIFFS.items(): _, S, Q, N = rockface._line(line, 1.5); g.append((L(Q+N*1.2).buffer(1.7).simplify(.3), 'wet bank' if k.startswith('Shore') else 'stony ground', 'at the foot of the rock, among what fell'))
    return [dict(polygon=[world(q) for q in np.array(sh.orient_polygons(v).exterior.coords)[:-1]], ground=k, edge=1., grass=False, why=w) for q, k, w in g for v in sh.get_parts(q.intersection(sh.box(*BOX))) if v.geom_type == 'Polygon' and v.area > 1]


def lights(p, most=12, apart=8.6):
    """Every flame glows; at most twelve cast light, none within 8.4 m of another, none on a model that four already reach."""
    B = []
    for r in p.refs: lo, hi = p.pieces[r[0]].bounds(); c, s = math.cos(r[2]), math.sin(r[2]); X = np.array([(a, b) for a in (lo[0], hi[0]) for b in (lo[1], hi[1])])*r[3] @ np.array([[c, s], [-s, c]])+np.array(r[1][:2]); B.append((*X.min(0), r[1][2]+lo[2]*r[3], *X.max(0), r[1][2]+hi[2]*r[3]))
    B = np.array(B); n = np.zeros(len(B), int); rank = dict(Brazier=0, LampPost=1); lit = []; out = []
    for l in sorted(p.lamps, key=lambda l: (rank.get(l['fixture'], 2), tuple(l['at']))):
        if l['kind'] == 'smoke': out.append(dict(id=wid('fire', 'Flue', *np.round(l['at'], 2)), kind='smoke', at=world(l['at']), fixture=PRE+'Flue', belongs='fort', light=False, why='the smoke of a hearth in the room below')); continue
        q = np.array(l['at']); reach = fire.lights([dict(id='x', kind=l['kind'], at=world(q), light=True, **({'width': l['width']} if 'width' in l else {}))], U, outside=True)[0]['radius']; hit = np.linalg.norm(np.maximum(np.maximum(B[:, :3]-q, q-B[:, 3:]), 0), axis=1) < reach; on = len(lit) < most and all(np.linalg.norm(q-o) >= apart for o in lit) and bool((n[hit] < 4).all()); n[hit] += on; on and lit.append(q)
        out.append(dict(id=wid('fire', l['fixture'], *np.round(q, 2)), kind=l['kind'], at=world(q), **({'width': l['width']} if 'width' in l else {}), fixture=PRE+l['fixture'], belongs=l['belongs'].split('|')[0], light=bool(on), **({} if on else {'why': 'a light stands near, or four already reach a wall beside it; it glows'})))
    return out


def occluders():
    """Upright planes wholly inside solid walls."""
    out = []
    for i, (a, u, n, y) in enumerate(SIDES):
        for s0, s1 in (((3.4, 15.2), (24.8, 36.6)) if i in (1, 3) else ((3.4, 36.6),) if i == 0 else ((3.4, 24.), (30., 36.6))): out.append((a+u*s0-n*.9, a+u*s1-n*.9, FOOT+.3, WALK-.3, 'curtain'))
    import ranges
    for l in ranges.LOTS: q = np.array(l['poly'], float); c = q.mean(0); w = np.ptp(q[:, 0])/2-.8; out.append((c-[w, 0], c+[w, 0], l['floor']+.1, l['eave']-.4, l['id']))
    for k, z in ((0, Z+8.), (1, Z+10.)): c = crown.AT[k]; out += [(c-[2., 0], c+[2., 0], FOOT+.3, WALK-.3, 'tower'), (c-[0, 2.], c+[0, 2.], FOOT+.3, WALK-.3, 'tower')]
    return [dict(at=world([*(a+b)/2, (z0+z1)/2]), turn=turn(math.atan2(*(b-a)[::-1])), wide=round(float(np.hypot(*(b-a)))*U, 1), high=round((z1-z0)*U, 1), inside=k) for a, b, z0, z1, k in out]


BANNERS = [(1, -3.3), (1, 3.3), (3, 3.4)]


def banners():
    """Where the garrison's own cloth may hang, on the face beside each gate; the keepers' reed pennants are ours and hang there now."""
    return [dict(role='banner', owner='Archwardens', of='Banner of the Archwardens', at=world([*(SIDES[i][0]+SIDES[i][1]*(20+s)+SIDES[i][2]*(gates.OUT+.30)), Z+5.0]), turn=turn(SIDES[i][3]), size=[1., 1.6 if i == 1 else 2.3], why='over the reed pennant of the keepers, if the garrison\'s own banner is made; else the pennant stays') for i, s in BANNERS]


def spaces():
    out = []
    for k, (g, lv, use, why, holder, ways, free, about) in yard.SPACES.items():
        h = (lambda x, y: lv) if lv is not None else (lambda x, y: float(hill.height(x, y))+.05); c = np.array(g.representative_point().coords[0]); W = [dict(at=world([*q, h(*q)]), **{'from': n}, main=i == 0) for i, (q, n) in enumerate(ways)]
        out.append(dict(id=k, name=k, use=use, **{'for': why}, holder=holder, outline=[world(q) for q in np.array(sh.orient_polygons(g).exterior.coords)[:-1]], ground=round(h(*c)*U, 1), ways_in=W, ways=[dict(line=[v['at'], world([*c, h(*c)])], wide=3. if k in ('FortYard', 'FortToll', 'FortWest') and v['main'] else 1.2, **{'for': 'carts' if k in ('FortYard', 'FortToll', 'FortWest') and v['main'] else 'people'}) for v in W], pitches=[], walls=[], edges=[dict(kind='water', line=[world(q) for q in ((-193.6, -32.2, QUAY), (-193.6, -9.4, QUAY))])] if use == 'quay' else [], cover=[], seams=[], views=[dict(eye=[*W[0]['at'][:2], round(W[0]['at'][2]+119, 1)], target=world([*c, h(*c)+1.5]))], outside=True, serves=dict(FortYard=['fort-services', 'fort-garrison', 'fort-cells'], FortToll=['fort-toll'], FortJetty=['fort-jetty'], FortWest=['fort-road', 'fort-garrison'], FortWalk=['fort-garrison'])[k]))
    return out


def write(p, lod, bases):
    M, F = DATA/'meshes/Argonia/Thornmoth', WORK/'LOD/meshes/Argonia/Thornmoth'; T = DATA/'textures/Argonia/Thornmoth'; [d.mkdir(parents=True, exist_ok=True) for d in (M, F, T)]; rows = []; used = set()
    for key in bases: m = p.pieces[key[len(PRE):]]; q = {k: v for k, v in m.merged().items() if k not in NOTSHEETS}; used |= set(q); rows.append(dict(path=M/f'{key}.nif', name=key, parts=q, boxes=m.boxes, hulls=m.hulls, **({'goods': False} if key.startswith(PRE+'Fallen') else {})))
    for k, m in lod.items(): rows.append(dict(path=F/f'{PRE}{k}_lod_0.nif', name=k, far=True, parts={a: b for a, b in m.merged().items() if a not in NOTSHEETS}))
    keep = {r['path'].name for r in rows}; [f.unlink() for d in (M, F) for f in d.glob(PRE+'*.nif') if f.name not in keep]; n = nif.write(rows, FOLDER, LOOKS); C = json.loads((WORK/'cost.json').read_text()); save('cost.json', {k: v for k, v in C.items() if k in bases}); S = sorted({skins.GLASS.get(k, k) for k in used}); s = dds.pack(WORK/'maps', T, S); [f.unlink() for f in T.glob('*.dds') if f.name not in s]; print(len(rows), 'models', sum(v['triangles'] for v in n.values()), 'triangles', len(S), 'sheets', S, round(sum(v[2] for v in s.values())/1e6), 'MB'); return S


def run(models=False, kept=False):
    import pickle; t = time.time(); OUT.mkdir(exist_ok=True); WORK.mkdir(parents=True, exist_ok=True); K = WORK/'export.pkl'
    if kept: p = pickle.loads(K.read_bytes())
    else: p = scene.assemble(); even(p); one_sided(p); K.write_bytes(pickle.dumps(p)); scene.keep(p)
    shut = leaves.hidden(p.pieces, p.refs, lambda r: r[0].startswith('Door')); print('doors behind something', shut); bases, refs, doors = records(p); save('bases.json', bases); save('refs.jsonl', refs); save('interactions.json', doors)
    save('plants.json', [{**q, 'at': world(q['at'])} for q in p.plants]); g = land(); save('ground-intent.json', dict(rows=paint(), land=g)); sp = spaces(); save('spaces.json', dict(spaces=sp)); L = lights(p); save('fires.json', L); S = spots.rows(p, world); save('spots.json', S); O = occluders(); save('occluders.json', O); save('reservations.json', banners())
    import outdoors; n_out = outdoors.write(p, S); save('dressing.json', outdoors.said(p)); lod = far.cuts(p); save('lod.json', {PRE+k: dict(full=p.pieces[k].count, far=m.count, shapes=len(m.parts)) for k, m in lod.items()}); a, b = sum(p.pieces[k].count for k in lod), sum(m.count for m in lod.values())
    n = dict(anchor=ANCHOR.tolist(), units_per_metre=U, bases=len(bases), placements=len(refs), triangles=sum(p.pieces[r[0]].count for r in p.refs), plants=len(p.plants), doors=len(doors), lamps=len(L), lights=sum(l['light'] for l in L), spaces=len(sp), spots=len(S), occluders=len(O), far_models=len(lod), far_share=round(b/a, 3), outdoors=n_out, land=g, collision=dict(boxes=sum(len(m.boxes) for m in p.pieces.values()), hulls=sum(len(m.hulls) for m in p.pieces.values())))
    if models: n['sheets'] = write(p, lod, bases)
    save('counts.json', n); print(json.dumps(n)); print(round(time.time()-t, 1), 's'); return p


if __name__ == '__main__': a = argparse.ArgumentParser(); a.add_argument('--models', action='store_true'); a.add_argument('--kept', action='store_true', help='the last assembled scene, for work on the records'); a = a.parse_args(); run(a.models, a.kept)
