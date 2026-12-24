"""Assemble the fort: {piece: Mesh} and placements. Seconds."""
import math, pickle, sys, time
import numpy as np
import shapely as sh
from kit import *
import hill
from lite import shade


def assemble(shaded=True, dressed=True):
    p = Place(); t = time.time(); import props, rampart, crown, gates, court, ranges, river, bluff, fittings
    for f in (rampart, crown, gates, court): [p.world(k, m, 'fort') for k, m in f.build().items()]
    o, doors = ranges.build(); [p.world(k, m, k[6:].replace('_', '.') if k.startswith('House_') else 'fort') for k, m in o.items()]
    p.piece('Door', gates.door()); p.piece('Brazier', fittings.brazier()); K = props.kit(); [p.piece(k, K[k]) for k in ('Skiff', 'LampPost', 'WallLampBox')]
    for at, yaw, lot, slot in doors:
        n = np.array([math.sin(yaw), -math.cos(yaw), 0]); u = np.array([math.cos(yaw), math.sin(yaw), 0]); p.put('Door', at, yaw, 1., f'{lot}|{slot}'); lot not in ('MothBarracks.1', 'MothArms.0', 'MothBond.1') and p.put('WallLampBox', at+n*.17+u*1.12+[0, 0, 2.35], yaw, 1., lot)
    [p.world('GateLeaves'+k, gates.LEAVES[i], 'FortThornmoth|Fort'+k) for i, k in ((1, 'E'), (3, 'W'))]
    at, yaw = gates.DOOR[0]; p.put('Door', at, yaw, (.82, 1., .91), 'MothCaptain|MothCaptain.gate.door')
    for i in (1, 3): a, u, n, y = SIDES[i]; [p.put('Brazier', (*(a+u*(20+g*4.0)+n*3.3), Z-.02), 0., 1., 'fort') for g in (-1, 1)]
    o, h = river.build(hill.height); [p.world(k, m, 'river') for k, m in o.items()]; [p.put(*q, 'river') for q in h]
    clear = sh.union_all([bluff.QUAYS.buffer(1.2), sh.box(-219, -25.5, -205.8, -13), sh.LineString(bluff.ROAD).buffer(3.4), sh.LineString(bluff.TOLL).buffer(3.4), sh.box(X0-1, Y0-1, X1+1, Y1+1), sh.box(-196, -31.5, -187, -26.5), sh.box(-194, -24, -177, -20)]); bluff.place(p, hill.height, clear)
    import outworks, mending; outworks.build(p); p.world('ReedWay', mending.reedway(), 'river'); lie = mending.Lie(np.concatenate(bluff.ROCKS), hill.height); [p.world(k, m, 'fort') for k, m in mending.roots(lie).items()]
    if not dressed: return p
    import yard, growth; p.piece('PlantPot', growth.pot()); [p.put('PlantPot', (x, y, Z+.03 if x < -225 else float(hill.height(x, y))+.03), i*.7, 1., 'fort') for i, (x, y) in enumerate(growth.POTS)]; yard.place(p); p.plants = growth.rows(p); p.lamps = fires(p)
    if shaded: print('shaded', shade.place(p.pieces, p.refs, [hill.landmesh().merged()['land'][0]], skip=('leaf', 'openings', 'land'), store=WORK/'shade.pkl'))
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


def fires(p):
    """Every flame and lamp as a row: a brazier's bed, a lamp's middle."""
    out = []
    for n, at, yaw, sc, own in p.refs:
        k = {'Brazier': ('brazier', FIRE), 'WallLampBox': ('lantern', None), 'LampPost': ('lantern', None)}.get(n)
        if k is None: continue
        lo, hi = p.pieces[n].bounds(); g = [v[0].reshape(-1, 3) for a, v in p.pieces[n].merged().items() if a in ('lampglass', 'paneglass', 'openings')]; c = (np.concatenate(g).min(0)+np.concatenate(g).max(0))/2 if g else np.array([0, 0, k[1] or (lo[2]+hi[2])/2]); s, q = math.sin(yaw), math.cos(yaw); w = np.array([at[0]+c[0]*q-c[1]*s, at[1]+c[0]*s+c[1]*q, at[2]+c[2]]); out.append(dict(kind=k[0], at=w, fixture=n, belongs=own, light=True, **({'width': .72} if k[0] == 'brazier' else {})))
    return out


FIRE = .92


def table(p):
    n = {}
    for r in p.refs: n.setdefault(r[0], [0, p.pieces[r[0]].count]); n[r[0]][0] += 1
    tot = 0
    for k, (c, t) in sorted(n.items(), key=lambda v: -v[1][0]*v[1][1]): print(f'{k:28s}{c:4d} x {t:6d} = {c*t:7d}'); tot += c*t
    print('whole', tot)


def keep(p, f=WORK/'scene.pkl'):
    """What the picture needs and nothing else, for the other Python that has the renderer."""
    f.parent.mkdir(parents=True, exist_ok=True)
    q = dict(pieces={k: m.merged() for k, m in p.pieces.items()}, refs=p.refs, land=hill.landmesh().merged(), fires=p.lamps, plants=p.plants, people=p.people, dressing=p.dressing); f.write_bytes(pickle.dumps(q))


if __name__ == '__main__': p = assemble('--raw' not in sys.argv); table(p); keep(p)
