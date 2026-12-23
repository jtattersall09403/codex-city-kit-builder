"""A strap hinge, its rivets, a ring, a chain and a lamp by one method in three cities, on a piece of door in raking light.

    python tools/ironwork_proof.py make OUT
    blender -b --python tools/ironwork_proof.py -- look OUT

An example of kits/core/sheets/metal.py, lite/ironwork.py and lite/craft.py. The shapes belong to nobody yet: design your own.
"""
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
Z = np.array([0, 0, 1.])
OUT = np.array([0, -1., 0])


def looks():
    from sheets import wood
    from sheets.glass import Window
    from sheets.metal import BRONZE, IRON, of
    W = wood.Wood
    return dict(
        gideon=dict(wood=W(base=(104, 72, 46), joints=False, seed=1), metal=(of(IRON, rub=.25), BRONZE), glass=Window()),
        thorn=dict(wood=W(base=(98, 52, 34), smoke=.3, grey=.03, tool='planed', rings=160, joints=False, seed=2),
                   metal=(of(BRONZE, base=(98, 70, 38), bright=(210, 166, 96), skin=(54, 39, 23), rub=.6, skinned=.35, seed=2),
                          of(IRON, base=(42, 47, 58), bright=(120, 128, 142), skin=(24, 27, 36), rub=.3, blows=8, dents=.6, skinned=.4, seed=2)),
                   glass=Window(pattern='scale', panes=(6, 6), tints=(((196, 130, 48), .75), ((150, 70, 40), .15), ((92, 120, 92), .1)), lead=(108, 78, 46), clear=.85, seed=2)),
        tsonac=dict(wood=W(base=(112, 90, 64), grey=.55, tool='adze', moss=.3, rings=95, checks=.9, joints=False, seed=3),
                    metal=(of(IRON, rust=.62, pits=.8, rub=.2, blows=15, dents=1.3, seed=3),
                           of(BRONZE, green=.72, base=(80, 53, 35), bright=(170, 108, 62), skin=(44, 30, 22), rub=.3, blows=17, dents=1.1, seed=3)), glass=None))


def door(m, W, seed, thick=.06):
    """Five boards and a post, the ground the ironwork lies on. The boards' face is y = 0."""
    from lite import craft
    for i in range(5):
        craft.member(m, (-.30 + .2 * i, thick / 2, -.05), (-.30 + .2 * i, thick / 2, 1.1), .196, thick, W, f'board{i % 4}', up=(0, 1, 0), arris=.005, seed=seed + i, ends=(False, False))
    m.quad('wood', (-.6, thick - .004, -.05), (.62, thick - .004, -.05), (.62, thick - .004, 1.1), (-.6, thick - .004, 1.1), [(0, .5), (.6, .5), (.6, .6), (0, .6)], .25)
    craft.member(m, (-.53, .02, -.05), (-.53, .02, 1.1), .20, .20, W, 'beam0', up=(0, 1, 0), arris=.012, seed=seed, ends=(False, False))


def hang(m, top, foot, stock, row, link, bar):
    """A bracket pin in the boards, and a chain from it."""
    from lite import craft
    craft.chain(m, [top, foot], stock, row, link, bar)


def gideon(m, W, I, B):
    """Black iron, plain and square: a spade end, round rivets, and a lantern a watchman could mend."""
    from lite import craft, ironwork
    spade = [(-.01, -.018), (.03, -.040), (.07, -.036), (.13, 0), (.07, .036), (.03, .040), (-.01, .018)]
    ironwork.hinge(m, (-.40, 0, .84), (.30, 0, .84), OUT, .075, .040, I, spade, rivets=(I, 'worn', .0085, .15))
    ironwork.strap(m, (-.40, 0, .20), (.50, 0, .20), OUT, .06, .06, I, rivets=(I, 'worn', .0085, .18))
    craft.pin(m, (-.18, .0, .56), (-.18, -.012, .56), .022, B, 'worn', 12, (False, True), 1.5)
    ironwork.ring(m, (-.18, -.02, .565), OUT, .055, .0075, B)
    x, y = .30, -.16                                        # the lantern hangs clear of the door
    craft.member(m, (x, .02, .74), (x, y - .03, .74), .018, .026, I, 'bar', arris=.003)
    craft.chain(m, [(x, y, .735), (x, y, .56)], I, 'bar', .045, .0055)
    craft.turned(m, (x, y, .50), Z, [(0, .105), (.006, .108), (.012, .100), (.034, .052), (.044, .040), (.052, .020), (.066, .012)], B, 'plate', 4, cap=False)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        craft.member(m, (x + sx * .062, y + sy * .062, .24), (x + sx * .062, y + sy * .062, .505), .012, .012, I, 'bar', arris=.002)
    for z in (.245, .495):
        craft.hoop(m, (x, y, z), Z, .112, .112, .018, I, 'bar', up=(1, 0, 0), gauge=.007)
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        p = lambda u, z: (x + c * .056 - s * u, y + s * .056 + c * u, z)
        m.quad('glass', p(-.058, .25), p(.058, .25), p(.058, .49), p(-.058, .49), [(0, .02), (.24, .02), (.24, .5), (0, .5)])
    craft.turned(m, (x, y, .205), Z, [(0, .010), (.012, .022), (.022, .060), (.032, .088), (.040, .090)], B, 'plate', 4)


def thorn(m, W, B, I):
    """Rubbed bronze that runs out into a leaf, blued studs, and a lamp like a seed pod."""
    from lite import craft, ironwork
    leaf = [(-.01, -.016), (.03, -.052), (.075, -.066), (.12, -.050), (.165, -.018), (.185, 0), (.165, .018), (.12, .050), (.075, .066), (.03, .052), (-.01, .016)]
    ironwork.hinge(m, (-.40, 0, .84), (.24, 0, .84), OUT, .090, .034, B, leaf, thick=.008, rivets=(I, 'worn', .008, .11))
    ironwork.strap(m, (.24, 0, .20), (-.12, 0, .20), OUT, .034, .034, B, leaf, thick=.008, rivets=(I, 'worn', .007, .10))
    ironwork.strap(m, (.24, 0, .20), (.50, 0, .20), OUT, .034, .034, B, thick=.008, rivets=(I, 'worn', .007, .10))
    craft.turned(m, (-.18, 0, .60), OUT, [(0, .046), (.004, .048), (.010, .040), (.016, .022), (.028, .016)], B, 'plate', 16)
    ironwork.ring(m, (-.18, -.02, .60), OUT, .062, .008, B)
    x, y = .30, -.17
    craft.bent(m, [(x, .01, .66), (x, -.05, .70), (x, -.12, .73), (x, y - .01, .72)], .016, .024, B, 'bar', arris=.003, taper=.8)
    craft.chain(m, [(x, y, .715), (x, y, .57)], I, 'bar', .038, .0048)
    craft.turned(m, (x, y, .49), Z, [(0, .078), (.006, .080), (.012, .066), (.030, .040), (.046, .030), (.056, .012), (.078, .009)], B, 'plate', 14, cap=False)
    pod = lambda t: .050 + .036 * math.sin(math.pi * min(1, t * 1.05)) ** .9
    T = np.linspace(0, 1, 7)
    craft_rows = [[(x + (pod(t) - .006) * math.cos(a), y + (pod(t) - .006) * math.sin(a), .25 + .245 * t) for a in np.linspace(0, math.tau, 17)] for t in T]
    m.grid('glass', craft_rows, [[(a, .5 * t) for a in np.linspace(0, .5, 17)] for t in T], 1., True)
    for i in range(8):
        a = (i + .5) * math.tau / 8
        craft.bent(m, [(x + pod(t) * math.cos(a), y + pod(t) * math.sin(a), .245 + .252 * t) for t in np.linspace(0, 1, 6)], .009, .008, B, 'bar', up=(math.cos(a), math.sin(a), 0), arris=.0015)
    craft.turned(m, (x, y, .185), Z, [(0, .003), (.012, .012), (.024, .009), (.036, .026), (.052, .054), (.064, .060), (.070, .057)], B, 'plate', 14, cap=False)


def tsonac(m, W, I, C):
    """Broad iron left to rust with a stepped end, square pegs, and a fire bowl of green copper on three chains."""
    from lite import craft, hoist, ironwork
    ironwork.hinge(m, (-.40, 0, .84), (.22, 0, .84), OUT, .105, .105, I, None, knuckle=.022, thick=.010, rivets=(C, 'worn', .012, .16))
    for w, a, b in ((.075, .22, .275), (.045, .275, .33)):  # the step
        ironwork.strap(m, (a, 0, .84), (b, 0, .84), OUT, w, w, I, thick=.010)
        hoist.plate(m, (b - .002, -.005, .84), OUT, [(-.003, -w / 2), (.003, -w / 2), (.003, w / 2), (-.003, w / 2)], .010, I, 'worn')
    hoist.plate(m, (.218, -.005, .84), OUT, [(-.003, -.0525), (.003, -.0525), (.003, .0525), (-.003, .0525)], .010, I, 'worn')
    ironwork.strap(m, (-.40, 0, .18), (.50, 0, .18), OUT, .085, .085, I, thick=.010, rivets=(C, 'worn', .012, .20))
    craft.turned(m, (-.18, 0, .58), OUT, [(0, .044), (.010, .044), (.010, .030), (.022, .030)], C, 'plate', 4)
    ironwork.ring(m, (-.18, -.026, .585), OUT, .066, .011, I)
    x, y = .27, -.20
    craft.member(m, (x, .02, .76), (x, y - .04, .76), .034, .034, I, 'bar', arris=.004)
    for i in range(3):
        a = i * math.tau / 3 + .5
        craft.chain(m, [(x, y, .735), (x + .128 * math.cos(a), y + .128 * math.sin(a), .37)], I, 'bar', .050, .0065)
        craft.pin(m, (x + .11 * math.cos(a), y + .11 * math.sin(a), .345), (x + .142 * math.cos(a), y + .142 * math.sin(a), .345), .010, I, 'worn', 6, (False, True))
    craft.turned(m, (x, y, .22), Z, [(0, .040), (.012, .044), (.012, .034), (.030, .034), (.030, .074), (.060, .082), (.060, .108), (.100, .122), (.100, .142), (.128, .142)], C, 'plate', 16, cap=False)
    craft.turned(m, (x, y, .30), Z, [(0, .004), (.030, .070), (.048, .126), (.048, .141)][::-1], C, 'plate', 16, .5, cap=False)


def make(out):
    from lite.craft import Stock
    from lite.mesh import Mesh
    from sheets import field, glass, metal, wood
    for city, s in looks().items():
        d = Path(out) / city
        d.mkdir(parents=True, exist_ok=True)
        for k, f in (('metal', lambda: metal.pair(*s['metal'])), ('wood', lambda: wood.timber(s['wood'])), ('glass', lambda: glass.window(s['glass'], 512))):
            if s[k] and not (d / (k + '.png')).exists():
                field.save(d, k, *f()[:4])
                (d / (k + '_d.png')).rename(d / (k + '.png'))
        W = Stock('wood', wood.rows())
        a, b = [Stock('metal', metal.rows(i), metal.METRES, 'iron', whole=metal.EDGED) for i in (0, 1)]
        m = Mesh()
        door(m, W, dict(gideon=3, thorn=11, tsonac=23)[city])
        n = m.count
        globals()[city](m, W, a, b)
        print(city, m.count - n, 'triangles of metalwork', flush=True)
        np.savez(d / 'mesh.npz', **{f'{k}|{i}': v[i] for k, v in m.merged().items() for i in range(4)})


SKINS = dict(wood=(1, (.3, .2, .1), 24, .3), metal=(1, (.1, .1, .1), 160, 1., ('Bronze_e', 1.5)), glass=(1, (.4, .4, .3), 160, 1., None))


def look(out):
    from lite.show import Stage
    for city in [c for c in ('gideon', 'thorn', 'tsonac') if (Path(out) / c / 'mesh.npz').exists()]:
        g = Stage(SKINS, maps=Path(out) / city, sun=(30, 128), sky=.55)
        z = np.load(Path(out) / city / 'mesh.npz')
        g.piece(city, {k: [z[f'{k}|{i}'] for i in range(4)] for k in dict.fromkeys(a.split('|')[0] for a in z)})
        g.place(city)
        g.shoot(str(Path(out) / f'{city}.jpg'), (.16, -1.72, .62), (.0, 0, .55), lens=52, size=(660, 660))
        g.shoot(str(Path(out) / f'{city}-near.jpg'), (.42, -.62, .74), (-.12, 0, .80), lens=42, size=(660, 460))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    dict(make=make, look=look)[a[0]](a[1])
