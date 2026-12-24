"""The bluff: cliffs cut to the hill, the bank the road was cut through, fallen stone at every foot."""
import math
from functools import lru_cache
import numpy as np
import shapely as sh
from shapely.geometry import LineString, Polygon, box
from kit import *
import rockface
from lite.mesh import Mesh

HEAD, TURN, STEP = (-217.6, -22.), (-208.4, -22.4), 6.2                   # the river stair: its head, its landing's middle, the landing's height
QUAYS = Polygon([(-206.6, -32.4), (-193.6, -32.4), (-193.6, -9.2), (-210.6, -9.2), (-210.6, -13.4), (-206.6, -13.4)])
ROAD = [(-292., -39.5), (-284., -37.4), (-276., -35.6), (-266.5, -35.)]   # the way up from the jungle, on the game's own ground
TOLL = [(-225., -35.), (-220., -35.), (-209., -46.), (-176., -53.)]

# name: line with the open air on its right hand, brow, foot, triangles, seed, and what else rockface.face takes
CLIFFS = dict(
    South=([(-203.2, -39.4), (-207.4, -36.2), (-210.4, -31.4), (-210.9, -28.6), (-210.2, -26.6)], [6.9, 8.9, 9.7, 9.5, 8.4], [3.6, 4.2, 4.9, 4.9, 4.9], 720, 11, dict(back=1.2)),
    River=([(-216.6, -13.0), (-218.6, -11.5), (-222.4, -10.7)], [8.3, 9.5, 10.2], [4.9, 4.3, 4.6], 480, 12, dict(back=.0)),
    # the crag itself: it rides up and down the wall's foot all round, and goes back to the stone
    CragN=([(-221.6, -10.8), (-227., -10.9), (-233., -11.8), (-240., -11.5), (-247.4, -12.0)], [10.2, 11.9, 10.6, 12.3, 10.7], None, 900, 13, dict(step=.30, ends=(1, 0), back=3.2, deep=1.0)),
    CragNW=([(-246.8, -12.0), (-253., -11.4), (-259., -11.2), (-265.6, -10.7), (-268.9, -13.8), (-269.2, -20.), (-268.2, -26.5)], [10.8, 12.6, 11.4, 13.1, 12.6, 11.5, 10.6], None, 860, 19, dict(step=.30, ends=(0, 1), back=2.9, deep=1.0)),
    CragSW=([(-268.2, -43.4), (-269.1, -49.), (-269., -55.6), (-265.6, -59.1), (-259., -58.6), (-252.6, -58.0)], [10.7, 12.2, 13.0, 12.7, 11.3, 11.9], None, 860, 20, dict(step=.30, ends=(1, 0), back=2.9, deep=1.0)),
    CragS=([(-253.2, -58.0), (-246., -58.5), (-238., -58.0), (-230., -58.8), (-223.2, -59.0), (-220.6, -56.), (-220.4, -51.)], [11.8, 10.7, 12.4, 11.1, 12.4, 11.7, 10.5], None, 860, 14, dict(step=.30, ends=(0, 1), back=2.9, deep=1.0)),
    Toll=([(-183.6, -48.6), (-190., -45.8), (-196., -43.2), (-202.4, -40.6)], [6.5, 7.5, 8.1, 9.3], None, 760, 21, dict(back=1.0)),
    TollS=([(-207., -56.6), (-200.6, -58.4), (-194.6, -60.6), (-190.4, -65.6)], [9.9, 8.4, 6.9, 4.6], None, 560, 22, {}),
    ShoreS=([(-193.9, -34.2), (-190.4, -36.), (-187., -39.6), (-184.6, -45.), (-181., -48.4), (-176.4, -49.4)][::-1], [1.6, 2.6, 3.4, 3.9, 3.6, 2.6][::-1], [-.9]*6, 640, 17, dict(lean=1.2, bed=.7, deep=.7)),
    ShoreN=([(-196.6, -8.), (-200.6, -5.2), (-204.2, -.4), (-208.6, 4.4)], [1.7, 2.6, 2.9, 2.6], [-.8, -.6, -.2, .5], 430, 18, dict(lean=1.1, bed=.7, deep=.7)),
    CutN=([(-290.5, -33.6), (-283.5, -32.), (-276., -30.6), (-270.6, -30.3)], [7.6, 9.6, 11., 10.8], [5.4, 7.4, 9.1, 10.], 860, 15, dict(crop=1, lean=.55, bed=.42, deep=.34, turf=1)),
    CutS=([(-271.6, -39.8), (-277.4, -40.6), (-284.6, -42.4), (-291., -44.6)], [10.35, 9.7, 8.5, 6.9], [9.3, 8.2, 6.8, 5.2], 860, 16, dict(crop=1, lean=.55, bed=.42, deep=.34, turf=1)))


FEET = {}


def ground(X, Y, z):
    from scipy.ndimage import map_coordinates
    P = sh.points(X, Y); w = sh.box(-265., -55., -225., -15.); d = sh.distance(w, P); far = np.clip((sh.distance(LineString(ROAD), P)-8.)/7., 0, 1)*np.clip((sh.distance(LineString(TOLL), P)-8.)/7., 0, 1)*np.where(Y > -15, np.clip((-197.-X)/7., 0, 1), np.clip((-212.-X)/8., 0, 1)); far = far*far*(3-2*far); low = 5.3+.45*np.sin(X*.21+Y*.13)-.05*np.maximum(d-6, 0)-2.*np.clip((X+230.)/12., 0, 1)*(Y > -15); z = np.where(d > 4.1, z+(np.minimum(z, low)-z)*far, z)          # the crag falls straight from the wall to the jungle floor, but for the two roads
    ix, iy = (X[0, 1]-X[0, 0]), (Y[1, 0]-Y[0, 0]); base = z.copy()
    for n, (line, brow, foot, _, _, k) in CLIFFS.items():
        if foot is None:
            _, S, Q, N = rockface._line(line, .5); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(line), axis=0).T))]; q = (Q+N*3.4)[[int(np.argmin(np.abs(S-c))) for c in cum]]; foot = [float(v) for v in np.minimum(map_coordinates(base, [(q[:, 1]-Y[0, 0])/iy, (q[:, 0]-X[0, 0])/ix], order=1, mode='nearest')-.1, np.array(brow)-.8)]
        FEET[n] = foot; new = rockface.behind(X, Y, z, line, brow, foot, 7. if 'lean' not in k else 5.); z = np.where(d < .3, np.minimum(new, z), new) if 'back' in k else new
    l = LineString(ROAD); d, s = sh.distance(l, P), sh.line_locate_point(l, P); lv = np.interp(s, [0, 8.3, 16.5, 26], [5.2, 7.1, 9.0, Z-.06]); k = np.clip((4.6-d)/1.8, 0, 1); z = z*(1-k)+lv*k
    d = sh.distance(QUAYS, P); z = np.where(d < 1.25, np.minimum(z, QUAY-.4), z)
    for g, lv in ((box(-211.2, -24.9, -206.4, -19.8), STEP), (box(-210.6, -20.5, -206.3, -13.2), None), (box(-218., -23.6, -210., -20.4), 'down'), (box(-209.3, -24.0, -206.2, -20.9), QUAY)):
        q = np.interp(Y, [-21.1, -14.3], [STEP, QUAY]) if lv is None else np.interp(X, [HEAD[0]-.9, -211.7], [Z, STEP]) if lv == 'down' else lv; z = np.where(sh.distance(g, P) < .95, np.minimum(z, q-.45), z)
    f = box(-219.5, -24.9, -207.6, -19.2); q = np.interp(X, [HEAD[0]-.9, -211.7], [Z, STEP]); d = sh.distance(f, P); z = np.where(X > -217.8, np.minimum(z, q-.25+np.maximum(d-.2, 0)*1.15), z)          # the flank of the stair falls with it
    d = sh.distance(box(-190.6, -32., -186., -9.6), P); return np.where((X > -193.) & (d < 9), np.minimum(z, -1.5+(np.maximum(d-2.6, 0)/6.4)**1.4*3.6), z)          # deep water along the quay's front


@lru_cache(1)
def stones():
    """Fallen stone of the bluff, by the shared sculptor: a split block, a slab, a boulder, a heap."""
    from lite.rock import carve
    B = dict(worn=.10, rough=.07, moss=.5, sides=10); K = {}
    K['Block'] = carve(411, [((0, 0, .5), (1.35, 1.0, .95))], 150, beds=(.62, .16, (.12, -.1)), depth=.5, grid=52, **B); K['Slab'] = carve(422, [((0, 0, .25), (1.7, 1.15, .55)), ((1.1, .5, .1), (.9, .8, .5))], 112, beds=(.40, .16, (-.18, .1)), depth=.45, grid=52, **B)
    K['Outcrop'] = carve(455, [((0, 0, .45), (3.3, 1.9, 1.7)), ((1.5, .5, .15), (1.9, 1.5, 1.2)), ((-1.5, -.35, .05), (1.7, 1.4, 1.0)), ((.4, -.9, -.1), (1.5, 1.0, .8))], 250, beds=(.46, .16, (.12, -.08)), depth=.5, grid=72, **B); K['Ledge'] = carve(466, [((0, 0, .3), (2.5, 1.5, 1.2)), ((-1.1, .4, .05), (1.4, 1.2, .8))], 156, beds=(.38, .16, (-.1, .1)), depth=.45, grid=64, **B)
    K['Marker'] = carve(477, [((0, 0, .55), (.52, .44, 1.5)), ((.06, 0, 1.15), (.34, .36, .55))], 130, depth=.22, grid=54, worn=.14, rough=.05, moss=.5, sides=9); K['Boulder'] = carve(433, [((0, 0, .35), (.95, .8, .75))], 84, depth=.4, grid=44, worn=.24, rough=.06, moss=.55, sides=11); K['Heap'] = carve(444, [((0, 0, .15), (.62, .5, .42)), ((.8, .3, .05), (.42, .38, .3)), ((.2, -.7, 0), (.36, .4, .28)), ((-.7, -.35, 0), (.3, .3, .24))], 62, depth=.25, grid=60, worn=.2, rough=.05, moss=.4, sides=10)
    return {'Fallen'+k: m for k, m in K.items()}


def outcrops(p, height, line, seed):
    """A cut bank is turf, and where the way was cut through the crag its bones stand out: big stones in the bed they were born in, all lying the same way."""
    from shapely.geometry import LineString; g = np.random.default_rng(seed); l = LineString(line); s = 1.; i = 0
    while s < l.length-.6:
        c, d = (np.array(l.interpolate(v).coords[0]) for v in (s, min(s+.5, l.length))); u = (d-c)/max(np.hypot(*(d-c)), 1e-6); n = np.array([u[1], -u[0]]); k = g.uniform(.40, .64); name = 'FallenOutcrop' if i % 3 != 2 else 'FallenLedge'; q = c+n*g.uniform(-.5, .25); p.put(name, (*q, min(height(*q), height(*(q+n*1.2))+.5)-.35*k), math.atan2(u[1], u[0])+g.uniform(-.16, .16)+math.pi*(i % 2), float(k), 'bluff'); s += g.uniform(3.2, 5.0)*k; i += 1


def place(p, height, clear):
    """Each cliff a piece of its own; then stone where stone would lie: at the cliffs' feet, big near the rock and small farther off, never on a way."""
    height(0., 0.); global ROCKS; ROCKS = []
    for k, (line, brow, foot, n, seed, a) in CLIFFS.items():
        if 'crop' in a: outcrops(p, height, line, seed); continue
        m = Mesh(); rockface.face(m, line, brow, FEET[k], seed, n, **a); ROCKS += [v[0].reshape(-1, 3, 3) for v in m.merged().values()]; p.world('Cliff'+k, m, 'bluff')
    [p.piece(k, m) for k, m in stones().items()]; [p.put(k, (x, y, z), a, s, 'bluff') for k, x, y, z, a, s in (('FallenOutcrop', -212.9, -16.7, 6.75, 1.75, .66), ('FallenOutcrop', -220.4, -14.5, 6.9, 1.5, .92), ('FallenLedge', -218.0, -13.4, 5.3, 2.3, .85), ('FallenLedge', -211.0, -26.0, 5.9, 1.2, .5), ('FallenOutcrop', -218.2, -12.0, 8.0, .4, .55), ('FallenLedge', -212.9, -16.6, 8.75, 1.75, .62))]          # where the hill was cut for the river stair
    r = np.random.default_rng(77); put = []
    for k, (line, brow, foot, _, _, a) in CLIFFS.items():
        _, S, Q, N = rockface._line(line, .5); low = 'lean' in a; n = int(S[-1]/(6.8 if low else 5.6))
        for _ in range(n*14):
            if n <= 0: break
            j = int(r.integers(1, len(S)-1)); big = r.random() < (.2 if low else .55); e = a.get('lean', rockface.OUT)+.55+(r.uniform(.0, .7) if big else abs(r.normal(.7, 1.1))); q = Q[j]+N[j]*e+r.normal(0, .2, 2); z = float(height(*q)); s = float(r.uniform(.8, 1.35) if big else r.uniform(.5, .95)); w = 1.5*s if big else .9*s
            if clear.distance(sh.Point(q)) < w or z < -.9 or any(np.hypot(*(q-o[:2])) < (w+o[2])*.72 for o in put): continue
            name = 'Fallen'+(('Block', 'Slab')[int(r.integers(2))] if big else ('Boulder', 'Heap', 'Heap')[int(r.integers(3))]); put.append((*q, w)); n -= 1; p.put(name, (*q, z-.26*s), float(r.uniform(0, 6.3)), s, 'bluff')
