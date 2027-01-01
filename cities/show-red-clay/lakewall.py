"""The wall by the lake: a village that is one curved wall of rooms, floor upon floor, and the fired bridge that joins it to the shore."""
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
from stock import DYES, FIBRE, GLAZE, HOT, OCHRE, RED, SHELF, SLIP, VINE, WOOD, weather

R, MIDY = 30., 30.


def ground(x, y): return (lambda k: base(x, y)*(1-k)+2.62*k)(np.clip(1.9-np.hypot(x-36., y-14.6)/6.2, 0, 1))


def base(x, y): return .10+.05*np.sin(x*.4)*np.sin(y*.3)-1.7*np.clip((-y-5.2-.02*x*x*.3)/3.2, 0, 1)-1.7*np.clip((x-14.5)/2.6, 0, 1)*np.clip((27.5-x)/2.6, 0, 1)*1.


LAKE = weather.Climate(damp=1., foot=.40, green=.4, runs=.55, dust=.05, moss=.20, bleach=.05, depth=1.3)


def storeys(P):
    """Each floor is another year's clay."""
    K = np.array([(.78, .74, .74), (.98, .94, .92), (.90, .82, .80), (1., .98, .94)]); return K[np.clip(((P[:, 2]-.06*np.sin(P[:, 0]*1.1))/2.8).astype(int), 0, 3)]*(1+.07*np.sin(P[:, 0]*.8+P[:, 2]*.5)[:, None])


def vine(s, face, q, high, sd=1):
    """Ivy of the marsh up the clay, from the ground."""
    from lite import climber
    from lite.mesh import Face
    a, b = (np.asarray(face(q+e, 0., sd)) for e in (-1.1, 1.1)); c, d = (np.asarray(face(q+e, high+.4, sd)) for e in (-1.1, 1.1)); o = np.asarray(face(q, 0., sd))-np.r_[np.asarray(face(q, 0., 1))[:2]/2+np.asarray(face(q, 0., -1))[:2]/2, 0]; o /= np.linalg.norm(o)
    if np.cross(b-a, [0, 0, 1.]) @ o < 0: a, b, c, d = b, a, d, c
    climber.climb(s.m, Face(*(p+o*.06 for p in (a, b, c, d))), 1.1, VINE, high=high, wide=2.0, seed=int(q*10))


def make():
    sc = Scene('lakewall', (0, 200)); sc.hour = 'morning'; sc.ground = ground; A = np.linspace(-29, 27, 15)*DEG; line = [(R*math.sin(a), MIDY-R*math.cos(a)) for a in A]; T = 4.6
    def top(q): q = np.asarray(q, float); return np.where(q < 5.8, 5.9, np.where(q < 18.6, 11.5, np.where(q < 24.4, 8.7, 5.9)))+.0
    s = earth.Site('Wall', 50, rain=(.07, 1.5)); at, way = earth.long_wall(s, line, T, 0., 11.5, top, 1/40, fins=(3., 7.2, 11.4, 15.6, 19.8, 24., 27.9), bands=((.72, 'stripes'), (3.15, 'steps'), (8.85, 'water'), (10.62, 'stripes')), ledges=(2.86, 5.66, 8.46), stout=1.3, left=1.9); out = lambda q, sd=1: math.atan2(-way(q)[0]*sd, way(q)[1]*sd); face = lambda q, z, sd=1: np.r_[at(q)+np.array([way(q)[1], -way(q)[0]])*sd*(T/2-z/40+.02), z]
    for q in (5.1, 9.3, 13.5, 17.7, 21.9, 26.0):
        for z in (1.55, 4.12, 6.92, 9.95):
            if z+1.1 < float(top(np.float64(q))) and not (abs(q-13.5) < .1 and z < 2) and (q, z) not in ((5.1, 4.12), (17.7, 6.92), (9.3, 9.95)): houses.window(s, face(q, z), out(q), .36 if z in (1.55, 9.95) else .37, tall=0. if z in (1.55, 9.95) else .98)
    s.b.rule(lambda C, n: (np.abs(C[:, 2]-top(clay._line(line, C.astype('f4'))[2])) < .4) & (n[:, 2] > .8), 'RcTrodden')
    P = []          # the back stair: up to a landing at each floor's door
    for q, z in ((25.2, 0.), (21.1, 2.8), (17.8, 2.8), (13.6, 5.6), (11.8, 5.6), (7.6, 8.4), (6.3, 8.4)): v = way(q); P.append((*(at(q)+np.array([-v[1], v[0]])*(T/2+.85)), z))
    L = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, round(math.dist(a[:2], b[:2])/1.1)); L += [tuple(np.array(a)+(np.array(b)-a)*(i+1)/n) for i in range(n)]
    seg = [i for i, p in enumerate(L)]; del seg; earth.stair(s, L, 1.5, z0=-.8, fall=.0, kerb=.2); yard.rail(s, L, -1, 1.5)          # on the open side: on the wall side it stood across the door
    houses.opening(s, face(19.5, 2.8, -1), out(19.5, -1), id='red-clay/wall/out'); d = houses.opening(s, face(13.5, 0.05), out(13.5), 1.3, 2.05, .45, leaf='LeafLow', id='red-clay/street/out', trim=OCHRE); del d
    earth.broken(s, clay.blob(face(13.5, 1.6)+[1.35, -.15, .4], (.8, .30, 1.0)), 3, .5, .16)
    for q, z in ((5.1, 3.62), (17.7, 6.42), (9.3, 9.22)): b = face(q, z); yard.balcony(s, b, out(q), z, 1.9, cloth='red' if z < 9 else 'yellow')
    for q in (2., 14.5, 22.): kilns.chimney(s, at(q)+np.array([-way(q)[1], way(q)[0]])*1.2, float(top(np.float64(q)))-.1, 1.5, .34, smoke=q > 10)
    s.doors[0]['roof'] = True; yard.log_ends(s, at, way, face, 5.35, ((2.8, 4.0), (25., 28.))); yard.log_ends(s, at, way, face, 8.15, ((18.9, 24.2),)); yard.log_ends(s, at, way, face, 10.95, ((7.3, 8.1), (10.5, 18.4))); yard.log_ends(s, at, way, lambda q, z: face(q, z, -1), 10.95, ((9.2, 18.4),)); yard.log_ends(s, at, way, lambda q, z: face(q, z, -1), 5.35, ((20.8, 24.),))
    for q, z in ((4., 4.4), (23.3, 4.4), (11.6, 7.15), (16.8, 7.6), (16.6, 9.9), (11., 9.9), (4.4, 1.5), (7.4, 4.4), (1.8, 4.2), (7.6, 1.6), (14., 8.2), (13.6, 9.9)): houses.window(s, face(q, z, -1), out(q, -1), .37, tall=0. if z < 2 else .95)
    for q in (10.2, 12.4, 14.6, 16.8):          # stores under the stair, each with a limed arch pressed on before it
        e_ = np.array([-way(q)[1], way(q)[0]]); p = lambda o, z=.05: np.r_[at(q)+e_*(T/2+o), z]; y_ = out(q)+90*DEG; f = clay.door(p(1.66, 0.), y_, 1.95, 1.98, .60, low=.3); s.b.put(f, k=.05); g_ = clay.door(p(1.70, 0.), y_, 2.0, 2.02, .78, low=.3); s.b.rule(lambda C, n, g_=g_: g_(C.astype('f4')) < 0, SLIP, (.90, .80, .72), g_); s.b.dig(clay.door(p(1.2), y_, 1.4, 1.68, 2.2), k=.05); s.soot.append((*p(.6)[:2], 1.5, .4))
    for q, z in ((8.6, 3.5), (10.6, 3.5), (12.6, 3.0), (7.3, 6.3)): e_ = np.array([-way(q)[1], way(q)[0]]); houses.window(s, np.r_[at(q)+e_*(T/2+1.80), z], out(q, -1), .34, tall=.9 if z < 4 else 0.)          # lights of the stores behind the stair
    s.tint = lambda P, N: storeys(P); s.climate = LAKE; s.flooded((.38, .74, 1.12, 1.5)); [s.b.mark(face(q, z, sd), np.r_[face(q, z, sd)[:2]-at(q), 0], w_, h_, k_, deep=.8, tint=.85) for q, z, sd, w_, h_, k_ in ((4.2, .5, 1, 2.4, 1.3, 'moss'), (10.4, .5, 1, 2.2, 1.2, 'moss-2'), (17., .4, 1, 2.6, 1.2, 'moss'), (23., .5, 1, 2.4, 1.3, 'moss-2'), (12., .5, -1, 2.6, 1.4, 'moss'), (17., .5, -1, 2.4, 1.3, 'moss-2'), (6.6, .5, -1, 2.4, 1.3, 'moss'))]
    for q, h_, sd in ((10.4, 4.6, 1), (22.8, 3.8, 1), (7.4, 6.5, -1), (15.4, 3.6, -1)): vine(s, face, q, h_, sd)
    [s.b.rules.insert(0, (lambda C, n, p_=face(q, z), r_=r_, i_=i_: (np.linalg.norm((C-p_)*[1, 1, 1.25], axis=1) < r_*(1+.22*np.sin(C[:, 0]*5+C[:, 2]*7+i_)+.14*np.sin(C[:, 0]*13-C[:, 2]*11+i_*2)+.08*np.sin(C[:, 2]*29+C[:, 0]*23))) & (np.abs(n[:, 2]) < .5), 'RcCoats', (.62, .54, .50))) for i_, (q, z, r_) in enumerate(((4.6, 2.5, .62), (9.9, 5.9, .75), (12.6, 8.2, .55), (13.0, 3.7, .7), (17.3, 9.6, .8), (18.2, 2.6, .55), (21.3, 6.5, .7), (22.6, 2.4, .8), (6.3, 4.9, .45), (1.4, 3.8, .7), (15.0, 10.4, .5), (25.6, 3.6, .75)))]; sc.site(s, 31000, h=.14, run=10.)
    for q, a_ in ((-1.2, 0.), (27.6, 0.)): p_ = face(min(max(q, 0), 28), 0)[:2]+np.array([way(min(max(q, 0), 28))[1], -way(min(max(q, 0), 28))[0]])*1.5; sc.part(f'ShoreOven{int(q > 0)}', 60, 3600, lambda s_, p_=p_, q=q: kilns.oven(s_, p_, .1, (-72 if q < 9 else -104)*DEG, 1.05, .6), h=.055); sc.small('OvenWood', living.firewood(1.5, 34, .075, .8, 6), (*(p_+np.array([1.9 if q < 9 else -1.9, -.7])), .10, .2)); sc.small('OvenShelf', yard.pot_rack(1.7, 2, 8), (*(p_+np.array([-1.7 if q < 9 else 1.9, -.3])), .10, (-72 if q < 9 else -104)*DEG+90*DEG)); sc.small('OvenBasket', living.basket(.30, .40, False, 31, 'roots'), (*(p_+np.array([1.2 if q < 9 else -1.1, -1.5])), .10, 1.))
    # the bridge: raw clay packed with wood and burned hard, glazed where hands and water go
    end, wv = np.array(at(28.4)), way(28.4); north = np.array([-wv[1], wv[0]]); a, b = end+north*5.4, np.array([33.0, 13.4]); v = (b-a)/np.hypot(*(b-a)); k = earth.Site('Bridge', 55, uneven=(.03, 1.5)); down = [(*(end+north*5.4-wv*d), max(0., 2.6-.625*max(d-.6, 0))) for d in (-.6, .6, 1.6, 2.6, 3.6, 4.76)]; earth.stair(k, down[::-1], 2.6, z0=-.8, fall=.05); w = earth.bridge(k, a-v*.4, b, 4.4, 2.6, 1.3, 3, .55, 1.2, -1.6, -2.4, level=2.0); n = np.array([v[1], -v[0]]); u = math.atan2(n[1], n[0])
    for sg in (-1, 1):
        e = np.r_[n, .95]*[sg*2.05, sg*2.05, 1]; PL = [np.array(p)+e for p in w]; yard.rail(k, [p-[0, 0, .10] for p in PL], 1, -.24, posts=False); k.b.put(clay.Shape(lambda P, PL=PL: (lambda q: clay.smax(q[0]-.18, np.maximum(P[:, 2]-q[3], q[3]-1.15-P[:, 2]), .12))(clay._line(PL, P)), np.min(PL, 0)-[.3, .3, 1.3], np.max(PL, 0)+[.3, .3, .1]), k=.08)
        for p, q in zip(w, w[1:]): k.m.hull([np.array(r)+np.r_[n, 0]*(sg*2.05+o*.17)+[0, 0, z] for r in (p, q) for o in (-1, 1) for z in (0, .95)])
    earth.glaze(k, (.52, .68, .60), lambda C, N: (C[:, 2] < .35) & (np.abs(N[:, 2]) < .85)); k.b.band(clay.Along([a, b], 2.8), 1.62, .5, earth.BANDS['eggs'], earth.BAND)
    kilns.chimney(k, b-v*.6-n*1.5, 2.4, 4.2, .62); sc.site(k, 11000, h=.13, flood=-.9)
    aw = Mesh(); C = [np.r_[a+v*t+n*x, z] for t, x, z in ((4.0, 1.9, 6.3), (9.2, 1.9, 6.5), (9.2, -1.9, 5.9), (4.0, -1.9, 5.8))]; aw.add(wares.cloth(C, DYES, 'red', sag=.3, hem='swag'))
    for c in C: works.pole(aw, np.r_[c[:2], 3.0], c+[0, 0, .12], .07, WOOD, seed=int(c[0]*7) % 99, sides=7); aw.solid(np.r_[c[:2], 4.6], (.16, .16, 3.2))
    sc.small('Awning', aw, (0, 0, 0, 0)); sc.small('Landing', works.jetty([(-4.2, -4.7), (-4.2, -12.5), (1.6, -12.5)], 2.0, WOOD, FIBRE, z=.32, water=-1.05, foot=-2.6, start=True), (0, 0, 0, 0)); sc.small('Boat', works.boat(5.2, 1.4, .56, WOOD, 'smooth', FIBRE), (-6.6, -10.2, -1.01, 1.5), (4.6, -10.6, -1.01, .4))
    on = lambda t: float(np.interp(t+.4, np.hypot(*(np.array(w)[:, :2]-np.array(w[0])[:2]).T), np.array(w)[:, 2]))-.02          # the bridge's own height, t metres out
    j = lambda q, o, z=.1: (*(at(q)+np.array([way(q)[1], -way(q)[0]])*(T/2+o)), z); sc.small('Jar', wares.jar(SHELF, 'ware0', .86, .28), *[(*j(q, o), q) for q, o in ((9.0, .9), (9.6, .6), (15.0, 1.0), (21.6, .9))], *[(*(a+v*t+n*x), on(t), t) for t, x in ((5.0, 1.5), (8.2, -1.5))]); sc.small('JarB', wares.jar(SHELF, 'ware1', .62, .22), *[(*j(q, o), q) for q, o in ((9.3, 1.3), (15.5, .7), (22.2, .8))], *[(*(at(q)+np.array([-way(q)[1], way(q)[0]])*(T/2+1.35)), .06, q) for q in (10.4, 12.1, 16.9)], *[(*(a+v*t+n*x), on(t), t) for t, x in ((5.6, 1.5), (8.8, -1.5))])
    sc.small('NetRack', yard.net_rack(), (5.4, -3.4, .08, 176*DEG)); sc.small('EelRack', yard.eel_rack(), (9.3, -4.5, .05, 170*DEG), (*j(20.6, 1.6), out(20.6)+90*DEG), (*j(6.2, 1.5), out(6.2)+80*DEG)); sc.small('PotRackB', yard.pot_rack(1.9, 2, 5), (*j(18.0, .8), out(18.)+90*DEG)); sc.small('ClothRackB', yard.drying_rack(3.4, 2.5, ('brown', 'red'), 1.7, 1, seed=7), (-9., 9.6, .1, .3), (1., 11.4, .1, -.2)); sc.small('ShardsLow', yard.shards(1.5, .42, 90, 4), (11.9, -3.1, .04, .4))
    sc.yard('ShoreFloor', ground, (.4, -5.4), 18.5, 4.4, .0, 8, 'RcTrodden', (.98, .88, .82), ways=(([(-15., -3.4), (-6., -3.7), (0., -3.6), (7., -3.5), (15., -2.2)], 1.8), ([(-4.2, -5.6), (-3.6, -3.6), (-1.6, -2.2)], 1.7)), wet=((3.4, -5.4, 1.1), (-9.6, -5.2, 1.2), (11., -4.4, 1.), (-13., -7.4, 1.6), (-8., -7.9, 1.5), (-.4, -7.8, 1.6), (5.6, -7.9, 1.7), (10.4, -7.6, 1.6), (14.6, -6.9, 1.4)), stones=110, step=.17, clods=.040, slick='RcWet'); sc.small('ShoreBasket', living.basket(.32, .36, False, 23, 'roots'), (*j(12.0, 1.0), 0.), (*j(3.6, 1.2), 1.)); sc.small('ShoreBasketB', living.basket(.27, .52, True, 24), (*j(12.6, .7), 0.), (*j(17.0, .9), 2.), (*j(8.3, .8), 1.)); sc.small('ShoreBucket', living.bucket(.17, .32, 25), (*j(11.4, 1.3), 0.), (*j(19.2, 1.5), 1.))
    sc.waters = [([(-90, -90), (90, -90), (90, 90), (-90, 90)], -1.05)]; sc.bare = lambda x, y: np.clip(1.7-np.hypot(x*.62, y*1.1-1)/12, 0, 1)
    sc.views = {'lake': ((7, -26, .9), (-.5, 0, 4.9), 24), 'shore': ((-15.5, -11.5, 1.6), (-1, 1, 4.6), 18), 'bridge': ((33, -13, .5), (17, 3, 2.6), 26), 'back': ((-7, 19, 1.8), (5, 2, 3.4), 20), 'way': ((30.5, 12.2, 5.0), (12, 6, 4.8), 22), 'foot': ((3.6, -7.0, 1.6), (-1.4, -1.6, 1.6), 20)}; sc.grove(17, 52, 90, 6, [(-9, 9.6, 3.5), (4, 7.4, 3.5), (33, 13, 7), (36, 14.6, 6), (0, -8, 9), (18, 8, 6)], wet=-1.35, sun=118); sc.meadow(9, 34, 200, 6, [(0, 0, 8.5), (-9, 3, 5), (9, 3, 5), (18, 8, 7), (0, -6, 7), (30, 13, 5), (-11, 9, 4), (4, 9, 4)], wet=-1.0); P_ = lambda q, o, sd=1: (at(q)+np.array([way(q)[1], -way(q)[0]])*sd*(T/2+o)); sc.grow('fern', .8, *[P_(q, .5+.3*math.sin(q*5), sd) for q in (4.6, 8.2, 11.9, 16.3, 20.6, 24.8) for sd in (1, -1) if sd > 0 or not 7. < q < 19.]); sc.grow('leafy', 1.0, *[P_(q, .8, -1) for q in (2., 26.)]); sc.grow('grass', .5, *[P_(q*.7, .35+.5*(q % 3), sd) for q in range(1, 39) for sd in (1, -1) if not (sd > 0 and abs(q*.7-13.5) < 1.6 or sd < 0 and 6. < q*.7 < 19.)]); return sc
