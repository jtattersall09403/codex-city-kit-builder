"""The sunken watchtower: three drums that lean each its own way out of the swamp, a well stair down through floors that have gone under, and a stable held up by roots."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import cover, craft, works
import cut, dress, drift, land, sets, tower, vault                                        # noqa: F401
from looks import BAY, F, I, W
T = tower; X = lambda i: i*BAY; P = T.polar; WATER = -7.45


def ring(d, l, z, way='s', names=('north', 'east', 'south', 'west'), only='NESW'):
    """Four box zones round a ring room, called l1 to l4 from the north by the east."""
    for k, (c, lo, hi, w) in enumerate((('N', (-2.7, 3.15), (2.7, 6.24), 'e'), ('E', (3.15, -2.7), (6.24, 2.7), 's'), ('S', (-2.7, -6.24), (2.7, -3.15), 'e'), ('W', (-6.24, -2.7), (-3.15, 2.7), 's'))):
        if c in only: d.zone(l+c, (*lo, z), (*hi, z+3.5), names[k], w)


def inside():
    d = Space('SunkenTower', 'The well stair', 'hall', 'outlaws', 'the well water, which heals the first time it is drunk; the garrison\'s strongbox; Legion arms on the walls of the drowned guardroom')
    d.put(T.storey, (0, 0, 0), hearth=math.pi/2, slits=(-.45, .45, 2.7, 3.6), door=-.85*math.pi/1.0 if 0 else -2.15, seed=1); d.put(T.storey, (0, 0, -BAY), slits=(.9, 2.2), door=0., seed=2, hearth=math.pi/2); d.put(T.storey, (0, 0, -2*BAY), slits=(), broken=.75, seed=3, timber=True)
    for k, z in enumerate((BAY, 0, -BAY, -2*BAY)): d.put(T.shaft, (0, 0, z), seed=k % 2, stair=k < 3 and k != 0, slip=(9, 10) if k == 2 else None) if k != 3 else d.put(T.shaft, (0, 0, z), seed=1, stair=False)
    # the top of the shaft, open to the sky through broken joists, and its pool
    m = Mesh(); A = np.linspace(0, T.TAU, 25); m.poly('iwglass', [P(a, 2.6, 8.0) for a in A[:-1]][::-1], [(.5+.2*math.cos(a), .5+.2*math.sin(a)) for a in A[:-1]][::-1], .8); [craft.member(m, P(a, 2.7, 7.4-.2*i), P(a+2.9, 2.7 if i % 2 else 1.1, 7.4-.5*i), .2, .22, W, 'beam0', seed=i, col=.5) for i, a in enumerate((.3, 1.5, 2.2))]; T.ringwall(m, 2.55, 2*BAY-.05, 2*BAY+.1, 'iwstone', True, n=24); d.own('TowerTop', m)
    m = Mesh(); m.poly('iwearth', [P(a, 2.6, 0) for a in A[:-1]], None, (.6, .7, .55)); m.solid((0, 0, -.2), (5.2, 5.2, .4)); d.own('TowerSump', m, (0, 0, -2*BAY+.02)); d.put(T.wellhead, (0, 0, -2*BAY))
    d.put(dress.gangway, (0, 0, 0), a=(-.3, -2.5, .02), b=(-.3, -3.2, .02), w=1.4, name='Sill', rail=False, foot=-.1, section='mending') if False else None
    d.pool([P(a, 6.35, 0)[:2] for a in A[:-1]], WATER)
    # the marsh, coming in
    for at, yaw, s in ((P(.75, 5.0, -4.6), .3, 0), (P(2.6, 5.4, -.5), 1., 1), (P(5.2, 5.2, -4.6), 0, 1)): d.put(dress.roots, at, yaw, seed=s, drop=[2.6, 3.4][s], n=8, thick=.11, section='marsh')
    for a, z, s in ((2.35, 0, 0), (.95+.9, -2*BAY, 1), (3.6, -2*BAY, 0)): d.put(dress.wallroots, P(a, 6.24, z), a-math.pi/2, seed=s, n=6, section='marsh')
    d.put(drift.spill, P(1.5, 4.6, -2*BAY), .4, seed=0, section='fallen'); d.put(drift.spill, P(-.7, 5.2, 0), 1.4, seed=1, section='fallen'); d.put(drift.fall, P(3.9, 5.0, -2*BAY), 1., seed=2, half=(1.1, .9, 1.1), n=20, section='fallen')
    # the Legion's own
    for a, z, k in ((-.40, -BAY, 'bunk'), (.42, -BAY, 'bunk'), (2.75, -BAY, 'bunk'), (3.55, -BAY, 'bunk'), (2.9, -2*BAY, 'arms'), (3.3+.95, -2*BAY, 'arms'), (-.35, -2*BAY, 'arms')):
        at = P(a, 6.10 if k == 'bunk' else 6.16, z); d.put(dress.bunk, at, a-math.pi/2, seed=int(a*3) % 2, state='whole' if a > .5 or a < 0 else 'cracked', section='fixed') if k == 'bunk' else d.put(dress.armsrack, at, a-math.pi/2, wide=1.6, section='fixed')
    d.put(dress.keyboard, P(-1.0, 6.24, 0), -1.0-math.pi/2, section='fixed'); d.put(dress.shackles, P(2.6, 6.24, -2*BAY), 2.6-math.pi/2, seed=1, section='fixed')
    d.put(dress.gangway, (0, 0, 0), a=(1.6, 3.4, WATER+.12), b=(-3.0, 4.2, WATER+.10), w=1.1, rail=False, foot=-2*BAY, section='mending')
    # doors
    a = -2.15; t = np.array([math.sin(a), -math.cos(a), 0]); d.put(vault.leaf_wood, P(a, 6.42, .02)+t*.59, a+math.pi/2+math.pi, w=1.18, h=2.12, head=.2, name='DoorOakSquare', section='door', id='SunkenTower/tower-door'); d.door('tower-door', P(a, 6.35, 0), math.degrees(math.atan2(-math.cos(a), -math.sin(a))), 'outside', 'ARGWrkDoorOakSquare')
    d.put(vault.leaf_wood, (6.42, -.59, -BAY+.02), math.pi/2, w=1.18, h=2.12, head=.2, name='DoorOakSquare', section='door', id='SunkenTower/tower-stable'); d.door('tower-stable', (6.35, 0, -BAY), 270, 'SunkenStable', 'ARGWrkDoorOakSquare')
    # light
    d.fire('hearth', 'hearth', (0, 6.42, .10), 1.15, shadow=True); d.fire('hearth-low', 'coals', (0, 6.42, -BAY+.10), .9)
    for id, a, r, z in (('door', -1.05, 3.02, 2.1), ('east', .25, 3.02, 2.1), ('west', 3.0, 3.02, 2.1), ('low-e', -.1+.35, 3.02, 2.1-BAY), ('low-w', 3.3, 3.02, 2.1-BAY), ('low-n', 1.9, 3.02, 2.1-BAY)): d.lamp(id, P(a, r, z), a+math.pi/2)
    d.glow((0, 0, 6.6), (.66, .80, .86), 9., watts=230.); d.glow((0, 0, 1.0), (.60, .76, .80), 6., watts=60.); d.glow((0, 0, -4.4), (.50, .70, .72), 6., watts=42.); d.glow(P(.75, 4.7, -6.6), (.45, .72, .55), 5., kind='water glow', watts=30.); d.lamp('sump', P(3.8, 3.02, -2*BAY+2.2), 3.8+math.pi/2)
    ring(d, 'A', 0, only='NEW'); ring(d, 'B', -BAY, only='NEW'); ring(d, 'C', -2*BAY, only='EW')
    H = dict(held=held, owner='outlaws'); L = lambda *a, **k: sets.lay(d, *a, **{**H, **k})
    L('AN', 'mess', 1, 1., walls='n', user='the crew'); L('AE', 'camp', 2, 1.2, walls='e', user='an outlaw'); L('AW', 'camp', 3, 1.2, walls='w', user='an outlaw'); L('BN', 'office', 4, 1.1, walls='n', user='the leader'); L('BE', 'barracks', 5, .8, walls='e'); L('BW', 'barracks', 6, .9, walls='w'); L('CE', 'drowned', 7, 1., walls='e'); L('CW', 'drowned', 8, 1., walls='w')
    d.add('strongbox', 'strongbox', 'container', 'the garrison\'s pay, behind the leader\'s bed', put={'against': 'n', 'in': 'zone:BN', 'along': .9}, owner='the leader', contents='treasure', lock=4)
    return d


def stable():
    d = Space('SunkenStable', 'The stable under the roots', 'hall', 'outlaws', 'the road-warden\'s sword in the room beside the buried street door; three travellers to set free')
    S = {(0, 0, 'w'): 'door', (1, 0, 's'): 'door', (0, 1, 'w'): 'break', (0, 1, 'n'): 'niche', (1, 1, 'n'): 'bricked-whole', (2, 1, 'n'): 'break', (2, 1, 'w'): 'grille-shut', (2, 1, 's'): 'grille-shut', (3, 0, 'w'): 'door', (2, 0, 'e'): 'door', (3, 0, 's'): 'window', (3, 0, 'e'): 'niche', (3, 0, 'n'): 'wall', (0, 0, 's'): 'window', (2, 0, 's'): 'wall', (2, 1, 'e'): 'wall'}
    d.vaults("VVV.\nVVVV", 0., S, wear=.8, seed=9, caps={(1, 1): 1.1, (0, 0): .75, (2, 1): .7}, floors={(1, 1): .10})
    for (i, j), s, n in (((1, 1), 1, 11), ((0, 0), 0, 7), ((2, 1), 0, 6)): d.put(dress.roots, (X(i), X(j), 3.7), i*.9, seed=s, n=n, drop=3.6 if n > 8 else 2.4, spread=1.5 if n > 8 else 1., thick=.15 if n > 8 else .10, section='marsh')
    for at, yaw, s in (((-1.92, X(1), 0), math.pi/2, 0), ((X(2), X(1)+1.92, 0), 0, 1), ((X(1)+.3, X(1)+1.92, 0), 0, 1)): d.put(dress.wallroots, at, yaw, seed=s, n=7, section='marsh')
    d.put(drift.fall, (X(1), X(1)+1.2, 0), .2, seed=4, half=(1.5, .7, 1.3), n=24, section='fallen'); d.put(drift.spill, (-1.0, X(1)-.2, 0), 1., seed=1, section='fallen')
    # stalls: posts, rails and a manger
    m = Mesh()
    for x in (-1.0, .9): [craft.member(m, (x, y, 0), (x, y, 1.55), .16, .16, W, 'beam0', seed=int(y*4)+9, col=.7) for y in (X(1)+1.5, X(1)-.9)]; [craft.member(m, (x, X(1)-.9, z), (x, X(1)+1.6, z), .05, .22, W, f'board{k}', seed=k, col=.75) for k, z in enumerate((.35, .75, 1.15))]
    craft.member(m, (-.95, X(1)+1.35, .62), (.85, X(1)+1.35, .62), .42, .05, W, 'board0', col=.7); craft.member(m, (-.95, X(1)+1.14, .78), (.85, X(1)+1.14, .78), .05, .32, W, 'board1', col=.75); m.solid((-1., X(1)+.3, .8), (.16, 2.6, 1.6)); m.solid((.9, X(1)+.3, .8), (.16, 2.6, 1.6)); m.solid((0, X(1)+1.3, .5), (1.9, .45, .9)); d.own('Stalls', m, section='fixed')
    d.put(dress.toolrack, (X(1)+1.0, -1.92, 0), math.pi, section='fixed') if False else None; d.put(dress.shackles, (X(2)+.3, X(1)+1.94, 0), 0, seed=1, section='fixed'); d.put(dress.armsrack, (X(3)+1.95, .0, 0), -math.pi/2, wide=1.4, section='fixed')
    leaf = lambda id, at, yaw, o=0.: d.put(vault.leaf_wood, at, yaw+o, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id=f'SunkenStable/{id}')
    leaf('tower-stable', (-2.02, -.59, .02), math.pi/2); d.door('tower-stable', (-1.9, 0, 0), 90, 'SunkenTower', 'ARGWrkDoorOak'); leaf('stable-street', (X(1)+.59, -2.02, .02), math.pi); d.door('stable-street', (X(1), -1.9, 0), 0, 'outside', 'ARGWrkDoorOak'); leaf('warden', (X(2)+2.16, -.59, .02), math.pi/2, -1.6)
    for id, at, yaw in (('a', (2.1, 1.75+2.1+.0-2.1+.0, 2.0), 0), ('b', (X(2)-.0, -1.73, 1.95), math.pi), ('c', (X(3), 1.73, 1.95), 0), ('d', (-1.73, 2.1, 1.95), math.pi/2)): d.lamp(id, at, yaw) if id != 'a' else d.lamp(id, (2.1, 2.1, 2.9), 0, hang='rope')
    d.glow((X(1), X(1), 3.7), (.62, .84, .66), 6.5, watts=150.); d.glow((0, 0, 3.6), (.62, .82, .70), 4.5, watts=45.)
    d.zone('A', (-1.9, -1.9, 0), (X(1)+1.9, 1.9, 3.3), 'the aisle', 'e'); d.zone('B', (X(1)-.9, X(1)-1.9, 0), (X(1)+1.9, X(1)+.4, 3.3), 'under the great root', 's'); d.zone('C', (X(2)-1.9, X(1)-1.9, 0), (X(2)+1.9, X(1)+1.9, 3.3), 'the pen', 's'); d.zone('D', (X(2)-1.9, -1.9, 0), (X(2)+1.9, 1.9, 3.3), 'the stolen goods', 'w'); d.zone('E', (X(3)-1.9, -1.9, 0), (X(3)+1.9, 1.9, 3.3), 'the road-warden\'s room', 'w')
    H = dict(held=held, owner='outlaws'); L = lambda *a, **k: sets.lay(d, *a, **{**H, **k})
    L('A', 'yard', 1, 1., walls='sw'); L('C', 'cell', 2, 1., walls='ne', owner='the captives'); L('D', 'vault-store', 3, 1.3, walls='s'); L('E', 'office', 4, 1.2, walls='nse', user='the road-warden')
    return d


def shape(X_, Y_):
    r = np.hypot(X_+2, Y_-3); z = -1.9+1.0*np.clip((26-r)/14, 0, 1)+.9*np.exp(-((X_-15)**2/130+(Y_-13)**2/60)); z = np.maximum(z, -1.9+2.45*np.exp(-(np.maximum(np.abs(X_+13)-4, 0)**2/14+np.maximum(np.abs(Y_+15)-3, 0)**2/12))); return z+.12*np.sin(X_*.6+1)*np.sin(Y_*.5+2)


def outside():
    d = Space('tower-landing', 'The outlaws\' landing', 'works', 'outlaws', 'their boat, and first sight of who comes', outside=True); d.shape = shape
    s = d.put(T.stack, (0, 2, .6), seed=11, sink=2.0); at, out = s.door; at = at+[0, 2, .6]; out = out/np.linalg.norm(out[:2]); n2 = out[:2]/np.linalg.norm(out[:2]); a = math.atan2(n2[1], n2[0]); t = np.array([-n2[1], n2[0], 0])
    yaw = a+math.pi/2; d.put(vault.leaf_wood, at+[*(n2*.0), .02]-t*.59, yaw, w=1.18, h=2.12, head=.2, name='DoorOakSquare', section='door', id='tower-landing/tower-door'); d.door('tower-door', at+[*(n2*.15), .05], math.degrees(math.atan2(n2[0], n2[1])), 'SunkenTower', 'ARGWrkDoorOakSquare')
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
    d.own('TowerBoat', works.boat(5., 1.4, .55, W, 'smooth', F), (-6.6, -17.6, -.40), .5, section='landing'); d.fire('camp', 'hearth', (-14.2, -15.4, .60), 1.0); d.lamp('landing', c-t*2.3+[*(n2*1.1), .0], a, hang='post', high=2.5); d.lamp('gate', (ox+BAY-1.9, oy-.12, 2.2)); d.lamp('bank', (-10.4, -14.6, .5), 1.2, hang='post', high=2.6)
    S = d.shell()
    for i, (p, o, w_, h) in enumerate((((ox-.2, oy, 5.4), (0, -1, 0), 3.4, -3.4), ((ox+5.6, oy, 5.4), (0, -1, 0), 2.6, -2.2), ((ox+11.4, oy, 3.9), (0, -1, 0), 3.0, -2.6), ((3.6, -4.4, .6), (.45, -.89, 0), 3.6, 6.2), ((-6.7, .2, .4), (-1, -.25, 0), 3.4, 7.))): d.own(f'TowerCreeper{i}', dress.creeper(S, p, o, w_, h, seed=i+3), section='green')
    for i, x in enumerate((ox-1, ox+9.5, ox+13.2, ox+16.5)): d.put(dress.reeds, (x, oy+.8, (5.35, 5.0, 4.3, 4.0)[i]), seed=i % 3, section='green')
    d.pool([(-70, -70), (70, -70), (70, 70), (-70, 70)], -.45)
    d.zone('A', (-17.2, -17.4, .52), (-12.6, -13.6, 3.6), 'the bank', 'e')
    g = np.random.default_rng(2); A = d.add
    A('log', 'bench', 'seat', 'dragged up to the fire', put={'middle': 'zone:A', 'faces': 'n'}) if False else None
    d.reserve('fire', 'fire', (-14.2, -15.4, .52), 0, (1.1, 1.1, .3)); A('seat-1', 'short street bench', 'seat', 'out of the smoke', True, put={'at': 'fire', 'side': 'back', 'gap': .5}); A('seat-2', 'stool', 'seat', 'the cook\'s', put={'at': 'fire', 'side': 'left', 'gap': .5}); A('wood', 'firewood', 'store', 'bunks, broken up', put={'at': 'fire', 'side': 'right', 'gap': .7}); A('crates', 'stack of crates', 'store', 'landed last night', put={'at': 'wood', 'side': 'right', 'gap': .2}); A('cask', 'store barrel', 'container', 'rainwater', put={'at': 'crates', 'side': 'back', 'gap': .2}, owner='outlaws', contents='food', lock=0); d.goods('landed', {'on': 'crates'}, ['lantern', 'bottle', 'bread'], 'a lantern, a bottle and bread', 'outlaws', 'household', 'few')
    [d.leave(f'open-{s}', 'zone:A', 'it is open ground', wall=s) for s in 'nesw']
    land.green(d, shape, 90, 44, 7, wet=(-.55, .3), min_r=8.5, tall=(.6, 1.7), clear=((-18, -18, 9, -10, 0),)); land.trees(d, ((-21, 4), (-25, -9), (-12, 21), (4, 25), (22, 23), (34, 12), (30, -9), (12, -20), (-27, 17), (-22, -25), (37, -2), (24, -22)), shape, (9, 15))
    return d


SCENE = dict(id='sunken-watchtower', title='The sunken watchtower', outside=outside, rooms=[inside, stable], hour='grey', review=True, start=(-12, -21, 20), radius=40,
             line='A Legion watchtower has sunk floor by floor beside its spring, and the outlaws who live in the top of it draw their water up through the floors that went under.',
             views=[('from the bank', None, (-15, -23, 1.9), (2, 3, 4.5), 26), ('along the drowned arches', None, (27, -10, 1.0), (10, 6, 3.6), 26), ('the door on the second drum', None, (-10.5, -10.5, 3.0), (-1, -3, 3.6), 26), ('round the hearth', 'SunkenTower', (4.9, 1.9, 1.65), (-1.5, 6.0, 1.1), 20), ('down the well stair', 'SunkenTower', (.6, -2.0, 1.7), (-.6, 1.2, -4.5), 18), ('the drowned guardroom', 'SunkenTower', (-.8, -4.9, -6.5), (5.6, 1.5, -7.1), 20), ('the bunks', 'SunkenTower', (3.4, -4.2, -2.55), (5.0, 3.0, -3.3), 20), ('under the roots', 'SunkenStable', (8.9, -1.2, 1.65), (1.5, 5.2, 1.9), 20)],
             stands_for=['agia-nero', 'imperial-ruin-2-m109', 'imperial-ruin-m19-m82', 'imperial-ruin-m19-m74', 'fort-reedmoth', 'fort-rustmoth', 'imperial-ruin-m23-m103'])
