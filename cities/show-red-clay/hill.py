"""The potters' hill: one heaped mound with a potter's house, a dyers' shop and a kiln that climbs it, a drying tower and its pools."""
import math

from base import DEG, Scene, np
import clay
import earth
import houses
import kilns
import living
import yard
from lite import wares, works
from lite.mesh import Mesh
from stock import BANDS, FIBRE, SHELF, OCHRE, RED, SLIP, WOOD

AT = (0., 0.)
KILN = [(16.2, -8.5, .1), (14.2, -4.6, 1.0), (12.0, -.9, 2.05), (9.4, 2.4, 3.2)]


def make():
    sc = Scene('hill', AT); sc.hour = 'dusk'; T0, T1, T2 = (0, 0), (-1.4, 3.4), (-2.2, 5.6); s = earth.Site('Hill', 5, rain=(.10, 1.3))
    earth.terrace(s, T2, 4.6, 4.6, 7., mat=SLIP, tint=(1., .80, .72), band='eggs', lip=.16, ribs=.10); earth.terrace(s, T1, 8.4, 2., 4.6, mat=OCHRE, band='roots', lip=.17, ribs=.12); earth.terrace(s, T0, 13., 0, 2., mat=RED, tint=(.98, .95, .94), lip=.18, ribs=.18)
    s.b.add(clay.bank([(15.6, -7.4, .2), (14.2, -4.6, .8), (12.0, -.9, 1.85), (9.4, 2.4, 3.), (7., 5., 3.9)], 3.6, -.8, .4, .5), k=.6)
    P, w = earth.climb(T0, 13., 2., -83*DEG, 1, w=2.0); earth.stair(s, P, w, kerb=.36); P, w = earth.climb(T1, 8.4, 4.6, -112*DEG, -1, z0=2.); earth.stair(s, P, w); P, w = earth.climb(T2, 4.6, 7., -128*DEG, 1, z0=4.6, w=1.3); earth.stair(s, P, w); a = -50*DEG; o = np.array([math.cos(a), math.sin(a)]); s.b.dig(clay.door((*(np.array(T1)+o*8.3), 2.), a+90*DEG, 2.1, 2.7, 3.0), k=.02); s.b.rules.insert(0, (lambda C, n: np.abs((C[:, :2]-(np.array(T1)+o*8.3)) @ [-o[1], o[0]]) < 1.2, OCHRE, .5)) if False else None; 
    for q, z in ((-28, 1.1), (-150, 1.3), (-170, 1.), (-128, 1.2), (150, 1.1), (60, 1.2)): s.b.mark((13.2*math.cos(q*DEG), 13.2*math.sin(q*DEG), z), (math.cos(q*DEG), math.sin(q*DEG), .1), 2.2, 1.5, 'moss-2', deep=1.2, tint=.8)
    rims = []
    for q in (-118, -109, -100):          # stores cut in the foot of the hill, each with a limed arch pressed on before it
        e = np.array([math.cos(q*DEG), math.sin(q*DEG)]); p = np.r_[e*12.75, .06]; f = clay.door(np.r_[e*13.32, 0.], (q+90)*DEG, 2.0, 1.72, .62, low=.3); s.b.put(f, k=.05); g_ = clay.door(np.r_[e*13.36, 0.], (q+90)*DEG, 2.06, 1.76, .80, low=.3); s.b.rule(lambda C, n, g_=g_: g_(C.astype('f4')) < 0, SLIP, (.90, .82, .74), g_); s.b.dig(clay.door(np.r_[e*12.95, .06], (q+90)*DEG, 1.4, 1.42, 2.2), k=.05); s.soot.append((*e*12.2, 1.3, .4)); rims.append((np.r_[e*13.5, .02], q)); s.m.add({-118: living.firewood(1.0, 16, .07, .7, 4), -109: living.basket(.30, .50, True, 21), -100: living.basket(.32, .36, False, 22, 'roots')}[q], (*e*13.0, .08), q*DEG+math.pi/2)
    [houses.rim(s.framed((math.cos(q*DEG), math.sin(q*DEG), 0), p_[2]+.5), p_, q*DEG, 1.62, 1.60, .15, SLIP, (.80, .74, .68), False, int(-q), down=.3, on=s.b) for p_, q in rims]; s.flooded((.34, .62)); s.climate = HOT_WET; sc.site(s, 32000, h=.13)
    sc.part('Potter', 11, 9000, lambda s: houses.round_house(s, (-7.2, -6.0), 3.9, 2., door=-58*DEG, windows=(-112*DEG, -8*DEG, 168*DEG), band='steps', seed=11, rise=2.9, over=1.05, shag=1., smoke=True)); a = -50*DEG
    sc.part('Shop', 12, 7000, lambda s: houses.front(s, (-1.4+8.0*math.cos(a), 3.4+8.0*math.sin(a)), a, 5.6, 3.1, 2., band='water', over=.9, tall=True), wall=OCHRE); sc.part('Shelter', 13, 3000, lambda s: shelter(s, T2, 7.))
    sc.part('Climber', 14, 10500, lambda s: (kilns.climbing_kiln(s, KILN, (1.9, 2.35), door=(1, -28*DEG)), earth.stair(s, [(19.9, -7.6, 0.), (18.3, -6.75, 1.), (17.5, -6.35, 1.), (16.4, -5.8, 1.)], 1.7)), h=.11)
    for i, (x, y, a, lit) in enumerate(((5.6, -17.0, -96, 1), (9.4, -16.2, -80, 'embers'), (13.0, -14.4, -62, 'embers'), (1.7, -16.6, -108, 'embers'))): sc.part(f'Kiln{i}', i, 3200, lambda s: kilns.kiln(s, (x, y), 0., 1.2+.1*(i % 2), 2.05, a*DEG, lit, i), h=.08)
    sc.part('SmallHouse', 23, 4800, lambda s: closed(s, (-2.6, -2.7), 2.15, 4.6, -104*DEG, 'teeth', 23, 2.0, (-40*DEG, -168*DEG), True)); sc.part('SideHouse', 24, 4800, lambda s: closed(s, (4.7, 1.9), 1.95, 4.6, -44*DEG, 'eels', 24, 1.9, (20*DEG,), jars=-1), wall=OCHRE)
    sc.part('RoadHouse', 25, 7000, lambda s: closed(s, (-13.2, -15.4), 3.2, 0., -48*DEG, 'water', 25, 2.5, (-100*DEG, 5*DEG)))
    b = -152*DEG; sc.part('UpperHouse', 22, 6000, lambda s: houses.front(s, (-1.4+7.7*math.cos(b), 3.4+7.7*math.sin(b)), b, 6.4, 3.0, 2., windows=(-2.0, 0., 2.0), band='hands', leaf=None, over=1., tall=True), wall=OCHRE)
    sc.part('Oven', 15, 4600, lambda s: kilns.oven(s, (-1.2, -9.4), 2., -112*DEG), h=.05); t = (-16.8, 6.4); sc.part('Tower', 16, 5000, lambda s: houses.tower(s, t, 1.8, 0., 9.4, None, (.5, -.35), poles=5, band='eels', rim=.28, windows=((-150*DEG, 3.4), (-60*DEG, 5.6), (170*DEG, 6.6))), rain=(.05, .9))
    C = {'red': (.40, .05, .03), 'yellow': (.56, .33, .04), 'blue': (.05, .13, .26)}
    for i, (c, r, k) in enumerate((((-20.6, 1.2), 1.9, 'red'), ((-16.4, .2), 1.6, 'yellow'), ((-19.4, -3.2), 1.5, 'blue'))): sc.part('Pool'+k.title(), 17+i, 3000, lambda s: yard.pool(s, c, r, 0., C[k], seed=int(r*10)), h=.07)
    def roots(s): yard.root(s, [(-10.9, 7.2, 3.3), (-12.1, 6.6, 2.7), (-13.0, 5.0, 1.6), (-13.6, 3.0, 1.2), (-13.4, 1.2, .2), (-14.2, -.2, -.5)], .42, .16); yard.root(s, [(-8.6, 8.4, 5.2), (-10.2, 9.0, 4.1), (-11.6, 9.4, 2.4), (-12.6, 10.6, 1.0), (-14.0, 11.6, -.4)], .36, .14); yard.bench(s, [(-10.6, -1.6), (-11.4, .2), (-11.6, 1.8)], 2.)
    sc.part('Bench', 20, 900, roots)
    m = Mesh()          # cloth from the tower's poles, long as a boat
    for i in range(5):
        a = math.tau*i/5+.4; o = np.array([math.cos(a), math.sin(a)]); c = np.array(t)+np.array([.5, -.35])*.92; yard.hang(m, [*(c+o*1.80), 8.92], [*(c+o*3.05), 8.98], (5.2, 6.1, 4.6, 5.6, 6.4)[i], 'red' if i != 2 else 'yellow', i, .30, .06)
    sc.put('HillCloth', m)
    sc.small('PotRackA', yard.pot_rack(2.6, 3, 1), (2.4, -8.6, 2., 14*DEG), (3.6, -13.4, 0., 14*DEG)); sc.small('PotRackB', yard.pot_rack(1.9, 2, 5), (9.4, -6.0, 2., 60*DEG))
    sc.small('ClothRackA', yard.drying_rack(5., 2.7, ('red', 'yellow', 'red'), seed=2), (-22.8, 7.4, 0., 74*DEG)); sc.small('ClothRackB', yard.drying_rack(3.4, 2.5, ('brown', 'red'), 1.7, 1, seed=7), (6.4, 9.2, 2., 140*DEG), (-14.4, -10.6, 0., -20*DEG))
    sc.small('Granary', yard.granary(seed=4), (-11.0, 5.2, 2., 200*DEG), (-18.4, -8.6, 0., 40*DEG), (-6.6, -17.6, 0., 74*DEG)); sc.small('Shards', yard.shards(2.3, .65, 90, 3), (17.6, -14.8, -.05, .4)); sc.small('KilnShelf', yard.kiln_shelf(1.7, 3, .46, 12), (3.4, -16.0, 0., .15), (11.3, -18.4, 0., 2.9))
    sc.small('Jar', wares.jar(SHELF, 'ware0', .86, .28), (-3.4, -8.9, 2., .3), (-7.4, -9.9, 2., 1.3), (7.6, -2.0, 2., 2.), (15.6, -12.6, 0., 0.), (-17.6, -5.4, 0., 0.)); sc.small('JarB', wares.jar(SHELF, 'ware1', .62, .22), (-8.1, -9.4, 2., .3), (7.9, -2.7, 2., .7), (1.6, -5.4, 2., 1.7), (13.3*math.cos(-111.6*DEG), 13.3*math.sin(-111.6*DEG), .06, 1.))
    sc.small('Firewood', wood_stack(), (7.6, -14.6, 0., 1.2), (11.4, -13.9, 0., 1.3))
    sc.ground = lambda x, y: -.02-.6*np.clip((np.hypot(x-2, y+1)-26)/16, 0, 1)+.05*np.sin(x*.3)*np.sin(y*.27); sc.bare = lambda x, y: np.clip((25+3*np.sin(np.arctan2(y, x)*5)-np.hypot(x-1, y+3))/7, 0, 1)
    sc.yard('YardFloor', sc.ground, (4.6, -17.6), 14.5, 6.2, .10, 5, 'RcTrodden', (1.05, .96, .92), ways=(([(-8., -14.6), (-1., -16.4), (4., -19.4), (12., -19.4), (18., -17.)], 2.4), ([(3.2, -23.4), (3.0, -18.), (1.4, -14.2)], 2.2), ([(9.6, -19.), (9.4, -17.6)], 1.6)), wet=((-3.6, -19.2, 1.3), (12.6, -21., 1.5)), stones=45, step=.24); sc.yard('PoolFloor', sc.ground, (-18.2, -.8), 5.6, 6.2, .2, 6, 'RcTrodden', (1.02, .92, .88), ways=(([(-15., -6.), (-17.8, -1.4), (-18.4, 2.8), (-20., 6.)], 1.6),), wet=((-18.2, -.9, .9), (-20.4, 3.6, .8)), stones=30)
    sc.waters.append(([(-90, -90), (90, -90), (90, 90), (-90, 90)], -.42))
    for c, r, k in (((-20.6, 1.2), 1.9, 'red'), ((-16.4, .2), 1.6, 'yellow'), ((-19.4, -3.2), 1.5, 'blue')): R = clay.outline(r, int(r*10), .10); sc.waters.append(([(c[0]+R(a)*math.cos(a), c[1]+R(a)*math.sin(a)) for a in np.linspace(0, math.tau, 19)[:-1]], .36, ('dye', list(C[k]))))
    sc.views = {'front': ((8, -31, 6.4), (-.6, -2, 2.8), 25), 'left': ((-31, -13, 1.8), (-7, 3, 3.6), 30), 'back': ((-14, 32, 1.8), (-3, 4, 3.6), 30), 'right': ((31, -11, 1.8), (3, 0, 3.2), 30), 'kilns': ((9.5, -23.5, 1.7), (7, -10, 1.9), 26), 'door': ((-1.6, -13.4, 3.7), (-6.0, -6, 3.2), 24), 'pools': ((-26, -5, 1.7), (-16, 5, 3.2), 24), 'shop': ((9.6, -7.8, 3.7), (3, -1.8, 3.4), 26), 'top': ((-3.4, .8, 8.6), (-2.2, 6, 8.), 20)}
    F = [(-16.8, 6.4, 4), (-20, -1, 5), (-22.8, 7.4, 4), (18, -9, 5), (6, -20, 9), (-14.4, -10.6, 3), (-18.4, -8.6, 3)]; sc.grove(19.5, 52, 95, 5, F, wet=-1.1, sun=236); sc.meadow(16.5, 34, 210, 5, [(6.5, -20, 7.5), (1, -24, 4.5), (-18, -5, 6), (-16.8, 6.4, 3), (-19, 0, 4), (3, -30, 4), (-5, -15, 3)])
    T = lambda r, a, z, c=(0, 0): (c[0]+r*math.cos(a*DEG), c[1]+r*math.sin(a*DEG), z); sc.grow('fern', .75, *[T(12.2, a, 1.95) for a in (-24, -30, 40, 62, 100, 126, 160, 176, -164)], *[T(7.9, a, 4.5, (-1.4, 3.4)) for a in (-10, 24, 70, 118, 160, -170)], *[T(15.2, a, 0.) for a in (-20, 12, 50, 84, 140, 170, -168, -130, -122)]); sc.grow('grass', .5, *[T(12.5+.3*math.sin(a*3), a, 1.9) for a in range(-34, 200, 9)], *[T(8.0, a, 4.5, (-1.4, 3.4)) for a in range(-20, 200, 12)], *[T(4.3, a, 6.9, (-2.2, 5.6)) for a in range(0, 360, 24)]); sc.grow('leafy', 1.1, *[T(15.0, a, 0.) for a in (-6, 30, 70, 120, 156)])
    return sc


from stock import weather  # noqa: E402
HOT_WET = weather.Climate(damp=1., foot=.45, green=.45, runs=.5, dust=.05, moss=.22, bleach=.05, depth=1.3)


def closed(s, c, r, z, door, band, seed, rise, windows, smoke=False, jars=1):
    """A round house whose family is out: its door is shut, a leaf of planks that opens nowhere."""
    houses.round_house(s, c, r, z, door=door, windows=windows, band=band, seed=seed, rise=rise, over=.72, shag=1., leaf=None, smoke=smoke, high=2.35 if r < 3 else 2.45); o = np.array([math.cos(door), math.sin(door)]); s.m.add(houses.leaf('plank'), (*(np.array(c)+o*(r-.42)), z), door+math.pi/2)
    j = np.array([math.cos(door+jars*.62), math.sin(door+jars*.62)]); [s.m.add(wares.jar(SHELF, 'ware0' if i else 'ware1', .62-.12*i, .22-.03*i), (*(np.array(c)+(r+.45+.1*i)*np.array([math.cos(door+jars*(.62+.16*i)), math.sin(door+jars*(.62+.16*i))])), z)) for i in range(2)]; del j


def shelter(s, c, z):
    """The meeting shade on the crown: a ring of clay seats under a reed roof on eight posts, a fire bowl in the middle."""
    from lite.mesh import Mesh
    r = 2.7; R = lambda a: r
    for i in range(8): a = math.tau*i/8+.2; works.pole(s.m, (c[0]+r*math.cos(a), c[1]+r*math.sin(a), z-.3), (c[0]+(r-.1)*math.cos(a), c[1]+(r-.1)*math.sin(a), z+2.45), .10, WOOD, seed=i, sides=7); s.b.add(clay.blob((c[0]+r*math.cos(a), c[1]+r*math.sin(a), z), (.34, .34, .42)), k=.15); s.m.solid((c[0]+r*math.cos(a), c[1]+r*math.sin(a), z+1.2), (.24, .24, 2.4))
    for a0 in (30, 120, 210): yard.bench(s, [(c[0]+2.25*math.cos(a), c[1]+2.25*math.sin(a)) for a in np.linspace(a0*DEG, (a0+52)*DEG, 4)], z, .42, .46)
    s.b.add(clay.drum(c, .62, z-.2, z+.34, .1, .1, soft=.12), k=.12); s.b.cut(clay.blob((*c, z+.42), (.46, .46, .26)), k=.05); s.fire('brazier', (*c, z+.22), .8); houses.roof(s.m, c, R, z+2.4, 1.9, .75, .5, 21, rafters=12, cap=False); from lite import craft; craft.bind(s.m, (c[0], c[1], z+4.24), (0, 0, 1), .36, 5, FIBRE, .03)


def wood_stack(seed=1):
    from lite.mesh import Mesh
    m, g = Mesh(), np.random.default_rng(seed)
    for r, n in enumerate((7, 6, 5, 3)):
        for i in range(n): x = (i-(n-1)/2)*.17; works.pole(m, (x+g.normal()*.01, -.45-g.uniform(0, .1), .08+r*.145), (x+g.normal()*.01, .45+g.uniform(0, .1), .08+r*.145), .080, WOOD, sides=6, seed=r*9+i, taper=1.)
    m.hull([(x, y, z) for y in (-.5, .5) for x, z in ((-.6, 0), (.6, 0), (.25, .55), (-.25, .55))]); return m
