"""What people have set down outside: our own wares, the ground kept for the game's things, and who stands where. Each is fitted to ground that the real triangles leave free.

A row of WARES or HELD is a wish; `Free` moves it to the nearest free ground and never onto a way, a stair or a door."""
import math
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Point, Polygon, box
from kit import *
from carpentry import trunk, matting, roll, boards, bind, canes
import bluff, court, hill, ranges, wares
from lite.mesh import Mesh

FLOOR = Z+.03; W_IN = X0+T; E_IN = X1-T
SPACES = dict(          # id: outline, floor, use, for, holder, ways in, what must stay open, about
    FortYard=(box(X0+T+.05, Y0+T+.05, X1-T-.05, Y1-T-.05), FLOOR, 'yard', 'drill, the quartermaster and the prisoners', 'Fort Thornmoth', [((-263.6, -35.), 'west gate'), ((-226.4, -35.), 'east gate'), ((-227.4, -22.), 'river gate')], 'the drill square and the way from gate to gate', "A Legion yard under other keepers: a drill square worn in the setts, the quartermaster's crates by the arms store, mats airing, and a heap of tile and river stone for a wall that is never quite mended."),
    FortToll=(Polygon([(-224., -41.), (-224., -29.), (-216., -29.), (-209., -40.), (-213., -45.)]), None, 'gate', 'carts stop, baskets are opened, the toll is knotted', 'Fort Thornmoth', [((-214., -41.), 'the city road'), ((-223.6, -35.), 'east gate')], 'a cart and its team pass through', 'Every cart to Thorn stops here. The tally of cords faces the guard, not the traveller; a table stands where baskets are opened. One cart is let by at night and nobody opens it.'),
    FortJetty=(Polygon([(-206.4, -32.2), (-193.6, -32.2), (-193.6, -23.3), (-178.4, -23.3), (-178.4, -20.7), (-193.6, -20.7), (-193.6, -9.4), (-205.6, -9.4), (-205.6, -24.6), (-206.4, -24.6)]), QUAY+.02, 'quay', 'the watch boat, stores up to the fort', 'Fort Thornmoth', [((-206., -22.4), 'river stair'), ((-180., -22.), 'the watch boat')], 'the watch runs to its boat', 'The watch keeps one boat afloat and one on its cradle. Rope, nets and oil are where hands find them in the dark.'),
    FortWest=(Polygon([(-267.2, -42.), (-267.2, -27.4), (-272., -28.4), (-274.5, -33.), (-275.5, -38.6), (-271., -41.6)]), None, 'gate', 'the road to the jungle; the older gate', 'Fort Thornmoth', [((-275., -35.6), 'the jungle road'), ((-267.4, -35.), 'west gate')], 'the way out to the jungle', 'The old gate looks at the trees and the trees look back. The night guard sits here, on the far side of the fort from the toll.'),
    FortWalk=(box(-263.0, -54.85, -226.9, -53.15), WALK+.02, 'gate', 'the watch walks it all round', 'Fort Thornmoth', [((-227.2, -53.9), 'the watch tower'), ((-262.8, -53.9), 'the whole tower')], 'the watch goes by', 'A level walk on the south wall, .75 m clear between the battlement and the inner coping. So its shields, spears, coils and mat hang flat on pegs behind the battlement (rampart.kept), and no rack stands in the way. Somebody has a stool where the parapet is low.'))
WALKS = [LineString([(-264, -35), (-226, -35)]).buffer(1.75), LineString([(-232, -35), (-228.6, -22), (-226, -22)]).buffer(.8), box(*court.DRILL).buffer(.2), box(-228.4, -48.6, -226.6, -39), LineString(bluff.TOLL).buffer(1.9), LineString(bluff.ROAD).buffer(1.9), LineString([(-206.4, -22.4), (-178, -22)]).buffer(.75), LineString([(-199.4, -22.4), (-199.4, -11)]).buffer(.6)]


class Free:
    """The free ground of one space, from the drawn triangles between ankle and head."""
    def __init__(self, p, name):
        g, lv = SPACES[name][:2]; self.at = (lambda x, y: lv) if lv is not None else (lambda x, y: float(hill.height(x, y))+.02); b = g.bounds; busy = [w for w in WALKS if w.intersects(g)]
        for r in p.refs:          # a door's step, then what stands there
            if r[0] == 'Door': o = np.array([math.sin(r[2]), -math.cos(r[2])]); busy.append(LineString([r[1][:2], np.array(r[1][:2])+o*1.5]).buffer(.62))
            m = p.pieces[r[0]]; c, s = math.cos(r[2]), math.sin(r[2]); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); k = np.broadcast_to(r[3], 3); q = m.merged()
            for n, v in q.items():
                if n in ('land', 'leaf'): continue
                P = (v[0]*k) @ R+np.array(r[1]); l, h = P.min(1), P.max(1); a = (h[:, 0] > b[0]) & (l[:, 0] < b[2]) & (h[:, 1] > b[1]) & (l[:, 1] < b[3]); P, l, h = P[a], l[a], h[a]
                if not len(P): continue
                f = np.array([self.at(*t) for t in P.mean(1)[:, :2]]) if lv is None else lv; a = (h[:, 2] > f+.16) & (l[:, 2] < f+1.9); P = P[a]
                if len(P): t = sh.polygons(np.concatenate([P, P[:, :1]], 1)[:, :, :2]); busy.append(sh.union_all(sh.buffer(sh.convex_hull(sh.multipoints(P[:, :, :2])), .02)))
        self.g = g; self.busy = sh.union_all(busy); sh.prepare(self.busy); sh.prepare(self.g)
    def fit(self, x, y, yaw, w, d, reach=1.6):
        """The nearest place this will stand; None where there is none."""
        c, s = math.cos(yaw), math.sin(yaw); B = np.array([(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]) @ np.array([[c, s], [-s, c]])
        for r in np.arange(0, reach+.01, .1):
            for a in np.arange(max(1, round(r*18)))*math.tau/max(1, round(r*18)):
                q = (x+r*math.cos(a), y+r*math.sin(a)); f = Polygon(B+q)
                if self.g.contains(f) and not self.busy.intersects(f): self.busy = self.busy.union(f.buffer(.03)); return q
        return None


def airing():
    """Sleeping mats over a rail, in the sun."""
    m = Mesh()
    for x in (-1.5, 1.5): trunk(m, (x, -.03, -.1), (x, .02, 1.28), .05, .045, .85); bind(m, (x, .02, 1.16), (0, 0, 1), .11, 3, .016)
    trunk(m, (-1.75, .02, 1.17), (1.75, .02, 1.17), .04, .034, .95)
    for i, (x, w, f, b) in enumerate(((-1.35, .66, .80, .55), (-.52, .70, .62, .78), (.42, .74, .92, .40))): matting(m, (x, -.045), (x+w, -.045), 1.21-f, f, .95+.05*i, seed=i); matting(m, (x+w, .085), (x, .085), 1.21-b, b, .8, seed=i+4); m.quad('reed', (x, -.045, 1.21), (x+w, -.045, 1.21), (x+w, .085, 1.21), (x, .085, 1.21), None, 1.)
    m.solid((0, 0, .6), (3.4, .2, 1.2)); return m


def faggots():
    """Brushwood for the fire bowls: two tied bundles side by side on the ground and a third in the hollow between them."""
    m = Mesh(); r = np.random.default_rng(2)
    for y, z, a in ((-.13, .11, .04), (.13, .11, -.05), (.0, .298, .10)):
        c, s = math.cos(a), math.sin(a)
        for i in range(8): t, q = i*2.4, .085*math.sqrt(i/7); o = (y+q*math.cos(t), z+q*math.sin(t)); L = r.uniform(.36, .46); p0, p1 = [np.array([g*L*c-o[0]*s, g*L*s+o[0]*c, max(o[1]+r.uniform(-.012, .012), .02)]) for g in (-1, 1)]; wares.pole(m, p0, p1, r.uniform(.018, .027), 'boards', 3, r.uniform(.6, 1.05), r.uniform(0, 3))
        [wares.pole(m, (g*.20*c-y*s-.012*c, g*.20*s+y*c, z), (g*.20*c-y*s+.012*c, g*.20*s+y*c, z), .112, 'rope', 7) for g in (-1, 1)]
    m.solid((0, 0, .11), (.86, .46, .22)); m.solid((0, 0, .32), (.86, .2, .2), .10); return m


def mending():
    """Tile and river stone for the wall, as the last mason left it: sorted, half used, a hod on top."""
    import sys; sys.path.append(str(SITE/'interior')); from roomshell import blockstone
    m = Mesh(); r = np.random.default_rng(5)
    heap = ((-.9, .2, 0, .62, .1), (-.2, .25, 0, .7, -.15), (-.55, .2, .36, .6, .3), (-.95, -.5, 0, .5, .5))
    for x, y, z, w, t in heap: blockstone(m, (x, y, z-.03*(z == 0)), (w, .44, .38), t, 'ashlar', np.array([.96, .92, .84])*r.uniform(.82, 1.02), int(r.integers(99)), e=.035)
    for i in range(5):          # what the chisel took off lies round them
        a = r.uniform(0, 6.3); w = r.uniform(.07, .15); blockstone(m, (-.55+.80*math.cos(a), -.08+.62*math.sin(a), -.012), (w, w*.7, w*.55), r.uniform(0, 3), 'ashlar', np.array([1., .96, .88])*r.uniform(.8, 1.), i, e=.02)
    trunk(m, (-.62, .10, .765), (-.36, .20, .765), .016, .014, .95, 5); m.lathe('spar', (-.33, .21, .735), [(.052, 0), (.062, .05), (.058, .12), (0, .125)], 7, .8)          # his mallet, left on the top stone
    m.hulls, m.boxes = [], []; [m.solid((x, y, z+.16), (w, .44, .38), t) for x, y, z, w, t in heap]          # each thing is solid by itself: one block over the heap stood out over the gaps
    for g, at, t in ((wares.tiles(1), (.75, .25, 0), .1), (wares.tiles(2), (.8, -.5, 0), 1.4), (wares.basket('salt', .24, .28), (.1, -.55, 0), 0.)): lo, hi = g.bounds(); g.hulls, g.boxes = [], []; g.solid((lo+hi)/2, hi-lo-[.06, .06, .02]); m.add(g, at, t)
    return m


def covered():
    """The one cart nobody opens: a hand cart under a mat, corded down."""
    m = Mesh().add(wares.cart(('sack',), 4)); N = 6; A = np.linspace(0, math.pi, N); X = np.linspace(-.62, .82, 4)
    from carpentry import REED
    va, vb = REED.v('mat', .97), REED.v('mat', .03); P = lambda y, t: np.array([-.56*math.cos(t), y, .70+.68*math.sin(t)**.8])
    for y0, y1 in zip(X, X[1:]):
        for i, (a, b) in enumerate(zip(A, A[1:])): q = [P(y0, a), P(y1, a), P(y1, b), P(y0, b)]; n = np.cross(q[1]-q[0], q[3]-q[0]); q = q if n@(q[0]-[0, y0, .6]) > 0 else [q[1], q[0], q[3], q[2]]; m.quad('reed', *q, [(i*.2, va), (i*.2, vb), (i*.2+.2, vb), (i*.2+.2, va)], .8+.06*(i % 3))
    for y, f in ((X[0], 1), (X[-1], -1)): m.poly('reed', [P(y, t) for t in A[::f]], [(.3*math.cos(t), REED.v('mat', .5+.4*math.sin(t)-.2)) for t in A[::f]], .42)
    from lite import craft; from carpentry import ROPE
    for y in (-.3, .1, .5): craft.rope(m, [P(y, t)*[1.02, 1, 1.01] for t in A], .016, ROPE, sides=3, tail=False)
    m.solid((0, .1, .7), (1.2, 1.5, 1.4)); return m


# piece: how it is made, its breadth and depth
MADE = dict(CrateShut=(lambda: wares.crate(.8, .6, .5, None, 3), .84, .64), CrateRope=(lambda: wares.crate(.72, .52, .46, None, 5).add(wares.coil(.23, 3), (.02, 0, .48)), .76, .56), Barrel=(lambda: wares.barrel(seed=2), .6, .6), Jar=(lambda: wares.jar('sea', .78, .25, 1, True), .54, .52), Coil=(lambda: wares.coil(), .62, .62), Sacks=(lambda: wares.pile(2, 3), .9, 1.25), Timber=(lambda: wares.timber(2.6, 9, 2), 2.7, .75), Pail=(lambda: wares.pail(1), .36, .36), Faggot=(faggots, 1., .56), HandCart=(lambda: wares.cart(('jar', 'sack'), 1), 1.25, 2.4), Airing=(airing, 3.5, .5), Mending=(mending, 2.5, 1.8), NightCart=(covered, 1.3, 2.4), Netting=(lambda: wares.netting(2), 1.2, .6), Basket=(lambda: wares.basket(None, .27, .34), .62, .6), Rolls=(lambda: wares.rolls(3), .9, .6))
H = math.pi/2
# space, piece, x, y, yaw; a second name is what stands on it
WARES = [('FortYard', 'Mending', -260.6, -41.6, H), ('FortYard', 'Timber', -262.4, -29.6, H), ('FortYard', 'Airing', -258.6, -28.2, .12), ('FortYard', 'Faggot', -252.2, -24.1, 0.),
         ('FortYard', 'CrateShut', -240.9, -45.5, .06), ('FortYard', 'CrateShut', -241.9, -45.4, -.1), ('FortYard', 'CrateRope', -241.3, -44.7, .3), ('FortYard', 'Barrel', -233.0, -45.8, .3), ('FortYard', 'Barrel', -232.3, -45.7, 1.3), ('FortYard', 'Coil', -233.8, -45.3, .4), ('FortYard', 'HandCart', -234.6, -41.9, 1.9), ('FortYard', 'Sacks', -231.2, -44.6, .1),
         ('FortYard', 'Jar', -248.3, -24.2, 0.), ('FortYard', 'Pail', -231.4, -28.4, .5), ('FortYard', 'Jar', -240.0, -24.1, .8), ('FortYard', 'Jar', -260.2, -45.8, .4), ('FortYard', 'Basket', -259.4, -45.8, 0.), ('FortYard', 'Rolls', -230.4, -24.6, .3), ('FortYard', 'CrateShut', -229.6, -25.6, 1.4), ('FortYard', 'Faggot', -262.6, -45.6, H),
         ('FortToll', 'CrateShut', -218.6, -29.7, .2), ('FortToll', 'Barrel', -217.7, -29.6, 0.), ('FortToll', 'Basket', -217.0, -30.4, 0.), ('FortToll', 'Sacks', -222.6, -39.9, .4), ('FortToll', 'NightCart', -219.4, -40.0, 2.5),
         ('FortJetty', 'CrateRope', -205.6, -28.4, .1), ('FortJetty', 'Coil', -194.6, -26.6, .4), ('FortJetty', 'Netting', -204.9, -11.0, H), ('FortJetty', 'Barrel', -205.6, -30.2, .4), ('FortJetty', 'Pail', -195.2, -19.3, 1.),
         ('FortWest', 'Faggot', -268.3, -30.6, .3), ('FortWest', 'Barrel', -268.2, -39.6, .2),
         ('FortWalk', 'Barrel', -225.3, -54.7, 0.), ('FortWalk', 'CrateShut', -264.65, -54.8, 0.), ('FortWalk', 'Coil', -243.6, -53.7, 0.)]
# space, the game's piece, x, y, yaw it looks along (sin, -cos), role, user, why
HELD = [('FortYard', 'armour bench', -245.9, -50.9, math.pi, 'station', 'the quartermaster', "the garrison's armour is mended here, and nobody is shown the rust"), ('FortYard', 'grindstone', -244.6, -47.6, math.pi, 'station', 'the garrison', 'edges are kept here'),
        ('FortYard', 'straw post', -238.2, -37.6, -H, 'store', 'the captain', "the captain's straw man for beginners"), ('FortYard', 'weapon rack', -262.9, -26.6, H, 'store', 'the garrison', 'drill spears, taken up on the way to the square'), ('FortYard', 'shield stand', -238.4, -31.6, 0., 'store', 'the captain', "shields for the captain's pupils"),
        ('FortYard', 'back bench', -262.7, -31.9, H, 'seat', 'the watch', 'the bench in the shade, for whoever is off watch'), ('FortYard', 'store barrel', -257.8, -24.2, 0., 'container', 'the garrison', 'salt fish for the week'), ('FortYard', 'tall jar', -243.6, -24.2, 0., 'store', 'the captain', 'oil for the lamps'), ('FortYard', 'chopping block', -237.6, -43.7, .4, 'station', 'the garrison', 'wood for the brazier is split here'),
        ('FortYard', 'fish frame', -258.6, -43.4, .2, 'store', 'the gaoler', 'eels dry here for the cells and for the ducks'),
        ('FortToll', 'small table', -214.6, -34.6, -2.4, 'table', 'the toll guard', 'baskets are opened on it'), ('FortToll', 'stool', -213.5, -34.0, .7, 'seat', 'the toll guard', 'he sits to count, never to search'), ('FortToll', 'deep basket', -214.9, -32.8, 0., 'store', 'the toll guard', 'what was taken today'),
        ('FortJetty', 'fish basket', -195.0, -30.9, 0., 'store', 'the watch', "the night's catch"), ('FortJetty', 'net basket', -205.7, -29.3, 0., 'store', 'the watch', 'lines and hooks'), ('FortJetty', 'stool', -196.6, -24.7, 2., 'seat', 'the boat hand', 'where the boat hand mends nets'), ('FortJetty', 'store barrel', -195.0, -11.0, 0., 'container', 'the watch', 'water and hard bread for the boat'),
        ('FortWest', 'bench', -270.6, -41.0, -3.0, 'seat', 'the night guard', 'the night guard sits by his supper, his back to the roots, and watches the road come out of the trees'), ('FortWest', 'store barrel', -268.4, -40.9, -H, 'container', 'the night guard', 'his supper is kept in it'),
        ('FortToll', 'fort pike stand', -221.2, -29.7, 0., 'store', 'the toll guard', 'pikes to bar the road with; in ten years it has been barred twice'), ('FortWest', 'fort pike stand', -269.0, -29.2, 0., 'store', 'the night guard', 'the long ones, for whatever comes out of the trees on four legs'),
        ('FortJetty', 'fort oar rack', -205.2, -17.4, H, 'store', 'the boat hand', 'oars and a boathook for the watch boat, off the wet boards'),
        ('FortWalk', 'stool', -244.4, -53.6, 0., 'seat', 'the watch', 'a stool where the parapet is low'), ('FortWalk', 'store barrel', -246.6, -54.2, H, 'container', 'the watch', 'arrows and dry cord')]
GOODS = [('FortToll', 'small table', 'papers', 'the toll guard', 'some', 'knots waiting to be tied, coin counted'), ('FortYard', 'CrateShut', 'tools', 'the quartermaster', 'few', 'left on the crate while the rest is carried in'), ('FortJetty', 'CrateRope', 'stores', 'the watch', 'few', 'come off the boat with the rest'), ('FortWalk', 'CrateShut', 'kitchen', 'the watch', 'few', 'bread and a cup, for the long turn')]
PEOPLE = [('FortYard', 'the captain', (-245.0, -33.2), 0., 'teaches shield to two soldiers'), ('FortYard', 'a soldier', (-246.4, -35.6), math.pi, 'learns'), ('FortYard', 'a second soldier', (-243.7, -35.8), math.pi, 'learns'), ('FortYard', 'the quartermaster', (-239.4, -44.6), math.pi, 'counts crates'), ('FortYard', 'the gaoler', (-256.0, -44.4), math.pi, 'feeds the ducks'),
          ('FortToll', 'the toll guard', (-217.2, -32.6), .8, 'stops carts; by night another has his place'), ('FortToll', 'the second guard', (-222.8, -38.9), H, 'keeps the gate'), ('FortJetty', 'the boat hand', (-180.4, -22.0), H, 'minds the watch boat'), ('FortWest', 'the night guard', (-268.6, -37.6), -H, 'watches the trees'), ('FortWalk', 'a soldier on watch', (-240.6, -54.4), 0., 'leans on the parapet')]


def place(p):
    """Puts the wares, returns the rows of the record: {space: [row]}."""
    out = {k: [] for k in SPACES}; F = {k: Free(p, k) for k in SPACES}; from furnish.put import table; size = lambda n: (table().get('pieces') or table())[n]['size']; front = lambda n: (table().get('pieces') or table())[n].get('front'); lost = []
    for s, who, at, yaw, does in PEOPLE: F[s].busy = F[s].busy.union(Point(at).buffer(.38)); out[s].append(dict(person=who, at=(*at, F[s].at(*at)), yaw=yaw, does=does))
    for s, n, x, y, a, role, who, why in HELD:
        w, d, h = size(n); w, d = (d, w) if front(n) in ('-x', '+x', 'x') else (w, d); q = F[s].fit(x, y, a, w+.06, d+.06)          # a piece used from its end is as wide as it is long
        if q is None: lost.append((s, n)); continue
        out[s].append(dict(piece=n, at=(*q, F[s].at(*q)), yaw=a, size=(w+.06, d+.06), high=h, role=role, user=who, why=why))
    for s, n, x, y, a in WARES:
        f, w, d = MADE[n]; q = F[s].fit(x, y, a, w, d)
        if q is None: lost.append((s, n)); continue
        n in p.pieces or p.piece(n, f()); z = F[s].at(*q); p.put(n, (*q, z-.01), a, 1., s); lo, hi = p.pieces[n].bounds(); out[s].append(dict(ware=n, at=(*q, z), yaw=a, size=(w, d), high=float(hi[2])))
    lost and print('no room for', lost); p.dressing = out; return out
