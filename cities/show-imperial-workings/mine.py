"""The burnt gold mine: terraces cut in a hill, a headframe, a trestle that stops in the air, two levels of drift and what was walled off under them."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import cover, craft, hollow, works
import cut, dress, drift, land, sets, tower, vault                                        # noqa: F401
from looks import BAY, F, I, W
X = lambda i: i*BAY; LOW = -BAY; N2 = math.pi/2
# the upper level at z = 0, the lower at -4.2; a drift for each letter, joined to its neighbours: S a slope down to the south from this level
UPPER = """
.D...
.DDDD
.D..S
DD..S
"""
LOWER = """
.......
.......
VDDD...
...DDDD
"""


def lay(d, plan, z, skip=(), ox=0):
    """A plan of drifts: each letter D becomes the piece its neighbours ask for. Gives {(column, row): kind}."""
    R = plan.strip('\n').split('\n')[::-1]; C = {(i+ox, j): c for j, r in enumerate(R) for i, c in enumerate(r) if c != '.'}; out = {}
    for (i, j), c in C.items():
        if c in 'SV': continue
        o = ''.join(s for s, (x, y) in drift.SIDES.items() if (i+x, j+y) in C and not (C[(i+x, j+y)] == 'S' and s != 's') or (i, j, s) in skip); o = ''.join(s for s in 'nesw' if s in o)
        kind, yaw = {'ns': ('straight', 0), 'ew': ('straight', N2), 'es': ('turn', 0), 'ne': ('turn', N2), 'nw': ('turn', 2*N2), 'sw': ('turn', -N2), 'nes': ('tee', 0), 'new': ('tee', N2), 'nsw': ('tee', 2*N2), 'esw': ('tee', -N2), 'nesw': ('cross', 0), 's': ('end', 0), 'e': ('end', N2), 'n': ('end', 2*N2), 'w': ('end', -N2)}[o]
        d.put(drift.drift, (X(i), X(j), z), yaw, kind=kind, seed=(i*3+j) % 2); out[(i, j)] = (kind, yaw)
    return out


def face_of(d, x0, y0):
    """How far the south side of the drift lies from its middle line, asked of the rock itself, for a piece that is turned half round and stood at (x0, y0)."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    T = []
    for r in d.refs:
        if 'WrkDrift' not in r['key'] or abs(r['at'][0]-x0) > 7 or abs(r['at'][1]-y0) > 1 or abs(r['at'][2]) > 1: continue
        c, s = math.cos(r['yaw']), math.sin(r['yaw']); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); T += [P.reshape(-1, 3) @ M.T+r['at'] for P, *_ in d.pieces_(r['key']).merged().values()]
    E = EmbreeScene(); TriangleMesh(E, np.concatenate(T).reshape(-1, 3, 3).astype('f4')); return lambda x, z: min(3., float(E.run(np.array([[x0-x, y0, z]], 'f4'), np.array([[0, -1., 0]], 'f4'), query='DISTANCE')[0]))


def levels():
    d = Space('MineLevels', 'The levels', 'works', 'outlaws', 'gold in the burnt gallery; the concession\'s payroll behind a broken wall; a way through to the cavern the Empire walled off')
    U = lay(d, UPPER, 0., skip={(1, 3, 'n')}); L = lay(d, LOWER, LOW, skip={(4, 0, 'n'), (4, 0, 'e')}, ox=-2)
    # down from the upper level in two slopes, side by side with a landing: 4.2 m in all
    d.put(drift.drift, (X(4), X(1), 0), 0, kind='down', seed=0); d.put(drift.drift, (X(4), X(0), -BAY/2), 0, kind='down', seed=1)
    d.put(drift.drift, (X(4), X(-1), LOW), N2*2, kind='turn', seed=0) if False else None
    ST = dict(whole='whole', charred='charred'); g = np.random.default_rng(4)
    def timber(i, j, z, yaw, states, boards=.8, at=(-1.4, 0, 1.4)):
        c, s = math.cos(yaw), math.sin(yaw)
        for k, q in enumerate(at):
            st = states[k % len(states)]; x, y = X(i)-q*s, X(j)+q*c; d.put(drift.props, (x, y, z), yaw, state=st, seed=int(g.integers(3)), section='props')
            if q < 1.3 and g.random() < boards: d.put(drift.lagging, (x-.7*s, y+.7*c, z), yaw, state='charred' if st in ('charred', 'fallen') else 'whole', seed=int(g.integers(3)), section='props')
    w, c, k, f = 'whole', 'charred', 'cracked', 'fallen'
    timber(1, 3, 0, 0, (w, w, k)); timber(2, 2, 0, N2, (c, c, c), .7); timber(3, 2, 0, N2, (c, f, c), .4); timber(1, 1, 0, 0, (w, k, w)); timber(4, 1, 0, 0, (c, w, c), .5, (1.2,)); timber(2, 0, LOW, N2, (w, w, k)); timber(3, 0, LOW, N2, (k, w, w)); timber(1, 2, 0, 0, (w, w), .5, (-1.7, 1.7)); timber(1, 0, 0, N2, (w,), 0, (1.6,)); timber(0, 0, 0, N2, (w,), 0, (-1.5,)); timber(1, 0, LOW, 0, (w,), .6, (1.6,)); timber(4, 0, LOW, N2, (w,), 0, (1.6,)); timber(-1, 1, LOW, N2, (w, k, w), .8); timber(0, 1, LOW, N2, (k, w), .7, (-1.2, 1.2))
    # rails
    for i, j, yaw, kd, z in ((1, 3, 0, 'straight', 0), (1, 2, 0, 'straight', 0), (1, 1, 0, 'broken', 0), (2, 0, N2, 'straight', LOW), (3, 0, N2, 'straight', LOW)): d.put(drift.rails, (X(i), X(j), z), yaw, kind=kd, section='rails')
    d.put(drift.cart, (X(1), X(2)-.9, .12), N2, fill='rock', section='gear'); d.put(drift.cart, (X(3)+.6, X(0), LOW+.12), 0, seed=1, section='gear'); d.own('MineCartDown', tower.tilt(drift.cart(seed=2), 82, 8), (X(2)+1.25, X(2)-.62, .40), .35, section='gear'); d.put(drift.heap_ore, (X(2)+.5, X(2)-.30, 0), .4, seed=9, section='fallen')
    for i, k in ((2, 'broken'), (3, 'straight'), (4, 'broken')): d.put(drift.rails, (X(i), X(2), 0), N2, kind=k, seed=i % 3, section='rails')
    m = Mesh(); g = np.random.default_rng(31)                                # what the fire brought down in the gallery and nobody has carried out
    for i in range(16): x = X(2)-1.2+g.uniform(0, 5.6); y = X(2)+g.uniform(-1.0, 1.0); a = g.uniform(-.7, .7)+(math.pi/2 if i % 5 == 0 else 0); L = g.uniform(.5, 1.7); z = g.uniform(.05, .12); craft.member(m, (x-L/2*math.cos(a), y-L/2*math.sin(a), z), (x+L/2*math.cos(a), y+L/2*math.sin(a), z+g.uniform(-.02, .12)), g.uniform(.07, .16), g.uniform(.03, .10), W, ('beam0', 'board0', 'beam1')[i % 3], seed=i, col=g.uniform(.14, .34))
    craft.chain(m, [(X(2)+.2+.22*i, X(2)-.55+.18*math.sin(i*1.3), .03) for i in range(9)], I, 'bar', .09, .013); d.own('MineBurnt', m, section='fallen'); [d.put(dress.muck, (x, y, 0), k*1.3, seed=k % 4, half=(1.2, .7), straw=16, stones=30, chip='iwrock', col=(.42, .36, .30), section='fallen') for k, (x, y) in enumerate(((X(2)-.6, X(2)), (X(2)+1.2, X(2)-.3), (X(3)-.3, X(2)+.2), (X(1), X(2)+1.4), (X(1), X(3)-.6)))]
    # the way in
    d.put(drift.portal, (X(1), X(3)+BAY/2-.1, 0), math.pi, deep=.7, section='props'); m = Mesh(); q = BAY/2; m.quad('iwglass', *[(X(1)+x, X(3)+q+.5, z) for x, z in ((1.3, 0), (-1.3, 0), (-1.3, 2.4), (1.3, 2.4))][::-1], [(.4, .4), (.6, .4), (.6, .6), (.4, .6)], .8); d.own('MineDaylight', m)
    d.door('mine-adit', (X(1), X(3)+2.0, 0), 180, 'outside', None)
    # the winze: a shaft from the winch house down through both levels, seen in the room at the west
    cave = lambda P: hollow.any_of(hollow.ball(P, (-2.3, .2, 1.6), (3.6, 3.4, 3.0)), hollow.way(P, [(-.4, 0, 0), (4., 0, 0)], drift.WIDE, drift.HIGH), hollow.room(P, (-2.6, .3, 2.2), (1.9, 1.9, 9.), .2), hollow.way(P, [(-2.6, .3, LOW), (-2.6, .3+.01, LOW)], 1.25, 7.), soft=.3)
    # the lower west room is a station; the cavern lies behind the seal
    big = Mesh(); C0 = (X(-2), X(1)+BAY/2+7.6, LOW)
    sp = lambda P: hollow.any_of(hollow.ball(P, (0, .5, 1.8), (8.2, 6.4, 5.6)), hollow.ball(P, (4.6, 3.4, .9), (5.0, 4.2, 4.2)), hollow.way(P, [(0, -4, 0), (0, -8.6, 0)], 1.30, 2.5), soft=.9)
    sp2 = lambda P: np.maximum(sp(P), -(P[..., 2]+.0-.35*np.clip((np.hypot(P[..., 0]+1.2, P[..., 1]-2.2)-2.6)/2.2, -3.2, 0)))
    hollow.skin(big, 'iwrock', sp2, (-9.6, -7.6, -2.2), (10.6, 9., 8.4), .5, .42, 2.4, 11, .25, 1.0, tris=6500, floors='iwearth', tint=drift.wet(.6, .5)); V = [r[0] for r in big.parts['iwearth']]
    for x in np.arange(-8, 9.1, 1.0):
        for y in np.arange(-7.6, 7.1, 1.0):
            if sp(np.array([[x, y, .8]]))[0] < 0: z = .35*np.clip((math.hypot(x+1.2, y-2.2)-2.6)/2.2, -3.2, 0); big.solid((x, y, z-.2), (1.02, 1.02, .4))
            elif sp(np.array([[x, y, .8]]))[0] < 1.4: big.solid((x, y, 1.6), (1.02, 1.02, 3.6))
    d.own('MineCavern', big, C0); vx, vy = X(-2), X(1); d.put(vault.cap, (vx, vy, LOW), seed=1); d.put(vault.floor, (vx, vy, LOW), seed=1, wear=.8); [d.put(vault.pier, (vx+a*2.1, vy+b*2.1, LOW), seed=(a+b) % 3) for a in (-1, 1) for b in (-1, 1)]; [d.put(vault.rib, (vx+x*2.1, vy+y*2.1, LOW), a, seed=i % 3) for i, (x, y, a) in enumerate(((0, 1, 0), (-1, 0, N2), (0, -1, math.pi), (1, 0, -N2)))]
    d.put(vault.face, (vx, vy+2.1, LOW), 0, kind='bricked', seed=0); d.put(vault.bricked, (vx, vy+2.1-.17, LOW), 0, broken=True, seed=2); d.put(vault.face, (vx+2.1, vy, LOW), -N2, kind='portal', seed=0); d.put(vault.face, (vx, vy-2.1, LOW), math.pi, kind='wall', seed=2); d.put(vault.face, (vx-2.1, vy, LOW), N2, kind='break', seed=1); d.put(dress.seals, (vx, vy+2.1-.20, LOW), section='fixed'); [d.put(drift.props, (vx-1.48, vy+q_, LOW), N2*0, seed=k, wide=.56, high=2.7, section='props') for k, q_ in enumerate((1.62,))]; d.own('SealSill', vault.block(Mesh(), (0, 0, -.12), (.95, 3.1, .125), 'iwdress', .03, 0, .7, ''), (vx+2.15, vy, LOW), section='shell'); d.put(dress.tied, (vx+2.1, vy+2.1, LOW), -N2*0, to=(-1.9, .9), section='fixed'); d.put(dress.wallroots, (vx-1.92, vy, LOW), N2, seed=1, n=6, section='marsh')
    # what the water has built in there, and what grows by it
    for k, (x, y, h, r, kd) in enumerate(((-3.6, 4.4, 5.4, .62, 'column'), (3.9, 3.4, 6.0, .75, 'column'), (6.9, 1.4, 4.6, .5, 'column'), (-5.4, 1.2, 4.8, .5, 'column'), (1.2, 5.0, 6.9, .5, 'tooth'), (-1.6, 1.2, 7.0, .55, 'tooth'), (4.8, -.8, 5.8, .5, 'tooth'), (-2.6, -2.2, 5.2, .45, 'tooth'), (-4.9, -.6, 4.6, .4, 'column'))): d.put(drift.dripstone, (C0[0]+x, C0[1]+y, LOW-(.5 if kd == 'column' else 0.)), k*1.3, high=h, r=r, kind=kd, seed=k % 3, section='marsh')
    for k, (x, y, h, n) in enumerate(((-2.6, -3.4, 1.3, 3), (2.9, -3.2, 1.1, 4), (-4.6, 2.6, 2.3, 3), (4.9, 1.6, 2.6, 4), (2.6, 5.4, 2.0, 3), (-1.2, 5.8, 1.6, 4), (6.6, -1.4, 1.4, 3))): d.put(drift.toadstool, (C0[0]+x, C0[1]+y, LOW-.12), k*2.1, high=h, n=n, seed=k % 3, section='marsh'); d.glow((C0[0]+x, C0[1]+y-.3, LOW+h*.7), (.50, 1., .66), 4.2, kind='fungus', watts=16.)
    for k, (x, y, h) in enumerate(((-1.8, -1.6, 1.3), (1.6, -2.2, .9), (3.0, .6, 1.7), (-3.2, 1.0, 1.1), (5.4, -.4, .8), (.9, 1.6, 1.2))): d.put(drift.dripstone, (C0[0]+x, C0[1]+y, LOW-.25), k*1.7, high=h*2.2, r=.34, kind='spike', seed=k % 3, section='marsh')
    fern = [np.array([C0[0]+x, C0[1]+y, LOW-.05]) for x, y in ((-2.2, -3.0), (-1.5, -3.4), (-.9, -2.8), (1.2, -3.2), (1.9, -2.9), (2.4, -3.5), (-3.9, -1.0), (4.0, -1.4), (3.4, -2.4), (-2.9, 2.0), (2.2, 2.6), (.2, 3.4), (-.9, 4.0), (4.6, .6))]; d.own('CavernFern', dress.ledgegreen(fern*2, [(0, -1, 0)]*14+[(0, 1, 0)]*14, 5, (.4, 1.1)), section='marsh')
    d.put(dress.greatroot, (C0[0]-.4, C0[1]+3.0, LOW-.3), .7, seed=2, drop=7.2, thick=.34, spread=2.4, section='marsh')
    wx, wy = C0[0]+1.5, C0[1]+4.6                                  # where the water comes in through the roof: docs/identities/imperial-workings/water.json
    d.glow((wx, wy-.5, LOW+6.2), (.70, .92, 1.), 9., watts=120.)
    # the overseers' strongroom, at the east of the lower level: one vaulted bay in brick
    ex, ey = X(5)+.0, X(0); d.put(vault.cap, (ex, ey, LOW), seed=1); d.put(vault.floor, (ex, ey, LOW), seed=0); [d.put(vault.pier, (ex+a*2.1, ey+b*2.1, LOW), seed=(a+b) % 3) for a in (-1, 1) for b in (-1, 1)]; [d.put(vault.rib, (ex+x*2.1, ey+y*2.1, LOW), a, seed=i % 3) for i, (x, y, a) in enumerate(((0, 1, 0), (-1, 0, N2), (0, -1, math.pi), (1, 0, -N2)))]
    d.put(vault.face, (ex, ey+2.1, LOW), 0, kind='niche', seed=0); d.put(vault.face, (ex+2.1, ey, LOW), -N2, kind='break', seed=1); d.put(vault.face, (ex, ey-2.1, LOW), math.pi, kind='wall', seed=1); d.put(vault.face, (ex-2.1, ey, LOW), N2, kind='portal', seed=0)
    # fallen rock, fungus, roots, ore
    for at, s, y in (((X(3)+1.2, X(2)+.8, 0), 0, .4), ((X(0)+.2, X(0)+.5, 0), 1, 1.), ((X(1)+1.0, X(1)-1.3, 0), 2, 2.), ((X(4)-.9, X(0)+.0-.9+.0, LOW), 1, 0.)): d.put(drift.fall, at, y, seed=s, half=((1.2, 1.0, 1.1) if s != 1 else (1.0, .8, .9)), n=22, section='fallen')
    for i, (x, y, z, a) in enumerate(((X(2)+1.4, X(2)+1.05, 0, 0), (X(3)-1.4, X(2)-1.05, 0, math.pi), (X(2), X(0)+1.05, LOW, 0), (X(3)+1.4, X(0)-1.05, LOW, math.pi), (X(2)-1.4, X(0)+1.05, LOW, 0), (X(1)+1.05, X(1)+1.4, 0, -N2), (X(4)+1.02, X(1)+1.2, 0, -N2), (X(4)-1.05, X(0)-.9, LOW, N2))): d.put(drift.fungus, (x, y, z+.2), a, seed=i % 3, section='marsh'); d.glow((x*.9+.1*X(2), y*.6+.4*(X(2) if z == 0 and i < 2 else X(0) if z < 0 else y), z+1.2), (.45, 1., .62), 3.2, kind='fungus', watts=3.5)
    d.put(dress.roots, (X(1)+.3, X(2), 2.55), .4, seed=0, drop=1.6, n=6, spread=.9, section='marsh'); [d.put(dress.roots, (C0[0]+x, C0[1]+y, LOW+h), q, seed=1, drop=3.4, n=8, thick=.12, section='marsh') for x, y, h, q in ((3., 2, 5.6, 1.), (-1.4, -2.2, 5.4, 2.), (.4, 4.4, 6.6, 3.))]; [d.own(f'MineVein{k}', drift.vein(seed=k, rock=face_of(d, x, X(2))), (x, X(2), 0), math.pi, section='fixed') for k, x in ((1, X(2)+.3), (2, X(3)+.2))]; lad = tower.tilt(works.ladder(2.6, W, F), 86, 0); d.own('MineLadder', lad, (X(2)+1.0, X(2)+.75, .10), -1.15, section='gear')
    d.put(drift.spill, (vx+1.35, vy+1.45, LOW), .8, seed=5, half=(.55, .4, .28), n=34, section='fallen')
    d.pool([(C0[0]-14, C0[1]-7), (C0[0]+14, C0[1]-7), (C0[0]+14, C0[1]+12), (C0[0]-14, C0[1]+12)], LOW-.42)
    # light
    lamps = (('adit', (X(1)-.98, X(3)+1.4, 1.95), N2), ('cross', (X(1)-1.0, X(2)-1.7, 1.95), N2), ('far', (X(3)+1.2, X(2)-1.02, 1.95), math.pi), ('burnt', (X(2)+1.4, X(2)+1.0, 1.95), 0), ('camp', (X(0)+1.5, X(0)+1.0, 1.9), 0), ('low-1', (X(2)-1.4, X(0)+1.0, LOW+1.95), 0), ('low-2', (X(3)+1.4, X(0)-1.0, LOW+1.95), math.pi), ('seal', (X(-2)-1.75, X(1)+1.35, LOW+1.95), N2), ('seal2', (X(-2)+1.1, X(1)-1.75, LOW+1.95), math.pi), ('west', (X(-1)+1., X(1)+1.0, LOW+1.95), 0), ('strong', (ex+.9, ey-1.9, LOW+1.95), math.pi), ('slope', (X(4)-1.0, X(1)+1.2, 1.9), N2))
    for id, at, yaw in lamps: d.lamp(id, at, yaw)
    d.fire('camp-fire', 'hearth', (X(0)-.35, X(0)-.2, .10), .9); d.glow((X(1), X(3)+1.2, 1.6), (.80, .88, 1.), 6., watts=60.); d.glow((C0[0], C0[1]+2., LOW+2.2), (.42, .86, .80), 9., kind='cave glow', watts=110.); d.glow((C0[0]+5, C0[1]+4, LOW+1.6), (.45, 1., .62), 6., kind='fungus', watts=40.)
    # parts and furniture
    z = lambda l, i, j, zz, u, way, a=1.15, b=1.15: d.zone(l, (X(i)-a, X(j)-b, zz), (X(i)+a, X(j)+b, zz+2.4), u, way)
    z('A', 0, 0, 0, 'the outlaws\' hole', 'e', 1.6, 1.3); z('B', 1, 3, 0, 'the way in', 's', 1.1, 1.9); z('C', 3, 2, 0, 'the burnt gallery', 'w', 1.9, 1.1); z('D', 2, 0, LOW, 'the low drift', 'e', 1.9, 1.1); z('E', -2, 1, LOW, 'before the seal', 'e', 1.9, 1.9); d.zone('F', (ex-1.7, ey-1.85, LOW), (ex+1.9, ey+1.85, LOW+3.2), 'the overseers\' strongroom', 'w'); d.zone('G', (C0[0]+2.2, C0[1]-2.6, LOW), (C0[0]+6.6, C0[1]+1.6, LOW+3), 'the shore of the cavern', 'w')
    H = dict(held=held, owner='outlaws'); L_ = lambda *a, **q: sets.lay(d, *a, **{**H, **q})
    for k, (pc_, s_, a_, r_, w_) in enumerate((('stack of crates', 'n', 0.12, 'store', 'wedges'), ('tied sack', 's', 0.6, 'store', 'lime against the damp'), ('rope coil', 'n', 0.4, 'store', 'for the shaft'), ('deep basket', 's', 0.8, 'store', 'ore that was sorted and left'), ('store barrel', 'n', 0.75, 'store', 'water for fires'), ('crate', 's', 0.1, 'store', 'candles'))): d.add(f'more-c-{k}', pc_, r_, w_, put={'against': s_, 'in': 'zone:C', 'along': a_}, **({'user': ''} if r_ == 'seat' else {}))
    for k, (pc_, s_, a_, r_, w_) in enumerate((('stack of crates', 'n', 0.2, 'store', 'wedges'), ('rope coil', 's', 0.35, 'store', 'a haul rope'), ('deep basket', 'n', 0.7, 'store', 'ore'), ('tied sack', 's', 0.9, 'store', 'lime'))): d.add(f'more-d-{k}', pc_, r_, w_, put={'against': s_, 'in': 'zone:D', 'along': a_}, **({'user': ''} if r_ == 'seat' else {}))
    L_('A', 'camp', 1, 2., walls='wns', user='an outlaw', hang=0); L_('B', 'station', 2, 2.4, walls='ew', owner='outlaws', hang=0); L_('C', 'station', 3, 2.6, walls='ns', hang=0); L_('D', 'station', 4, 2.6, walls='ns', hang=0); d.stand('seal-cask', 'store barrel', (X(-2)-1.25, X(1)-1.35, LOW), math.pi, 'store', 'lime, set hard'); d.stand('west-crate', 'stack of crates', (X(-1)+.2, X(1)+.62, LOW), 0., 'store', 'wedges and candles, never opened'); d.stand('low-cask', 'store barrel', (X(1)-.3, X(0)+.85, LOW), 0., 'store', 'drinking water, once'); d.stand('low-seat', 'short street bench', (X(3)-.9, X(0)-.62, LOW), math.pi, 'seat', 'for eating with your back to the draught', user='nobody'); d.stand('seal-box', 'crate', (X(-2)+.2, X(1)-1.5, LOW), math.pi, 'store', 'the bricklayers left it'); d.free.append(dict(id='seal-bare', at='zone:E', wall='n', why='the broken seal')); L_('F', 'vault-store', 6, 1.3, walls='ns', owner='the concession')
    d.put(dress.ledge, (ex+.2, ey+1.90, LOW), 0, wide=1.3, deep=.46, high=.75, section='fixed'); d.reserve('pay', 'top', (ex+.2, ey+1.67, LOW), 0, (1.1, .36, .75)); d.add('payroll', 'strongbox', 'container', 'the payroll that was never paid', True, put={'on': 'pay', 'where': [.5, .5]}, owner='free', contents='treasure', lock=3); d.goods('pay-things', {'on': 'pay'}, ['ingot gold', 'coin', 'pen'], 'a bar of gold, some coin and the clerk\'s pen', 'free', 'for sale', 'few')
    d.goods('spilled-ore', {'against': 's', 'in': 'zone:C', 'along': .25}, ['Skyrim.esm:05ACDE', 'Skyrim.esm:05ACDE', 'lantern', 'hammer'], 'gold ore that nobody came back for', 'free', 'stores', 'some', wide=.8)
    d.goods('shore', {'against': 's', 'in': 'zone:G', 'along': .5}, ['root', 'mushroom', 'shell'], 'mushrooms, shells and roots at the water\'s edge', 'free', 'stores', 'some', wide=1.2)
    return d


HUT = dict(w=8.2, d=5.8, seed=1, door=1.0, window=(-2.2,))


def winch_house():
    d = Space('WinchHouse', 'The winch house', 'home', 'outlaws', 'the chief\'s chest; the winch that lets a cage down the shaft'); d.put(drift.hut, (0, 0, 0), outside=False, shaft=(2.0, 1.0, .85), **HUT); d.put(drift.winch, (1.5, -.55, 0), 0, w=1.7, section='gear') if False else d.put(drift.winch, (2.0, 1.0-1.75, .0), 0, w=1.5, section='gear')
    m = Mesh(); craft.rope(m, [(2.0, -.75, 1.2), (2.0, 1.0, 3.3)], .02, F); craft.rope(m, [(2.0, 1.05, 3.3), (2.0, 1.05, -3.)], .02, F); from lite import hoist; hoist.sheave(m, (2.0, .96, 3.34), (1, 0, 0), .26, .10, I, 'bar'); [craft.member(m, (2.0+q*.10, .96, 3.30), (2.0+q*.10, .96, 3.60), .04, .10, I, 'strap', arris=.003) for q in (-1, 1)]; craft.member(m, (.6, .96, 3.62), (3.9, .96, 3.62), .18, .22, W, 'beam0', col=.7); d.own('WinchRope', m, section='gear')
    d.put(drift.stove, (-3.2, 2.86, 0), section='fixed'); d.put(dress.toolrack, (3.26, -1.5, 0), -N2, wide=1.4, section='fixed') if False else d.put(dress.toolrack, (1.2, 2.84, 0), 0, wide=1.5, section='fixed'); d.fire('stove', 'shut', (-3.2, 2.3, .4), None, light=False, why='nobody sees into it'); d.lamp('beam', (-1.6, .6, 2.62), 0, hang='rope'); d.lamp('shaft', (4.02, -.6, 1.95), -N2)
    d.glow((-2.2, -2.5, 1.5), (.80, .88, 1.), 4., watts=22.); d.glow((3.8, 0., 1.5), (.80, .88, 1.), 3.6, watts=14.)
    d.put(vault.leaf_wood, (1.0-.60, -2.90, .02), 0, w=1.2, h=2.03, head=.02, straps=2, name='DoorBoards', section='door', id='WinchHouse/winch-door'); d.door('winch-door', (1.0, -2.8, 0), 0, 'outside', 'ARGWrkDoorBoards')
    d.zone('A', (-4.04, -2.84, 0), (.3, 2.84, 2.6), 'the chief\'s end', 'e'); d.zone('B', (.3, -2.84, 0), (4.04, -1.3, 2.6), 'by the door', 'w')
    S = d.stand; O = 'the chief'; S('bed', 'fine narrow bed', (-3.58, -.95), 0., 'bed', 'a Gideon merchant\'s, carried up here in pieces', user=O); S('chest', 'household chest', (-1.30, 2.52), 0., 'container', 'he wears its key', owner=O, contents='treasure', lock=3)
    S('table', 'work table', (-1.45, -.30), math.pi, 'table', 'for shares, maps and dice', items=['book:Improved Emperor\'s Guide to Black Marsh III', 'coin', 'ale', 'iron dagger', 'bread', 'candle', 'pen', 'bowl', 'coin'], user=O); d.add('chair', 'chair', 'seat', 'his, where he can see the door', put={'at': 'table', 'side': 'front', 'gap': .10}, user=O)
    S('shelf', 'open shelf', (-3.72, 1.0), N2, 'store', 'lamps, tins and what was in the miners\' pockets', items=['lantern', 'crock', 'bottle', 'candle', 'hammer', 'ingot iron', 'bowl'], owner=O, goods='tools'); S('stack', 'stack of crates', (3.35, 2.58), 0., 'store', 'stolen, and not yet sold', items=['lantern', 'bottle'], owner=O); S('barrel', 'store barrel', (-.25, 2.44), 0., 'container', 'ale', owner=O, contents='food'); S('wood', 'short firewood', (-2.35, 2.62), 0., 'store', 'broken props, for the stove'); S('rug', 'small rug', (-2.55, -1.0), 0., 'dressing', 'off the same merchant'); S('jars', 'tall jar', (.45, 2.5), 0., 'store', 'lamp oil'); S('meal', 'tied sack', (3.55, -1.95), -N2, 'store', 'meal'); S('rope', 'rope coil', (3.6, .3), 0., 'store', 'for the shaft')
    d.reserve('rack', 'top', (1.2, 2.68, 0), 0, (1.5, .26, 1.858)); d.goods('rack-on', {'on': 'rack'}, ['lantern', 'crock', 'candle', 'bottle', 'horn', 'crock', 'bowl', 'lantern'], 'lamps and tins over the tools', O, 'tools', 'full'); d.shelf('s1', (-1.4, -2.84, 0), math.pi, ['crock', 'bowl', 'bottle', 'candle', 'crock', 'book:Pirate King of the Abecean'], wide=1.3, high=1.5, boards=1, owner=O)
    d.glow((-3.5, -.9, 1.8), (.80, .88, 1.), 3.6, watts=20.); [d.put(dress.litter, (x, y, 0), k*1.4, seed=k % 3, r=.9, n=120, section='fallen') for k, (x, y) in enumerate(((-.4, -1.6), (-1.0, 1.2), (2.6, -2.2)))]; d.free.append(dict(id='winch-w', at='zone:A', wall='w', why='a window, a bed under it and a rail of rope'))
    d.put(dress.net, (4.05, 1.7, 0), -N2, seed=1, wide=1.7, z=2.35, section='mending'); d.put(dress.pegrail, (4.05, -1.9, 0), -N2, seed=3, wide=1.2, z=1.75, hang=2, section='fixed'); d.put(dress.pegrail, (2.9, 2.86, 0), 0, seed=5, wide=1.5, z=2.38, hang=0, section='fixed')
    d.shelf('n1', (2.75, 2.86, 0), 0, ['lantern', 'crock', 'bottle', 'candle', 'bowl', 'horn', 'ingot iron', 'bottle', 'crock', 'candle'], wide=1.6, high=1.4, boards=2, owner=O); d.shelf('n2', (-1.3, 2.86, 0), 0, ['crock', 'bottle', 'candle', 'bowl', 'book', 'crock', 'lantern', 'bottle', 'horn', 'candle'], wide=1.1, high=1.5, boards=2, owner=O); d.shelf('w1', (-4.05, 1.0, 0), N2, ['candle', 'ale', 'coin'], wide=.7, high=2.0, owner=O)
    m = Mesh(); dress.cloth(m, (4.0, 2.2, 2.5), (4.0, 1.2, 2.5), 1.2, 'linen', 5, ragged=.14); d.own('WinchCloth', m, section='mending')
    d.put(dress.pegrail, (-4.05, 2.05, 0), N2, seed=5, wide=1.2, z=1.62, hang=5, section='fixed'); d.put(dress.pegrail, (-.15, 2.86, 0), 0, seed=6, wide=1.1, z=1.75, hang=6, section='fixed'); d.put(dress.net, (-3.0, -2.86, 0), math.pi, seed=1, wide=1.4, z=2.2, section='mending'); d.put(dress.litter, (-2.6, 1.7, 0), 0, seed=2, r=.7, n=90, section='mending'); [d.add(f'hung{k}', pc_, 'dressing', w_, put={'hung': s_, 'in': 'zone:A', 'along': a_, 'height': h_}) for k, (pc_, s_, a_, h_, w_) in enumerate((('drying elves ear', 'n', .20, 2.0, 'for his chest'),))]
    sets.lay(d, 'A', 'station', 1, .0, walls='s', hang=1.2, held=held, owner=O); sets.lay(d, 'B', 'station', 2, .0, walls='es', hang=1., held=held, owner=O); return d


def ease(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def shape(X_, Y_):
    """A wooded hill to the north; its south face is cut in three benches, and the ground falls away east to a hollow under the trestle."""
    n = .35*np.sin(X_*.31+1)*np.sin(Y_*.27)+.18*np.sin(X_*.8+Y_*.5); s = Y_+.06*X_+1.4*np.sin(X_*.13); z = .6+3.0*ease(s, 5.2, 5.9)+3.2*ease(s, 12.0, 12.8)+4.4*ease(s, 19.5, 21.5)+1.5*ease(s, 24, 40); east = ease(X_, 13, 26); z = z*(1-east)+east*(-3.2+.55*np.maximum(z-3., 0)); west = ease(-X_, 26, 40); return z*(1-west*.7)+n*(.35+.65*np.clip(np.abs(Y_-9)/20, 0, 1))-.5*np.exp(-((X_+4)**2+(Y_+14)**2)/160)


def outside():
    d = Space('mine-yard', 'The burnt works', 'works', 'outlaws', 'ore left in the carts, and the outlaws\' first shot from the terrace', outside=True); d.shape = shape; Z = lambda x, y: float(shape(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])
    ax, ay = -9., 5.6; cuts = drift.terraces(shape, (24, 12), 10.4, -2.6, .56, 5, 21000, at=(2, 12.8), rough=.62, dig=lambda Q: hollow.way(Q, [(ax, ay-3, .62), (ax, ay+6.4, .62)], 1.42, 2.7), tint=lambda P, N: np.clip((np.array([1.12, .92, .66])*np.clip(.62+.09*P[:, 2:3], .6, 1.25))*(1-.35*(N[:, 2:3] > .7)), 0, 1.3)); d.own('MineCut', cuts, section='hill')
    for x in np.arange(-19, 13.1, 2.2):                                    # to stand on, bench by bench
        for y in np.arange(1.5, 23.5, 1.1): h = Z(x, y); t = .22 if abs(x-ax) < 2.6 and ay-3.5 < y < ay+7 else 1.2; cuts.solid((x, y, h-t/2), (2.25, 1.15, t))      # thin over the adit: a roof a man walks under
    # the adit in the first bench, the headframe and winch house on the second
    d.put(drift.portal, (ax, ay-1.3, .62), 0, state='charred', seed=1, deep=1.7, section='works'); [d.put(drift.props, (ax, ay+q, .62), 0, state=st, seed=k, section='works') for k, (q, st) in enumerate(((1.7, 'charred'), (3.0, 'whole'), (4.3, 'charred')))]; [d.put(drift.lagging, (ax, ay+q, .62), 0, state='charred', seed=k, section='works') for k, q in enumerate((1.0, 2.35, 3.65))]; d.lamp('inside', (ax-1.02, ay+2.9, 2.5), N2); m = Mesh(); m.quad('iwearth', (ax-1.6, ay+5.4, .5), (ax+1.6, ay+5.4, .5), (ax+1.6, ay+5.4, 3.4), (ax-1.6, ay+5.4, 3.4), None, .05); m.quad('iwearth', (ax-1.5, ay-1.3, .625), (ax+1.5, ay-1.3, .625), (ax+1.5, ay+5.4, .625), (ax-1.5, ay+5.4, .625), None, (.5, .45, .4)); m.solid((ax, ay+2, .5), (3., 8., .25)); d.own('MineMouth', m, section='works'); d.door('mine-adit', (ax, ay+4.2, .64), 180, 'MineLevels', None)
    hx, hy, hz = -3.2, 9.6, 3.72; d.put(drift.hut, (hx, hy, hz), outside=True, section='works', **HUT); d.put(vault.leaf_wood, (hx+1.0-.60, hy-2.92, hz+.02), 0, w=1.2, h=2.03, head=.02, straps=2, name='DoorBoards', section='door', id='mine-yard/winch-door'); d.door('winch-door', (hx+1.0, hy-3.2, hz), 180, 'WinchHouse', 'ARGWrkDoorBoards')
    d.put(drift.headframe, (6.2, 10.4, 3.75), 0, state='charred', section='works', high=10.6, back=4.0); m = Mesh(); [craft.member(m, (6.2+x, 10.4+.6+y, 3.85), (6.2+u, 10.4+.6+v, 3.85), .26, .3, W, 'beam0', col=.3) for x, y, u, v in ((-1.2, -1, 1.2, -1), (-1.2, 1, 1.2, 1), (-1, -1.2, -1, 1.2), (1, -1.2, 1, 1.2))]; m.quad('iwearth', (5.3, 10.1, 3.86), (7.1, 10.1, 3.86), (7.1, 11.9, 3.86), (5.3, 11.9, 3.86), None, .02); m.solid((6.2, 11., 3.7), (2.6, 2.6, .5)); d.own('MineCollar', m, section='works')
    # the trestle: from the second bench east over the hollow, and no further
    ty = 8.4
    for i in range(7):
        x = 10.6+i*BAY; h = max(1.2, 3.62-Z(x-BAY/2, ty)); st = 'charred' if i in (1, 4, 5, 6) else 'whole'; d.put(drift.bent, (x-BAY/2, ty, 3.75), N2, high=round(h*2)/2, seed=i % 3, state=st, section='trestle') if i else None; d.put(drift.deck, (x, ty, 3.75), -N2, seed=i % 3, state=st, broken=i == 6, section='trestle')
    d.own('MineYard', land.yard(lambda x, y: shape(x, y)+.13, (-24, -17.5), (12.6, 4.9), 4, ruts=((-9.2, -17, -9, 3.6), (-8.6, -11, 4.5, .4), (-9.4, 1.6, -22, -5), (-8.4, -15, 9, -7)), col=(.46, .37, .28)), section='ground'); d.put(drift.cart, (10.4, ty, 4.2), math.pi, fill='rock', seed=0, section='gear'); d.put(drift.cart, (16.4, -4.2, Z(16.4, -4.2)-.05), .9, wreck=True, seed=2, section='gear'); [d.put(drift.rails, (x, ty, 3.72), N2, seed=k, section='rails') for k, x in enumerate((-.9+.0+3.2, 2.3+4.2))]
    d.put(drift.chute, (1.9, 4.3, .75), 0, long=3.4, fall_=2.7, section='works'); d.put(drift.cart, (3.4, 1.4, .80), 0, fill='rock', seed=1, section='gear'); [d.put(drift.rails, (ax+1.9+k*BAY+.2, 1.4, .70), N2, seed=k, section='rails') for k in range(3)]; d.put(drift.rails, (ax, 2.6, .60), 0, kind='turn', section='rails') if False else d.put(drift.rails, (ax, 2.6, .70), 0, seed=2, section='rails')
    # up to the bench: a stair of logs; ore heaps, burnt stakes, the token on its pole
    d.own('MineSteps', dress.gangway((-15.2, 3.4, .60), (-15.2, 9.0, 3.74), 1.5, seed=6, foot=.0), section='works'); [d.put(drift.fall, (x, y, Z(x, y)-.05), k, seed=20+k, half=(1.9, 1.5, 1.1), n=26, section='heaps') for k, (x, y) in enumerate(((5.2, 1.2), (8.6, -.6), (-14.6, -1.8), (-15.5, -10.5), (6.5, -11.5)))]; [d.put(cut.chips, (x, y, Z(x, y-.4)-.02), 0., seed=k % 3, long=3.6, deep=1.8, n=70, mat='iwrock', big=.42, section='heaps') for k, (x, y) in enumerate(((-13.4, 5.0), (-5.6, 4.9), (-1.4, 4.7), (5.4, 4.6), (9.4, 4.8), (-13.0, 12.0), (1.6, 12.0), (9.6, 12.0), (-17.5, 4.9)))]; [d.put(drift.fall, (x, y, Z(x, y)-.1), k*1.7, seed=26+k, half=(2.6, 1.5, 1.5), n=46, mats=('iwrock',), section='heaps') for k, (x, y) in enumerate(((-18.4, 2.6), (-4.2, 3.6), (11.0, 3.2)))]; [d.put(drift.fall, (x, y, Z(x, y)-.08), k*2.1, seed=60+k, half=h_, n=80, mats=('iwrock',), section='heaps') for k, (x, y, h_) in enumerate(((-11.9, -10.8, (2.6, 1.8, 1.3)), (-2.6, -8.0, (1.5, 1.1, .6)), (4.6, -2.6, (1.9, 1.3, .9))))]
    m = Mesh(); g = np.random.default_rng(3)
    for i in range(17): x = -20+i*1.55+g.uniform(-.3, .3); y = -8.4+1.2*math.sin(i*.5); (abs(x+8.5) > 2.4) and works.pole(m, (x, y, Z(x, y)-.4), (x+g.uniform(-.25, .25), y+g.uniform(-.25, .1), Z(x, y)+g.uniform(1.1, 2.1)), .10, W, col=.22, seed=i)
    works.pole(m, (-5.4, -8.8, Z(-5.4, -8.8)-.4), (-5.3, -8.8, 3.6), .08, W, col=1.25, seed=5); craft.member(m, (-5.75, -8.8, 3.3), (-4.9, -8.8, 3.45), .12, .05, W, 'board1', col=1.3); [craft.rope(m, craft.sag((-20+i*1.55, -8.4+1.2*math.sin(i*.5), Z(-20+i*1.55, -8.4)+.85), (-20+(i+1)*1.55, -8.4+1.2*math.sin((i+1)*.5), Z(-20+(i+1)*1.55, -8.4)+.85), .28, 7), .016, F) for i in (3, 4, 8, 9, 10, 13)]; d.own('MineStakes', m, section='works')
    d.lamp('adit', (ax+1.62, ay-1.15, 2.75), 0) if False else d.lamp('adit', (ax-2.6, ay-3.2, .62), 0, hang='post', high=2.6); d.lamp('door', (hx-.2, hy-2.96, hz+1.95), 0); d.lamp('yard', (4.2, -3.2, Z(4.2, -3.2)), 1., hang='post', high=2.6); d.fire('camp', 'hearth', (-1.6, -4.2, Z(-1.6, -4.2)+.08), 1.0)
    for i, (x, y, a, kd) in enumerate(((ax, -1.6, 0, 'straight'), (ax, -5.8, 0, 'straight'), (ax, -10.0, 0, 'straight'), (ax, -14.2, math.pi, 'broken'))): d.put(drift.rails, (x, y, max(Z(x, y+q)+.035*0 for q in (-2, 0, 2))+.09), a, kind=kd, seed=i % 3, section='rails')
    for i, (x, y) in enumerate(((-12.6, -6.4), (-5.8, -6.2), (-3.6, -11.2), (2.8, -8.8), (5.6, -5.0), (-15.8, -6.0), (-1.2, -13.6), (7.6, -9.4), (-12.0, -12.6), (.8, -1.4))): d.put(dress.muck, (x, y, Z(x, y)+.12), i*1.7, seed=i % 4, half=(1.9, 1.3), straw=40, stones=44, chip='iwrock', col=(.52, .43, .33), section='heaps'); d.put(dress.reeds, (x+1.7, y+.8, Z(x+1.7, y+.8)+.05), i*1.1, seed=i % 3, section='green', scale=.5+.05*(i % 5))
    m = Mesh(); g = np.random.default_rng(33)                                # timber for props, some stacked, some thrown down; wheels off carts
    for i in range(26): x, y = (-13.8+g.uniform(-.2, .2), -4.6+.24*(i % 7)) if i < 13 else (g.uniform(-12, 7), g.uniform(-12, -1)); z = Z(x, y)+.12+(.21*(i//7) if i < 13 else .05); a = g.normal(0, .05) if i < 13 else g.uniform(0, 3.1); L = g.uniform(1.8, 2.6) if i < 13 else g.uniform(.8, 2.2); works.pole(m, (x-L/2*math.cos(a), y-L/2*math.sin(a), z), (x+L/2*math.cos(a), y+L/2*math.sin(a), z+.02), .10 if i < 13 else .07, W, col=.5 if i < 13 else g.uniform(.2, .6), seed=i)
    for x, y, t in ((-6.8, -3.6, .3), (-3.8, -8.2, 1.2), (4.2, -7.2, 2.)): craft.turned(m, (x, y, Z(x, y)+.16), (.3*math.cos(t), .3*math.sin(t), 1), [(-.03, .05), (-.03, .30), (.03, .30), (.03, .24), (.0, .22), (.02, .08), (.05, .06), (.05, .01)], I, 'plate', 16, .8)
    d.own('MineLitter', m, section='heaps')
    fz = Z(-1.6, -4.2)+.02; d.zone('A', (-4.8, -6.6, fz), (1.6, -2.0, fz+3), 'the fire', 's'); sets.camp(d, 'A', (-1.6, -4.2, fz), 2, 'outlaws', held, shelter=(2.7, 1.7, -.4)); d.own('MineGallery', dress.gangway((hx-4.3, hy-3.65, hz+.02), (hx+4.4, hy-3.65, hz+.02), 1.3, seed=8, foot=.4), section='works'); d.put(drift.cart, (-4.9, -.6, .74), .9, wreck=True, seed=2, section='gear'); d.put(drift.winch, (-12.6, .8, .55), .5, state='charred', seed=2, w=1.3, section='gear')
    d.pool([(18, -22), (44, -22), (44, 26), (18, 26)], -2.75)
    S = d.shell(); [d.own(f'MineCreeper{i}', dress.creeper(S, p, o, w_, h, seed=i+9), section='green') for i, (p, o, w_, h) in enumerate((((hx-4.15, hy+.4, hz), (-1, 0, 0), 2.6, 2.4),))]
    for i, (p, o, w_, h) in enumerate((((-14, 5.4, 3.7), (0, -1, 0), 3.4, -2.6), ((-1.5, 12.2, 7.0), (0, -1, 0), 4., -2.8), ((10.5, 12.3, 6.9), (0, -1, 0), 3.4, -2.6), ((-11, 12.4, 6.9), (0, -1, 0), 3.8, -2.8), ((9.0, 5.5, 3.7), (0, -1, 0), 2.6, -2.2), ((-18.5, 5.4, 3.7), (0, -1, 0), 3.4, -2.8), ((-5.6, 5.4, 3.7), (0, -1, 0), 2.6, -2.4), ((-16, 12.4, 6.9), (0, -1, 0), 4.2, -3.0), ((5.0, 12.3, 6.9), (0, -1, 0), 3.6, -2.4), ((3.4, 5.4, 3.7), (0, -1, 0), 1.8, -2.0))): d.own(f'MineSpill{i}', dress.creeper(S, p, o, w_, h, seed=i+20), section='green')
    for i, (x, y) in enumerate(((-16, 5.9), (-6, 12.7), (3, 12.9), (12, 12.8), (-12.5, 5.8), (12.4, 5.9), (-17, 12.8), (8, 12.9))): d.put(dress.reeds, (x, y, Z(x, y+.8)), 0, seed=i % 3, section='green')
    land.green(d, shape, 190, 46, 9, views=SCENE['views'], wet=(-2.9, 15), min_r=15., tall=(.7, 2.2), kinds=('fern', 'leafy', 'shrub', 'fern', 'fern'), clear=((-22, -8, 12, 14, 0),))
    land.wood(d, shape, [(-20, 17), (-13.5, 21), (-6, 23.5), (1.5, 24), (9.5, 21.5), (15, 19), (-16, 28), (-2, 31), (6, 29), *land.ring_of_trees(64, 25, 74, 12, lambda x, y: (y > 17 or abs(x) > 24) and not (14 < x < 44 and -4 < y < 15), 4.4)], 9, (13, 19), .22, SCENE['views']); d.dim('the next light stands too near for a second one', 'inside', 'camp'); return d


def ground(X_, Y_):
    """The land under the cut, which is a piece of its own: held down where the benches stand over it."""
    z = shape(X_, Y_); k = np.clip((np.minimum(np.minimum(X_+21, 24.6-X_), np.minimum(Y_-2.2, 24.-Y_)))/1.2, 0, 1); return z-k*np.where(z > .9, 2.6, .35)


SCENE = dict(land=ground, id='burnt-gold-mine', title='The burnt gold mine', outside=outside, rooms=[levels, winch_house], hour='morning', review=True, start=(-6, -17, 5), radius=42,
             line='The tribes burned this Imperial gold mine two centuries ago and left it standing as a notice; outlaws sleep in its mouth, and nobody has gone through the broken wall at the bottom.',
             views=[('from the track', None, (-9, -18, 2.3), (3, 9, 4.9), 24), ('the trestle that stops', None, (34, -14, -.2), (18, 8.5, 2.8), 26), ('the adit', None, (-4.4, -4.6, 2.2), (-9.6, 6, 1.7), 24), ('into the first drift', 'MineLevels', (4.2, 13.2, 1.65), (4.1, 5, 1.0), 20), ('the burnt gallery', 'MineLevels', (5.6, 8.6, 1.65), (15, 8.3, 1.2), 20), ('through the broken seal', 'MineLevels', (X(-2)+.55, 2.85, -2.6), (X(-2)-.15, 9, -2.85), 18), ('in the walled-off cavern', 'MineLevels', (X(-2)-.9, 9.4, -2.55), (X(-2)+1.4, 18, -2.2), 17), ('the winch house', 'WinchHouse', (2.9, -2.5, 1.75), (-1.3, 1.9, 1.05), 16)],
             stands_for=['mine-m12-m107', 'vicrium', 'mine-m17-m106', 'mine-m17-m112', 'mine-5-m64', 'mine-m22-m103', 'mine-20-m70', 'jarecai', 'marzai'])
