"""Shelves that stand in runs, and the narrow one on a wall."""
import numpy as np
from lite import craft
from register import shape

ANY = 'any home, shop or workshop'


@shape('narrow wall shelf', 'WallShelf', 'hung', (.70, .24, .27), tried='the held wall shelf is 1.40 wide and the Saxhleel one 0.96: neither goes between a bed and a door', rooms=ANY, hang=1.30)
def _(k):
    z = .25; k.deck(-.35, .35, -.23, 0, z, .024, ('household', 'kitchen', 'papers', 'offerings'), 'cups, a bowl, books laid flat')
    for x in (-.22, .22): k.bracket(x, z-(.024 if not k.arg else .015), .20, .20, .026)
    if k.arg:
        for i, x in enumerate((-.10, 0., .11)): k.rope([(x, -.225, z-.018), (x+.003, -.229, z-.06-.02*(i % 2)), (x, -.226, z-.085-.025*(i % 2))], .0025, .9, 3, False); k.pot((x, -.226, z-.115-.025*(i % 2)), [(.002, 0), (.013, .010), (.012, .024), (.004, .032)], 1., 6, row='shell' if i % 2 else 'bone', inside=False)
    elif k.imp: k.board(-.35, .35, -.018, 0, z, z+.02, None)
    elif k.dun:
        for x in (-.33, .33): k.pin((x, -.238, z-.012), (0, -1, 0), .008)
    else: k.tie((-.22, -.20, z-.012), (0, 1, 0), .032, .032, 3, .005)


def run(k, W, H, D, Z, left=True, right=True, shared=False, back='mat', goods=('papers',), fits='', crest=True, w=.045, lip=0.):
    """A run of shelves. left, right: which sides it closes itself. shared: its left posts stand on the joint with its neighbour."""
    if k.poo and left and right and not shared: W -= .014                        # its shelf ends run a little past the posts
    x0, x1 = -W/2, W/2; X = ([x0+(0 if shared else w/2)] if left else [])+([x1-w/2] if right else [])
    a, b = (x0 if shared or not left else x0+w*.9), (x1-w*.9 if right else x1); yb, yf = -w/2-.004, -D+w/2+.012
    for i, z in enumerate(Z):
        k.deck(a, b, -D+.012, -.016, z, .024, goods, fits, ends=(not shared and False, False), bear=i % 2 == 0)
        if lip and i < len(Z)-1 or lip and i == len(Z)-1:
            y = -D+.020
            if k.arg: k.round([(a, y, z+lip), (b, y, z+lip)], .0075, 'beam0', 5, caps=(False, False)); [k.round([(a+(b-a)*t, y, z-.01), (a+(b-a)*t, y, z+lip)], .006, 'beam1', 5, caps=(False, False)) for t in np.linspace(0, 1, 2+round(W/.4))[1:-1]]
            else: k.board(a, b, y-.007, y+.005, z-.004, z+lip, 'paint' if k.dun else None, ends=(False, False))
    for x in X:
        for y, f in ((yb, None), (yf, (0, -1) if x not in (x0,) else (0, -1))): k.upright(x, y, 0, H, w, f)
        side(k, x, yb, yf, Z[0], H, w)
        for z in Z:
            k.joint((x, yf, z-.012), (0, -1, 0), (0, 0, 1), w)
    if back:                                            # what closes it at the wall: seen between the goods
        k.slab(a, b, -.016, -.006, Z[0]-.02, H-.03, {'arg': 'mat', 'imp': 'board0', 'dun': 'board1', 'poo': 'board1'}[k.make], 'bark', .82, 'nbewt', along='z' if not k.arg else 'x') if not k.poo else planks(k, a, b, Z[0], H)
    top = H-.012
    if k.arg: k.round([(x0-.0*W, yf, top), (0, yf, top+.004), (x1, yf, top)], .017, 'beam0', 6, 1., (left, right)); k.round([(x0, yb, top), (x1, yb, top)], .015, 'beam1', 5, 1., (left, right))
    elif k.imp:
        k.board(x0, x1, -D, -.004, H-.004, H+.018, 'paint'); apron(k, a, b, -D+.014, -D+.030, H-.004, .075, max(1, round(W/.6)))
        k.board(a, b, -D+.018, -D+.034, .0, Z[0]-.026, 'paint', ends=(False, False)) if Z[0] > .05 else None
    elif k.dun:
        k.board(x0, x1, -D, -.004, H-.004, H+.020, 'paint'); apron(k, a, b, -D+.014, -D+.028, H-.004, .085, max(1, round(W/.6)))
        for i in range(n := max(1, round(W/.6))): k.pin((a+(b-a)*(i+.5)/n, -D+.014, H-.028), (0, -1, 0), .010, sides=6)
    else: k.board(x0+.01, x1-.02, yf-.012, yf+.012, H-.09, H-.015); k.board(x0, x1, yb-.01, yb+.012, H-.11, H-.03)
    if k.arg and crest:
        for i, x in enumerate(np.linspace(a+.1, b-.1, max(2, round(W/.22)))): shells(k, x, yf-.018, top-.012, 2+i % 2)
    if k.dun:
        for x in X: k.pin((x, -D-.001, H+.008), (0, -1, 0), .009)


def apron(k, a, b, y0, y1, z, h, n=1):
    """A board under a top, sawn to a line: the Imperial's shallow arches, the Dunmer's points."""
    for i in range(n):
        p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; w = q-p
        low = [(0, h), (.05, h), (.10, h*.62), (.25, h*.36), (.5, h*.28), (.75, h*.36), (.90, h*.62), (.95, h), (1, h)] if k.imp else [(0, h), (.04, h), (.06, h*.72), (.22, h*.66), (.40, h*.40), (.5, h*.72), (.60, h*.40), (.78, h*.66), (.94, h*.72), (.96, h), (1, h)]
        k.face([(p+t*w, z-d) for t, d in low]+[(q, z), (p, z)], y0, y1, 'paint' if k.imp and 0 else None)


def shells(k, x, y, z, n=3, step=.042):
    """A string of shell and bone beads."""
    k.rope([(x, y, z), (x+.003, y-.003, z-step*n*.5), (x+.001, y-.002, z-step*n-.012)], .0036, (.62, .46, .32), 4, False)
    for i in range(n):
        q = (x+.002, y-.004, z-step*(i+1)-.012)
        if i % 2: k.turned(q, (0, 0, 1), [(0, .004), (.006, .011), (.020, .011), (.026, .004)], 'bone', 5, (1., .90, .72), cap=(False, False), grain=False)
        else: k.turned(q, (.25*(-1)**(i//2), -.1, 1), [(-.004, .002), (.010, .014), (.021, .0165), (.031, .004)], 'shell', 6, ((1., .90, .82), (.92, .80, .74))[i//2 % 2], cap=(False, False), squash=.72, grain=False)


def planks(k, a, b, z0, z1):
    """Crate boards across the back, none the same, and a gap where one is gone."""
    n = max(4, round((z1-z0)/.17)); q = np.linspace(z0, z1-.04, n+1); miss = n//2
    for i in range(n):
        if i != miss: k.sheet((a, -.014, q[i]+.004), (b, -.014, q[i]+.004), (b, -.012, q[i+1]-.004), (a, -.012, q[i+1]-.004), 'paint' if i % 4 == 1 else f'board{i%2}', .85)


def side(k, x, yb, yf, z0, z1, w):
    """The cheek of a run between its two posts."""
    t = .010; f = dict(arg='cane', imp='board0', dun='paint', poo='board1')[k.make]
    if k.poo:
        n = max(3, round((z1-z0)/.42)); q = np.linspace(z0+.06, z1-.10, n)
        for z in q: k.board(x-.010, x+.010, yf, yb, z-.045, z+.045, ends=(False, False))
        k.round([(x+.018, yf+.005, z0+.1), (x+.018, yb, z1-.2)], .011, 'beam1', 5) if n > 3 else None; return
    k.slab(x-t/2, x+t/2, yf+w*.3, yb-w*.3, z0-.03, z1-.03, f, 'bark', .95, 'tbns', along='z')
    for z in (z0-.03, z1-.03): k.rail((x, yf, z), (x, yb, z), .026, ends=(False, False))


SHOP = [.14, .60, 1.04, 1.44]
for n_, W_, a_ in (('narrow', .60, {}), ('wide', 1.20, {}), ('repeating middle of', .60, dict(right=False, shared=True))):
    def g_(k, W_=W_, a_=a_):
        run(k, W_, 1.84, .38, SHOP, goods=('for sale', 'stores', 'household'), fits='jars to 0.38 high, folded cloth, coils of rope, a basket 0.30 across', lip=.030, **a_)
        if k.arg or k.poo: k.rope([(-W_/2+.05, -.352, 1.80), (0, -.356, 1.76), (W_/2-.05, -.352, 1.80)], .0045)
    shape(f'{n_} shop shelves', f'Shop{n_.split()[0].title()}', 'shelf', (W_+(.03 if a_ else 0), .40, 1.88), tried='held shelves are driftwood 1.8 wide or Nordic; none can stand in a run behind a counter', rooms='any shop, a storekeeper, an inn\'s cellar')(g_)


@shape('end of shop shelves', 'ShopEnd', 'shelf', (.10, .40, 1.88), tried='a run of shelves needs its last posts', rooms='closes a run of shop shelves at its right', stand=False)
def _(k): end(k, 1.84, SHOP, .38)


BOOKS = 'books stand to 0.32 high and 0.24 deep, or lie flat'
TALL, LOW = [.10, .47, .84, 1.21, 1.58], [.10, .47]
WHY = 'the held bookcases are 1.94 wide and Nordic; the Dunmer bookcase of Thorn is 1.07 wide and 0.48 deep, too much for a scholar\'s wall'
for n_, W_, key_, a_ in (('narrow', .60, 'Narrow', {}), ('wide', 1.20, 'Wide', {}), ('repeating middle of', .60, 'Middle', dict(right=False, shared=True))):
    for t_, H_, Z_, T_ in (('tall', 1.98, TALL, 'Tall'), ('low', .86, LOW, 'Low')):
        def f_(k, W_=W_, H_=H_, Z_=Z_, a_=a_):
            run(k, W_, H_, .29, Z_, goods=('papers', 'household'), fits=BOOKS, **a_)
            if H_ < 1: k.top(-W_/2+.03, W_/2-.03, -.27, -.02, H_+(.018 if k.imp else .02 if k.dun else 0), ('papers', 'household'), 'an open book, a lamp, a bowl') if k.imp or k.dun else k.deck(-W_/2+.03, W_/2-(.03 if not a_ else 0), -.268, -.02, H_+.018, .022, ('papers', 'household'), 'an open book, a lamp, a bowl', ends=(False, False))
        shape(f'{n_} {t_} book shelves', f'Book{T_}{key_}', 'shelf', (W_+(.03 if a_ else 0), .30, H_+.03), tried=WHY, rooms='a bookshop, a scholar, a temple\'s store, a home with books')(f_)


@shape('end of book shelves', 'BookTallEnd', 'shelf', (.10, .30, 2.02), tried=WHY, rooms='closes a run made of repeating middles, at its right', stand=False)
def _(k): end(k, 1.98, TALL)


@shape('end of low book shelves', 'BookLowEnd', 'shelf', (.10, .30, .90), tried=WHY, rooms='closes a low run made of repeating middles, at its right', stand=False)
def _(k): end(k, .86, LOW)


def end(k, H, Z, D=.29, w=.045):
    """The last posts of a run and their cheek; its middle line stands on the joint."""
    yb, yf = -w/2-.004, -D+w/2+.012
    for y, f in ((yb, None), (yf, (0, -1))): k.upright(0, y, 0, H, w, f)
    side(k, 0, yb, yf, Z[0], H, w)
    for z in Z: k.joint((0, yf, z-.012), (0, -1, 0), (0, 0, 1), w)
    if k.arg:
        k.round([(0, yf, H-.012), (.035, yf, H-.010)], .017, 'beam0', 6); shells(k, .034, yf-.012, H-.02, 3)
    elif k.imp or k.dun: k.board(0, .034, -D, -.004, H-.004, H+(.018 if k.imp else .020), None if k.imp else 'paint')
    else: k.board(-.01, .035, yf-.012, yf+.012, H-.09, H-.015)
