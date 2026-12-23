"""Two cranes made by one method and one set of parts, plainly not the same crane: Tsonac's and Thorn's.

    python tools/cranes_proof.py make OUT          sheets and models (a few minutes the first time, seconds after)
    blender -b --python tools/cranes_proof.py -- look OUT      pictures

Read it as an example of kits/core/lite/{craft,hoist,weather}.py and kits/core/sheets. Do not copy a crane into a city:
take the order of thought in hoist.py and make the machine your people would make.
"""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
Z = np.array([0, 0, 1.])


def sheets(city):
    from sheets import metal, wood
    from sheets.fibre import Fibre
    from sheets.masonry import Stone, of
    if city == 'tsonac':        # wet, old, heavy: grey timber, laid rope, pale stone with moss, a little black iron
        wall = Stone(base=(158, 146, 122), pale=(200, 190, 166), grain='rock_08', high=(.40, .70), long=(.55, 1.5), split=.3, chips=.9, moss=.32, runs=.75, vary=.9, deep=.016, proud=.009, tilt=.005, gap=.010, pits=.7, seed=1)
        one = of(wall, high=(3.9, 4.1), long=(3.9, 4.1), split=0, vary=.3, tool='peck', moss=.12, runs=.3, rough=.008, seed=6)        # one stone, no joints
        return dict(wood=wood.Wood(base=(112, 90, 64), grey=.55, tool='adze', moss=.3, rings=95, checks=.9, joints=False, seed=3),
                    metal=(metal.of(metal.IRON, rust=.6, pits=.7, rub=.2, blows=15, dents=1.3, seed=3), metal.of(metal.BRONZE, green=.6, rub=.3, seed=3)),
                    fibre=Fibre(straw=(128, 116, 80), cane=(110, 104, 70), rope=(146, 124, 84), age=.45, wet=.35, weave='plain', strand=.034, lay=.08, seed=3), wall=wall,
                    flag=of(wall, lay='slabs', base=(136, 128, 112), split=0, moss=.14, runs=0, wet=.8, worn=.3, deep=.008, corner=.02, rough=.0018, seed=3),
                    block=one)
    wall = Stone(base=(196, 170, 128), pale=(224, 204, 166), joint=(150, 130, 100), others=(((176, 142, 104), .22), ((168, 160, 142), .12)), grain='rock_01', high=(.26, .34), long=(.42, .70), chips=.12, tool='margin', flush=.35, vary=.45, deep=.006, proud=.002, tilt=.001, corner=.010, crooked=.002, gap=.010, pits=.25, rough=.0016, seed=2)
    return dict(wood=wood.Wood(base=(98, 52, 34), smoke=.3, grey=.03, tool='planed', rings=160, joints=False, seed=2),
                metal=(metal.of(metal.BRONZE, base=(98, 70, 38), bright=(210, 166, 96), skin=(54, 39, 23), rub=.6, skinned=.35, seed=2), metal.of(metal.IRON, base=(42, 47, 58), bright=(120, 128, 142), skin=(24, 27, 36), rub=.3, blows=8, dents=.6, skinned=.4, seed=2)),
                fibre=Fibre(rope=(150, 52, 40), dye=(128, 52, 44), weave='lozenge', age=.05, strand=.018, seed=2), wall=wall,
                flag=of(wall, high=(.50, .62), long=(.5, .95), others=(((120, 64, 48), .12), ((96, 104, 100), .16)), tool='comb', worn=.8, flush=0, joint=(92, 80, 62), seed=4),
                block=None)


def stocks():
    from sheets import fibre, metal, wood
    from lite.craft import Stock
    W = Stock('wood', wood.rows())
    I = Stock('metal', {'a': metal.rows(0)['strap'], 'b': metal.rows(1)['strap'], 'worn': metal.rows(0)['worn']}, metal.METRES, 'iron', whole=('a', 'b'))
    return W, I, Stock('fibre', fibre.rows(), 2., 'fibre')


def between(a, b, t):
    return np.asarray(a, float) + (np.asarray(b, float) - a) * t


def tsonac(m):
    """Masons' tread-wheel crane. Heavy grey timber, no straps: everything is lashed and wedged, and the wheel is walked."""
    from lite import craft, hoist
    W, I, F = stocks()
    rope = (F, 'rope')
    lash = lambda at, ax, w, h, n, r=.019: craft.lashing(m, at, ax, w, h, n, r, F)
    big = dict(arris=.022)
    for s in (-1, 1):
        for x in (-2.15, -.3, 1.45):                                    # stone pads: no timber on wet paving
            m.box('block', (x, s * 1.05, 0), (.74, .66, .24), yaw=.05 * s * x, top=.88)
        craft.member(m, (-2.65, s * 1.05, .38), (2.05, s * 1.05, .38), .34, .30, W, 'beam0', seed=s + 2, **big)
        A0, A1 = np.array([1.35, s * 1.05, .48]), np.array([.12, s * .50, 5.45])
        B0, B1 = np.array([-2.1, s * 1.05, .48]), np.array([-.06, s * .50, 5.2])
        craft.member(m, A0, A1, .30, .32, W, 'beam0', seed=s + 5, taper=.84, **big)
        craft.member(m, B0, B1, .26, .28, W, 'beam1', seed=s + 7, taper=.84, **big)
        a, b = between(A0, A1, .225), between(B0, B1, .235)              # the rail that carries the axle
        e = craft.unit(b - a)
        craft.member(m, a - e * .42, b + e * .42, .20, .24, W, 'edge', seed=s, arris=.016)
        lash(a, A1 - A0, .36, .38, 5, .022); lash(b, B1 - B0, .32, .34, 5, .022)
        for p in (A0, B0):                                               # wedges at the feet
            craft.member(m, p + [.0, -s * .24, -.08], p + [.0, s * .24, -.02], .10, .07, W, 'edge', arris=.006)
        a = between(A0, A1, .87)
        lash(a - [.02, 0, 0], A1 - A0, .42, .52, 7, .027)
    craft.member(m, (.24, -.98, 4.62), (.24, .98, 4.62), .26, .26, W, 'beam1', seed=4, **big)                    # carries the jib
    craft.member(m, (.90, -1.25, 2.42), (.90, 1.25, 2.42), .22, .24, W, 'beam1', seed=5, **big)                  # carries the struts
    J0, J1 = np.array([-1.75, 0, 4.13]), np.array([4.75, 0, 6.70])
    f = craft.unit(J1 - J0)
    for s in (-1, 1):                                                    # two poles, the sheaves between them
        o = np.array([0, s * .21, 0])
        craft.member(m, J0 + o, J1 + o, .22, .34, W, 'beam0', seed=s + 9, taper=.78, **big)
        craft.member(m, np.array([.96, s * .21, 2.46]), between(J0, J1, .665) + o - [0, 0, .12], .17, .22, W, 'edge', seed=s + 3, arris=.014)
    for t, n in ((.05, 5), (.45, 4), (.665, 6), (.93, 5)):
        c = between(J0, J1, t)
        k = 1 - .22 * t
        craft.member(m, c - [0, .12, 0], c + [0, .12, 0], .16, .2, W, 'edge', ends=(False, False), arris=0)
        lash(c, f, .66 * (.5 + .5 * k), .36 * k, n, .026)
    # Rope: from the walked drum, over a wheel at the crotch, along between the poles, over the head, round the block, made fast.
    ax = np.array([-.42, 0, between((1.35, 0, .48), (.12, 0, 5.45), .225)[2] + .22])
    craft.turned(m, ax - [0, 1.22, 0], (0, 1, 0), [(0, .085), (3.4, .085)], W, 'beam1', 9)
    c, r = hoist.drum(m, ax - [0, .52, 0], ax + [0, .52, 0], .20, W, 'beam1', rope, 13, .024, .34, 14, .42)
    side = c[1]
    top, tip = between(J0, J1, .275) + [0, 0, .16], between(J0, J1, .975) + [0, 0, .02]
    low = np.array([tip[0] - .04, 0, 4.12])
    for q, R in ((top, .22), (tip, .24)):
        hoist.sheave(m, q, (0, 1, 0), R, .10, W, 'edge', 14)
        craft.pin(m, q - [0, .345, 0], q + [0, .345, 0], .028, I, 'a', 8)
    foot = hoist.block(m, low, .17, .09, (W, 'edge'), (W, 'edge'), (I, 'a'))
    way = hoist.reeve([(ax + [0, 0, 0], r, 1), (top, .22 * .86 + .012, 1), (tip, .24 * .86 + .012, 1), (low, .17 * .86 + .012, 1), tuple(between(J0, J1, .925) - [0, 0, .16])], (0, 1, 0))
    way = np.array(way); up = np.argmax(way[:, 2] > 4.2)
    way[:up + 1, 1] = np.linspace(side, 0, up + 1)
    craft.rope(m, way, .024, F)
    stone = np.array([foot[0], 0, foot[2] - 1.02])
    m.box('block', stone - [0, 0, .31], (1.02, .74, .62), yaw=.25, top=.98)
    hoist.sling(m, foot, stone, (1.02, .74, .62), .021, F, 'rope', .25)
    # The weight behind: a rough stone slung from the tail.
    tail = between(J0, J1, .05) - [0, 0, .18]
    m.box('block', tail - [0, 0, 1.28], (.74, .62, .56), yaw=-.2, top=.93)
    hoist.sling(m, tail, tail - [0, 0, 1.0], (.74, .62, .56), .021, F, 'rope', -.2)
    # Tread wheel, walked from inside: two rims and boards between.
    R = 1.42
    for y in (1.52, 2.06):
        hoist.wheel(m, ax + [0, y, 0], (0, 1, 0), R, W, 'edge', .13, .075, 6, .10, (.15, .14), 18, turn=.2)
    for i in range(18):
        a = (i + .5) * math.tau / 18
        d = np.array([math.cos(a), 0, math.sin(a)])
        c = ax + d * (R - .15)
        craft.member(m, c + [0, 1.50, 0], c + [0, 2.08, 0], .24, .035, W, 'edge', up=d, arris=0, seed=i)
    for y in (-1.2, 2.16):
        craft.turned(m, ax + [0, y - .02, 0], (0, 1, 0), [(0, .09), (.0, .115), (.05, .115), (.05, .09)], I, 'a', 9, cap=False)
    craft.rope(m, [np.array([1.75 + .30 * math.cos(a) * (1 - .015 * a), -.45 + .30 * math.sin(a) * (1 - .015 * a), .03 + .012 * a]) for a in np.arange(0, 20, .5)], .024, F, sides=5)      # a coil on the paving


def thorn(m):
    """Merchants' slewing crane. One mast in a bronze race, a bent horn of a jib, a chain stay, a geared hand winch."""
    from lite import craft, hoist
    W, I, F = stocks()
    bronze, iron = (I, 'a'), (I, 'b')
    n = 12
    def drumstone(mat, z0, z1, r0, r1):
        A = np.linspace(0, math.tau, n + 1)
        for a, b in zip(A, A[1:]):
            p = lambda t, r, z: (r * math.cos(t), r * math.sin(t), z)
            u = lambda t: t * 1.15 / 4 * 1.09
            m.quad(mat, p(a, r0, z0), p(b, r0, z0), p(b, r1, z1), p(a, r1, z1), [(u(a), z0 / 4), (u(b), z0 / 4), (u(b), z1 / 4), (u(a), z1 / 4)])
    drumstone('wall', 0, .14, 1.42, 1.38); drumstone('wall', .14, .86, 1.16, 1.12); drumstone('wall', .86, .94, 1.20, 1.32); drumstone('wall', .94, 1.04, 1.32, 1.32)
    for z, r in ((.14, 1.38), (1.04, 1.32)):
        m.poly('flag', [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.tau, n, endpoint=False)])
    craft.turned(m, (0, 0, 1.04), Z, [(0, .62), (.05, .64), (.09, .60), (.10, .44), (.16, .42), (.24, .33), (.27, .31)], *bronze, 20)
    craft.member(m, (0, 0, 1.1), (0, 0, 5.5), .40, .40, W, 'beam0', up=(1, 0, 0), arris=.045)
    for z, t in ((1.40, .20), (2.12, .12), (3.72, .12), (5.36, .22)):
        craft.hoop(m, (0, 0, z), Z, .40, .40, t, *bronze, up=(1, 0, 0), gauge=.018)
        for y in (-1, 1):
            craft.pin(m, (0, 0, z), (0, y * .219, z), .026, *iron, sides=8, heads=(False, True))
    # The horn: bent timber, thick at the mast, drawn out to the tip.
    B = np.array([[.16, 0, 1.72], [2.75, 0, 1.95], [3.72, 0, 5.95]])
    t = np.linspace(0, 1, 11)[:, None]
    P, T = craft.bent(m, B[0] * (1 - t) ** 2 + 2 * B[1] * t * (1 - t) + B[2] * t ** 2, .26, .40, W, 'beam1', taper=.58, arris=.03)
    for i, w in ((1, .16), (4, .10), (7, .10), (9, .14)):
        k = 1 - .42 * i / 10
        craft.hoop(m, P[i], T[i], .26 * k, .40 * k, w, *bronze, up=(0, 0, 1), gauge=.014)
        craft.pin(m, P[i] - [0, .13 * k + .015, 0], P[i] + [0, .13 * k + .015, 0], .022, *iron, sides=8)
    craft.member(m, (.12, 0, 3.72), P[6] + [.0, 0, 0], .15, .18, W, 'edge', arris=.02)                             # the tie
    craft.turned(m, between((.2, 0, 3.72), P[6], .5) - craft.unit(P[6] - [.2, 0, 3.72]) * .09, P[6] - [.2, 0, 3.72], [(0, .115), (.03, .14), (.09, .155), (.15, .14), (.18, .115)], *bronze, 10)
    for y in (-.11, .11):                                                # the stay takes the pull
        craft.chain(m, craft.sag((.16, y, 5.36), P[9] + [-.06, y * .9, .10], .015, 6), *iron, .20, .021)
    # Mast head: two bronze cheeks, a wheel between them, a spear above.
    head = np.array([0, 0, 5.86])
    for y in (-.105, .105):
        hoist.plate(m, head + [0, y, 0], (0, 1, 0), [(-.17, -.50), (.17, -.50), (.235, -.24), (.265, -.02), (.245, .17), (.16, .33), (0, .46), (-.16, .33), (-.245, .17), (-.265, -.02), (-.235, -.24)], .03, *bronze)
    craft.turned(m, head + [0, 0, .34], Z, [(0, .06), (.03, .13), (.08, .14), (.12, .07), (.17, .05), (.24, .085), (.34, .06), (.66, .006)], *bronze, 10)
    hoist.sheave(m, head, (0, 1, 0), .24, .11, *iron, sides=16)
    craft.pin(m, head - [0, .122, 0], head + [0, .122, 0], .04, *iron, sides=8)
    tip = P[10] + [.10, 0, .10]
    for y in (-.10, .10):
        hoist.plate(m, tip + [-.02, y, -.02], (0, 1, 0), [(-.20, -.42), (.02, -.40), (.16, -.20), (.215, -.02), (.20, .12), (.11, .22), (-.02, .245), (-.14, .19), (-.215, .06), (-.23, -.12)], .025, *bronze)
    hoist.sheave(m, tip, (0, 1, 0), .19, .10, *iron, sides=14)
    craft.pin(m, tip - [0, .115, 0], tip + [0, .115, 0], .035, *iron, sides=8)
    # Winch on the back of the mast: drum, wheel, pinion and crank, each on a pin between two cheeks.
    d = np.array([-.62, 0, 2.02])
    for y in (-.36, .36):
        hoist.plate(m, (-.42, y, 2.02), (0, 1, 0), [(-.35, .10), (-.27, .20), (-.12, .25), (.10, .34), (.24, .36), (.24, -.42), (.12, -.40), (-.10, -.27), (-.27, -.20), (-.35, -.10)], .035, *bronze)
    for z in (1.78, 2.26):
        craft.member(m, (-.24, -.40, z), (-.24, .40, z), .09, .09, W, 'edge', arris=.01)
    c, r = hoist.drum(m, d - [0, .33, 0], d + [0, .33, 0], .115, W, 'beam1', (F, 'rope'), 11, .017, .21, 14, .5)
    craft.pin(m, d - [0, .40, 0], d + [0, .40, 0], .045, *iron, sides=8)
    hoist.cog(m, d + [0, .45, 0], (0, 1, 0), .33, .055, 24, *iron, tooth=.04)
    p = d + [.05, .45, -.47]
    hoist.cog(m, p, (0, 1, 0), .085, .07, 8, *bronze, tooth=.035, spokes=0)
    craft.member(m, p + [.0, -.88, 0], p + [0, .16, 0], .045, .045, *iron, arris=.008)
    a = p + [0, .15, 0]; b = a + [-.30, 0, -.16]
    craft.member(m, a, b, .05, .035, *iron, up=(0, 1, 0), arris=.006)
    craft.turned(m, b, (0, 1, 0), [(0, .018), (.02, .026), (.10, .032), (.18, .026), (.20, .018)], W, 'edge', 8)
    low = np.array([tip[0] + .02, 0, 3.05])
    hoist.block(m, low, .15, .085, bronze, iron, iron)
    way = np.array(hoist.reeve([(d, r, 1), (head, .24 * .86 + .01, 1), (tip, .19 * .86 + .01, 1), (low, .15 * .86 + .01, 1), tuple(tip + [-.17, 0, -.30])], (0, 1, 0)))
    up = np.argmax(way[:, 2] > 5.5)
    way[:up + 1, 1] = np.linspace(c[1], 0, up + 1)
    craft.rope(m, way, .019, F)


def make(out):
    from sheets import fibre, field, masonry, metal, wood
    from lite import weather
    from lite.mesh import Mesh, TILE
    TILE.update(wall=4., flag=4., block=4.)
    for city, build, c in (('tsonac', tsonac, weather.Climate(damp=1.8, foot=.5, green=.55, runs=.6, moss=.55)), ('thorn', thorn, weather.Climate(damp=.5, foot=.25, green=0, runs=.12, moss=0, bleach=.25))):
        d = Path(out) / city
        d.mkdir(parents=True, exist_ok=True)
        s = sheets(city)
        for k, f in (('wood', lambda: wood.timber(s['wood'])), ('metal', lambda: metal.pair(*s['metal'])), ('fibre', lambda: fibre.fibre(s['fibre'])), ('wall', lambda: masonry.stone(s['wall'], 1024)), ('flag', lambda: masonry.stone(s['flag'], 1024)), ('block', lambda: masonry.stone(s['block'], 1024))):
            if s[k] and not (d / (k + '.png')).exists():
                field.save(d, k, *f()[:4])
                (d / (k + '_d.png')).rename(d / (k + '.png'))
        m = Mesh()
        build(m)
        print(city, m.count, 'triangles', len(m.parts), 'materials', {k: sum(len(r[0]) for r in v) for k, v in m.parts.items()}, flush=True)
        weather.apply(m, c, dict(wood='timber', metal='metal', fibre='reed'))
        g = Mesh()
        g.quad('flag', (-5, -4, 0), (7, -4, 0), (7, 4, 0), (-5, 4, 0))
        q = {**{k: v for k, v in m.merged().items()}}
        for k, v in g.merged().items():
            q[k] = tuple(np.concatenate([a, b]) for a, b in zip(q[k], v)) if k in q else v
        np.savez(d / 'mesh.npz', **{f'{k}|{i}': v[i] for k, v in q.items() for i in range(4)})


SKINS = dict(block=(1, (.6, .55, .5), 20, .25), wall=(1, (.5, .5, .5), 20, .25), flag=(1, (.5, .5, .5), 30, .3), wood=(1, (.3, .2, .1), 24, .3), metal=(1, (.1, .1, .1), 160, 1., ('Bronze_e', 1.5)), fibre=(1, (.4, .3, .2), 12, .15))
VIEWS = dict(tsonac=dict(whole=((4.6, -10.2, 2.4), (.95, 0, 3.15), 30), near=((3.0, -3.6, 5.2), (.3, .1, 4.7), 30), low=((-1.5, 5.6, 1.9), (-.2, .6, 1.75), 26)),
             thorn=dict(whole=((4.0, -9.4, 2.2), (1.1, 0, 3.35), 30), near=((-2.2, -2.5, 6.3), (.3, 0, 5.3), 30), low=((-2.6, 2.3, 2.5), (-.35, .1, 1.95), 30)))


def look(out, skins=SKINS, views=VIEWS):
    from lite.show import Stage
    for city, V in views.items():
        g = Stage(skins, maps=Path(out) / city, sun=(40, 150))
        z = np.load(Path(out) / city / 'mesh.npz')
        g.piece(city, {k: [z[f'{k}|{i}'] for i in range(4)] for k in dict.fromkeys(a.split('|')[0] for a in z)})
        g.place(city)
        for v, (eye, aim, lens) in V.items():
            g.shoot(str(Path(out) / f'{city}-{v}.jpg'), eye, aim, lens=lens, size=(800, 900) if v == 'whole' else (800, 600))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    dict(make=make, look=look)[a[0]](a[1])
