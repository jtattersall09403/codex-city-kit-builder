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
.....
.....
DD...
.DDDD
"""


def lay(d, plan, z, skip=()):
    """A plan of drifts: each letter D becomes the piece its neighbours ask for. Gives {(column, row): kind}."""
    R = plan.strip('\n').split('\n')[::-1]; C = {(i, j): c for j, r in enumerate(R) for i, c in enumerate(r) if c != '.'}; out = {}
    for (i, j), c in C.items():
        if c == 'S': continue
        o = ''.join(s for s, (x, y) in drift.SIDES.items() if (i+x, j+y) in C and not (C[(i+x, j+y)] == 'S' and s != 's') or (i, j, s) in skip); o = ''.join(s for s in 'nesw' if s in o)
        kind, yaw = {'ns': ('straight', 0), 'ew': ('straight', N2), 'es': ('turn', 0), 'ne': ('turn', N2), 'nw': ('turn', 2*N2), 'sw': ('turn', -N2), 'nes': ('tee', 0), 'new': ('tee', N2), 'nsw': ('tee', 2*N2), 'esw': ('tee', -N2), 'nesw': ('cross', 0), 's': ('end', 0), 'e': ('end', N2), 'n': ('end', 2*N2), 'w': ('end', -N2)}[o]
        d.put(drift.drift, (X(i), X(j), z), yaw, kind=kind, seed=(i*3+j) % 2); out[(i, j)] = (kind, yaw)
    return out


def levels():
    d = Space('MineLevels', 'The levels', 'hall', 'outlaws', 'gold in the burnt gallery; the concession\'s payroll behind a broken wall; a way through to the cavern the Empire walled off')
    U = lay(d, UPPER, 0., skip={(1, 3, 'n')}); L = lay(d, LOWER, LOW, skip={(4, 0, 'n'), (0, 1, 'n'), (4, 0, 'e')})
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
    timber(1, 3, 0, 0, (w, w, k)); timber(2, 2, 0, N2, (c, c, c), .7); timber(3, 2, 0, N2, (c, f, c), .4); timber(1, 1, 0, 0, (w, k, w)); timber(4, 1, 0, 0, (c, w, c), .5, (1.2,)); timber(2, 0, LOW, N2, (w, w, k)); timber(3, 0, LOW, N2, (k, w, w)); timber(1, 2, 0, 0, (w, w), .5, (-1.7, 1.7)); timber(1, 0, 0, N2, (w,), 0, (1.6,)); timber(0, 0, 0, N2, (w,), 0, (-1.5,)); timber(1, 0, LOW, 0, (w,), .6, (1.6,)); timber(0, 1, LOW, N2, (w,), .6, (-1.6,)); timber(4, 0, LOW, N2, (w,), 0, (1.6,))
    # rails
    for i, j, yaw, kd, z in ((1, 3, 0, 'straight', 0), (1, 2, 0, 'straight', 0), (1, 1, 0, 'broken', 0), (2, 0, N2, 'straight', LOW), (3, 0, N2, 'straight', LOW)): d.put(drift.rails, (X(i), X(j), z), yaw, kind=kd, section='rails')
    d.put(drift.cart, (X(1), X(3)-.3, .12), N2, fill='gold', section='gear'); d.put(drift.cart, (X(3)+.6, X(0), LOW+.12), 0, seed=1, section='gear'); d.put(drift.cart, (X(2)+.7, X(2)-.65, .05), .5, wreck=True, seed=2, section='gear')
    # the way in
    d.put(drift.portal, (X(1), X(3)+BAY/2-.1, 0), math.pi, deep=.7, section='props'); m = Mesh(); q = BAY/2; m.quad('iwglass', *[(X(1)+x, X(3)+q+.5, z) for x, z in ((1.3, 0), (-1.3, 0), (-1.3, 2.4), (1.3, 2.4))][::-1], [(.4, .4), (.6, .4), (.6, .6), (.4, .6)], .8); d.own('MineDaylight', m)
    d.door('mine-adit', (X(1), X(3)+2.0, 0), 180, 'outside', None)
    # the winze: a shaft from the winch house down through both levels, seen in the room at the west
    cave = lambda P: hollow.any_of(hollow.ball(P, (-2.3, .2, 1.6), (3.6, 3.4, 3.0)), hollow.way(P, [(-.4, 0, 0), (4., 0, 0)], drift.WIDE, drift.HIGH), hollow.room(P, (-2.6, .3, 2.2), (1.9, 1.9, 9.), .2), hollow.way(P, [(-2.6, .3, LOW), (-2.6, .3+.01, LOW)], 1.25, 7.), soft=.3)
    # the lower west room is a station; the cavern lies behind the seal
    big = Mesh(); C0 = (X(0), X(1)+BAY/2+7.6, LOW)
    sp = lambda P: hollow.any_of(hollow.ball(P, (0, .5, 1.8), (8.2, 6.4, 5.6)), hollow.ball(P, (4.6, 3.4, .9), (5.0, 4.2, 4.2)), hollow.way(P, [(0, -4, 0), (0, -8.6, 0)], 1.30, 2.5), soft=.9)
    sp2 = lambda P: np.maximum(sp(P), -(P[..., 2]+.0-.35*np.clip((np.hypot(P[..., 0]+1.2, P[..., 1]-2.2)-2.6)/2.2, -3.2, 0)))
    hollow.skin(big, 'iwrock', sp2, (-9.6, -7.6, -2.2), (10.6, 9., 8.4), .5, .42, 2.4, 11, .25, 1.0, tris=6500, floors='iwearth', tint=drift.wet(.6, .5)); V = [r[0] for r in big.parts['iwearth']]
    for x in np.arange(-8, 9.1, 1.0):
        for y in np.arange(-7.6, 7.1, 1.0):
            if sp(np.array([[x, y, .8]]))[0] < 0: z = .35*np.clip((math.hypot(x+1.2, y-2.2)-2.6)/2.2, -3.2, 0); big.solid((x, y, z-.2), (1.02, 1.02, .4))
            elif sp(np.array([[x, y, .8]]))[0] < 1.4: big.solid((x, y, 1.6), (1.02, 1.02, 3.6))
    d.own('MineCavern', big, C0); d.put(vault.face, (X(0), X(1)+BAY/2-.05, LOW), 0, kind='bricked', seed=0); d.put(vault.bricked, (X(0), X(1)+BAY/2+.02, LOW), math.pi, broken=True, seed=2) if False else d.put(vault.bricked, (X(0), X(1)+BAY/2-.22, LOW), 0, broken=True, seed=2)
    d.put(vault.pier, (X(0)-1.75, X(1)+BAY/2-.1, LOW), seed=1); d.put(vault.pier, (X(0)+1.75, X(1)+BAY/2-.1, LOW), seed=2)
    # the overseers' strongroom, at the east of the lower level: one vaulted bay in brick
    ex, ey = X(5)+.0, X(0); d.put(vault.cap, (ex, ey, LOW), seed=1); d.put(vault.floor, (ex, ey, LOW), seed=0); [d.put(vault.pier, (ex+a*2.1, ey+b*2.1, LOW), seed=(a+b) % 3) for a in (-1, 1) for b in (-1, 1)]; [d.put(vault.rib, (ex+x*2.1, ey+y*2.1, LOW), a, seed=i % 3) for i, (x, y, a) in enumerate(((0, 1, 0), (-1, 0, N2), (0, -1, math.pi), (1, 0, -N2)))]
    d.put(vault.face, (ex, ey+2.1, LOW), 0, kind='niche', seed=0); d.put(vault.face, (ex+2.1, ey, LOW), -N2, kind='break', seed=1); d.put(vault.face, (ex, ey-2.1, LOW), math.pi, kind='wall', seed=1); d.put(vault.face, (ex-2.1, ey, LOW), N2, kind='portal', seed=0)
    # fallen rock, fungus, roots, ore
    for at, s, y in (((X(3)+1.2, X(2)+.8, 0), 0, .4), ((X(0)+.2, X(0)+.5, 0), 1, 1.), ((X(1)+1.0, X(1)-1.3, 0), 2, 2.), ((X(4)-.9, X(0)+.0-.9+.0, LOW), 1, 0.)): d.put(drift.fall, at, y, seed=s, half=((1.2, 1.0, 1.1) if s != 1 else (1.0, .8, .9)), n=22, section='fallen')
    for i, (x, y, z, a) in enumerate(((X(2)+1.4, X(2)+1.05, 0, 0), (X(3)-1.4, X(2)-1.05, 0, math.pi), (X(2), X(0)+1.05, LOW, 0), (X(3)+1.4, X(0)-1.05, LOW, math.pi), (X(2)-1.4, X(0)+1.05, LOW, 0), (X(1)+1.05, X(1)+1.4, 0, -N2), (X(4)+1.02, X(1)+1.2, 0, -N2), (X(4)-1.05, X(0)-.9, LOW, N2))): d.put(drift.fungus, (x, y, z+.2), a, seed=i % 3, section='marsh'); d.glow((x*.9+.1*X(2), y*.6+.4*(X(2) if z == 0 and i < 2 else X(0) if z < 0 else y), z+1.2), (.45, 1., .62), 3.2, kind='fungus', watts=9.)
    d.put(dress.roots, (X(1)+.3, X(2), 2.55), .4, seed=0, drop=1.6, n=6, spread=.9, section='marsh'); d.put(dress.roots, (C0[0]+3., C0[1]+2, LOW+5.6), 1., seed=1, drop=3.4, n=8, thick=.12, section='marsh')
    m = Mesh(); rg = np.random.default_rng(6)
    for (x, y, z, dx, dy) in ((X(4)+1.2, X(2)+.2, 1.1, 0, .6), (X(4)+.4, X(2)+1.25, 1.4, .6, 0), (X(0)-1.0, X(0)+.9, 1.2, .3, .5)):
        for i in range(12): p = np.array([x+dx*rg.normal()*.8, y+dy*rg.normal()*.8, z+rg.normal()*.35]); drift.stone(m, p, (.24, .20, .15), i, 'iwmetal', (2.6, 1.9, .7), .2)
    d.own('MineGoldFace', m, section='fixed')
    d.pool([(C0[0]-14, C0[1]-7), (C0[0]+14, C0[1]-7), (C0[0]+14, C0[1]+12), (C0[0]-14, C0[1]+12)], LOW-.42)
    # light
    lamps = (('adit', (X(1)-.98, X(3)+1.4, 1.95), N2), ('cross', (X(1)-1.0, X(2)-1.7, 1.95), N2), ('burnt', (X(2)+1.4, X(2)+1.0, 1.95), 0), ('camp', (X(0)+1.5, X(0)+1.0, 1.9), 0), ('low-1', (X(2)-1.4, X(0)+1.0, LOW+1.95), 0), ('low-2', (X(3)+1.4, X(0)-1.0, LOW+1.95), math.pi), ('seal', (X(0)+1.4, X(1)-1.02, LOW+1.9), math.pi), ('strong', (ex+.9, ey-1.9, LOW+1.95), math.pi), ('slope', (X(4)-1.0, X(1)+1.2, 1.9), N2))
    for id, at, yaw in lamps: d.lamp(id, at, yaw)
    d.fire('camp-fire', 'hearth', (X(0)-.35, X(0)-.2, .10), .9); d.glow((X(1), X(3)+1.2, 1.6), (.80, .88, 1.), 6., watts=60.); d.glow((C0[0], C0[1]+2., LOW+2.2), (.42, .86, .80), 9., kind='cave glow', watts=110.); d.glow((C0[0]+5, C0[1]+4, LOW+1.6), (.45, 1., .62), 6., kind='fungus', watts=40.)
    for i in range(7): a = i*.9; r = 5.0+.5*(i % 3); x, y = C0[0]+math.cos(a)*r*1.2+1., C0[1]+math.sin(a)*r*.85+1.; d.put(drift.fungus, (x, y, LOW+.1), a+N2+math.pi, seed=i % 3, n=9, high=2.4, section='marsh')
    # parts and furniture
    z = lambda l, i, j, zz, u, way, a=1.15, b=1.15: d.zone(l, (X(i)-a, X(j)-b, zz), (X(i)+a, X(j)+b, zz+2.4), u, way)
    z('A', 0, 0, 0, 'the outlaws\' hole', 'e', 1.6, 1.3); z('B', 1, 3, 0, 'the way in', 's', 1.1, 1.9); z('C', 3, 2, 0, 'the burnt gallery', 'w', 1.9, 1.1); z('D', 2, 0, LOW, 'the low drift', 'e', 1.9, 1.1); z('E', 0, 1, LOW, 'before the seal', 's', 1.3, 1.2); d.zone('F', (ex-1.7, ey-1.85, LOW), (ex+1.9, ey+1.85, LOW+3.2), 'the overseers\' strongroom', 'w'); d.zone('G', (C0[0]+2.2, C0[1]-2.6, LOW), (C0[0]+6.6, C0[1]+1.6, LOW+3), 'the shore of the cavern', 'w')
    H = dict(held=held, owner='outlaws'); L_ = lambda *a, **q: sets.lay(d, *a, **{**H, **q})
    L_('A', 'camp', 1, 1.2, walls='wn', user='an outlaw', hang=0); L_('B', 'station', 2, 1., walls='ew', owner='outlaws', hang=0); L_('C', 'station', 3, .9, walls='ns', hang=0); L_('D', 'station', 4, .9, walls='ns', hang=0); L_('E', 'station', 5, 1.1, walls='ew', hang=0); L_('F', 'vault-store', 6, 1.3, walls='ns', owner='the concession')
    d.reserve('pay', 'top', (ex+.2, ey+1.92, LOW), 0, (1.1, .34, .75)); d.add('payroll', 'strongbox', 'container', 'the payroll that was never paid', True, put={'on': 'pay', 'where': [.5, .5]}, owner='free', contents='treasure', lock=3); d.goods('pay-things', {'on': 'pay'}, ['ingot gold', 'coin', 'pen'], 'a bar of gold, some coin and the clerk\'s pen', 'free', 'for sale', 'few')
    d.goods('shore', {'against': 's', 'in': 'zone:G', 'along': .5}, ['root', 'mushroom', 'shell'], 'mushrooms, shells and roots at the water\'s edge', 'free', 'stores', 'some', wide=1.2)
    return d


HUT = dict(w=6.6, d=5.4, seed=1, door=.8, window=(-1.7,))


def winch_house():
    d = Space('WinchHouse', 'The winch house', 'home', 'outlaws', 'the chief\'s chest; the winch that lets a cage down the shaft'); d.put(drift.hut, (0, 0, 0), outside=False, shaft=(1.5, .9, .85), **HUT); d.put(drift.winch, (1.5, -.55, 0), 0, w=1.7, section='gear') if False else d.put(drift.winch, (1.5, .9-1.75, .0), 0, w=1.5, section='gear')
    m = Mesh(); craft.rope(m, [(1.5, .9-1.75, 1.2), (1.5, .9, 3.3)], .02, F); craft.rope(m, [(1.5, .95, 3.3), (1.5, .95, -3.)], .02, F); from lite import hoist; hoist.sheave(m, (1.5, .86, 3.36), (1, 0, 0), .16, .08, I, 'bar'); craft.member(m, (.2, .86, 3.62), (3.2, .86, 3.62), .18, .22, W, 'beam0', col=.7); d.own('WinchRope', m, section='gear')
    d.put(drift.stove, (-2.4, 2.66, 0), section='fixed'); d.put(dress.toolrack, (3.26, -1.5, 0), -N2, wide=1.4, section='fixed') if False else d.put(dress.toolrack, (-.4, 2.66, 0), 0, wide=1.5, section='fixed'); d.fire('stove', 'shut', (-2.4, 2.1, .4), None, light=False, why='nobody sees into it'); d.lamp('beam', (-1.0, 0, 2.6), 0, hang='rope'); d.lamp('shaft', (3.24, .2, 1.95), -N2)
    d.glow((-1.7, -2.3, 1.5), (.80, .88, 1.), 4., watts=22.); d.glow((3.0, 0., 1.5), (.80, .88, 1.), 3.6, watts=14.)
    d.put(vault.leaf_wood, (.8-.60, -2.70, .02), 0, w=1.2, h=2.03, head=.02, straps=2, name='DoorBoards', section='door', id='WinchHouse/winch-door'); d.door('winch-door', (.8, -2.6, 0), 0, 'outside', 'ARGWrkDoorBoards')
    d.zone('A', (-3.24, -2.64, 0), (.1, 2.64, 2.6), 'the chief\'s end', 'e'); d.zone('B', (.1, -2.64, 0), (3.24, -1.2, 2.6), 'by the door', 'w')
    d.add('bed', 'cot', 'bed', 'the chief\'s, where he can see the door', True, put={'against': 'w', 'in': 'zone:A', 'along': .3}, user='the chief'); d.add('chest', 'household chest', 'container', 'he wears its key', True, put={'against': 'w', 'in': 'zone:A', 'along': .85}, owner='the chief', contents='treasure', lock=3)
    d.add('table', 'small table', 'table', 'for shares and dice', put={'against': 's', 'in': 'zone:A', 'along': .75}, user='the chief'); d.add('chair', 'chair', 'seat', 'his', put={'at': 'table', 'side': 'front'}, user='the chief'); d.goods('table-things', {'on': 'table'}, ['coin', 'ale', 'iron dagger', 'bread', 'candle'], 'coin, ale, a dagger and bread', 'the chief', 'household', 'some'); H = dict(held=held, owner='the chief')
    sets.lay(d, 'A', 'station', 1, .5, walls='nsw', hang=1.2, **H); sets.lay(d, 'B', 'station', 2, 1., walls='es', hang=1., **H); return d


def ease(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def shape(X_, Y_):
    """A wooded hill to the north; its south face is cut in three benches, and the ground falls away east to a hollow under the trestle."""
    n = .35*np.sin(X_*.31+1)*np.sin(Y_*.27)+.18*np.sin(X_*.8+Y_*.5); s = Y_+.06*X_+1.4*np.sin(X_*.13); z = .6+3.0*ease(s, 5.2, 5.9)+3.2*ease(s, 12.0, 12.8)+4.4*ease(s, 19.5, 21.5)+1.5*ease(s, 24, 40); east = ease(X_, 13, 26); z = z*(1-east)+east*(-3.2+.55*np.maximum(z-3., 0)); west = ease(-X_, 26, 40); return z*(1-west*.7)+n*(.35+.65*np.clip(np.abs(Y_-9)/20, 0, 1))-.5*np.exp(-((X_+4)**2+(Y_+14)**2)/160)


def outside():
    d = Space('mine-yard', 'The burnt works', 'works', 'outlaws', 'ore left in the carts, and the outlaws\' first shot from the terrace', outside=True); d.shape = shape; Z = lambda x, y: float(shape(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])
    cuts = drift.terraces(shape, (17, 11.5), 9.6, -.6, .62, 5, 9000, at=(-3, 12.5), rough=.42, tint=lambda P, N: np.clip((np.array([1.12, .92, .66])*np.clip(.62+.09*P[:, 2:3], .6, 1.25))*(1-.35*(N[:, 2:3] > .7)), 0, 1.3)); d.own('MineCut', cuts, section='hill')
    for x in np.arange(-19, 13.1, 2.2):                                    # to stand on, bench by bench
        for y in np.arange(1.5, 23.5, 1.1): h = Z(x, y); cuts.solid((x, y, h-.6), (2.25, 1.15, 1.2))
    # the adit in the first bench, the headframe and winch house on the second
    ax, ay = -9., 5.6; d.put(drift.portal, (ax, ay-.9, .62), 0, state='charred', seed=1, deep=1.6, section='works'); m = Mesh(); m.quad('iwearth', (ax-1.45, ay+.4, .6), (ax+1.45, ay+.4, .6), (ax+1.45, ay+.4, 3.1), (ax-1.45, ay+.4, 3.1), None, .02); d.own('MineMouth', m, section='works'); d.door('mine-adit', (ax, ay+.2, .64), 180, 'MineLevels', None)
    hx, hy, hz = -3.2, 9.6, 3.72; d.put(drift.hut, (hx, hy, hz), outside=True, section='works', **HUT); d.put(vault.leaf_wood, (hx+.8-.60, hy-2.72, hz+.02), 0, w=1.2, h=2.03, head=.02, straps=2, name='DoorBoards', section='door', id='mine-yard/winch-door'); d.door('winch-door', (hx+.8, hy-3.0, hz), 180, 'WinchHouse', 'ARGWrkDoorBoards')
    d.put(drift.headframe, (6.2, 10.4, 3.75), 0, state='charred', section='works', high=8.2, back=4.0); m = Mesh(); [craft.member(m, (6.2+x, 10.4+.6+y, 3.85), (6.2+u, 10.4+.6+v, 3.85), .26, .3, W, 'beam0', col=.3) for x, y, u, v in ((-1.2, -1, 1.2, -1), (-1.2, 1, 1.2, 1), (-1, -1.2, -1, 1.2), (1, -1.2, 1, 1.2))]; m.quad('iwearth', (5.3, 10.1, 3.86), (7.1, 10.1, 3.86), (7.1, 11.9, 3.86), (5.3, 11.9, 3.86), None, .02); m.solid((6.2, 11., 3.7), (2.6, 2.6, .5)); d.own('MineCollar', m, section='works')
    # the trestle: from the second bench east over the hollow, and no further
    ty = 8.4
    for i in range(7):
        x = 10.6+i*BAY; h = max(1.2, 3.62-Z(x-BAY/2, ty)); st = 'charred' if i in (1, 4, 5, 6) else 'whole'; d.put(drift.bent, (x-BAY/2, ty, 3.75), N2, high=round(h*2)/2, seed=i % 3, state=st, section='trestle') if i else None; d.put(drift.deck, (x, ty, 3.75), -N2, seed=i % 3, state=st, broken=i == 6, section='trestle')
    d.put(drift.cart, (10.4, ty, 4.2), math.pi, fill='rock', seed=0, section='gear'); d.put(drift.cart, (30.5, ty-4.6, Z(30.5, ty-4.6)-.05), .9, wreck=True, seed=2, section='gear'); [d.put(drift.rails, (x, ty, 3.72), N2, seed=k, section='rails') for k, x in enumerate((-.9+.0+3.2, 2.3+4.2))]
    d.put(drift.chute, (1.9, 4.3, .75), 0, long=3.4, fall_=2.7, section='works'); d.put(drift.cart, (1.9, 1.4, .72), 0, fill='rock', seed=1, section='gear'); [d.put(drift.rails, (ax+1.9+k*BAY+.2, 1.4, .60), N2, seed=k, section='rails') for k in range(3)]; d.put(drift.rails, (ax, 2.6, .60), 0, kind='turn', section='rails') if False else d.put(drift.rails, (ax, 2.6, .60), 0, seed=2, section='rails')
    # up to the bench: a stair of logs; ore heaps, burnt stakes, the token on its pole
    d.own('MineSteps', dress.gangway((-15.2, 3.4, .60), (-15.2, 9.0, 3.74), 1.5, seed=6, foot=.0), section='works'); [d.put(drift.fall, (x, y, Z(x, y)-.05), k, seed=20+k, half=(1.9, 1.5, 1.1), n=26, section='heaps') for k, (x, y) in enumerate(((5.2, 1.2), (8.6, -.6), (-14.6, -1.8)))]
    m = Mesh(); g = np.random.default_rng(3)
    for i in range(17): x = -20+i*1.55+g.uniform(-.3, .3); y = -8.4+1.2*math.sin(i*.5); (abs(x+8.5) > 2.4) and works.pole(m, (x, y, Z(x, y)-.4), (x+g.uniform(-.25, .25), y+g.uniform(-.25, .1), Z(x, y)+g.uniform(1.1, 2.1)), .10, W, col=.22, seed=i)
    works.pole(m, (-5.4, -8.8, Z(-5.4, -8.8)-.4), (-5.3, -8.8, 3.6), .08, W, col=1.25, seed=5); craft.member(m, (-5.75, -8.8, 3.3), (-4.9, -8.8, 3.45), .12, .05, W, 'board1', col=1.3); d.own('MineStakes', m, section='works')
    d.lamp('adit', (ax+1.62, ay-1.15, 2.75), 0) if False else d.lamp('adit', (ax-2.6, ay-3.2, .62), 0, hang='post', high=2.6); d.lamp('door', (hx-.35, hy-2.76, hz+1.95), 0); d.lamp('yard', (4.2, -3.2, Z(4.2, -3.2)), 1., hang='post', high=2.6); d.fire('camp', 'hearth', (-1.6, -4.2, Z(-1.6, -4.2)+.08), 1.0)
    fz = Z(-1.6, -4.2)+.02; d.zone('A', (-4.8, -6.6, fz), (1.6, -2.0, fz+3), 'the fire', 's'); d.reserve('fire', 'fire', (-1.6, -4.2, fz), 0, (1.1, 1.1, .3)); A = d.add
    A('seat-1', 'short street bench', 'seat', 'out of the smoke', True, put={'at': 'fire', 'side': 'back', 'gap': .5}); A('seat-2', 'stool', 'seat', 'whoever is on watch', put={'at': 'fire', 'side': 'left', 'gap': .5}); A('wood', 'firewood', 'store', 'burnt props split for the fire', put={'at': 'fire', 'side': 'right', 'gap': .7}); A('crates', 'stack of crates', 'store', 'off a Soulrest cart', put={'at': 'wood', 'side': 'right', 'gap': .2}); A('cask', 'store barrel', 'container', 'water from the hollow', put={'at': 'crates', 'side': 'back', 'gap': .2}, owner='outlaws', contents='food', lock=0); d.goods('on-crates', {'on': 'crates'}, ['lantern', 'bread', 'bottle'], 'a lantern, bread and a bottle', 'outlaws', 'household', 'few'); [d.leave(f'open-{s}', 'zone:A', 'it is open ground', wall=s) for s in 'nesw']
    d.pool([(18, -22), (44, -22), (44, 26), (18, 26)], -2.75)
    S = d.shell(); [d.own(f'MineCreeper{i}', dress.creeper(S, p, o, w_, h, seed=i+9), section='green') for i, (p, o, w_, h) in enumerate((((hx-3.35, hy+.4, hz), (-1, 0, 0), 2.6, 2.4),))]
    land.green(d, shape, 110, 44, 9, wet=(-2.9, 14), min_r=15., tall=(.6, 1.8), kinds=('fern', 'leafy', 'shrub', 'fern'), clear=((-22, -8, 12, 14, 0),)); land.trees(d, ((-22, 20), (-13, 25), (-4, 27), (6, 25), (14, 22), (-29, 9), (24, 18), (34, 17), (38, 2), (28, -9), (17, -13), (-26, -6), (22, 2), (-17, -20), (8, -22), (31, 25)), shape, (8, 14)); return d


SCENE = dict(id='burnt-gold-mine', title='The burnt gold mine', outside=outside, rooms=[levels, winch_house], hour='morning', review=True, start=(-6, -17, 5), radius=42,
             line='The tribes burned this Imperial gold mine two centuries ago and left it standing as a notice; outlaws sleep in its mouth, and nobody has gone through the broken wall at the bottom.',
             views=[('from the track', None, (-9, -19, 2.4), (3, 9, 4.6), 26), ('the trestle that stops', None, (31, -15, -.6), (18, 8, 3.2), 26), ('the adit', None, (-3.6, -4.2, 2.3), (-9.4, 6, 1.8), 26), ('into the first drift', 'MineLevels', (4.3, 13.6, 1.65), (4.1, 4, 1.2), 20), ('the burnt gallery', 'MineLevels', (5.6, 8.6, 1.65), (15, 8.3, 1.2), 20), ('the low drift', 'MineLevels', (14.4, .3, -2.55), (4, -.1, -3.0), 20), ('through the broken seal', 'MineLevels', (.4, 5.2, -2.6), (.2, 12, -3.2), 20), ('the winch house', 'WinchHouse', (.7, -2.0, 1.65), (-.9, 2.0, 1.2), 18)],
             stands_for=['mine-m12-m107', 'vicrium', 'mine-m17-m106', 'mine-m17-m112', 'mine-5-m64', 'mine-m22-m103', 'mine-20-m70', 'jarecai', 'marzai'])
