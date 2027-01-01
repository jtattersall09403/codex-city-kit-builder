"""The mud mouth: a Paatru family's burrow. From the bank it is a few humps of mud that go down into the water."""
import math

from base import DEG, Scene, np
import clay
import earth
import houses
import living
import yard
from lite.mesh import Mesh
from lite import cover, craft, works
from stock import FIBRE, RED, TROD, WET, WOOD

MUD = 'RcBank'          # out here the rain has been at it


def ground(x, y): return np.where(y < -4, 0., -.205*(y+4))+.10*np.sin(x*.4+1)*np.sin(y*.33)-.9*np.clip((np.abs(x)-24)/20, 0, 1)-.8*np.exp(-((x+13)/5.)**2-((y+12)/7.)**2)+.75*np.exp(-((x+11.5)/4.6)**2-((y+2.4)/4.4)**2)


def make():
    sc = Scene('wallow', (200, 0)); sc.hour = 'mist'; sc.soil = MUD; sc.ground = ground; s = earth.Site('Humps', 61, MUD, WET, uneven=(.12, 1.8), hand=(.018, .5), rain=(.05, 1.1)); g = lambda x, y: float(ground(np.float64(x), np.float64(y)))
    for i, (x, y, r, h) in enumerate(((0, -.6, 4.6, 2.25), (-1.2, 6.2, 3.9, 1.7), (2.2, 11.4, 3.6, 1.45), (6.6, 14.6, 3.6, 1.2), (11.6, 15.6, 4.3, 1.5))): z = g(x, y); houses.dome(s, (x, y), r, z, high=h, smoke=False, sink=.8, mat=MUD)
    s.b.put(clay.blob((-.3, -4.3, .1), (6.4, 3.3, 2.62)), k=1.4); line = houses.mud_mouth(s, (0, -6.7), -90*DEG, 0., 5.2, 2.22, 2.6, .30, .40, eye=True); mouth_ribs(s); fringe(s); s.tint = (1., .90, .82); s.age = dict(damp=.7, high=.7, stain=.55, mottle=.24); s.b.rules.insert(0, (lambda C, n: (np.abs(C[:, 0]-.5*np.sin(C[:, 1]*.6)) < 1.9-.20*np.clip(-7.-C[:, 1], 0, 9)+.22*np.sin(C[:, 1]*5+C[:, 0]*2)) & (n[:, 2] > .35) & (C[:, 2] < .55) & (C[:, 1] < -3.4), 'RcWet', (.92, .52, .42))); [s.b.mark(*q_, deep=.5) for q_ in (((.2, -7.6, 0.), (0, -.1, 1.), 3.0, 2.6, 'slick'), ((-.3, -9.0, 0.), (0, 0, 1.), 2.2, 2.2, 'slick'), ((.4, -6.2, -.1), (0, -.2, 1.), 3.0, 2.0, 'slick'))];  q = houses.opening(s, (0, -4.45, -.30), -90*DEG, 1.5, 2.02, .9, frame=.0, trim=MUD, leaf='LeafMat', id='red-clay/burrow/out'); del q, line; [s.b.mark((x, y, z), (nx, ny, .5), w_, h_, k_, deep=.9, tint=.9) for x, y, z, nx, ny, w_, h_, k_ in ((-3.8, -5.6, 1.5, -.3, -.8, 2.4, 1.6, 'moss'), (3.9, -5.4, 1.5, .4, -.8, 2.2, 1.5, 'moss-2'), (4.9, -2.4, 1.1, .9, -.3, 2.4, 1.6, 'moss'), (3.2, 5.4, .6, .9, -.2, 2.4, 1.6, 'moss-2'), (5.2, 10., 0., .8, -.5, 2.2, 1.6, 'moss'))]; [yard.root(s, L_, .07, .02) for L_ in ([(-1.9, -6.0, 2.5), (-2.0, -6.9, 2.05), (-2.05, -7.05, 1.5), (-2.2, -7.0, .9)], [(1.2, -6.1, 2.6), (1.3, -7.0, 2.2), (1.2, -7.15, 1.75)], [(2.4, -5.9, 2.2), (2.6, -6.8, 1.6), (2.7, -7.1, .8), (3.0, -7.4, .1)], [(-.6, -6.2, 2.7), (-.5, -7.05, 2.35), (-.55, -7.2, 1.9)])]; sc.site(s, 34000, h=.105)
    o = earth.Site('OldDome', 62, MUD, WET, uneven=(.07, 1.7), hand=(.012, .4)); houses.dome(o, (-11.5, -1.5), 3.9, g(-11.5, -1.5), high=2.6, smoke=False, sink=.5, mat=None); o.b.dig(clay.blob((-11.5, -1.5, g(-11.5, -1.5)-.2), (3.0, 3.0, 2.2)), k=.15); earth.broken(o, clay.blob((-9.6, -4.6, 1.3), (2.9, 2.6, 2.6)), 7, .55, .30, tint=(.40, .47, .46)); o.b.rules = [(w_, (MUD if m_ == 'RcCoats' else m_), ((.62, .60, .52) if m_ == 'RcCoats' else t_)) for w_, m_, t_ in o.b.rules]; [o.b.put(clay.blob((x, y, g(-11.5, -1.5)+z), (r, r*.8, r*.55)), k=.10) for x, y, z, r in ((-12.6, .2, -.05, 1.1), (-11.6, 1.0, -.1, .8), (-10.6, -2.2, -.05, .6), (-13.4, -1.6, -.05, .7))]; o.m.hulls.clear(); o.b.rule(lambda C, n: np.linalg.norm((C-[-11.5, -1.5, g(-11.5, -1.5)-.2])/[3.0, 3.0, 2.2], axis=1) < 1.06, MUD, .9); [o.m.solid((-11.5+3.4*math.cos(a), -1.5+3.4*math.sin(a), .5), (.8, 1.7, 2.6), a) for a in np.linspace(20, 260, 9)*DEG]; [works.pole(o.m, a_, b_, .07, WOOD, sides=8, seed=i_+40, taper=1.) for i_, (a_, b_) in enumerate((((-12.3, -4.45, 1.98), (-9.55, -4.55, 2.36)), ((-9.75, -4.55, 2.38), (-7.7, -3.45, 1.72))))]; [craft.bind(o.m, q_, (0, 0, 1), .095, 4, FIBRE, .014) for q_ in ((-11.95, -4.5, 1.92), (-9.73, -4.6, 2.26), (-8.07, -3.5, 1.68))]; [(works.pole(o.m, (-9.9+x_, -5.0+y_, g(-9.9+x_, -5.0+y_)-.5), (-10.05+x_*.9, -4.6+y_, h_), .085, WOOD, sides=8, seed=int(x_*9)+20), o.m.solid((-9.95+x_, -4.8+y_, g(-9.9, -5.)+1.), (.18, .18, 2.2), 0)) for x_, y_, h_ in ((-2.1, .1, 1.95), (.35, .0, 2.35), (2.2, 1.1, 1.75))]; [o.b.mark((-11.5+x_, -1.5+y_, g(-11.5, -1.5)+z_), (x_*.3, y_*.3, 1.), w_, h_, k_, deep=1.2, tint=.9) for x_, y_, z_, w_, h_, k_ in ((-1.2, .6, 2.3, 3.0, 2.6, 'moss'), (1.4, .9, 2.1, 2.8, 2.4, 'moss-2'), (.2, -1.6, 2.2, 2.6, 2.0, 'moss'), (2.6, -1.0, 1.3, 2.2, 1.8, 'moss-2'), (-2.8, -1.0, 1.2, 2.2, 1.8, 'moss'))]; sc.site(o, 13000, h=.08); sc.grow('grass', .5, *[(-11.5+r_*math.cos(a_), -1.5+r_*math.sin(a_), g(-11.5, -1.5)+2.6*math.sqrt(max(0., 1-(r_/3.9)**2))-.12) for a_ in np.arange(0, 6.2, .7) for r_ in (.7, 1.7, 2.5)])
    sc.yard('MouthFloor', ground, (2.2, -9.9), 9.6, 4.9, -.06, 9, MUD, (.95, .84, .76), ways=(([(0., -5.6), (.1, -8.4), (-.6, -11.), (-3.4, -14.2)], 2.8), ([(1.2, -9.), (5., -10.2), (9.6, -10.6)], 1.7), ([(4.4, -9.8), (6.6, -6.4), (9.4, -5.6)], 1.3)), wet=((-.6, -10.4, 1.4), (.2, -7.4, 1.5), (4.8, -12.6, 1.1), (-4.6, -11.6, 1.3), (7.6, -12., .9)), step=.15, stones=60, clods=.060, slick='RcWet', deep=1.9); sc.small('ReedBasket', living.basket(.31, .34, False, 26, 'roots'), (4.5, -8.3, g(4.5, -8.3)+.03, 0.)); sc.small('LidBasket', living.basket(.26, .50, True, 27), (5.0, -8.9, g(5., -8.9)+.03, 1.), (-3.6, -8.8, g(-3.6, -8.8)+.05, 2.)); sc.small('YardBucket', living.bucket(.17, .32, 28, 'water'), (3.9, -10.4, g(3.9, -10.4)+.03, 0.)); sc.small('YardWood', living.firewood(1., 16, .065, .7, 9), (6.3, -9.7, g(6.3, -9.7)+.03, 1.4))
    sc.part('Totem', 63, 3400, lambda s: (yard.totem(s, (5.9, -7.6), -112*DEG, 1.75, g(5.9, -7.6)-.05), s.b.put(clay.drum((5.9, -7.6), 1.25, -.5, .10, .3, .2, soft=.15), k=.2)), h=.07, wall=MUD, climate=WET)
    c = earth.Site('Causeway', 64, MUD, WET, uneven=(.09, 1.7)); P = [(-24., -21., .30), (-17., -17.6, .32), (-12.4, -13.4, .30), (-7.4, -10.6, .24), (-2.6, -8.6, .10), (0., -7.4, -.02)]; earth.causeway(c, P, 2.1, -1.4, MUD); sc.site(c, 4200, h=.16)
    sc.small('WovenScreen', screen(), (9.2, -4.0, g(9.2, -4.0), -14*DEG), (11.4, -4.8, g(11.4, -4.8), -24*DEG)); sc.small('HideRack', hides(), (-13.4, -7.4, g(-13.4, -7.4), 70*DEG), (8.6, -8.6, g(8.6, -8.6), -30*DEG), (-12.6, .3, g(-12.6, .3)+.05, 20*DEG), (9.6, 1.6, g(9.6, 1.6), 60*DEG)); sc.small('Hurdle', yard.hurdle(2.4, 1.15, 4), (6.4, -5.0, g(6.4, -5.0), -24*DEG), (-4.6, -7.4, g(-4.6, -7.4), 34*DEG)); sc.small('HerbRack', yard.herb_rack(2.0, 1.7, 3), (7.2, -10.6, g(7.2, -10.6), -36*DEG)); sc.small('Stakes', stakes(), (-15.6, -8.4, -.8, .3), (-9.6, -16.4, -.5, 1.2))
    sc.waters = [([(-90, -90), (90, -90), (90, 90), (-90, 90)], -2.30), ([(-13+6.2*math.cos(a), -12+8.4*math.sin(a)) for a in np.linspace(0, math.tau, 25)[:-1]], -.34)]; sc.bare = lambda x, y: np.clip(1.6-np.minimum(np.hypot(x, (y+3)*.7)/9, np.hypot(x-5, (y-12)*.9)/10), 0, 1)
    sc.fires.append(dict(id='wallow-pit', kind='coals', at=[3.0, -9.4, .08], width=.7, light=True, fixture='SmokePit')); sc.small('SmokePit', pit(), (3.0, -9.4, 0, 0), (-11.3, -1.9, g(-11.3, -1.9)+.02, 1.)); sc.fires.append(dict(id='old-dome-pit', kind='coals', at=[-11.3, -1.9, round(g(-11.3, -1.9)+.12, 3)], width=.7, light=True, fixture='SmokePit', light_at=[-11.1, -2.6, round(g(-11.3, -1.9)+.9, 3)])); sc.small('Landing', works.jetty([(12.6, 3.0), (14.4, 9.6)], 1.7, WOOD, FIBRE, z=-1.55, water=-2.3, foot=-4.2, start=True), (0, 0, 0, 0)); sc.small('Boat', works.boat(4.6, 1.3, .5, WOOD, 'smooth', FIBRE), (16.4, 9.2, -2.26, 1.35))
    sc.views = {'mouth': ((10.4, -17.4, 2.7), (1.6, -3.0, .5), 24), 'way': ((-19.5, -21.0, 2.1), (-2, -5, .6), 28), 'river': ((21, 27, -.4), (4, 8, -.6), 26), 'side': ((22, -4, .9), (4, 5, -.6), 26), 'broken': ((-6.4, -10.6, 1.7), (-11.6, -2, 1.), 24), 'near': ((1.4, -12.0, 1.6), (-.2, -5.2, 1.), 20)}; sc.grove(18, 50, 90, 8, [(0, 14, 11), (-11.5, -1.5, 7), (-20, -19, 6), (0, -10, 9)], wet=-2.0, sun=200); sc.meadow(6, 34, 230, 8, [(0, -9, 4.6), (4, -10, 4), (0, -3, 6), (-1, 6, 4.5), (2.2, 11.4, 4), (6.6, 14.6, 4), (-11.5, -3, 5.5), (-15, -16, 2.5), (-8, -11, 2.5), (-20, -19, 3), (6, -8, 3), (12.6, 3., 3.5), (10, 0, 2.5)], wet=-1.9); C = (((0, -.6), 4.6, 2.25), ((-1.2, 6.2), 3.9, 1.7), ((2.2, 11.4), 3.6, 1.45), ((6.6, 14.6), 3.6, 1.2)); H = lambda i, a, r: (lambda c, R, h: (c[0]+r*R*math.cos(a), c[1]+r*R*math.sin(a), g(*c)+h*(math.sqrt(max(0, 1-r*r))*1.8-.8)-.12))(*C[i])
    sc.small('SmokeHood', hood(), *[(x, y, g(x, y)+h_-.12+z_, t_) for x, y, h_, z_, t_ in ((-1.2, 6.2, 1.7, 0., .4), (2.2, 11.4, 1.45, 0., 1.7), (.3, -.2, 2.25, 0., .9))])
    [sc.fires.append(dict(id=f'hood-{i}', kind='smoke', at=[x, y, round(g(x, y)+h_+.45, 3)], light=False, why='smoke', fixture='SmokeHood')) for i, (x, y, h_) in enumerate(((-1.2, 6.2, 1.7), (2.2, 11.4, 1.45), (.3, -.2, 2.25)))]
    B = lambda x, y: (x, y, .1+2.62*math.sqrt(max(0, 1-((x+.3)/6.4)**2-((y+4.3)/3.3)**2))-.10); sc.grow('grass', .55, *[B(x+.35*math.sin(x*7+y*5), y+.3*math.sin(x*11)) for x in np.arange(-4.6, 4.4, .75) for y in (-4.6, -3.7, -2.9) if math.sin(x*2.3+y*1.7) > -.35]); sc.grow('fern', .62, *[B(x, y) for x, y in ((-3.9, -4.7), (1.9, -3.3), (2.5, -3.6))]); sc.grow('leafy', .7, *[B(x, y) for x, y in ((-1.1, -3.2), (4.3, -4.2))])
    sc.grow('grass', .55, *[q for i in range(4) for a in np.arange(.4+i, 6.6+i, .62) for r in (.25, .52) for q in (H(i, a, r),) if q[2] > -2.2]); sc.grow('fern', .7, *[q for i in range(4) for a in ((1.2, 2.0), (2.6,), (4.4, 5.3), (.4,))[i] for q in (H(i, a, .5),) if q[2] > -2.2]); sc.grow('fern', .9, *[(x, y) for x, y in ((-6.4, -5.2), (6.2, -5.), (-6., 1.), (5.6, 2.2), (-7.6, 5.), (7., 8.), (-4., -14.6), (6.6, -13.6), (-8.4, -13.2), (8.4, -9.)) if g(x, y) > -1.2]); sc.grow('leafy', 1., (-5.6, -3.4), (5.2, -2.6), (-14.6, -5.4), (9.4, -6.8)); return sc


def mouth_ribs(s):
    """Bundles of reed that carry the brow of the mouth, bare where the mud has washed off them."""
    for sg in (-1, 1):
        for i, x in enumerate((1.45, 1.72, 1.98, 2.2)): h = 1.95*(1-(x/2.8)**1.6); works.pole(s.m, (sg*x, -6.55+.12*i, -.35), (sg*(x-.12), -6.40+.12*i, h+.15), .055, WOOD, sides=6, seed=i+3*(sg > 0), col=.72); cover.reed_wall(s.m, (sg*x-.12, -6.50+.12*i), (sg*x+.12, -6.46+.12*i), -.2, h+.1, FIBRE, ragged=.08, seed=i)


def fringe(s, y=-6.9):
    """A reed screen on each side inside the mouth, as high as the brow lets it be: the wind stays out and the way between them stays open."""
    for sg in (-1, 1): cover.reed_wall(s.m, (sg*1.02, y+.12), (sg*2.15, y-.10), -.15, 1.78, FIBRE, .95, ragged=.08, seed=3+sg); works.pole(s.m, (sg*.98, y+.10, -.4), (sg*.98, y+.12, 1.95), .06, WOOD, sides=7, seed=5+sg); s.m.solid((sg*1.55, y, .6), (1.1, .16, 1.3), 0)


def hood():
    """What shows from the water that somebody lives under the mud: a collar of clay round the smoke hole and a cap of reed on four sticks, to keep the rain out of it."""
    import houses
    import kilns
    m = Mesh(); kilns.collar(m, (0, 0, -.10), .40, .42, 5, MUD, 1.1); [works.pole(m, (.42*math.cos(a), .42*math.sin(a), -.4), (.46*math.cos(a), .46*math.sin(a), .95), .035, WOOD, sides=6, seed=int(a*9)) for a in (.5, 2.1, 3.6, 5.2)]; houses.roof(m, (0, 0), lambda a: .62, .86, .52, .22, .06, 9, rafters=6, cap=False); m.solid((0, 0, .5), (.8, .8, 1.), 0); return m


def pit():
    m = Mesh(); A = [(.62, -.2), (.74, .10), (.62, .20), (.48, .16), (.40, .02), (.0, .0)]; m.lathe(MUD, (0, 0, 0), A, 12, .8); [works.pole(m, (.42*math.cos(a), .42*math.sin(a), .10), (-.10*math.cos(a), -.10*math.sin(a), .16+.03*i), .045, WOOD, sides=7, seed=i+3, col=.26) for i, a in enumerate((.3, 1.5, 2.6, 3.9, 5.2))]; [m.lathe('RcSlip', (.70*math.cos(a), .70*math.sin(a), .10), [(.13, -.08), (.16, .04), (.10, .12), (.001, .14)], 7, .42+.2*(i % 2), phase=i) for i, a in enumerate(np.linspace(0, math.tau, 12)[:-1])]; m.add(living.embers(.40, 5, 34), (0, 0, .05)); m.hull([(.7*math.cos(a), .7*math.sin(a), z) for a in np.linspace(0, math.tau, 9)[:-1] for z in (-.2, .12)]); return m


def screen(l=2.6, h=1.6):
    m = Mesh()
    for i in range(4): works.pole(m, (-l/2+l*i/3, 0, -.5), (-l/2+l*i/3+.05, .03, h+.25-.1*(i % 2)), .045, WOOD, sides=6, seed=i)
    cover.reed_wall(m, (-l/2-.05, .05), (l/2+.05, .05), -.05, h, FIBRE, ragged=.16); m.solid((0, .03, h/2), (l, .14, h)); return m


def hides():
    """Two skins laced out in one long frame, the one still taut and pale from the scraper."""
    m = Mesh(); q = Mesh(); yard.laced(q, 1.28, 1.42, 0, 1, (.84, .82)); m.add(q, (-.86, 0, 1.08)); q = Mesh(); yard.laced(q, 1.10, 1.26, 2, 5, (.84, .82)); m.add(q, (.86, 0, 1.08), 0., .86)
    for i, x in enumerate((-1.70, 0., 1.70)): works.pole(m, (x*1.02, 0, -.45), (x, .0, 2.10), .05, WOOD, seed=i+9, sides=8); i % 2 == 0 and works.pole(m, (x*1.05, .75, -.4), (x, .03, 1.75), .042, WOOD, seed=i+19, sides=7); [craft.bind(m, (x, 0, z), (0, 0, 1), .070, 4, FIBRE, .013) for z in (.26, 1.90)]
    for z in (.26, 1.90): works.pole(m, (-1.95, .0, z), (1.95, .0, z+.03), .042, WOOD, sides=8, seed=int(z*9))
    m.solid((0, .0, .95), (3.5, .3, 1.9)); return m


def stakes():
    m, g = Mesh(), np.random.default_rng(5)
    for i in range(5): x = i*.62-1.2+g.normal()*.08; works.pole(m, (x, g.normal()*.1, -.4), (x+g.normal()*.12, g.normal()*.2, 1.2+g.uniform(0, .7)), .045, WOOD, sides=6, seed=i); m.solid((x, 0, .5), (.12, .12, 1.4))
    return m
