"""The wreck as the game reads her. python cities/wreck/export.py      (NIFLY names nifly's folder)

draft/Data (not committed): models and sheets. draft/: bases.json, refs.jsonl, interactions.json, land and spots for the outside.
draft/rooms/PaleHarvest/: room.json and survey/placements.json for the hold. Both are laid over in the models themselves
(form.HEEL), since a placement of ours turns only about the upright.
"""
import json, math, shutil, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1]/'kits/core')]
from lite import nif, dds, craft
from lite.mesh import Mesh
import form, hold, ship, shore
from form import lay, heel, FLOOR, DOOR
U = 70; PRE = 'ARGWre'; SPACE = 'Wreck'; ROOM = 'PaleHarvest'; D = HERE/'draft'
PIN = (241008.6, 134553.6); AT = (PIN[0]+22*U, PIN[1], -9.5*U); BEAR = math.radians(58)          # her keel's middle; the bow 58 degrees south of east, turns run clockwise
WATER = .80          # the inside's water stands this high over her keel's line: a hand deep along the low side, the middle dry
LOOKS = dict(hull=dict(gloss=35, spec=.35, solid='wood'), lining=dict(gloss=45, spec=.45, solid='wood'), sack=dict(gloss=15, spec=.15, solid='cloth'), iron=dict(gloss=80, spec=.6, solid='metal'), growth=dict(gloss=20, spec=.2, cutout=True, two=True, solid='cloth'), gleam=dict(gloss=10, spec=0., glow=2.2, tint=(.55, 1., .8)))
SIZES = dict(hull=2048, lining=2048, sack=1024, iron=1024, growth=1024, gleam=64)


def world(p, z0=AT[2]):
    c, s = math.cos(BEAR), math.sin(BEAR); x, y, z = lay(p); return [round(AT[0]+U*(x*c+y*s), 1), round(AT[1]+U*(y*c-x*s), 1), round(z0+U*z, 1)]


def solids(m, a, b):
    """The hull as a player meets it from outside: convex lengths of the whole body, and her bulwarks."""
    X = ship.XS[a:b+1]; cut = [X[i] for i in range(0, len(X), 2)]; cut = cut if cut[-1] == X[-1] else cut+[X[-1]]
    for p, q in zip(cut, cut[1:]):
        m.hull([form.skin(x, z, s) for x in (p, q) for z in (0, .8, 2., 3.6, float(form.deck(x))) for s in (-1, 1)])
        for s in (-1, 1): m.hull([form.skin(x, float(form.deck(x))+h, s, o) for x in (p, q) for h in (-.1, form.RAIL+.1) for o in (0, -.2)])


def outside():
    n = len(ship.XS)-1; k = 11; r = {}
    r['HullAft'] = ship.hull(0, k); solids(r['HullAft'], 0, k); r['HullFore'] = ship.hull(k, n); solids(r['HullFore'], k, n)
    m = ship.decks(); r['Decks'] = m
    for s in (-1, 1): m.hull([(x, s*(float(form.half(x, form.deck(x)))-o), float(form.deck(x))+h) for x in (-12.9, -7.4) for o in (.30, .48) for h in (0, 1.7)])
    m.hull([(3.6+a*2., b*1.45, float(form.deck(3.6))+h) for a in (-1, 1) for b in (-1, 1) for h in (-.1, .42)]); m.hull([(10.2+a*.3, b*1.6, float(form.deck(10.2))+h) for a in (-1, 1) for b in (-1, 1) for h in (-.1, 1.1)])
    m, (c, A, E, b) = ship.rig(); r['Rig'] = m; f = ship.mast_line(form.DECK-.3)
    def bar(p, q, w): p, q = np.asarray(p, float), np.asarray(q, float); d = craft.unit(q-p); u = craft.unit(np.cross(d, [.3, .2, 1])); v = np.cross(d, u); m.hull([e+u*i*w+v*j*w for e in (p, q) for i in (-1, 1) for j in (-1, 1)])
    bar(f, b, .20); bar(A, E, .10); bar((7.75, -.55, float(form.deck(8.2))+.3), ship.mast_line(8.55)+[.12, -.4, 0], .18); bar((12.2, 0, float(form.deck(12.2))+.35), (18.6, .1, 8.6), .15)
    m = ship.frame(); ship.grown(m); r['Skin'] = m
    return r


def far(m):
    """Her mast and yard for the distance: bare tapered bars, nothing under the water's face."""
    g = Mesh(); a, b = ship.mast_line(8.8), ship.mast_line(ship.TOP); c = ship.mast_line(ship.YARD); u = craft.unit([.10, 1, .20])
    from cargo import HULL
    ship.tapered(g, a, b, .20, .11, 5, n=2); ship.tapered(g, c-u*4.3, c+u*4.6, .11, .09, 4, n=2)
    for s0, s1, l in ((-4, -1.9, 1.5), (-1.9, -.2, 1.), (.5, 2.3, .8), (2.4, 4.4, 1.3)): p, q = c+u*s0, c+u*s1; g.quad('hull', p, q, q-[0, 0, l], p-[0, 0, l], None, 1.2); g.quad('hull', q, p, p-[0, 0, l], q-[0, 0, l], None, 1.2)
    return g


SPOTS = {          # name: (where in the ship's frame, which way in degrees left of the bow, what it is for)
    'npc.mn07.drowned-captain': ((-10.55, -.55, FLOOR), 0, 'the captain, his back to the strongbox, looking down the hold'),
    'thing.mn07.strongbox': ((-12.0, -.45, FLOOR), 0, 'the strongbox against her stern, its lid to the bow'),
    'npc.mn07.crew-1': ((8.7, -.55, FLOOR), 180, 'walks between the foot of the stair and the bow; the cargo hides whoever comes down'),
    'npc.mn07.crew-2': ((.45, 1.6, FLOOR), 0, 'stands in the wet on the low side'),
    'npc.mn07.crew-3': ((-.85, -1.25, FLOOR), 0, 'the mate, in the high aisle'),
    'npc.mn07.crew-4': ((-7.35, 1.65, FLOOR), 90, 'just inside the after hold, turned to her side')}


def main():
    R = {k: heel(m) for k, m in outside().items()}; leaf = heel(ship.leaf()); N = {k: heel(m) for k, m in hold.pieces().items()}; S = shore.pieces()
    shutil.rmtree(D/'Data', ignore_errors=True); M = D/'Data/meshes/Argonia'/SPACE; P = lambda k: M/f'{PRE}{k}.nif'
    A = [dict(path=P(k), parts=m.merged(), boxes=m.boxes, hulls=m.hulls) for k, m in [*R.items(), *S.items(), ('Port', leaf), *((f'In{k}', m) for k, m in N.items())]]
    A += [dict(path=P('Rig_lod_0'), parts=heel(far(None)).merged(), boxes=[], hulls=[], far=True)]
    C = nif.write(A, f'Argonia\\{SPACE}', LOOKS); T = dds.sheets(SIZES, HERE/'maps', D/'Data/textures/Argonia'/SPACE, {'growth'}, {'gleam'})
    ob = lambda m: [*(math.floor(v*U) for v in m.bounds()[0]), *(math.ceil(v*U) for v in m.bounds()[1])]
    J = lambda f, v: ((D/f).parent.mkdir(parents=True, exist_ok=True), (D/f).write_text(json.dumps(v, indent=1)+'\n'))
    J('bases.json', {PRE+k: dict(model=f'Argonia\\{SPACE}\\{PRE}{k}.nif', sig='DOOR' if k == 'Port' else 'STAT', obnd=ob(m)) for k, m in [*R.items(), *S.items(), ('Port', leaf)]})
    rows = [dict(id=f'wreck/{k.lower()}', key=PRE+k, section='Wreck', pos=[round(v, 1) for v in AT], turn=round(BEAR, 6), scale=1, what=w) for k, w in (('HullAft', 'her hull, the after length'), ('HullFore', 'her hull, the fore length'), ('Decks', 'deck, hatch, windlass and the open stern house'), ('Rig', 'the leaning mast with its one yard, and what fell against it'), ('Skin', 'the frame of her loading port, barnacles and weed'))]
    rows.append(dict(id='wreck/port', key=PRE+'Port', section='Wreck', pos=world(ship.leafplane(-DOOR['wide']/2, DOOR['sill'])+[0, -.02, 0]), turn=round(BEAR, 6), scale=1, what='the lid of her loading port: the way into the hold'))
    (D/'refs.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    J('interactions.json', [dict(id='wreck/port', slot=ROOM, building='wreck', kind='entry', key=PRE+'Port', pos=rows[-1]['pos'], turn=rows[-1]['turn'])])
    for f in ('fires', 'lights', 'plants', 'occlusion', 'reservations'): J(f+'.json', [])
    I = lambda p: [round(float(v), 3) for v in np.array(lay(p))-[0, 0, WATER]]
    zs = lambda a, b: [I((x, s*(hold.wide(x, FLOOR)-.1), FLOOR))[:2] for x, s in ((a, -1), (b, -1), (b, 1), (a, 1))]
    way = [(7, -2.4, 2.95), (5.9, -2.55, 2.95), (3.0, -2.5, FLOOR), (2.8, -1.25, FLOOR), (-.7, -1.25, FLOOR), (-3.4, -1.25, FLOOR), (-5.6, -.4, FLOOR), (-6.8, -.4, FLOOR), (-7.4, -.95, FLOOR), (-10.5, -.55, FLOOR)]
    door = ship.leafplane(0, DOOR['sill'])+[0, -.02, 0]
    rec = dict(shell=ROOM, building='wreck', slot=ROOM, title='The Pale Harvest', arrival=[*I((7, -2.35, 2.95)), 0.], doors=[dict(slot=ROOM, room='hold', position=[*I(door), 0.], arrival=[*I((7, -2.35, 2.95)), 0.], width=DOOR['wide'], height=DOOR['high'])],
               rooms=[dict(id='hold', floor=round(FLOOR-WATER, 3), headroom=3.6, outline=zs(hold.BULK+.1, 11.)), dict(id='after hold', floor=round(FLOOR-WATER, 3), headroom=3.6, outline=zs(-12.4, hold.BULK-.1))],
               lights=[dict(at=[round(float(v), 3) for v in np.array(lay(p))-[0, 0, WATER]], colour=[.55, .95, .85], kind='daylight', strength=30) for p in hold.GLEAMS], fires=[], plants=[],
               checks={k: I(p) for k, (p, _, _) in SPOTS.items()}, routes={'from the port to the captain': [I(p) for p in way], 'along the low side': [I(p) for p in ((3.0, -1.25, FLOOR), (.45, -1.25, FLOOR), (.45, 1.6, FLOOR), (-3.3, 1.55, FLOOR), (-5.6, .3, FLOOR), (-7.2, 1.2, FLOOR))]},
               views={'coming in': [I((7, -2.35, 4.6)), I((-5, .6, 1.6)), 20], 'the after hold': [I((-6.6, -.4, 2.7)), I((-12, -.3, 1.6)), 20]},
               reserves=[dict(id=k, role='stand' if k.startswith('npc') else 'strongbox', position=[*I(p), round(math.radians(t), 4)], extent=[.9, .9, 1.9] if k.startswith('npc') else [.6, 1.1, .7], note=w) for k, (p, t, w) in SPOTS.items()], uses=[], serves=[])
    J(f'rooms/{ROOM}/room.json', rec); J(f'rooms/{ROOM}/survey/placements.json', [dict(mesh=f'{PRE}In{k}', type='STAT', slot=None, position=[0, 0, -WATER*U], yaw=0, scale=1, section=ROOM) for k in N])
    J('spots.json', [dict(id=k, need='mn07', kind='stand', metres=I(p), turn=round(math.radians(-t+90), 4), **{'for': w}) for k, (p, t, w) in SPOTS.items()])
    big = {k: v for k, v in C.items() if v['triangles'] > 6000 or v['shapes'] > 8}; print('outside', sum(C[PRE+k]['triangles'] for k in [*R, 'Port']), 'triangles; inside', sum(C[f'{PRE}In{k}']['triangles'] for k in N), 'triangles,', sum(C[f'{PRE}In{k}']['shapes'] for k in N), 'draws,', len(N), 'things; sheets', len(T)); print('over 6,000:', {k: v['triangles'] for k, v in big.items()})
    (D/'counts.json').write_text(json.dumps(C, indent=0)+'\n')


if __name__ == '__main__': main()
