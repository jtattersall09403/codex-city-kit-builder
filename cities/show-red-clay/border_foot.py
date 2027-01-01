"""The foot of Stormhold: Dunmer stone on two shelves with a bridge between, an Argonian's round house below, the elves' white arch behind the fall."""
import math

from base import DEG, Scene, np
import border
import clay
import earth
import houses
import yard
from lite import craft, wares, works
from lite.mesh import Mesh
from stock import BORDER, DUNMER, DYES, FIBRE, GLASS_, METAL, OCHRE, SHELF, SLIP, TROD, VINE, WHITE, WOOD


def ground(x, y): return .05*np.sin(x*.4)*np.sin(y*.3)-1.5*np.exp(-((x-2.6)/2.2)**2)*np.clip((14-y)/3, 0, 1)*np.clip((y+40)/4, 0, 1)-1.3*np.exp(-((x-2.6)/6.)**2-((y-7.5)/4.)**2)


def ivy(sc):
    """Green out of the joints of the old stone: up the shelves from the ground, and over their edges."""
    from lite import climber
    from lite.mesh import Face
    m = Mesh(); wall = lambda x0, x1, y0, y1, z: Face((x0, y0, 0), (x1, y0, 0), (x0, y1, z), (x1, y1, z)); f, e = wall(-19., -2., 4.42, 4.68, 5.2), wall(6.2, 19.1, 5.50, 5.76, 5.2)
    for i, (F, x, h, w) in enumerate(((f, 5.2, 4.4, 3.0), (f, 9.4, 3.2, 2.2), (f, 12.6, 2.4, 2.0), (f, 16.0, 5.0, 2.8), (e, 1.2, 3.0, 2.0), (e, 3.6, 4.8, 3.0), (e, 8.6, 3.4, 2.4), (e, 12.0, 4.4, 2.6))): climber.climb(m, F, x, VINE, high=h, wide=w, seed=i+3)
    F, E = wall(-19., -2., 4.34, 4.34, 5.75), wall(6.2, 19.1, 5.36, 5.36, 5.75)
    for i, (G, a, b, d) in enumerate(((F, .8, 3.4, 2.6), (F, 6.8, 9.6, 2.2), (F, 11.4, 15.2, 2.8), (E, .4, 3.0, 2.6), (E, 5.4, 9.4, 2.2), (E, 10.6, 12.6, 2.9))): climber.spill(m, G, a, b, VINE, drop=d, back=.3, seed=i+20)
    sc.put('ShelfClimber', m)


def beds(q, seed=0, thick=1.7, joint=4.2, out=.62):
    """A mass of rock out of a plain solid: beds that stand proud or lie back, parted by joints into blocks, each with its own face."""
    g = np.random.default_rng(seed+40); T = g.random((64, 64)).astype('f4'); A = g.uniform(.6, 1.4, 64)
    def f(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]; w = z+.35*np.sin(x*.31+seed)+.22*np.sin(y*.5+x*.17); e = np.cumsum(A)*thick; i = np.searchsorted(e, w+6.)
        u = x+.7*y+.5*np.sin(z*.4)+i*1.13; k = np.floor(u/joint/A[(i*7) % 64]); n = T[i % 64, k.astype(int) % 64]; r = np.minimum(np.abs(e[np.clip(i, 0, 63)]-w-6.), np.abs(w+6.-e[np.clip(i-1, 0, 63)])); t = np.abs(u/joint/A[(i*7) % 64]-k-.5); crack = .30*np.exp(-(r/.10)**2)+.30*np.clip((t-.45)/.05, 0, 1)
        up = np.clip((q.hi[2]-z-.9)/2., 0, 1); return (q(P)-out*up*(n-.75)*np.clip(r/.16, .35, 1)+crack*np.maximum(up, .3))*.7
    return clay.Shape(f, np.asarray(q.lo)-.3, np.asarray(q.hi)+.3)


def bank_stones(m, g):
    """Stones the stream left along its banks: broken out of the bed of the hill behind, no two alike, half sunk, dark where the water has been, in twos and threes and not in rows."""
    from scipy.spatial import ConvexHull
    at = [(2.6+sg*g.uniform(1.6, 3.4), g.uniform(-25, -5)) for sg in (-1, 1) for _ in range(9)]
    for x0, y0 in at:
        for e in g.choice((.05, .08, .13, .22, .42), int(g.integers(2, 7)), p=(.3, .3, .22, .13, .05)):
            x, y = x0+g.normal()*.45, y0+g.normal()*.7; z = float(ground(np.float64(x), np.float64(y))); Q = g.normal(size=(15, 3)); Q /= np.linalg.norm(Q, axis=1)[:, None]; Q = Q*e*g.uniform(.8, 1.1, (15, 1))*[1, g.uniform(.6, .95), g.uniform(.45, .75)]; a = g.uniform(0, 6); Q = Q @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])+[x, y, z+e*.12]; H = ConvexHull(Q); T = Q[H.simplices]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); f = (n*(T.mean(1)-Q.mean(0))).sum(1) < 0; T[f] = T[f][:, ::-1]; n[f] *= -1; n /= np.linalg.norm(n, axis=1)[:, None]
            C = Q.mean(0); N = T-C; N /= np.linalg.norm(N, axis=-1, keepdims=True); N = N*.45+n[:, None]*.55; N /= np.linalg.norm(N, axis=-1, keepdims=True); w = np.abs(n).argmax(1); U = np.stack([np.delete(t, k, 1) for t, k in zip(T, w)])/4.+g.random(2); wet = np.clip((T[..., 2]-z)/.10, .45, 1); m.tris('RcRock', T, U, (wet*g.uniform(.55, .85))[..., None]*np.array([.92, .92, .95]), N)


def make():
    sc = Scene('border_foot', (200, 200)); sc.hour = 'forenoon'; sc.ground = ground; Z = 5.4
    w = border.stone('ShelfWest', 70); border.stone_block(w, (-10.5, 9.), 17., 9., Z, course=(3.2,), crown=.4, ribs=False); border.stone_stair(w, (-19.6+1., -2.8, 0), (-19.6+1., 6.0, Z+.15), 2.2); w.b.put(border._lean((-19.4, 9., -.8), (4., 9., Z+.95), .02), k=0.)
    w.b.dig(clay.block((-18.6, 5.2, Z+.7), (2.2, 1.6, 1.2), 0, .02), k=0.); w.b.dig(clay.block((-1.7, 8.2, Z+.7), (2.4, 1.7, 1.2), 0, .02), k=0.); w.b.flat(clay.block((-10.8, 9., Z-.1), (18.6, 7.4, .3), 0, .01)); w.m.solid((-19.4, 9., Z/2), (4., 9., Z)); sc.site(w, 5200, h=.16)
    h = border.stone('Hall', 71); border.stone_block(h, (-12.2, 9.8), 9., 6.2, 4.4, Z, .075, course=(3.5,), steps=2, horns=True); border.stone_door(h, (-12.2, 6.68, Z+.05), -90*DEG, id='red-clay/hall/out'); [border.slit(h, (x, 6.95, Z+1.9), -90*DEG) for x in (-15., -9.4)]; border.slit(h, (-7.96, 9.8, Z+1.9), 0.); sc.site(h, 7000, h=.12)
    t = border.stone('Tower', 72); border.stone_block(t, (-3.9, 10.9), 4.8, 4.8, 10.2, Z, .055, course=(3.6, 7.2), steps=2, horns=True); [border.slit(t, (-3.9, 8.68+.055*q, Z+q), -90*DEG) for q in (2.0, 5.4, 8.4)]; border.slit(t, (-1.88, 10.9, Z+5.4), 0.); sc.site(t, 6200, h=.12)
    e = border.stone('ShelfEast', 73); border.stone_block(e, (12.6, 9.6), 13., 8., Z, course=(3.2,), crown=.4, ribs=False); e.b.dig(clay.block((6.9, 8.2, Z+.7), (2.4, 1.7, 1.2), 0, .02), k=0.); e.b.flat(clay.block((12.6, 9.6, Z-.1), (11.6, 6.6, .3), 0, .01)); border.stone_block(e, (14.8, 10.4), 5.6, 5.6, 5.6, Z, .07, course=(3.6,), steps=2, horns=True); [border.slit(e, (14.8, 7.72+.07*q, Z+q), -90*DEG) for q in (2., 4.9)]; sc.site(e, 7500, h=.15)
    sc.small('Span', border.span((-2.5, 8.2, Z+.06), (7.2, 8.2, Z+.06), 1.7, .35), (0, 0, 0, 0))
    c = earth.Site('Cliff', 74, DUNMER, BORDER, uneven=(.30, 4.), hand=(.05, .7), rain=(.10, 1.6)); c.b.flat_ = None; c.b.put(*[beds(q, i) for i, q in enumerate((clay.block((-10.8, 18.5, 5.8), (21., 8., 14.6), 0, 1.0), clay.block((16.2, 18.5, 5.8), (20., 8., 14.0), 0, 1.0), clay.block((2.6, 21.5, 5.), (9., 5., 11.8), 0, .6)))], clay.block((2.6, 22.6, 4.2), (42., 3.4, 14.0), 0, .8), k=.25); c.b.rule(lambda C, n: (n[:, 2] > .72) & (C[:, 2] > 8.), 'RcMud', (.62, .80, .44)); c.b.rule(lambda C, n: n[:, 2] > -2, 'RcRock'); c.m.solid((-9., 18.5, 5.), (23., 7.4, 12.6)); c.m.solid((14.5, 18.5, 5.), (19., 7.4, 11.6)); sc.site(c, 26000, h=.17)
    a = border.stone('Arch', 75, WHITE); border.white_arch(a, (2.6, 17.4, -.6), -90*DEG, 4.6, 8.2, 1.1); border.white_arch(a, (2.6, 14.6, -.6), -90*DEG, 3.4, 5.4, .9, broken=True); sc.site(a, 8000, h=.12); b_ = border.stone('ArchHigh', 79, WHITE); border.white_arch(b_, (.6, 20.6, 10.8), -90*DEG, 3.0, 6.4, .8); border.white_arch(b_, (4.6, 21.6, 10.6), -90*DEG, 3.0, 5.2, .8, broken=True); sc.site(b_, 6000, h=.12)
    m = earth.Site('Foot', 76, 'RcMud', BORDER, uneven=(.06, 1.7), rain=(.02, 1.2), hand=(.02, .5)); [craft.member(m.m, np.array(p_)+q_, np.array(r_)+q_, .16, .30, WOOD, 'beam0', col=.8, seed=i, arris=.015) for i, (p_, r_) in enumerate((((-5.05, -13.8, .10), (-6.40, -12.0, 1.24)),)) for q_ in (np.array([.76, .57, 0]), np.array([-.76, -.57, 0]))]; earth.terrace(m, (-8.6, -5.4), 6.4, 0, 1.1); earth.stair(m, [(-5.2, -13.6, 0), (-6.4, -12.0, 1.1), (-6.9, -11.2, 1.1)], 1.7); sc.site(m, 9000, h=.10)
    sc.part('HerbHut', 77, 9000, lambda s: houses.round_house(s, (-8.8, -5.2), 3.8, 1.1, -72*DEG, windows=(-128*DEG, -18*DEG, 120*DEG), band='teeth', seed=5, rise=2.9, mat=OCHRE, over=1.0, shag=1.2) or s.age.update(damp=.75, high=.75, stain=.5, mottle=.22), wall=OCHRE, climate=BORDER)
    sc.yard('StreetFloor', ground, (-6.2, -13.0), 5.6, 3.4, .1, 11, 'RcTrodden', (.86, .80, .74), ways=(([(-11., -13.), (-5.4, -14.2), (-1., -12.2)], 1.9), ([(-5.2, -13.8), (-5.8, -12.6)], 1.7)), wet=((-8., -14.4, .9), (-2.8, -13.8, .8)), stones=60); [sc.yard(k_, ground, c_, 3.9, 7.4, t_, n_, 'RcBank', (.62, .58, .54), ways=(), wet=w_, stones=130, step=.24, lift=.10, clods=.035, slick='RcWet') for k_, c_, t_, n_, w_ in (('BankWest', (-1.5, -22.6), .06, 13, ((.6, -18.5, 1.1), (.5, -21., 1.2), (.6, -24., 1.2), (.4, -27., 1.2))), ('BankEast', (6.6, -22.4), -.05, 14, ((4.7, -18.5, 1.1), (4.8, -21.2, 1.2), (4.7, -24.2, 1.2), (4.9, -27., 1.1))))]; sc.yard('StallFloor', ground, (10.2, -11.2), 4.8, 3.6, .2, 12, 'RcTrodden', (.86, .80, .74), ways=(([(5.6, -11.6), (9.4, -13.6), (14.6, -12.4)], 1.9),), wet=((12.6, -9.8, .9),), stones=50); g__ = np.random.default_rng(4); st_ = Mesh(); bank_stones(st_, g__); sc.put('BankStones', st_)
    p = earth.Site('Quay', 78, 'RcMud', BORDER, uneven=(.05, 1.7)); yard.bench(p, [(-1.2, -9.), (-.9, -7.), (-1.1, -5.)], 0.); sc.site(p, 700, h=.12); sc.small('LowSpan', border.span((-1.0, -11.8, .12), (6.4, -11.4, .12), 1.8, -.25, 4), (0, 0, 0, 0))
    sc.small('Granary', yard.granary(seed=4), (-15.6, -8.6, 0, 40*DEG), (9.6, -7.4, 0, -60*DEG)); L, F = wares.lantern('box', 'post', METAL, glass(), FIBRE, WOOD, high=2.9); sc.small('LampPost', L, (-3.4, -13.2, 0, 0), (7.8, -9.4, 0, 1.), (-15.6, 2.6, 0, .5), (-6.9, 5.4, Z+.05, 0)); [wares.burn(sc.fires, f'lamp-{i}', p, y, fixture='LampPost') if False else sc.fires.extend(lamp(F, i, p, y)) for i, (p, y) in enumerate((((-3.4, -13.2, 0), 0), ((7.8, -9.4, 0), 1.), ((-15.6, 2.6, 0), .5), ((-6.9, 5.4, Z+.05), 0)))]
    sc.small('Stall', works.canopy(3.2, 2.4, DYES, 'yellow', WOOD, FIBRE), (10.6, -12.4, 0, .25), (4.6+6., -2.6, 0, -1.2)); sc.small('Counter', counter(), (10.6, -12.2, 0, .25), (10.6, -2.6, 0, -1.2)); sc.small('Jar', wares.jar(SHELF, 'ware0', .86, .28), (-5.2, -9.0, 1.1, 0), (-11.4, -9.6, 1.1, 1), (8.6, -13.2, 0, 2)); sc.small('JarB', wares.jar(SHELF, 'ware1', .62, .22), (-4.7, -8.4, 1.1, 0), (12.5, -13., 0, 1)); sc.small('Boat', works.boat(5.2, 1.4, .56, WOOD, 'smooth', FIBRE), (2.6, -17.5, -.58, 90*DEG))
    sc.waters = [([(-90, -90), (90, -90), (90, 90), (-90, 90)], -.62)]; sc.bare = lambda x, y: np.clip(1.7-np.hypot(x, y+3)/14, 0, 1)
    sc.views = {'front': ((3.5, -31, 2.0), (-.6, 6, 5.2), 26), 'west': ((-29, -15, 1.9), (-6, 5, 4.6), 26), 'east': ((25, -18, 1.9), (0, 4, 4.6), 26), 'house': ((-1.6, -16.8, 1.7), (-8, -4, 2.6), 24), 'shelf': ((-15.6, 5.4, Z+1.75), (4, 9.4, Z+1.9), 20), 'under': ((1.0, -4.5, 1.7), (2.8, 16, 4.6), 22), 'back': ((-26, 27, 9.), (0, 6, 7.), 26)}; ivy(sc); sc.grove(20, 54, 90, 9, [(2.6, -16, 6), (0, 13, 21), (-9, -5, 8), (10, -10, 7)], wet=-1.2, sun=150); sc.meadow(12, 36, 190, 9, [(2.6, -14, 5), (-8.7, -5.2, 7.5), (10.5, -9, 7), (0, 12, 22), (3.5, -30, 4), (-5, -13, 3)], wet=-.5); sc.grow('fern', .85, *[(x, y) for x, y in ((-18.4, 4.2), (-14.2, 4.), (-11.2, 4.1), (-6.6, 4.3), (-3.2, 3.6), (7.2, 5.2), (11., 5.3), (15.6, 5.2), (18.6, 5.4), (-2.2, -2.), (.2, .8), (5.6, 1.2), (-1., -14.6), (6.4, -14.8), (-14.8, -4.), (-13.6, -10.4), (-3.6, -4.2))]); sc.grow('leafy', 1.1, (-15.8, 4.2), (13.4, 5.1), (-.6, -1.6), (6.2, -3.4), (-16.4, -6.4)); sc.grow('grass', .5, *[(-8.6+7.*math.cos(a), -5.4+7.*math.sin(a)) for a in np.arange(0, 6.2, .33) if abs(a-5.) > .4], *[(x, 4.25+.3*math.sin(x*3)) for x in np.arange(-18, -2.4, .8)], *[(x, 5.35+.2*math.sin(x*3)) for x in np.arange(6.6, 19, .8)]); return sc


def lamp(F, i, p, y):
    from lite import wares
    out = []; wares.burn(out, f'border-lamp-{i}', p, y, fixture='LampPost') if False else None
    for n, f in enumerate(F): c, s = math.cos(y), math.sin(y); q = f['at']; out.append({**f, 'id': f'border-lamp-{i}-{n}', 'at': [round(p[0]+q[0]*c-q[1]*s, 3), round(p[1]+q[0]*s+q[1]*c, 3), round(p[2]+q[2], 3)], 'fixture': 'LampPost', 'light': True})
    return out


def glass():
    from lite import craft
    return craft.Stock(GLASS_, {'pane': (.1, .9)}, 1., 'glass')


def counter():
    from lite import cover, craft
    m = Mesh(); cover.boards(m, (-1.2, -.4), (1, 0), (0, 1), 2.4, .75, .92, WOOD, wide=.2, thick=.05); [craft.member(m, (x, y, -.1), (x, y, .87), .12, .12, WOOD, 'beam0', col=.8, seed=int(x*5+y*9), arris=.01) for x in (-1.05, 1.05) for y in (-.3, .25)]; cover.reed_wall(m, (-1.15, -.36), (1.15, -.36), .05, .80, FIBRE, ragged=.02); m.solid((0, -.02, .9), (2.4, .75, .07)); [m.solid((x, 0, .42), (.14, .7, .84)) for x in (-1.05, 1.05)]; return m
