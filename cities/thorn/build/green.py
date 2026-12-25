"""Thorn's green. What climbs a wall or hangs over one is built to that wall by kits/core/lite/climber.py and lies in the wall's own model.
What grows from earth is a row for the game's own plant (kits/core/lite/plants.py): the city makes the pot, the trough and the bed, bare."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import Point, shape
import plan, skins, walls
from ground import G, district
from lite import climber, plants
from lite.mesh import Mesh

LOOK = climber.Look(cells=skins.LEAVES, leaf='leaf', stem='wood', flower=.6, size=1.24, full=.76, fine=False)
GREEN = climber.Look(cells=skins.LEAVES, leaf='leaf', stem='wood', flower=.12, size=1.24, full=.76, fine=False)
APART = 8.5                                                     # metres between climbers: a few full ones, not a tuft on every wall
SOIL = .6                                                       # the earth of a plant pot, over its foot
TREES = dict(PalmTall=('tallpalm', 9.), PalmMid=('tallpalm', 6.6), TreeSmall=('tree', 5.), TreeWide=('tree', 7.), Cypress=('slim', 5.2))
POTTED = (('palm', 1.55, 1.2), ('fern', .8, 1.2), ('leafy', 1.1, 1.2), ('flowering', 1.2, 1.25), ('palm', 1.8, 1.3), ('shrub', 1.2, 1.1))       # kind, metres tall, metres it may fill


def rows(p):
    """Every plant that grows from earth, out of the placed things and into rows. In a pot unless it stands in a bed or in open country."""
    out, wild, keep = [], [], []; r = plan.rnd('potted')
    for n, at, yaw, sc, own in p.refs:
        if n in ('Reeds', 'BloomHang', 'IvyHang'): continue
        if n in TREES and (own in ('wild', 'fields', 'square') or own == 'shrine'):
            kind, tall = TREES[n]; tall *= float(np.max(sc)); k = plants.KINDS[kind]; tall = float(np.clip(tall, k['least'], k['most'])); row = dict(kind=kind, at=np.array(at, float), tall=round(tall, 2))
            (wild if own in ('wild', 'fields') else out).append(row); continue
        if n in TREES or n in ('Shrub', 'BloomBush', 'PotPalm'):
            if own in ('wild', 'fields'): wild.append(dict(kind='shrub', at=np.array(at, float), tall=1.4)); continue
            s = float(np.max(sc)); bed = own.endswith('|bed'); kind, tall, wide = POTTED[int(r.integers(len(POTTED)))] if n not in TREES else POTTED[(0, 4, 5)[int(r.integers(3))]]
            if bed: out.append(dict(kind='flowering', at=np.array(at, float), tall=1.3, wide=1.5, fixture='built in')); continue
            s = .62 if s < .64 else float(np.clip(s, .85, 1.05)); k = plants.KINDS[kind]; tall = round(max(k['least'], tall*(.72 if s < .7 else r.uniform(.9, 1.12))), 2)
            if s < .7: kind, tall, wide = 'fern', .6, .9
            keep.append(('PlantPot', at, yaw, s, own)); out.append(dict(kind=kind, at=np.array(at, float)+[0, 0, SOIL*s], tall=tall, wide=wide, fixture='built in')); continue
        keep.append((n, at, yaw, sc, own))
    p.refs = keep; p.plants, p.wild = out, wild


def climbers(p, B):
    """Bougainvillea up a wall from a bed at its foot, or over a parapet from a trough behind it."""
    from lite import faces
    T, who = faces.world(p.pieces, p.refs, ()); mat = np.array([k for _, k in who]); shut = np.isin(mat, ('openings', 'paneglass')); lo, hi = T.min(1), T.max(1)
    home = {r[4]: r for r in p.refs if r[0].startswith(('House_', 'Mark_', 'Curtain'))}; r = plan.rnd('climbers'); got = []; seeds = 0; count = dict(climb=0, spill=0, curtain=0, stele=0); tris = 0
    near = lambda q, w=3.2: (hi[:, 0] > q[0]-w) & (lo[:, 0] < q[0]+w) & (hi[:, 1] > q[1]-w) & (lo[:, 1] < q[1]+w) & (hi[:, 2] > q[2]-6.5) & (lo[:, 2] < q[2]+6.5)
    streets = [shape(s['footprint']) for s in district()['spaces'].values()]
    def add(h, m): p.pieces[h[0]].add(m, -np.array(h[1], float), 0., 1.)
    def spot(kind, q, n, w, h, target, look):
        """One plant: the wall read, the plant built, or nothing where the wall has no room for it."""
        nonlocal seeds, tris
        if any(math.dist(q[:2], g[:2]) < APART and abs(q[2]-g[2]) < 7 for g in got): return False
        i = near(q)
        try: face, holes, over = climber.wall(T[i], q, n, w, h if kind == 'climb' else -h, shut[i])
        except ValueError: return False
        full = sum(max(0, min(c, face.L)-max(a, 0))*max(0, min(d, face.H)-max(b, 0)) for a, b, c, d in holes)
        if full > .42*face.L*face.H: return False
        seeds += 1; m = Mesh(); a = np.array([-n[1], n[0], 0.])
        if kind == 'climb': climber.climb(m, face, face.L/2, look, high=min(h-.2, face.H), wide=w-.4, holes=holes, seed=seeds)
        else: climber.spill(m, face, .15, face.L-.15, look, drop=h-.3, holes=holes, over=over, seed=seeds)
        if m.count < 190: return False
        if kind == 'climb':          # its bed: a kerb of dressed stone with earth in it
            c = np.array(q)+np.array([*n, 0])*.24; y_ = math.atan2(a[1], a[0]); m.box('ashlar', (*c[:2], c[2]-.12), (1.3, .46, .34), y_, .75, 1.05, 'b'); m.solid((*c[:2], c[2]+.05), (1.3, .46, .4), y_)
        add(target, m); got.append(np.array(q, float)); tris += m.count; count[kind] += 1; return True
    lots = [(b, l) for b in B.values() for l in b['lots']]; lots = [lots[i] for i in r.permutation(len(lots))]
    for turn_ in range(2):
        for b, l in lots:
            if l['id'] not in home or b['district'] == 'FortThornmoth' or l['style'] in ('reed', 'timber', 'imperial'): continue
            E = [(j, e) for j, e in enumerate(l['edges']) if ':' not in e['faces'] and e['faces'] not in ('curtain', 'open', 'StiltWalk') and e['length'] > 3.6]
            tries = [(e, j, float(t)) for j, e in sorted(E, key=lambda v: -v[1]['length'])[:4] for t in r.permutation((.22, .5, .78))]; high = l['roof'] in ('flat', 'barrel'); want = 'spill' if high and count['spill'] < 30 and (turn_ or count['spill'] <= count['climb']) else 'climb'
            for e, j, t in tries:
                a, c = np.array(e['a'])[:2], np.array(e['b'])[:2]; n = np.array([(c-a)[1], -(c-a)[0]])/np.hypot(*(c-a)); q = a+(c-a)*t
                if not any(s.contains(Point(q+n*1.2)) for s in streets) or count[want] >= 30: continue
                if want == 'spill':
                    top = l['eave']+(.95 if l['roof'] == 'flat' else 0); lean = .09*(top-l['floor'])-.1 if l['roof'] == 'flat' else 0
                    if spot('spill', (*(q-n*max(0, lean)), top), n, min(3.4, e['length']*.7), float(r.uniform(1.5, 2.6)), home[l['id']], LOOK): break
                elif l['eave']-l['floor'] > 3.4 and np.ptp(e['ground']) < 1.2 and not any(d['edge'] == j and abs(d['t']-t)*e['length'] < 1.7 for d in l['doors']):
                    if np.ptp([float(plan.street_level(*(q+n*.4+np.array([-n[1], n[0]])*g))) for g in (-.7, 0, .7)]) < .12 and spot('climb', (*q, float(plan.street_level(*(q+n*.5)))), n, min(3.2, e['length']*.8), min(4.4, l['eave']-l['floor']), home[l['id']], LOOK if r.random() < .7 else GREEN): break
    for w in walls.runs():
        if w['L'] < 9 or count['curtain'] > 9: continue
        t = float(r.uniform(.25, .75)); q = w['a']+(w['b']-w['a'])*t; c = min((x for x in p.refs if x[0].startswith('Curtain')), key=lambda x: math.dist(x[1][:2], q)); in_ = .08*min(w['crest']-w['foot'], 14)
        if spot('spill', (*(q-w['n']*in_), w['crest']), w['n'], 4., 3., c, LOOK): count['spill'] -= 1; count['curtain'] += 1
    m = Mesh(); S = np.concatenate([q[0] for k, rr in p.pieces['Stele'].parts.items() for q in rr])          # the great stone in the square is hung with flower on every side
    for i, (d, z, w, h) in enumerate([(1.35, 8.9, 1.7, 2.4), (1.5, 6.6, 1.9, 2.4), (1.9, 3.6, 2.2, 2.2)]):
        for j in range(4):
            if (i+j) % 3 == 1: continue
            t = j*math.pi/2; n = np.array([math.sin(t), -math.cos(t)])
            try: face, holes, over = climber.wall(S, (*(n*d), z), n, w, -h)
            except ValueError: continue
            seeds += 1; climber.spill(m, face, .1, face.L-.1, LOOK, drop=h-.3, holes=[], over=over, seed=seeds); count['stele'] += 1
    p.pieces['Stele'].add(m); tris += m.count
    p.climbers = got; print('climbers', count, tris, 'triangles'); return count

