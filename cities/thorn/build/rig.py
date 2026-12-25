"""Working timber of the harbour and market: Thorn's crane, its wells, stall posts. Parts from lite/craft.py and hoist.py.

The crane is Thorn's own: two bent bows meet at a point, so the jib is the city's pointed arch laid on its side. A caged
stone behind balances it, brass collars bind it, and a hand winch on the mast turns with it.
"""
import math
import numpy as np
import skins
from lite import craft, hoist
from lite.craft import Stock
from lite.mesh import Mesh
import skins
from sheets import metal, wood

W = Stock('timber', wood.rows()); I = Stock('metal', {k+str(i): v for i in (0, 1) for k, v in metal.rows(i).items()}, metal.METRES, 'iron', whole=[k+str(i) for i in (0, 1) for k in metal.EDGED]); F = Stock('wares', dict(rope=tuple(1-v for v in skins.WARES['rope'][::-1])), 4., 'fibre'); BRASS, IRON, HOOP, BAND = (I, 'plate0'), (I, 'plate1'), (I, 'strap0'), (I, 'strap1')          # brass and iron: open face, and the row with worn edges for bands
Z = np.array([0, 0, 1.])


def post(m, x, y, h, w): craft.member(m, (x, y, 0), (x, y, h), w, w, W, 'beam0' if x > 0 else 'beam1', arris=w*.09, ends=(False, True))
def rail(m, a, b, w, h, end='end'): craft.member(m, a, b, w, h, W, 'edge', arris=0 if w < .1 else .008)
def slab(m, c, L, d, t):
    for i in range(3): y = c[1]+(i-1)*d/3; craft.member(m, (c[0]-L/2+.03*(i % 2), y, c[2]), (c[0]+L/2-.02*(i % 2), y, c[2]), d/3-.012, t, W, f'board{i}', arris=.006)


def crane():
    m = Mesh(); m.box('ashlar', (0, 0, 0), (2.1, 2.1, .16), 0, .97, .8, 'b'); m.box('ashlar', (0, 0, .16), (1.8, 1.8, .8), 0, .88, .95, 'b'); m.box('trim', (0, 0, .96), (1.72, 1.72, .24), 0, 1., 1., 'b', [(0, .25), (.43, .25), (.43, .31), (0, .31)])
    craft.turned(m, (0, 0, 1.2), Z, [(0, .56), (.05, .58), (.10, .52), (.13, .40), (.26, .34), (.30, .31)], *BRASS, 10); top = np.array([0, 0, 6.15]); craft.member(m, (0, 0, 1.25), (0, 0, 5.85), .42, .42, W, 'beam0', up=(1, 0, 0), arris=.04)
    for z, t in ((1.62, .16), (2.9, .10), (4.1, .10), (5.62, .20)): craft.hoop(m, (0, 0, z), Z, .42, .42, t, *HOOP, up=(1, 0, 0), gauge=.018)
    # Two bows, thick at the mast and drawn out to the point where they meet.
    q = np.linspace(0, 1, 9)[:, None]; tip = np.array([4.5, 0, 5.45]); bez = lambda a, b, c: a*(1-q)**2+2*b*q*(1-q)+c*q**2; ends = []
    for a, b, c, row, h in (((.14, 0, 5.05), (2.5, 0, 6.0), (4.42, 0, 5.56), 'beam1', .26), ((.14, 0, 1.95), (3.5, 0, 2.25), (4.40, 0, 5.36), 'beam0', .34)):
        P, T = craft.bent(m, bez(*map(np.array, (a, b, c))), .24, h, W, row, taper=.6, arris=.022); ends.append(P)
        for i in (1, 4, 7): k = 1-.4*i/(len(P)-1); craft.hoop(m, P[i], T[i], .24*k, h*k, .10, *HOOP, gauge=.013)
        craft.pin(m, P[1]-[0, .14, 0], P[1]+[0, .14, 0], .024, *IRON, sides=5)
    for i, j in ((3, 2), (5, 4), (6, 6)): craft.member(m, ends[1][j], ends[0][i], .11, .13, W, 'edge', arris=.012)
    for y in (-.13, .13): hoist.plate(m, tip+[.02, y, .0], (0, 1, 0), [(-.34, -.10), (-.18, -.30), (.05, -.27), (.19, -.10), (.19, .10), (.05, .24), (-.18, .24), (-.34, .16)], .025, *BRASS); hoist.plate(m, top+[0, y, -.06], (0, 1, 0), [(-.2, -.42), (.2, -.42), (.26, -.1), (.24, .14), (.12, .3), (-.12, .3), (-.24, .14), (-.26, -.1)], .03, *BRASS)
    hoist.sheave(m, tip+[.04, 0, 0], (0, 1, 0), .19, .1, *IRON, sides=7); craft.pin(m, tip+[.04, -.15, 0], tip+[.04, .15, 0], .035, *IRON, sides=5); hoist.sheave(m, top, (0, 1, 0), .22, .1, *IRON, sides=7); craft.pin(m, top-[0, .16, 0], top+[0, .16, 0], .035, *IRON, sides=5)
    for g in (-1, 1): hoist.plate(m, top+[0, g*.13, .26], (0, 1, 0), [(0, 0), (.30, .16), (.62, .46), (.40, .42), (.16, .34), (0, .2)], .03, *BRASS); hoist.plate(m, top+[0, g*.13, .26], (0, 1, 0), [(0, 0), (0, .2), (-.16, .34), (-.40, .42), (-.62, .46), (-.30, .16)], .03, *BRASS)
    # The tail: a beam through the mast, a caged stone, a chain up to the mast head.
    craft.member(m, (.5, 0, 4.55), (-2.0, 0, 4.55), .22, .26, W, 'beam1', arris=.02); c = np.array([-1.62, 0, 3.75]); m.box('ashlar', c-[0, 0, .42], (.78, .86, .84), 0, 1., .9)
    for x in (-.24, .24):
        craft.hoop(m, c+[x, 0, 0], (1, 0, 0), .88, .86, .08, *BAND, gauge=.02); [craft.member(m, c+[x, y, .4], c+[x, y*.45, .92], .05, .03, *IRON, arris=0) for y in (-.3, .3)]; craft.hoop(m, (c[0]+x, 0, 4.55), (1, 0, 0), .22, .26, .08, *BAND, gauge=.016)
    craft.chain(m, craft.sag((-1.85, 0, 4.7), (-.16, 0, 5.75), .02, 5), *IRON, .46, .030)
    # Hand winch behind the mast, at a standing man's chest.
    d = np.array([-.60, 0, 2.35])
    for y in (-.34, .34): hoist.plate(m, (-.42, y, 2.35), (0, 1, 0), [(-.34, .12), (-.12, .26), (.22, .34), (.22, -.40), (-.12, -.26), (-.34, -.12)], .035, *BRASS)
    e, r = hoist.drum(m, d-[0, .31, 0], d+[0, .31, 0], .12, W, 'beam1', (F, 'rope'), 5, .032, .20, 8, .5); craft.pin(m, d-[0, .38, 0], d+[0, .38, 0], .045, *IRON, sides=5)
    for g in (-1, 1):          # a pair of cranks, set opposite
        a = d+[0, g*.40, 0]; b = a+[0, g*.03, -g*.34]; craft.member(m, a, b, .05, .035, *IRON, up=(0, 1, 0), arris=0); craft.turned(m, b, (0, g, 0), [(0, .02), (.03, .03), (.22, .028), (.25, .02)], W, 'edge', 6)
    t2 = tip+[.04, 0, 0]; low = np.array([t2[0]+.17, 0, 3.3]); f = hoist.block(m, low, .14, .08, BRASS, IRON, IRON)
    way = np.array(hoist.reeve([(e, r, 1), (top, .20, 1), (t2, .172, 1), (low, .13, 1), tuple(t2+[-.10, 0, -.28])], (0, 1, 0), .8)); k = int(np.argmax(way[:, 2] > 5.8)); way[:k+1, 1] = np.linspace(e[1], 0, k+1); craft.rope(m, way, .021, F, sides=4)
    b = f-[0, 0, .95]; m.lathe('weave', b, [(.28, 0), (.44, .12), (.46, .42), (.50, .45)], 9); m.lathe('weave', b+[0, 0, .40], [(.45, 0), (.02, .08)], 9, .5); [craft.rope(m, [f, b+[.46*math.cos(a), .46*math.sin(a), .44]], .014, F, sides=3) for a in np.arange(4)*math.pi/2+.4]
    m.solid((0, 0, .6), (1.9, 1.9, 1.2)); m.solid((0, 0, 3.6), (.5, .5, 4.8)); m.solid((-.5, 0, 2.3), (.7, .8, .8)); return m


def well():
    """A stone ring under a small winding beam, the bucket hung over it."""
    m = Mesh(); m.lathe('ashlar', (0, 0, 0), [(1.08, 0), (1.04, .12), (.98, .72)], 12, np.array([.7, .9, 1.])); m.lathe('ashlar', (0, 0, .72), [(1.06, 0), (1.06, .13), (.72, .13), (.72, -.6)], 12, np.array([.9, 1., .95, .3]), smooth=False); m.lathe('water', (0, 0, .35), [(.74, 0), (.01, 0)], 12)
    for g in (-1, 1): craft.member(m, (g*.92, 0, .80), (g*.92, 0, 2.62), .17, .17, W, 'beam0', arris=.016); craft.hoop(m, (g*.92, 0, 1.02), Z, .17, .17, .08, *HOOP, up=(1, 0, 0)); craft.pin(m, (g*.92, -.10, 1.75), (g*.92, .10, 1.75), .022, *BRASS)
    craft.member(m, (-1.28, 0, 2.70), (1.28, 0, 2.70), .19, .17, W, 'beam1', arris=.016); e, r = hoist.drum(m, (-.80, 0, 1.75), (.80, 0, 1.75), .10, W, 'beam1', (F, 'rope'), 6, .018, None, 10, .5); craft.member(m, (1.0, 0, 1.75), (1.12, 0, 1.75), .05, .05, *IRON, arris=0); craft.member(m, (1.12, 0, 1.75), (1.12, .02, 1.42), .05, .035, *IRON, up=(1, 0, 0), arris=0); craft.turned(m, (1.12, .02, 1.42), (1, 0, 0), [(0, .02), (.03, .03), (.2, .028), (.22, .018)], W, 'edge', 6)
    craft.rope(m, [np.array(e)+[0, -r, 0], np.array(e)+[0, -r, -.42]], .018, F, sides=5); b = np.array(e)+[0, -r, -.78]; craft.turned(m, b, Z, [(0, .13), (.02, .15), (.28, .18), (.28, .15), (.05, .13)], W, 'board0', 9); [craft.turned(m, b+[0, 0, z], Z, [(0, q), (.03, q+.004)], *IRON, 9, cap=False) for z, q in ((.05, .162), (.20, .178))]; [craft.member(m, b+[g*.16, 0, .26], b+[0, 0, .40], .018, .012, *IRON, arris=0) for g in (-1, 1)]
    m.solid((0, 0, .43), (1.9, 1.9, .86)); [m.solid((g*.92, 0, 1.8), (.2, .2, 1.8)) for g in (-1, 1)]; return m
