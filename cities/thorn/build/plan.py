"""Turn the block plan into buildings: lots, floors, storeys, roofs, doors and window walls.

Every plot of blocks/district.json becomes one building of one or more joined lots. A lot is one mass
with one roof. Pure data, no meshes: the generators, buildings.json, the walk check and the interior
session all read this. Metres east, north, up from water.
"""
import json, math, zlib
from functools import lru_cache
import numpy as np
import shapely as sh
from shapely.geometry import shape, Polygon, LineString, Point
from ground import district, G as STREET, lots as G, SITE, QUAY_Z

STOREY = dict(stone=3.6, dres=3.3, civic=3.5, velothi=3.4, tile=3.1, timber=3.0, reed=2.9, imperial=3.3)
LANDMARK = dict(ThornPalace='palace', StoneMarket='stonehall', ConclaveOne='shrine', Votives='shrine',
                SaintRoris='shrine', SaintRorisReturn1='shrine', MerchantHall='gablehall', Ulvarys='gablehall', OldKeep='keep')
USES = dict(MerchantHall='Merchants\' hall with shops under the porch', Canal07='Watch families\' house by the west gate',
            GatePier='Gate booth of the water gate', HideStore='Hide sellers\' store')
PREFER = {'Ulvarys.0': 'ShipQuay', 'ThornPalace.0': 'Hearing', 'StoneMarket.0': 'StoneQuay', 'MerchantHall.0': 'Market', 'ConclaveOne.0': 'ShrineCourt', 'Votives.0': 'ShrineCourt'}
FORT_Z = 10.29
# Fort Thornmoth's four ranges stand against its north and south walls; doors open on the yard.
FORT = dict(MothBarracks=((-262.4, -23.6, -247., -16.6), 'Barracks with a guest bunk', 'Ten Archwardens and an authorised guest', 'S'),
            MothCaptain=((-243., -23.6, -230.6, -16.6), "Captain's quarters and office", 'Watch captain', 'S'),
            MothArms=((-243., -53.4, -230.6, -46.4), 'Arms store with a sales counter', 'Dunmer quartermaster', 'N'),
            MothBond=((-262.4, -53.4, -247., -46.4), 'Bond store, custody desk and cells', 'Guard, prisoners and custodian', 'N'))


def hallbox(c, L, W, deg):
    a = math.radians(deg); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); c = np.array(c)
    return [tuple(c+u*i*L/2+v*j*W/2) for i, j in ((-1, 1), (-1, -1), (1, -1), (1, 1))]


# The approved overview is ochre terraces nearly everywhere: red tile is the old keep's quarter and the
# merchants' square, timber the island, reed the south margin and the stilt row.
LOOK = {**{k: 'dres' for k in ('Canal01', 'Canal01Return1', 'Canal05', 'Canal05Return1', 'Canal06', 'Canal14', 'Canal17', 'Canal18', 'Canal23', 'Canal09', 'TollClerkReturn1')}, 'HideStore': 'timber'}


# Landmark masses drawn by hand inside their plots: outline, tradition, storeys, roof, floor.
MASSES = dict(
    MerchantHall=[([(-65.8, -99.), (-65.8, -90.7), (-83., -91.2), (-83., -103.), (-80., -103.)], 'tile', 2, 'gable', None)],
    Ulvarys=[([(37., -52.), (53.2, -52.), (53.2, -40.), (37., -40.)], 'timber', 2, 'gable', None),
             ([(37., -40.), (44., -40.), (44., -33.), (43., -30.5), (37., -35.)], 'timber', 1, 'gable', None),
             ([(44., -33.2), (53., -33.4), (56., -32.), (43., -30.5)], 'timber', 1, 'gable', None)],
    OldKeep=[([(-126., -76.), (-126., -66.6), (-134.6, -66.2), (-134.6, -71.)], 'imperial', 4, 'hip', None),
             ([(-126., -66.6), (-126., -61.1), (-130.7, -62.), (-139.1, -68.3), (-134.6, -71.), (-134.6, -66.2)], 'imperial', 2, 'hip', None)],
    StoneMarket=[(hallbox((-6., -112.2), 13., 9.6, 180), 'stone', 2, 'stonehall', None)],
    SaintRorisReturn1=[([(-16.3, -37.), (-17., -22.3), (-37.3, -23.9), (-37.9, -36.7)], 'velothi', 2, 'flat', None)])


def rnd(*key):
    return np.random.default_rng(zlib.crc32('/'.join(map(str, key)).encode()))


def tidy(p, tol=.35):
    """Drop slivers and near-straight corners. Never grow outside the plot."""
    q = p.buffer(-.25, join_style=2).buffer(.25, join_style=2) & p
    q = max(sh.get_parts(q), key=lambda g: g.area).simplify(tol)
    pts = list(sh.orient_polygons(q).exterior.coords)[:-1]
    out = []
    for i, b in enumerate(pts):
        a, c = np.array(pts[i-1]), np.array(pts[(i+1) % len(pts)]); b = np.array(b)
        u, v = b-a, c-b
        turn = abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u@v)))
        if turn > 7: out.append(tuple(b))
    return Polygon(out) if len(out) > 2 else q


def split(p, n, axis):
    """Slice across an axis into n lots of equal length."""
    if n < 2: return [p]
    u = np.array(axis)/np.hypot(*axis); w = np.array([-u[1], u[0]])
    s = np.array(p.exterior.coords) @ u; cuts = np.linspace(s.min(), s.max(), n+1)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        box = Polygon([a*u-200*w, b*u-200*w, b*u+200*w, a*u+200*w])
        out += [g for g in sh.get_parts(p & box) if g.geom_type == 'Polygon' and g.area > 6]
    return out


def long_axis(p):
    r = list(p.minimum_rotated_rectangle.exterior.coords)
    a, b = np.subtract(r[1], r[0]), np.subtract(r[2], r[1])
    return tuple(a if np.hypot(*a) > np.hypot(*b) else b)


@lru_cache(1)
def context():
    d = district()
    spaces = {k: shape(s['footprint']) for k, s in d['spaces'].items()}
    return spaces, shape(d['wall']), {k: shape(p['footprint']) for k, p in d['plots'].items()}


def face(a, b, own):
    """What an edge looks at, sampled just outside it."""
    spaces, wall, plots = context()
    a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); n = np.array([(b-a)[1], -(b-a)[0]])/L
    votes = {}
    for t in np.linspace(.15, .85, 5):
        for off in (.8, 1.6):
            q = Point(a+(b-a)*t+n*off); hit = 'open'
            for k, g in spaces.items():
                if g.contains(q): hit = k; break
            else:
                if wall.contains(q): hit = 'curtain'
                else:
                    for k, g in plots.items():
                        if k != own and g.contains(q): hit = 'party:'+k; break
            if hit != 'open' or off > 1: votes[hit] = votes.get(hit, 0)+1; break
    return max(votes, key=votes.get)


def ground_along(a, b, off=.6, n=9):
    a, b = np.array(a), np.array(b); L = np.hypot(*(b-a)); m = np.array([(b-a)[1], -(b-a)[0]])/L
    q = a+(b-a)*np.linspace(.04, .96, n)[:, None]+m*off
    return street_level(q[:, 0], q[:, 1], G)


def street_level(x, y, g=None):
    """Where the feet stand. The lots were set out on `lots`, so their published levels ask for that ground by name."""
    x = np.asarray(x, float); z = (g or STREET)(x, y)
    return np.where((x > -21) & (x < 9.4) & (y < -97.02) & ((x > -13) | (x > -13-(-97-y)*.31)), QUAY_Z, np.where(x > -13, 2.4, np.where(x < -220, FORT_Z, z)))   # bridge, stilt deck and island quay are one level


def make_lot(name, i, poly, style, storeys, roof, own, floor=None):
    pts = list(sh.orient_polygons(poly).exterior.coords)[:-1]
    edges = []
    for a, b in zip(pts, pts[1:]+pts[:1]):
        g = ground_along(a, b)
        edges.append(dict(a=[round(v, 3) for v in a], b=[round(v, 3) for v in b], faces=face(a, b, own),
                          length=round(math.dist(a, b), 2), ground=[round(float(g.min()), 2), round(float(g.max()), 2)]))
    base = min(e['ground'][0] for e in edges)
    streets = [e for e in edges if ':' not in e['faces'] and e['faces'] not in ('curtain', 'open')]
    if floor is None:
        best = max(streets or edges, key=lambda e: (min(e['length'], 9) - 2.2*(e['ground'][1]-e['ground'][0])))
        floor = sum(best['ground'])/2+.15
    h = STOREY[style]
    return dict(id=f'{name}.{i}', poly=pts, style=style, storeys=storeys, storey_m=h, floor=round(floor, 2),
                base=round(base, 2), eave=round(floor+storeys*h, 2), roof=roof, edges=edges, doors=[], block=own)


# Fort Thornmoth is a place of its own (cities/fort-thornmoth): all that stands in this box, in kit metres. Thorn's outline and land still count it; Thorn's export leaves it out.
AWAY = (-292., -92., -176., 24.); AWAY_SPACES = ('FortYard', 'FortToll', 'FortJetty')


def away(q): return AWAY[0] < q[0] < AWAY[2] and AWAY[1] < q[1] < AWAY[3]


def city():
    """The buildings Thorn itself makes."""
    return {k: b for k, b in buildings().items() if b['district'] != 'FortThornmoth'}


@lru_cache(1)
def buildings():
    d = district(); out = {}
    who = {r['id']: r for r in json.loads((SITE/'authority/assignments.json').read_text())['records']}
    for name, p in d['plots'].items():
        poly = tidy(shape(p['footprint'])); style = LOOK.get(name, p['style']); r = rnd(name); role = p['role']
        kind = LANDMARK.get(name, 'house')
        gz = np.concatenate([ground_along(a, b, .3) for a, b in zip(list(poly.exterior.coords), list(poly.exterior.coords)[1:])])
        relief = np.ptp(gz)
        axis = long_axis(poly); L = np.hypot(*axis)
        lots = []
        if name in MASSES:
            for i, (q, st, n, roof, fl) in enumerate(MASSES[name]): lots.append(make_lot(name, i, Polygon(q), st, n, roof, name, fl))
        elif kind == 'house':
            n = max(1, round(L/(9.5 if style in ('dres', 'civic', 'velothi') else 8.5)))
            if relief > 2.6:       # terrace the lots up the hill
                c = poly.centroid; e = 2.
                g = np.array([float(G(c.x+e, c.y)-G(c.x-e, c.y)), float(G(c.x, c.y+e)-G(c.x, c.y-e))])
                if np.hypot(*g) > .3:
                    u = g/np.hypot(*g); s = np.array(poly.exterior.coords) @ u
                    axis, n = tuple(u), max(2, round(np.ptp(s)/7.5))
            top = p['height']; storey = STOREY[style]
            for i, q in enumerate(split(poly, n, axis)):
                q = tidy(q, .25)
                s = max(1, round(top/storey) + (int(r.integers(-1, 2)) if n > 1 else 0))
                s = min(s, 3)
                if style in ('reed',): s = 1
                if style == 'timber': s = min(s, 2)
                if q.area < 20: s = min(s, 2)      # no room for a second stair
                roof = dict(dres='flat', civic='flat', velothi='flat', tile='gable', timber='gable', reed='thatch', imperial='hip')[style]
                if style in ('dres', 'civic') and r.random() < .15: roof = 'barrel'
                lots.append(make_lot(name, i, q, style, s, roof, name))
        else:
            s = dict(palace=3, stonehall=2, shrine=1 if name == 'Votives' else 2, gablehall=2, keep=3)[kind]
            fl = p['z'] if kind in ('palace', 'stonehall') else None
            lots.append(make_lot(name, 0, poly, style, s, kind, name, fl))
        doors(name, lots, r)
        a = who.get(role, {})
        use = USES.get(name) or USES.get(role) or (a.get('scope') or '').split('. ')[0]
        if use.startswith('Private'): use = 'Private household'
        out[name] = dict(id=name, role=role, district=quarter(p, poly), style=style, kind=kind, use=use,
                         occupants=a.get('occupants') or a.get('operator') or 'A household, to be cast',
                         operator=a.get('operator'), enter=name != 'GatePier', block=p['block'], lots=lots)
    for name, (rect, use, who_, side) in FORT.items():
        poly = sh.box(*rect); long = rect[2]-rect[0] > rect[3]-rect[1]
        lots = []
        for i, q in enumerate(split(poly, 2, long_axis(poly))):
            l = make_lot(name, i, q, 'imperial', 2 if i == (name in ('MothCaptain', 'MothArms')) else 1, 'hip', name, FORT_Z+.12)
            for e in l['edges']:
                mid = (np.add(e['a'], e['b']))/2; e['ground'] = [FORT_Z, FORT_Z]
                e['faces'] = 'FortYard' if (abs(mid[1]-(rect[1] if side == 'S' else rect[3])) < .1) else 'curtain'
            l['base'] = FORT_Z; lots.append(l)
        doors(name, lots, rnd(name))
        out[name] = dict(id=name, role=name, district='FortThornmoth', style='imperial', kind='house', use=use, occupants=who_,
                         operator='The Archwardens', enter=True, block=0, lots=lots)
    for i_, (name, w) in enumerate(sorted(d['waterfront']['dwellings'].items(), key=lambda v: shape(v[1]['footprint']).centroid.y)):
        lot = make_lot(name+'Stilt', 0, shape(w['footprint']).buffer(-.25, join_style=2), 'reed', 1, 'thatch', name, 2.55); lot['eave'] = round(lot['eave']+.5*(i_ % 2), 2)          # every other roof half a metre higher, or the four thatches run into one another
        for e in lot['edges']:
            mid = (np.add(e['a'], e['b']))/2
            e['faces'] = 'StiltWalk' if mid[0] < -10 or mid[0] > -5.3 else 'party:StiltRow'
            e['ground'] = [2.4, 2.4]
        lot['base'] = 2.4; doors(name+'Stilt', [lot], rnd(name, 'stilt'))
        out[name+'Stilt'] = dict(id=name+'Stilt', role=name, district='StiltRow', style='reed', kind='stilt',
                                 use='Stilt dwelling over the inlet, annex of '+name, occupants='A fishing household, to be cast',
                                 operator=None, enter=True, block=0, lots=[lot])
    return out


def quarter(p, poly):
    c = poly.centroid
    if c.x > 0: return 'IslandQuay'
    s = p['style']
    if s == 'imperial': return 'OldKeep'
    if s == 'velothi' and c.y > -75: return 'ShrineQuarter'
    if c.y > -100 and -90 < c.x < -40: return 'UpperCity'
    if c.y > -70: return 'NorthTerraces'
    if c.x < -115: return 'WestRim'
    if c.x > -45 : return 'EastGate'
    return 'MarketQuarter'


def doors(name, lots, r):
    """One street door a lot where it has a level frontage, at least one a building."""
    cand = []
    for lot in lots:
        best = None
        for j, e in enumerate(lot['edges']):
            if ':' in e['faces'] or e['faces'] in ('curtain', 'open') or e['length'] < 2.4: continue
            a, b = np.array(e['a']), np.array(e['b'])
            for t in np.linspace(.12, .88, 17):
                if min(t, 1-t)*e['length'] < 1.15: continue
                q = a+(b-a)*t; m = np.array([(b-a)[1], -(b-a)[0]])/e['length']
                g = [float(street_level(*(q+m*o+s*(b-a)/e['length']), G)) for o in (.5, 1.2) for s in (-.6, .6)]
                fall = max(g)-min(g); z = sum(g)/4
                want = PREFER.get(lot['id']); bonus = 6 if want and want == e['faces'] else 0
                score = bonus - 3*fall - 1.4*abs(z+.15-lot['floor']) - 1.2*abs(t-.5) + min(e['length'], 8)*.12
                if best is None or score > best[0]: best = (score, j, t, z, fall)
        if best: cand.append((best, lot))
    for best, lot in cand:
        _, j, t, z, fall = best
        hill = lot['floor'] > 6 and lot['style'] in ('dres', 'civic', 'velothi') and lot['roof'] in ('flat', 'barrel')
        if hill:        # a roof on the hill is the terrace of the lane above it, so the palace shows over all
            up = max(e['ground'][1] for e in lot['edges']); lot['storeys'] = max(1, min(lot['storeys'], int((up+1.2-lot['floor'])/lot['storey_m']+.35))); lot['eave'] = round(lot['floor']+lot['storeys']*lot['storey_m'], 2)
        if best[0] < -2.4 and best is not max((c[0] for c in cand), key=lambda c: c[0]): continue
        shift = z+.12-lot['floor']
        lot['floor'] = round(z+.12, 2); lot['eave'] = round(lot['eave']+shift, 2)
        wide = lot['style'] in ('dres', 'civic', 'velothi')
        w, h = (1.3, 2.5) if wide else (1.2, 2.2)
        if lot['roof'] in ('palace', 'stonehall') or lot['id'] in ('MerchantHall.0', 'Ulvarys.0'): w, h = 2.2, 3.0
        lot['doors'].append(dict(id=lot['id']+'.door', edge=j, t=round(float(t), 3), width=w, height=h, sill=lot['floor'],
                                 faces=lot['edges'][j]['faces']))
        if lot['id'] == 'GatePier.0': lot['doors'][-1].update(t=.83, width=1.1)          # clear of the great gate's battered corner


def world(e, t):
    a, b = np.array(e['a']), np.array(e['b']); n = np.array([(b-a)[1], -(b-a)[0]])/np.hypot(*(b-a))
    return a+(b-a)*t, n


def publish(path=SITE/'buildings.json'):
    import uses
    rows = []
    for b in city().values():
        lots = []
        for l in b['lots']:
            ds = []
            for d in l['doors']:
                q, n = world(l['edges'][d['edge']], d['t'])
                ds.append(dict(id=d['id'], wall=d['edge'], at=[round(float(q[0]), 3), round(float(q[1]), 3), d['sill']],
                               outward=[round(float(n[0]), 4), round(float(n[1]), 4)], width=d['width'], height=d['height'], opens_on=d['faces']))
            win = [j for j, e in enumerate(l['edges']) if ':' not in e['faces'] and e['faces'] not in ('curtain', 'open') and e['length'] > 2]
            lots.append(dict(id=l['id'], outline=[[round(v, 3) for v in q] for q in l['poly']], floor=l['floor'], foot=l['base'],
                             storeys=[dict(floor=round(l['floor']+i*l['storey_m'], 2), height=l['storey_m']) for i in range(l['storeys'])],
                             eave=l['eave'], roof=l['roof'], doors=ds, window_walls=win,
                             walls=[dict(a=e['a'], b=e['b'], faces=e['faces']) for e in l['edges']]))
        rows.append(dict({k: b[k] for k in ('id', 'role', 'district', 'style', 'kind', 'use', 'occupants', 'operator')},
                         player_can_enter=b['enter'], serves=uses.serves(b['id']), lots=lots))
    rows.append(uses.vessel())
    doc = dict(schema='thorn-buildings-v1', units='metres east, north, up from water; 70 game units a metre',
               note='A building is one or more joined lots; each lot is one mass with its own floors and roof. Walls run '
                    'counter-clockwise, wall i from a to b with the street on its right hand. Outlines are the outer wall face at floor '
                    'level. Dres, civic and Velothi street walls lean in 8 cm a metre; walls are 0.5 m thick (0.35 m timber and reed).',
               buildings=rows)
    path.write_text(json.dumps(doc, indent=1)+'\n')
    return doc


if __name__ == '__main__':
    doc = publish(); n = [l for b in doc['buildings'] for l in b['lots']]
    print(len(doc['buildings']), 'buildings', len(n), 'lots', sum(len(l['doors']) for l in n), 'doors')
    for b in doc['buildings']:
        ds = [d for l in b['lots'] for d in l['doors']]
        print(f"{b['id']:18s} {b['district']:14s} {b['kind']:9s} lots {[(len(l['storeys']), l['floor'], l['foot'], l['roof']) for l in b['lots']]} doors {len(ds)}")
        if not ds and b['player_can_enter']: print('   NO DOOR')
