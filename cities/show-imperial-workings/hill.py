"""The fort cut from the hill: a block of chalk left standing in its own quarry, the soldiers' room hollowed out of it, and the lane of front doors under that."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import cover, craft, wares, works
import cut, dress, drift, land, sets, tower, vault                                        # noqa: F401
from looks import BAY, DYES, F, I, W
N2 = math.pi/2; X = lambda i: i*BAY; RIM = 5.4; GX = -2.4


def barracks():
    d = Space('CutBarracks', 'The barracks in the chalk', 'guard', 'archwardens', 'a bunk for the night; crossbows and Legion mail from the quartermaster\'s chest; the stair to the old street'); H = 3.05
    # two bays by two, all one stone: bunks in the west wall, a hearth in the east, two pillars left standing
    d.put(cut.chamber, (0, 0, 0), bays=(3, 2), high=H, ways=(('n', 1), ('s', 0)), bunks=(('w', -1.75, 2), ('w', 1.0, 2), ('n', -4.1, 2)), benches=((5.15, -3.1, 5.72, -1.5), (-3.0, 3.1, -1.2, 3.7)), niches=(('n', 2.1, 1.25, .5, .72), ('n', 5.0, 1.3, .5, .72), ('e', -2.4, 1.3, .46, .66), ('s', -1.0, 1.25, .5, .7), ('w', -3.25, 1.3, .4, .6)), tables=(), pillars=((-1.7, .35, .36), (1.6, .75, .34)), hearth=('e', 1.35), windows=(('s', 2.6), ('s', -2.9+.35)), seed=3, cell=.135, tris=17000, smoke=2.72)
    d.put(cut.passage, (0, BAY*1.5, 0), 0, kind='end', seed=0); d.put(cut.passage, (-BAY, -BAY*1.5, 0), math.pi, kind='end', seed=1)
    for id, at, yaw in (('fort-gate', (-BAY-.59, -3.62, .02), 0.), ('fort-stair', (.59, 3.62, .02), math.pi)): d.put(vault.leaf_wood, at, yaw, w=1.18, h=2.12, head=.45, name='DoorOakLow', section='door', id=f'CutBarracks/{id}')
    d.door('fort-gate', (-BAY, -3.5, 0), 0, 'outside', 'ARGWrkDoorOakLow'); d.door('fort-stair', (0, 3.5, 0), 180, 'CutStreet', 'ARGWrkDoorOakLow')
    m = Mesh()                                                                          # what is let into the stone: glass, bedding, pegs, numbers
    for x in (2.6, -2.55): m.quad('iwglass', (x-.30, -4.42, 1.58), (x+.30, -4.42, 1.58), (x+.30, -4.42, 2.48), (x-.30, -4.42, 2.48), [(.1, .1), (.5, .1), (.5, .9), (.1, .9)], 1.); m.quad('iwglass', (x+.30, -4.42, 1.58), (x-.30, -4.42, 1.58), (x-.30, -4.42, 2.48), (x+.30, -4.42, 2.48), [(.1, .1), (.5, .1), (.5, .9), (.1, .9)], 1.); [m.beam('iwmetal', (x+q*.12, -4.33, 1.5), (x+q*.12, -4.33, 2.55), .028, .028, uvrow=(I.v('bar', 0), I.v('bar', 1))) for q in (-1, 0, 1)]
    for k, (x, y, yaw) in enumerate(((-6.02, -1.75, N2), (-6.02, 1.0, N2), (-4.1, 3.92, 0.))):
        for j in range(2): dress.bedding(m, (x, y, .43+j*1.12), (1.94, .80), k*5+j, ('blue', 'olive', 'rust')[(k*2+j) % 3], yaw if yaw == 0 else N2)
    for i, x in enumerate((.98, 1.35, 1.72, 3.6, 3.95)): craft.pin(m, (x, 3.66, 1.86), (x, 3.44, 1.90), .018, W, 'edge', sides=6)
    for i, (x, r, h) in enumerate(((1.0, 'olive', 1.15), (1.42, 'blue', 1.3), (3.62, 'linen', 1.0), (3.97, 'rust', 1.2))): dress.cloth(m, (x-.17, 3.47, 1.86), (x+.17, 3.47, 1.86), h, r, i+3, ragged=.03)
    for x, y, t in ((-5.62, -1.75, 0), (-5.62, 1.0, 0)): [m.beam('iwearth', (x-.045, y-.18+q*.10, 1.42), (x-.045, y-.18+q*.10, 1.54), .014, .02, .1) for q in range(int(2+(y > 0)))]
    d.own('CutFittings', m, section='fixed'); [d.put(cut.chips, at, yaw, seed=k % 3, long=l_, section='fallen') for k, (at, yaw, l_) in enumerate((((-4.6, -3.62, .0), math.pi, 2.4), ((4.6, 3.62, .0), 0, 2.2), ((-5.68, 2.6, .0), N2, 1.8), ((5.68, -.6, .0), -N2, 1.6), ((.4, -3.62, .0), math.pi, 2.6)))]; d.put(dress.pegrail, (-3.05+.6, 3.66, 0), 0, seed=4, wide=1.3, hang=4, section='fixed') if False else None; d.put(dress.litter, (-4.95, -1.75, 0), .3, seed=1, r=.7, section='fixed'); [d.put(dress.bunkframe, at, yaw, seed=k, section='fixed') for k, (at, yaw) in enumerate((((-5.76, -1.75, 0), N2), ((-5.76, 1.0, 0), N2), ((-4.1, 3.66, 0), 0.)))]; [d.put(cut.chips, (x, y, 0), a_, seed=k, long=1.1, deep=.3, n=24, big=.09, section='fallen') for k, (x, y, a_) in enumerate(((-1.7, .0, 0.), (1.6, .42, 0.), (-1.7, .72, math.pi)))]
    d.put(dress.armsrack, (3.35, 3.60, 0), 0, wide=1.7, section='fixed'); d.put(dress.shelf, (-1.95+4.2, 3.66, 0), 0, wide=.9, high=1.5, section='fixed') if False else None; m = Mesh(); dress.line(m, (-1.4, .35, 2.45), (1.4, .75, 2.5), 4, 5, long=(.4, .7)); d.own('CutWashing', m, section='mending')
    craft.turned(m2 := Mesh(), (5.86, 1.35, .52), (0, 0, 1), [(0, .05), (.03, .16), (.15, .22), (.26, .20), (.30, .17), (.32, .20)], I, 'plate', 12, .8); craft.bent(m2, [(5.86, .75, .25), (5.86, .75, 1.15), (5.86, 1.35, 1.18), (5.86, 1.95, 1.15), (5.86, 1.95, .25)], .035, .035, I, 'bar'); craft.chain(m2, craft.sag((5.86, 1.35, 1.16), (5.86, 1.35, .84), 0, 3), I, 'bar', .05, .007); d.own('CutPot', m2, section='fixed')
    O = 'the garrison'; S = d.stand; S('table', 'work table', (1.35, -.95), .10, 'table', 'the garrison eats here in two shifts', items=['bread', 'bowl', 'ale', 'cheese', 'coin', 'candle', 'bowl', 'food carrot', 'iron dagger'], user=O); [d.add(f'stool{k}', 'stool', 'seat', 'whoever is off watch', put={'at': 'table', 'side': q, 'gap': .12}, user=O) for k, q in enumerate(('front', 'left', 'back'))]
    S('ale', 'store barrel', (5.25, 3.05), 0., 'container', 'ale', owner=O, contents='food'); S('water', 'store barrel', (1.55, -3.15), math.pi, 'store', 'water, carried across the bridge'); d.add('chest', 'household chest', 'container', 'the quartermaster\'s: bolts, a crossbow and mail', True, put={'against': 's', 'in': 'zone:A', 'along': .5}, owner=O, contents='stock', lock=2); S('chest2', 'small chest', (-5.05, -.35), N2, 'container', 'between two bunks, and shared', owner=O, contents='household', lock=1); S('wood', 'firewood', (5.15, -.35), -N2, 'store', 'carted up from the marsh'); S('mat', 'rush rug', (.2, .9), N2, 'dressing', 'chalk is cold under the feet'); S('mat2', 'rush rug', (3.4, .2), 0., 'dressing', 'it hides the worst of the wear')
    S('desk', 'narrow table', (3.7, -3.1), math.pi, 'table', 'bolts are fletched here by daylight', items=['book:The Blackwater War Volume II', 'ink', 'pen', 'hammer', 'candle', 'nail'], user=O); d.add('desk-seat', 'stool', 'seat', 'the wall captain\'s', put={'at': 'desk', 'side': 'front', 'gap': .12}, user=O); S('mail', 'armour stand', (4.95, -2.35), -N2+.4, 'store', 'the sergeant\'s mail'); S('sack', 'tied sack', (-1.75, -3.15), math.pi, 'store', 'lime for the walls');
    for id, at, yaw in (('door', (-3.1, -3.60, 1.95), math.pi), ('stair', (1.02-.1, 3.60, 2.25), 0.), ('bunks', (-5.55, -.35, 2.05), N2), ('east', (5.70, -.6, 2.0), -N2)): d.lamp(id, at, yaw)
    d.fire('hearth', 'hearth', (6.0, 1.35, .24), .95, shadow=True)
    d.goods('boots-in', {'against': 'w', 'in': 'zone:A', 'along': .3}, ['boot', 'boot', 'bucket', 'candle'], 'boots under a bunk, and a bucket', 'the garrison', 'household', 'some', wide=1.); d.goods('hearth-in', {'against': 'e', 'in': 'zone:A', 'along': .5}, ['pot', 'bowl', 'bucket', 'crock'], 'pots by the fire', 'the garrison', 'kitchen', 'some', wide=.9)
    for k, (x, y, t) in enumerate(((2.1, 3.66, 0.), (5.0, 3.66, 0.), (-1.0, -3.66, math.pi))): d.reserve(f'niche{k}', 'top', (x, y, 0.), t, (.44, .26, (1.26, 1.31, 1.26)[k])); d.goods(f'niche{k}-on', {'on': f'niche{k}'}, ['candle', ('bowl', 'bottle', 'book:A Children\'s Anuad')[k]], 'a candle, and what its owner keeps by it', 'the garrison', 'household', 'some')
    d.glow((2.6, -3.3, 1.9), (.80, .90, 1.), 7., watts=60.); d.glow((-2.55, -3.3, 1.9), (.80, .90, 1.), 7., watts=60.); d.ambient = (.085, .080, .070)
    d.zone('A', (-5.75, -3.7, 0), (5.75, 3.7, H), 'the soldiers\' room', 's'); [d.free.append(dict(id=f'cut-{s}', at='zone:A', wall=s, why='bunks, niches, pegs and a hearth are cut in the wall itself')) for s in 'nesw']
    for k, (pc_, s_, a_, r_, w_) in enumerate((('stack of crates', 's', 0.55, 'store', 'lime and candles'), ('tied sack', 's', 0.62, 'store', 'meal'), ('stack of small casks', 'n', 0.95, 'store', 'small beer'), ('deep basket', 'n', 0.22, 'store', 'kindling'), ('wide basket', 'e', 0.78, 'store', 'washing'), ('short street bench', 'w', 0.52, 'seat', 'shared by four men'))): d.add(f'more-a-{k}', pc_, r_, w_, put={'against': s_, 'in': 'zone:A', 'along': a_}, **({'user': 'the garrison'} if r_ == 'seat' else {}))
    return d


def street():
    d = Space('CutStreet', 'The street of front doors', 'hall', 'nobody', 'silver spoons under a hearthstone; boots that do not burn, by the last bed; what is behind the walled door'); H = 3.9; y1 = 1.88
    d.put(cut.chamber, (0, 0, 0), bays=(6, 1), high=H, wall=.22, ways=(('n', 0), ('n', 2), ('n', 4), ('s', 1), ('s', 3), ('s', 5), ('w', 0), ('e', 0)), benches=((-8.6, 1.42, -6.0, 1.95), (3.3, -1.95, 5.2, -1.44), (-1.0, 1.44, .8, 1.95)), niches=(('n', -4.5, 1.2, .5, .7), ('n', 8.6, 1.25, .5, .7), ('s', -2.6, 1.3, .55, .75), ('s', -10.2, 1.25, .5, .7), ('s', 9.4, 1.3, .55, .75), ('s', 6.0, .0, 1.32, 2.18), ('s', -.4, .0, 1.32, 2.18), ('n', -6.9, .0, 1.32, 2.18), ('n', 3.9, .0, 1.32, 2.18)), seed=5, cell=.13, tris=27000, smoke=2.15, gutter=True)
    [d.put(cut.chips, (x, .25*(-1)**k, .0), 1.57*k, seed=k % 3, long=2.6, deep=1.1, n=110, big=.05, mat='iwtrod', section='fallen') for k, x in enumerate((-10.6, -7.4, -4.2, -1.0, 2.2, 5.4, 8.6, 10.6))]
    cut.flints(d.pieces_(d.refs[0]['key']), 2.42, 3)
    # the doors that people brought with them
    way = lambda s, i: (-6*BAY/2+BAY/2+i*BAY, y1 if s == 'n' else -y1)
    for k, (s, i, st) in enumerate((('n', 0, 'walled'), ('s', 1, 'jammed'), ('n', 2, 'open'), ('s', 3, 'open'), ('n', 4, 'hung'), ('s', 5, 'hung'))):
        x, y = way(s, i); a = 0. if s == 'n' else math.pi; sg = 1 if s == 'n' else -1; d.put(cut.front, (x, y-.10*sg, 0), a, seed=k, state=st if st in ('jammed', 'walled') else 'hung', section='fronts'); d.put(cut.passage, (x, sg*BAY, 0), a+math.pi if 0 else (0. if s == 'n' else math.pi), kind='end', seed=k % 2) if st not in ('open',) else None
        if st in ('hung', 'open'): o = 0. if st == 'hung' else 1.75; d.put(cut.leaf, (x-.49*(1 if s == 'n' else -1), y+.02*sg, .04), a+o, seed=k, section='fronts', name='HouseDoor')
        if st == 'jammed': d.put(drift.fall, (x+.5, y+.35, 0), .4, seed=3, half=(.95, .6, .7), n=26, mats=('iwchalk', 'iwchalk', 'iwrock'), section='fallen')
    [d.put(cut.chips, (x, sg*1.84, 0.), 0. if sg > 0 else math.pi, seed=k % 3, long=2.6, n=60, section='fallen') for k, (x, sg) in enumerate(((-11.0, -1), (-8.0, 1), (-3.6, 1), (-1.2, -1), (1.9, 1), (3.6, -1), (6.6, 1), (8.2, -1), (10.9, 1), (-5.6, -1)))]; [d.put(drift.fall, (x, y, -.04), x, seed=40+k, half=(.75, .5, .35), n=20, mats=('iwchalk',), section='fallen') for k, (x, y) in enumerate(((-4.9, 1.35), (9.3, 1.25)))]
    for k, (x, sg, st) in enumerate(((6.0, -1, 'hung'), (-.4, -1, 'hung'), (-6.9, 1, 'jammed'), (3.9, 1, 'hung'))): a = 0. if sg > 0 else math.pi; d.put(cut.front, (x, sg*(y1+.08), 0), a, seed=k+8, state=st, section='fronts'); st == 'hung' and d.put(cut.leaf, (x-.49*sg, sg*(y1+.20), .04), a, seed=k+3, section='fronts', name='HouseDoor')          # doors that nobody has got open: the rock behind them is whole
    for k, (x, sg) in enumerate(((4.6, -1), (7.7, 1), (-4.2, -1), (.9, 1))): d.put(dress.casement, (x, sg*1.84, 0), 0. if sg > 0 else math.pi, seed=k, wide=.62, high=.62, foot=1.25, lit=False, section='fronts')
    None
    e = X(3)-.24; d.put(cut.front, (e, 0, 0), -N2, seed=7, state='walled', section='fronts'); d.put(cut.passage, (X(3)+BAY/2, 0, 0), -N2, kind='end', seed=0)
    # the two houses that still open
    d.put(cut.chamber, (0, BAY, 0), bays=(2, 1), high=2.55, ways=(('s', 0),), bunks=(('n', 1.6, 1),), niches=(('n', -.6, .95, .8, .9), ('w', .2, 1.1, .6, .7)), benches=((-3.5, 1.0, -1.6, 1.55),), hearth=('e', .1), seed=8, tris=6500, smoke=2.0, name='HouseA'); d.put(cut.chamber, (0, -BAY, 0), bays=(2, 1), high=2.5, ways=(('n', 1),), bunks=(('s', -1.8, 2),), niches=(('s', .6, 1.0, .8, .8), ('e', -.2, 1.1, .6, .7)), benches=((-3.5, .9, -1.2, 1.5),), hearth=('w', -.2), seed=9, tris=6500, smoke=1.95, name='HouseB')
    # the stair up to the fort
    d.put(cut.passage, (-X(3)-BAY/2, 0, BAY/2), N2, kind='down', seed=0); d.put(cut.passage, (-X(4)-BAY/2, 0, BAY/2), N2, kind='end', seed=1); d.put(vault.leaf_wood, (-X(4)-1.55, -.59, BAY/2+.02), N2, w=1.18, h=2.12, head=.45, name='DoorOakLow', section='door', id='CutStreet/fort-stair'); d.door('fort-stair', (-X(4)-1.4, 0, BAY/2), 90, 'CutBarracks', 'ARGWrkDoorOakLow')
    m = Mesh(); dress.line(m, (-7.6, 1.85, 3.3), (-6.0, -1.85, 3.25), 4, 11, sag=.2, long=(.4, .7)); dress.line(m, (2.6, -1.85, 3.3), (4.4, 1.85, 3.25), 4, 12, sag=.2, long=(.4, .7)); dress.line(m, (-10.4, -1.85, 3.05), (-8.4, 1.85, 3.05), 3, 13, sag=.25)
    for k, (x, y, z) in enumerate(((10.6, -1.45, 0.), (11.3, 1.4, 0.))):                                   # webs over the shut end
        for i in range(13): a = i*math.tau/13; craft.rope(m, [(11.2-.2*k, 0, 1.7), (11.35-.3*k, 1.8*math.cos(a), 1.85+1.75*math.sin(a))], .004, F, sides=3, col=1.5)
        for r in (.25, .5, .75, .95): craft.rope(m, [(11.2-.2*k+.1*r, 1.5*r*math.cos(i*math.tau/13), 1.72+1.55*r*math.sin(i*math.tau/13)) for i in range(14)], .003, F, sides=3, col=1.5)
    for y in (-.9, -.2, .5, 1.1): dress.cloth(m, (11.05, y, 3.2), (11.15, y+.5, 3.1), 1.5+.5*abs(y), 'linen', int(y*9)+20, col=.95, ragged=.4)
    d.own('StreetLines', m, section='mending'); d.put(dress.roots, (3.4, .5, 3.95), .5, seed=0, drop=1.3, n=4, spread=.5, thick=.05, section='marsh'); d.put(dress.roots, (-7.0, -.4, 3.9), 1.5, seed=1, drop=1.3, n=4, spread=.5, thick=.05, section='marsh')
    S = d.stand; O = 'nobody'
    for id, pc, x, y, t, r, w, it in (('handcart', 'handcart on its legs', 4.4, 1.5, 0., 'store', 'it carried somebody\'s whole house down here', None), ('jars', 'stack of jars', -8.6, -1.6, math.pi, 'store', 'sealed, and older than anybody living', None), ('urn', 'tall jar', 3.1, 1.5, 0., 'store', 'rain, once', None), ('basket', 'deep basket', 1.35, 1.55, 0., 'store', 'left where it was put down', None), ('basket2', 'wide basket', -11.9, 1.5, 0., 'store', 'empty', None), ('crates', 'stack of crates', -3.9, -1.58, math.pi, 'store', 'a scout\'s, and he has not come back', None), ('barrel', 'store barrel', .75, -1.45, math.pi, 'store', 'staves and dust', None), ('bench', 'short street bench', 8.2, -1.55, math.pi, 'seat', 'outside a front door, as in any street', None), ('jar2', 'wide jar', 10.4, 1.5, 0., 'store', 'its lid is still tied on', None),
                                    ('a-table', 'small table', -.5, 4.6, math.pi, 'table', 'the cloth is still on it', ['bowl', 'candle', 'bread', 'ewer']), ('a-chair', 'chair with no seat', -2.9, 4.2, 1.2, 'store', 'the seat has gone to the rats', None), ('b-table', 'small table', .55, -4.5, 0., 'table', 'laid for three', ['bowl', 'bowl', 'candle', 'cloak']), ('b-shelf', 'narrow low book shelves', 2.6, -5.35, math.pi, 'store', 'a shelf that somebody kept for a child', ['book:The Pig Children', 'candle', 'bowl']), ('b-crib', 'cradle', -1.5, -4.2, 0., 'store', 'it is empty', None)): S(id, pc, (x, y, 0.), t, r, w, items=it, **({'user': O} if r in ('table', 'seat') else {}))
    for y_, x_ in ((1.2, -.2), (-.9, .9)): S('mat'+str(int(y_*9)), 'rush rug', (x_, (BAY if y_ > 0 else -BAY)-.2, 0.), 0., 'dressing', 'worn through where the children sat')
    m = Mesh(); dress.bedding(m, (1.6, BAY+1.72, .43), (1.9, .78), 3, 'rust'); dress.bedding(m, (-1.8, -BAY-1.72, .43), (1.9, .78), 4, 'blue'); dress.bedding(m, (-1.8, -BAY-1.72, 1.55), (1.9, .78), 6, 'olive'); d.own('StreetBeds', m, section='fixed')
    d.reserve('nook-a', 'top', (-.6, BAY+1.75, 0.), 0, (.66, .26, .97)); d.goods('nook-a-on', {'on': 'nook-a'}, ['crock', 'bowl', 'candle', 'bottle'], 'a crock, a bowl and a candle, as they were left', 'free', 'household', 'full'); d.reserve('nook-b', 'top', (.6, -BAY-1.75, 0.), math.pi, (.66, .26, 1.02)); d.goods('nook-b-on', {'on': 'nook-b'}, ['ewer', 'bowl', 'candle'], 'an ewer and bowls for three', 'free', 'household', 'full')
    d.goods('boots', {'against': 'n', 'in': 'zone:B', 'along': .55}, ['boot#3', 'boot', 'candle'], 'a legionary\'s boots, black with smoke and not burnt', 'free', 'household', 'few', wide=.8)
    for id, at, yaw in (('w', (-7.3, -1.86, 2.3), math.pi), ('mid', (-3.2, 1.86, 2.3), 0.), ('e', (5.2, 1.86, 2.3), 0.), ('s3', (3.2, -1.86, 2.3), math.pi), ('n0', (-9.4, 1.86, 2.3), 0.), ('house-a', (1.5, BAY-1.85, 1.9), math.pi), ('house-b', (1.0, -BAY-1.53, 1.9), math.pi), ('last', (9.4, -1.86, 2.3), math.pi)): d.lamp(id, at, yaw)
    d.lamp('hung', (-.6, 0, 3.9), 0, hang='rope'); d.fire('h-a', 'hearth', (3.6, BAY+.1, .24), .7); d.fire('h-b', 'hearth', (-3.6, -BAY-.2, .24), .7)
    d.glow((-X(3)-1.2, 0, 3.6), (.80, .90, 1.), 8., watts=210.); d.glow((-X(3)+1.0, 0, 3.0), (.80, .90, 1.), 7., watts=70.); d.glow((-7.0, -.4, 3.5), (.72, .86, .82), 5., watts=20.); d.ambient = (.10, .09, .072)
    d.zone('A', (-12.3, -1.85, 0), (12.3, 1.85, H), 'the lane', 'w'); H_ = dict(held=held, owner=O); sets.lay(d, 'A', 'yard', 3, 1.7, walls='ns', **H_); d.zone('B', (-3.4, BAY-1.5, 0), (3.4, BAY+1.5, 2.5), 'the last open house', 's'); d.zone('C', (-3.4, -BAY-1.5, 0), (3.4, -BAY+1.5, 2.5), 'the third house', 'n'); sets.lay(d, 'B', 'yard', 4, .5, walls='nw', **H_); sets.lay(d, 'C', 'cell', 5, .8, walls='se', **H_); [d.free.append(dict(id=f'street-{z}{s}', at=f'zone:{z}', wall=s, why='doors, niches and benches are cut in the rock itself')) for z in 'ABC' for s in 'nesw']
    return d


def step(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def shape(X_, Y_):
    """A mesa top with a square pit in it: benches on the north and the east where the last stone was taken, sheer on the west and the south."""
    n = .35*np.sin(X_*.23+1)*np.sin(Y_*.19)+.14*np.sin(X_*.7+Y_*.5); wob = .9*np.sin(X_*.31)+.5*np.sin(X_*.83+2); wov = .9*np.sin(Y_*.29+1)+.5*np.sin(Y_*.77)
    e = X_+wov*.5; f = Y_+wob*.5; east = 1.8*step(e, 14.6, 14.9)+1.8*step(e, 17.8, 18.1)+1.8*step(e, 21.0, 21.3); north = 1.8*step(f, 13.2, 13.5)+1.8*step(f, 16.2, 16.5)+1.8*step(f, 19.2, 19.5); west = 5.4*step(-e, 15.0, 15.6); south = 5.4*step(-f, 15.6, 16.2); z = np.maximum(np.maximum(east, north), np.maximum(west, south)); return z+n*(.12+.9*(z > 5.3))
def ground(X_, Y_):
    z = shape(X_, Y_); return z-np.where((np.abs(X_-2) < 23.2) & (np.abs(Y_-1) < 22.2), np.where(z > 5.2, .55, 1.3), 0)


def outside():
    d = Space('hill-yard', 'The quarry round the fort', 'works', 'archwardens', 'the quarry crew\'s tools and a block that hangs where they left it', outside=True); d.shape = shape; Z = lambda x, y: float(shape(np.array([[float(x)]]), np.array([[float(y)]]))[0, 0])
    tint = lambda P, N: np.clip((np.array([1.0, .97, .90])*np.clip(.90+.05*np.sin(P[:, 2:3]*4.6), .6, 1.1))*(1-.30*np.clip(N[:, 2:3], 0, 1)*(P[:, 2:3] < .8))*(1-np.clip(P[:, 2:3]-4.75, 0, .6)*np.array([.45, .40, .75])), 0, 1.1)
    pit = drift.terraces(shape, (23.5, 22.5), 6.6, -.7, .55, 6, 24000, mat='iwchalk', at=(2, 1), rough=.34, floors='iwearth', tint=tint); d.own('HillPit', pit, section='hill')
    for x in np.arange(-20, 25, 2.2):
        for y in np.arange(-20.5, 23.4, 1.6): h = Z(x, y); pit.solid((x, y, h-.6), (2.25, 1.65, 1.2))
    w = [(4.6, 6.0, 3.6, 'n'), (1.2, 6.0, 5.2, 'n'), (-4.6, 5.8, 3.8, 'n'), (-3.0, 5.6, 9.6, 'n'), (7.6, -5.4, 3.0, 'e'), (-6.2, -6.0, 5.5, 's'), (3.4, -6.0, 3.4, 's'), (1.0, -6.0, 5.4, 's'), (7.2, 1.9, 2.4, 'e'), (-7.4, .5, 3.6, 'w'), (-3.4, -.4, 9.6, 's'), (-.8, 2.6, 9.8, 'e'), (-5.4, -.4, 9.6, 's')]
    f = d.put(cut.fort, (0, 0, 0), seed=2, windows=tuple(w), gate=(GX, 4.75), bridge=10.4, name='Fort', section='fort'); gx, gy, gz = f.gate
    d.put(vault.leaf_wood, (gx-.59, gy-.05, gz+.03), 0, w=1.18, h=2.12, head=.45, name='DoorOakLow', section='door', id='hill-yard/fort-gate'); d.door('fort-gate', (gx, gy-.12, gz), 180, 'CutBarracks', 'ARGWrkDoorOakLow')
    # the quarry: what is cut, what is half cut, and what carries it
    for k, (x, y, a, n) in enumerate(((9.6, -12.6, .9, 5), (12.6, -7.0, .2, 5), (10.6, -5.2, 1.1, 4), (5.8, -9.4, .4, 5), (-6.6, -9.6, 1.3, 4), (11.6, 7.0, .5, 5), (10.9, -8.6, .3, 5), (-11.6, 3.6, 1.4, 4), (3.4, -10.6, 1.9, 5), (-10.6, -10.2, .8, 5))): d.put(cut.blocks, (x, y, Z(x, y)-.02), a, seed=k % 3, n=n, section='works')
    d.put(cut.crane, (13.4, -3.2, Z(13.4, -3.2)-.05), -.55, seed=1, section='works', high=6.0, reach=4.2); d.put(cut.crane, (-13.2, -4.0, Z(-13.2, -4.0)-.05), 1.2, seed=2, high=5.4, section='works'); d.put(drift.cart, (-9.8, -5.6, Z(-9.8, -5.6)), 1.1, fill='rock', seed=0, section='works')
    m = Mesh(); g = np.random.default_rng(5)                                               # blocks still fast to the bench they are being cut from, and rows of wedge holes
    for i, (x0, y0, n, ax) in enumerate(((-9., 12.4, 7, 0), (15.3, -9., 6, 1), (16.2, 6.4, 4, 1), (6.8, 12.6, 4, 0))):
        for j in range(n):
            if g.random() < .22: continue
            x, y = (x0+j*1.42, y0+g.uniform(-.1, .2)) if ax == 0 else (x0+g.uniform(-.2, .1), y0+j*1.42); z = min(Z(x-.8, y-.6), Z(x, y)); s = (1.28, 1.5, g.uniform(.72, 1.05)) if ax == 0 else (1.5, 1.28, g.uniform(.72, 1.05)); vault.block(m, (x, y, z-.1), s, 'iwchalk', .05, 0, g.uniform(.86, 1.02), '', .03, i*9+j); m.solid((x, y, z+s[2]/2-.1), s)
    for i in range(150): x, y = g.uniform(-14, 14), g.uniform(-14, 12.5); (abs(x) > 9.6 or abs(y) > 8.4) and drift.stone(m, (x, y, Z(x, y)+.03), g.uniform(.10, .42, 3)*[1.3, 1, .7], i, 'iwchalk', g.uniform(.8, 1.02), .2)
    d.own('HillHalfCut', m, section='works'); [d.put(cut.chips, (x, y, Z(x, y)-.02), a, seed=k % 3, long=4.2, deep=1.6, n=90, big=.42, section='heaps') for k, (x, y, a) in enumerate(((-5.6, -7.6, 0.), (2.4, -7.6, 0.), (6.6, -7.4, 0.), (9.3, -3.6, N2), (9.3, 1.0, N2), (9.2, 5.0, N2), (-9.3, -2.6, -N2), (-9.3, 2.6, -N2), (-4., 7.7, math.pi), (3., 7.7, math.pi)))]; [d.put(drift.fall, (x, y, Z(x, y)-.05), k*1., seed=30+k, half=(1.7, 1.3, .8), n=30, mats=('iwchalk',), section='heaps') for k, (x, y) in enumerate(((-12.2, 6.5), (9.6, 10.4), (-7.2, -11.8)))]
    d.put(dress.toolrack, (13.2, -7.4, Z(13.2, -7.4)), -1.2, wide=1.6, section='works'); d.put(drift.winch, (12.3, -11.2, Z(12.3, -11.2)), .6, w=1.4, section='works')
    d.own('HillLadder', works.ladder(4.6, W, F), (7.0, 7.1, Z(7.0, 7.1)), math.pi, section='works'); d.put(drift.cart, (10.6, 3.4, Z(10.6, 3.4)), .7, fill='rock', seed=1, section='works')
    # mending on the wall top: a shelter, screens, pennants
    m = Mesh(); C = [(1.4, -3.8, 8.9), (5.0, -3.9, 8.7), (5.1, -1.2, 9.2), (1.5, -1.0, 9.4)]; [works.pole(m, (x, y, 5.7), (x, y, z+.05), .075, W, col=.75, seed=i) for i, (x, y, z) in enumerate(C)]; [craft.member(m, C[i], C[(i+1) % 4], .10, .12, W, 'beam1', col=.75) for i in range(4)]; cover.mat_over(m, [C[3], C[2], C[1], C[0]], F, sag=.16, fringe=.16, seed=3)
    for i, (a, b) in enumerate((((.6, -5.7), (2.6, -5.75)), ((2.8, -5.75), (4.6, -5.7)), ((-7.0, -5.0), (-7.0, -2.8)), ((-6.9, -5.6), (-4.6, -5.75)))): cover.reed_wall(m, a, b, 6.1+.1*(i % 2), 1.7+.2*(i % 3), F, seed=i, lean=.03); [works.pole(m, (*q, 5.6), (*q, 8.1), .055, W, col=.7) for q in (a, b)]
    for i, (x, y, z, h) in enumerate(((-6.2, 5.0, 11.3, 3.6), (6.3, 4.5, 9.9, 4.0), (-.6, .2, 11.3, 3.2), (GX+1.7, -7.6, 4.7, 3.2))):
        works.pole(m, (x, y, z), (x+.05, y, z+h), .05, W, col=.8, seed=i+9)
        for j, r in enumerate(('rust', 'linen', 'olive')): L = 1.5-.25*j; t = z+h-.15-j*.42; [m.tris('iwcloth', [[(x, y, t), (x, y, t-.34), (x+L, y+.10*math.sin(3*j), t-.22)][::q]], [[(0, DYES.v(r, .1)), (0, DYES.v(r, .5)), (.35, DYES.v(r, .4))][::q]], 1.) for q in (1,)]
    d.own('HillMending', m, section='mending')
    d.lamp('gate', (GX+1.25, -6.98, 7.0), 0); d.lamp('bridge', (GX+3.4, -17.2, 5.35), .4, hang='post', high=2.6); d.lamp('quarry', (11.4, -1.6, Z(11.4, -1.6)), 1., hang='post', high=2.6); d.lamp('north', (-14.0, 2.0, Z(-14.0, 2.0)), 2., hang='post', high=2.6)
    d.zone('A', (6.2, -14.4, .05), (11.4, -11.0, 3.), 'the crew\'s fire', 'n'); sets.camp(d, 'A', (7.6, -12.6, .05), 2, 'the quarry crew', held, shelter=(-.4, -2.2, math.pi)); d.fire('crew', 'hearth', (7.6, -12.6, .13), 1.0)
    S = d.shell(); [d.own(f'FortGreen{i}', dress.creeper(S, p, o, w_, h, seed=i+50), section='green') for i, (p, o, w_, h) in enumerate((((-6.4, -6.2, 0), (-.7, -.7, 0), 3., 5.), ((5.4, -6.3, 0), (0, -1, 0), 2.6, 4.2), ((7.2, -3.2, .0), (1, 0, 0), 2.6, 5.), ((-7.6, 2.6, 0), (-1, 0, 0), 3., 5.4), ((2.2, -6.2, 6.4), (0, -1, 0), 3.2, -2.6), ((-5.2, -6.2, 6.4), (0, -1, 0), 2.4, -2.)))]
    for i, (p, o, w_, h) in enumerate((((-15.2, 2.0, 5.3), (1, 0, 0), 5., -3.6), ((-15.2, -9.0, 5.3), (1, 0, 0), 4., -3.0), ((4.0, -15.7, 5.3), (0, 1, 0), 5., -3.4), ((-9.0, -15.7, 5.3), (0, 1, 0), 4., -3.2))): d.own(f'HillSpill{i}', dress.creeper(S, p, o, w_, h, seed=i+30), section='green')
    # the lip of the pit: turf and fern that lean over it, and the roots the quarry cut through
    lip = [((-15.05, y), (1, 0, 0), N2) for y in np.arange(-14.5, 12.5, .34)]+[((x, -15.55), (0, 1, 0), math.pi) for x in np.arange(-14.2, 20.5, .34)]+[((21.0, y), (-1, 0, 0), -N2) for y in np.arange(-14, 18.5, .40)]+[((x, 19.2), (0, -1, 0), 0.) for x in np.arange(-13.5, 20, .40)]
    def edge(p, o):                                                    # where the ground goes down, walking inward from the turf
        for k in np.arange(-1.6, 1.8, .12):
            q = (p[0]+o[0]*k, p[1]+o[1]*k)
            if Z(*q) < 4.6: return (q[0]-o[0]*.12, q[1]-o[1]*.12, Z(q[0]-o[0]*.24, q[1]-o[1]*.24))
        return (*p, Z(*p))
    L_ = [(edge(p, o), o, a) for p, o, a in lip if not (abs(p[0]-GX) < 2.6 and p[1] < 0)]
    for k in range(4): q = [v for v in L_ if v[1] == L_[0][1]] if k == 0 else [v for v in L_ if v[1] == [(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)][k]]; q and d.own(f'PitGreen{k}', dress.ledgegreen([v[0] for v in q], [v[1] for v in q], k+3, (.35, 1.05)), section='green')
    for k, (e, o, a) in enumerate(L_[2::16]): d.put(dress.wallroots, (e[0]+o[0]*.10, e[1]+o[1]*.10, e[2]-2.1), a, seed=k % 3, wide=2.2, high=2.2, n=2, section='green')
    d.own('PitYard', land.yard(lambda x, y: shape(x, y)+.03, (-14.4, -14.8), (13.8, 12.6), 5, ruts=((-9.6, -5.4, 9.5, -9.6), (10.4, 3.6, 12.2, -12), (-11, -13, -11.5, 6)), col=(.78, .70, .58), wet=.7), section='ground')
    g = np.random.default_rng(8)
    for i in range(30):                                                                     # turf and fern hanging over the lip
        a = g.uniform(0, 4); t = g.uniform(-1, 1); x, y, w_ = ((-16.3, t*15, N2), (2+t*17, -17.0, math.pi), (22.2, t*17+2, -N2), (2+t*17, 20.4, 0))[int(a)]; d.put(dress.reeds, (x, y, Z(x, y)-.02), w_+g.uniform(-.4, .4), seed=i % 3, section='green', scale=float(g.uniform(.45, .8)))
    land.green(d, shape, 170, 46, 9, wet=(4.4, 9), min_r=17., tall=(.6, 1.8), kinds=('fern', 'leafy', 'shrub', 'fern', 'fern'), views=SCENE['views'])
    land.wood(d, shape, [(-20, -8), (-20.5, 3), (-19, 13), (-8, 24.5), (3, 25.5), (13, 25), (27, 12), (27.5, 0), (26.5, -11), (14, -22), (-13, -23), *land.ring_of_trees(60, 28, 74, 15, lambda x, y: max(abs(x-2), abs(y-1)) > 25.5 and not (abs(x-GX) < 3 and y < 0), 4.3)], 11, (13, 20), .35, SCENE['views'])
    m = Mesh()
    for i, (x, y, r) in enumerate(((-9.8, -11.6, 1.5), (4.6, -13.4, 1.2), (11.6, 1.2, 1.3), (-12.4, 1.0, 1.1))): A = np.linspace(0, math.tau, 22, endpoint=False); q = r*(1+.22*np.sin(3*A+i)+.12*np.sin(5*A)); m.poly('iwearth', np.column_stack((x+q*np.cos(A), y+q*.7*np.sin(A), np.full(22, max(Z(x, y), 0)+.045))), None, (.95, 1.0, .92))
    d.own('HillPuddles', m, section='ground'); return d


SCENE = dict(land=ground, id='cut-fort', title='The fort cut from the hill', outside=outside, rooms=[barracks, street], hour='day', review=True, start=(GX, -24, 0), radius=40,
             line='The Legion quarried this hill away and left a fort standing in the hole; ten soldiers sleep in a room dug out of it, and under them runs a street of front doors that nobody opens any more.',
             views=[('from the lip of the quarry', None, (17.6, -17.4, 8.6), (-.6, -1.4, 3.4), 21), ('across the bridge', None, (GX-.9, -19.2, 7.0), (GX+1.4, -4, 5.7), 22), ('from the quarry floor', None, (-12.6, 10.6, 1.8), (-.5, .5, 4.4), 22), ('in the barracks', 'CutBarracks', (-.9, -3.4, 1.7), (.5, 3, 1.2), 16), ('the bunks and the day', 'CutBarracks', (4.9, 2.6, 1.65), (-4.6, -1.6, 1.2), 17), ('down the street', 'CutStreet', (9.9, -.55, 1.65), (-2, .25, 1.6), 18), ('up toward the stair', 'CutStreet', (-.6, .5, 1.65), (-12, -.1, 1.9), 18), ('the last open house', 'CutStreet', (-2.5, 3.5, 1.6), (1.8, 4.9, .95), 17)],
             stands_for=['fort-chalkmoth', 'imperial-ruin-m19-m74', 'mine-16-m69', 'mine-25-m68', 'quarry-m18-m109', 'outpost-m11-m102', 'mine-20-m70'])
