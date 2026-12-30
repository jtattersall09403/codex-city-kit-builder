"""The wall by the lake: a village that is one curved wall of rooms, floor upon floor, and the fired bridge that joins it to the shore."""
import math

from base import DEG, Scene, np
import clay
import earth
import houses
import kilns
import yard
from lite import wares, works
from lite.mesh import Mesh
from stock import DYES, FIBRE, GLAZE, HOT, OCHRE, RED, SHELF, SLIP, WOOD

R, MIDY = 30., 30.


def ground(x, y): return (lambda k: base(x, y)*(1-k)+2.62*k)(np.clip(1.9-np.hypot(x-36., y-14.6)/6.2, 0, 1))


def base(x, y): return .10+.05*np.sin(x*.4)*np.sin(y*.3)-1.7*np.clip((-y-5.2-.02*x*x*.3)/3.2, 0, 1)-1.7*np.clip((x-14.5)/2.6, 0, 1)*np.clip((27.5-x)/2.6, 0, 1)*1.


def make():
    sc = Scene('lakewall', (0, 200)); sc.hour = 'morning'; sc.ground = ground; A = np.linspace(-29, 27, 15)*DEG; line = [(R*math.sin(a), MIDY-R*math.cos(a)) for a in A]; T = 4.6
    def top(q): q = np.asarray(q, float); return np.where(q < 5.8, 5.9, np.where(q < 18.6, 11.5, np.where(q < 24.4, 8.7, 5.9)))+.0
    s = earth.Site('Wall', 50, rain=(.07, 1.5)); at, way = earth.long_wall(s, line, T, 0., 11.5, top, 1/40, fins=(3., 7.2, 11.4, 15.6, 19.8, 24.), bands=((3.15, 'hands'), (8.8, 'water'))); out = lambda q, sd=1: math.atan2(-way(q)[0]*sd, way(q)[1]*sd); face = lambda q, z, sd=1: np.r_[at(q)+np.array([way(q)[1], -way(q)[0]])*sd*(T/2-z/40+.02), z]
    for q in (5.1, 9.3, 13.5, 17.7, 21.9):
        for z in (1.55, 4.35, 7.15, 9.95):
            if z+1.1 < float(top(np.float64(q))) and not (abs(q-13.5) < .1 and z < 2): houses.window(s, face(q, z), out(q), .36)
    s.b.rule(lambda C, n: (np.abs(C[:, 2]-top(clay._line(line, C.astype('f4'))[2])) < .4) & (n[:, 2] > .8), 'RcTrodden')
    P = []          # the back stair: up to a landing at each floor's door
    for q, z in ((24.6, 0.), (20.4, 2.8), (18.6, 2.8), (14.2, 5.6), (12.4, 5.6), (8., 8.4), (6.6, 8.4)): v = way(q); P.append((*(at(q)+np.array([-v[1], v[0]])*(T/2+.75)), z))
    L = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, round(math.dist(a[:2], b[:2])/1.1)); L += [tuple(np.array(a)+(np.array(b)-a)*(i+1)/n) for i in range(n)]
    seg = [i for i, p in enumerate(L)]; del seg; earth.stair(s, L, 1.3, z0=-.8, fall=.0, kerb=.2, lip=SLIP)
    houses.opening(s, face(19.5, 2.8, -1), out(19.5, -1), id='red-clay/wall/out'); d = houses.opening(s, face(13.5, 0.05), out(13.5), 1.3, 2.05, .8, leaf='LeafLow', id='red-clay/street/out', trim=OCHRE); del d
    earth.broken(s, clay.blob(face(13.5, 1.6)+[1.35, -.15, .4], (.8, .30, 1.0)), 3, .5, .16)
    for q, z in ((5.1, 3.62), (17.7, 6.42), (9.3, 9.22)): b = face(q, z); yard.balcony(s, b, out(q), z, 1.9)
    for q in (2., 14.5, 22.): kilns.chimney(s, at(q)+np.array([-way(q)[1], way(q)[0]])*1.2, float(top(np.float64(q)))-.1, 1.5, .34, smoke=q > 10)
    s.doors[0]['roof'] = True; sc.site(s, 34000, h=.17, flood=1.25)
    # the bridge: raw clay packed with wood and burned hard, glazed where hands and water go
    end, wv = np.array(at(28.4)), way(28.4); north = np.array([-wv[1], wv[0]]); a, b = end+north*5.4, np.array([33.0, 13.4]); v = (b-a)/np.hypot(*(b-a)); k = earth.Site('Bridge', 55, uneven=(.03, 1.5)); down = [(*(end+north*5.4-wv*d), max(0., 2.6-.625*max(d-.6, 0))) for d in (-.6, .6, 1.6, 2.6, 3.6, 4.76)]; earth.stair(k, down[::-1], 2.6, z0=-.8, fall=.05); w = earth.bridge(k, a-v*.4, b, 4.4, 2.6, 1.3, 3, .55, 1.2, -1.6, -2.4); n = np.array([v[1], -v[0]]); u = math.atan2(n[1], n[0])
    for sg in (-1, 1):
        e = np.r_[n, .95]*[sg*2.05, sg*2.05, 1]; k.b.put(clay.bank([np.array(p)+e for p in w], .36, 1.0, .12, 0.), k=.08)
        for p, q in zip(w, w[1:]): k.m.hull([np.array(r)+np.r_[n, 0]*(sg*2.05+o*.17)+[0, 0, z] for r in (p, q) for o in (-1, 1) for z in (0, .95)])
    earth.glaze(k, (.52, .68, .60), lambda C, N: (C[:, 2] < .35) & (np.abs(N[:, 2]) < .85)); k.b.edges.append(clay.slab(-5, .35, (0, -20), (50, 30))); k.b.band(clay.Along([a, b], 2.8), 1.62, .5, earth.BANDS['eggs'], earth.BAND)
    kilns.chimney(k, b-v*.6-n*1.5, 2.4, 4.2, .62); sc.site(k, 11000, h=.13, flood=-.9)
    aw = Mesh(); C = [np.r_[a+v*t+n*x, z] for t, x, z in ((4.0, 1.9, 6.3), (9.2, 1.9, 6.5), (9.2, -1.9, 5.9), (4.0, -1.9, 5.8))]; aw.add(wares.cloth(C, DYES, 'red', sag=.3, hem='swag'))
    for c in C: works.pole(aw, np.r_[c[:2], 3.0], c+[0, 0, .12], .07, WOOD, seed=int(c[0]*7) % 99, sides=7); aw.solid(np.r_[c[:2], 4.6], (.16, .16, 3.2))
    sc.small('Awning', aw, (0, 0, 0, 0)); sc.small('Landing', works.jetty([(-4.2, -5.4), (-4.2, -12.5), (1.6, -12.5)], 2.0, WOOD, FIBRE, z=.32, water=-1.05, foot=-2.6), (0, 0, 0, 0)); sc.small('Boat', works.boat(5.2, 1.4, .56, WOOD, 'smooth', FIBRE), (-6.6, -10.2, -1.05, 1.5), (4.6, -10.6, -1.05, .4))
    j = lambda q, o, z=.1: (*(at(q)+np.array([way(q)[1], -way(q)[0]])*(T/2+o)), z); sc.small('Jar', wares.jar(SHELF, 'ware0', .86, .28), *[(*j(q, o), q) for q, o in ((9.0, .9), (9.6, .6), (15.0, 1.0), (21.6, .9))], *[(*(a+v*t+n*x), z, t) for t, x, z in ((5.0, 1.5, 3.55), (8.2, -1.5, 3.8))]); sc.small('JarB', wares.jar(SHELF, 'ware1', .62, .22), *[(*j(q, o), q) for q, o in ((9.3, 1.3), (15.5, .7), (22.2, .8))], *[(*(a+v*t+n*x), z, t) for t, x, z in ((5.6, 1.5, 3.62), (8.8, -1.5, 3.82))])
    sc.small('PotRackB', yard.pot_rack(1.9, 2, 5), (*j(18.0, .8), out(18.)+90*DEG)); sc.small('ClothRackB', yard.drying_rack(3.4, 2.5, ('brown', 'red'), 1.7, 1, seed=7), (-9., 9.6, .1, .3), (4., 7.4, .1, -.2)); sc.small('Shards', yard.shards(2.3, .65, 150, 3), (10.8, -5.6, -.5, .4))
    sc.waters = [([(-90, -90), (90, -90), (90, 90), (-90, 90)], -1.05)]; sc.bare = lambda x, y: np.clip(1.7-np.hypot(x*.62, y*1.1-1)/12, 0, 1)
    sc.views = {'lake': ((-7, -33, .6), (3, 0, 4.6), 27), 'shore': ((-14.5, -9.6, 1.6), (0, 0, 4.4), 20), 'bridge': ((33, -13, .5), (17, 3, 2.6), 26), 'back': ((-7, 19, 1.8), (5, 2, 3.4), 20), 'way': ((34.5, 14.2, 4.5), (17, 8, 4.0), 22), 'foot': ((3.6, -7.0, 1.6), (-1.4, -1.6, 1.6), 20)}; return sc
