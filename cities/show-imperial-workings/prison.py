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
    d.glow((X(2), X(3), UP+3.9), (.60, .78, .72), 7., watts=190.); d.glow((X(3), X(2), UP+3.6), (.60, .78, .72), 6., watts=80.); d.glow((X(4), X(1), UP+3.6), (.62, .78, .74), 4.5, watts=50.); d.fire('mess', 'brazier', (X(5)-.4, -.9, UP+.475), 1.0, fixture='held brazier'); d.reserve('mess-fire', 'fire', (X(5)-.4, -.9, UP), 0, (1.1, 1.1, .47)); d.fire('cart', 'candle', (-8.9, X(4)+.5, .55))
    # what each part is called
    b = lambda l, i0, j0, i1, j1, z, u, way='s': d.zone(l, (X(i0)-1.9, X(j0)-1.9, z), (X(i1)+1.9, X(j1)+1.9, z+3.3), u, way)
    b('A', 0, 0, 1, 0, UP, 'the warden\'s office', 'n'); b('B', 2, 0, 2, 0, UP, 'the wardens\' vault', 'w'); b('C', 3, 0, 5, 0, UP, 'the heirs\' mess', 'n'); b('D', 0, 1, 5, 1, UP, 'south gallery', 'e'); b('E', 0, 4, 5, 4, UP, 'north gallery', 'e'); [b('FGHIJK'[i], i, 5, i, 5, UP, f'cell {i+1}') for i in range(6)]; b('L', 0, 1, 5, 1, 0, 'the drowned walk', 'e'); b('M', 3, 5, 3, 5, 0, 'drowned cell'); d.zone('N', (-2*BAY-1.2, X(4)-1.2, 0), (-BAY-2.1, X(4)+1.2, 2.4), 'the way behind the cells', 'e')
    A = d.add; G = d.goods
    A('strongbox', 'strongbox', 'container', 'the raj-kaal alone has the key', True, put={'on': 'counter', 'where': [.75, .5]}, owner='the raj-kaal', contents='treasure', lock=4)
    G('vault-goods', {'on': 'counter'}, ['ingot silver', 'coin', 'food wine alto', 'gem garnet', 'ewer'], 'silver bars, coin and a stolen ewer', 'the raj-kaal', 'for sale', 'some')
    A('mess-brazier', 'brazier', 'dressing', 'the one warm place on the floor', True, put={'fills': 'mess-fire'})
    H = dict(held=held, owner='blackguard-heirs'); sets.lay(d, 'A', 'office', 1, 1., user='the raj-kaal\'s clerk', **H); sets.lay(d, 'B', 'vault-store', 2, 1., **H); sets.lay(d, 'C', 'mess', 3, 1., user='the heirs', walls='nse', **H)
    for i, z in enumerate('FGHIJK'): sets.lay(d, z, 'cell', i, .8, walls='new', **H)
    sets.lay(d, 'M', 'drowned', 1, 1.2, walls='new', **H); sets.lay(d, 'D', 'yard', 4, 1.25, walls='swe', **H); sets.lay(d, 'E', 'yard', 5, .8, walls='ew', **H); sets.lay(d, 'L', 'drowned', 2, .9, walls='sew', **H)
    A('hoard', 'household chest', 'container', 'the prisoner who dug here never came back for it', True, put={'against': 'w', 'in': 'zone:N', 'along': .5}, owner='free', contents='treasure', lock=0); G('hoard-things', {'against': 'n', 'in': 'zone:N', 'along': .4}, ['boot#3', 'hammer', 'candle', 'lockpick', 'bowl'], 'a boot, a hammer, a candle end and a lockpick', 'free', 'tools', 'some', wide=.9)
    d.leave('walk', 'zone:L', 'the lower walk lies under a hand of water and nothing is stored in it'); d.leave('galleries', 'zone:E', 'the way round the cistern is the way everybody goes')
    return d


def shape(X, Y):
    """An island of mud under the walls, a causeway to the south, water round it."""
    r = np.hypot(X*.80, (Y-6)*.95); z = -1.7+2.15*np.clip((23-r)/9, 0, 1); c = np.clip((3.3-np.abs(X))/1.5, 0, 1)*(Y < 4); z = np.maximum(z, -1.7+1.98*c); return z+.10*np.sin(X*.7+1)*np.sin(Y*.6)*(np.abs(X) > 3.5)


def gate():
    d = Space('prison-gate', 'The prison gate', 'ring', 'blackguard-heirs', 'the heirs\' watch at the gate, who will take a toll or a fight', outside=True); T = tower; Z = .42
    # the curtain between two bastions, the gate in its middle
    for i, k, b in ((-2, 'slits', 0), (-1, 'slits', 0), (0, 'gate', 0), (1, 'slits', 0), (2, 'arch', 1)): d.put(T.fortwall, (i*BAY, 0, Z), kind=k, broken=bool(b), high=6.6, seed=abs(i), **({'lift': 2.15} if k == 'gate' else {}))
    for x in (-1.5, -.5, .5, 1.5): d.put(T.buttress, (x*BAY, 0, Z), seed=int(abs(x)), high=5.4)
    d.put(vault.face, (0, 1.62, Z), kind='door', seed=0); d.put(vault.floor, (0, .2, Z-.02), seed=1)
    d.put(vault.leaf_wood, (-.59, 1.62-.12, Z+.02), 0, w=1.18, h=2.12, head=.6, name='DoorOak', section='door', id='prison-gate/prison-yard'); d.door('prison-yard', (0, 1.45, Z), 180, 'PrisonWard', 'ARGWrkDoorOak')
    W_ = (-3.35*BAY, 2.2); E = (3.35*BAY, 2.6); r = 5.6
    for z, s, c in ((Z-1.6, 1, None), (Z+2.6, 2, None), (Z+6.8, 3, 'battled')): d.put(T.drum, (*W_, z), .6, seed=s, slits=4, r=round(r*(1-.015*s), 3), crown=c, foot=1.6 if s == 1 else -9.)
    d.put(T.drum, (*E, Z-1.6), .2, seed=4, slits=4, r=r); d.put(T.drum, (*E, Z+2.6), 2.4, seed=5, slits=4, r=5.5, crown='broken')
    for z, s, c in ((Z-1.6, 6, None), (Z+2.6, 7, None), (Z+6.8, 8, None), (Z+11., 9, None), (Z+15.2, 11, 'broken')): d.put(T.drum, (0, 15.5, z), .3*s, seed=s, slits=5, r=round(8.4*(1-.012*(s-6)), 3), crown=c)
    # the split bastion: floors that show, boards and reed across the gap
    d.put(cut.wedged, (E[0], E[1], Z+3.4), .5, w=6.4, d=6.4, section='mending'); d.put(cut.wedged, (E[0]+.4, E[1]+.3, Z+6.4), 1.2, w=5.4, d=4.4, seed=2, section='mending')
    m = Mesh(); g = np.random.default_rng(4)
    for i, a in enumerate(np.linspace(-2.5, -1.2, 4)): p, q = np.array([math.cos(a), math.sin(a)])*5.15+E, np.array([math.cos(a+.40), math.sin(a+.40)])*5.15+E; cover.reed_wall(m, tuple(p), tuple(q), Z+5.3+.3*(i % 2), 1.7+.4*(i % 3), F, seed=i, lean=.03*(i % 2)); [works.pole(m, (*v, Z+4.6), (*v, Z+7.5), .06, W, col=.7) for v in (p, q)]
    d.own('PrisonReed', m, section='mending')
    # causeway
    for j in range(1, 6):
        d.put(vault.floor, (0, -BAY*j+1.0, Z+.02-.015*j), seed=j % 2, wear=.8)
        for s in (-1, 1):
            if (j, s) not in ((3, 1), (5, -1)): d.put(vault.edge, (s*BAY/2, -BAY*j+1.0, Z+.06-.015*j), s*math.pi/2, seed=j % 3, rail=False, section='causeway')
    d.put(drift.spill, (2.9, -BAY*3+1.4, .05), .5, seed=1); d.put(drift.fall, (E[0]-3.6, E[1]-6.0, .1), .4, seed=2, section='fallen'); d.put(drift.spill, (E[0]-6.6, E[1]-4.6, .3), 1.4, seed=0)
    # light, a landing, a boat
    for i, x in enumerate((-1, 1)): d.lamp(f'gate-{i}', (x*1.85, -.10, Z+2.35))
    d.lamp('causeway-1', (-2.5, -7.2, .30), -math.pi/2, hang='post', high=2.7); d.lamp('causeway-2', (2.5, -16.4, .22), math.pi/2, hang='post', high=2.7)
    for i, (x, y, z) in enumerate(((W_[0], W_[1]-3.4, Z+11.0), (0, 15.5-5.8, Z+19.4))): d.fires.append(dict(id=f'top-{i}', kind='brazier', at=[x, y, z+.47], width=1.0, light=True, fixture='held brazier', high_up=True)); d.standins.append(('brazier', (x, y, z)))
    J = works.jetty([(-2.6, -12.0), (-8.6, -12.4)], 1.7, W, F, z=.35, water=-.3, foot=-2.2, start=True); d.own('PrisonJetty', J, section='landing'); B_ = works.boat(4.6, 1.3, .5, W, 'lapped', F); d.own('PrisonBoat', B_, (-8.3, -14.3, -.38), .25, section='landing')
    for i, (x, y, a) in enumerate(((-6.3, -.12, 0), (6.3, -.12, 0))): d.put(dress.shackles, (x, y, Z+.2), a, seed=i, section='fixed')
    d.pool([(-60, -60), (60, -60), (60, 60), (-60, 60)], -.3)
    # the marsh on the walls
    S = d.shell()
    for i, (at, out, w_, h) in enumerate((((-8.6, -.05, Z), (0, -1, 0), 3.4, 5.6), ((7.0, -.05, Z), (0, -1, 0), 2.6, 3.6), ((3.4, .0, Z+6.6), (0, -1, 0), 3.4, -3.0), ((-3.9, .0, Z+6.6), (0, -1, 0), 3., -2.4), ((E[0]-1.0, E[1]-5.5, Z+4.4), (-.18, -.98, 0), 3., -3.6), ((W_[0]+3.2, W_[1]-4.6, Z), (.57, -.82, 0), 3., 6.))): d.own(f'PrisonCreeper{i}', dress.creeper(S, at, out, w_, h, seed=i), section='green')
    for i, x in enumerate((-7.4, .8, 4.6)): d.put(dress.reeds, (x, .8, Z+6.55), seed=i, section='green')
    for i, a in enumerate((3.6, 4.4, 5.3)): d.put(dress.reeds, (E[0]+4.9*math.cos(a), E[1]+4.9*math.sin(a), Z+5.4), a+1.57, seed=i, section='green')
    m = Mesh(); from lite import wares as WR; A_, B_ = np.array([W_[0]+4.6, W_[1]-3.0, Z+7.4]), np.array([-6.4, -.3, Z+7.0]); craft.rope(m, craft.sag(A_, B_, .35, 8), .012, F)
    for i, t in enumerate((.2, .42, .66, .84)): p = A_+(B_-A_)*t-[0, 0, .35*4*t*(1-t)+.02]; u = (B_-A_)/np.linalg.norm(B_-A_)*(.34+.1*(i % 2)); drop = .8+.25*(i % 3); cover.mat(m, (p-u)[:2], (p+u)[:2], p[2]-drop, drop, F, sag=.06, lean=.02*(i % 3), seed=i, col=1.1)
    d.own('PrisonWashing', m, section='mending')
    d.zone('A', (2.8, -7.0, Z), (8.8, -1.6, Z+3), 'before the gate', 'w'); d.zone('B', (-10.0, -4.0, Z), (-6.9, -.05, Z+3), 'under the west curtain', 'e')
    H = dict(held=held, owner='blackguard-heirs'); sets.camp(d, 'A', (5.6, -4.4, Z), 3, 'blackguard-heirs', held); d.fire('watch', 'hearth', (5.6, -4.4, Z+.06), 1.0); sets.lay(d, 'B', 'yard', 3, 3., walls='n', **H)
    land.green(d, shape, 60, 40, 5, clear=((-3, -30, 3, 0, .5),), wet=(-.25, .42), min_r=6.); d.shape = shape
    land.trees(d, ((-24, -14), (-29, 3), (22, -17), (28, -3), (-20, 24), (19, 26), (31, 14), (-33, 17), (-15, -27), (15, -29)), shape)
    return d


SCENE = dict(id='drowned-prison', title='The drowned prison', outside=gate, rooms=[ward], hour='dusk', review=True, start=(0, -19, 0), radius=36,
             line='An Imperial prison stands in the swamp with its lower cells under water, and the descendants of its prisoners live on the floors that are still dry.',
             views=[('along the causeway', None, (1.2, -21, 2.0), (-1., 4, 5.5), 26), ('from the landing', None, (-15, -15, 1.7), (3, 2, 5.5), 26), ('the split tower from the water', None, (24, -13, 1.2), (8, 6, 6.), 26), ('from the ward\'s door', 'PrisonWard', (-1.2, 16.2, 5.9), (14, 9, 3.2), 20), ('over the cistern', 'PrisonWard', (18.6, 3.4, 5.9), (4, 14, 3.2), 20), ('the lower walk', 'PrisonWard', (21.0, 3.6, 1.75), (2, 8.5, 2.2), 20), ('the heirs\' mess', 'PrisonWard', (11.3, 1.3, 5.9), (20, -1.0, 4.9), 20), ('the warden\'s office', 'PrisonWard', (5.6, 1.2, 5.9), (-1.2, -1.2, 5.0), 20), ('the way behind the cells', 'PrisonWard', (-2.6, 16.3, 1.65), (-9.4, 17.0, .9), 20)],
             stands_for=['blackrose-prison', 'rainbreaker-keep', 'imperial-ruin-14-m109', 'imperial-ruin-22-m105', 'imperial-ruin-m23-m103', 'outpost-23-m64'])
