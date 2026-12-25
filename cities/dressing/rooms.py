""".venv-bpy/bin/python cities/dressing/rooms.py [slot ...] [--spp 24] [--px 1400] [--out FOLDER]

Seven rooms and two street corners filled with the kit: draft/rooms/<slot>/room.json for each, and one picture. The walls, the floor and
the held things (a table, books, bowls) are stand-ins drawn for the picture; only the kit's own pieces are in `refs`. --json writes no picture."""
import argparse
import json
import math
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import props                                                      # noqa: E402
import shapes as register                                                   # noqa: E402
from make import K, Z                                             # noqa: E402

T = math.pi/2; UP = dict(n=0., w=T, e=-T, s=math.pi)
# word, wall (or f for free), along that wall (or x, y, turn), and: z over the floor, fill 0..1, goods
ROOMS = {
 'shop': dict(make='arg', size=(5.2, 4.2, 2.9), what='a shop that sells everything', people=[dict(who='the shopkeeper', does='sells', at=[.3, .55, 0.])], arrival=[1.9, -1.8, 0., 0.], eye=(1.95, -2.70, 1.62), aim=(-.42, 1.0, 1.18), lens=26, put=[
    ('wide shop shelves', 'n', -1.98), ('wide shop shelves', 'n', -.76), ('narrow shop shelves', 'n', .16), ('spice stand', 'n', .98), ('shelf of folded cloth', 'n', 1.02, dict(z=1.35)), ('tall jar on a foot', 'f', 1.62, 2.06, 0.), ('rack of cloth bolts', 'n', 2.12), ('@mat', 'f', .45, -1.35, .06), ('@mat', 'f', .25, .95, 0.),
    ('@counter', 'f', -.35, -.10, 0., dict(on=[('jar', -.80, .05, 0), ('bowl', -.55, -.05, 0), ('cloth', -.20, .02, .1, 6), ('mortar', .20, .08, 0), ('basket', .50, .0, 0, 5), ('jug', .80, .06, .4)])), ('hanging rail over a counter', 'f', -.35, -.10, 0., dict(z=2.12)), ('open sack stand', 'w', .62), ('rope coils on a rail', 'w', .62, dict(z=1.12)), ('spools of twine on a rail', 'w', -.42, dict(z=1.25)), ('small crate', 'f', -2.36, -.42, .1), ('small lidded basket', 'f', -2.36, -.42, .4, dict(z=.302)),
    ('narrow wall shelf', 'w', -1.35, dict(z=1.3, fill=.9, goods='stores')), ('stack of jars', 'w', -1.38), ('narrow wall candle holder', 'n', 1.62, dict(z=1.62)), ('small wide basket', 'f', 1.05, -.38, 0.), ('net and snare rail', 'e', .75), ('stack of crates', 'e', .75, dict(fill=.0))]),
 'bookshop': dict(make='imp', size=(5.0, 4.2, 3.0), what='a bookshop where maps are drawn', people=[dict(who='the bookseller', does='writes', at=[.35, -.75, 0.])], arrival=[-1.9, -1.8, 0., 0.], eye=(-1.9, -2.70, 1.66), aim=(.38, 1.0, 1.18), lens=26, put=[
    ('wide tall book shelves', 'n', -1.86), ('repeating middle of tall book shelves', 'n', -.96), ('repeating middle of tall book shelves', 'n', -.36), ('end of book shelves', 'n', -.06), ('book ladder', 'n', -.66, dict(y=-.30)), ('scroll rack', 'n', .50), ('@hanging', 'n', .50, dict(z=1.62, n=1)), ('narrow wall candle holder', 'n', 1.19, dict(z=1.50)), ('narrow low book shelves', 'n', 1.50), ('@hanging', 'n', 1.86, dict(z=1.62, n=2)), ('tall jar on a foot', 'n', 2.12), ('wide low book shelves', 'e', 1.02), ('small wall map', 'e', 1.02, dict(z=1.35)),
    ('map case', 'e', -.42, dict(fill=0.)), ('chart board', 'e', -.42, dict(z=.885)), ('narrow wall candle holder', 'e', .28, dict(z=1.62)), ('@mat', 'f', .15, -.10, 0.), ('@table', 'f', .15, .02, 0., dict(on=[('papers', -.38, .02, .1), ('ink', -.12, .20, 0), ('lying', -.42, .24, .2), ('candle', .56, .22, 0), ('scroll', -.10, -.22, 1.3)])), ('reading slope', 'f', .32, .22, 0., dict(z=.765)), ('@stool', 'f', .35, -.68, 0.), ('small wide basket', 'f', -.85, -.35, 0.)]),
 'boatshop': dict(make='poo', size=(5.4, 4.4, 2.9), what='a boat builder\'s and joiner\'s workshop', people=[dict(who='the boat builder', does='works', at=[-1.4, .75, 0.])], arrival=[2.0, -1.9, 0., 0.], eye=(2.1, -2.8, 1.62), aim=(-.40, .95, 1.10), lens=26, window=.62, sill=1.62, put=[
    ('narrow workbench', 'n', -1.55), ('joiner\'s tool board', 'n', -1.55), ('narrow shop shelves', 'n', -.42, dict(goods='pitch')), ('net and snare rail', 'n', .60, dict(z=.72)), ('heap of offcuts', 'f', .60, 1.84, 0.), ('rope coils on a rail', 'n', 1.85), ('stack of small casks', 'n', 1.85), ('boat\'s rib on trestles', 'f', .30, .10, .18), ('sawdust on the floor', 'f', -.95, .52, .3), ('sawdust on the floor', 'f', .35, -.10, 1.3), ('heap of shavings', 'f', -2.25, 1.0, .5), ('@straw', 'f', -.6, -.9, 0.),
    ('chair with no seat', 'w', .10), ('short cloak pegs', 'w', .30, dict(hung=1)), ('unfinished basket', 'f', -2.36, -.62, 0.), ('netmaker\'s tool board', 'w', -.80), ('half-carved block', 'f', -1.15, -.72, .5), ('small firewood stack', 'w', -1.55), ('narrow wall candle holder', 'n', -.96, dict(z=1.95)), ('mending seat', 'f', 1.35, .95, -.5), ('@mat', 'f', 1.30, .80, .1), ('@oars', 'n', 1.10)]),
 'herbalist': dict(make='arg', size=(4.6, 4.0, 2.9), what='a herbalist\'s work room', people=[dict(who='the herbalist', does='works', at=[.0, -.70, 0.])], arrival=[-1.7, -1.7, 0., 0.], eye=(-1.75, -2.70, 1.62), aim=(.36, 1.0, 1.22), lens=26, put=[
    ('wide herb drying frame', 'n', -1.60, dict(y=-.14, fill=1., goods='stores')), ('narrow chest of drawers', 'n', -.52, dict(fill=.9)), ('narrow wall shelf', 'n', -.52, dict(z=1.32, fill=1., goods='stores')), ('spice stand', 'n', .42), ('narrow wall candle holder', 'e', .22, dict(z=1.72)), ('narrow herb drying frame', 'n', 1.36, dict(y=-.14, fill=1.)), ('tall jar on a foot', 'f', 1.82, 1.78, 0.), ('@hanging', 'n', .43, dict(z=1.66, y=-.05)),
    ('narrow low cupboard', 'e', .72, dict(fill=1., goods='stores')), ('low crockery shelf', 'e', -.28, dict(fill=1., goods='stores')), ('narrow wall shelf', 'e', .72, dict(z=1.35, fill=1., goods='stores')), ('short cloak pegs', 'e', -1.20, dict(z=1.62, hung=1)), ('@mat', 'f', .05, -.10, 0.), ('@table', 'f', .0, .05, 0., dict(on=[('cutherbs', -.10, -.10, .1), ('mortar', .28, .06, 0), ('bowl', -.42, -.02, 0), ('jar', -.50, .22, 0), ('bottle', .50, .20, 0), ('bottle', .42, .24, 0, 5), ('bowl', .50, -.16, 0, 4)])), ('wide ceiling rail of hooks', 'f', .0, .05, 0., dict(z=2.55, bunches=1)), ('small lidded basket', 'f', 1.95, -1.02, 0.), ('small wide basket', 'f', -.95, -.38, 0.)]),
 'tavern': dict(make='imp', size=(5.4, 4.3, 2.9), what='a small tavern', people=[dict(who='the innkeeper', does='sells', at=[1.0, .75, 0.])], arrival=[2.0, -1.9, 0., 0.], eye=(2.05, -2.75, 1.62), aim=(-.42, 1.0, 1.12), lens=26, put=[
    ('corner settle', 'f', -2.11, 2.15, 0.), ('@table', 'f', -1.28, 1.08, .0, dict(on=[('jug', -.05, .10, 0), ('bowl', -.38, -.05, 0), ('bowl', .28, -.12, 0), ('loaf', .02, -.16, .3), ('candle', .45, .15, 0), ('cup', -.18, -.14, 0), ('cup', .12, .02, 1.)])), ('small wall map', 'n', -1.95, dict(z=1.35)), ('narrow wall candle holder', 'n', -1.22, dict(z=1.55)), ('low crockery shelf', 'n', -.60, dict(fill=1.)), ('cup rack', 'n', -.60, dict(z=1.40)), ('wide barrel stand', 'n', .62), ('plate rail', 'n', .62, dict(z=1.50)), ('narrow low cupboard', 'n', 1.78, dict(fill=.9)), ('narrow wall shelf', 'n', 1.78, dict(z=1.40, fill=1., goods='stores')),
    ('@hearth', 'w', -.55), ('short cloak pegs', 'w', .55, dict(hung=1)), ('@stool', 'f', -.42, .92, 0.), ('@stool', 'f', -1.35, .35, .8), ('stack of small casks', 'e', .75), ('lamp stand', 'e', 1.72), ('tall jar on a foot', 'f', -.02, 2.06, 0.), ('small crate', 'f', 2.15, -.35, .2), ('@mat', 'f', .55, -.10, .06), ('@table', 'f', .55, -.10, .06, dict(on=[('jug', .10, .12, 0), ('bowl', -.35, .02, 0), ('bowl', .38, -.08, 0), ('loaf', -.05, -.10, -.3), ('candle', -.52, .20, 0), ('cup', -.20, .14, 0), ('cup', .25, .10, 2.), ('basket', .50, .18, 0)])), ('@stool', 'f', .15, .52, .4), ('@stool', 'f', .95, .50, .2), ('@stool', 'f', .75, -.72, .1), ('small firewood stack', 'w', -1.50), ('@straw', 'f', -1.0, -.6, 0.)]),
 'shrine': dict(make='dun', size=(4.4, 4.0, 3.1), what='a small shrine', people=[dict(who='the keeper of the shrine', does='tends', at=[.9, .2, 0.])], arrival=[0., -1.8, 0., 0.], eye=(-1.5, -2.80, 1.62), aim=(.20, 1.0, 1.22), lens=26, put=[
    ('offering stand', 'n', 0., dict(on=[('candle', -.32, -.16, 0), ('candle', .32, -.16, 0, 2)])), ('@urn', 'n', 0., dict(on_piece='offering stand')), ('@hanging', 'n', -.98, dict(z=1.62, y=-.10, n=0)), ('@hanging', 'n', .98, dict(z=1.62, y=-.10, n=2)), ('@mask', 'n', 0., dict(z=1.62)), ('@hanging', 'w', -.45, dict(z=1.50, y=-.07, n=1)), ('lamp stand', 'n', -.86), ('lamp stand', 'n', .86), ('narrow rail for tokens and cords', 'w', 1.05, dict(z=1.50)), ('narrow night table', 'n', -1.62, dict(fill=.9, goods='offerings')), ('narrow chest of drawers', 'n', 1.62, dict(fill=.9, goods='offerings')), ('wide rail for tokens and cords', 'e', 1.06, dict(z=1.35)), ('short street bench', 'e', .98),
    ('scroll rack', 'e', -.45), ('narrow wall candle holder', 'e', -.12, dict(z=1.62)), ('@mat', 'f', 0., .55, T), ('@cushion', 'f', -.02, .82, 0.), ('@cushion', 'f', .02, .18, .05), ('small wide basket', 'f', -.55, 1.30, 0.), ('small lidded basket', 'f', .55, 1.32, 0.), ('narrow low book shelves', 'w', 1.05), ('narrow wall candle holder', 'w', .10, dict(z=1.62))]),
 'home': dict(make='poo', size=(4.4, 4.0, 2.7), what='a poor family\'s one room', people=[dict(who='the parent', does='mends', at=[.55, -.35, 0.])], arrival=[-1.6, -1.7, 0., 0.], eye=(-1.65, -2.70, 1.60), aim=(.32, 1.0, 1.05), lens=26, window=.70, sill=1.40, put=[
    ('low crockery shelf', 'n', -1.60, dict(fill=1.)), ('narrow wall shelf', 'n', -1.60, dict(z=1.45, fill=1., goods='kitchen')), ('@hearth', 'n', -.55), ('broom, bucket and basket on a board', 'n', .16, dict(y=-.02)), ('@bed', 'n', 1.68), ('narrow night table', 'n', .90, dict(fill=.9)), ('cradle', 'f', .72, .95, .25), ('@mat', 'f', .30, .20, .05),
    ('clothes line with washing', 'e', .05, dict(z=1.72, y=-.35)), ('@arms', 'e', .05, dict(z=1.72)), ('cup rack', 'e', .30, dict(z=1.12)), ('mending seat', 'f', -.40, -.25, .4), ('narrow chest of drawers', 'e', -.75, dict(fill=1.)), ('short cloak pegs', 'e', -.75, dict(z=1.5, hung=1)), ('narrow low cupboard', 'w', .55, dict(fill=1., goods='kitchen')), ('small firewood stack', 'w', -.45), ('small wide basket', 'f', .22, -.05, 0.), ('@straw', 'f', -.8, -.7, 0.), ('small lidded basket', 'f', 1.95, -1.35, 0.)]),
 'quay-corner': dict(make='arg', size=(6.4, 3.4, 3.3), street=True, what='a corner by a landing, under a house wall', people=[dict(who='a fisher', does='mends nets', at=[-.55, .55, 0.])], arrival=[-3.0, -1.5, 0., 0.], eye=(1.5, -2.95, 1.65), aim=(-.42, 1.2, 1.00), lens=30, door=3.95, put=[
    ('stack of small casks', 'n', -2.35), ('short street bench', 'n', -1.05), ('net and snare rail', 'n', -1.05, dict(z=1.02)), ('rope and net on a post', 'n', -.06), ('stack of crates', 'n', .78, dict(fill=0.)), ('rope coils on a rail', 'n', .82, dict(z=1.42)), ('drying line between posts', 'n', 2.24), ('stack of jars', 'w', .55), ('short reed fence', 'f', -3.12, -.55, T), ('short reed fence', 'f', -3.12, -1.55, T), ('end of reed fence', 'f', -3.12, -.05, T), ('unfinished basket', 'f', -1.95, .80, 0.), ('small wide basket', 'f', -.95, .55, 0.), ('small lidded basket', 'f', .40, .55, .3), ('small crate', 'f', 1.35, .55, .5), ('tall jar on a foot', 'f', 1.48, 1.55, 0.),
    ('@stones', 'f', -1.6, .75, 0.), ('@stones', 'f', .6, .75, 1.), ('@straw', 'f', -.4, .4, 0.), ('@tuft', 'f', -2.95, 1.45, 0.), ('@tuft', 'f', -1.72, 1.60, 1.), ('@tuft', 'f', .28, 1.62, 2.), ('@tuft', 'f', -2.95, -.40, 2.), ('@tuft', 'f', 1.70, 1.62, 3.), ('@stones', 'f', 2.2, .2, 2.)]),
 'market-corner': dict(make='imp', size=(6.4, 3.4, 3.3), street=True, what='a corner of a market street', people=[dict(who='a seller of pots and cloth', does='sells', at=[-1.4, .55, 0.])], arrival=[3.0, -1.5, 0., 0.], eye=(-1.5, -2.95, 1.65), aim=(.42, 1.2, 1.00), lens=30, door=.40, put=[
    ('back shelves of a stall', 'n', -2.45, dict(fill=1.)), ('back shelves of a stall', 'n', -1.32, dict(fill=1.)), ('stack of crates', 'n', -3.55, dict(fill=0.)), ('handcart on its legs', 'n', 1.95, dict(fill=.9)), ('stack of jars', 'n', -.42), ('short street bench', 'e', -.15), ('stack of small casks', 'e', 1.05), ('@basket', 'f', 2.98, .05, 0., dict(z=.46)), ('@cloth', 'f', 2.98, -.35, T, dict(z=.46)), ('open sack stand', 'f', -1.9, .55, 0.), ('small lidded basket', 'f', -.92, .72, 0.), ('small crate', 'f', -.45, .55, .3), ('small wide basket', 'f', -1.15, .28, 0.),
    ('@straw', 'f', -.9, .3, 0.), ('@straw', 'f', 1.9, .6, 1.), ('@stones', 'f', 2.3, .6, 0.), ('@tuft', 'f', 3.02, 1.55, 0.), ('@tuft', 'f', 1.12, 1.62, 1.), ('@tuft', 'f', 3.05, -.15, 2.), ('@stones', 'f', -.2, .9, 2.)])}


def walling(make, L, H, street, seed, gaps=(), deep=0., hung=()):
    """One wall as its people build it, its room face at y = 0, seen from -y. gaps: (x0, x1) no post or brace may stand in (a door, a window). hung: (x0, x1) of what hangs there: a post steps aside for it."""
    k = K(make); m = k.m; m.quad('boards', (0, .0, -.25), (L, .0, -.25), (L, .0, .01), (0, .0, .01), None, .2); ch = lambda *q: props.chance(seed, *q); free = lambda x, w=.12: all(not (a-w < x < b+w) for a, b in gaps); n = max(2, round(L/1.45)); X = [L*q/n for q in range(n+1)]; X[1:-1] = [min((v for v in np.arange(x-.70, x+.71, .02) if all(not (a-.10 < v < b+.10) for a, b in hung)), key=lambda v: abs(v-x), default=x) for x in X[1:-1]]; B = lambda a, b, z0, z1, row, col, y=0.: k.sheet((a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1), row, col); wide = lambda a, b, z0, z1, row, col, y=0.: k.sheet((b, y, z0), (b, y, z1), (a, y, z1), (a, y, z0), row, col)
    dirt = lambda z: .62+.38*min(1, z/.7)
    if k.arg:                                                # upright reeds below, woven panels above in bays of their own, split canes lashed over them
        for q in range(n):
            a, b = X[q], X[q+1]; c = np.array(((1., .93, .80), (.90, .80, .62), (.98, .86, .66))[int(3*ch(q))])
            for z0, z1, t in ((0, .22, .52), (.22, .95, .78)): wide(a, b, z0, z1, 'reed', np.array((.95, .88, .70))*t)
            z = .95
            kind = (q+2*seed) % 3
            while z < H-.01:
                h = min(.38, H-z); (wide if kind == 2 else B)(a, b, z, z+h, ('reed', 'cane', 'reed')[kind], (c*(.74, 1., .95)[kind])*(.80+.14*ch(q, z))); z += h
            if kind == 1:
                for z in (1.42, 1.46, 1.94, 1.98): k.round([(a, -.004, z), (b, -.004, z)], .010, 'braid', 4, k.dye[0 if int(z*50) % 4 else 2], (False, False))
            if kind == 0 and all(not (g0 < b and g1 > a) for g0, g1 in gaps): [k.round([(u, -.006, 1.0), (v, -.010, H-.22)], .011, 'reed', 5, .85, (False, False)) for u, v in ((a+.06, b-.06), (b-.06, a+.06), ((a+b)/2, b-.06), ((a+b)/2, a+.06))]
        for z, r in ((.95, .026), (H-.20, .030), (.06, .040)): k.round([(q, .002, z) for q in (0, L/2, L)], r, 'beam0', 7, .9, (False, False))
        k.round([(0, -.012, .905), (L, -.012, .905)], .013, 'braid', 5, k.dye[0], (False, False))
        for x in X[1:-1]:
            if not free(x): continue
            k.round([(x, .020, 0), (x+.012, .012, H*.5), (x, .020, H)], [.056, .050, .046], 'beam1', 8, .95, (False, False)); [k.tie((x, .012, z), Z, .062, .062, 3, .006) for z in (.95, H-.20, .10)]
    elif k.poo:                                              # boards of no one width
        x = 0.; q = 0
        while x < L-.01:
            w = min(.12+.12*ch(q), L-x); c = np.array(((.92, .84, .74), (.74, .72, .68), (.86, .72, .56), (.66, .60, .52))[int(4*ch(q, 2))])*(.50+.22*ch(q, 3)); wide(x+.003, x+w-.003, 0, .30, 'board0', c*.62, -.004*ch(q, 4)); wide(x+.003, x+w-.003, .30, H, ('board0', 'board1')[q % 2], c, -.004*ch(q, 4)); x += w; q += 1
        m.quad('boards', (0, .012, 0), (L, .012, 0), (L, .012, H), (0, .012, H), None, .10)
        for z in (.42, 1.48, H-.22): k.rail((0, .000, z), (L, .000, z), .030, .085, .8)
        for x in X[1:-1]:
            if free(x): k.round([(x, .022, 0), (x+.03, .008, H*.55), (x-.01, .022, H)], [.060, .050, .048], 'beam1', 7, .85, (False, False)); [k.tie((x+.015, .010, z), Z, .064, .064, 3, .008) for z in (.42, 1.48)]
    else:                                                    # an oak or a dark red frame; plaster worn at its foot, boards below or a painted band
        zs = np.array([0, .12, .35, .7, 1.05, 1.5, 2.0, 2.5, H]); xs = np.linspace(0, L, max(4, round(L/.42))+1); base = np.array((1., .95, .86) if k.imp else (.86, .60, .46)); P = np.array([[(x, 0, z) for x in xs] for z in zs]); m.grid('plain', P, P[..., [0, 2]]/2.3+.13*seed, np.array([[base*dirt(z)*(.88+.14*ch(u, v))*(.86 if z > H-.2 else 1) for u, x in enumerate(xs)] for v, z in enumerate(zs)]), False)
        if k.imp:
            spans = [(0, L)]
            for g0, g1 in gaps: spans = [q for a, b in spans for q in ((a, min(b, g0)), (max(a, g1), b)) if q[1]-q[0] > .1]
            for a, b in spans: [k.board(a+(b-a)*q/c_+.002, a+(b-a)*(q+1)/c_-.002, -.012, .0, .10, .96, 'paint', np.array((.62, .70, .56) if not street else (.70, .62, .50))*(.75+.3*ch(q, a))) for c_ in (max(1, round((b-a)/.145)),) for q in range(c_)]; k.rail((a, -.004, .98), (b, -.004, .98), .055, .06, 1., (False, False)); k.rail((a, .0, .06), (b, .0, .06), .05, .12, .8, (False, False))
            for q, x in enumerate(X[1:-1]):
                if free(x): k.upright(x, .035, 0, H, .125, None, .85)
                for e in (-1, 1):
                    if free(x+e*.3, .35) and free(x) and (q+seed) % 2 == 0: k.rail((x+e*.05, .018, H-.80), (x+e*.55, .018, H-.12), .05, .09, .8)
        else:
            for z, h, c in ((.05, .10, .8), (1.02, .06, 1.), (H-.64, .05, 1.)): [k.rail((a, .004, z), (b, .004, z), .05, h, c, (False, False)) for a, b in ([(0, L)] if not gaps else [(0, gaps[0][0]), (gaps[0][1], L)])]
            for a, b in ([(0, L)] if not gaps else [(0, gaps[0][0]), (gaps[0][1], L)]):       # a painted band under the high rail: two thin lines of ochre on worn dark red
                for q in range(max(1, round((b-a)/.8))): u, v = (a+(b-a)*(q+g)/max(1, round((b-a)/.8)) for g in (0, 1)); k.board(u, v, -.010, .0, H-.60, H-.38, 'paint', .8+.3*ch(q, a))
                for z, h in ((H-.575, .012), (H-.42, .020)): k.board(a, b, -.012, -.009, z, z+h, 'cloth', np.array((.80, .56, .26))*.75, arris=0)
            for x in X[1:-1]:
                if free(x): k.round([(x, .000, 0), (x, .020, .35), (x, .026, H*.6), (x, .000, H-.30), (x, -.05, H)], [.075, .055, .050, .056, .09], 'paint', 8, .9, (False, False), cap='paint'); [k.cuff(x, .02, z, .125) for z in (.36, 1.05)]
        k.rail((0, .0, H-.07), (L, .0, H-.07), .10, .14, .85, (False, False))
    return k


def door(k, g, H=2.02, W=.92):
    """A door in its frame: boards, two ledges, strap or lashed hinges, a pull and a worn step."""
    n = 5
    for q in range(n): k.board(g-W/2+W*q/n+.002, g-W/2+W*(q+1)/n-.002, -.045, -.012, .07, H, 'board0' if q % 2 else 'board1', np.array((.80, .74, .62) if not k.imp else (.62, .74, .76))*(.85+.25*props.chance(q, 3)))
    for z in (.42, 1.62):
        k.board(g-W/2+.03, g+W/2-.03, -.070, -.045, z-.055, z+.055, 'beam0', .9)
        if k.imp or k.dun: k.board(g-W/2-.02, g+W*.24, -.079, -.070, z-.022, z+.022, 'strap')
        else: [k.wind((g-W/2-.01, -.05, z+e), .034, 3, .007, 1., seg=8) for e in (-.03, .03)]
    for q in (g-W/2-.08, g+W/2+.08): k.rail((q, -.03, 0), (q, -.03, H+.10), .12, .14) if not k.arg else k.round([(q, -.03, 0), (q, -.02, H+.10)], .066, 'beam1', 9)
    k.rail((g-W/2-.26, -.03, H+.10), (g+W/2+.26, -.03, H+.10), .13, .16); k.board(g-W/2-.12, g+W/2+.12, -.34, 0, 0, .075, 'board0', .85); k.round([(g+W*.34, -.05, 1.0), (g+W*.34, -.10, 1.03), (g+W*.34, -.10, 1.13), (g+W*.34, -.05, 1.16)], .010, 'strap' if k.imp or k.dun else 'rope', 6, 1., (False, False))


def eave(k, x0, x1, y, H, out=.80):
    """The foot of the roof over a street wall: rafters, and thatch, tiles of bark or boards over them, their ends not level."""
    for g in np.arange(x0+.2, x1, .62): k.rail((g, y+.05, H-.04), (g, y-out+.02, H-.30), .055, .08)
    k.sheet((x1, y-out, H-.27), (x0, y-out, H-.27), (x0, y+.05, H-.01), (x1, y+.05, H-.01), 'board1', .45)
    if k.arg or k.poo:
        for j in range(3):
            for g in np.arange(x0, x1, .034): c = props.chance(g, j); a = (g+.02*c, y-out+.16*j+.10, H-.13+.06*j); b = (g+.03*(c-.5), y-out+.16*j-.10-.05*c, H-.27+.06*j-.10*props.chance(g, j, 2)-.03); k.round([a, b], [.017, .011], 'reed', 4, np.array((.98, .88, .66))*(.55+.45*c), (False, True))
        k.round([(x0, y-out-.02, H-.20), (x1, y-out-.02, H-.20)], .018, 'rope', 6, .9)
    else:
        for j in range(3):
            for q, g in enumerate(np.arange(x0+.11*(j % 2), x1, .22)): c = props.chance(g, j, 5); k.board(g+.003, g+.217, y-out-.06+.22*j-.02*c, y-out+.26+.22*j, H-.27+.075*j, H-.245+.075*j, 'board0', np.array((.92, .60, .46))*(.65+.4*c))
    k.rail((x0, y-out+.06, H-.33), (x1, y-out+.06, H-.33), .07, .09)


def yard(k, r):
    """Trodden earth, wet in its hollows, darker along the walls; stones, straw and growth where nobody walks. By the water a landing of planks, in the market a strip of paving."""
    W, D, _ = r['size']; x, y = W/2, D/2; X = np.linspace(-x-6, x+6, 45); Y = np.linspace(-y-3, y+.04, 27); c_ = props.chance
    k.m.grid('ground', np.array([[(a, b, .012*math.sin(2.1*a+b)*math.sin(1.7*b)-.012) for a in X] for b in Y]), np.array([[(a/2.5, b/2.5) for a in X] for b in Y]), np.array([[np.array((1., .93, .82))*(.62+.20*c_(u, v)+.22*math.exp(-((b+.4-.3*math.sin(a))/.8)**2))*(.55+.45*min(1, (y-b)/.5)) for u, a in enumerate(X)] for v, b in enumerate(Y)]), True)
    if r['make'] == 'arg':
        y1 = .12
        for n, a in enumerate(np.arange(-x-4, x+4, .20)): e = y1+.05*(c_(n)-.5); k.board(a+.004, a+.194, -y-2.2, e, .055, .10, f'board{n%2}', np.array((.86, .80, .68))*(.65+.4*c_(n, 2)))
        k.round([(-x-4, y1-.18, .03), (x+4, y1-.18, .03)], .045, 'beam1', 7); k.round([(-.35, y1-.10, -.02), (-.33, y1-.10, .62)], [.075, .066], 'beam1', 10, .9, cap='end'); k.wind((-.34, y1-.10, .42), .072, 5, .012, 1., seg=10)
    else:
        for u, a in enumerate(np.arange(-x-4, x+4, .46)):
            for v, b in enumerate(np.arange(-y-1.7, -y+1.25, .40)):
                a_ = a+.23*(v % 2); w, d = .43-.05*c_(u, v), .37-.05*c_(u, v, 2); z = .018+.012*c_(u, v, 3); t = np.array((.62, .60, .56))*(.62+.5*c_(u, v, 4)); f = lambda i, z: [(a_+p*(w-i), b+q*(d-i), z) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]; lo, hi = f(0, -.01), [(p[0]+.016*(1 if g in (0, 3) else -1), p[1]+.016*(1 if g < 2 else -1), z) for g, p in enumerate(f(0, 0))]
                k.m.quad('plain', *hi, None, t*np.array((1., .97, .90))); [k.m.quad('plain', lo[g], lo[(g+1) % 4], hi[(g+1) % 4], hi[g], None, t*.6) for g in range(4)]


def shell(r):
    """The room itself, a stand-in for the picture: its floor, three walls, a roof of the make's own wood. Outdoors two walls, an eave and a door."""
    k = K(r['make']); W, D, H = r['size']; x, y = W/2, D/2; street = r.get('street'); far = 0. if street else 2.2; win = r.get('window')
    if street: yard(k, r)
    else:
        v = -y-far; i = 0
        while v < y+.05:
            w = .17+.07*props.chance(i, 7); c = -x+W*(.2+.6*props.chance(i, 3))
            for a, b in ((-x, c-.003), (c, x)): tone = np.array((1., .95, .86) if not k.dun else (.78, .58, .50))*(.62+.38*props.chance(i, a)); k.sheet((a, v, 0), (b, v, 0), (b, v+w-.005, 0), (a, v+w-.005, 0), ('board0', 'board1')[(i+(a > -x)) % 2], tone)
            v += w; i += 1
        k.m.quad('boards', (-x, -y-far, -.006), (x, -y-far, -.006), (x, y+.05, -.006), (-x, y+.05, -.006), None, .15)
    if street:
        left = r['eye'][0] > 0; e0, e1 = (0, 5) if left else (5, 0); x0 = -x-e0; g = r['door']; q = walling(r['make'], W+5, H, True, 3 if r['make'] == 'arg' else 1, [(g-.6-x0, g+.6-x0)]); door(q, g-x0); k.m.add(q.m, (x0, y, 0)); s = walling(r['make'], D+1, H, True, 2, [(1.0, 2.0)] if not left else [(D-1.0, D)]); w_ = K(r['make']); props.window(w_, 1); s.m.add(w_.m, ((1.5 if not left else D-.5), 0, 1.35)); k.m.add(s.m, (-x, -y-1, 0) if left else (x, y, 0), T if left else -T); eave(k, x0, x0+W+5, y, H)
    else:
        def hung(side):
            out = []
            for row in r['put']:
                s_ = register.load().get(row[0]); more = row[-1] if isinstance(row[-1], dict) else {}
                if row[1] == side and ('z' in more or s_ and s_['hang']): w_ = (s_['size'][0] if s_ else dict(hanging=1.1, mask=.7).get(row[0][1:], .4))/2; c = row[2]+x if side == 'n' else row[2]+y+far if side == 'w' else y-row[2]; out.append((c-w_, c+w_))
            return out
        q = walling(r['make'], W, H, False, 1, [(win-.55+x, win+.55+x)] if win is not None else (), hung=hung('n'))
        if win is not None: w_ = K(r['make']); props.window(w_, r.get('shut', 0)); q.m.add(w_.m, (win+x, 0, r.get('sill', 1.45)))
        k.m.add(q.m, (-x, y, 0)); k.m.add(walling(r['make'], D+far, H, False, 2, hung=hung('w')).m, (-x, -y-far, 0), T); k.m.add(walling(r['make'], D+far, H, False, 3, hung=hung('e')).m, (x, y, 0), -T); z = H-.02; k.m.quad('boards', (x, -y-far, z+.02), (-x, -y-far, z+.02), (-x, y+.05, z+.02), (x, y+.05, z+.02), None, .10)      # the dark of the loft over the ceiling's boards
        for j, a in enumerate(np.arange(-y-far, y, .24)): k.sheet((x, a, z), (-x, a, z), (-x, a+.238, z), (x, a+.238, z), 'cane' if k.arg else ('board0', 'board1')[j % 2], .5+.2*props.chance(j, 6))
        for sx, sy in ((-1, 1), (1, 1)): k.upright(sx*(x-.03), y-.03, 0, H, .11, None, .8) if not k.arg else k.round([(sx*(x-.03), y-.03, 0), (sx*(x-.03), y-.03, H)], .055, 'beam1', 9, .9, (False, False))       # a post stands in each corner
        for q in np.linspace(-x+.4, x-.4, 5): k.rail((q, -y-far, H-.08), (q, y, H-.08), .12, .15)
    return k.m


def pose(r, row):
    """x, y, turn and what else a row of `put` says."""
    W, D, _ = r['size']; more = row[-1] if isinstance(row[-1], dict) else {}; v = [q for q in row[1:] if not isinstance(q, dict)]
    if v[0] == 'f': return (*v[1:4], more)
    s_ = register.load().get(row[0]); d = more.get('y', -.045 if s_ and not s_['hang'] and 'z' not in more else 0.)      # what stands on the floor stands clear of the wall's posts
    return (v[1], D/2+d, 0., more) if v[0] == 'n' else ((-W/2-d, v[1], T, more) if v[0] == 'w' else (W/2+d, v[1], -T, more))


def lay(slot):
    """Everything in a room: the kit's own pieces, and the stand-ins laid on them."""
    r = ROOMS[slot]; kit, held, fires, reserve = [], [], [], []
    for i, row in enumerate(r['put']):
        x, y, a, more = pose(r, row); c, s = math.cos(a), math.sin(a); at = lambda p, z0: (x+c*p[0]-s*p[1], y+s*p[0]+c*p[1], z0+p[2])
        if row[0][0] == '@':
            w = row[0][1:]; z = more.get('z', 0.); z = max(t['z'] for t in register.build(more['on_piece'], r['make'], False).tops) if 'on_piece' in more else z; size = dict(table=(1.3, .72, .76), counter=(1.9, .56, .98), stool=(.32, .32, .45), bed=(.95, 1.95, .92), hearth=(1.1, .60, 2.7), urn=(.34, .30, .45)).get(w); which = more.get('n', i); held.append((w, r['make'], which, (x, y, z), a))
            if size: b = [0., 0.] if w in ('table', 'counter', 'stool') else [0., -size[1]/2]; q = at((*b, 0), 0.); reserve.append(dict(role=w, position=[round(q[0], 3), round(q[1], 3), 0., round(a, 4)], extent=list(size)))
            held += [(o[0], r['make'], o[4] if len(o) > 4 else i+n, at((o[1], o[2], size[2]+.003), 0.), a+o[3]) for n, o in enumerate(more.get('on', ()))]
            if more.get('fill'): held += [(w_, r['make'], n, at((X, Y, Z_), 0.), a+t) for w_, n, X, Y, Z_, t in props.fill([dict(z=size[2]+.001, box=[-size[0]/2+.05, -size[1]/2+.05, size[0]/2-.05, size[1]/2-.05], goods=['household'], head=None)], i, more['fill'], more.get('goods'))]
            continue
        s_ = register.load()[row[0]]; z = more.get('z', s_['hang'] or 0.); b = register.build(row[0], r['make'], False); kit.append((row[0], (x, y, z), a))
        if more.get('on'): h_ = max(t['z'] for t in b.tops); held += [(w, r['make'], n, at((X, Y, Z_), z), a+t) for w, n, X, Y, Z_, t in props.fill([t for t in register.heads(b.tops) if t['z'] < h_-.45], i, .9, more.get('goods', 'offerings'))]; held += [(o[0], r['make'], o[4] if len(o) > 4 else i+n, at((o[1], o[2], h_), z), a+o[3]) for n, o in enumerate(more['on'])]
        else: held += [(w, r['make'], n, at((X, Y, Z_), z), a+t) for w, n, X, Y, Z_, t in props.fill(register.heads(b.tops), i, more.get('fill', .82), more.get('goods'))]
        for g_, q in enumerate(getattr(b, 'spots', None) or []):
            if q['word'] == 'cup or mug': held.append(('cup', r['make'], len(held), at(q['at'], z), a))
            if q['word'] == 'scroll' and props.chance(g_, i) < .86: held.append(('scroll', r['make'], g_, at((q['at'][0]+.012*(props.chance(g_, 7)-.5), q['at'][1]+.010-.085*props.chance(g_, 8), q['at'][2]), z), a+T+.16*(props.chance(g_, 9)-.5)))
            if q['word'] == 'open book': held.append(('slopebook', r['make'], 0, at(q['at'], z), a))
            if q['word'].startswith('anything with a loop') and props.chance(g_, 5) < .95: held.append((('nailed', 'pan', 'bag', 'nailed', 'pan', 'bag', 'nailed')[g_ % 7], r['make'], len(held), at(q['at'], z), a))
            if row[0].endswith('tool board'): t_ = dict(scraper='rib', wire='wire').get(q['word'], {'wooden last': 'last', 'netting needle': 'needle', 'modelling stick': 'stick'}.get(q['word'], q['word'])); held.append((f'tool:{t_}', r['make'], 0, at(q['at'], z), a))
            if q['word'] == 'coat' : held.append(('bag', r['make'], 2, at(q['at'], z), a))
            if more.get('bunches') and q['word'] == 'herb bunch': n = len(kit) % 3; w = ('long-stemmed herb bunch', 'broad-leaved herb bunch', 'seed-head bunch')[n]; h = register.load()[w]['size'][2]-.09+.052; kit.append((w, at((q['at'][0], q['at'][1], q['at'][2]-h), z), a+n*1.3))
        if more.get('hung'): held += [('cloak', r['make'], i, at((-.165, -.045, .085), z), a), ('bag', r['make'], 2+3*(i % 3), at((.165, -.085, .075), z), a)]
        for f in (s_['fires'](b) if callable(s_.get('fires')) else s_.get('fires') or []): p = at(f['at'], z); fires.append({**f, 'at': [round(v, 3) for v in p]})
    return r, kit, held, fires, reserve


def record(slot):
    r, kit, held, fires, reserve = lay(slot); W, D, H = r['size']; goods = []
    for i, (w, p, a) in enumerate(kit):
        t = register.build(w, r['make'], False).tops
        if t: goods.append(dict(put=dict(on=f'{slot}/{i}'), kind=t[0]['goods'][0], owner=r['people'][0]['who'], amount='some'))
    out = dict(shell=None, title=r['what'][0].upper()+r['what'][1:], slot=slot, about='A trial room of the dressing kit. Its walls and floor are stand-ins; metres, a turn is counter-clockwise from above.', arrival=r['arrival'], bounds=dict(lo=[-W/2, -D/2, 0.], hi=[W/2, D/2, H]), headroom=H, outside=bool(r.get('street')),
               refs=[dict(id=f'{slot}/{i}', key=register.name(w, r['make']), pos=[round(v, 3) for v in p], turn=round(a, 4), section='dressing') for i, (w, p, a) in enumerate(kit)], reserves=reserve, fires=fires, lights=[], plants=[], goods=goods, people=r['people'], views={'whole': [list(r['eye']), list(r['aim']), r['lens']]})
    d = HERE/'draft/rooms'/slot; d.mkdir(parents=True, exist_ok=True); (d/'room.json').write_text(json.dumps(out, separators=(',', ':')).replace('},{"id"', '},\n{"id"')+'\n'); return out


def ground():
    """A trodden yard for the street pictures: not part of the kit."""
    import paint
    from sheets import field, plaster
    if not (paint.OUT/'ground.png').exists():
        q = plaster.plaster(plaster.Plaster(base=(116, 98, 76), flaked=0., fallen=0., cracks=.05, mends=0., depth=1., seed=9)); field.save(paint.OUT, 'ground', *q[:4]); (paint.OUT/'ground_d.png').replace(paint.OUT/'ground.png')


def picture(slot, out, px, spp):
    import look
    r, kit, held, fires, _ = lay(slot); ground(); look.LOOKS['ground'] = (2.5, None, 6., .1); look.LOOKS.update(flame=(1., (1., .36, .06), 2., 0.), day=(1., (.70, .82, .92), 2., 0.), wet=(1., (.11, .10, .08), 200., .6), mud=(1., (.16, .125, .09), 20., .2)); s = look.stage(.95 if r.get('street') else .50, tone=(.86, .93, 1.) if r.get('street') else (1., .93, .84)); s.piece('shell', shell(r).merged()); s.place('shell'); done = set(); held = held+[('flame', r['make'], 0, tuple(f['at']), 0.) for f in fires]
    for w, p, a in kit: look.put(s, w, r['make'], (p[0], p[1], p[2]-(register.load()[w]['hang'] or 0)), a)
    for w, make, i, p, a in held:
        i = i % 24; n = f'{w}{i}'
        if n not in done: s.piece(n, props.made(w, make, i).merged()); done.add(n)
        s.place(n, p, a)
    W, D, H = r['size']; e = np.array(r['eye'])
    if r.get('street'): s.lamp((e[0]+2.5*np.sign(e[0]), -5., 6.), (1., .92, .80), 900, .5); s.lamp((-e[0], -4., 5.), (.8, .9, 1.), 260, 1.2)
    else:
        g = 2.2 if r['make'] == 'poo' else 1.25
        s.lamp((e[0]*.8, -D/2-.2, H-.8), (1., .88, .72), 85*g, .4); s.lamp((-e[0]*.55, -.6, H-.8), (1., .84, .64), 48*g, .3); s.lamp((e[0]*.3, .7, H-.9), (1., .86, .68), 16*g, .2)
        for f in fires: s.lamp((f['at'][0], f['at'][1]-.06, f['at'][2]+.07), (1., .60, .28), 5., .04, False)
    for n, e_ in (('flame', .95), ('day', .75)):
        if n in s.mats: q = s.mats[n].node_tree.nodes['Principled BSDF'].inputs; q['Emission Color'].default_value = (*look.LOOKS[n][1], 1); q['Emission Strength'].default_value = e_
    for row in r['put']:
        if row[0] == '@hearth': X_, Y_, *_ = pose(r, row); s.lamp((X_, Y_-.34, .42), (1., .50, .18), 22., .10)
    p = Path(out)/f'{slot}.jpg'; s.shoot(p.resolve(), r['eye'], r['aim'], r['lens'], (px, round(px*.625)), spp, .7); return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('slot', nargs='*'); ap.add_argument('--spp', type=int, default=24); ap.add_argument('--px', type=int, default=1400); ap.add_argument('--out', default=str(HERE/'draft/pictures')); ap.add_argument('--json', action='store_true'); a = ap.parse_args(); Path(a.out).mkdir(parents=True, exist_ok=True)
    for slot in a.slot or ROOMS:
        q = record(slot); print(slot, len(q['refs']), 'pieces', len(q['fires']), 'flames')
        if not a.json: picture(slot, a.out, a.px, a.spp)
