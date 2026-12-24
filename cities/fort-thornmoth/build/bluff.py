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
    South=([(-203.2, -39.4), (-207.4, -36.2), (-210.4, -31.4), (-210.9, -28.6), (-210.2, -26.6)], [6.9, 8.9, 9.7, 9.5, 8.4], [3.6, 4.2, 4.9, 4.9, 4.9], 1080, 11, dict(back=1.2)),
    River=([(-214.3, -16.6), (-215.4, -14.2), (-217.8, -11.9), (-222.4, -10.7)], [9.3, 9.9, 10.0, 10.3], [5.6, 4.9, 4.3, 4.6], 820, 12, dict(back=1.2)),
    # the crag itself: it rides up and down the wall's foot all round, and goes back to the stone
    CragN=([(-221.6, -10.8), (-227., -10.9), (-233., -11.8), (-240., -11.5), (-247.4, -12.0)], [10.2, 11.9, 10.6, 12.3, 10.7], None, 1300, 13, dict(step=.30, ends=(1, 0), back=3.2, deep=1.0)),
    CragNW=([(-246.8, -12.0), (-253., -11.4), (-259., -11.2), (-265.6, -10.7), (-268.9, -13.8), (-269.2, -20.), (-268.2, -26.5)], [10.8, 12.6, 11.4, 13.1, 12.6, 11.5, 10.6], None, 1400, 19, dict(step=.30, ends=(0, 1), back=2.9, deep=1.0)),
    CragSW=([(-268.2, -43.4), (-269.1, -49.), (-269., -55.6), (-265.6, -59.1), (-259., -58.6), (-252.6, -58.0)], [10.7, 12.2, 13.0, 12.7, 11.3, 11.9], None, 1400, 20, dict(step=.30, ends=(1, 0), back=2.9, deep=1.0)),
    CragS=([(-253.2, -58.0), (-246., -58.5), (-238., -58.0), (-230., -58.8), (-223.2, -59.0), (-220.6, -56.), (-220.4, -51.)], [11.8, 10.7, 12.4, 11.1, 12.4, 11.7, 10.5], None, 1400, 14, dict(step=.30, ends=(0, 1), back=2.9, deep=1.0)),
    Toll=([(-183.6, -48.6), (-190., -45.8), (-196., -43.2), (-202.4, -40.6)], [6.5, 7.5, 8.1, 9.3], None, 1000, 21, dict(back=1.0)),
    TollS=([(-207., -56.6), (-200.6, -58.4), (-194.6, -60.6), (-190.4, -65.6)], [9.9, 8.4, 6.9, 4.6], None, 800, 22, {}),
    ShoreS=([(-193.9, -34.2), (-190.4, -36.), (-187., -39.6), (-184.6, -45.), (-181., -48.4), (-176.4, -49.4)][::-1], [1.6, 2.6, 3.4, 3.9, 3.6, 2.6][::-1], [-.9]*6, 900, 17, dict(lean=1.2, bed=.7, deep=.7)),
    ShoreN=([(-196.6, -8.), (-200.6, -5.2), (-204.2, -.4), (-208.6, 4.4)], [1.7, 2.6, 2.9, 2.6], [-.8, -.6, -.2, .5], 560, 18, dict(lean=1.1, bed=.7, deep=.7)),
    CutN=([(-290.5, -33.6), (-283.5, -32.), (-276., -30.6), (-270.6, -30.3)], [7.6, 9.6, 11., 10.8], [5.4, 7.4, 9.1, 10.], 860, 15, dict(back=.5, lean=.55, bed=.42, deep=.34, turf=1)),
    CutS=([(-271.6, -39.8), (-277.4, -40.6), (-284.6, -42.4), (-291., -44.6)], [10.35, 9.7, 8.5, 6.9], [9.3, 8.2, 6.8, 5.2], 860, 16, dict(back=.5, lean=.55, bed=.42, deep=.34, turf=1)))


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
    K['Block'] = carve(411, [((0, 0, .5), (1.35, 1.0, .95))], 150, beds=(.62, .16, (.12, -.1)), depth=.5, grid=52, **B); K['Slab'] = carve(422, [((0, 0, .25), (1.7, 1.15, .55)), ((1.1, .5, .1), (.9, .8, .5))], 136, beds=(.40, .16, (-.18, .1)), depth=.45, grid=52, **B)
    K['Boulder'] = carve(433, [((0, 0, .35), (.95, .8, .75))], 116, depth=.4, grid=44, worn=.24, rough=.06, moss=.55, sides=11); K['Heap'] = carve(444, [((0, 0, .15), (.62, .5, .42)), ((.8, .3, .05), (.42, .38, .3)), ((.2, -.7, 0), (.36, .4, .28)), ((-.7, -.35, 0), (.3, .3, .24))], 78, depth=.25, grid=60, worn=.2, rough=.05, moss=.4, sides=10)
    return {'Fallen'+k: m for k, m in K.items()}


def place(p, height, clear):
    """Each cliff a piece of its own; then stone where stone would lie: at the cliffs' feet, big near the rock and small farther off, never on a way."""
    height(0., 0.); global ROCKS; ROCKS = []
    for k, (line, brow, foot, n, seed, a) in CLIFFS.items(): m = Mesh(); rockface.face(m, line, brow, FEET[k], seed, n, **a); ROCKS += [v[0].reshape(-1, 3, 3) for v in m.merged().values()]; p.world('Cliff'+k, m, 'bluff')
    [p.piece(k, m) for k, m in stones().items()]; r = np.random.default_rng(77); put = []
    for k, (line, brow, foot, _, _, a) in CLIFFS.items():
        _, S, Q, N = rockface._line(line, .5); low = 'lean' in a; n = int(S[-1]/(5.4 if low else 4.2))
        for _ in range(n*14):
            if n <= 0: break
            j = int(r.integers(1, len(S)-1)); big = r.random() < (.2 if low else .55); e = a.get('lean', rockface.OUT)+.55+(r.uniform(.0, .7) if big else abs(r.normal(.7, 1.1))); q = Q[j]+N[j]*e+r.normal(0, .2, 2); z = float(height(*q)); s = float(r.uniform(.8, 1.35) if big else r.uniform(.5, .95)); w = 1.5*s if big else .9*s
            if clear.distance(sh.Point(q)) < w or z < -.9 or any(np.hypot(*(q-o[:2])) < (w+o[2])*.72 for o in put): continue
            name = 'Fallen'+(('Block', 'Slab')[int(r.integers(2))] if big else ('Boulder', 'Heap', 'Heap')[int(r.integers(3))]); put.append((*q, w)); n -= 1; p.put(name, (*q, z-.26*s), float(r.uniform(0, 6.3)), s, 'bluff')
