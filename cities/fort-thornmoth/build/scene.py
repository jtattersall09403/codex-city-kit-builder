"""Assemble the fort: {piece: Mesh} and placements. Seconds."""
import math, pickle, sys, time
import numpy as np
import shapely as sh
from kit import *
import hill, moth, plan, shell
from lite.mesh import Mesh
from lite import shade, collide


def lots(): return [l for k in plan.FORT for l in plan.buildings()[k]['lots']]


def assemble(shaded=True):
    p = Place(); t = time.time(); import props, harbour, uses
    for l in lots(): m, h = shell.shell(l); p.world('House_'+l['id'].replace('.', '_'), m, l['id'])
    import river, bluff, fittings
    o, h = moth.build()
    for k, m in o.items(): p.world(k, m, 'fort')
    p.world('Outworks', moth.outworks(hill.height).add(moth.path(hill.height)), 'fort'); p.piece('Brazier', fittings.brazier()); p.world('TollBar', Mesh().add(uses.tollbar(), (-219., -36., float(hill.height(-219., -36.))+.05), math.pi/4), 'toll')
    K = props.kit(); [p.piece(k, K[k]) for k in ('Skiff', 'LampPost', 'FireBowl', 'GateLeaves', 'DoorPlank')]
    for q in h: p.put(q['piece'], q['at'], q['yaw'], 1., 'fort')
    o, h = river.build(hill.height); [p.world(k, m, 'river') for k, m in o.items()]; [p.put(*q, 'river') for q in h]
    clear = sh.union_all([bluff.QUAYS.buffer(1.2), sh.box(-219, -25.5, -205.8, -13), sh.LineString(bluff.ROAD).buffer(3.4), sh.LineString(bluff.TOLL).buffer(3.4), sh.box(X0-1, Y0-1, X1+1, Y1+1), sh.box(-196, -31.5, -187, -26.5), sh.box(-194, -24, -177, -20)]); bluff.place(p, hill.height, clear)
    if shaded: print('shaded', shade.place(p.pieces, p.refs, [hill.landmesh().merged()['land'][0]], skip=('leaf', 'openings', 'land'), store=WORK/'shade.pkl'))
    print('assembled', len(p.pieces), 'pieces', len(p.refs), 'refs', sum(p.pieces[r[0]].count for r in p.refs), 'triangles', round(time.time()-t, 1), 's'); return p


def table(p):
    n = {}
    for r in p.refs: n.setdefault(r[0], [0, p.pieces[r[0]].count]); n[r[0]][0] += 1
    tot = 0
    for k, (c, t) in sorted(n.items(), key=lambda v: -v[1][0]*v[1][1]): print(f'{k:28s}{c:4d} x {t:6d} = {c*t:7d}'); tot += c*t
    print('whole', tot)


def keep(p, f=WORK/'scene.pkl'):
    """What the picture needs and nothing else, for the other Python that has the renderer."""
    f.parent.mkdir(parents=True, exist_ok=True)
    q = dict(pieces={k: m.merged() for k, m in p.pieces.items()}, refs=p.refs, land=hill.landmesh().merged(), fires=p.lamps, plants=p.plants, people=p.people); f.write_bytes(pickle.dumps(q))


if __name__ == '__main__': p = assemble('--raw' not in sys.argv); table(p); keep(p)
