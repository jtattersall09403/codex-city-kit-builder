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
    p.piece('Door', gates.door()); p.piece('Brazier', fittings.brazier()); K = props.kit(); [p.piece(k, K[k]) for k in ('LampPost', 'WallLampBox')]; import river as rv; p.piece('Skiff', rv.skiff())
    for at, yaw, lot, slot in doors:
        n = np.array([math.sin(yaw), -math.cos(yaw), 0]); u = np.array([math.cos(yaw), math.sin(yaw), 0]); p.put('Door', at, yaw, 1., f'{lot}|{slot}'); lot not in ('MothBarracks.1', 'MothArms.0', 'MothBond.1') and p.put('WallLampBox', at+n*.17+u*1.12+[0, 0, 2.35], yaw, 1., lot)
    p.piece('Flue', fittings.flue()); [p.put('Flue', q, yaw, 1., 'fort') for q, yaw in FLUES]
    [p.world('GateLeaves'+k, gates.LEAVES[i], 'FortThornmoth|Fort'+k) for i, k in ((1, 'E'), (3, 'W'))]
    at, yaw = gates.DOOR[0]; p.put('Door', at, yaw, (.82, 1., .91), 'MothCaptain|MothCaptain.gate.door')
    for i in (1, 3): a, u, n, y = SIDES[i]; [p.put('Brazier', (*(a+u*(20+(2.0 if (i, g) == (1, 1) else g*4.0))+n*3.3), Z-.02), 0., 1., 'fort') for g in (-1, 1)]          # the toll's north bowl stands clear of the guard's thatch and of the root beside it
    o, h = river.build(hill.height); [p.world(k, m, 'river') for k, m in o.items()]; [p.put(*q, 'river') for q in h]
    clear = sh.union_all([bluff.QUAYS.buffer(1.2), sh.box(-219, -25.5, -205.8, -13), sh.LineString(bluff.ROAD).buffer(3.4), sh.LineString(bluff.TOLL).buffer(3.4), sh.box(X0-1, Y0-1, X1+1, Y1+1), sh.box(-196, -31.5, -187, -26.5), sh.box(-194, -24, -177, -20)]); bluff.place(p, hill.height, clear)
    import outworks, mending; outworks.build(p); p.world('CoveredWay', mending.reedway(), 'river'); lie = mending.Lie(np.concatenate(bluff.ROCKS), hill.height); [p.world(k, m, 'fort') for k, m in mending.roots(lie).items()]
    if not dressed: return p
    import yard, growth; p.piece('PlantPot', growth.pot()); [p.put('PlantPot', (x, y, Z+.03 if x < -225 else float(hill.height(x, y))+.03), i*.7, 1., 'fort') for i, (x, y) in enumerate(growth.POTS)]; yard.place(p); p.plants = growth.rows(p); p.lamps = fires(p)
    if shaded: print('shaded', shade.place(p.pieces, p.refs, [hill.landmesh().merged()['land'][0]], skip=('leaf', 'openings', 'land'), store=WORK/'shade.pkl'))
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


# above each hearth of the four rooms: (its place, foot sunk in the roof; its turn). The captain's stands off the higher roof beside it
FLUES = [((-252.97, -17.22, 13.5), 0.), ((-237.75, -20.1, 15.35), math.pi/2), ((-233.70, -52.78, 16.8), 0.), ((-259.36, -52.78, 16.8), 0.)]


def fires(p):
    """Every flame and lamp as a row: a brazier's bed, a lamp's middle."""
    out = []
    for n, at, yaw, sc, own in p.refs:
        k = {'Brazier': ('brazier', FIRE), 'WallLampBox': ('lantern', None), 'LampPost': ('lantern', None)}.get(n)
        if k is None: continue
        lo, hi = p.pieces[n].bounds(); g = [v[0].reshape(-1, 3) for a, v in p.pieces[n].merged().items() if a in ('lampglass', 'paneglass', 'openings')]; c = (np.concatenate(g).min(0)+np.concatenate(g).max(0))/2 if g else np.array([0, 0, k[1] or (lo[2]+hi[2])/2]); s, q = math.sin(yaw), math.cos(yaw); w = np.array([at[0]+c[0]*q-c[1]*s, at[1]+c[0]*s+c[1]*q, at[2]+c[2]]); out.append(dict(kind=k[0], at=w, fixture=n, belongs=own, light=True, **({'width': .72} if k[0] == 'brazier' else {})))
    import court; out.append(dict(kind='forge', at=np.array(court.FORGE), fixture='CourtWorks', belongs='fort', light=True, width=.62)); out += [dict(kind='smoke', at=np.array(q)+[0, 0, 1.95], fixture='Flue', belongs='fort', light=False) for q, _ in FLUES]; return out


FIRE = .92


def standins(p):
    """The game's own furniture as our pictures show it: [mesh, place, yaw]. Never exported."""
    import sys; sys.path.append(str(SITE/'interior')); import joinery as J, loose, wares; from masons import IRON; M = Mesh_ = mesh.Mesh; bank = {}; out = []
    def fish():
        m = M(); from carpentry import trunk, bind; from lite import craft
        for x in (-1.1, 1.1): trunk(m, (x, -.7, 0), (x, .05, 2.3), .05, .04, .9, 5); trunk(m, (x, .7, 0), (x, -.05, 2.3), .05, .04, .9, 5); bind(m, (x, 0, 2.15), (0, 0, 1), .14, 4, .018)
        for z, y in ((2.18, 0), (1.35, .30), (1.35, -.30)): trunk(m, (-1.25, y, z), (1.25, y, z), .032, .03, .95, 5); [m.add(loose.fish1(), (x, y, z-.03)) for x in np.arange(-.95, 1., .24)]
        return m
    def chop(): m = M(); m.lathe('spar', (0, 0, 0), [(.34, 0), (.32, .4), (0, .41)], 10, [.7, .95, 1.05]); m.beam('spar', (.02, 0, .44), (.45, .12, .86), .03, .04, 1.1); m.box('metal', (.0, -.01, .38), (.05, .20, .14), .25, 1.2, .8); [m.add(wares.faggot(1), (.55, .35, 0), .8)]; return m
    def bench2(): m = M(); m.add(J.bench_(1.5)); m.quad('spar', (-.72, .15, .62), (.72, .15, .62), (.72, .20, .92), (-.72, .20, .92), [(0, .02), (.7, .02), (.7, .11), (0, .11)], .9); m.quad('spar', (.72, .17, .62), (-.72, .17, .62), (-.72, .22, .92), (.72, .22, .92), [(0, .02), (.7, .02), (.7, .11), (0, .11)], .6); [m.beam('spar', (x, .14, 0), (x, .22, .95), .07, .06, .8) for x in (-.68, .68)]; return m
    def frame():          # the held stand is 1.6 wide and 2.2 high: posts, a rail, the shields on it
        m = M().add(J.shields_(1.5), (0, 0, .95))
        for x in (-.74, .74): m.beam('spar', (x, .10, 0), (x, .10, 2.2), .08, .08, .85, ends=True); m.beam('spar', (x, -.38, .05), (x, .42, .05), .10, .09, .8, ends=True)
        for z in (.55, 2.05): m.beam('spar', (-.76, .10, z), (.76, .10, z), .07, .06, .95)
        return m
    W = {'armour bench': J.workbench_, 'grindstone': J.grind_, 'straw post': J.post_, 'weapon rack': J.spearrack_, 'shield stand': frame, 'back bench': bench2, 'bench': J.bench_, 'store barrel': lambda: J.barrel_(3), 'tall jar': J.jar_, 'fort pike stand': J.pikestand_, 'fort oar rack': J.oarrack_, 'chopping block': chop, 'fish frame': fish, 'small table': lambda: J.table_(1.1, .6, .8), 'stool': J.stool_, 'deep basket': lambda: J.basket_(1), 'fish basket': lambda: J.basket_(3), 'net basket': lambda: wares.basket(None, .27, .4)}
    for rows in p.dressing.values():
        for r in rows:
            n = r.get('piece')
            if n in W: bank.get(n) or bank.__setitem__(n, (lambda m: (oursheet(m), m)[1].merged())(W[n]())); out.append((n, bank[n], tuple(map(float, r['at'])), float(r['yaw'])))
    return out


def table(p):
    n = {}
    for r in p.refs: n.setdefault(r[0], [0, p.pieces[r[0]].count]); n[r[0]][0] += 1
    tot = 0
    for k, (c, t) in sorted(n.items(), key=lambda v: -v[1][0]*v[1][1]): print(f'{k:28s}{c:4d} x {t:6d} = {c*t:7d}'); tot += c*t
    print('whole', tot)


def keep(p, f=WORK/'scene.pkl'):
    """What the picture needs and nothing else, for the other Python that has the renderer."""
    f.parent.mkdir(parents=True, exist_ok=True)
    q = dict(pieces={k: m.merged() for k, m in p.pieces.items()}, refs=p.refs, land=hill.landmesh().merged(), fires=p.lamps, plants=p.plants, people=p.people, dressing=p.dressing, held=standins(p)); f.write_bytes(pickle.dumps(q))


if __name__ == '__main__': p = assemble('--raw' not in sys.argv); table(p); keep(p)
