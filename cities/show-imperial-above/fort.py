"""The flooded fort: one tall green gatehouse between low walls, a square yard that has turned to a lake, the barracks on its bank with their doors at the water, the forge on an island."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import climber, cover, craft, drape, grown, hearth, works
import dress, growth, home, land, sets, stone, tower, vault                                      # noqa: F401
from looks import BAY, DYES, E, F, I, R, W, WV
Q = math.pi/2; WATER = -.45; GY = -14.; hole = stone.hole
GW, GD = 8.4, 7.4; CURT = 5.2


def shape(X, Y):
    """The land outside, the moat of reeds, the sunk yard with its bank along the barracks and its island."""
    z = .18*np.sin(X*.21+1)*np.sin(Y*.19)+.12*np.sin(X*.47)*np.cos(Y*.41); out = np.maximum(np.maximum(np.abs(X)-20.5, np.abs(Y-2)-20.), 0); z = z+.12+1.5*np.clip((out-14)/16, 0, 1)-1.75*np.exp(-((Y+20.6)/3.6)**4)*np.clip((29-np.abs(X))/6, 0, 1)-1.1*np.clip((X-22)/8, 0, 1)*np.clip((Y+30)/10, 0, 1)
    yard = np.clip(1.4-np.maximum(np.abs(X)-12.6, np.abs(Y-.2)-8.6)/1.3, 0, 1); z = z*(1-yard)-1.35*yard; z = np.maximum(z, .02-1.3*np.clip((6.9-Y)/2.6, 0, 1)) if False else np.where((np.abs(X) < 15) & (Y > 4.2) & (Y < 20), np.maximum(z, .04-1.4*np.clip((7.4-Y-.6*np.sin(X*.5))/2.4, 0, 1)), z)
    isl = np.hypot((X+9.4)/3.7, (Y-.4)/3.3); z = np.maximum(z, .06-1.5*np.clip((isl-1)/.45, 0, 1)); w = np.clip(1.5-np.maximum(np.abs(X+13.2)-1.6, np.abs(Y+1)-10.5)/1., 0, 1); z = z*(1-w)+.06*w
    gate = np.clip(1.3-np.maximum(np.abs(X)-1.5, np.abs(Y+14)-7.)/.8, 0, 1); return z*(1-gate)-1.05*gate


def outside():
    stone.WET[0] = WATER          # every wall here stands in the lake
    d = Space('fort-yard', 'The flooded yard', 'works', 'the garrison', 'a cold Legion forge with its anvil on the island, iron under the fallen roof, and the way up to the captain\'s room', outside=True); d.shape = shape; h = lambda x, y: float(shape(np.array([[x]]), np.array([[y]]))[0, 0])
    gate = d.put(stone.gatehouse, (0, GY, 0), w=GW, d=GD, high=10.6, gate=(3.0, 4.1), lift=2.5, side_door='w', seed=3)
    # the curtains, their walks at 5.2, the two corner towers: one whole, one torn open to its floors
    FY = GY-GD/2+1.0; d.put(stone.curtain, (-GW/2-10.5, FY, 0), long=10.5, high=CURT, seed=5, holes=[hole(3.1, 'slit', 1.4), hole(7.4, 'slit', 1.4)]); d.put(stone.curtain, (GW/2, FY, 0), long=10.5, high=CURT, seed=6, state='broken', holes=[hole(2.1, 'slit', 1.4)])
    d.put(stone.tower, (-GW/2-10.5-3.15+.1, FY+2.6, 0), w=6.3, d=6.3, high=9.0, seed=7, band=(4.1,), floors=(0., 4.2)); d.put(stone.tower, (GW/2+10.5+3.0, FY+2.6, 0), w=6.3, d=6.3, high=10.4, seed=8, state='torn', low='sw', floors=(0., 4.2, 8.0))
    wx = -15.7; d.put(stone.curtain, (wx, FY+5.7+14.7, 0), -Q, long=14.7, high=CURT, seed=9, holes=[hole(4., 'slit', 1.4), hole(10.5, 'slit', 1.4)]); d.put(stone.curtain, (17.2, FY+5.7, 0), Q, long=16.8, high=CURT, seed=10, state='stump')
    # up to the walk, along the inner face of the front wall, and over it to the captain's door
    iy = FY+1.7; d.put(stone.steps, (-GW/2-1.3, iy+1.34, 0), math.pi, high=CURT, wide=1.34, run=.29, both=True, seed=2) if False else d.put(stone.steps, (-GW/2-1.25-26*.30, iy+1.34, 0), 0., high=CURT, wide=1.34, run=.30, seed=2)
    d.put(stone.rail, (0, 0, 0), pts=((-GW/2-1.25-26*.30+.15, iy+1.24, .24), (-GW/2-1.35, iy+1.24, CURT)), name='FortStairRail', section='iron')
    m = Mesh(); x0, x1 = -GW/2-1.28, -GW/2-.02; m.quad('iwflag', (x0, iy-.06, CURT), (x1, iy-.06, CURT), (x1, iy+1.34, CURT), (x0, iy+1.34, CURT)); m.quad('iwstone', (x1, iy+1.34, -1.4), (x0, iy+1.34, -1.4), (x0, iy+1.34, CURT), (x1, iy+1.34, CURT)); m.solid(((x0+x1)/2, iy+.65, CURT/2-.6), (x1-x0, 1.4, CURT+1.2)); d.own('FortStairHead', stone.weathered(m))
    d.put(stone.rail, (0, 0, 0), pts=((-GW/2-10.2, FY+1.66, CURT), (-GW/2-1.35, FY+1.66, CURT)), name='FortWalkRail', section='iron')
    dx = -GW/2-.02; dy = GY; d.put(vault.leaf_wood, (dx+.42, dy+.59, 5.24), -Q, w=1.18, h=2.12, head=.2, name='DoorGateRoom', section='door', id='fort-yard/gateroom'); d.door('gateroom', (dx+.1, dy, 5.24), 270, 'GateRoom', 'ARGIaDoorGateRoom')
    # the barracks along the back, half their slates in the water; the keep that was the strongroom, one thick block
    bx, by = -2.2, 15.2; d.put(stone.range_, (bx, by, .06), w=16.8, d=6.6, high=3.6, doors=(4.6, 12.4), windows=(1.7, 7.2, 9.8, 15.0), fallen=.24, chimney=3.2, seed=11, rise=2.7, back=(hole(3.0, 'window', 1.2), hole(8.4, 'window', 1.2), hole(13.6, 'window', 1.2)))
    for k, x in enumerate((4.6, 12.4)): X = bx-8.4+x; d.put(vault.leaf_wood, (X-.59, by-3.3+.42, .08), 0, w=1.18, h=2.12, head=.2, name='DoorBarracks', section='door', id=f'fort-yard/barracks-{k}') if k == 0 else d.put(vault.leaf_wood, (X-.59, by-3.3+.42, .08), .0, w=1.18, h=2.12, head=.2, name='LeafBarredShut', section='fixed')
    X = bx-8.4+4.6; d.door('barracks', (X, by-3.2, .08), 180, 'GateBarracks', 'ARGIaDoorBarracks'); d.refs[-2]['id'] = 'fort-yard/barracks'; m = Mesh(); X2 = bx-8.4+12.4; [craft.member(m, (X2-.85, by-3.42, z), (X2+.85, by-3.42, z+t), .06, .22, W, f'board{i}', seed=i, col=.8) for i, (z, t) in enumerate(((.75, .1), (1.5, -.14)))]; d.own('FortNailed', m, section='mending')
    d.put(stone.tower, (11.4, 13.9, 0), w=7.6, d=7.4, high=7.6, seed=12, band=(4.1,), floors=(0., 4.2), thick=1.5, holes=dict(s=[hole(3.8, 'slit', 4.9)], w=[hole(2.4, 'slit', 4.9), hole(5.2, 'slit', 1.5)], e=[hole(3.7, 'slit', 4.9)], n=[]))
    # the forge on its island: a lean-to against the stub of an old wall, its hearth cold, its chimney standing
    ix, iz = -9.4, .06; d.put(stone.curtain, (ix-3.2, 2.1, 0), long=6.3, high=3.6, seed=13, thick=.9, walk=False, buttress=False, tear=STUB, name='ForgeWall'); d.put(stone.leanto, (ix+.2, 2.05, iz), w=5.0, d=3.1, high=2.45, seed=3, rise=1.1); d.put(stone.stack, (ix-1.3, 2.6, 0), high=6.3, seed=2)
    m = Mesh(); vault.block(m, (0, -.55, 0), (1.5, 1.1, .78), arris=.05, skip='b', jag=.014, col=.8); [vault.block(m, (x, -.55, .78), (.24, 1.1, .16), arris=.03, skip='', seed=i, col=.7) for i, x in enumerate((-.63, .63))]; hearth.fire(m, (0, -.52, .80), .42, E, None, lit=False, seed=3); K = np.linspace(0, 1, 5)
    for a, b in zip(K, K[1:]):                                              # a hood over it, into the stack
        p, q = [(.86-.42*t, 1.16-.62*t, 1.62+1.05*t) for t in (a, b)]; tower.facing(m, 'iwbrick', [(-p[0], -p[1], p[2]), (p[0], -p[1], p[2]), (q[0], -q[1], q[2]), (-q[0], -q[1], q[2])], (0, -1, .5), None, .55); [tower.facing(m, 'iwbrick', [(s*p[0], -p[1], p[2]), (s*p[0], 0, p[2]), (s*q[0], 0, q[2]), (s*q[0], -q[1], q[2])], (s, 0, .5), None, .5) for s in (-1, 1)]
    for s in (-1, 1): craft.member(m, (s*.80, -1.08, .9), (s*.80, -1.08, 1.66), .10, .10, W, 'beam0', col=.5)
    craft.member(m, (-.95, -1.12, 1.62), (.95, -1.12, 1.62), .14, .16, W, 'beam1', col=.5); m.solid((0, -.55, .42), (1.5, 1.1, .9)); m.solid((0, -.4, 2.1), (1.4, .9, 1.0)); d.own('ForgeHearth', m, (ix-1.3, 2.05, iz))
    # planks from the bank through the gate, on trestles, to the barracks' shore and the island
    g1 = ((-.2, -25.6, .10), (-.3, -17.6, -.14), (-.3, -10.2, -.14), (.6, 5.9, .04)); [d.own(f'FortPlank{i}', dress.gangway(a, b, 1.25, seed=i+2, rail=i == 2, foot=-1.5), section='mending') for i, (a, b) in enumerate(zip(g1, g1[1:]))]; d.own('FortPlankIsle', dress.gangway((-.1, .2, -.06), (-6.6, -.2, .02), 1.0, seed=7, rail=False, foot=-1.5), section='mending')
    # what has come down, what floats, what has been put up
    import drift
    for i, (x, y, hh) in enumerate(((13.2, -9.4, (1.8, 1.4, 1.2)), (15.4, -2.2, (1.5, 1.8, .9)), (6.4, 9.8, (1.3, .8, .7)))): d.put(drift.fall, (x, y, min(h(x+q_*math.cos(v_), y+q_*math.sin(v_)) for q_ in (.6, 1.3, 1.9) for v_ in np.arange(0, 6.3, .5))-.02), i*1.1, seed=i+20, half=hh, n=62, mats=('iwstone', 'iwdress', 'iwbrick'), section='fallen')
    m = Mesh(); [craft.member(m, a, b, .16, .20, W, 'beam0', seed=i, col=.5) for i, (a, b) in enumerate((((3.4, 8.7, .16), (6.9, 9.5, .22)), ((3.9, 9.7, .15), (6.4, 8.6, .34))))]; d.own('FortRafters', m, section='fallen')
    d.put(stone.leanto, (-13.9, -4.6, .06), Q, w=4.6, d=2.5, high=2.3, seed=6, cover='iwslate', rise=.9); d.own('FortWash', (lambda m: (home.washing(m, (-7.2, 11.5, 2.7), (-.6, 11.3, 2.5), 7, 5, sag=.3), m)[1])(Mesh()), section='mending')
    d.put(home.colours, (2.9, GY-GD/2-.03, 2.35), 0, seed=11, r=.46, long=2.2, section='fixed')
    for i, (x_, y_, s_, half_) in enumerate(((11.6, -5.8, 3, (1.1, .9, .45)), (15.0, 3.6, 5, (1.2, .9, .6)), (8.6, -9.2, 7, (1.0, .8, .5)), (14.3, -6.6, 9, (1.3, 1.1, .8)))): d.put(drift.fall, (x_, y_, min(h(x_+a_, y_+b_) for a_ in (-.9, 0, .9) for b_ in (-.7, 0, .7))-.06), i*1.7, seed=s_+40, half=half_, n=34, mats=('iwstone', 'iwdress', 'iwbrick'), section='fallen')
    d.own('FortBoatUp', home.boat(3.8, 1.2, .5, W, 'lapped', F, seed=6), (12.6, -2.9, h(12.6, -2.9)-.12), 1.9, section='landing')
    d.own('FortBoat', home.boat(4.4, 1.3, .5, W, 'smooth', F, seed=3), (4.6, 4.9, WATER-.26), 2.5, section='landing')
    for i, (x, y) in enumerate(((-5.2, 10.9), (4.0, 7.4))): d.lamp(f'bank{i}', (x, y, h(x, y)), .3+i, hang='post', high=2.6)
    d.lamp('gate', (-2.55, GY-GD/2-.02, 3.15)); d.fire('bank-fire', 'hearth', (-8.4, 9.2, .10), 1.0)
    # the green that has the gate: roots over the parapet, leaf on everything they reach
    S = d.shell(); fy = GY-GD/2
    C = [((-3.0, fy, .1), (0, -1, 0), 4.4, 10.2), ((3.1, fy, .1), (0, -1, 0), 4.4, 10.4), ((-.2, fy, 5.4), (0, -1, 0), 4.6, 5.2), ((-9.9, FY, .1), (0, -1, 0), 2.6, 5.4), ((-12.0, FY, .1), (0, -1, 0), 5.2, 5.3), ((6.4, FY, .1), (0, -1, 0), 5.2, 5.2), ((10.4, FY, .1), (0, -1, 0), 4.8, 3.6), ((4.2, GY+1, .1), (1, 0, 0), 4.2, 8.0), ((-17.8, FY+2.6-3.15, .1), (0, -1, 0), 3.6, 6.4), ((-2.6, GY+GD/2, .1), (0, 1, 0), 3.0, 8.6), ((17.7, FY+2.6-3.15, .1), (0, -1, 0), 3.4, 3.8), ((11.4, 10.2, .1), (0, -1, 0), 3.4, 5.6), ((4.9, 11.9, .1), (0, -1, 0), 3.0, 5.4), ((6.2, 14.6, .1), (1, 0, 0), 4.0, 6.0), ((8.2, FY+1.9, .1), (0, 1, 0), 4.6, 4.4), ((12.6, FY+1.9, .1), (0, 1, 0), 3.6, 3.0), ((TX_ := GW/2+13.5, FY+2.6+3.15, .1), (0, 1, 0), 3.6, 6.4)]
    for i, (p, o, w_, hh) in enumerate(C): d.own(f'FortClimber{i}', growth.creeper(S, p, o, w_, hh, seed=i+3), section='green')
    for i, (x0, y, x1, z1, o, full) in enumerate(((-3.9, fy-.02, -1.9, 9.9, (0, -1, 0), 1.), (1.9, fy-.02, 4.0, 9.9, (0, -1, 0), 1.), (-12.5, FY-.02, -9.2, 5.0, (0, -1, 0), .9), (5.0, FY-.02, 7.4, 4.9, (0, -1, 0), .8))): m = Mesh(); grown.overgrow(m, grown.wall((x0, y, 0), (1, 0, 0), o), (0, x1-x0), (.2, z1), R, seed=i, r=.10, every=.8, full=full, moss=.5); d.own(f'FortRoots{i}', m, section='green')
    for i, (x, y, z) in enumerate(((-3.2, fy+.5, 10.62), (2.8, fy+.6, 10.62), (-9, FY+.9, CURT), (9.6, FY+.8, 3.2), (16.4, FY+1.0, 3.9), (-16.5, FY+2, 9.02))): d.put(dress.reeds, (x, y, z), seed=i % 3, wide=1.8, n=20, high=.8, section='green')
    for i, (x, y) in enumerate(((3, -4), (7, 1), (-3, 3.4), (10, -7), (9, 5), (-6.5, -6), (5, -23), (-7, -22.6), (11, -22.5))): d.put(dress.pads, (x, y, WATER), i*1.2, seed=i % 3, section='green')
    d.pool([(-29, -27), (29, -27), (29, 9), (-15, 9), (-15, -13), (-29, -13)], WATER)
    # the shore as people use it
    d.zone('B', (-9.6, 8.2, .06), (.4, 11.5, 3.4), 'the bank before the barracks', 's', slab=.0); d.zone('I', (-12.4, -1.9, .06), (-6.6, 1.9, 2.6), 'the forge', 's', slab=.0); O = 'the garrison'; t = lambda *a, **k: d.stand(*a, **k)
    m = Mesh(); d.put(dress.hearthring, (-8.4, 9.2, .05), 0, seed=1, section='camp')
    t('b-seat', 'bench', (-8.4, 10.5, .06), 0, 'seat', 'the long seat, its back to the wall', user=O); t('b-stool', 'stool', (-9.3, 8.7, .06), 1.2, 'seat', 'the cook\'s', user=O); t('b-wood', 'firewood', (-3.7, 11.3, .06), 0, 'store', 'rafters, split'); t('b-cask', 'stack of small casks', (-1.0, 11.3, .06), 0, 'store', 'tar for the boat'); t('b-frame', 'hide frame', (-3.9, 9.6, .06), .3, 'store', 'a crocodile, in time'); t('b-basket', 'net basket', (-6.6, 8.9, .06), .5, 'store', 'crabs out of the gate'); t('b-net', 'rope and net on a post', (-.2, 9.4, .06), .9, 'store', 'set across the gate at night'); t('b-crate', 'stack of crates', (-7.0, 11.35, .06), 0, 'store', 'Legion nails, all rust')
    t('i-anvil', 'anvil', (ix-.1, .15, .06), Q, 'station', 'the Legion\'s own, its stamp still on it', user='the smith'); t('i-grind', 'grindstone', (ix+2.1, -.2, .06), 0, 'station', 'turned by whoever is in trouble', user='the smith'); t('i-barrel', 'store barrel', (ix+1.3, 1.5, .06), 0, 'container', 'to quench in', owner=O, contents='food'); t('i-board', 'narrow workbench', (ix+2.6, 1.2, .06), -Q, 'station', 'straps and rivets', user='the smith'); t('i-crate', 'crate', (ix-2.2, -1.5, .06), .5, 'store', 'scrap: helms, half a gate'); t('i-wood', 'short firewood', (ix-2.6, .6, .06), Q, 'store', 'to start it')
    d.reserve('scrap', 'top', (ix-.6, -1.4, .06), .3, (1.1, .5, .02)); d.goods('scrap-on', {'on': 'scrap'}, ['ingot iron', 'hammer', 'tong', 'ingot iron', 'charcoal'], 'a hammer, tongs and two ingots', O, 'tools', 'some'); d.reserve('catch', 'top', (-7.4, 8.5, .06), .2, (.8, .5, .02)); d.goods('catch-on', {'on': 'catch'}, ['crab', 'argonia mullet', 'bucket', 'iron dagger'], 'a crab, two mullet and the knife', O, 'kitchen', 'some')
    for s in 'nesw': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'open to the yard', wall=s) for z in 'BI']
    V = SCENE['views']; keep = ((-21, -21, 21, 20, 0), (-3, -36, 3, -20, .5)); land.green(d, shape, 120, 42, 9, views=V, wet=(-.75, .9), min_r=0, tall=(.6, 1.7), clear=keep, kinds=('reed', 'reed', 'fern', 'leafy', 'reed', 'shrub'))
    land.wood(d, shape, [(-24, -20), (-27, -8), (-25, 6), (-22, 20), (-8, 23), (4, 24), (16, 22), (24, 12), (26, -1), (24, -24), (-24, -31), (16, -35), *land.ring_of_trees(54, 27, 74, 12, lambda x, y: not (abs(x) < 24 and y < -18), 4.4)], 9, (14, 22), .85, V)
    fy = GY-GD/2+1.
    d.put(stone.drain, (-GW/2-10.5+6.35, fy, WATER), w=2.1, high=1.45, seed=1); d.put(stone.drain, (GW/2+2.15, fy, WATER), w=1.8, high=1.25, seed=2)
    def heads(x0, x1, y0, y1, lo, n, seed):                                  # where a broken head has earth enough for something to root
        g = np.random.default_rng(seed); Z = S.reshape(-1, 3); near = Z[(Z[:, 0] > x0) & (Z[:, 0] < x1) & (Z[:, 1] > y0) & (Z[:, 1] < y1) & (Z[:, 2] > lo)]; out = []
        for _ in range(n*6):
            x, y = g.uniform(x0, x1), g.uniform(y0, y1); q = near[np.hypot(near[:, 0]-x, near[:, 1]-y) < .22]
            if len(q) and len(out) < n: out.append((x, y, q[:, 2].max()-.02))
        return out
    TX, TY = GW/2+10.5+3.0, FY+2.6; d.own('FortHeads0', growth.tufts(heads(TX-3.1, TX+3.1, TY-3.1, TY-2.1, 2., 13, 1), (0, -1, 0), 1), section='green'); d.own('FortHeads1', growth.tufts(heads(TX-3.1, TX-2.1, TY-3.1, TY+3.1, 2., 11, 2), (-1, 0, 0), 2), section='green'); d.own('FortHeads2', growth.tufts(heads(GW/2+2, GW/2+10.4, FY+.1, FY+1.6, 1.5, 14, 3), (0, 1, 0), 3), section='green'); d.own('FortHeads3', growth.tufts(heads(15.4, 17.3, FY+6, FY+22, .6, 18, 4), (-1, 0, 0), 4), section='green')
    None and d.own('FortHeads4', growth.tufts(heads(1.5, 6.3, 11.6, 14.8, 3.6, 12, 5), (0, -1, 0), 5, (.25, .7)), section='green')
    m = Mesh(); grown.overgrow(m, grown.wall((TX-3.17, TY+3.0, 0), (0, -1, 0), (-1, 0, 0)), (0, 5.6), (.1, 6.2), R, seed=9, r=.13, every=.9, moss=.5); d.own('FortRootsT', m, section='green'); d.put(stone.hoarding, (TX-3.17, TY+2.7, 4.1), -Q, long=2.9, seed=4, section='timber')
    m = Mesh(); [craft.member(m, a, b, .18, .22, W, 'beam0', seed=i+5, col=.46) for i, (a, b) in enumerate((((11.0, -19.6, WATER-.05), (14.4, -18.3, WATER+.10)), ((12.4, -20.6, WATER-.12), (13.9, -18.0, .30)), ((-12.0, -18.9, WATER-.02), (-9.1, -19.8, WATER-.06))))]; d.own('FortDrift', m, section='fallen')
    d.put(stone.hoarding, (GW/2+1.1, fy, 3.55), long=4.3, seed=2, section='timber')
    stone.WET[0] = None
    return d


def STUB(x): return 3.6 if 1.2 < x < 5.2 else 2.0+.8*math.sin(x*2.1)


def gateroom():
    d = Space('GateRoom', 'The room over the gate', 'office', 'the captain', 'Legion iron and whole shields behind the strongroom\'s grille; the wheel that lifts the gate', )
    w, dd, hh = 10.4, 6.2, 3.7; HO = dict(w=[hole(3.1, 'door', glass=False)], s=[hole(w-1.9, 'window', 1.15, 1.0, 1.35), hole(w-6.1, 'window', 1.15, 1.0, 1.35), hole(w-8.9, 'slit', 1.3, glass=True)], n=[hole(1.7, 'window', 1.15, 1.0, 1.35), hole(9.1, 'slit', 1.3, glass=True)], e=[hole(1.6, 'doorway', 0., 1.5, 2.50, glass=False, carved=True), hole(3.3, 'niche', .95, .8, 1.15, glass=False)])
    d.put(stone.room, (0, 0, 0), w=w, d=dd, h=hh, holes=HO, finish='brick', floor='boards', seed=4, dado=1.05, well=(2.96, .75, 5.44, 1.25))
    m = stone.wall(dd, hh+.1, .42, [hole(1.6, 'doorway', 0., 1.5, 2.55, glass=False, carved=True), hole(4.3, 'window', 1.2, 1.3, 1.3, glass=False, carved=True)], 'brick', inside='brick', seed=6, foot=-.1, clip=False, dado=1.05, proud=.1, cracks=.6); stone.skirting(m, dd, .42, [hole(1.6, 'doorway', 0., 1.5, 2.55), hole(4.3, 'window', 1.2)], 3); d.own('GateStrongWall', m, (7.5, dd, 0), -Q)
    import watch
    d.put(watch.cagegate, (7.99, dd-1.6-.74, .03), -.95, w=1.40, h=2.06, section='swing', seed=2)          # it stands open, for who has the key
    f, row = stone.fireplace(1.5, hh, 2); at = (4.6, dd-.02, 0); d.own('GateHearth', f, at); d.fires.append(dict(row, at=[row['at'][0]+at[0], row['at'][1]+at[1], row['at'][2]], light=True))
    d.put(home.gatewinch, (4.2, 1.0, 0), 0, section='fixed', w=2.5, high=2.95)
    d.put(vault.leaf_wood, (.10, 3.1-.59, .02), Q, w=1.18, h=2.12, head=.2, name='DoorGateRoomIn', section='door', id='GateRoom/gateroom'); d.door('gateroom', (.06, 3.1, 0), 90, 'outside', 'ARGIaDoorGateRoomIn')
    d.put(home.cot, (1.35, dd-.66, 0), Q, seed=2, col=(.30, .20, .16), stripe=(.70, .62, .44), section='fixed')
    for i, (a, b) in enumerate((((3.45, .1, 0), math.pi),), 1): d.put(growth.roots, a, b, seed=i+2, wide=(.9, 1.8)[i], high=3.55, section='marsh')
    d.put(home.shelf, (6.60, dd-.02, 0), 0, wide=1.3, high=1.52, boards=2, seed=3, section='fixed')
    for b in range(2): d.reserve(f'capshelf{b}', 'top', (6.60, dd-.16, 0), 0, (1.2, .24, 1.52+.42*b)); d.goods(f'capshelf{b}-on', {'on': f'capshelf{b}'}, [['ewer', 'book', 'glazed bowl', 'bottle', 'beaker', 'candle#1'], ['candle', 'food wine bottle', 'glazed pot', 'skull', 'bottle', 'dish']][b], ('an ewer, the log and a good bowl', 'wine, a candle and somebody he outlived')[b], 'the captain', 'household', 'full')
    S = d.shell(); d.own('GateClimber', growth.creeper(S, (8.9, dd, 1.2), (0, -1, 0), 1.7, 2.3, seed=4), section='marsh')
    for id, at, yaw in (('door', (.06, 4.3, 2.35), Q), ('desk', (2.18, .06, 2.4), math.pi), ('hearth', (5.75+.35, dd-.06, 2.65), 0.), ('strong', (w-.06, 2.1, 2.4), -Q)): d.lamp(id, at, yaw)
    for x in (w-1.9, w-6.1, 1.7): s = x == 1.7; X = (x if s else w-x); d.glow((X, dd-.5 if s else .5, 1.9), (.74, .82, .86), 4.2, watts=20.)
    for i_, x_ in enumerate((2.62, 7.36)): d.own(f'GateFrame{i_}', stone.frame(dd, hh, seed=i_*9), (x_, 0, 0))
    d.ambient = (.072, .068, .060); d.put(dress.keyboard, (7.06, 3.05, 0), -Q, section='fixed') if False else None
    d.zone('A', (.0, .0, 0), (2.9, dd, 3.4), 'the captain\'s own end', 'w'); d.zone('B', (2.9, .0, 0), (7.48, dd, 3.4), 'the wheel and the hearth', 'w'); d.zone('S', (7.94, .0, 0), (w, dd, 3.4), 'the strongroom', 'w')
    C = 'the captain'; t = lambda *a, **k: d.stand(*a, **k)
    t('desk', 'desk', (1.55, .62, 0), math.pi, 'table', 'the watch rota, a map and a cold cup', items=['book:Brief History of the Empire, v1', 'ink', 'pen', 'candle', 'chart', 'beaker', 'coin'], user=C); d.add('desk-chair', 'chair', 'seat', 'his', put={'at': 'desk', 'side': 'front', 'gap': .05}, user=C)
    H = dict(held=held, owner=C); L = lambda *a, **k: sets.lay(d, *a, **{**H, **k}); L('A', 'captain', 3, 1.2, walls='nsw', user=C); L('B', 'captain', 5, .9, walls='ns', user=C)
    for k, (pc, x, y, yaw, rl, why, it, q) in enumerate((('strongbox', 9.75, 5.70, 0, 'container', 'the garrison\'s pay, such as it was', None, dict(owner=C, contents='treasure', lock=4)), ('household chest', 8.5, 5.75, 0, 'container', 'seals and deeds', None, dict(owner=C, contents='stock', lock=3)), ('weapon rack', 8.42, .42, math.pi, 'store', 'swords, greased and never given out', ['iron dagger', 'axe'], {}), ('rough open shelf', 9.95, 2.95, -Q, 'store', 'iron by the bar', ['ingot iron', 'ingot steel', 'ingot iron', 'leather strips', 'hammer', 'lockpick', 'ingot steel'], {}))): t(f'strong{k}', pc, (x, y, 0), yaw, rl, why, items=it, **q)
    t('round', 'round table', (5.5, 3.5, 0), 0, 'table', 'where two can eat and nobody is over the wheel', items=['bread', 'cheese', 'bowl', 'candle', 'beaker', 'food wine bottle'], user=C); t('round-a', 'chair', (5.5, 4.35, 0), 0, 'seat', 'its back to the fire', user=C); t('round-b', 'stool', (6.35, 3.3, 0), -Q, 'seat', 'for the sergeant', user='the sergeant'); t('logs', 'small firewood stack', (3.1, 5.85, 0), 0, 'store', 'rafters, split small'); d.put(home.rug, (2.9, 3.3, 0), .06, seed=1, w=1.5, l=2.3, section='mending'); d.put(stone.passage, (w+.55, 4.60, 0), 0, long=4.6, w=1.9, seed=4); d.glow((w+1.6, 4.6, 2.1), (1., .72, .42), 3.4, kind='lamp glow', watts=20.); d.glow((w+4.3, 4.6, 1.7), (.74, .82, .86), 3.2, watts=14.)
    for k_, (y_, yw_) in enumerate(((5.53, 0.), (3.67, math.pi))): d.put(home.shelf, (w+1.66, y_, 0), yw_, wide=.96, high=1.12, boards=2, seed=12+k_, section='fixed'); [(d.reserve(f'deep{k_}{b}', 'top', (w+1.66, y_-.14 if k_ == 0 else y_+.14, 0), yw_, (.9, .24, 1.12+.42*b)), d.goods(f'deep{k_}{b}-on', {'on': f'deep{k_}{b}'}, [[['ewer', 'glazed bowl', 'beaker'], ['glazed pot', 'bottle', 'skull']], [['crock', 'bottle', 'dish'], ['ewer', 'glazed pot', 'candle']]][k_][b], 'plate and sealed pots off a sunk villa', 'the captain', 'treasure', 'full')) for b in range(2)]
    d.lamp('vault', (w+2.62, 4.60, 2.58), 0., hang='rope'); d.zone('V', (w+.6, 3.75, 0), (w+5.0, 5.45, 2.4), 'the vault behind the strongroom', 'e');d.put(home.shelf, (9.25, dd-.02, 0), 0, wide=1.5, high=1.45, boards=2, seed=8, section='fixed'); [(d.reserve(f'hoard{b}', 'top', (9.25, dd-.16, 0), 0, (1.4, .24, 1.45+.42*b)), d.goods(f'hoard{b}-on', {'on': f'hoard{b}'}, [['ingot iron', 'ingot steel', 'ingot iron', 'coin', 'ewer'], ['glazed pot', 'bottle', 'dish', 'skull', 'beaker']][b], ('bars, a purse and a taken ewer', 'what was taken off smugglers')[b], 'the captain', 'treasure', 'full')) for b in range(2)]; d.glow((9.0, 4.6, 2.3), (1., .74, .44), 3.6, kind='lamp glow', watts=40.); d.put(stone.seat, (6.62, dd-.02, 0), 0, long=1.34, seed=3, section='fixed'); d.glow((9.1, 4.5, 2.1), (1., .72, .42), 4.2, kind='lamp glow', watts=46.)
    d.leave('wheel', 'zone:B', 'two men walk round the wheel here')
    for s in 'nesw': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'the lamp, the hearth, the wheel and the roots are its dressing', wall=s) for z in 'ABSV']
    return d


def barracks():
    d = Space('GateBarracks', 'The barracks on the bank', 'guard', 'the garrison', 'a bunk, a hot meal at the long table, and dice with the watch')
    w, dd, hh = 15.4, 5.6, 3.9; ax = 7.9; W_ = lambda x: w-x; HO = dict(s=[hole(W_(3.9), 'door', glass=False), hole(W_(1.0), 'window', 1.15), hole(W_(6.5), 'window', 1.15), hole(W_(9.1), 'window', 1.15), hole(W_(11.7), 'niche', .9, 1.24, 1.5, glass=False), hole(W_(14.3), 'window', 1.15)], n=[hole(4.4, 'window', 1.2), hole(11.2, 'window', 1.2)])
    d.put(stone.room, (0, 0, 0), w=w, d=dd, h=hh, holes=HO, finish='brick', floor='iwflag', seed=9, dado=1.15, step=1.2, avoid=((7.9, .75),))
    m = stone.wall(dd, hh+.1, .55, [hole(dd/2, 'gate', 0., 3.3, 3.25, glass=False, carved=True)], 'brick', inside='brick', seed=12, foot=-.1, clip=False, dado=1.15, proud=.1); stone.skirting(m, dd, .55, [hole(dd/2, 'gate', 0., 3.3, 3.25)], 5); d.own('BarracksArch', m, (ax+.27, dd, 0), -Q)
    f, row = stone.fireplace(1.9, hh, 5); at = np.array([.02, dd/2, 0]); d.own('BarracksHearth', f, at, Q); p = row['at']; d.fires.append(dict(row, at=[float(at[0]-p[1]), float(at[1]+p[0]), p[2]], light=True))
    d.put(vault.leaf_wood, (3.9-.59, .10, .02), 0, w=1.18, h=2.12, head=.2, name='DoorBarracksIn', section='door', id='GateBarracks/barracks') if False else d.put(vault.leaf_wood, (3.9+.59, .10, .02), math.pi, w=1.18, h=2.12, head=.2, name='DoorBarracksIn', section='door', id='GateBarracks/barracks'); d.door('barracks', (3.9, .06, 0), 0, 'outside', 'ARGIaDoorBarracksIn')
    d.put(home.mess, (4.1, 2.80, 0), 0, long=3.5, seed=1, section='fixed'); d.reserve('mess', 'top', (4.1, 2.80, 0), 0, (3.3, .76, .775)); d.goods('mess-on', {'on': 'mess'}, ['bowl', 'bread', 'bowl#2', 'beaker', 'candle', 'cheese', 'ale', 'food bread a', 'beaker#2', 'kettle', 'apple', 'coin', 'iron dagger'], 'bowls, bread, cheese and a game of coins left off', 'the garrison', 'kitchen', 'full')
    for i, x in enumerate((9.35, 13.1)): d.put(home.bunkbed, (x, dd-.03, 0), 0, seed=i, section='fixed')
    d.put(home.bunkbed, (w-.38, 1.42, 0), -Q, seed=3, section='fixed')
    for i, x in enumerate((10.7, 13.08)): d.put(dress.pegrail, (x, dd-.02, 0), 0, seed=i, wide=.8, z=1.75, hang=(2, 3)[i], section='fixed') if False else None
    for i, (x, h_) in enumerate(((10.4, 1),)): d.put(dress.pegrail, (x, .02, 0), math.pi, seed=i, wide=1.4, z=1.9, hang=h_, section='fixed')
    d.put(home.panrail, (.03, 4.86, 0), Q, wide=1.25, seed=1, z=2.15, section='fixed'); d.put(home.colours, (w-.05, 2.80, 3.14), -Q, seed=5, r=.30, long=1.25, section='fixed')
    d.put(dress.armsrack, (2.38, .03, 0), math.pi, wide=1.4, section='fixed'); d.put(home.shelf, (2.2, dd-.02, 0), 0, wide=1.9, high=1.22, boards=3, seed=1, section='fixed')
    for b in range(3): d.reserve(f'shelf{b}', 'top', (2.2, dd-.16, 0), 0, (1.8, .24, 1.22+.42*b)); d.goods(f'shelf{b}-on', {'on': f'shelf{b}'}, [['crock', 'bowl', 'ewer', 'pot', 'crock#2', 'bowl#2', 'glazed pot'], ['bottle', 'candle', 'salt', 'food wine bottle', 'glazed pot', 'beaker', 'bottle#2', 'crock'], ['pot', 'dish', 'bowl', 'crock', 'ewer', 'beaker#2']][b], ('crocks, a bowl and a ewer', 'bottles, a candle and the salt', 'what the cook saves for feast days')[b], 'the garrison', 'kitchen', 'full')
    d.put(stone.arcade, (w, dd, 0), -Q, long=dd, spring=1.95, bays=2, seed=3, rise=1.08, deep=.30); [d.put(home.banner, (w-.03, y_, 2.80), -Q, w=.8, drop=1.2, seed=i+30, col=c_, section='mending') for i, (y_, c_) in enumerate(((1.485, (.42, .10, .08)), (4.115, (.14, .22, .24))))]
    for i, (at_, yaw) in enumerate((((7.0, dd-.05, 0), 0.),)): d.put(growth.roots, at_, yaw, seed=i+1, wide=1.5, high=3.75, section='marsh')
    [d.own(f'BarracksSprigs{i}', growth.tufts([(x_+(da if o_[1] else 0), y_+(0 if o_[1] else da), z_+dz) for da, dz in ((0, 0), (.21, -.11), (-.14, .20), (.05, .43), (-.3, -.07))], o_, i+5, (.10, .26), 3), section='marsh') for i, (x_, y_, z_, o_) in enumerate(((w-.02, 4.95, 3.0, (-1, 0, 0)), (w-.02, .7, 2.9, (-1, 0, 0)), (1.0, dd-.02, 2.7, (0, -1, 0)), (12.3, dd-.02, 2.9, (0, -1, 0))))]
    for id, at_, yaw in (('door', (2.5, .06, 2.5), math.pi), ('mess', (5.9, dd-.06, 2.5), 0.), ('arch', (ax+.62, 4.9, 2.5), Q), ('far', (13.0, .06, 2.55), math.pi)): d.lamp(id, at_, yaw)
    for x, s in ((1., 0), (6.5, 0), (9.1, 0), (14.3, 0), (4.4, 1), (11.2, 1)): d.glow((x, dd-.5 if s else .5, 1.9), (.74, .82, .86), 4.0, watts=18.)
    d.ambient = (.072, .068, .060); d.zone('A', (.0, .0, 0), (7.6, dd, 3.5), 'the mess', 's'); d.zone('B', (8.2, .0, 0), (w, dd, 3.5), 'the bunks', 'w'); O = 'the garrison'; t = lambda *a, **k: d.stand(*a, **k)
    t('beer', 'wide barrel stand', (6.75, .42, 0), math.pi, 'store', 'small beer, two days old'); t('cup', 'cupboard', (6.35, dd-.45, 0), 0, 'container', 'tin plates, one to a man', owner=O, contents='household') if False else t('cup', 'dresser', (5.6, dd-.45, 0), 0, 'container', 'tin plates, one to a man', owner=O, contents='household', items=['bowl', 'glazed bowl', 'ewer', 'candle']); t('wood', 'firewood', (.46, 1.05, 0), Q, 'store', 'slates off, rafters in'); t('sack', 'tied sack', (.4, 5.2, 0), .3, 'store', 'rice'); t('pot', 'store barrel', (.45, 4.5, 0), Q, 'container', 'water', owner=O, contents='food'); t('stool-m', 'stool', (1.15, 1.75, 0), 1.9, 'seat', 'nearest the fire', user=O)
    for k, (pc, x, y, yaw, rl, why, it) in enumerate((('small chest', 9.35, 4.1, 0, 'container', 'two share this one', None), ('small chest', 11.35, 5.2, 0, 'container', 'a soldier\'s whole goods', None), ('small chest', 13.1, 4.1, 0, 'container', 'locked, and the key is round his neck', None), ('small table', 11.5, 1.7, .3, 'table', 'cards, and what was bet on them', ['coin', 'beaker', 'candle', 'coin#1', 'bottle', 'apple']), ('straw post', 9.0, .80, math.pi, 'store', 'hacked at every morning', None), ('washstand', 13.9, .5, math.pi, 'station', 'one basin for the row', ['bowl', 'soap']))): t(f'sl{k}', pc, (x, y, 0), yaw, rl, why, items=it, **(dict(owner=O, contents='clothes', lock=k == 2 and 2 or 0) if rl == 'container' else {}))
    d.add('card-a', 'stool', 'seat', 'losing', put={'at': 'sl3', 'side': 'back', 'gap': .08}, user=O); d.add('card-b', 'stool', 'seat', 'winning', put={'at': 'sl3', 'side': 'front', 'gap': .08}, user=O); [sets.lay(d, *a, held=held, owner=O, user=O) for a in (('A', 'garrison-mess', 3, 1.0), ('B', 'garrison-sleep', 4, .8))]; d.put(home.rug, (9.9, 2.9, 0), Q+.05, seed=2, w=1.25, l=2.2, col=(.36, .33, .25), section='mending'); d.put(home.banner, (6.55, .03, 3.25), math.pi, w=.0+.9, drop=1.0, seed=5, section='mending');  d.put(home.hungnet, (5.6, 2.9, hh-.35), .3, seed=1, section='mending')
    for i, x in enumerate((10.72, 14.5)): d.reserve(f'by{i}', 'top', (x, 4.98, 0), 0, (.34, .5, .02)); d.goods(f'by{i}-on', {'on': f'by{i}'}, [['boot', 'candle'], ['boot#2', 'lantern']][i], ('boots and a candle', 'boots and a lantern')[i], O, 'household', 'some')
    for s in 'nesw': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'the bunks, the pegs, the lamps and the roots are its dressing', wall=s) for z in 'AB']
    return d


SCENE = dict(id='flooded-fort', title='The fort that became a lake', outside=outside, rooms=[gateroom, barracks], hour='day', review=True, start=(0, -31, 0), radius=40,
             line='The drains of this Legion fort were blocked when the Legion marched out, and its yard filled; whoever holds it now goes in by plank or by boat, and sleeps on the one dry bank.',
             views=[('from the track', None, (-7.5, -33.5, 1.9), (.8, -14, 5.0), 22), ('at the gate', None, (3.6, -27.4, 1.65), (-.8, -15, 4.0), 21), ('the yard from the planks', None, (4.5, -8.6, 1.6), (-4.6, 9, 2.3), 20), ('back from the bank', None, (1.5, 9.6, 1.72), (-4.6, -11, 4.0), 20), ('the torn tower', None, (1.2, 3.2, 1.55), (17, -11, 4.6), 26), ('the captain\'s room', 'GateRoom', (.62, 3.25, 1.64), (7.2, 3.75, 1.28), 18), ('the strongroom', 'GateRoom', (4.85, 4.42, 1.62), (9.6, 4.32, 1.26), 18), ('the long table', 'GateBarracks', (7.45, 1.25, 1.65), (.5, 3.7, 1.15), 17), ('the bunks', 'GateBarracks', (8.75, 2.15, 1.62), (15, 3.35, 1.12), 16)],
             stands_for=['imperial-ruin-m23-m103', 'fort-rustmoth', 'fort-willowmoth', 'fort-silvermoth', 'fort-gysilla', 'rainbreaker-keep', 'southwatch-keep', 'fort-shellmoth', 'imperial-ruin-2-m109', 'imperial-ruin-22-m105', 'imperial-ruin-14-m109', 'fort-swiftmoth', 'fort-reedmoth'])
