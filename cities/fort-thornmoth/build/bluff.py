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
    South=([(-203.2, -39.4), (-207.4, -36.2), (-210.6, -31.6), (-211.9, -25.3)], [6.9, 8.9, 10.0, 10.15], [3.6, 4.2, 4.9, 6.0], 900, 11, {}),
    River=([(-213.4, -18.9), (-214.4, -13.), (-215.4, -6.8), (-218.8, -1.4), (-225.2, 1.)], [10.1, 10.1, 9.9, 9.6, 9.4], [6.4, 4.7, 3.4, 3.0, 4.0], 1250, 12, {}),
    North=([(-224.6, .9), (-234., 1.9), (-244., 1.), (-254., 2.), (-263., .4), (-270., -4.), (-274.4, -11.)], [9.4, 9.2, 9.5, 9.2, 9.3, 9.0, 8.4], [4.2, 4.5, 4.9, 4.8, 5.0, 5.4, 6.2], 1150, 13, dict(step=.34)),
    Back=([(-274., -55.), (-266., -61.4), (-254., -63.4), (-243., -62.4), (-232., -63.8), (-222., -62.6), (-214.4, -58.4), (-211., -52.2)], [8.7, 9.7, 9.8, 10., 9.8, 9.8, 9.1, 8.7], [5.0, 5.2, 5.4, 5.0, 4.9, 5.2, 4.2, 5.6], 1250, 14, dict(step=.34)),
    ShoreS=([(-193.9, -34.2), (-190.4, -36.), (-187., -39.6), (-184.6, -45.), (-181., -48.4), (-176.4, -49.4)][::-1], [1.6, 2.6, 3.4, 3.9, 3.6, 2.6][::-1], [-.9]*6, 900, 17, dict(lean=1.2, bed=.7, deep=.7)),
    ShoreN=([(-196.6, -8.), (-200.6, -5.2), (-204.2, -.4), (-208.6, 4.4)], [1.7, 2.6, 2.9, 2.6], [-.8, -.6, -.2, .5], 560, 18, dict(lean=1.1, bed=.7, deep=.7)),
    CutN=([(-290.5, -33.6), (-283.5, -32.), (-276., -30.6), (-270.6, -30.3)], [7.6, 9.6, 11., 10.8], [5.4, 7.4, 9.1, 10.], 520, 15, dict(lean=.9, bed=.55, deep=.38, turf=1)),
    CutS=([(-271.6, -39.8), (-277.4, -40.6), (-284.6, -42.4), (-291., -44.6)], [10.35, 9.7, 8.5, 6.9], [9.3, 8.2, 6.8, 5.2], 480, 16, dict(lean=.9, bed=.55, deep=.38, turf=1)))


def ground(X, Y, z):
    P = sh.points(X, Y)
    for line, brow, foot, _, _, k in CLIFFS.values(): z = rockface.behind(X, Y, z, line, brow, foot, 7. if 'lean' not in k else 5.)
    l = LineString(ROAD); d, s = sh.distance(l, P), sh.line_locate_point(l, P); lv = np.interp(s, [0, 8.3, 16.5, 26], [5.2, 7.1, 9.0, Z-.06]); k = np.clip((4.6-d)/1.8, 0, 1); z = z*(1-k)+lv*k
    d = sh.distance(QUAYS, P); z = np.where(d < 1.25, np.minimum(z, QUAY-.4), z)
    for g, lv in ((box(-211.2, -24.9, -206.4, -19.8), STEP), (box(-210.6, -20.5, -206.3, -13.2), None), (box(-218., -23.6, -210., -20.4), 'down'), (box(-209.3, -24.0, -206.2, -20.9), QUAY)):
        q = np.interp(Y, [-21.1, -14.3], [STEP, QUAY]) if lv is None else np.interp(X, [HEAD[0]-.9, -211.7], [Z, STEP]) if lv == 'down' else lv; z = np.where(sh.distance(g, P) < .95, np.minimum(z, q-.45), z)
    d = sh.distance(box(-190.6, -32., -186., -9.6), P); return np.where((X > -193.) & (d < 9), np.minimum(z, -1.5+(np.maximum(d-2.6, 0)/6.4)**1.4*3.6), z)          # deep water along the quay's front


@lru_cache(1)
def stones():
    """Fallen stone of the bluff, by the shared sculptor: a split block, a slab, a boulder, a heap."""
    from lite.rock import carve
    B = dict(worn=.10, rough=.07, moss=.5, sides=10); K = {}
    K['Block'] = carve(411, [((0, 0, .5), (1.35, 1.0, .95))], 96, beds=(.62, .16, (.12, -.1)), depth=.5, grid=52, **B); K['Slab'] = carve(422, [((0, 0, .25), (1.7, 1.15, .55)), ((1.1, .5, .1), (.9, .8, .5))], 100, beds=(.40, .16, (-.18, .1)), depth=.45, grid=52, **B)
    K['Boulder'] = carve(433, [((0, 0, .35), (.95, .8, .75))], 72, depth=.4, grid=44, worn=.24, rough=.06, moss=.55, sides=11); K['Heap'] = carve(444, [((0, 0, .15), (.62, .5, .42)), ((.8, .3, .05), (.42, .38, .3)), ((.2, -.7, 0), (.36, .4, .28)), ((-.7, -.35, 0), (.3, .3, .24))], 96, depth=.25, grid=60, worn=.2, rough=.05, moss=.4, sides=10)
    return {'Fallen'+k: m for k, m in K.items()}


def place(p, height, clear):
    """Each cliff a piece of its own; then stone where stone would lie: at the cliffs' feet, big near the rock and small farther off, never on a way."""
    for k, (line, brow, foot, n, seed, a) in CLIFFS.items(): m = Mesh(); rockface.face(m, line, brow, foot, seed, n, **a); p.world('Cliff'+k, m, 'bluff')
    [p.piece(k, m) for k, m in stones().items()]; r = np.random.default_rng(77); put = []
    for k, (line, brow, foot, _, _, a) in CLIFFS.items():
        _, S, Q, N = rockface._line(line, .5); low = 'lean' in a; n = int(S[-1]/(5.4 if low else 4.2))
        for _ in range(n*14):
            if n <= 0: break
            j = int(r.integers(1, len(S)-1)); big = r.random() < (.2 if low else .55); e = a.get('lean', rockface.OUT)+.55+(r.uniform(.0, .7) if big else abs(r.normal(.7, 1.1))); q = Q[j]+N[j]*e+r.normal(0, .2, 2); z = float(height(*q)); s = float(r.uniform(.8, 1.35) if big else r.uniform(.5, .95)); w = 1.5*s if big else .9*s
            if clear.distance(sh.Point(q)) < w or z < -.9 or any(np.hypot(*(q-o[:2])) < (w+o[2])*.72 for o in put): continue
            name = 'Fallen'+(('Block', 'Slab')[int(r.integers(2))] if big else ('Boulder', 'Heap', 'Heap')[int(r.integers(3))]); put.append((*q, w)); n -= 1; p.put(name, (*q, z-.12*s), float(r.uniform(0, 6.3)), s, 'bluff')
