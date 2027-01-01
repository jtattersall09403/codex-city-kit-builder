"""The drowned street: five villas of the Empire standing in the tide to their upper sills, walks from gallery to gallery and over the roofs, the bronze pipes of a sunken shrine at the sea end; in one of them salvagers live over a stair that goes down into the water."""
import math
import numpy as np
from scenekit import Mesh, Space, held
from lite import basketry, cover, craft, drape, grown, works
import dress, growth, home, land, sets, stone, tower, vault, villa                                # noqa: F401
from looks import BAY, DYES, F, I, R, W, WH, WV
Q = math.pi/2; UP = .75; hole = stone.hole
A_ = dict(at=(-11.5, 10.5), w=11.2, d=8.4); SAL = (9.96, 7.16)


def shape(X, Y): return -3.35+.22*np.sin(X*.37)*np.sin(Y*.29+1)+.15*np.sin(X*.9+Y*.5)+4.2*np.clip((np.maximum(np.abs(X)*.8, Y)-33)/12, 0, 1)*(.7+.3*np.sin(X*.21)*np.sin(Y*.17))*np.clip((X+46)/10, 0, 1)


def outside():
    d = Space('drowned-street', 'The drowned street', 'works', 'the salvagers', 'heirlooms bought at the gallery rail; luminous shines in the water after dark; salvage for whoever can dive', outside=True); d.shape = shape; V = lambda *a, yaw=0., **k: d.put(villa.villa, (*a, 0), yaw, **k)
    V(*A_['at'], w=A_['w'], d=A_['d'], up=UP, front='loggia', seed=1, door='s', tower_='nw'); V(2.6, 11.6, w=8.8, d=7.4, up=UP, front='plain', finish='lime', fallen=.34, cover='iwslate', seed=2, door='e', paint=(.50, .42, .30)); V(15.8, 10.6, w=10.2, d=8.2, up=UP, front='bow', seed=3, torn='e')
    V(7.6, -11.2, yaw=math.pi, w=10.6, d=8., up=UP, front='loggia', finish='lime', seed=4, door='n', paint=(.52, .30, .24)); V(-8.2, -12.0, yaw=math.pi, w=9.4, d=7.6, up=UP, front='plain', seed=5, roof=False, torn='s'); d.put(villa.pipes, (-29.5, .5, 0), Q, n=11, high=(5.0, 9.6))
    # the door into the salvagers' house, in the middle of its gallery
    ax, ay = A_['at']; x = ax-A_['w']/2+7.0; y = ay-A_['d']/2; d.put(vault.leaf_wood, (x-.59, y+.34, UP+.03), 0, w=1.18, h=2.12, head=.2, name='DoorVilla', section='door', id='drowned-street/villa'); d.door('villa', (x, y+.04, UP+.03), 180, 'VillaRooms', 'ARGIaDoorVilla')
    # walks: along the fronts, across the canal, over the roofs on posts
    gy = y-2.3; J = lambda k, line, w=1.5, z=UP+.02, **q: d.own(f'Walk{k}', works.jetty(line, w, W, F, z=z, water=0., foot=-3.4, seed=k, **q), section='walks')
    J(0, [(ax+A_['w']/2-1.9, gy-.95), (1.2, 5.9), (8.2, 5.7)], 1.7, end=False); J(1, [(8.2, 5.9), (11.2, 4.6), (19.5, 4.6)], 1.6); J(2, [(1.4, 5.2), (1.9, -.6), (5.0, -4.3)], 1.5, end=False); J(3, [(5.6, -5.0), (-2.0, -5.9), (-11.6, -6.0)], 1.5); J(4, [(ax-1.2, gy-1.0), (-19.6, 3.1), (-23.6, 1.2)], 1.5)
    hz = UP+3.5+.9; m = Mesh(); d.own('RoofWalk', dress.gangway((-6.3, 8.2, 5.25), (-1.2, 9.6, 5.25), 1.1, seed=5, rail=True, foot=-3.3), section='walks'); d.own('RoofWalk2', dress.gangway((6.2, 9.8, 5.25), (11.2, 9.0, 5.25), 1.1, seed=6, rail=True, foot=-3.3), section='walks'); d.own('RoofLadder', works.ladder(4.55, W, F), (4.6, 7.18, UP), 0., section='walks')
    deck = Mesh(); cover.boards(deck, (-1.5, 7.2), (1, 0), (0, 1), 7.9, 2.6, 5.28, W); [works.pole(deck, (x_, y_, -3.3), (x_, y_, 5.3), .11, W, seed=int(x_*3)+40, col=.72) for x_ in (-1.3, 2.4, 6.2) for y_ in (7.34,)]; deck.solid((2.45, 8.5, 5.2), (7.9, 2.6, .14)); d.own('RoofDeck', deck, section='walks')
    d.put(works_canopy, (3.4, 8.9, 5.28), 0, section='mending')
    # boats, washing over the water, lamps; baskets of what was brought up
    for i, (x_, y_, a) in enumerate(((-3.9, 1.5, .28), (11.4, 1.3, 2.9), (-15.2, -3.6, 1.2))): d.own(f'StreetBoat{i}', works.boat((5.0, 4.2, 4.6)[i], 1.35, .52, W, ('lapped', 'smooth')[i % 2], F, seed=i), (x_, y_, -.20), a, section='landing')
    m = Mesh(); dress.line(m, (-6.1, 5.8, 3.9), (-4.4, -8.2, 4.1), 11, 3, sag=.8, long=(.6, 1.1)); dress.line(m, (10.6, 6.2, 3.7), (9.5, -6.8, 3.6), 9, 5, sag=.7, long=(.5, 1.0)); d.own('StreetWash', m, section='mending')
    for id, p, a, k in (('gal-a', (x-1.5, y-.02, UP+2.35), 0, 'bracket'), ('gal-d', (6.4, -7.18, UP+2.35), math.pi, 'bracket')): d.lamp(id, p, a, hang=k)
    for id, p, a in (('walk', (2.3, 6.75, UP), .2), ('cross', (1.1, -1.3, UP), 1.6), ('far', (-20.4, 2.2, UP), .8), ('east', (18.9, 5.5, UP), -.2)): d.lamp(id, p, a, hang='post', high=2.5)
    # growth: creeper on the plaster, roots over the torn walls, weed at the tide
    S = d.shell()
    for i, (p, o, w_, hh) in enumerate((((-5.88, 10., .3), (1, 0, 0), 3.6, 4.0), ((.2, 7.88, .3), (0, -1, 0), 2.6, 3.8), ((11.8, 6.5, .3), (0, -1, 0), 2.6, 4.2), ((-5.2, -8.2, .2), (0, 1, 0), 3.6, 4.2), ((-11.3, -8.2, .2), (0, 1, 0), 3.0, 4.0), ((-3.5, -12, .2), (1, 0, 0), 3.4, 4.0), ((7.0, 12.0, .3), (1, 0, 0), 3.0, 4.))): d.own(f'StreetClimber{i}', growth.creeper(S, p, o, w_, hh, seed=i+2), section='green')
    for i, (x0, y0, x1, o) in enumerate(((-12.6, -8.18, -9.6, (0, 1, 0)), (-7.2, -8.18, -4.0, (0, 1, 0)))): m = Mesh(); grown.overgrow(m, grown.wall((x0, y0, 0), (1, 0, 0), o), (0, x1-x0), (.2, 4.2), R, seed=i+8, r=.11, every=.7, moss=.5); d.own(f'StreetRoots{i}', m, section='green')
    for i, (x_, y_) in enumerate(((-8, 3.8), (6, 2.4), (13, -3), (-3, -3.2), (-17, -8), (21, 0), (-13, 1.2), (3.8, 9 - 7.4))): d.put(dress.pads, (x_, y_, 0.), i*1.3, seed=i % 3, section='green')
    for i, (x_, y_) in enumerate(((-12.4, -15.8), (-4.6, -10.0), (19.2, 8.6), (20.6, 12.2))): d.put(dress.reeds, (x_, y_, UP+.1 if i < 2 else .0), i, seed=i % 3, wide=1.7, n=20, high=1.1, section='green')
    d.pool([(-76, -76), (76, -76), (76, 76), (-76, 76)], 0.); O = 'the salvagers'; t = lambda *a, **k: d.stand(*a, **k); z = UP+.01
    d.zone('G', (ax-5.3, gy+.15, z), (ax+5.3, y-.02, z+2.3), 'the gallery, where finds are sold', 's', slab=None); d.zone('W', (-1.8, 5.1, UP+.02), (8.0, 6.7, 3.2), 'the walk between the houses', 'w', slab=None); d.zone('R', (-1.4, 8.1, 5.30), (6.3, 9.8, 7.6), 'the deck over the roofs', 'w', slab=None)
    for k, (pc, px, back, rl, why, it, q) in enumerate((('back shelves of a stall', -3.9, 1, 'store', 'silver, a clock, a mirror with no glass', ['ewer', 'glazed bowl', 'candle', 'glazed pot', 'bottle', 'dish', 'boot', 'beaker'], {}), ('stack of crates', -2.3, 1, 'store', 'marked for the dealer upstairs', None, {}), ('chest of drawers', -.9, 1, 'container', 'a governor\'s, its bottom drawer swollen shut', None, dict(owner=O, contents='stock', lock=2)), ('tall jar', 3.4, 1, 'store', 'one of a pair', None, {}), ('stack of small casks', 4.5, 1, 'store', 'brandy, fifty years under', None, {}))): t(f'g{k}', pc, (ax+px, y-.34, z), 0, rl, why, items=it, goods='for sale', **q)
    t('g-chair', 'chair with no seat', (ax-5.0, gy+.9, z), Q, 'store', 'brought up last week'); t('g-stool', 'stool', (ax-.2, y-.9, z), .4, 'seat', 'the seller\'s', user='the seller')
    d.reserve('finds', 'top', (ax-2.9, gy+.62, z), 0, (1.6, .5, .02)); d.goods('finds-on', {'on': 'finds'}, ['ewer', 'dish', 'bottle', 'boot', 'coin', 'skull', 'candle'], 'dishes, a bottle and a skull, with the mud still on them', O, 'for sale', 'full')
    t('w-pots', 'net basket', (-.9, 6.1, UP+.03), 0, 'store', 'set from the walk at dusk'); t('w-rope', 'deep basket', (4.9, 6.35, UP+.03), .3, 'store', 'line, knotted every fathom'); t('r-bench', 'short street bench', (5.3, 9.4, 5.30), 0, 'seat', 'to see who comes by boat', user=O); t('r-basket', 'net basket', (.3, 9.4, 5.30), .2, 'store', 'nets up here to dry'); t('r-jar', 'stack of jars', (1.2, 9.35, 5.30), 0, 'store', 'rain water')
    for i, (pc, x_, y_, z_, a, why) in enumerate((('rack of cloth bolts', ax+1.55+.0, y-.36, z, 0, 'curtains, washed and rolled'), ('narrow barrel stand', ax-5.0, y-.5, z, Q, 'the good brandy'), ('crate', ax+5.0, gy+.7, z, 0, 'plates in straw'), ('deep basket', ax+4.6, gy+1.3, z, .4, 'spoons'), ('painted urn' if False else 'wide jar', ax+1.9+.9, gy+.55, z, 0, 'it held a governor\'s ashes'), ('stack of crates', 6.9, 6.35, UP+.03, 0, 'for the noon boat'), ('tied sack', 6.0, 6.4, UP+.03, .3, 'rice from the upper decks'), ('net and snare rail' if False else 'rope coil', 3.9, 6.3, UP+.03, .2, 'for lifting'), ('deep basket', 2.6, 9.4, 5.30, .2, 'pegs'), ('stool', 4.3, 9.3, 5.30, .5, 'for the lookout'))): t(f'm{i}', pc, (x_, y_, z_), a, 'seat' if pc == 'stool' else 'store', why, **(dict(user=O) if pc == 'stool' else {}))
    for z_ in 'GWR': [d.leave(f'bare-{z_}{s}', f'zone:{z_}', 'open to the canal', wall=s) for s in 'nesw']
    land.green(d, shape, 40, 44, 9, views=SCENE['views'], wet=(-.5, 1.2), min_r=20, tall=(.8, 1.9), kinds=('reed', 'reed', 'leafy', 'fern', 'palm'))
    land.wood(d, shape, [(-3, 21), (9, 22), (23, 18), (26, 2), (22, -15), (-1, -22), (-17, -19), (-22, 15), *land.ring_of_trees(46, 30, 74, 6, lambda x_, y_: x_ > -30, 4.4)], 9, (12, 19), .55, SCENE['views'])
    return d


def works_canopy(): return works.canopy(3.0, 1.5, DYES, 'rust', W, F, posts='pole', high=2.25)


def rooms():
    d = Space('VillaRooms', 'The salvagers\' rooms', 'home', 'the salvagers', 'heirlooms before the dealer sees them; the stair down into the drowned rooms; a chest whose lock is worth the trouble')
    w, dd = SAL; hh = 3.5; X = lambda x: w-(x-.62); px = 7.30; WELL = (.35, dd-1.36, 5.0, dd-.06)          # x of the partition; the stair's well along the north wall of the salon
    Xs = [1.4, 4.2, 7.0, 9.8]; HO = dict(s=[hole(X(x), 'door', glass=False) if x == 7.0 else hole(X(x), 'casement', .72, 1.02, 1.72) for x in Xs], n=[hole(x-.62, 'casement', .72, 1.02, 1.72) for x in (1.4, 4.2, 7.0, 9.8)], w=[hole(SAL[1]*.29, 'casement', .72, 1.02, 1.72)], e=[hole(SAL[1]*.29, 'casement', .72, 1.02, 1.72), hole(SAL[1]*.79, 'casement', .72, 1.02, 1.72)])
    d.put(stone.room, (0, 0, 0), w=w, d=dd, h=hh, holes=HO, finish='rose', floor='boards', seed=3, dado=None, step=.95, well=WELL); m = stone.wall(dd, hh+.1, .34, [hole(dd-2.2, 'doorway', 0., 1.35, 2.45, glass=False)], 'rose', inside='rose', seed=5, foot=-.1, clip=False, proud=0); d.own('VillaPart', m, (px+.0, dd, 0), -Q)
    c = Mesh(); [villa.cornice(c, a, b, hh-.44, o, i, .24, dentils=True) for i, (a, b, o) in enumerate((((0, dd), (px, dd), (0, -1)), ((px, 0), (0, 0), (0, 1)), ((0, 0), (0, dd), (1, 0)), ((px, dd), (px, 0), (-1, 0)), ((w, 0), (px+.34, 0), (0, 1)), ((px+.34, dd), (w, dd), (0, -1)), ((w, dd), (w, 0), (-1, 0))))]; [villa.fret(c, a, b, 2.58, o, i+3) for i, (a, b, o) in enumerate((((1.0, dd), (3.0, dd), (0, -1)), ((3.9, dd), (px, dd), (0, -1)), ((0, 0), (0, 1.5), (1, 0)), ((0, 4.3), (0, dd), (1, 0)), ((px, .1), (px, 1.3), (-1, 0)), ((px, 3.1), (px, dd), (-1, 0)), ((w, .1), (w, 1.5), (-1, 0)), ((w, 2.7), (w, 5.1), (-1, 0)), ((px+.34, 3.1), (px+.34, dd), (1, 0)))) if True]; d.own('VillaCornice', c)
    d.put(villa.wetroom, (0, 0, 0), w=px, d=dd, deep=4.05, water=-UP, well=WELL, seed=2); d.put(villa.downstair, (WELL[2]-.02, dd-.08-1.24, 0), math.pi, fall=4.0, wide=1.24, seed=1); d.pool([(0, 0), (px, 0), (px, dd), (0, dd)], -UP, 3.3)
    R_ = Mesh(); from lite import joinery; C = [(WELL[2]+.02, WELL[1]-.10), (WELL[0]-.1, WELL[1]-.10)]; joinery.balustrade(R_, (*C[0], 0), (*C[1], 0), WH, 'vase', high=.92, every=.20, r=.045, newel=.13, top='bud', col=np.array([.78, .74, .66])); R_.solid(((C[0][0]+C[1][0])/2, C[0][1], .46), (C[0][0]-C[1][0], .12, .92)); d.own('VillaRail', R_, section='fixed')
    f, row = stone.fireplace(1.35, hh-.42, 6, 'rose'); at = np.array([.02, 3.80, 0]); d.own('VillaHearth', f, at, Q); p = row['at']; d.fires.append(dict(row, at=[float(at[0]-p[1]), float(at[1]+p[0]), p[2]], light=True))
    xd = X(7.0); dx = w-xd; d.put(vault.leaf_wood, (dx+.59 if False else (7.0-.62)+.59, .10, .02), math.pi, w=1.18, h=2.12, head=.2, name='DoorVillaIn', section='door', id='VillaRooms/villa'); d.door('villa', (7.0-.62, .06, 0), 0, 'outside', 'ARGIaDoorVillaIn')
    # bright cloth at the windows, a stained ceiling cloth, growth at the panes
    for i, x in enumerate((1.4-.62, 4.2-.62)): m = Mesh(); [drape.curtain(m, (x+s*.58, .22, 2.72), (x+s*.96, .22, 2.72), 2.1, WV, col=(.40, .16, .13), rings=F, folds=4., seed=i*2+(s > 0), band=(.76, .66, .42), out=(0, 1, 0)) for s in (-1, 1)]; craft.turned(m, (x-1.05, .22, 2.76), (1, 0, 0), [(0, .035), (.04, .045), (.08, .018), (2.02, .018), (2.06, .045), (2.10, .035)], WH, 'beam1', 8); d.own(f'VillaCurtain{i}', m, section='mending')
    S = d.shell(); d.own('VillaClimber', growth.creeper(S, (w, 2.1, .7), (-1, 0, 0), 2.2, 2.6, seed=3), section='marsh'); d.put(dress.wallroots, (w-.3, dd-.02, 0), 0, seed=1, n=7, high=3.3, section='marsh'); m = Mesh(); dress.line(m, (px+.36, 3.3, 2.86), (w-.02, 3.5, 2.86), 4, 15, sag=.12, long=(.3, .5), wide=(.3, .45)); [stone.rod(m, (a_, y_, 2.87), (b_, y_, 2.90), .012) for a_, b_, y_ in ((px+.30, px+.44, 3.3), (w+.03, w-.10, 3.5))]; d.own('VillaWash', m, section='mending')
    for i, (x, y) in enumerate(((3.1, 3.2), (5.5, 1.1), (8.4, 2.0))): d.put(dress.litter, (x, y, .005), i, seed=i % 3, r=.7, n=60, section='mending')
    d.put(home.seabed, (w-.62, dd-1.25, 0), 0, seed=4, section='fixed'); d.put(home.cot, (px+.9, dd-1.15, 0), 0, seed=3, col=(.22, .33, .30), stripe=(.78, .68, .46), section='fixed')
    for id, at_, yaw in (('salon', (px-.06, 1.5, 2.45), -Q), ('stair', (5.5, dd-.06, 2.45), 0.), ('hearth', (.06, .85, 2.4), Q), ('bed', (px+.40, 4.9-2.4, 2.4), Q)): d.lamp(id, at_, yaw)
    for x, s in ((.78, 0), (3.58, 0), (9.18, 0), (.78, 1), (3.58, 1), (6.38+1.0, 1), (9.18, 1)): d.glow((min(x, w-.6), dd-.5 if s else .5, 1.9), (.70, .82, .86), 4.4, watts=40.)
    d.glow((2.6, dd-2.2, -1.1), (.45, .78, .70), 5.5, kind='water glow', watts=46.); d.ambient = (.080, .076, .070); d.bounds = ((0, 0, -4.05), (w, dd, hh)); O = 'the salvagers'; t = lambda *a, **k: d.stand(*a, **k)
    d.zone('A', (0, 0, 0), (px-.02, WELL[1]-.2, 3.2), 'the salon', 's'); d.zone('B', (px+.36, 0, 0), (w, dd, 3.2), 'the back room', 'w')
    t('big', 'round table', (3.6, 2.55, 0), .2, 'table', 'finds being cleaned: a brush, a lamp, a bowl of dirty water', items=['glazed bowl', 'ewer', 'coin', 'candle', 'gem garnet', 'dish', 'iron dagger', 'napkin'], user=O); t('big-a', 'fine chair', (4.55, 2.9, 0), -1.1, 'seat', 'the governor\'s own', user=O); t('big-b', 'stool', (3.2, 1.62, 0), 2.8, 'seat', 'for whoever scrubs', user=O); t('arm', 'armchair', (2.3, 4.75, 0), .5, 'seat', 'recovered in sailcloth', user=O)
    t('cab', 'fine cupboard', (5.1, .45, 0), math.pi, 'container', 'too big for the stair, so it stayed', owner=O, contents='household', lock=1) if False else None
    t('shelf', 'fine bookcase', (px-.42, 4.1, 0), -Q, 'store', 'books dried leaf by leaf, and what was under them', items=['book:A History of Lilmoth', 'ewer', 'book:Rhymes and Chimes', 'glazed pot', 'candle', 'book:The Pig Children', 'dish', 'book:Argonian Account, Book 1', 'bottle', 'shell']); t('crate', 'stack of crates', (2.2, .42, 0), math.pi, 'store', 'sorted, not yet sold'); t('cask', 'store barrel', (.5, 4.9-.35, 0), Q, 'container', 'rain water, the only sweet water here', owner=O, contents='food') if False else None
    t('rug', 'large rug', (3.3, 2.9, .01), Q, 'dressing', 'its middle worn through, its border still gold'); t('wood', 'small firewood stack', (.35, 1.75, 0), Q, 'store', 'floorboards, mostly'); t('jar', 'tall jar on a foot', (px-.35, 2.75, 0), -Q, 'store', 'one of a pair; the other is on the gallery')
    t('hoard', 'fine chest', (8.35, .45, 0), math.pi, 'container', 'what the council will never be told of', owner=O, contents='treasure', lock=4); t('work', 'narrow workbench', (w-.42, 2.0+1.5, 0), -Q, 'station', 'wire, wax and a lamp for mending', items=['wax', 'hammer', 'tong', 'candle', 'nail'], user=O); t('pegs', 'net basket', (w-.5, .55, 0), .2, 'store', 'hooks, line, a bell'); t('chest2', 'small chest', (px+1.75, dd-.35, 0), 0, 'container', 'a change of dry clothes', owner=O, contents='clothes')
    [sets.lay(d, *a, held=held, owner=O, user=O) for a in (('A', 'salon', 4, 1.3), ('B', 'salvage', 5, 1.2))]
    d.reserve('drying', 'top', (5.1, .45, 0), math.pi, (1.3, .5, .02)); d.goods('drying-on', {'on': 'drying'}, ['ewer', 'boot', 'dish', 'bottle', 'glazed bowl', 'skull'], 'ewers, a boot and a skull put out to dry', O, 'for sale', 'full')
    for z in 'AB': [d.leave(f'bare-{z}{s}', f'zone:{z}', 'the windows, curtains, hearth, lamps and the cornice are its dressing', wall=s) for s in 'nesw']
    return d


SCENE = dict(id='drowned-street', title='The drowned street', outside=outside, rooms=[rooms], hour='morning', review=True, start=(1.3, 6.0, 250), stand=UP+.04, radius=40,
             line='The governors\' street went under when the sea came in, and salvagers live in its upper rooms, walking from gallery to gallery and selling what they bring up from the floors below.',
             views=[('down the canal', None, (22.5, -1.6, 1.9), (-8, 3.2, 3.0), 24), ('from a boat', None, (-20, -4.2, 1.1), (-4, 7.5, 3.2), 24), ('on the crossing', None, (3.4, -4.0, UP+1.66), (-9.5, 9, 3.0), 21), ('the gallery', None, (ax_ := -16.6, 4.7, UP+1.65), (-5.5, 6.2, UP+1.2), 17), ('the pipes', None, (-17.6, 4.4, UP+1.7), (-29.5, .2, 4.4), 26), ('across to the ruin', None, (-3.4, 4.6, UP+1.66), (-8, -11, 2.4), 22), ('the salon', 'VillaRooms', (5.2, .75, 1.66), (.7, 5.4, 1.15), 17), ('the stair into the water', 'VillaRooms', (6.3, 5.9, 1.72), (1.6, 6.75, -1.6), 18), ('the back room', 'VillaRooms', (9.25, .8, 1.65), (8.35, 6.6, 1.05), 17)],
             stands_for=['lilmoth', 'aphon-belvedere'])
