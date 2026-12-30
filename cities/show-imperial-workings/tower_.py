"""The sunken watchtower: three drums that lean each its own way out of the swamp, a well stair down through floors that have gone under, and a stable held up by roots."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import cover, craft, wares, works
import cut, dress, drift, land, sets, tower, vault                                        # noqa: F401
from looks import BAY, DYES, F, I, W
H_ = 5.28; T = tower; X = lambda i: i*BAY; P = T.polar; HA = -.36; WATER = -7.45


def ring(d, l, z, way='s', names=('north', 'east', 'south', 'west'), only='NESW'):
    """Four box zones round a ring room, called l1 to l4 from the north by the east."""
    for k, (c, lo, hi, w) in enumerate((('N', (-2.7, 3.15), (2.7, 6.24), 'e'), ('E', (3.15, -2.7), (6.24, 2.7), 's'), ('S', (-2.7, -6.24), (2.7, -3.15), 'e'), ('W', (-6.24, -2.7), (-3.15, 2.7), 's'))):
        if c in only: d.zone(l+c, (*lo, z), (*hi, z+3.5), names[k], w)


def inside():
    d = Space('SunkenTower', 'The well stair', 'hall', 'outlaws', 'the well water, which heals the first time it is drunk; the garrison\'s strongbox; Legion arms on the walls of the drowned guardroom')
    d.put(T.storey, (0, 0, 0), hearth=HA, slits=(.38, 1.2, 2.3, 3.3), door=-2.15, seed=1); d.put(T.storey, (0, 0, -BAY), slits=(.9, 2.2), door=0., seed=2, hearth=math.pi/2); d.put(T.storey, (0, 0, -2*BAY), slits=(), broken=.75, seed=3, timber=True)
    for k, z in enumerate((BAY, 0, -BAY, -2*BAY)): d.put(T.shaft, (0, 0, z), seed=k % 2, stair=k < 3 and k != 0, slip=(9, 10) if k == 2 else None) if k != 3 else d.put(T.shaft, (0, 0, z), seed=1, stair=False)
    # the top of the shaft, open to the sky through broken joists, and its pool
    m = Mesh(); A = np.linspace(0, T.TAU, 25); m.poly('iwglass', [P(a, 2.6, 8.0) for a in A[:-1]][::-1], [(.5+.2*math.cos(a), .5+.2*math.sin(a)) for a in A[:-1]][::-1], .8); [craft.member(m, P(a, 2.7, 7.4-.2*i), P(a+2.9, 2.7 if i % 2 else 1.1, 7.4-.5*i), .2, .22, W, 'beam0', seed=i, col=.5) for i, a in enumerate((.3, 1.5, 2.2))]; T.ringwall(m, 2.55, 2*BAY-.05, 2*BAY+.1, 'iwstone', True, n=24); d.own('TowerTop', m)
    m = Mesh(); m.poly('iwearth', [P(a, 2.6, 0) for a in A[:-1]], None, (.6, .7, .55)); m.solid((0, 0, -.2), (5.2, 5.2, .4)); d.own('TowerSump', m, (0, 0, -2*BAY+.02)); d.put(T.wellhead, (0, 0, -2*BAY))
    d.put(dress.gangway, (0, 0, 0), a=(-.3, -2.5, .02), b=(-.3, -3.2, .02), w=1.4, name='Sill', rail=False, foot=-.1, section='mending') if False else None
    d.pool([P(a, 6.35, 0)[:2] for a in A[:-1]], WATER)
    d.bounds = ((-6.4, -6.4, -2*BAY), (6.4, 6.4, BAY))
    # the marsh, coming in
    for a, z, s, h, n in ((.86, 0, 1, 3.5, 4), (2.72, 0, 2, 3.2, 3), (1.5, -2*BAY, 4, 3.6, 5)): d.put(dress.boughroot, P(a, 6.26, z), a-math.pi/2, seed=s, high=h, out=1.5, n=n, thick=.19, section='marsh')
    m = Mesh(); dress.line(m, P(.62, 3.12, 2.95), P(.80, 6.15, 2.85), 4, 5); dress.line(m, P(1.55, 3.12, 3.0), P(1.95, 6.15, 2.8), 4, 6); dress.cloth(m, P(-.98, 6.18, 2.75), P(-.80, 6.18, 2.70), 1.15, 'rust', 8, ragged=.2); dress.cloth(m, P(.06, 6.18, 2.5), P(.22, 6.18, 2.45), 1.35, 'rust', 3, ragged=.16); dress.cloth(m, P(3.62, 6.18, 2.6), P(3.86, 6.18, 2.6), 1.6, 'olive', 4, ragged=.12)
    craft.rope(m, [(.05, -1.45, 7.6), (.05, -1.45, 1.75)], .016, F); craft.turned(m, (.05, -1.45, 1.25), (0, 0, 1), [(0, .13), (.02, .15), (.30, .19), (.32, .17)], W, 'beam1', 10, .8); [craft.rope(m, [(.05, -1.45, 1.75), (.05+q*.17, -1.45, 1.55)], .010, F) for q in (-1, 1)]; d.own('TowerCloth', m, section='mending')
    for at, yaw, s in ((P(.75, 5.0, -4.6), .3, 0), (P(2.6, 5.4, -.5), 1., 1), (P(5.2, 5.2, -4.6), 0, 1)): d.put(dress.roots, at, yaw, seed=s, drop=[2.6, 3.4][s], n=8, thick=.11, section='marsh')
    for a, z, s in ((2.35, 0, 0), (.95+.9, -2*BAY, 1), (3.6, -2*BAY, 0)): d.put(dress.wallroots, P(a, 6.24, z), a-math.pi/2, seed=s, n=6, section='marsh')
    d.put(drift.spill, P(1.5, 4.6, -2*BAY), .4, seed=0, section='fallen'); d.put(drift.fall, P(3.9, 5.0, -2*BAY), 1., seed=2, half=(1.1, .9, 1.1), n=20, section='fallen')
    for k, (a, r_, h_) in enumerate(((.35, 4.9, (1.2, .9)), (-.95, 5.5, (1.1, .5)), (1.4, 4.6, (1.2, .9)), (-1.9, 4.4, (1.3, .9)))): d.put(dress.muck, P(a, r_, 0), a, seed=k % 4, half=h_, straw=120, section='mending')
    m = Mesh(); dress.line(m, P(-1.30, 6.1, 2.9), P(-.62, 6.1, 2.85), 6, 21, sag=.25, long=(.4, .75), wide=(.35, .6)); dress.line(m, P(-1.05, 3.4, 3.3), P(-.52, 6.0, 3.1), 5, 23, sag=.2, long=(.35, .6), wide=(.3, .5)); d.own('TowerWash', m, section='mending')
    for a, k, z_, h_ in ((-.80, 3, 1.55, 9), (-.60, 4, 1.72, 2)): d.put(dress.pegrail, P(a, 6.22, 0), a-math.pi/2, seed=k, wide=1.1, z=z_, hang=h_, section='fixed')
    # the crew's own, on the walls and underfoot
    for a, k, z_ in ((-1.18, 0, 1.70), (2.05, 1, 1.66), (1.75, 2, 1.62)): d.put(dress.pegrail, P(a, 6.22, 0), a-math.pi/2, seed=k, wide=1.4, z=z_, hang=(1, 2, 3)[k], section='fixed')
    for a, k in ((-.66, 0), (-1.55, 1), (2.75, 0)): d.put(dress.net, P(a, 6.20, 0), a-math.pi/2, seed=k, wide=1.7, z=2.75 if a < 0 else 2.3, drop=.7, section='mending')
    for a, r_, k, q in ((-1.15, 5.1, 0, 1.25), (-.70, 4.4, 1, .9), (.7, 4.8, 2, 1.1), (3.3, 4.9, 0, 1.)): d.put(dress.litter, P(a, r_, .0), a, seed=k, r=q, section='mending')
    # the Legion's own
    for a, z, k in ((-.62, -BAY, 'bunk'), (.62, -BAY, 'bunk'), (2.75, -BAY, 'bunk'), (3.55, -BAY, 'bunk'), (2.9, -2*BAY, 'arms'), (3.3+.95, -2*BAY, 'arms'), (-.35, -2*BAY, 'arms')):
        at = P(a, 6.10 if k == 'bunk' else 6.16, z); d.put(dress.bunk, at, a-math.pi/2, seed=int(a*3) % 2, section='fixed') if k == 'bunk' else d.put(dress.armsrack, at, a-math.pi/2, wide=1.6, section='fixed')
    d.put(dress.armsrack, P(.62, 6.16, 0), .62-math.pi/2, wide=1.4, section='fixed'); d.put(dress.shackles, P(2.6, 6.24, -2*BAY), 2.6-math.pi/2, seed=1, section='fixed')
    m = Mesh(); T.ringwall(m, 6.275, -7.9, WATER+.30, 'iwbrick', True, n=40, col=np.array([.34, .42, .24])); T.ringwall(m, 3.03, -2*BAY, WATER+.26, 'iwstone', False, holes=[(T.SOUTH, .82, -2*BAY, 0)], n=26, col=np.array([.40, .48, .28])); d.own('TowerTide', m, section='marsh')          # how high it stands in the wet months
    d.own('TowerBunkDown', T.tilt(dress.bunk(seed=1, made=False), 62, 14), P(-.55, 4.5, -8.0), .9, section='fallen'); m = Mesh(); g = np.random.default_rng(6)
    for i in range(9): a_ = g.uniform(-1.3, .9); q_ = P(a_, g.uniform(3.6, 5.6), WATER+.015); v_ = g.uniform(0, 3); craft.member(m, q_-[.5*math.cos(v_), .5*math.sin(v_), 0], q_+[.5*math.cos(v_), .5*math.sin(v_), .02], .20, .045, W, f'board{i % 4}', seed=i, col=.55)
    d.own('TowerDrift', m, section='fallen'); [d.put(dress.pads, P(a_, 4.6, WATER+.01), a_, seed=k, r=1.1, n=26, section='marsh') for k, a_ in enumerate((-.9, .1))]
    d.put(dress.gangway, (0, 0, 0), a=(1.6, 3.4, WATER+.12), b=(-3.0, 4.2, WATER+.10), w=1.1, rail=False, foot=-2*BAY, section='mending')
    # doors
    a = -2.15; t = np.array([math.sin(a), -math.cos(a), 0]); d.put(vault.leaf_wood, P(a, 6.42, .02)+t*.59, a+math.pi/2+math.pi, w=1.18, h=2.12, head=.2, name='DoorOakSquare', section='door', id='SunkenTower/tower-door'); d.door('tower-door', P(a, 6.35, 0), math.degrees(math.atan2(-math.cos(a), -math.sin(a))), 'outside', 'ARGWrkDoorOakSquare')
    d.put(vault.leaf_wood, (6.42, -.59, -BAY+.02), math.pi/2, w=1.18, h=2.12, head=.2, name='DoorOakSquare', section='door', id='SunkenTower/tower-stable'); d.door('tower-stable', (6.35, 0, -BAY), 270, 'SunkenStable', 'ARGWrkDoorOakSquare')
    # light
    d.fire('hearth', 'hearth', P(HA, 6.42, .10), 1.15, light=False, why='its light is a row of its own, out in the room'); d.glow(P(HA, 5.25, .95), (1., .62, .30), 7.5, kind='fire glow', watts=58.); d.ambient = (.085, .076, .060); d.glow(P(-1.15, 4.9, 1.9), (1., .72, .42), 4.6, kind='candle glow', watts=16.); d.glow(P(.7, 4.8, 1.9), (1., .72, .42), 4.6, kind='candle glow', watts=14.); d.fire('hearth-low', 'coals', (0, 6.42, -BAY+.10), .9)
    for id, a, r, z in (('door', -2.55, 3.02, 2.2), ('east', .95, 3.02, 2.1), ('north', 2.0, 3.02, 2.1), ('west', 3.0, 3.02, 2.1), ('low-e', -.1+.35, 3.02, 2.1-BAY), ('low-w', 3.3, 3.02, 2.1-BAY), ('low-n', 1.9, 3.02, 2.1-BAY)): d.lamp(id, P(a, r, z), a+math.pi/2)
    d.glow((0, 0, 6.6), (.66, .80, .86), 9., watts=230.); d.glow((0, 0, 1.0), (.60, .76, .80), 6., watts=60.); d.glow((0, 0, -4.4), (.50, .70, .72), 6., watts=42.); d.glow(P(.75, 4.7, -6.6), (.55, .80, .66), 7., kind='water glow', watts=62.); d.glow(P(-.6, 4.7, -6.3), (.62, .82, .74), 7., kind='water glow', watts=48.); d.lamp('sump', P(3.8, 3.02, -2*BAY+2.2), 3.8+math.pi/2)
    ring(d, 'A', 0, only='NEW'); ring(d, 'B', -BAY, only='NEW'); ring(d, 'C', -2*BAY, only='EW')
    H = dict(held=held, owner='outlaws'); L = lambda *a, **k: sets.lay(d, *a, **{**H, **k})
    L('AN', 'mess', 1, 1., walls='n', user='the crew'); O = 'the crew'; Q = lambda id, piece, a, r, turn, *k, **q: d.stand(id, piece, P(a, r, 0), turn, *k, **q); q2 = math.pi/2
    Q('table', 'small table', -.42, 4.50, HA-q2+.15, 'table', 'a stolen table, for dice and sharing out', items=['bread', 'ale', 'coin', 'candle', 'bowl', 'cheese', 'iron dagger'], user=O); Q('stool-1', 'stool', -.17, 4.65, 1.0, 'seat', 'drawn to the fire', user=O); Q('stool-2', 'stool', -.70, 4.45, 2.6, 'seat', 'drawn to the fire', user=O)
    Q('pallet-1', 'sleeping pallet', -.95, 5.42, -.95, 'bed', 'nearest the fire, and fought for', user=O); Q('pallet-2', 'sleeping pallet', -1.40, 5.42, -1.40, 'bed', 'for whoever has the late watch', user=O); Q('cask', 'store barrel', -.62, 5.62, -.63-q2, 'container', 'ale off the Gideon road', owner=O, contents='food'); Q('wood', 'firewood', -.02, 5.80, -.02-q2, 'store', 'bunks and beams, split for the fire'); Q('crates', 'stack of crates', -1.02, 3.42, -1.02+q2, 'store', 'stencilled for somebody else', items=['lantern', 'bottle', 'bread'], owner=O); Q('chest', 'household chest', .28, 5.80, .28-q2, 'container', 'the shares, before they are shared', owner=O, contents='stock', lock=2); d.shelf('wall', P(-1.24, 6.22, 0), -1.24-q2, ['bottle', 'crock', 'candle', 'bowl', 'food wine bottle', 'book:The Blackwater War Volume III'], owner=O, high=1.6); d.shelf('wall2', P(-.60, 6.22, 0), -.60-q2, ['candle', 'ale', 'horn', 'bottle'], wide=.8, owner=O, high=1.7); Q('mat', 'rush rug', -1.12, 4.55, -1.12, 'dressing', 'something dry to stand on')
    None; [d.stand(f'west-{k}', pc, P(a, r, 0), t, rl, w, items=it, **q) for k, (pc, a, r, t, rl, w, it, q) in enumerate((('stack of crates', 3.40, 5.70, 3.40-math.pi/2, 'store', 'off a Gideon cart', None, {}), ('stack of small casks', 3.72, 5.70, 3.72-math.pi/2, 'store', 'not yet opened', None, {})))]; L('BN', 'office', 4, 1.1, walls='n', user='the leader'); L('BE', 'barracks', 5, .8, walls='e'); L('BW', 'barracks', 6, .9, walls='w'); L('CE', 'drowned', 7, 1., walls='e'); L('CW', 'drowned', 8, 1., walls='w')
    d.add('strongbox', 'strongbox', 'container', 'the garrison\'s pay, behind the leader\'s bed', put={'against': 'n', 'in': 'zone:BN', 'along': .9}, owner='the leader', contents='treasure', lock=4)
    return d


def stable():
    d = Space('SunkenStable', 'The stable under the roots', 'hall', 'outlaws', 'the road-warden\'s sword in the room beside the buried street door; three travellers to set free')
    S = {(0, 0, 'w'): 'door', (1, 0, 's'): 'door', (0, 1, 'w'): 'break', (0, 1, 'n'): 'niche', (1, 1, 'n'): 'bricked-whole', (2, 1, 'n'): 'break', (2, 1, 'w'): 'grille-shut', (2, 1, 's'): 'grille-shut', (3, 0, 'w'): 'door', (2, 0, 'e'): 'door', (3, 0, 's'): 'window', (3, 0, 'e'): 'niche', (3, 0, 'n'): 'wall', (0, 0, 's'): 'window', (2, 0, 's'): 'wall', (2, 1, 'e'): 'wall'}
    d.vaults("VVV.\nVVVV", 0., S, wear=.8, seed=9, caps={(1, 1): 1.1, (0, 0): .75, (2, 1): .7}, floors={(1, 1): .10})
    for (i, j), s, n in (((0, 0), 0, 7), ((2, 1), 0, 6)): d.put(dress.roots, (X(i), X(j), 3.7), i*.9, seed=s, n=n, drop=3.6 if n > 8 else 2.4, spread=1.5 if n > 8 else 1., thick=.15 if n > 8 else .10, section='marsh')
    for at, yaw, s in (((-1.92, X(1), 0), math.pi/2, 0), ((X(2), X(1)+1.92, 0), 0, 1), ((X(1)+.3, X(1)+1.92, 0), 0, 1)): d.put(dress.wallroots, at, yaw, seed=s, n=7, section='marsh')
    d.put(dress.greatroot, (X(1)-.1, X(1)+.2, 0), .4, seed=1, section='marsh'); d.put(vault.gutter, (X(1), .9, 0), 0, long=4*BAY-.6, section='fixed'); d.put(drift.fall, (X(1)+1.2, X(1)+1.5, 0), .2, seed=4, half=(.8, .5, .8), n=16, section='fallen'); d.put(drift.spill, (-1.0, X(1)-.2, 0), 1., seed=1, section='fallen')
    for k, (x, y, a, b) in enumerate(((X(1)-.2, X(1)-1.0, 1.5, 1.0), (0, X(1), 1.3, 1.2), (X(1)+1.2, .4, 1.4, .8), (0, .5, 1.2, .9), (X(2), X(1), 1.4, 1.2), (X(2), -.4, 1.3, .9), (X(1)-.6, -.9, 1.2, .6), (X(3), .2, 1.1, .8))): d.put(dress.muck, (x, y, 0), k*1.3, seed=k % 4, half=(a, b), straw=150, section='mending')
    for k, (x, y) in enumerate(((-.1, X(1)+.2), (X(1)-1.2, X(1)+.2), (X(1)+.9, X(1)-1.2))): d.put(dress.litter, (x, y, .02), k, seed=k, r=1.2, n=240, section='mending')
    for k, (at, yaw, h_) in enumerate((((X(1)-1.0+.0, -1.92, 0), math.pi, 3), ((X(2)-.3, -1.92, 0), math.pi, 7), ((X(2)+.7, 1.0, 0), 0, 5))): k < 2 and d.put(dress.pegrail, at, yaw, seed=k, wide=1.2, hang=h_, section='fixed')
    # stalls: posts, rails and a manger
    m = Mesh()
    for x in (-1.0, .9): [craft.member(m, (x, y, 0), (x, y, 1.55), .16, .16, W, 'beam0', seed=int(y*4)+9, col=.7) for y in (X(1)+1.5, X(1)-.9)]; [craft.member(m, (x, X(1)-.9, z), (x, X(1)+1.6, z), .05, .22, W, f'board{k}', seed=k, col=.75) for k, z in enumerate((.35, .75, 1.15))]
    craft.member(m, (-.95, X(1)+1.35, .62), (.85, X(1)+1.35, .62), .42, .05, W, 'board0', col=.7); craft.member(m, (-.95, X(1)+1.14, .78), (.85, X(1)+1.14, .78), .05, .32, W, 'board1', col=.75); m.solid((-1., X(1)+.3, .8), (.16, 2.6, 1.6)); m.solid((.9, X(1)+.3, .8), (.16, 2.6, 1.6)); m.solid((0, X(1)+1.3, .5), (1.9, .45, .9)); d.own('Stalls', m, section='fixed')
    d.put(dress.toolrack, (X(1)+1.0, -1.92, 0), math.pi, section='fixed') if False else None; d.put(dress.armsrack, (X(3)+1.95, .0, 0), -math.pi/2, wide=1.4, section='fixed')
    leaf = lambda id, at, yaw, o=0.: d.put(vault.leaf_wood, at, yaw+o, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id=f'SunkenStable/{id}')
    leaf('tower-stable', (-2.02, -.59, .02), math.pi/2); d.door('tower-stable', (-1.9, 0, 0), 90, 'SunkenTower', 'ARGWrkDoorOak'); leaf('stable-street', (X(1)+.59, -2.02, .02), math.pi); d.door('stable-street', (X(1), -1.9, 0), 0, 'outside', 'ARGWrkDoorOak'); leaf('warden', (X(2)+2.16, -.59, .02), math.pi/2, -1.6)
    for id, at, yaw in (('a', (2.1, 1.75+2.1+.0-2.1+.0, 2.0), 0), ('b', (X(0)+.9, -1.73, 1.95), math.pi), ('c', (X(3), 1.73, 1.95), 0), ('d', (-1.73, 2.1, 1.95), math.pi/2), ('e', (X(2)+1.73, 2.1, 1.95), -math.pi/2)): d.lamp(id, at, yaw) if id != 'a' else d.lamp(id, (X(1)+.2, -.3, 3.56), 0, hang='rope')
    m = Mesh(); dress.line(m, (X(2)-1.7, 1.75, 2.75), (X(3)-2.5, 1.75, 2.6), 4, 9); d.own('StableCloth', m, section='mending'); d.glow((X(1)+1.3, X(1)-1.5, 2.9), (.80, .92, .66), 9., watts=60.); d.glow((0, 0, 3.6), (.62, .82, .70), 4.5, watts=45.)
    d.zone('A', (-1.9, -1.9, 0), (X(1)+1.9, 1.9, 3.3), 'the aisle', 'e'); d.zone('B', (X(1)-.9, X(1)-1.9, 0), (X(1)+1.9, X(1)+.4, 3.3), 'under the great root', 's'); d.zone('C', (X(2)-1.9, X(1)-1.9, 0), (X(2)+1.9, X(1)+1.9, 3.3), 'the pen', 's'); d.zone('D', (X(2)-1.9, -1.9, 0), (X(2)+1.9, 1.9, 3.3), 'the stolen goods', 'w'); d.zone('E', (X(3)-1.9, -1.9, 0), (X(3)+1.9, 1.9, 3.3), 'the road-warden\'s room', 'w')
    H = dict(held=held, owner='outlaws'); L = lambda *a, **k: sets.lay(d, *a, **{**H, **k})
    for k, (pc_, s_, a_, r_, w_) in enumerate((('stack of crates', 'n', 0.2, 'store', 'silk, by the marks'), ('stack of small casks', 'n', 0.5, 'store', 'lamp oil'), ('stack of jars', 'n', 0.8, 'store', 'pickled eel'), ('tied sack', 's', 0.15, 'store', 'oats'), ('tied sack', 's', 0.25, 'store', 'oats'), ('firewood', 's', 0.7, 'store', 'stall boards'), ('deep basket', 's', 0.85, 'store', 'harness, cut for the leather'))): d.add(f'more-d-{k}', pc_, r_, w_, put={'against': s_, 'in': 'zone:D', 'along': a_}, **({'user': 'the crew'} if r_ == 'seat' else {}))
    L('A', 'yard', 1, 3.4, walls='sw'); d.stand('stack-a', 'stack of crates', (X(1)+1.15, -1.62), math.pi, 'store', 'off the same caravan'); d.stand('stack-b', 'stack of jars', (X(1)-1.0, -1.66), math.pi, 'store', 'lamp oil'); d.stand('stack-c', 'stack of small casks', (X(2)-1.2, 1.3), .2, 'store', 'wine, for the captain'); d.stand('stack-d', 'tied sack', (X(2)-.35, 1.35), .4, 'store', 'meal'); L('C', 'cell', 2, 2.6, walls='ne', owner='the captives'); d.add('cart', 'handcart on its legs', 'store', 'how it was all brought down here', put={'against': 's', 'in': 'zone:D', 'along': .3}); d.add('bolts', 'rack of cloth bolts', 'store', 'dyed cloth for a Gideon tailor', put={'against': 'e', 'in': 'zone:D', 'along': .9}); L('D', 'vault-store', 3, 3., walls='se'); L('B', 'yard', 5, .0, walls='nw'); d.shelf('stable-shelf', (X(2)-.9, 1.94, 0), 0, ['crock', 'bottle', 'lantern', 'hammer', 'bucket'], owner='outlaws') if False else None; L('E', 'office', 4, 1.2, walls='nse', user='the road-warden')
    return d


def shape(X_, Y_):
    r = np.hypot(X_+2, Y_-3); z = -2.1+1.0*np.clip((26-r)/14, 0, 1)+.9*np.exp(-((X_-15)**2/130+(Y_-13)**2/60)); z = np.maximum(z, -1.9+2.45*np.exp(-(np.maximum(np.abs(X_+13)-5, 0)**2/14+np.maximum(np.abs(Y_+16)-3.4, 0)**2/12))); z = np.maximum(z, -1.6+2.1*np.clip((r-33)/12, 0, 1)*(.6+.4*np.sin(X_*.13+1)*np.sin(Y_*.17))); return z+.12*np.sin(X_*.6+1)*np.sin(Y_*.5+2)


def outside():
    d = Space('tower-landing', 'The outlaws\' landing', 'works', 'outlaws', 'their boat, and first sight of who comes', outside=True); d.shape = shape
    s = d.put(T.stack, (0, 2, .6), seed=11, sink=1.7); at, out = s.door; at = at+[0, 2, .6]; out = out/np.linalg.norm(out[:2]); n2 = out[:2]/np.linalg.norm(out[:2]); a = math.atan2(n2[1], n2[0]); t = np.array([-n2[1], n2[0], 0])
    q = T.SOUTH-.3; d.put(T.leaning_leaf, at-T.lean(6, 11) @ np.array([-math.sin(q), math.cos(q), 0])*.59, 0., turn=round(q+math.pi/2, 4), name='DoorOakLeaning', section='door', id='tower-landing/tower-door'); LEAF = d.refs[-1]['key']; d.door('tower-door', at+[*(n2*.15), .05], math.degrees(math.atan2(n2[0], n2[1])), 'SunkenTower', LEAF)
    R, p0, rt = s.top; at_ = lambda x, y, z: R @ np.array([x, y, z])+p0+[0, 2, .6]; m = Mesh(); g = np.random.default_rng(12)
    [craft.member(m, at_(*(P(a, rt-.7, 2.3+.1*i))), at_(*P(a+2.7, rt*(.2 if i % 2 else .75), 2.2-.25*(i % 3))), .22, .26, W, 'beam0', seed=i, col=.5) for i, a in enumerate((.2, .9, 1.7, 2.9, 3.8, 5.1))]; C = [at_(x, y, z) for x, y, z in ((-2.6, 1.9, 6.0), (1.9, 2.1, 5.7), (2.2, -1.9, 4.9), (-2.4, -2.1, 5.2))]; [craft.member(m, at_(*P(-1.9, q_, z_))-at_(0, 0, 0)*0+(at_(1, 0, 0)-at_(0, 0, 0))*x0, at_(*P(-1.9, q_, z_))+(at_(1, 0, 0)-at_(0, 0, 0))*x1, .24, .05, W, f'board{k % 4}', seed=k, col=.5+.06*(k % 5)) for z_ in (1.55, 3.35) for k, (q_, x0, x1) in enumerate((rt-.75-.26*i, -1.8-.25*(i % 3), 1.6+.3*(i % 2)) for i in range(9 if z_ < 2 else 6))]; [craft.member(m, at_(x, -rt+.5, z_-.16), at_(x, 1.5, z_-.16), .20, .24, W, 'beam0', seed=int(x*3)+9, col=.5) for z_ in (1.55, 3.35) for x in (-1.5, -.2, 1.2)]; [works.pole(m, c-[0, 0, 3.4], c+[0, 0, .1], .07, W, col=.75) for c in C]; m.add(wares.cloth(C, DYES, 'linen', sag=.35, hem='raw', torn=.22, tie=F, seed=3)); d.own('TowerTent', m, section='mending')
    top = at_(0, -.3, 3.0); d.fires.append(dict(id='tent-fire', kind='brazier', at=[float(v) for v in top], width=.7, light=True, fixture='built in', high_up=True))
    for i, (R_, p1, r1, c1, r2) in enumerate(s.ledges):                    # what grows on the ledges the lean has left
        for k in range(18):
            a_ = k*math.tau/18+.1; q = R_ @ P(a_, r1*.90, H_)+p1+[0, 2, .6]; gap = np.hypot(*(q[:2]-(c1+[0, 2])))-r2
            if gap > .35 and not (i == 0 and abs((a_-(T.SOUTH-.3)+math.pi) % math.tau-math.pi) < .55): d.put(dress.reeds, q-[0, 0, .05], a_+math.pi/2, seed=(k+i) % 3, section='green')
        if i == 0: a_ = 2.75; q = R_ @ P(a_, r1*.88, H_)+p1+[0, 2, .6]; d.put(land.swamp_tree, q-[0, 0, .1], 1., name='LedgeTree', scale=.40, seed=1, h=12., kind='broad', section='green')
    for i, (R_, p1, r1, c1, r2) in enumerate(s.ledges):                    # and what hangs from the cornice under each
        A_ = [q for q in np.linspace(0, math.tau, 54, endpoint=False)+.05*i if math.sin(q*3+i)+.6*math.sin(q*7) > -.5]; Q_ = [R_ @ P(q, r1+.20, H_-.02)+p1+[0, 2, .6] for q in A_]; O_ = [R_ @ P(q, 1, 0) for q in A_]; d.own(f'LedgeMoss{i}', dress.ledgegreen(Q_, O_, i+3, (.3, 1.0)), section='green')
    A_ = np.linspace(0, math.tau, 40, endpoint=False); d.own('CrownMoss', dress.ledgegreen([at_(*P(q, rt+.05, 1.4+.5*math.sin(5*q))) for q in A_], [R @ P(q, 1, 0) for q in A_], 9, (.3, .8)), section='green')
    # the landing before the door, the way down to the bank
    c = at+[*(n2*1.75), -.02]; e = c+t*2.4*-1; d.own('TowerLanding', dress.gangway(c-t*2.6+[0, 0, 0], c+t*1.7, 2.7, seed=1, rail=True, foot=-1.9), section='mending')
    far = np.array([-11.5, -13.2, .52]); start = c-t*2.5+[*(n2*.4), .0]; d.own('TowerGangway', dress.gangway(start, far, 1.5, seed=2, foot=-1.9), section='mending')
    # the road-house beside it, down to its arches in the water
    ox, oy = 13.5, 6.0
    for i, (k, b) in enumerate((('slits', 0), ('gate', 0), ('arch', 0), ('arch', 1), ('slits', 1))): d.put(T.fortwall, (ox+i*BAY, oy, .0), kind=k, broken=bool(b), seed=i+2, **({'lift': 1.9} if k == 'gate' else {}))
    for i in range(5): d.put(T.buttress, (ox-2.1+i*BAY, oy, 0), seed=i % 2)
    for i, (k, b) in enumerate((('blank', 0), ('slits', 0), ('blank', 1))): d.put(T.fortwall, (ox+i*BAY, oy+7.6, 0), math.pi, kind=k, broken=bool(b), seed=i+7)
    for j in range(2): d.put(T.fortwall, (ox-2.1, oy+1.7+j*BAY, 0), -math.pi/2, kind='slits' if j else 'blank', seed=j+3)
    d.put(T.roof, (ox+2.1, oy+3.8, 5.42), w=8.8, d=7.4, rise=2.9, fallen=.42, seed=2, section='roof')
    d.put(vault.face, (ox+BAY, oy+1.62, -.05), kind='door', seed=0); d.put(vault.floor, (ox+BAY, oy+.2, -.06), seed=1); d.put(vault.leaf_wood, (ox+BAY-.59, oy+1.5, -.02), 0, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id='tower-landing/stable-street'); d.door('stable-street', (ox+BAY, oy+1.45, -.04), 180, 'SunkenStable', 'ARGWrkDoorOak')
    d.own('TowerWalk', dress.gangway((far[0]+1.4, far[1]+.3, .48), (ox+BAY-.4, oy-2.2, .0), 1.4, seed=3, foot=-2.), section='mending'); d.own('TowerSillWay', dress.gangway((ox+BAY-.5, oy-2.6, .02), (ox+BAY, oy+.6, .02), 1.6, seed=4, rail=False, foot=-2.), section='mending')
    # mended battlements, as the outlaws keep them
    m = Mesh(); [cover.reed_wall(m, (ox+x, oy+.25), (ox+x+1.9, oy+.25), 5.45+.1*i, 1.15+.2*(i % 2), F, seed=i) for i, x in enumerate((6.3, 8.4))]; [works.pole(m, (ox+x, oy+.2, 4.4), (ox+x, oy+.2, 6.8), .06, W, col=.7) for x in (6.3, 8.3, 10.3)]; d.own('TowerReed', m, section='mending')
    d.put(drift.fall, (ox+15.5, oy-1.6, -1.2), .3, seed=6, section='fallen'); d.put(drift.fall, (-6.2, -5.2, -1.3), .8, seed=7, half=(2.0, 1.6, 1.7), n=34, section='fallen'); d.put(drift.fall, (7.2, 1.5, -1.3), 2., seed=8, half=(1.9, 1.5, 1.5), n=30, section='fallen')
    # the camp on the bank, their boat
    d.own('TowerBoat', works.boat(5., 1.4, .55, W, 'smooth', F), (-6.6, -17.6, -.40), .5, section='landing'); d.fire('camp', 'hearth', (-14.2, -15.4, .60), 1.0); d.put(dress.log, (-12.2, -14.6, .50), 1.2, section='camp'); d.put(dress.log, (-15.6, -13.6, .52), -.5, seed=1, long=1.7, section='camp'); d.lamp('landing', c+t*1.45+[*(n2*1.15), .0], a, hang='post', high=2.5); d.lamp('gate', (ox+BAY-1.9, oy-.12, 2.2)); d.lamp('bank', (-10.4, -14.6, .5), 1.2, hang='post', high=2.6)
    S = d.shell()
    for i, (p, o, w_, h) in enumerate((((ox-.2, oy, 5.4), (0, -1, 0), 3.4, -3.4), ((ox+5.6, oy, 5.4), (0, -1, 0), 2.6, -2.2), ((ox+11.4, oy, 3.9), (0, -1, 0), 3.0, -2.6), ((3.6, -4.4, .6), (.45, -.89, 0), 3.6, 6.2), ((-6.7, .2, .4), (-1, -.25, 0), 3.4, 7.))): d.own(f'TowerCreeper{i}', dress.creeper(S, p, o, w_, h, seed=i+3), section='green')
    for i, x in enumerate((ox-1, ox+9.5, ox+13.2, ox+16.5)): d.put(dress.reeds, (x, oy+.8, (5.35, 5.0, 4.3, 4.0)[i]), seed=i % 3, section='green')
    d.pool([(-70, -70), (70, -70), (70, 70), (-70, 70)], -.45)
    d.zone('A', (-17.2, -17.4, .52), (-12.6, -13.6, 3.6), 'the bank', 'e')
    sets.camp(d, 'A', (-14.2, -15.4, .52), 1, 'outlaws', held, shelter=(-2.6, 1.6, .5))
    for i, (x, y) in enumerate(((-9, -12), (2, -12), (9, -6), (-13, -6), (18, -1), (26, -4), (-4, -22), (7, -17), (22, -10), (-22, -8), (14, -14))): d.put(dress.pads, (x, y, -.45), i*1.1, seed=i % 3, section='green')
    land.snags(d, shape, 44, -.45, 42, 6, SCENE['views'], ((-10, -7, 34, 16, 0), (-16, -15, 20, -8, .5)))
    land.green(d, shape, 150, 46, 7, views=SCENE['views'], wet=(-.85, .6), min_r=9.5, tall=(.6, 1.7), clear=((-18, -18, 9, -10, 0),), kinds=('fern', 'leafy', 'reed', 'reed', 'shrub', 'fern'))
    land.wood(d, shape, [(-20, -21), (-23, -12), (16, 24), (-7, 21), (2, 24), (-17, 15), (36, 1), (33, 17), (-3, -33), (9, -30), *land.ring_of_trees(60, 27, 74, 8, lambda x, y: not (-20 < x < 30 and -32 < y < 0) and math.hypot(x-14, y-9) > 16, 4.4)], 7, (14, 22), .85, SCENE['views'])
    d.dim('the next light stands too near for a second one', 'bank')
    return d


SCENE = dict(id='sunken-watchtower', title='The sunken watchtower', outside=outside, rooms=[inside, stable], hour='day', review=True, start=(-12, -21, 20), radius=40,
             line='A Legion watchtower has sunk floor by floor beside its spring, and the outlaws who live in the top of it draw their water up through the floors that went under.',
             views=[('from the bank', None, (-9.0, -23.2, 1.9), (3.2, 3, 5.9), 23), ('along the drowned arches', None, (27, -10, 1.0), (10, 6, 3.6), 26), ('the door on the second drum', None, (-8.6, -12.6, 4.2), (-1.2, -3, 4.9), 24), ('round the hearth', 'SunkenTower', (-1.5, -5.3, 1.65), (4.6, -2.0, 1.35), 18), ('down the well stair', 'SunkenTower', (-.25, -3.0, 1.7), (.5, 2.0, -1.6), 17), ('the drowned guardroom', 'SunkenTower', (-.8, -4.9, -6.5), (5.6, 1.5, -7.1), 20), ('the bunks', 'SunkenTower', (2.1, -4.9, -2.5), (5.3, 1.6, -3.2), 18), ('under the roots', 'SunkenStable', (6.5, -1.45, 1.65), (3.7, 4.6, 1.6), 17)],
             stands_for=['agia-nero', 'imperial-ruin-2-m109', 'imperial-ruin-m19-m82', 'imperial-ruin-m19-m74', 'fort-reedmoth', 'fort-rustmoth', 'imperial-ruin-m23-m103'])
