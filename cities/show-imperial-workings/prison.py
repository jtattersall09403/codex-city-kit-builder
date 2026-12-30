"""The drowned prison: two floors of cells round a flooded cistern, the wardens' rooms, and the split bastion over them."""
import math
import numpy as np
from scenekit import Dig, Mesh, Space, held
from lite import craft
import cut, dress, drift, land, sets, tower, vault                                              # noqa: F401
from looks import BAY, F, I, W
from lite import cover, works
UP = BAY; X = lambda i: i*BAY
DRAIN = 2.0


def dark(make, k=.45):
    """Iron that has hung in the wet for a century."""
    q = Mesh(); make(q); q.shade(lambda P, N: np.full((len(P), 3), k)); return q


def ward():
    d = Space('PrisonWard', 'The ward over the cistern', 'hall', 'blackguard-heirs', 'the wardens\' vault with what the Rose\'s outlaws have robbed; a Lockpicking book in the warden\'s office; a way behind the drowned cells to a prisoner\'s hoard')
    cells = {(i, 5, 'e'): 'wall' for i in range(5)}|{(i, 5, 'w'): 'wall' for i in range(1, 6)}
    low = dict(cells); low |= {(i, 5, 's'): f'grille{s}' for i, s in enumerate(('-shut', '-torn', '-shut', '-open', '-shut', '-torn'))}
    low |= {(0, 4, 'w'): 'portal', (0, 3, 'w'): 'break', (0, 2, 'w'): 'niche', (0, 1, 'w'): 'drain', (5, 3, 'e'): 'wall', (5, 2, 'e'): 'wall', (6, 3, 'w'): 'plain', (6, 2, 'w'): 'plain', (2, 1, 's'): 'niche', (4, 1, 's'): 'break', (5, 4, 'e'): 'wall', (3, 5, 'n'): 'break'}
    d.vaults("VVVVVV.\nVVVVVV.\nVWWWWVW\nVWWWWVW\nVVVVVVV\n.......", 0., low, wear=.6, seed=3, deep=2.4)
    up = dict(cells); up |= {(i, 5, 's'): f'grille{s}' for i, s in enumerate(('-shut', '-open', '-shut', '-shut', '-open', '-torn'))}
    up |= {(i, 1, 's'): 'wall' for i in range(6)}|{(i, 0, 'n'): 'wall' for i in range(6)}
    up |= {(0, 4, 'w'): 'door', (0, 2, 'w'): 'window', (0, 3, 'w'): 'wall', (5, 3, 'e'): 'wall', (5, 2, 'e'): 'wall', (6, 3, 'w'): 'wall', (6, 2, 'w'): 'wall', (1, 1, 's'): 'door', (1, 0, 'n'): 'door', (3, 1, 's'): 'door', (3, 0, 'n'): 'door',
           (2, 0, 'w'): 'door', (1, 0, 'e'): 'door', (2, 0, 'e'): 'wall', (3, 0, 'w'): 'wall', (0, 0, 'w'): 'window', (0, 0, 's'): 'niche', (4, 0, 's'): 'window', (5, 0, 'e'): 'window', (3, 0, 's'): 'wall', (2, 5, 'n'): 'window', (4, 5, 'n'): 'window', (0, 1, 'w'): 'break', (6, 4, 'e'): 'niche'}
    d.vaults("VVVVVV.\nVVVVVVV\nVOOOOVO\nVOOOOVO\nVVVVVV.\nVVVVVV.", UP, up, wear=.45, seed=5, caps={(2, 3): 1.05, (4, 1): .8, (1, 5): .7, (3, 2): .6})
    for z, y in ((UP, 3), (UP/2, 2)): d.put(vault.steps, (X(6), X(y), z), w=3.2, side=False)
    d.pool([(-2.0, 2.2), (X(6)+2, 2.2), (X(6)+2, X(5)+2), (-2.0, X(5)+2)], .26)
    # the marsh comes in
    for (i, j), z in (((2, 3), UP+3.75), ((4, 1), UP+3.7), ((1, 5), UP+3.6), ((3, 2), UP+3.7)): d.put(dress.roots, (X(i), X(j), z), .7*i, seed=i % 2, drop=[1.7, 2.1][i % 2], n=5, thick=.10, section='marsh')
    for at, yaw, s in (((-1.92, X(3), 0), math.pi/2, 0), ((-1.92, X(1), UP), math.pi/2, 1), ((X(4), 4.2-1.92, 0), math.pi, 1), ((X(3), X(5)+1.92, 0), 0, 0)): d.put(dress.wallroots, at, yaw, seed=s, n=6, section='marsh')
    for i, (at, m) in enumerate((((X(2)+.4, X(4)-.5, UP), 0), ((X(4)-.6, X(1)-.7, UP), 1), ((X(1)+.5, X(5)+.8, UP), 1), ((X(3)+.7, X(5)+1.0, 0), 0), ((-1.2, X(3), 0), 1), ((X(4), X(1)-1.1, 0), 0))): d.put(drift.spill, at, i*1.3, seed=m, section='marsh')
    for k, (x, y, z) in enumerate(((X(2)+.2, X(3)-1.3, UP+.15), (X(3)-.6, X(3)+.6, UP-.35), (X(1)+.9, X(2)+.4, UP-.1), (X(4)+.9, X(3)+1.0, UP+.2))): d.put(dress.cage, (x, y, z), k*1.1, seed=k % 2, shut=k != 2, high=round(UP+4.0-z, 2), section='fixed')
    for k, (x, y, z) in enumerate(((X(0), X(1)+.4, UP), (X(2)-.4, X(1)-.2, UP), (X(4), X(1)+.5, UP), (X(0)+.3, X(4)+.5, UP), (X(2), X(4)-.3, UP), (X(3)+.9, X(4)+.4, UP), (X(3)+.5, .9, UP), (X(4)+.5, -.6, UP), (X(5)-.2, .6, UP), (X(1), .6, UP))): d.put(dress.muck, (x, y, z), k*1.7, seed=k % 4, half=(1.3, .9), section='fallen')
    # what the army left
    for at, yaw, k in (((X(5)+.9, X(4)+1.95, UP), 0, 'riser'), ((X(0)-1.95, X(3)+.9, 0), math.pi/2, 'outfall'), ((X(3), X(1)-1.95, 0), math.pi, 'outfall'), ((X(5)+1.95, X(3), UP), -math.pi/2, 'run'), ((X(5)+1.95, X(2), UP), -math.pi/2, 'run'), ((-1.95, X(2), UP), math.pi/2, 'riser')): d.put(dress.pipe, at, yaw, kind=k, **({'long': 3.4} if k == 'run' else {}), section='fixed')
    [d.put(dress.pump, at, y_, section='fixed') for at, y_ in (((X(3)+1.3, X(1)+1.45, UP), math.pi), ((X(1)-1.3, X(4)-1.35, UP), 0.), ((X(4)-1.2, X(4)-1.35, UP), 0.))]; d.put(dress.armsrack, (X(0)-1.92, X(2)+.6, UP), math.pi/2, wide=1.5, section='fixed')
    for i, z in ((0, UP), (2, UP), (3, 0), (5, UP), (0, 0)): d.put(dress.shackles, (X(i)-1.92, X(5), z), math.pi/2, seed=i % 2, section='fixed')
    # the gallows crane over the water, that let down the carts
    m = Mesh(); from lite import craft, hoist
    a, b = np.array([X(1)+2.1, X(2)+2.1, UP+2.55]), np.array([X(3)+2.1, X(2)+2.1, UP+2.55]); craft.member(m, a-[.2, 0, 0], b+[.2, 0, 0], .30, .32, W, 'beam0', col=.75); [craft.member(m, p+[s*.1, 0, -1.3], p+[s*1.2, 0, -.12], .18, .18, W, 'beam1', col=.75) for p, s in ((a, 1), (b, -1))]
    c = (a+b)/2+[.4, 0, 0]; m.add(dark(lambda q: hoist.sheave(q, c-[0, 0, .42], (0, 1, 0), .22, .10, I, 'bar'))); [craft.member(m, c+[s*.0, q*.07, -.06], c+[0, q*.07, -.50], .05, .03, I, 'strap', arris=.002) for q in (-1, 1) for s in (1,)]; craft.rope(m, [c-[.17, 0, .42], c-[.17, 0, 5.4]], .02, F); hoist.hook(m, c-[.17, 0, 5.5], .11, .03, I, 'bar'); craft.rope(m, [c+[.17, 0, -.42], (X(5)-1.6, X(2)+2.0, UP+1.1)], .02, F); d.own('PrisonBeam', m, section='fixed')
    m = Mesh(); [craft.lashing(m, c+[q, 0, 0], (1, 0, 0), .32, .34, 6, .018, F) for q in (-.55, -.12, .30, .62)]; [craft.lashing(m, p+[s*.45, 0, -.45], (0, 0, 1), .22, .22, 4, .016, F) for p, s in ((a, 1), (b, -1))]; m.add(dark(lambda q: hoist.sheave(q, c+[-.17, 0, -4.2], (0, 1, 0), .15, .08, I, 'bar'))); [craft.member(m, c+[-.17, q*.06, -4.0], c+[-.17, q*.06, -4.42], .05, .02, I, 'strap', arris=.002) for q in (-1, 1)]; d.own('PrisonTackle', m, section='fixed')
    d.put(drift.winch, (X(5)-.75, X(2)+2.0, UP), -math.pi/2, w=1.1, section='fixed')
    # the old drift behind the cells, and the drain
    d.put(drift.portal, (-1.95, X(4), 0), math.pi/2, seed=1); d.put(drift.drift, (-BAY, X(4), 0), math.pi/2, kind='straight', seed=1); d.put(drift.drift, (-2*BAY, X(4), 0), math.pi/2, kind='end', seed=0)
    for k, x in enumerate((-2.9, -4.4, -5.9, -7.3)): d.put(drift.props, (x, X(4), 0), math.pi/2, state=('whole', 'cracked', 'whole', 'charred')[k], seed=k)
    d.put(drift.lagging, (-3.6, X(4), 0), math.pi/2, seed=1); d.put(drift.lagging, (-5.1, X(4), 0), math.pi/2, state='cracked', seed=0)
    d.put(drift.rails, (-BAY, X(4), 0), math.pi/2); d.put(drift.rails, (0, X(4), 0), math.pi/2, kind='broken'); d.put(drift.cart, (-3.7, X(4), .12), math.pi/2, fill='rock', section='fixed'); d.put(drift.fungus, (-5.9, X(4)+1.15, .2), 0, seed=1, section='marsh'); d.put(drift.fungus, (-8.6, X(4)-1.3, .2), math.pi, seed=0, section='marsh')
    d.put(cut.passage, (-BAY, X(1), 0), math.pi/2, kind='end', half=.62, high=1.05, mat='iwrock')
    # doors and gates
    leaf = lambda id, at, yaw, open_=0.: d.put(vault.leaf_wood, at, yaw+open_, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id=f'PrisonWard/{id}')
    leaf('to-yard', (-2.02, X(4)-.59, UP+.02), math.pi/2); leaf('office', (X(1)+.59, 2.1+.06, UP+.02), math.pi, -1.7); leaf('strongroom', (X(2)-2.1, -.59, UP+.02), math.pi/2); leaf('mess', (X(3)+.59, 2.1+.06, UP+.02), math.pi, -1.9)
    d.door('prison-yard', (-1.9, X(4), UP), 90, 'outside', 'DoorOak')
    # the wardens' rooms and the heirs' mess
    d.put(dress.keyboard, (X(0)-.2, 1.92, UP), 0, section='fixed'); d.put(dress.armsrack, (X(3)-1.95, 0, UP), math.pi/2, section='fixed'); d.put(dress.powder, (X(2)+.3, -1.92, UP), math.pi, wide=2.2, section='fixed'); d.put(dress.ledge, (X(2)-.3, 1.9, UP), 0, wide=1.6, section='fixed')
    d.put(dress.bunk, (X(5)+.6, 1.92, UP), 0, seed=1, section='fixed'); d.put(dress.pegrail, (X(3)+.05, -1.93, UP), math.pi, seed=1, wide=1.5, section='fixed'); d.put(dress.net, (X(5)-.1, -1.93, UP), math.pi, seed=0, wide=1.9, z=2.35, section='mending'); d.put(dress.pegrail, (X(4)+1.25, 1.93, UP), 0, seed=2, wide=.9, z=1.75, hang=7, section='fixed') if False else None; [d.put(dress.litter, (X(i), y, z), i*1., seed=i % 3, r=1.0, section='mending') for i, y, z in ((5, .9, UP), (0, X(5)+.5, UP), (2, X(5)+.6, UP), (4, X(5)+.5, UP))]
    d.reserve('counter', 'top', (X(2)-.3, 1.65, UP), 0, (1.6, .46, .92))
    # what the heirs have done with it: a plank way over the cistern, curtains, washing, nets
    d.own('WardBridge', dress.gangway((X(2)+1.1, X(1)+1.95, UP+.10), (X(2)+1.1, X(4)-1.95, UP+.10), 1.3, seed=7, rail=True, foot=UP-.9), section='mending')
    m = Mesh(); g = np.random.default_rng(8)
    for k, (a, b, n) in enumerate((((X(1)-1.75, X(3)+1.75, UP+2.6), (X(2)-2.2, X(3)-1.9, UP+2.4), 4), ((X(1)-1.7, X(4)+1.75, UP+2.65), (X(2)+1.7, X(4)+1.75, UP+2.6), 5))): dress.line(m, a, b, n, k+2)
    for k, (i, z, r) in enumerate(((1, UP, 'rust'), (4, UP, 'blue'), (3, 0, 'linen'))): x = X(i)-1.05; dress.cloth(m, (x-.60, X(5)-2.1-.10, z+2.05), (x+.52, X(5)-2.1-.10, z+2.05), 1.75, r, k)
    d.own('WardCloth', m, section='mending'); [d.put(dress.pads, (X(i), X(j), .262), i*1.1, seed=(i+j) % 3, section='marsh') for i, j in ((1, 2), (3, 3), (4, 2))]; d.put(dress.boughroot, (X(5)-.4, X(5)+1.95, 0), 0, seed=6, high=3.0, out=1.6, n=4, thick=.17, section='marsh')
    # light
    for id, at, yaw in (('west', (-1.93+.20, X(4)-2.1, UP+1.9), math.pi/2), ('north-1', (X(1)+2.1, X(5)-2.1-.36, UP+1.95), 0), ('north-3', (X(3)+2.1, X(5)-2.1-.36, UP+1.95), 0), ('north-5', (X(5)+1.75, X(4)-2.1, UP+1.95), -math.pi/2), ('east', (X(5)+1.75, X(3)-2.1, UP+1.95), -math.pi/2), ('south', (X(2)+2.1, X(1)-1.75, UP+1.95), math.pi), ('south-w', (-1.73, X(1)+2.1, UP+1.95), math.pi/2), ('south-e', (X(4)+2.1, X(1)-1.75, UP+1.95), math.pi), ('low-e', (X(5)+1.75, X(1)+2.1, 2.0), -math.pi/2), ('low-n', (X(2)+2.1, X(5)-2.46, 1.95), 0), ('low-w', (X(0)+2.1, X(5)-2.46, 1.95), 0), ('low-ne', (X(4)+2.1, X(5)-2.46, 1.95), 0), ('low-s', (X(1)+2.1, X(1)-1.75, 1.95), math.pi), ('low-s2', (X(3)+2.1, X(1)-1.75, 1.95), math.pi), ('mess-1', (X(3)+2.1, -1.75, UP+1.95), math.pi), ('mess-2', (X(4)+2.1, 1.75, UP+1.95), 0), ('office', (X(0)-1.73, -1.1, UP+1.95), math.pi/2), ('strong', (X(2)+1.75-3.0, -1.75, UP+1.9), math.pi)): d.lamp(id, at, yaw)
    d.glow((X(2), X(3), UP+3.5), (.70, .82, .74), 9., watts=52.); d.glow((X(3), X(2), UP+3.3), (.70, .82, .74), 8., watts=40.); d.glow((X(4), X(1), UP+3.4), (.70, .82, .76), 5.5, watts=30.); d.glow((X(1), X(5), UP+3.4), (.70, .82, .76), 5.5, watts=26.); d.fire('mess', 'brazier', (X(5)-.4, -.9, UP+.55), 1.0); d.reserve('mess-fire', 'fire', (X(5)-.4, -.9, UP), math.pi, (1.1, 1.1, .47)); d.fire('cart', 'candle', (-8.9, X(4)+.5, .55))
    # what each part is called
    b = lambda l, i0, j0, i1, j1, z, u, way='s': d.zone(l, (X(i0)-1.9, X(j0)-1.9, z), (X(i1)+1.9, X(j1)+1.9, z+3.3), u, way)
    b('A', 0, 0, 1, 0, UP, 'the warden\'s office', 'n'); b('B', 2, 0, 2, 0, UP, 'the wardens\' vault', 'w'); b('C', 3, 0, 5, 0, UP, 'the heirs\' mess', 'n'); b('D', 0, 1, 5, 1, UP, 'south gallery', 'e'); b('E', 0, 4, 5, 4, UP, 'north gallery', 'e'); [b('FGHIJK'[i], i, 5, i, 5, UP, f'cell {i+1}') for i in range(6)]; b('L', 0, 1, 5, 1, 0, 'the drowned walk', 'e'); b('M', 3, 5, 3, 5, 0, 'drowned cell'); d.zone('N', (-2*BAY-1.2, X(4)-1.2, 0), (-BAY-2.1, X(4)+1.2, 2.4), 'the way behind the cells', 'e')
    A = d.add; G = d.goods
    A('strongbox', 'strongbox', 'container', 'the raj-kaal alone has the key', True, put={'on': 'counter', 'where': [.75, .5]}, owner='the raj-kaal', contents='treasure', lock=4)
    G('vault-goods', {'on': 'counter'}, ['ingot silver', 'coin', 'food wine alto', 'gem garnet', 'ewer'], 'silver bars, coin and a stolen ewer', 'the raj-kaal', 'for sale', 'some')
    d.put(dress.firebasket, (X(5)-.4, -.9, UP), 0, high=.55, section='fixed')
    H = dict(held=held, owner='blackguard-heirs'); [d.stand(i_, pc_, (*q_, UP), t_, r_, w_, items=it_, **k_) for i_, pc_, q_, t_, r_, w_, it_, k_ in (('ledgers', 'wide tall book shelves', (-1.62, .35), math.pi/2, 'store', 'ledgers of the men who died here', ['book:A History of Blackrose Prison', 'book:Surfeit of Thieves', 'candle', 'book:Brief History of the Empire, v3', 'crock', 'book:Argonian Account, Book 2'], {}), ('clerk-rug', 'small rug', (.15, .05), .2, 'dressing', 'the one soft thing in the building', None, {}), ('clerk-seat', 'back bench', (.55, -1.52), math.pi, 'seat', 'for whoever is sent for', None, dict(user='whoever is sent for')), ('clerk-box', 'small chest', (-.75, -1.50), math.pi, 'store', 'what he has kept back', None, {}))]; sets.lay(d, 'A', 'office', 1, .7, user='the raj-kaal\'s clerk', **H); sets.lay(d, 'B', 'vault-store', 2, 1., **H); d.put(dress.messboard, (X(4)-.35, .22, UP), 0, long=3.9, section='fixed'); d.reserve('mess-table', 'top', (X(4)-1.35, .22, UP), 0, (1.85, .74, .775)); d.reserve('mess-table2', 'top', (X(4)+.65, .22, UP), 0, (1.85, .74, .775)); G('mess-supper2', {'on': 'mess-table2'}, ['food gourd', 'bowl', 'cheese', 'candle', 'bread', 'ale', 'bowl', 'bottle'], 'a gourd, bowls, a cheese and candle ends', 'the heirs', 'kitchen', 'full')
    G('mess-supper', {'on': 'mess-table'}, ['bread', 'bowl', 'ale', 'cheese', 'candle', 'meat', 'iron dagger', 'food wine bottle', 'bowl', 'food carrot', 'candle'], 'bread, bowls, ale, a cheese and candles in their own wax', 'the heirs', 'kitchen', 'full')
    d.shelf('mess-n', (X(4)-.2, 1.92, UP), 0, ['bowl', 'crock', 'ewer', 'bowl', 'food wine bottle', 'crock', 'bottle', 'bowl', 'candle', 'food gourd'], wide=1.7, high=1.35, boards=2, owner='the heirs'); d.shelf('mess-s', (X(4)+.3, -1.92, UP), math.pi, ['crock', 'bottle', 'cheese', 'bowl', 'candle', 'horn'], wide=1.5, high=1.5, owner='the heirs'); S_ = d.stand; S_('mess-sack', 'tied sack', (X(3)+1.1, -1.55, UP), math.pi, 'store', 'meal'); None
    A('mess-casks', 'wide barrel stand', 'store', 'ale off a Gideon cart', True, put={'against': 's', 'in': 'zone:C', 'along': .78}); A('mess-onions', 'drying elves ear', 'dressing', 'strung up out of the damp', put={'hung': 'n', 'in': 'zone:C', 'along': .42, 'height': 1.9}); [A(f'mess-hung{k}', pc_, 'dressing', w_, put={'hung': s_, 'in': 'zone:C', 'along': a_, 'height': h_}) for k, (pc_, s_, a_, h_, w_) in enumerate((('hanging meat', 's', .55, 1.75, 'smoked over the brazier'), ('drying frost mirriam', 'n', .50, 1.9, 'for the pot'), ('hanging fish', 's', .62, 1.75, 'out of the cistern, and nobody asks'), ('cloak pegs', 'n', .30, 1.6, 'cloaks that never dry')))]; A('mess-cloth', 'tapestry', 'dressing', 'robbed from a Blackrose merchant', put={'hung': 'e', 'in': 'zone:C', 'along': .75, 'height': 1.75})

    for k, (pc_, s_, a_, r_, w_) in enumerate((('stack of crates', 'n', 0.08, 'store', 'two weeks of flour, off three different carts'), ('tied sack', 'n', 0.16, 'store', 'meal'), ('dresser', 'n', 0.88, 'store', 'plates of three makes'), ('stack of small casks', 's', 0.18, 'store', 'ale'), ('deep basket', 's', 0.25, 'store', 'gourds'), ('stack of jars', 's', 0.70, 'store', 'oil and pickles'), ('wide basket', 'n', 0.96, 'store', 'peelings, for the eel pots'))): d.add(f'more-c-{k}', pc_, r_, w_, put={'against': s_, 'in': 'zone:C', 'along': a_}, **({'user': 'the heirs'} if r_ == 'seat' else {}))
    sets.lay(d, 'C', 'mess-more', 3, .10, user='the heirs', walls='nse', hang=0, **H)
    for i, z in enumerate('FGHIJK'): sets.lay(d, z, 'cell', i, .8, walls='new', **H)
    sets.lay(d, 'M', 'drowned', 1, 1.2, walls='new', **H); N2 = math.pi/2; O = 'the heirs'; S = d.stand
    S('watch-table', 'square table', (X(1)-.2, X(4)-.75, UP), .06, 'table', 'the watch sits where it can see the door', items=['coin', 'ale', 'candle', 'bread', 'bowl', 'iron dagger'], user=O); [d.add(f'watch-stool{k}', 'stool', 'seat', 'the watch', put={'at': 'watch-table', 'side': q, 'gap': .10}, user=O) for k, q in enumerate(('left', 'right', 'back'))]
    for id, pc, x, y, t, r, w, it in (('arms', 'weapon rack', X(0)-1.72, X(4)+1.15, N2, 'store', 'taken from the wardens, and kept', None), ('casks', 'stack of small casks', X(1)+2.1, X(4)-1.40, math.pi, 'store', 'landed last night', ['lantern', 'bottle']), ('crates', 'stack of crates', X(2)+.9, X(4)-1.42, math.pi, 'store', 'off a cart that took the wrong road', ['bread', 'cheese']), ('jars', 'stack of jars', X(2)+2.2, X(4)-1.45, math.pi, 'store', 'oil for the lamps', None), ('mend', 'mending seat', X(3)+.9, X(4)-1.25, math.pi, 'seat', 'nets are mended where the light is', None), ('basket', 'net basket', X(3)+1.7, X(4)-1.30, 0., 'store', 'nets', None), ('bench', 'work table', X(4)+.2, X(4)-1.15, math.pi, 'table', 'somebody makes fish traps here', ['hammer', 'chisel', 'nail', 'candle', 'basket']), ('barrel', 'store barrel', X(4)+1.5, X(4)-1.30, math.pi, 'store', 'rainwater from the hole in the vault', None),
                                    ('s-bench', 'narrow workbench', X(0)+.9, X(1)-1.55, math.pi, 'table', 'arrows are fletched here', ['saw', 'hammer', 'candle', 'nail']), ('s-cloth', 'cloth rack', X(2)+1.05, X(1)-1.5, math.pi, 'store', 'the outlaws\' own weaving', None), ('s-loom', 'loom', X(2)-.55, X(1)-1.38, math.pi, 'store', 'it was built in here and will never go out by the door', None), ('s-fish', 'drying line between posts', X(4)-.2, X(1)-1.45, math.pi, 'store', 'eel and perch, drying', None), ('s-chest', 'household chest', X(5)+.9, X(1)-1.5, math.pi, 'store', 'an old woman\'s', None), ('s-seat', 'back bench', X(5)-.6, X(1)-1.5, math.pi, 'seat', 'where the old sit', None), ('s-net', 'rope and net on a post', X(4)+1.2, X(1)-1.6, math.pi, 'store', 'for the cistern, which has eels in it', None)): S(id, pc, (x, y, UP), t, r, w, items=it, **({'user': O} if r in ('table', 'seat') else {}))
    sets.lay(d, 'D', 'yard', 4, .5, walls='we', **H); sets.lay(d, 'E', 'yard', 5, .0, walls='e', **H); sets.lay(d, 'L', 'drowned', 2, .9, walls='sew', **H)
    A('hoard', 'household chest', 'container', 'the prisoner who dug here never came back for it', True, put={'against': 'w', 'in': 'zone:N', 'along': .5}, owner='free', contents='treasure', lock=0); G('hoard-things', {'against': 'n', 'in': 'zone:N', 'along': .4}, ['boot#3', 'hammer', 'candle', 'lockpick', 'bowl'], 'a boot, a hammer, a candle end and a lockpick', 'free', 'tools', 'some', wide=.9)
    d.leave('walk', 'zone:L', 'the lower walk lies under a hand of water and nothing is stored in it'); d.leave('galleries', 'zone:E', 'the way round the cistern is the way everybody goes')
    return d


MOUND = ((6.6, -4.2, 4.6),)
def shape(X, Y):
    """Mud that the walls have sunk in, most of it a hand under the water; a causeway to the south and one dry bank by the gate."""
    r = np.hypot(X*.80, (Y-6)*.95); z = -1.9+1.45*np.clip((25-r)/9, 0, 1); c = np.clip((3.0-np.abs(X))/1.3, 0, 1)*(Y < 4)*(1-.9*np.clip(1.6-np.abs(Y+12.0), 0, 1)); z = np.maximum(z, -1.9+2.2*c)
    for x, y, q in MOUND: z = np.maximum(z, -1.9+2.32*np.clip((q+1.6-np.hypot(X-x, (Y-y)*1.15))/1.8, 0, 1))
    return z+.09*np.sin(X*.7+1)*np.sin(Y*.6)*(np.abs(X) > 3.5)


def gate():
    d = Space('prison-gate', 'The prison gate', 'ring', 'blackguard-heirs', 'the heirs\' watch at the gate, who will take a toll or a fight', outside=True); T = tower; Z = .42; g = np.random.default_rng(4)
    # the curtain between two bastions, the gate in its middle
    for i, k, b in ((-2, 'slits', 0), (-1, 'slits', 0), (0, 'gate', 0), (1, 'slits', 0), (2, 'arch', 1)): d.put(T.fortwall, (i*BAY, 0, Z), kind=k, broken=bool(b), high=6.6, seed=abs(i), **({'lift': 2.15} if k == 'gate' else {}))
    for x in (-1.5, -.5, .5, 1.5): d.put(T.buttress, (x*BAY, 0, Z), seed=int(abs(x)), high=5.4)
    d.put(vault.face, (0, 1.62, Z), kind='door', seed=0); d.put(vault.floor, (0, .2, Z-.02), seed=1)
    d.put(vault.leaf_wood, (-.59, 1.62-.12, Z+.02), 0, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id='prison-gate/prison-yard'); d.door('prison-yard', (0, 1.45, Z), 180, 'PrisonWard', 'ARGWrkDoorOak')
    W_ = (-3.35*BAY, 2.2); E = (3.35*BAY, 2.6); r = 5.6; SA = -2.05
    for z, s, c in ((Z-1.6, 1, None), (Z+2.6, 2, None), (Z+6.8, 3, 'battled')): d.put(T.drum, (*W_, z), .6, seed=s, slits=4, r=round(r*(1-.015*s), 3), crown=c, foot=1.6 if s == 1 else -9.)
    for z, s, c, q, sp in ((Z-1.6, 4, None, 5.6, (SA, .30, 1.05)), (Z+2.6, 5, None, 5.5, (SA, 1.05, 2.0)), (Z+6.8, 8, 'broken', 5.4, (SA, 2.0, 4.6))): d.put(T.drum, (*E, z), 0., seed=s, slits=4, r=q, crown=c, split=sp, foot=1.6 if s == 4 else -9.)
    for z, s, c in ((Z-1.6, 6, None), (Z+2.6, 7, None), (Z+6.8, 8, None), (Z+11., 9, None), (Z+15.2, 11, 'broken')): d.put(T.drum, (0, 15.5, z), .3*s, seed=s, slits=5, r=round(8.4*(1-.012*(s-6)), 3), crown=c)
    d.put(T.gallery, (0, 15.5, Z+12.4), 0., r=8.05, a0=-2.75, a1=-.62, seed=3, hoist_=-.75, rope=7., section='mending'); d.put(T.gallery, (*W_, Z+7.6), 0., r=5.42, a0=-1.35, a1=-.20, seed=4, wide=1.1, section='mending')
    # the split bastion: floors that show, boards and reed across the gap, and what has come out of it
    for i, (z, w, k) in enumerate(((Z+2.5, 6.6, 1), (Z+5.6, 6.2, 2), (Z+8.6, 5.4, 3))): d.put(cut.wedged, (E[0]+.2*i, E[1]+.3*i, z), .5+.35*i, w=w, d=round(w-.6*i, 2), seed=k, section='mending')
    P = lambda a, q, z: np.array([E[0]+q*math.cos(a), E[1]+q*math.sin(a), z]); m = Mesh()
    for i, (z, w) in enumerate(((2.3, .20), (2.75, .24), (3.3, .22), (4.6, .30), (5.0, .34), (5.5, .33), (7.6, .52), (8.05, .55))): craft.member(m, P(SA-w-.05, 5.64, Z+z+g.uniform(-.12, .12)), P(SA+w+.05, 5.64, Z+z+g.uniform(-.12, .12)), .05, .26, W, f'board{i % 4}', seed=i, col=g.uniform(.65, 1.05), up=(0, 0, 1))
    for k, (z0, z1, w) in enumerate(((3.9, 6.9, .62), (6.7, 9.9, .98), (9.5, 11.2, 1.05))):          # reed in bundles between poles that are let into the stone, each storey lapped over the one below
        q_ = 5.72-.05*k; A = np.linspace(SA-w, SA+w, 4+k); [works.pole(m, P(a, q_+.10, Z+z0-.35), P(a+.01, q_+.06, Z+z1+g.uniform(.1, .6)), .065, W, col=.7, seed=i+k*7) for i, a in enumerate(A)]
        for i, (a, b) in enumerate(zip(A, A[1:])):
            if (k, i) == (1, 2): continue                               # one has gone, and shows the floor behind
            cover.reed_wall(m, tuple(P(a-.012, q_, 0)[:2]), tuple(P(b+.012, q_, 0)[:2]), Z+z0+g.uniform(-.15, .1), z1-z0+g.uniform(-.35, .25), F, seed=i+k*5, lean=g.uniform(-.03, .05), col=g.uniform(.72, 1.0), ragged=.22)
        for z in (z0+.35, (z0+z1)/2, z1-.3): [works.pole(m, P(a-.03, q_+.16, Z+z+g.uniform(-.05, .05)), P(b+.03, q_+.16, Z+z+g.uniform(-.05, .05)), .045, W, col=.78, seed=int(z*9)) for a, b in zip(A, A[1:])]; [craft.bind(m, P(a, q_+.12, Z+z), (0, 0, 1), .075, 3, F) for a in A]
    for i, a in enumerate(np.linspace(SA-.95, SA+.55, 5)): p, q = P(a, 5.2, 0)[:2], P(a+.36, 5.2, 0)[:2]; cover.reed_wall(m, tuple(p), tuple(q), Z+8.9+.3*(i % 2), 1.6+.4*(i % 3), F, seed=i, lean=.03*(i % 2)) if abs(a-SA) > .8 else None
    d.own('PrisonReed', m, section='mending'); d.put(dress.boughroot, P(SA, 5.55, -.2), SA+math.pi/2, seed=3, high=4.6, out=3.0, n=7, thick=.32, section='marsh'); None
    # causeway: one bay has gone into the water and is bridged
    for j in range(1, 6):
        if j == 3: continue
        d.put(vault.floor, (0, -BAY*j+1.0, Z+.10-.03*j), seed=j % 2, wear=.8, sunk=.10 if j in (2, 4) else 0.)
        for s in (-1, 1):
            if (j, s) not in ((2, 1), (5, -1), (4, 1)): d.put(vault.edge, (s*BAY/2, -BAY*j+1.0, Z+.14-.03*j), s*math.pi/2, seed=j % 3, rail=False, section='causeway')
    [vault.block(m_, (x, y, z), (w_, l_, .16), 'iwflag', .03, a_, .8+.1*(i % 3), '', .05, i) for m_ in (d.own('PrisonFallen', Mesh(), section='causeway'),) for i, (x, y, z, w_, l_, a_) in enumerate(((-1.3, -10.6, .10, 1.0, .8, .3), (.9, -10.2, .16, .9, 1.1, -.2), (1.4, -11.8, -.06, 1.1, .8, .7), (-1.0, -12.4, .02, 1.2, .9, -.5), (-.1, -13.5, .22, 1., .7, .1), (1.2, -13.4, .20, .8, .9, .5), (-1.7, -13.6, .12, .7, .9, 1.), (2.5, -9.0, -.10, 1.1, .7, .8), (-2.6, -10.0, -.05, .9, .8, 1.3), (2.9, -12.6, -.12, 1.2, .8, .2), (-2.8, -12.0, -.10, 1., .9, 2.), (2.6, -7.2, .0, .8, .6, .5), (-2.5, -7.4, -.02, .9, .6, 1.9), (3.1, -10.6, -.10, .7, .6, 1.2)))]; d.own('PrisonMud', land.yard(lambda x, y: shape(x, y)+.02, (2.0, -10.4), (13.2, .6), 3, col=(.40, .35, .28), wet=.8), section='ground'); [d.put(dress.muck, (x, y, Z+.02-.0), k*1.3, seed=k % 4, half=(1.1, .8), straw=30, chip='iwstone', section='fallen') for k, (x, y) in enumerate(((.4, -3.4), (-.7, -6.6), (.6, -8.4), (-.3, -16.2)))]; d.own('PrisonBridge', dress.gangway((-.75, -14.0, Z-.02), (-.45, -9.2, Z+.03), 1.05, seed=4, rail=False, foot=-2.), section='causeway'); d.put(drift.spill, (2.5, -10.4, -.25), .5, seed=1); d.put(drift.spill, (-2.3, -13.0, -.35), 1.5, seed=0); d.put(drift.fall, (E[0]-6.2, E[1]-7.0, -.4), .4, seed=2, section='fallen'); d.put(drift.spill, (E[0]-7.9, E[1]-5.0, -.2), 1.4, seed=0)
    # light, landings, boats
    d.lamp('gate-0', (-1.85, -.10, Z+2.35))
    d.lamp('causeway-1', (-2.3, -8.7, .30), -math.pi/2, hang='post', high=2.7); d.lamp('causeway-2', (2.3, -17.4, .22), math.pi/2, hang='post', high=2.7)
    def basket(id, x, y, z, h=1.15): d.put(dress.firebasket, (x, y, z), high=h, section='fixed'); d.fires.append(dict(id=id, kind='brazier', at=[x, y, z+h], width=.7, light=True, fixture='built in', high_up=True))
    basket('top-w', W_[0]+3.6, W_[1]-3.2, Z+11.0); basket('top-w2', W_[0]-1.0, W_[1]-4.7, Z+11.0); basket('top-drum', 0+8.65*math.cos(-1.45), 15.5+8.65*math.sin(-1.45), Z+12.45); basket('gate-fire', -3.5, .75, Z+6.6, .9)
    d.own('PrisonJetty', works.jetty([(-2.6, -8.0), (-8.6, -8.4)], 1.7, W, F, z=.35, water=-.3, foot=-2.2, start=True), section='landing')
    for i, (x, y, a, k, L) in enumerate(((-8.3, -10.6, .25, 'lapped', 4.6), (-5.2, -11.0, .05, 'smooth', 4.0), (5.6, -12.2, 1.3, 'lapped', 4.4))): d.own(f'PrisonBoat{i}', works.boat(L, 1.3, .5, W, k, F, seed=i), (x, y, -.38), a, section='landing')
    for i, (x, y, a) in enumerate(((-6.3, -.12, 0), (6.3, -.12, 0))): d.put(dress.shackles, (x, y, Z+.2), a, seed=i, section='fixed')
    d.pool([(-78, -78), (78, -78), (78, 78), (-78, 78)], -.3)
    # the marsh on the walls and on the water
    S = d.shell()
    for i, (at, out, w_, h) in enumerate((((-8.6, -.05, Z-.6), (0, -1, 0), 3.4, 6.2), ((7.0, -.05, Z), (0, -1, 0), 2.6, 3.6), ((3.4, .0, Z+6.6), (0, -1, 0), 3.4, -3.0), ((-3.9, .0, Z+6.6), (0, -1, 0), 3., -2.4), ((E[0]+3.2, E[1]-4.6, Z-.6), (.57, -.82, 0), 3.2, 5.4), ((W_[0]+3.2, W_[1]-4.6, Z-.6), (.57, -.82, 0), 3.4, 7.), ((W_[0]-2.0, W_[1]-5.2, Z+8.), (-.36, -.93, 0), 3., -3.4))): d.own(f'PrisonCreeper{i}', dress.creeper(S, at, out, w_, h, seed=i), section='green')
    for i, x in enumerate((-7.4, .8, 4.6)): d.put(dress.reeds, (x, .8, Z+6.55), seed=i, section='green')
    for i, a in enumerate((3.4, 4.9, 5.7, .4)): d.put(dress.reeds, P(a, 4.9, Z+8.4), a+1.57, seed=i % 3, section='green')
    for i, (x, y) in enumerate(((-12, -9), (9.5, -10), (13.5, -8), (-6, -16), (6.5, -18), (19, -6), (-19, -3), (-14, -20), (15, -19))): d.put(dress.pads, (x, y, -.3), i*1.3, seed=i % 3, section='green')
    m = Mesh(); A_, B_ = np.array([W_[0]+4.6, W_[1]-3.0, Z+7.6]), np.array([-4.2, .2, Z+7.8]); C_ = np.array([4.4, .2, Z+7.8]); D_ = P(-2.75, 5.3, Z+8.8); works.pole(m, (-4.2, .4, Z+6.3), (-4.2, .4, Z+8.1), .06, W, col=.7); works.pole(m, (4.4, .4, Z+6.3), (4.4, .4, Z+8.1), .06, W, col=.7)
    dress.line(m, A_, B_, 6, 1, .35, (.6, 1.1), (.5, 1.0)); dress.line(m, B_, C_, 8, 2, .35, (.6, 1.1), (.5, 1.)); dress.line(m, C_, D_, 4, 3, .35, (.6, 1.1), (.5, 1.))
    d.own('PrisonWashing', m, section='mending')
    d.zone('A', (3.6, -7.0, Z), (9.2, -1.6, Z+3), 'before the gate', 'w')
    sets.camp(d, 'A', (6.4, -4.4, Z), 3, 'blackguard-heirs', held, shelter=(-.2, 2.3, 0.)); d.fire('watch', 'hearth', (6.4, -4.4, Z+.06), 1.0); d.add('fish', 'fish frame', 'store', 'perch and eel from under the walls', put={'against': 'e', 'in': 'zone:A', 'along': .8})
    land.snags(d, shape, 34, -.3, 40, 4, SCENE['views'], ((-3, -30, 3, 0, 1.), (-24, -4, 24, 28, 0)))
    land.green(d, shape, 80, 40, 5, views=SCENE['views'], clear=((-3, -30, 3, 0, .5),), wet=(-.75, .42), min_r=6., kinds=('fern', 'leafy', 'reed', 'reed', 'shrub')); d.shape = shape
    land.wood(d, shape, [(-10, 31), (-15.5, 27), (10, 31.5), (16, 27.5), (-22, 12), (23, 9), (-5, 36), (4, 37), (-11, -23), (11.5, -24), (-23, -12), (22.5, -11.5), *land.ring_of_trees(46, 27, 74, 5, lambda x, y: not (abs(x) < 10 and y < 0) and math.hypot(x, y-12) > 25, 4.6)], 5, views=SCENE['views'])
    d.dim('the next light stands too near for a second one', 'gate-fire', 'top-w2')
    return d


SCENE = dict(id='drowned-prison', title='The drowned prison', outside=gate, rooms=[ward], hour='dusk', review=True, start=(0, -19, 0), radius=36,
             line='An Imperial prison stands in the swamp with its lower cells under water, and the descendants of its prisoners live on the floors that are still dry.',
             views=[('along the causeway', None, (1.2, -21, 2.0), (-1., 4, 5.5), 26), ('from the landing', None, (-15, -15, 1.7), (3, 2, 5.5), 26), ('the split tower from the water', None, (20.5, -16, 1.3), (9, 4, 5.6), 24), ('from the ward\'s door', 'PrisonWard', (-1.35, 15.35, 5.95), (9, 17.2, 5.2), 18), ('over the cistern', 'PrisonWard', (12.9, 5.55, 6.1), (6.4, 19.2, 3.3), 17), ('the lower walk', 'PrisonWard', (21.0, 3.6, 1.75), (2, 8.5, 2.2), 20), ('the heirs\' mess', 'PrisonWard', (11.3, -.75, 5.9), (19.5, .35, 4.85), 19), ('the warden\'s office', 'PrisonWard', (4.9, .9, 5.95), (-1.2, -1.0, 5.0), 19), ('the way behind the cells', 'PrisonWard', (-2.6, 16.3, 1.65), (-9.4, 17.0, .9), 20)],
             stands_for=['blackrose-prison', 'rainbreaker-keep', 'imperial-ruin-14-m109', 'imperial-ruin-22-m105', 'imperial-ruin-m23-m103', 'outpost-23-m64'])
