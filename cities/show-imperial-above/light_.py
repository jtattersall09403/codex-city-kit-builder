"""The light on the reef: a tower the Empire's Company left two floors high, its stair outside, its top closed with a tarred sail; the ruin of an older tower beside it with a loft of driftwood on the stump."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import craft, drape, hearth, hollow, works
import dress, growth, drift, home, land, light, sets, stone, tower, vault                          # noqa: F401
from looks import BAY, DYES, E, F, I, W, WH, WV
Q = math.pi/2; P = tower.polar; WATER = -.35; RT = 4.75; HT = 7.7; LA = -2.25; hole = stone.hole


def shape(X, Y):
    """Three humps of reef in the sea, the largest under the tower; sand between."""
    n = .34*np.sin(X*.83+1.)*np.sin(Y*.71)+.20*np.sin(X*1.9+Y*.6)*np.cos(Y*1.63+.4); k = lambda x, y, a, b, h: h*np.clip(1.35-np.hypot((X-x)/a, (Y-y)/b), 0, 1)**.6
    z = -3.2+np.maximum.reduce([k(0, 0, 10.5, 9.5, 3.9), k(-15, 7, 6.5, 6., 3.9), k(10.6, 5.5, 6., 5., 3.7), k(-8, 5, 7, 4, 3.3)])+n; f = np.clip(1.5-np.hypot(X, Y)/5.6, 0, 1); z = z*(1-f)+.05*f; f = np.clip(1.5-np.hypot(X+15, Y-7.5)/3.4, 0, 1); z = z*(1-f)+.15*f; f = np.clip(1.6-np.maximum(np.abs(X-10.6)/3.9, np.abs(Y-5.6)/3.1), 0, 1); z = z*(1-f)+.12*f; f = np.clip(1.6-np.maximum(np.abs(X+1.5)/5.2, np.abs(Y+7.4)/1.5), 0, 1); return z*(1-f)-.04*f


def outside():
    d = Space('reef', 'The reef and the lamp', 'works', 'the keeper', 'the keeper marks a wreck on your chart; torches, rope and potions for sale; mussels on the rocks', outside=True); d.shape = shape; h = lambda x, y: float(shape(np.array([[x]]), np.array([[y]]))[0, 0])
    tint = lambda P_, N: np.clip((np.array([1.0, 1.02, .98])*np.clip(.78+.16*P_[:, 2:3], .45, 1.25))*(1-.35*np.clip((-.1-P_[:, 2:3])/.5, 0, 1))+np.array([.02, .07, .0])*np.clip(1-np.abs(P_[:, 2:3]+.15)/.35, 0, 1), 0, 1.3)
    d.own('ReefRock', drift.terraces(shape, (23., 15.), 1.6, -3.0, .46, 3, 26000, mat='iwrock', at=(-3, 2), rough=.24, floors='iwrock', tint=tint), section='hill')
    d.put(tower.drum, (0, 0, 0), high=HT, r=RT, slits=6, door=-Q, seed=5, taper=.955, cornice=True, proud=110, cracks=6, foot=0.); q = -Q; d.put(vault.leaf_wood, P(q, RT-.40, .03)+[-.59, 0, 0], 0, w=1.18, h=2.10, head=.2, name='DoorLamp', section='door', id='reef/lamp'); d.door('lamp', P(q, RT-.12, .03), 180, 'LampTower', 'ARGIaDoorLamp')
    s = d.put(light.outerstair, (0, 0, 0), r=RT-.02, z1=HT+.03, a0=-.98, seed=2, loose=(11, 23), wide=1.2); _, ea = s.ends
    # the deck on its top, a broken parapet, the lamp under the sail
    m = Mesh(); rt = RT*.955; A = np.linspace(0, math.tau, 41); G = np.array([[P(a, r, HT+.02) for a in A] for r in (.02, 1.5, 3.0, rt+.10)]); stone.flagged(m, [tuple(P(a, rt+.10, 0)[:2]) for a in A[:-1]], HT+.02, None, .96); g = np.random.default_rng(5); [m.hull([P(a, r, z) for a in (A[i], A[i+5]) for r in (0, rt+.1) for z in (HT-.3, HT+.02)]) for i in range(0, 40, 5)]; mouth = -2.5
    for i in range(22):
        a = math.tau*i/22
        if abs((a-ea+math.pi) % math.tau-math.pi) < .22: continue
        k = 2 if g.random() < .5 else 1; z = HT; [vault.block(m, P(a, rt-.22, z+.40*j), (math.tau*rt/22*.97, .44, .40), yaw=a+Q, seed=int(g.integers(99)), arris=.05, jag=.02, skip='b', col=g.uniform(.8, 1.1)) for j in range(k)]; m.solid(P(a, rt-.22, z+.2*k), (1.3, .44, .4*k), a+Q)
    d.own('LampDeck', stone.weathered(m, -9)); d.put(light.sailhood, (0, 0, HT), r=rt-.30, high=4.4, mouth=mouth, span=2.3, seed=2, section='mending'); lm = d.put(light.sealamp, (.25, .30, HT+.02), .3, r=.66, high=1.7, section='lamp'); d.fires.append(dict(id='sea-lamp', kind='brazier', at=[.25, .30, HT+.90], width=.8, light=True, fixture='built in', high_up=True))
    for i, a in enumerate((ea+.55, ea+1.15)): d.stand(f'deck-{i}', ('store barrel', 'tall jar')[i], P(a, rt-.95, HT+.02), a-Q, ('container', 'store')[i], ('whale oil nobody can light here', 'what the lamp is fed with')[i], **(dict(owner='the keeper', contents='stock') if i == 0 else {}))
    # the ruin: a drum torn down, the loft on it, a signal lamp on a pole
    rx, ry = -15., 7.4; d.put(tower.drum, (rx, ry, 0), high=6.2, r=2.9, slits=3, crown='broken', low=-1.9, seed=15, band=True, string=False, proud=70, foot=0.); d.put(light.loft, (rx, ry, 4.15), .35, w=3.5, d=3.4, high=2.5, seed=4, section='mending')
    m = Mesh(); [works.pole(m, (x, y, .0), (x*.72, y*.72, 4.3), .09, W, seed=i, col=.78) for i, (x, y) in enumerate(((-2.9, -2.7), (2.9, -2.8), (3.2, 1.2)))]; works.pole(m, (1.4, -.6, 6.9), (3.4, -2.2, 8.1), .06, W, seed=9); craft.rope(m, [(3.35, -2.15, 8.05), (3.3, -2.1, 7.35)], .012, F); m.add(works.ladder(4.3, W, F), (.4, -3.15, 0), 0.); d.own('RuinProps', m, (rx, ry, .12), section='mending'); d.lamp('false', (rx+3.3, ry-2.1, 7.5), .4, hang='rope')
    d.put(drift.fall, (rx+2.6, ry-3.6, .1), .7, seed=31, half=(1.7, 1.3, .9), n=26, mats=('iwstone', 'iwdress', 'iwbrick'), section='fallen')
    # the brick shed that was the Company's store: four walls, half a roof, its doorway open
    sx, sy = 10.6, 5.6; d.put(stone.range_, (sx, sy, .10), w=6.2, d=4.6, high=2.7, doors=(), windows=(1.4, 4.8), fallen=.5, finish='brick', seed=21, rise=1.6, side=(hole(2.3, 'doorway', 0., 1.3, 2.25, glass=False),)); d.own('ShedFloor', (lambda m: (m.quad('iwflag', (-3, -2.2, 0), (3, -2.2, 0), (3, 2.2, 0), (-3, 2.2, 0), None, .7), m.solid((0, 0, -.1), (6, 4.4, .2)), m)[2])(Mesh()), (sx, sy, .13))
    # the landing, the boat, lines and nets
    d.own('ReefMole', light.mole([(-4.6, -7.6), (-4.6, -15.2)], wide=3.0, z=.55, foot=-3.2, seed=3, posts=-1), section='ground'); d.own('ReefFlags', stone.paving([(-4.6, -7.8), (-3.4, -6.2), (-.2, -5.6)], wide=1.8, seed=4, height=lambda x, y: max(.12, h(x, y)), lost=.1), section='ground'); d.own('ReefBoat', works.boat(5.2, 1.5, .58, W, 'lapped', F), (-7.3, -12.2, WATER-.10), 1.45, section='landing')
    m = Mesh(); craft.rope(m, craft.sag((-6.15, -12.0, 1.08), (-6.9, -10.1, .2), .25, 6), .014, F); d.own('BoatLine', m, section='landing')
    d.own('ReefWash', (lambda m: (dress.line(m, P(.1, RT+.1, 2.6), (7.6, 3.6, 2.5), 6, 8, sag=.35), m)[1])(Mesh()), section='mending'); d.lamp('mole', (-3.2, -13.8, .5), -.4, hang='post', high=2.6); d.lamp('door', P(-Q-.34, RT+.02, 2.5), -Q-.34+Q)
    for i, (a, r) in enumerate(((-2.5, 5.6), (2.6, 5.4), (.9, 7.6), (-.2, 7.9))): d.put(dress.reeds, P(a, r, h(*P(a, r, 0)[:2])-.05), a, seed=i % 3, wide=1.3, n=16, high=.7, section='green')
    S = d.shell(); d.own('ShedClimber', growth.creeper(S, (sx-1.6, sy-2.3, .1), (0, -1, 0), 2.6, 2.8, seed=4), section='green'); d.own('RuinClimber', growth.creeper(S, (rx-1.2, ry-2.7, .1), (-.4, -.9, 0), 2.6, 3.8, seed=6), section='green')
    d.pool([(-76, -76), (76, -76), (76, 76), (-76, 76)], WATER)
    d.zone('L', (-6.4, -9.2, .10), (3.2, -5.9, 3.), 'the flat of the reef before the door', 's', slab=0.); d.zone('D', (-2.9, -2.9, HT+.02), (2.9, 2.9, HT+3.), 'under the sail', 'e', slab=None); K = 'the keeper'; t = lambda *a, **k: d.stand(*a, **k)
    t('pots', 'net basket', (-5.6, -8.6, .10), .4, 'store', 'crab pots, one with a hole'); t('pots2', 'fish basket', (-5.5, -7.2, .10), 1.3, 'store', 'mussels, still shut'); t('dry', 'drying net', (1.2, -8.8, .10), .05, 'store', 'mended twice this week'); t('bench', 'short street bench', (2.3, -6.2, .10), 0., 'seat', 'where the tender sits to watch the sea', user=K); t('rope', 'rope and net on a post', (-6.2, -6.4, .10), 1.2, 'store', 'for throwing'); t('wood', 'firewood', (-1.2, -9.0, .10), math.pi, 'store', 'ship\'s timber, sawn'); t('cask', 'stack of small casks', (-2.6, -8.8, .10), math.pi, 'store', 'off the last wreck')
    d.reserve('catch', 'top', (.1, -7.5, .10), .3, (.9, .5, .02)); d.goods('catch-on', {'on': 'catch'}, ['argonia mullet', 'crab', 'bucket', 'shell', 'iron dagger'], 'a mullet, a crab, and the knife to open shells', K, 'kitchen', 'some'); d.reserve('lampkit', 'top', P(ea+1.9, rt-1.0, HT+.02), .4, (.9, .5, .02)); d.goods('lampkit-on', {'on': 'lampkit'}, ['lantern', 'bottle', 'book', 'cloak'], 'a lantern, a bottle and the book of wrecks', K, 'household', 'some')
    for i, (pc, x, y, a, why) in enumerate((('stack of crates', -4.4, -9.0, 3.1, 'the month\'s stores, just landed'), ('deep basket', .6, -8.7, .3, 'wrack, for the garden that failed'), ('chopping block', -1.9, -7.9, .2, 'for bait and for kindling'), ('tied sack', -3.5, -8.95, .4, 'meal, in exchange for oil'), ('fish frame', -2.2, -6.9, .1, 'split mullet, drying'))): t(f'more{i}', pc, (x, y, .10), a, 'store', why)
    for s_ in 'nesw': [d.leave(f'bare-{z}{s_}', f'zone:{z}', 'open to the sea', wall=s_) for z in 'LD']
    land.green(d, shape, 22, 20, 5, views=SCENE['views'], wet=(-.1, 1.6), min_r=6.4, tall=(.45, .9), clear=((-7, -16, 4, -5, .4),), kinds=('fern', 'leafy', 'reed'))
    return d


def tower_room():
    d = Space('LampTower', 'The keeper\'s two rooms', 'home', 'the keeper', 'a spare berth, a hot pot, and the book where every wreck seen from the light is written down')
    r = 3.75; H2 = 3.6; SA = (.35, 2.95); WELL = (1.05, 2.96); d.put(light.roundroom, (0, 0, 0), r=r, high=H2-.3, holes=((-Q, 'door'), (-.35, 'window'), (3.75, 'hearth'), (-2.35, 'slit')), stair=SA, seed=3, hearth=True); d.put(light.roundroom, (0, 0, H2), r=r, high=3.3, holes=((-.5, 'window'), (1.9, 'window'), (3.9, 'window')), floor='boards', well=WELL, last=True, mat='iwlime', seed=4)
    # the stove where the wall gives: a hearth let into the round wall
    a = 3.75; f, row = stone.fireplace(1.25, H2-.25, 4, 'brick'); at = P(a, r-.10, 0); yaw = a-Q; c, s = math.cos(yaw), math.sin(yaw); d.own('KeeperHearth', f, at, yaw); p = row['at']; d.fires.append(dict(row, at=[float(at[0]+c*p[0]-s*p[1]), float(at[1]+s*p[0]+c*p[1]), p[2]], light=True))
    q = -Q; d.put(vault.leaf_wood, P(q, r+.12, .02)+[.59, 0, 0], math.pi, w=1.18, h=2.10, head=.2, name='DoorLampIn', section='door', id='LampTower/lamp'); d.door('lamp', P(q, r+.02, 0), 0, 'outside', 'ARGIaDoorLampIn')
    d.put(home.seabed, P(-1.75, 2.35, H2), -1.75-Q, seed=2, section='fixed'); d.put(home.seabed, P(.55, 2.45, H2), .55-Q, seed=3, w=.95, col=(.48, .22, .16), stripe=(.78, .70, .55), section='fixed')
    wall = lambda f_, a_, up_, *k, rr=r-.02, **q_: d.put(f_, P(a_, rr, up_), a_-Q, *k, **q_)
    wall(dress.pegrail, -2.02, 0, rr=r-.10, seed=0, wide=1.0, z=1.75, hang=2, section='fixed'); wall(dress.net, -.95, 0, rr=r-.06, seed=1, wide=1.5, z=2.7, drop=.7, section='mending'); wall(dress.shelf, -2.75, 0, rr=r-.14, wide=1.1, high=1.5, boards=2, seed=2, section='fixed'); wall(dress.pegrail, 3.0, H2, rr=r-.10, seed=2, wide=1.1, z=1.7, hang=3, section='fixed')
    for b in range(2): d.reserve(f'shelf{b}', 'top', P(-2.75, r-.28, 0), -2.75-Q, (1.0, .22, 1.5+.42*b)); d.goods(f'shelf{b}-on', {'on': f'shelf{b}'}, [['crock', 'glazed bowl', 'ewer', 'beaker'], ['bottle', 'salt', 'candle', 'shell']][b], ('a crock, a ewer and the good bowl', 'salt, a candle and a shell with a hole in it')[b], 'the keeper', 'kitchen', 'full')
    m = Mesh(); dress.line(m, P(-2.7, 3.5, 2.75), P(-.6, 3.5, 2.7), 5, 21, sag=.3, long=(.3, .55), wide=(.28, .45)); d.own('KeeperWash', m, section='mending'); m = Mesh(); A_ = [P(3.25, r-.05, H2+2.5), P(4.45, r-.05, H2+2.5)]; drape.curtain(m, A_[0], A_[1], 1.5, WV, col=(.24, .36, .36), rings=F, folds=6., band=(.76, .68, .50)); d.own('KeeperCurtain', m, section='mending')
    # what hangs in the lamp-light: a dried skin of a small crocodile's cousin, ropes; on the floor a mat
    for i, (a_, r_, z) in enumerate(((-1.3, 1.9, .0), (3.3, 1.8, .0), (-1.0, 1.1, H2), (1.2, 1.2, H2))): d.put(dress.litter, P(a_, r_, z+.005), a_, seed=i % 3, r=.7, n=70, section='mending')
    for id, a_, z in (('low', -.9, 0), ('low2', -2.62+5.1, 0), ('up', -2.55, H2), ('up2', .05, H2)): d.lamp(id, P(a_, r-.06, z+2.3), a_-Q)
    for a_, z in ((-.35, 0), (-.5, H2), (1.9, H2), (3.9, H2)): d.glow(P(a_, r-.5, z+1.7), (.66, .80, .88), 4.2, watts=40.)
    d.ambient = (.076, .074, .068); d.bounds = ((-r, -r, 0), (r, r, H2+3.3)); K = 'the keeper'; d.zone('A', (-2.6, -2.6, 0), (2.6, 2.6, 3.2), 'the kitchen', 's'); d.zone('B', (-2.6, -2.6, H2), (2.6, 2.6, H2+3.2), 'where they sleep', 'n'); d.zone('E', (-.7, -3.7, 0), (.7, -2.6, 3.), 'the door', 's')
    t = lambda id, pc, a_, r_, z, *k, turn=None, **q_: d.stand(id, pc, P(a_, r_, z), a_-Q if turn is None else turn, *k, **q_)
    t('table', 'small table', -.2, 1.35, 0, 'table', 'the one table: supper, and the chart of the reef', items=['bread', 'bowl', 'argonia mullet', 'candle', 'chart', 'beaker', 'bowl#2'], user=K, turn=.3); t('chair', 'chair', .42, 2.0, 0, 'seat', 'the keeper\'s', user=K, turn=-.85); t('stool', 'stool', -.95, 1.55, 0, 'seat', 'the apprentice\'s', user='the apprentice', turn=2.9)
    t('wood', 'small firewood stack', 3.05, 3.2, 0, 'store', 'ship\'s timber, sawn short'); t('oil', 'store barrel', -.72, 3.25, 0, 'container', 'rain off the roof', owner=K, contents='food'); t('jars', 'stack of jars', -1.12, 3.35, 0, 'store', 'mussels in brine'); t('sack', 'tied sack', 2.55, 3.2, 0, 'store', 'meal, kept off the floor'); t('bask', 'lidded basket', 2.2, 3.2, 0, 'store', 'net floats and hooks'); t('chest', 'household chest', -2.72, 3.1, H2, 'container', 'a mother\'s things, kept shut', owner=K, contents='clothes', lock=1); t('log', 'scroll rack', -2.3, 3.15, H2, 'store', 'the book of wrecks, year by year', items=['book:A History of Lilmoth', 'ink', 'chart', 'candle']); t('night', 'narrow night table', -1.16, 3.25, H2, 'table', 'within reach of the bed', items=['candle', 'book', 'beaker'], user=K); t('bag', 'small chest', .05, 3.2, H2, 'container', 'the apprentice\'s, with his name burnt in', owner='the apprentice', contents='household'); t('rug', 'round rug' if False else 'rush rug', -.9, .55, H2, 'dressing', 'something dry to step onto', turn=.6); t('mat', 'rush rug', 1.9, .9, 0, 'dressing', 'wet through by noon', turn=.2); t('fishes', 'stool', 1.0, 3.1, H2, 'seat', 'to pull boots off', user='the apprentice')
    sets.lay(d, 'A', 'keeper-kitchen', 3, .9, held=held, owner=K, user=K); sets.lay(d, 'B', 'keeper-sleep', 4, .8, held=held, owner=K, user=K); t('cask', 'stack of small casks', 2.0+.0, 2.2, 0, 'store', 'oil from the last wreck, the seal unbroken', turn=.4); t('basket2', 'deep basket', -1.5+.0, 3.1, 0, 'store', 'oilskins, rolled') if False else None
    for z in 'ABE': [d.leave(f'bare-{z}{s_}', f'zone:{z}', 'the round wall has its shelf, pegs, net and lamps', wall=s_) for s_ in 'nesw']
    return d


SCENE = dict(id='reef-light', land=lambda X, Y: shape(X, Y)-.45, title='The light on the reef', outside=outside, rooms=[tower_room], hour='dusk', review=True, start=(-4.6, -13.2, 10), stand=.56, radius=36,
             line='The Company left this lighthouse two floors high, so its keeper roofed the top with a tarred sail; on the next rock somebody has put a second lamp where no light ought to be.',
             views=[('from the landing', None, (-6.6, -19.5, 1.6), (-.6, 0, 5.2), 22), ('up the stair', None, (12.8, -6.6, 1.3), (-.2, .4, 4.4), 23, 'morning'), ('from the water', None, (-25, -11.5, 1.2), (-5, 4, 4.4), 26), ('under the sail', None, (-2.9, -2.5, HT+1.65), (1.2, 1.2, HT+1.35), 16), ('the shed and the sea side', None, (17.5, -3.5, 1.5), (3, 3.5, 4.2), 24, 'morning'), ('the kitchen', 'LampTower', (1.35, 1.75, 1.68), (-2.7, -2.0, 1.2), 15), ('by the stair', 'LampTower', (-2.3, -1.3, 1.65), (3.4, 1.6, 1.5), 16), ('where they sleep', 'LampTower', (-2.2, 1.9, H2U := 3.6+1.65), (1.9, -2.2, 3.6+.9), 16)],
             stands_for=['seafalls-lighthouse', 'imperial-ruin-m34-m96', 'lighthouse-9-m114', 'imperial-ruin-m17-m113', 'imperial-ruin-18-m112', 'imperial-ruin-m19-m74', 'aphon-belvedere', 'agia-nero', 'rainbreaker-keep'])
