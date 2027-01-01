"""The cage watch: an iron dome on a drum beside the road, where soldiers sleep behind bars; under its floor the ring where the beasts were set to fight."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import cover, craft, drape, grown, hearth, wares, works
import dress, drift, growth, home, land, sets, stone, tower, vault, watch                                      # noqa: F401
from looks import BAY, DYES, E, F, I, R as BARK, W, WV
P = tower.polar; UP = 2.9; Q = math.pi/2; SPIN = -Q; BED = [-.98+k*.62 for k in range(8)]
WA = math.radians(210)+.13; WU = np.array([-math.sin(WA), math.cos(WA), 0]); WC = P(WA, 3.40, 0)          # the well of the stair: its middle line, and the way it falls


def pit():
    d = Space('BeastPit', 'The pit under the cage', 'ring', 'the garrison', 'a purse for whoever goes down onto the sand and wins; bets on the beasts; an iron goad on the back wall of the burst pen')
    pens = ((Q, 1.9, 2.3), (.07, 1.9, 2.3), (math.pi-.07, 1.9, 2.3), (.82, 2.5, 3.15)); R_ = 7.0
    d.put(watch.ringpit, pens=pens, r=R_, lit=(math.radians(-42), math.radians(222))); d.put(watch.roofbeams, r=R_, posts=8, rp=5.05)
    for i, (a, w, h) in enumerate(pens):
        at = P(a, R_-.0, 0); d.put(watch.pen, at+P(a, .10, 0), a-Q, w=w, h=h, deep=3.3 if i < 3 else 4.0, seed=i, scorched=i == 3); d.put(watch.pengate, at, a-Q+math.pi, w=w, h=h, state=('shut', 'shut', 'shut', 'burst')[i], seed=i, section='iron')
    for k, (a, b) in enumerate(((math.radians(-68), math.radians(-16)), (math.radians(196), math.radians(248)), (math.radians(110), math.radians(158)))): d.put(watch.bench, (0, 0, 0), a0=round(a, 3), a1=round(b, 3), r=5.42, seed=k, section='fixed')
    # the way in, at the south
    at = P(-Q, R_, 0); m = Mesh(); q = stone.wall(3.0, 3.0, .5, [stone.hole(1.5, 'door', glass=False)], 'stone', foot=-.3, proud=0, inner=False, clip=False); m.add(q, (1.5, -2.0, 0), math.pi); [m.quad('iwstone', *V, None, .7) for V in ([(-.78, 0, 0), (-.78, -2., 0), (-.78, -2., 2.6), (-.78, 0, 2.6)], [(.78, -2., 0), (.78, 0, 0), (.78, 0, 2.6), (.78, -2., 2.6)])]; m.quad('iwflag', (-.78, -2.3, 0), (.78, -2.3, 0), (.78, .1, 0), (-.78, .1, 0), None, .8); m.quad('iwwood', (-.78, .1, 2.5), (.78, .1, 2.5), (.78, -2., 2.5), (-.78, -2., 2.5), None, .5); m.solid((0, -1.1, -.15), (1.6, 2.6, .3)); [m.solid((x, -1., 1.3), (.3, 2.2, 2.8)) for x in (-.94, .94)]; d.own('PitWay', m, at)
    d.put(vault.leaf_wood, at+[-.56, -2.16, .02], 0, w=1.12, h=2.10, head=.2, name='DoorPit', section='door', id='BeastPit/pit'); d.door('pit', at+[0, -2.0, 0], 0, 'outside', 'ARGIaDoorPit')
    d.put(watch.ringpost, (0, 0, -.10), .6, section='fixed'); m = Mesh(); g = np.random.default_rng(8)
    for i in range(30): a, r = g.uniform(0, 6.3), 4.6*math.sqrt(g.uniform(.05, 1)); dress.straws(m, lambda a=a, r=r: (P(a, r, -.075)+[g.normal(0, .18), g.normal(0, .18), 0], (1, 0, 0)), 10, g, long=(.10, .30), flat=.06, col=(.78, .66, .46))
    for a, r, n_ in ((2.1, 3.9, 4), (.3, 4.1, 3), (4.4, 3.6, 5), (5.5, 2.6, 3)):          # gnawed bones, trodden in
        for i in range(n_): p = P(a+g.normal(0, .10), r+g.normal(0, .25), -.05); v = g.uniform(0, 3); L = g.uniform(.10, .22); e = np.array([math.cos(v), math.sin(v), .05])*L; dress.limb(m, [p-e, p, p+e], [.030, .016, .028], 6, np.array([1.5, 1.42, 1.2]))
    for a, r, w_ in ((.9, 3.0, .7), (3.5, 2.2, .55), (5.0, 3.7, .6)):                    # dark where it was wet
        A_ = np.linspace(0, math.tau, 15); q = P(a, r, -.055); rag = [w_*g.uniform(.55, 1.1) for _ in A_[:-1]]; [m.tris('iwsand', [[q, q+P(A_[i], rag[i], -.004), q+P(A_[(i+1) % 14], rag[(i+1) % 14], -.004)]], [[tuple(v_[:2]/2.1) for v_ in (q, q+P(A_[i], rag[i], 0), q+P(A_[(i+1) % 14], rag[(i+1) % 14], 0))]], np.array([[[.34, .22, .16], [.80, .68, .55], [.80, .68, .55]]])) for i in range(14)]
    d.own('PitFloorLitter', m, section='mending')
    gaps = [(a, w/2+.16) for a, w, h in pens]+[(-Q, 1.0)]; d.put(watch.parapet, r=5.02, gaps=tuple((round(a, 4), round(w, 3)) for a, w in gaps))
    for i, (a, r_, dr) in enumerate(((math.radians(56), 2.9, .55), (math.radians(128), 3.1, .30), (math.radians(-30), 3.2, .42))): d.put(home.hungcage, P(a, r_, 3.72), a, drop=dr, h=(1.15, 1.3, 1.05)[i], seed=i, section='iron'); d.own(f'CageHook{i}', (lambda m: (stone.rod(m, (0, 0, -.04), (0, 0, .30), .018), m)[1])(Mesh()), P(a, r_, 3.72), 0, section='iron')
    # what hangs and lies about
    for i, a in enumerate((math.radians(-112), math.radians(-67.5), math.radians(157.5), math.radians(22.5))): d.lamp(f'post{i}', P(a if i else math.radians(-112.5), 4.79, 2.35), a-Q if i else math.radians(-112.5)-Q)
    d.put(home.colours, P(math.radians(134), R_-.10, 2.62), math.radians(134)-Q, seed=7, r=.42, long=2.0, section='fixed')
    m = Mesh(); g = np.random.default_rng(3)
    for a0, a1, k in ((-1.13, -.44, 0), (2.01, 2.69, 1)): home.washing(m, P(a0, 5.05, 3.22), P(a1, 5.05, 3.2), 5, 30+k, sag=.2, long=(.35, .6), wide=(.3, .5))
    d.own('PitLines', m, section='mending')
    for i, (a, r) in enumerate(((-1.25, 5.9), (2.9, 6.3), (1.2, 6.2), (-.1, 5.9), (3.5, 6.0))): d.put(dress.litter, P(a, r, .0), a, seed=i % 3, r=.9, n=120, section='mending')
    for i, a in enumerate((math.radians(67), math.radians(112), math.radians(-157))): d.put(growth.roots, P(a, R_-.06, 0), a-Q, seed=i, wide=1.7, high=3.75, round_=R_, section='marsh')
    for i, a in enumerate((math.radians(-24), math.radians(-60), math.radians(204), math.radians(240), math.radians(148))): d.put(home.banner, P(a, R_-.03, 3.55), a-Q, w=.8, drop=1.5, seed=i, **(dict(col=(.14, .22, .24)) if i % 2 else {}), section='mending')
    for i, a in enumerate((math.radians(-42), math.radians(222))): d.reserve(f'niche{i}', 'top', P(a, R_+.12, 1.985), a-Q, (.6, .24, .02)); d.goods(f'niche{i}-on', {'on': f'niche{i}'}, [['candle', 'bottle', 'candle#1'], ['candle', 'skull', 'candle#1']][i], ('two candles and a bottle', 'two candles and a skull')[i], 'the garrison', 'household', 'some'); d.glow(P(a, R_-.15, 2.35), (1., .66, .34), 3.2, kind='lamp glow', watts=22.)
    for i, a in enumerate((math.radians(25), math.radians(160))): d.put(dress.shackles, P(a, R_-.14, 0), a-Q, seed=i, section='fixed')
    d.glow((0, 0, 3.6), (.78, .88, .92), 9., watts=330.); d.glow((0, 0, 1.5), (.72, .84, .86), 7., watts=90.); [d.glow(P(a_, 8.5, 1.5), (.95, .74, .50), 3.6, kind='lamp glow', watts=11.) for a_, *_ in pens[:3]]; [d.glow(P(a, 5.3, 2.2), (1., .74, .44), 5., kind='lamp glow', watts=34.) for a in (-.75, 2.35, 3.9)]; d.glow(P(.82, 8.6, 1.6), (.9, .5, .3), 3.5, kind='ember glow', watts=6.); d.ambient = (.080, .074, .064)
    d.bounds = ((-R_, -R_, -.1), (R_, R_, 4.05))
    d.zone('S', (-4.0, -6.9, 0), (4.0, -5.1, 3.5), 'where the bets are taken', 's'); d.zone('M', (-3.3, -3.3, -.1), (3.3, 3.3, 3.8), 'the sand', 's'); d.zone('D', (-.7, -8.9, 0), (.7, -6.95, 2.4), 'the way in', 's')
    st = lambda id, pc, deg, r, *a, turn=None, **k: d.stand(id, pc, P(math.radians(deg), r, 0), math.radians(deg)-Q if turn is None else turn, *a, **k)
    st('bets', 'small table', -103.5, 6.15, 'table', 'the runner\'s table: bets, dye samples, a cup', items=['coin', 'coin#1', 'ink', 'book:The Pig Children', 'beaker', 'dye', 'dye#2', 'candle'], user='the dye runner', turn=.25); st('bets-seat', 'stool', -104, 5.3, 'seat', 'the runner\'s own', user='the dye runner', turn=.4)
    st('beer', 'stack of small casks', -76, 6.5, 'store', 'beer, at twice the price'); st('water', 'store barrel', 192, 6.45, 'container', 'water for the sand and the wounded', owner='the garrison', contents='food'); st('feed', 'store barrel', 163, 6.5, 'container', 'meat for the pens', owner='the garrison', contents='food'); st('sand', 'tied sack', -11, 6.4, 'store', 'clean sand'); st('crates', 'stack of crates', 65, 6.5, 'store', 'collars and chain'); st('arms', 'weapon rack', 27, 6.5, 'store', 'lent to those who go down', items=['iron dagger', 'axe', 'blade'])
    d.reserve('purse', 'top', P(math.radians(-82), 6.5, 0), 0, (.6, .5, .02)); d.goods('purse-on', {'on': 'purse'}, ['bucket', 'meat', 'broom'], 'a bucket of meat and a broom', 'the garrison', 'stores', 'some')
    for i, (deg, its, why) in enumerate(((-42, ['bottle', 'beaker#2', 'bread', 'cloak'], 'a bottle, a crust and somebody\'s cloak'), (222, ['beaker', 'apple', 'boot', 'coin'], 'a beaker, an apple and a boot'), (134, ['bottle#2', 'bowl', 'candle', 'bun'], 'left from last night'))): d.reserve(f'seat{i}', 'top', P(math.radians(deg), 6.3, 0), math.radians(deg)-Q, (1.3, .40, .88)); d.goods(f'seat{i}-on', {'on': f'seat{i}'}, its, why, 'those who came to bet', 'household', 'some')
    d.leave('sand-free', 'zone:M', 'the ring is kept clear: this is where they fight')
    for s in 'nesw': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'the round wall behind has its pegs, lamps and benches', wall=s) for z in 'SMD']
    return d


def shape(X, Y):
    r = np.hypot(X, Y); z = .12*np.sin(X*.31+1)*np.sin(Y*.27)+.10*np.sin(X*.11)*np.cos(Y*.13+2); t = Y+12.5+1.6*np.sin(X*.07); z = np.where(r < 8, z*np.clip((r-6)/2, 0, 1), z); z = z-.10*np.exp(-(t/2.2)**2)-.55*np.exp(-((t+4.6)/1.1)**2); z = z+1.9*np.clip((Y-15)/16, 0, 1)**1.3+1.0*np.clip((np.abs(X)-22)/20, 0, 1); z = z-1.5*np.exp(-(((X-22)/6.)**2+((Y-5)/5.)**2)); f = np.clip(1.6-np.hypot(np.maximum(np.abs(X-9.9)-4.2, 0), np.maximum(np.abs(Y+6.6)-2.9, 0))/1.5, 0, 1); return z*(1-f)          # level ground round the well


def outside():
    d = Space('cage-yard', 'The cage by the road', 'works', 'the garrison', 'a bunk behind bars for the night, soup and dried fish, and a bet on the beasts below', outside=True); d.shape = shape; h = lambda x, y: float(shape(np.array([[x]]), np.array([[y]]))[0, 0]); road = lambda x: -12.5-1.6*math.sin(x*.07)
    d.put(watch.drumfoot, (0, 0, 0), high=UP, r=6.1); d.put(watch.deckring, (0, 0, UP), r1=5.0, well=(WA, .50, 2.72, 4.15)); d.put(watch.cage, (0, 0, UP), r=5.45, top=9.0, section='iron')
    m = Mesh(); A = np.linspace(0, math.tau, 25); m.poly('iwsand', [P(a, 1.9, .9) for a in A[:-1]], None, .42); tower.ringwall(m, 1.75, .9, UP-.3, 'iwstone', True, n=24, col=.30); d.own('CageUnder', m)          # what one sees through the grate: the sand far down
    half = .62/5.45; a = SPIN-half; d.put(watch.cagegate, P(a, 5.45, UP+.03), SPIN+Q+1.9, name='CageLeaf', section='swing')
    w = 2.3; d.put(stone.steps, (w/2*-1, -6.02-15*.30, 0), Q, high=UP, wide=w, run=.30, both=True)
    for s in (-1, 1): d.put(stone.rail, (0, 0, 0), pts=((s*(w/2-.1), -10.07, .35), (s*(w/2-.1), -6.35, UP)), name=f'StepRail{"LR"[s > 0]}', section='iron')
    # what is left of the drum's battlements, outside the bars, and a flagged landing before the steps
    m = Mesh(); g = np.random.default_rng(17); nm = 22
    for i in range(nm):
        a = math.tau*(i+.5)/nm
        if abs((a+Q+math.pi) % math.tau-math.pi) < .27 or i in (6, 13): continue
        hh = .62 if g.random() > .22 else .30; r_ = 6.10; w_ = math.tau*r_/nm*.58; [vault.block(m, P(a+(q-.5)*w_*.5/r_*1.0, r_, UP+.0), (w_*.5-.006, .34, hh*.55), yaw=a+Q, arris=.035, jag=.01, seed=i*2+k, skip='b', col=g.uniform(.66, .98)*stone.WARM) for k, q in enumerate((0, 1))]
        if hh > .5: vault.block(m, P(a, r_, UP+hh*.55), (w_*.96, .33, hh*.42), yaw=a+Q, arris=.035, jag=.012, seed=i+50, skip='', col=g.uniform(.66, .98)*stone.WARM); vault.block(m, P(a, r_, UP+hh*.97), (w_+.08, .44, .09), yaw=a+Q, arris=.03, jag=.008, seed=i+90, skip='', col=g.uniform(.74, 1.)*stone.WARM)
        m.solid(P(a, r_, UP+hh/2), (w_, .34, hh), a+Q)
    d.own('CageMerlons', stone.weathered(m))
    m = Mesh(); stone.flagged(m, [(-2.3, -12.0), (2.3, -12.0), (2.3, -10.05), (-2.3, -10.05)], .15, None, .92, metres=4.2); m.solid((0, -11.05, -.05), (4.6, 2.0, .25)); [vault.block(m, (s*2.44, -11.95+(j+.5)*.56, -.12), (.30, .55, .34+.03*(j % 2)), arris=.05, jag=.015, seed=j+5*(s > 0), skip='b', col=.85*stone.WARM) for s in (-1, 1) for j in range(3)]; [craft.turned(m, (s*1.60, -9.95, .98), (0, 0, 1), [(0, .12), (.03, .13), (.06, .085), (.10, .10), (.17, .165), (.26, .185), (.35, .165), (.42, .10), (.45, .01)], craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, 4.2, 'stone'), 'beam0', 14, .95) for s in (-1, 1)]; [vault.block(m, (s*1.60, -9.95, -.1), (.50, .50, .96), arris=.05, jag=.012, seed=3+s, skip='b', col=.9*stone.WARM) or vault.block(m, (s*1.60, -9.95, .86), (.64, .64, .13), arris=.04, seed=5+s, skip='', col=.95*stone.WARM) for s in (-1, 1)]; [m.solid((s*1.60, -9.95, .6), (.50, .50, 1.5)) for s in (-1, 1)]; d.own('CageLanding', stone.weathered(m))
    # the well of the stair: four walls of stone, a flight, an oak door at its foot
    m = Mesh(); L = 3.3; c0 = WC-WU*L/2; out = WC/np.linalg.norm(WC); ya = math.atan2(WU[1], WU[0]); q = Mesh(); q.add(stone.steps(2.4, 1.26, .262, seed=3), (0, 0, 0), 0)
    n = 12
    for i in range(n): x = .05+i*.245; z = UP-(i+1)*.2; vault.block(m, (x+.13, 0, z-.22), (.28, 1.22, .22), arris=.03, jag=.008, seed=i, skip='', col=.9); m.solid((x+.13, 0, z-.3), (.26, 1.22, .6))
    for y, f in ((-.66, 1), (.66, -1)): tower.facing(m, 'iwstone', [(-.05, y, -.1), (L+.1, y, -.1), (L+.1, y, UP-.06), (-.05, y, UP-.06)], (0, f, 0), None, .8); m.solid((L/2, y*1.1, 1.3), (L, .12, 2.7))
    z0 = UP-2.4; m.add(stone.wall(1.32, UP-z0-.06, .3, [stone.hole(.66, 'door', 0., 1.02, 2.06, glass=False, dark=True)], 'stone', foot=-.2, proud=0, inner=False, dress=False), (L+.02, .66, z0), -Q); tower.facing(m, 'iwflag', [(n*.245, -.66, z0), (L+.1, -.66, z0), (L+.1, .66, z0), (n*.245, .66, z0)], (0, 0, 1)); m.solid((L-.1, 0, z0-.2), (.7, 1.3, .4))
    tower.facing(m, 'iwstone', [(-.05, -.66, UP-.5), (-.05, .66, UP-.5), (-.05, .66, UP-.05), (-.05, -.66, UP-.05)], (1, 0, 0), None, .8); d.own('CageWell', m, c0, ya)
    e = c0+WU*(L+.10)+[0, 0, z0]; d.put(vault.leaf_wood, e+out*.0+np.array([math.cos(ya-Q), math.sin(ya-Q), 0])*.50+[0, 0, .02], ya+Q, w=1.0, h=2.02, head=.2, name='DoorCageWell', section='door', id='cage-yard/pit'); d.door('pit', e-WU*.12, math.degrees(math.atan2(-WU[0], -WU[1])), 'BeastPit', 'ARGIaDoorCageWell')
    R = lambda s, t: tuple(float(v) for v in np.round(c0+WU*s+out*t+[0, 0, UP], 3)); d.put(stone.rail, (0, 0, 0), pts=(R(.3, -.72), R(L, -.72), R(L, .72), R(.3, .72)), name='WellRail', section='iron')
    # seven bunks by the bars, heads out; the hearth on its slab, with the kettle
    beds = [math.radians(v) for v in (-48, -20, 8, 36, 64, 92, 120)]
    for i, a in enumerate(beds): d.put(home.cot, P(a, 3.95, UP), a-Q, seed=i % 4, section='fixed'); d.reserve(f'bunk{i}', 'bed', P(a, 3.95, UP), a-Q, (.94, 2.04, .55))
    m = Mesh(); vault.block(m, (0, 0, 0), (1.9, 1.5, .10), arris=.03, skip='b', jag=.02); [vault.block(m, (x_, y_, .0), (a_, b_, .19), arris=.035, jag=.010, seed=int(x_*7+y_*11)+30, skip='b', col=np.array(stone.TONES[(int(x_*9)+int(y_*5)) % 5][0])) for x_, y_, a_, b_ in (*((-.76+.38*i, s*.72, .37, .20) for i in range(5) for s in (-1, 1)), *((s*.95, -.45+.45*j, .20, .44) for j in range(3) for s in (-1, 1)))]; f = hearth.ring(m, (0, 0, .10), .58, E, W, 'iwdress', id='cage-hearth', seed=4); hearth.crane(m, (-.78, .1, .1), I, high=1.25, reach=.76); home.pot(m, (-.02, .1, .72)); m.solid((0, 0, .2), (1.3, 1.3, .4)); ha = math.radians(168); at = P(ha, 3.5, UP); d.own('CageHearth', m, at, .3); d.fires.append(dict(f, at=[float(at[0]), float(at[1]), float(UP+.16)]))
    d.fires += [dict(id='great-lamp', kind='lantern', at=[0., 0., UP+6.25], width=.3, light=True, fixture='built in', high_up=True)]; m, b = wares.lantern('cage', 'rope', I, __import__('looks').GLASS, F, s=1.7, drop=.3); d.own('CageLamp', m, (0, 0, UP+6.9), section='lamp')
    # a jib on the drum's rim, for what goes down through the grate and what comes up from the road
    aj = math.radians(-118); m = Mesh(); d_ = P(aj, 1, 0); o_ = P(aj, 6.47, UP); [craft.member(m, o_-d_*.50+s_*.15*np.array([-d_[1], d_[0], 0])-[0, 0, z_], o_+d_*.13+s_*.15*np.array([-d_[1], d_[0], 0])-[0, 0, z_], .03, .09, I, 'strap', arris=.004) for z_ in (.55, 1.15) for s_ in (-1, 1)]; [craft.member(m, o_+d_*.125-s_*.16*np.array([-d_[1], d_[0], 0])-[0, 0, z_], o_+d_*.125+s_*.16*np.array([-d_[1], d_[0], 0])-[0, 0, z_], .03, .09, I, 'strap', arris=.004) for z_ in (.55, 1.15) for s_ in (1,)]; [vault.block(m, o_-d_*(.19-.13*j)-[0, 0, 1.58-.0*j+.26*(1-j)], (.44+.08*j, .46+.26*j, .25), yaw=aj+Q, arris=.045, seed=j+5, skip='') for j in (0, 1)]; craft.member(m, o_-[0, 0, 1.34], o_+[0, 0, 2.55], .22, .22, W, 'beam0', seed=3, col=.66); craft.member(m, o_+[0, 0, 2.42]-d_*.45, o_+[0, 0, 2.62]+d_*1.95, .18, .20, W, 'beam1', seed=4, col=.66); craft.member(m, o_+[0, 0, 1.35]+d_*.08, o_+[0, 0, 2.50]+d_*1.15, .13, .14, W, 'beam0', seed=5, col=.62); [craft.hoop(m, o_+[0, 0, z_], (0, 0, 1), .22, .22, .07, I, 'strap') for z_ in (.35, 1.30)]; q_ = Mesh(); home.wheel(q_, (0, 0, 0), .19); m.add(q_, o_+[0, 0, 2.40]+d_*1.78, aj+math.pi); craft.turned(m, o_+[0, 0, .95]-d_*.28+np.array([-d_[1], d_[0], 0])*-.30, (-d_[1], d_[0], 0), [(0, .12), (.03, .13), (.05, .075), (.55, .075), (.57, .13), (.60, .12)], W, 'beam1', 12, .7); craft.rope(m, [o_+[0, 0, 1.03]-d_*.28, o_+[0, 0, 2.60]+d_*1.70, o_+[0, 0, 2.52]+d_*1.94, o_+[0, 0, 2.20]+d_*1.97], .016, F); m.solid(o_+[0, 0, 1.25], (.26, .26, 2.6), aj); d.own('CageJib', m, section='timber'); d.put(home.hungcage, o_+[0, 0, 2.22]+d_*1.97, aj, drop=.30, h=1.0, r=.36, seed=9, section='iron')
    # the scaffold beside it, its pen and its tent
    d.put(watch.scaffold, (-10.2, 2.4, h(-10.2, 2.4)), .35, high=4.9, section='timber')
    d.own('CageWalk', dress.gangway((-8.9, 1.9, 4.9), P(math.radians(165), 6.0, 4.9), .9, seed=5, rail=True, foot=3.9), section='timber') if False else None
    # the road with its chain, the milestone, the well
    X = np.arange(-34, 35, 3.4); [d.own(f'CageRoad{i_}', stone.paving(line=tuple((float(x), float(road(x))) for x in X_), wide=3.0, height=h, lost=.05, bed=True), section='ground') for i_, X_ in enumerate((X[X < -10.1], X[X > 9.9]))]
    m = Mesh(); xs = np.linspace(-10.4, 10.0, 25); stone.flagged(m, [(x, road(x)-1.52) for x in xs]+[(x, road(x)+1.52) for x in xs[::-1]], .13, None, .95, height=h, metres=7.0); g = np.random.default_rng(23)          # before the watch the old flags still lie as they were fitted
    for f_ in (-1, 1):
        x = -10.3
        while x < 9.8: w_ = g.uniform(.55, 1.05); xm = x+w_/2; y_ = road(xm)+f_*1.72; (f_ < 0 or abs(xm) > 2.1) and g.random() > .08 and vault.block(m, (xm, y_, h(xm, y_)-.16), (w_-.012, .46, .345+g.uniform(-.02, .03)), yaw=math.atan2(road(xm+.3)-road(xm-.3), .6)+g.uniform(-.03, .03), arris=.055, jag=.014, seed=int(g.integers(999)), skip='b', col=np.array(stone.TONES[int(g.integers(5))][0])*g.uniform(.75, 1.02)); x += w_
    d.own('CageFlags', stone.weathered(m), section='ground')
    d.put(watch.roadchain, (4.6, road(4.6), h(4.6, road(4.6))), Q-.09, wide=4.6, section='ground'); d.put(stone.milestone, (-5.2, -10.1, h(-5.2, -10.1)), .2, section='ground'); m = tower.wellhead(1); d.own('CageWellhead', stone.weathered(m), (10.6, -6.2, h(10.6, -6.2)), .4)
    m = Mesh(); [m.add(vault.block(Mesh(), (0, 0, 0), (1.1, .8, .55), arris=.06, jag=.03, seed=i), p, y) for i, (p, y) in enumerate((((0, 0, -.1), .2), ((1.0, .5, -.1), .9), ((.3, .1, .44), .5)))]; None
    for i, (x, y) in enumerate(((-7.2, -6.6), (7.0, -7.4))): d.lamp(f'yard{i}', (x, y, h(x, y)-.05), .5-i*1.3, hang='post', high=2.7)
    for i, a in enumerate((math.radians(-62), math.radians(66), math.radians(164))):          # roots come over the rim and down the drum
        R0 = 6.17; m = Mesh(); F_ = lambda s, h_, a=a: (P(a+s/R0, R0+.02, h_), P(a+s/R0, 1, 0)); grown.overgrow(m, F_, (-.9, .9), (.05, UP-.25), BARK, seed=i+3, r=.10, every=.6, moss=.5); d.own(f'CageRoots{i}', m, section='green')
    for i, (a, r_, hh) in enumerate(((math.radians(-50), 7.0, (1.1, .8, .5)), (math.radians(140), 6.9, (1.0, .7, .45)))): q = P(a, r_, 0); d.put(drift.fall, (q[0], q[1], h(q[0], q[1])-.06), a, seed=i+40, half=hh, n=34, mats=('iwstone', 'iwdress', 'iwbrick'), section='fallen')
    S = d.shell(); [d.own(f'CageClimber{i}', growth.creeper(S, P(a, 6.3, .1), P(a, 1, 0), w_, 2.9, seed=i+2), section='green') for i, (a, w_) in enumerate(((math.radians(38), 2.6), (math.radians(100), 2.2), (math.radians(200), 2.8), (math.radians(-35), 2.0)))]
    d.own('CageWash', (lambda m: (home.washing(m, P(math.radians(64), 5.3, UP+2.15), P(math.radians(120), 5.3, UP+2.1), 6, 4, sag=.25), m)[1])(Mesh()), section='mending')
    # furniture
    d.zone('A', (-4.3, -4.9, UP), (4.3, 4.3, UP+3.0), 'the sleeping floor behind the bars', 's', slab=None); d.zone('Y', (6.4, -9.2, 0), (13.4, -4.2, 3.4), 'the well', 's', slab=1.)
    st = lambda id, pc, deg, r, *a, turn=None, **k: d.stand(id, pc, P(math.radians(deg), r, UP), math.radians(deg)-Q if turn is None else turn, *a, **k); O = 'the garrison'
    st('table', 'small table', 196, 1.95+.35, 'table', 'soup, cards, and the log of who passed', items=['bowl', 'bread', 'bowl#2', 'beaker', 'book', 'candle', 'cheese'], user=O) if False else None
    st('stool-1', 'stool', 150, 2.55, 'seat', 'drawn up to the soup', user=O, turn=-.4); st('wood', 'small firewood stack', 184, 4.6, 'store', 'cypress, split small'); st('chest-1', 'small chest', -62, 4.5, 'container', 'the sergeant\'s', owner='the sergeant', contents='household', lock=2); st('cask', 'store barrel', 142, 4.5, 'container', 'water, carried up each dusk', owner=O, contents='food'); st('arms', 'weapon rack', -76, 4.75, 'store', 'spears for what comes up to the bars', items=['axe', 'iron dagger'])
    st('foot-a', 'small chest', -20, 2.55, 'container', 'whoever sleeps here keeps the key', owner=O, contents='clothes', lock=1); st('foot-b', 'small chest', 36, 2.55, 'container', 'two share this one', owner=O, contents='clothes'); st('foot-c', 'deep basket', 64, 2.6, 'store', 'wash, still damp'); st('foot-d', 'small chest', 92, 2.55, 'container', 'dice, and worse', owner=O, contents='household', lock=2)
    st('soup', 'stool', 196, 2.35, 'seat', 'the cook\'s', user=O, turn=.8); st('jar', 'tall jar', -66.5, 4.72, 'store', 'oil for the great lamp'); st('sack', 'tied sack', 178, 4.75, 'store', 'rice'); st('basket', 'lidded basket', 171, 4.75, 'store', 'dried fish, sold by the piece')
    for i, a in enumerate(beds[:-1]): r = a+math.radians(14); d.reserve(f'by{i}', 'top', P(r, 4.55, UP), r-Q, (.42, .42, .02)); d.goods(f'by{i}-on', {'on': f'by{i}'}, [['boot', 'candle'], ['lantern', 'apple'], ['boot#2', 'beaker'], ['book', 'candle'], ['bottle', 'boot'], ['bowl', 'lantern']][i], ('boots and a candle', 'a lantern and an apple', 'boots and a cup', 'a book and a candle', 'a bottle and one boot', 'a bowl and a lantern')[i], O, 'household', 'some')
    d.stand('well-bucket', 'short street bench', (8.55, -4.75, h(8.6, -5.0)), .1, 'seat', 'where carters wait for the chain', user='carters'); d.stand('cart', 'handcart on its legs', (12.2, -7.8, h(12.2, -7.8)), 1.1, 'store', 'left by a stone-carver'); d.stand('crate', 'stack of crates', (12.6, -5.4, h(12.6, -5.4)), 1.5, 'store', 'amber for Thorn, the lid still nailed')
    for id, pc, x, y, t, why in (('planks', 'stack of crates', 7.0, -4.9, .2, 'hides and dye, waiting for the morning'), ('jars', 'stack of jars', 12.9, -6.8, 1.5, 'left to fill at the well'), ('sack-y', 'tied sack', 7.1, -5.9, .6, 'feed for the cart\'s ox'), ('basket-y', 'deep basket', 7.0, -6.6, .1, 'somebody\'s washing'), ('wood-y', 'firewood', 9.9, -4.55, .05, 'for whoever camps by the chain'), ('net-y', 'rope and net on a post', 13.0, -8.9, 1.2, 'snares for small snakes'), ('block-y', 'chopping block', 11.9, -4.9, .3, 'cypress, split here'), ('cask-y', 'stack of small casks', 8.2, -8.7, 3.2, 'beer for the watch, paid for with passage'), ('tall-y', 'tall jar', 9.0, -8.8, 1., 'dye, sealed')): d.stand(id, pc, (x, y, h(x, y)), t, 'store', why)
    for s in 'nesw': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'bars and open air', wall=s) for z in 'AY']
    land.green(d, shape, 130, 40, 7, views=SCENE['views'], wet=(-2., 3.), min_r=8.5, tall=(.5, 1.5), clear=((-36, -14.6, 36, -10.4, .3), (-2, -11, 2, -6, .5)), kinds=('fern', 'leafy', 'reed', 'leafy', 'shrub', 'fern'))
    land.wood(d, shape, [(-15, 12), (-8, 15), (4, 16), (12, 14), (18, 9), (-19, 4), (-17, -4), (19, -5), (-25, -20), (-11, -21), (8, -22), (22, -19), *land.ring_of_trees(64, 20, 70, 5, lambda x, y: abs(y+12.5) > 6, 4.2)], 9, (13, 21), .8, SCENE['views'])
    return d


SCENE = dict(id='cage-watch', title='The cage on the Thorn road', outside=outside, rooms=[pit], hour='morning', review=True, start=(-7, -19, 15), radius=38,
             line='Giant snakes hunt this road after dark, so the soldiers who watch it sleep in an iron cage that the Legion built for beasts, and the beasts are in the pit below.',
             views=[('from the road', None, (-10.5, -17.0, 1.75), (0.6, 0, 5.4), 24), ('at the foot of the steps', None, (4.6, -14.4, 1.75), (-.8, -1, 5.0), 21), ('from the well', None, (15.0, -4.0, 1.7), (0, .5, 5.0), 24), ('inside the cage', None, (-.6, -4.5, UP+1.65), (.6, 4, UP+1.0), 17), ('by the scaffold', None, (-15.6, -4.2, 1.75), (-4, 2, 4.6), 24), ('on the sand', 'BeastPit', (-.5, -4.75, 1.68), (1.6, 4.2, 1.15), 17), ('the burst pen', 'BeastPit', (-.8, .6, 1.5), (5.4, 5.8, 1.35), 20), ('the benches', 'BeastPit', (.9, -1.5, 1.6), (-5.0, -4.2, .7), 18)],
             stands_for=['outpost-23-m64', 'blackrose-prison', 'fort-reedmoth', 'imperial-ruin-22-m105'])
