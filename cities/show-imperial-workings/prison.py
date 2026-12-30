"""The drowned prison: two floors of cells round a flooded cistern, the wardens' rooms, and the split bastion over them."""
import math
import numpy as np
from scenekit import Dig, Mesh, Space, held
import cut, dress, drift, land, sets, tower, vault                                              # noqa: F401
from looks import BAY, F, I, W
from lite import cover, works
UP = BAY; X = lambda i: i*BAY
DRAIN = 2.0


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
    for (i, j), z in (((2, 3), UP+3.75), ((4, 1), UP+3.7), ((1, 5), UP+3.6), ((3, 2), UP+3.7)): d.put(dress.roots, (X(i), X(j), z), .7*i, seed=i % 2, drop=[2.6, 3.4][i % 2], n=8, thick=.11, section='marsh')
    for at, yaw, s in (((-1.92, X(3), 0), math.pi/2, 0), ((-1.92, X(1), UP), math.pi/2, 1), ((X(4), 4.2-1.92, 0), math.pi, 1), ((X(3), X(5)+1.92, 0), 0, 0)): d.put(dress.wallroots, at, yaw, seed=s, n=6, section='marsh')
    for i, (at, m) in enumerate((((X(2)+.4, X(4)-.5, UP), 0), ((X(4)-.6, X(1)-.7, UP), 1), ((X(1)+.5, X(5)+.8, UP), 1), ((X(3)+.7, X(5)+1.0, 0), 0), ((-1.2, X(3), 0), 1), ((X(4), X(1)-1.1, 0), 0))): d.put(drift.spill, at, i*1.3, seed=m, section='marsh')
    # what the army left
    for at, yaw, k in (((X(5)+.9, X(4)+1.95, UP), 0, 'riser'), ((X(0)-1.95, X(3)+.9, 0), math.pi/2, 'outfall'), ((X(3), X(1)-1.95, 0), math.pi, 'outfall'), ((X(5)+1.95, X(3), UP), -math.pi/2, 'run'), ((X(5)+1.95, X(2), UP), -math.pi/2, 'run'), ((-1.95, X(2), UP), math.pi/2, 'riser')): d.put(dress.pipe, at, yaw, kind=k, **({'long': 3.4} if k == 'run' else {}), section='fixed')
    d.put(dress.pump, (X(3)+1.3, X(1)+1.45, UP), math.pi, section='fixed')
    for i, z in ((0, UP), (2, UP), (3, 0), (5, UP), (0, 0)): d.put(dress.shackles, (X(i)-1.92, X(5), z), math.pi/2, seed=i % 2, section='fixed')
    # the gallows crane over the water, that let down the carts
    m = Mesh(); from lite import craft, hoist
    a, b = np.array([X(1)+2.1, X(2)+2.1, UP+2.55]), np.array([X(3)+2.1, X(2)+2.1, UP+2.55]); craft.member(m, a-[.2, 0, 0], b+[.2, 0, 0], .30, .32, W, 'beam0', col=.75); [craft.member(m, p+[s*.1, 0, -1.3], p+[s*1.2, 0, -.12], .18, .18, W, 'beam1', col=.75) for p, s in ((a, 1), (b, -1))]
    c = (a+b)/2+[.4, 0, 0]; hoist.sheave(m, c-[0, 0, .42], (0, 1, 0), .17, .08, I, 'bar'); [craft.member(m, c+[s*.0, q*.07, -.06], c+[0, q*.07, -.50], .05, .03, I, 'strap', arris=.002) for q in (-1, 1) for s in (1,)]; craft.rope(m, [c-[.17, 0, .42], c-[.17, 0, 5.4]], .02, F); hoist.hook(m, c-[.17, 0, 5.5], .11, .03, I, 'bar'); craft.rope(m, [c+[.17, 0, -.42], (X(5)-1.6, X(2)+2.0, UP+1.1)], .02, F); d.own('PrisonBeam', m, section='fixed')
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
    d.put(dress.bunk, (X(4)-.6, 1.92, UP), 0, section='fixed'); d.put(dress.bunk, (X(5)+.6, 1.92, UP), 0, seed=1, section='fixed')
    d.reserve('counter', 'top', (X(2)-.3, 1.65, UP), 0, (1.6, .46, .92))
    # light
    for id, at, yaw in (('west', (-1.93+.20, X(4)-2.1, UP+1.9), math.pi/2), ('north-1', (X(1)+2.1, X(5)-2.1-.36, UP+1.95), 0), ('north-3', (X(3)+2.1, X(5)-2.1-.36, UP+1.95), 0), ('east', (X(5)+1.75, X(3)-2.1, UP+1.95), -math.pi/2), ('south', (X(2)+2.1, X(1)-1.75, UP+1.95), math.pi), ('south-w', (-1.73, X(1)+2.1, UP+1.95), math.pi/2), ('low-e', (X(5)+1.75, X(1)+2.1, 2.0), -math.pi/2), ('low-n', (X(2)+2.1, X(5)-2.46, 1.95), 0), ('low-w', (X(0)+2.1, X(5)-2.46, 1.95), 0), ('mess-1', (X(3)+2.1, -1.75, UP+1.95), math.pi), ('office', (X(0)+2.1, 1.75, UP+1.95), 0), ('strong', (X(2)+1.75-3.0, -1.75, UP+1.9), math.pi)): d.lamp(id, at, yaw)
    d.glow((X(2), X(3), UP+3.9), (.60, .78, .72), 7., watts=190.); d.glow((X(3), X(2), UP+3.6), (.60, .78, .72), 6., watts=80.); d.glow((X(4), X(1), UP+3.6), (.62, .78, .74), 4.5, watts=50.); d.fire('mess', 'brazier', (X(4)+1.0, -.75, UP+.475), 1.0, fixture='held brazier'); d.fire('cart', 'candle', (-8.9, X(4)+.5, .55))
    # what each part is called
    b = lambda l, i0, j0, i1, j1, z, u, way='s': d.zone(l, (X(i0)-1.9, X(j0)-1.9, z), (X(i1)+1.9, X(j1)+1.9, z+3.3), u, way)
    b('A', 0, 0, 1, 0, UP, 'the warden\'s office', 'n'); b('B', 2, 0, 2, 0, UP, 'the wardens\' vault', 'w'); b('C', 3, 0, 5, 0, UP, 'the heirs\' mess', 'n'); b('D', 0, 1, 5, 1, UP, 'south gallery', 'e'); b('E', 0, 4, 5, 4, UP, 'north gallery', 'e'); [b('FGHIJK'[i], i, 5, i, 5, UP, f'cell {i+1}') for i in range(6)]; b('L', 0, 1, 5, 1, 0, 'the drowned walk', 'e'); b('M', 3, 5, 3, 5, 0, 'drowned cell'); d.zone('N', (-2*BAY-1.2, X(4)-1.2, 0), (-BAY-2.1, X(4)+1.2, 2.4), 'the way behind the cells', 'e')
    A = d.add; G = d.goods
    A('strongbox', 'strongbox', 'container', 'the raj-kaal alone has the key', True, put={'on': 'counter', 'where': [.75, .5]}, owner='the raj-kaal', contents='treasure', lock=4)
    G('vault-goods', {'on': 'counter'}, ['ingot silver', 'coin', 'food wine alto', 'gem garnet', 'ewer'], 'silver bars, coin and a stolen ewer', 'the raj-kaal', 'for sale', 'some')
    H = dict(held=held, owner='blackguard-heirs'); sets.lay(d, 'A', 'office', 1, 1., user='the raj-kaal\'s clerk', **H); sets.lay(d, 'B', 'vault-store', 2, 1., **H); sets.lay(d, 'C', 'mess', 3, 1., user='the heirs', walls='nse', **H)
    for i, z in enumerate('FGHIJK'): sets.lay(d, z, 'cell', i, .8, walls='new', **H)
    sets.lay(d, 'M', 'drowned', 1, 1.2, walls='new', **H); sets.lay(d, 'D', 'yard', 4, 1.25, walls='swe', **H); sets.lay(d, 'E', 'yard', 5, .8, walls='ew', **H); sets.lay(d, 'L', 'drowned', 2, .9, walls='sew', **H)
    A('hoard', 'household chest', 'container', 'the prisoner who dug here never came back for it', True, put={'against': 'w', 'in': 'zone:N', 'along': .5}, owner='free', contents='treasure', lock=0); G('hoard-things', {'against': 'n', 'in': 'zone:N', 'along': .4}, ['boot#3', 'hammer', 'candle', 'lockpick', 'bowl'], 'a boot, a hammer, a candle end and a lockpick', 'free', 'tools', 'some', wide=.9)
    d.leave('walk', 'zone:L', 'the lower walk lies under a hand of water and nothing is stored in it'); d.leave('galleries', 'zone:E', 'the way round the cistern is the way everybody goes')
    return d
