"""Stand-ins for the game's own held things: books, bowls, bottles, a table. For a picture only, never exported and never in a piece."""
import math
import numpy as np
from make import K, chance, Z
from lite import shade

GLASS = [(.34, .44, .30), (.42, .30, .18), (.30, .36, .42), (.55, .48, .34)]
COVER = [(.52, .20, .14), (.24, .34, .28), (.62, .44, .20), (.28, .26, .40), (.42, .30, .20), (.70, .60, .42)]
CLAY = [(1., .86, .74), (.86, .66, .52), (.96, .94, .88), (.62, .50, .44)]


def book(k, i):
    h, d, t = .20+.05*chance(i), .15, .030+.022*chance(i, 2); c = np.array(COVER[i % 6]); y = -d
    k.slab(-t/2+.003, t/2-.003, y+.004, -.004, .004, h-.004, 'cloth', 'cloth', (.92, .86, .72), 'nesw')
    for s in (-1, 1): a, b = sorted((s*t/2, s*(t/2-.003))); k.board(a, b, y, 0, 0, h, 'cloth', c, .0)
    k.board(-t/2, t/2, y-.004, y+.002, 0, h, 'cloth', c, .0)
    for z in (.2, .8): k.board(-t/2-.001, t/2+.001, y-.007, y, h*z-.004, h*z+.004, 'cloth', c*.6+.2, .0)


def lying(k, i):
    c = np.array(COVER[i % 6]); z = 0
    for j in range(2+i % 2):
        t = .036+.012*chance(i, j); w, d = .24-.02*j, .17-.012*j; k.slab(-w/2, w/2, -d/2, d/2, z, z+t, 'cloth', 'cloth', (.92, .86, .72)); c = np.array(COVER[(i+j) % 6])
        for q in (z, z+t-.004): k.board(-w/2-.004, w/2+.004, -d/2-.006, d/2, q, q+.004, 'cloth', c, .0)
        k.board(-w/2-.004, w/2+.004, -d/2-.008, -d/2-.003, z, z+t, 'cloth', c, .0); z += t


def bowl(k, i): r = .065+.03*chance(i); k.turned((0, 0, 0), Z, [(0, r*.45), (.008, r*.5), (r*.45, r*.92), (r*.62, r), (r*.58, r*.93, .85), (r*.2, r*.5, .6), (r*.14, .003, .5)], 'clay' if i % 3 else 'beam1', 12, CLAY[i % 4], (True, False), grain=False if i % 3 else None)
def jug(k, i): k.pot((0, 0, 0), [(.045, 0), (.070, .05), (.074, .10), (.045, .16), (.040, .19), (.050, .205)], CLAY[i % 4], 10); k.round([(.044, 0, .185), (.088, 0, .165), (.092, 0, .11), (.066, 0, .07)], .008, 'clay', 6, CLAY[i % 4], (False, False))
def jar(k, i): q = .85+.35*chance(i); k.pot((0, 0, 0), [(a*q, b*q) for a, b in ((.050, 0), (.078, .04), (.086, .10), (.066, .17), (.050, .19), (.060, .21))], CLAY[(i+1) % 4], 10, band=(.09*q, .125*q, CLAY[(i+3) % 4])); k.turned((0, 0, .20*q), Z, [(0, .052*q), (.016, .056*q), (.030, .03*q), (.040, .010)], 'cloth' if i % 2 else 'beam0', 10, k.dye[i % 5] if i % 2 else 1., (False, True), grain=False if i % 2 else None)
def bottle(k, i): q = .9+.3*chance(i); k.turned((0, 0, 0), Z, [(0, .030), (.004, .036), (.12*q, .036), (.155*q, .015), (.205*q, .013), (.210*q, .017), (.222*q, .016)], 'shell', 10, GLASS[i % 4], (False, True), grain=False); k.turned((0, 0, .218*q), Z, [(0, .011), (.022, .012)], 'bark', 6, (.8, .62, .42), grain=False)
def basket(k, i): k.basket((0, 0, 0), .075, .10, .10, 1., 12, .85, 'cane'); [k.turned((math.cos(a)*r, math.sin(a)*r*.8, .085), Z, [(0, .004), (.012, .030), (.036, .032), (.054, .010)], 'clay', 7, c, (False, True), grain=False) for a, r, c in ((0, .045, (.9, .5, .3)), (2.1, .045, (.86, .62, .28)), (4.2, .045, (.7, .72, .34)), (1., .0, (.92, .46, .3)))]
def loaf(k, i): k.round([(-.10, 0, .028), (-.075, 0, .040), (0, 0, .046), (.075, 0, .040), (.10, 0, .028)], [.012, .046, .056, .046, .012], 'cloth', 9, (.74, .48, .26), squash=.72)
def box(k, i): k.board(-.09, .09, -.06, .06, 0, .085, 'board0'); k.board(-.094, .094, -.064, .064, .085, .098, 'board1'); k.board(-.012, .012, -.068, -.062, .06, .094, 'strap')
def cloth(k, i): k.folds(-.13, .13, -.10, .10, 0, .10, k.dye[i % 5], 3)
def plate(k, i): k.turned((0, -.016, .10), (0, -1, .16), [(0, .05), (.004, .085), (.012, .098), (.014, .094, .9), (.008, .07, .8), (.006, .003, .8)], 'clay', 14, CLAY[i % 4], (True, False), grain=False)
def cup(k, i): k.pot((0, -.040, -.085), [(.026, 0), (.034, .03), (.036, .078)], CLAY[i % 4], 9); k.round([(0, -.010, -.022), (0, .004, -.018), (0, .006, -.055), (0, -.008, -.065)], .005, 'clay', 5, CLAY[i % 4], (False, False))
def scroll(k, i): k.round([(-.14, 0, .020), (.14, 0, .020)], .019, 'cloth', 8, (.93, .86, .70), cap='cloth'); k.tie((0, 0, .020), (1, 0, 0), .040, .040, 2, .003, col=k.dye[i % 5])
def candle(k, i): k.turned((0, 0, 0), Z, [(0, .05), (.006, .055), (.012, .05), (.013, .02), (.10, .018), (.106, .012)], 'cloth', 9, (.95, .90, .75), (True, True), grain=False)


def table(k, i, W=1.3, D=.72, H=.76):
    k.deck(-W/2, W/2, -D/2, D/2, H, .036, bear=False)
    for x in (-W/2+.07, W/2-.07):
        for y in (-D/2+.07, D/2-.07): k.upright(x, y, 0, H-.03, .065, (0, -1) if y < 0 else (0, 1), head=False)
        k.rail((x, -D/2+.07, H-.08), (x, D/2-.07, H-.08), .034, .06, ends=(False, False)); k.rail((x, -D/2+.07, .16), (x, D/2-.07, .16), .034, ends=(False, False))
    for y in (-D/2+.07, D/2-.07): k.rail((-W/2+.07, y, H-.08), (W/2-.07, y, H-.08), .034, .06, ends=(False, False))
    k.rail((-W/2+.07, 0, .16), (W/2-.07, 0, .16), .034, ends=(False, False))


def counter(k, i):
    W, D, H = 1.9, .56, .98; k.deck(-W/2, W/2, -D/2, D/2, H, .040, bear=False); a = W/2-.05
    for x in (-a, a):
        for y in (-D/2+.05, D/2-.05): k.upright(x, y, 0, H-.03, .07, head=False)
    for x in np.linspace(-a, a, 4)[:-1]: k.panel(x+.0, x+2*a/3, .10, H-.05, -D/2+.03, .014, w=.05)
    k.deck(-a, a, -D/2+.08, D/2-.02, .50, .020, bear=False); k.rail((-a, -D/2+.04, .06), (a, -D/2+.04, .06), .05, .08)


def stool(k, i):
    for j in range(3): a = j*math.tau/3+i; k.round([(math.cos(a)*.17, math.sin(a)*.17, 0), (math.cos(a)*.11, math.sin(a)*.11, .42)], .018, 'beam1', 7)
    k.turned((0, 0, .41), Z, [(0, .15), (.006, .16), (.030, .16), (.036, .15)], 'board0', 12)


def bed(k, i):
    W, L, H = .95, 1.95, .40
    for x in (-W/2+.03, W/2-.03):
        k.upright(x, -.03, 0, .92, .06); k.upright(x, -L+.03, 0, .62, .06, (0, -1)); k.rail((x, -L+.03, H-.10), (x, -.03, H-.10), .04, .10, ends=(False, False))
    for y, h in ((-.03, .86), (-L+.03, .56)): k.panel(-W/2+.05, W/2-.05, H-.12, h, y-.01, .016)
    k.folds(-W/2+.06, W/2-.06, -L+.08, -.07, H-.10, .15, (.90, .84, .70), 1); k.folds(-W/2+.03, W/2-.03, -L+.07, -.62, H+.02, .05, k.dye[0], 1); k.round([(-.30, -.24, H+.10), (0, -.24, H+.115), (.30, -.24, H+.10)], [.085, .10, .085], 'cloth', 10, (.96, .92, .84), squash=.55, cap='cloth')


SMALL = dict(papers=('book',), kitchen=('bowl', 'jug', 'jar', 'bowl', 'loaf'), household=('jug', 'bowl', 'cloth', 'box', 'basket', 'candle'), stores=('jar', 'bottle', 'basket', 'box', 'jar'), tools=('box', 'bowl'), offerings=('bowl', 'basket', 'candle', 'bowl', 'jug'))
SMALL['for sale'] = ('jar', 'bottle', 'cloth', 'basket', 'jug', 'box')
TALL = dict(book=.26, lying=.16, bowl=.07, jug=.22, jar=.28, bottle=.29, basket=.15, loaf=.10, box=.11, cloth=.11, candle=.12, scroll=.04, plate=.20)
WIDE = dict(book=.045, lying=.27, bowl=.19, jug=.18, jar=.21, bottle=.09, basket=.22, loaf=.22, box=.20, cloth=.28, candle=.12, scroll=.30, plate=.20)


def made(word, make, i=0):
    """The stand-in as a mesh, shaded."""
    k = K(make); globals()[word](k, i); shade.place({word: k.m}, [(word, (0, 0, 0), 0., 1., None)], [], low=.46, reach=.30, near=.004) if word in ('table', 'counter', 'bed') else None; return k.m


def fill(tops, seed=0, amount=.8, goods=None, back=True):
    """Where stand-ins go on a piece's flat places: rows (word, which, x, y, z, turn)."""
    out = []
    for n, t in enumerate(tops):
        x0, y0, x1, y1 = t['box']; head = t.get('head') or 1.; kinds = SMALL.get(goods or t['goods'][0], SMALL['household']); x = x0+.03; j = 0; deep = y1-y0
        if 'papers' in t['goods'] and goods is None:
            while x < x1-.06:
                q = chance(j, n, seed)
                if q > amount+.1: x += .10+.10*q
                elif q < .10 and head > .2 and x < x1-.28: out.append(('lying', j+n, x+.13, (y0+y1)/2, t['z'], .1*(q-.05))); x += .28
                elif head > .27: out.append(('book', int(97*chance(j, seed, n))+j, x+.022, y1-.01-.02*chance(j, 3), t['z'], 0.)); x += .054
                else: x += .1
                j += 1
            continue
        if x1-x0 < .12: continue
        rows = [(y0+y1)/2] if deep < .30 else [y1-.10, y0+.10]
        for r, y in enumerate(rows):
            x = x0+.02+.06*r
            while x < x1-.08:
                w = kinds[int(1e3*chance(j, n, seed, r)) % len(kinds)]; j += 1
                if x1-x0 < .3 and w in ('candle', 'basket', 'jug', 'jar', 'bottle'): w = 'bowl'
                if TALL[w] > head-.02 or WIDE[w] > x1-x: x += .05; continue
                if chance(j, seed, n, 5) < amount: out.append((w, int(50*chance(j, n)), x+WIDE[w]/2, y+.02*(chance(j, 8)-.5), t['z'], .5*(chance(j, 9)-.5)))
                x += WIDE[w]+.02+.05*chance(j, 4)
    return out
