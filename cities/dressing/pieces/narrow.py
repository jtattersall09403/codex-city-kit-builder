"""The narrow ones: what every room kept having to place too wide."""
import math
import numpy as np
from make import chance
from shapes import shape
from pieces.common import case, door, drawer, legs
from pieces.sets import pegrail
from pieces.shelves import shells

ANY = 'any home'


@shape('narrow wall candle holder', 'WallCandle', 'hung', (.12, .16, .34), tried='the held wall candle is 0.21 wide: it stands past a post of 0.15 on both sides', rooms='any room with posts: a home, an inn, a workshop, a passage', hang=1.50, stand=False,
       fires=[dict(kind='candle', at=[0., -.095, .238], width=.04, light=True)])
def _(k):
    y = -.095; z = .13                                 # the middle of the dish
    if k.arg:
        k.round([(0, -.016, .02), (.002, -.017, .16), (0, -.016, .32)], [.017, .020, .014], 'beam1', 7); k.round([(0, -.026, .055), (0, -.06, .075), (0, y, .118)], [.013, .011, .010], 'beam1', 6, caps=(False, False))
        k.tie((0, -.017, .06), (0, 0, 1), .038, .036, 3, .0045); k.tie((0, -.017, .285), (0, 0, 1), .032, .032, 2, .004)
        k.turned((0, y, z-.018), (0, 0, 1), [(0, .012), (.004, .036), (.016, .052), (.024, .056), (.022, .049, .8), (.012, .030, .6), (.012, .002, .6)], 'clay', 12, 1., (True, False), grain=False); shells(k, -.024, -.022, .275, 2, .034)
    elif k.poo:
        k.board(-.045, .045, -.018, 0, 0, .31, 'board1'); k.board(-.042, .042, -.150, -.018, .098, .112, 'board0'); k.round([(0, -.018, .03), (0, y, .098)], .009, 'beam1', 5, caps=(False, False))
        k.turned((0, y, .112), (0, 0, 1), [(0, .030), (.018, .048), (.017, .043, .7), (.006, .028, .6), (.006, .002, .6)], 'clay', 10, 1., (True, False), grain=False); z = .124
        for q in (.03, .28): k.pin((.004, -.018, q), (0, -1, 0), .006, 'strap')
    else:
        ring = [(-.040, .0), (.040, 0), (.046, .05), (.034, .10), (.040, .20), (.030, .27), (0, .30), (-.030, .27), (-.040, .20), (-.034, .10), (-.046, .05)] if k.imp else [(0, 0), (.022, .03), (.044, .06), (.034, .12), (.040, .20), (.052, .245), (.022, .26), (0, .33), (-.022, .26), (-.052, .245), (-.040, .20), (-.034, .12), (-.044, .06), (-.022, .03)]
        k.face(ring, -.016 if k.imp else -.012, 0, None if k.imp else 'paint')
        k.round([(0, -.012, .10), (0, -.05, .072), (0, y+.012, .082), (0, y, .118)], [.007, .0065, .006, .006], 'strap', 6, caps=(False, False), cap='strap'); k.turned((0, -.0155, .10), (0, -1, 0), [(0, .017), (.004, .015), (.007, .004)], 'strap', 8, cap=(False, True), grain=False)
        k.turned((0, y, .116), (0, 0, 1), [(0, .008), (.004, .034), (.010, .050), (.018, .054), (.016, .048, .8), (.008, .030, .6), (.008, .002, .6)], 'strap', 12, cap=(True, False), grain=False); k.turned((0, y, .124), (0, 0, 1), [(0, .017), (.022, .017), (.022, .014)], 'strap', 8, cap=(False, False), grain=False)
        if k.dun: k.pin((0, -.012, .245), (0, -1, 0), .010, 'strap', sides=6)
        else: k.pin((0, -.016, .235), (0, -1, 0), .006)
    k.turned((0, y, z-.004), (0, 0, 1), [(0, .0165, .82), (.012, .015, .92), (.05, .0135), (.098, .0130), (.105, .0118), (.103, .004, .8)], 'cloth', 8, (.98, .92, .74), (False, True), grain=False); k.turned((0, y, .222), (0, 0, 1), [(0, .0018, .3), (.016, .0014, .15)], 'rope', 4, .4, (False, True), grain=False)


@shape('small lidded basket', 'LidBasket', 'store', (.30, .30, .32), tried='the held lidded basket is 0.41 across: too wide beside a bed', rooms=ANY+', a shop, a loft', wall=False, stand=False)
def _(k):
    c = (0, -.15, 0); r = .128; sq = 1.
    if k.poo: k.basket(c, r*.84, r, .22, 1., 12, sq, 'cane'); k.hang((-.09, -.24, .235), (.10, -.24, .235), .07, 'cloth', k.dye[0], 3, .008, rows=2); lid(k, (0, -.155, .222), r+.008, 'cloth', k.dye[0])
    else:
        k.basket(c, r*.84, r, .22, 1., 12, sq, 'cane', belly=1.09); band(k, c, r*.99, .10, .035, 12)
        lid(k, (0, -.15, .226), r+.010, 'cane' if not k.arg else 'mat')
    for a in ((-1, 1) if not k.arg else (0, 2.1, 4.2)):
        x, y = (a*(r+.004), -.15) if not k.arg else (math.cos(a)*(r+.004), -.15+math.sin(a)*(r+.004))
        if k.arg: k.tie((x, y, .222), (-math.sin(a), math.cos(a), 0), .026, .034, 3, .003)
        else: k.rope([(x, -.185, .165), (x*1.10, -.17, .195), (x*1.10, -.13, .195), (x, -.115, .165)], .007, 1., 5)


def lid(k, c, r, row, col=1.):
    c = np.asarray(c, float); k.turned(c, (0, 0, 1), [(-.004, r-.006, .6), (.006, r), (.018, r*.97), (.040, r*.62), (.050, r*.20), (.052, .002)], row, 12, col, (False, False), grain=False); k.ring(c+(0, 0, .006), r, .008, 'braid', 12)
    if k.arg: k.pin(c+(0, 0, .050), (0, 0, 1), .014, 'bone', sides=6); k.tie(c+(0, 0, .052), (0, 0, 1), .018, .018, 2, .003)
    elif k.poo: k.tie(c+(0, 0, .058), (0, 0, 1), .034, .034, 3, .005)
    else: k.turned(c+(0, 0, .048), (0, 0, 1), [(0, .010), (.008, .009), (.016, .017), (.028, .015), (.033, .003)], 'beam0' if k.imp else 'strap', 8, grain=None if k.imp else False)


def band(k, c, r, z, h, sides, row='mat'):
    """A dyed band woven round a basket."""
    k.turned((c[0], c[1], z), (0, 0, 1), [(0, r+.001), (h*.5, r+.0035), (h, r+.002)], row, sides, 1. if k.arg or k.dun else k.dye[1], (False, False), grain=False)


@shape('small wide basket', 'WideBasket', 'store', (.30, .30, .17), tried='the held wide basket is 0.41 across: it hangs over a narrow shelf', rooms=ANY+', a shop\'s shelf, a kitchen', wall=False, stand=False, tops_in='one kind of small food, wool, or cord')
def _(k):
    c = (0, -.15, 0); k.basket(c, .095, .138, .125, 1., 14, 1., 'cane', belly=1.02); k.top(-.08, .08, -.23, -.07, .02, ('household', 'kitchen', 'for sale'), 'small food or wool, to its rim'); k.solid(-.095, .095, -.245, -.055, 0, .02)
    for s in (-1, 1):
        P = [(s*.135, -.19, .115), (s*.144, -.175, .155), (s*.144, -.125, .155), (s*.135, -.11, .115)]
        if k.arg: k.round(P, .007, 'bark', 5, caps=(False, False)); [k.tie((s*.138, y, .124), (0, 0, 1), .020, .024, 2, .003) for y in (-.19, -.11)]
        else: k.rope(P, .0075, 1., 5)
    if k.arg or k.dun: band(k, c, .124, .06, .032, 14)


def coast(seed, cx, cz, a, b, n=34):
    """An outline of land: a ragged ring."""
    A = np.linspace(0, math.tau, n, endpoint=False); r = [1+.20*math.sin(3*t+seed)+.13*math.sin(5*t+2*seed)+.07*math.sin(9*t+seed)+.17*(chance(i, seed)-.5) for i, t in enumerate(A)]
    return np.array([(cx+a*q*math.cos(t), cz+b*q*math.sin(t)) for q, t in zip(r, A)])


@shape('small wall map', 'WallMap', 'hung', (.90, .06, .71), tried='the held wall map is 1.95 x 1.43 and covers a whole wall of a small room', rooms='a boat builder, a captain, a scholar, a scout, a boatman\'s home', hang=1.15, stand=[0., -1.0])
def _(k):
    W, H, y = .84, .60, -.022; F = lambda P, d=0.: [(x, y-d, z) for x, z in P]; n = (0, -1, 0)
    q_ = {'imp': 0, 'dun': 3, 'poo': 8}.get(k.make, 2); land = [coast(2, -.13, .33, .215, .165), coast(5, .25, .42, .10, .085, 20), coast(8, .20, .17, .125, .075, 20), coast(3, -.30, .10, .055, .035, 12)]
    rivers = [[(-.02, .46), (-.06, .39), (-.03, .33), (-.10, .27), (-.09, .18)], [(-.30, .36), (-.22, .34), (-.16, .29), (-.10, .27)], [(.25, .48), (.27, .42), (.24, .36)], [(.12, .16), (.20, .19), (.29, .16)]]
    if k.arg:                                           # a chart of the water: canes bent to the channels, shells for the villages
        k.slab(-W/2+.01, W/2-.01, -.014, -.004, .03, H+.03, 'reed', 'braid', (.95, .92, .85), 'n'); y = -.024
        for z in (.03, H+.03): k.round([(-.445, -.020, z), (0, -.021, z+.004), (.445, -.020, z)], .014, 'beam1', 7)
        for x in (-W/2+.005, W/2-.005): k.round([(x, -.020, 0.005), (x, -.021, H+.055)], .012, 'beam0', 6); [k.tie((x, -.024, z), (1, 0, 0), .032, .032, 3, .004) for z in (.03, H+.03)]
        for i, L in enumerate(land):
            Q = [tuple(p) for p in L]; k.round(F(Q[::2]+Q[:1], .004), .007, 'braid', 4, (.62, .26, .18) if i % 2 == 0 else (.50, .40, .30), (False, False), smooth=True)
        for R in rivers: k.round(F(R, .008), .006, 'rope', 4, (.36, .62, .60), (False, False))
        for i, (a, b) in enumerate(((-.02, .47), (-.10, .27), (-.30, .37), (.25, .49), (.29, .16), (-.09, .175), (.12, .155))): k.turned((a, y-.004, b), n, [(0, .018), (.007, .016), (.014, .004)], 'shell' if i % 2 else 'bone', 6, cap=(False, True), grain=False)
        return
    from pieces.sets import chart
    a, b, zc = (W/2-.012, H/2-.004, H/2+.03) if not k.poo else (W/2-.018, H/2-.018, H/2+.036); wave = (lambda x, z: .0011*math.sin(7*x+3*z)+(.24*max(0, x-.33)*max(0, -.12-z)*4 if k.poo else 0)) ; isles = {'imp': [(-.17, .03, .19, .14), (.20, .13, .10, .08), (.17, -.13, .13, .07), (-.30, -.20, .05, .035)], 'dun': [(.10, .04, .22, .15), (-.24, .14, .09, .07), (-.22, -.13, .12, .08)], 'poo': [(-.04, -.06, .24, .13), (.27, .15, .08, .07), (-.27, .17, .09, .05), (.30, -.17, .05, .04)]}[k.make]
    chart(k, lambda x, z, d=0.: (x, y-1.7*d-wave(x, z), zc+z), n, a, b, 5+q_, isles)
    if k.poo:                                             # sewn over a stick with cord, each stitch round the pole
        k.round([(-.44, -.020, .636), (.02, -.022, .642), (.44, -.020, .634)], .013, 'beam1', 7); [k.wind((x, -.021, .639), .0135, 1.5, .0036, 1., (1, 0, 0), seg=8, tail=False) for x in (-.36, -.18, .0, .18, .36)]
        k.rope([(-.40, -.021, .650), (-.2, -.012, .672), (.0, -.008, .690), (.2, -.012, .672), (.40, -.021, .650)], .0045); k.pin((0, -.004, .688), n, .009, 'strap'); k.round([(-.41, -.030, .040), (.40, -.032, .038)], .010, 'beam1', 6); [k.wind((x, -.031, .039), .0105, 1.5, .0036, 1., (1, 0, 0), seg=8, tail=False) for x in (-.34, -.12, .10, .32)]
    else:
        for z in (.022, H+.04):
            if k.imp: k.turned((-.445, -.020, z), (1, 0, 0), [(0, .006), (.008, .015), (.020, .010), (.026, .0125), (.864, .0125), (.870, .010), (.882, .015), (.890, .006)], 'beam0', 8)
            else: k.board(-.445, .445, -.034, -.004, z-.016, z+.016, 'paint'); [k.pin((x, -.034, z), n, .009, 'strap', sides=6) for x in (-.42, .42)]
    if not k.poo: k.rope([(-.30, -.018, H+.045), (0, -.012, H+.076), (.30, -.018, H+.045)], .0045); k.pin((0, -.004, H+.074), n, .009, 'strap')


@shape('short cloak pegs', 'CloakPegs', 'hung', (.50, .12, .16), tried='the held cloak pegs are 1.01 wide and do not go behind a narrow door', rooms='by any door', hang=1.55, stand=[0., -.65], hooks='clothes')
def _(k):
    P = pegrail(k, .50, .08, .10 if k.imp else .085, 3, .085, board='paint' if k.imp else None)
    if k.arg: k.rope([(P[1][0]+.075, -.040, .062), (P[1][0]+.078, -.046, .03), (P[1][0]+.076, -.042, .004)], .003, .9, 3); k.turned((P[1][0]+.076, -.042, -.0+.002), (0, 0, 1), [(0, .003), (.010, .013), (.022, .004)], 'shell', 6, cap=(False, False), grain=False)
    if k.dun: k.face([(-.25, .122), (.25, .122), (.20, .134), (.05, .136), (0, .158), (-.05, .136), (-.20, .134)], -.018, -.002, 'paint')


@shape('narrow night table', 'NightTable', 'table', (.45, .42, .60), tried='the held night table is 0.73 wide and 0.90 high, above the bed it stands by', rooms='beside any bed')
def _(k):
    W, D, H = .45, .40, .60; low = .18; x, y0, y1 = legs(k, W, D, H-.022, .038, low); k.deck(-W/2, W/2, -D, 0, H, .022, ('household',), 'a lamp, a cup, one book', bear=False)
    k.deck(-x+.02, x-.02, y0+.0, y1, low+.022, .018, ('household', 'kitchen'), 'a folded cloth, a jug', bear=False); 
    if k.arg:
        k.basket((0, -.205, H-.155), .130, .150, .10, 1., 12, .88, 'mat', rim=True); [k.rope([(s*.150, -.205, H-.055), (s*.155, -.205, H-.04), (s*(x-.01), -.205, H-.030)], .005, 1., 4) for s in (-1, 1)]
    elif not k.poo:
        for s in (-1, 1): k.board(s*x-.008, s*x+.008, y0, y1, H-.135, H-.022, k.pick(0, 'board0', 'paint', 0), ends=(False, False))
        drawer(k, -x+.018, x-.018, H-.130, H-.026, y0-.020); k.rail((-x, y0, H-.142), (x, y0, H-.142), .022, ends=(False, False)); k.board(-x, x, y1-.0, y1+.012, H-.135, H-.022, ends=(False, False))
    else: k.rope([(-x, y0, low+.06), (0, y0-.004, H*.5), (x, y0, H-.10)], .005); k.board(-x, x, y0-.022, y0-.006, H-.11, H-.026, 'board1')


@shape('tall jar on a foot', 'TallJar', 'store', (.34, .32, .62), tried='the held tall jar is 0.52 across and 1.04 high: it fills a small room\'s corner', rooms='a kitchen, a landing, a shop\'s floor, a shrine\'s door', wall=False, stand=False)
def _(k):
    c = (0, -.16, 0); z = .13; tint = k.pick((1., .92, .84), (.95, .90, .80), (.78, .52, .46), (.82, .78, .72)); band = k.pick((.25, .33, (.40, .30, .24)), (.27, .30, (.62, .70, .60)), (.24, .34, (.34, .16, .15)), None)
    wall = [(.060, 0), (.085, .03), (.108, .075), (.122, .12), (.133, .17), (.137, .22), (.128, .31), (.110, .355), (.088, .39), (.064, .425), (.062, .45), (.084, .475), (.090, .482), (.088, .490)]; S = k.S; wall = sorted(wall+[(.1325, .275), (.1255, .3135), (.1245, .3170), (.1215, .328)], key=lambda q: q[1]); m = 24; A = np.linspace(0, math.tau, m+1); at = np.array((c[0], c[1], z-.03)); R = lambda h: float(np.interp(h, [q[1] for q in wall], [q[0] for q in wall]))
    k.pot(at, wall, tint, m)
    g = k.m.parts[S.mat][-1]; hz = g[0][..., 2]-at[2]; w = np.arctan2(g[0][..., 1]-at[1], g[0][..., 0]-at[0]); t = np.where(hz < .10, .60+.40*np.clip(hz/.10, 0, 1), 1.)*(1-.10*(np.sin(hz*110) > .3))*(1-.34*np.clip(1-((w+1.1)/.55)**2-((hz-.16)/.12)**2, 0, 1)); k.m.parts[S.mat][-1] = (g[0], g[1], g[2]*(t*(1-.30*np.clip(1-np.abs(np.sin(w*2.5+k.no))*7-np.clip((.30+.06*k.no-hz)/.16, 0, 9), 0, 1)))[..., None]*(1+(np.where(hz > .315+.022*np.sin(2*w+k.no)+.010*np.sin(5*w), 1., 0.))[..., None]*(np.array(((.50, .44, .40), (1.28, 1.30, 1.26), (.46, .42, .44), (.60, .62, .64))[k.no])-1)), g[3])      # finger rings, a sooty foot, the scorch of the kiln on one side, what ran down it, and its shoulder dipped in slip to an uneven line
    if band:                                              # slip put on with a brush as the jar turned: two lines that waver and a row of strokes between
        P = lambda a, h: at+(math.cos(a)*(R(h)+.0012), math.sin(a)*(R(h)+.0012), h)
        for h, w_, v in ((band[0]-.012, .012, 1), (band[1]+.012, .0075, 4)):
            G = np.array([[P(a, h+s*w_*(.62+.38*math.sin(2*a+v))/2+.0035*math.sin(3*a+v)) for a in A] for s in (-1, 1)]); k.m.grid(S.mat, G, np.array([[(.1+a*.13/2, S.v('clay', q)) for a in A] for q in (.3, .5)]), k.tone(np.array(band[2])), True)
        for i in range(13): a = i*math.tau/13+.04*chance(i, 3); o = np.array((math.cos(a), math.sin(a), 0)); k.ribbon([P(a-.13, band[0]+.008), P(a-.02, (band[0]+band[1])/2+.008*(chance(i, 4)-.5)), P(a+.12, band[1]-.004+.006*chance(i, 5))], [.0055, .0085, .0025], o, 'clay', band[2])
    if k.arg:
        for i in range(3): a = i*math.tau/3+.5; k.round([(math.cos(a)*.135, -.16+math.sin(a)*.135, 0), (math.cos(a+.25)*.105, -.16+math.sin(a+.25)*.105, .11), (math.cos(a+.45)*.112, -.16+math.sin(a+.45)*.112, .20)], [.014, .013, .010], 'beam1', 6)
        k.ring((0, -.16, .105), .100, .014, 'braid', 14); k.wind((0, -.16, z+.408), .0625, 2, .0062, 1., tail=False); shells(k, .02, -.16-.074, z+.408, 3, .034)
    elif k.poo: k.wind((0, -.16, .050), .080, 3, .0175, 1., seg=14); k.wind((0, -.16, z+.408), .0625, 3, .0062, 1.)
    else:
        for i in range(4):
            a = i*math.tau/4+math.pi/4; p = lambda r, q: (math.cos(a)*r, -.16+math.sin(a)*r, q)
            if k.imp: k.bar(p(.110, 0), p(.110, .15), .034, .034, None, up=(math.cos(a), math.sin(a), 0), ends=(False, True)); k.bar(p(.110, .055), p(.0, .055), .026, .034, ends=(False, False))
            else: k.round([p(.135, .004), p(.108, .05), p(.098, .10), p(.116, .16)], [.011, .009, .009, .007], 'strap', 6, cap='strap')
        if k.dun: k.ring((0, -.16, .098), .096, .009, 'strap', 14); k.ring((0, -.16, .05), .108, .006, 'strap', 14)
        for s in (-1, 1): Q = [(.121, .236), (.133, .252), (.146, .280), (.154, .312), (.154, .344), (.146, .372), (.130, .392), (.108, .403), (.090, .409), (.070, .408), (.052, .404)]; k.round([(s*a, -.16, z+b) for a, b in Q], [.020, .0155, .0120, .0108, .0104, .0104, .0108, .0118, .0135, .017, .022], 'clay', 8, tint, (False, False), squash=1.25); k.turned((s*.112, -.16, z+.225), (s*.8, 0, .5), [(0, .031, .8), (.010, .027), (.017, .017)], 'clay', 9, tint, (False, True), grain=False); k.turned((s*.054, -.16, z+.404), (s, 0, .1), [(0, .026, .8), (.010, .023), (.016, .014)], 'clay', 9, tint, (False, True), grain=False)      # pulled handles, thumbed on at both ends


@shape('small crate', 'Crate', 'store', (.40, .30, .30), tried='the held crate is 0.65 x 0.45', rooms='a shop, a cellar, a workshop, a quay', wall=False, stand=False)
def _(k): crate(k, 0, -.15, 0, .39, .29, .30)


def crate(k, cx, cy, z, W, D, H, top=True):
    """A packing case: boards on battens, or a hamper of cane between poles."""
    x, y = W/2, D/2; h = H
    if k.arg:
        k.slab(cx-x+.010, cx+x-.010, cy-y+.010, cy+y-.010, z+.012, z+h-.012, 'cane', 'cane', 1., 'b', edgecol=1.)
        for a in (-1, 1):
            for b in (-1, 1): k.round([(cx+a*(x-.012), cy+b*(y-.012), z), (cx+a*(x-.012), cy+b*(y-.012), z+h)], .012, 'beam1' if a*b > 0 else 'beam0', 6)
            for q in (z+.035, z+h-.022):
                k.round([(cx-x, cy+a*(y-.008), q), (cx+x, cy+a*(y-.008), q)], .010, 'beam0', 6); k.round([(cx+a*(x-.008), cy-y, q-.012), (cx+a*(x-.008), cy+y, q-.012)], .010, 'beam1', 6)
                [k.tie((cx+a*(x-.012), cy+b*(y-.012), q-.006), (0, 0, 1), .030, .030, 3, .004) for b in (-1, 1)]
        k.rope([(cx-x*.35, cy-y+.004, z+.05), (cx-x*.35, cy-y-.004, z+h-.02), (cx-x*.35, cy-y+.01, z+h-.006), (cx-x*.35, cy+y-.02, z+h-.008)], .005); k.rope([(cx+x*.35, cy-y+.004, z+.05), (cx+x*.35, cy-y-.004, z+h-.02), (cx+x*.35, cy-y+.01, z+h-.006), (cx+x*.35, cy+y-.02, z+h-.008)], .005)
    else:
        n = 3 if H > .24 else 2; q = np.linspace(z+.012, z+h-.018, n+1); t = .012; g = .004 if not k.poo else .010; col = k.pick(0, 1., 1., 1.)
        for i in range(n):
            r = 'paint' if (k.poo and chance(k.n, i) > .6) or (k.dun and i == n//2) else None
            for s in (-1, 1): k.board(cx-x+.004, cx+x-.004, *sorted((cy+s*(y-.006), cy+s*(y-.006-t))), q[i]+g/2, q[i+1]-g/2, r, col); k.board(*sorted((cx+s*(x-.006), cx+s*(x-.006-t))), cy-y+.010, cy+y-.010, q[i]+g/2, q[i+1]-g/2, None, col, ends=(False, False))
        for a in (-1, 1):
            for b in (-1, 1):
                k.board(*sorted((cx+a*x, cx+a*(x-.045))), *sorted((cy+b*y, cy+b*(y-.010))), z, z+h-.016, ends=(False, False)); 
                if b < 0: [k.pin((cx+a*(x-.022), cy+b*y, w), (0, b, 0), .0045, 'strap' if not k.imp else 'strap', sides=5) for w in (z+.05, z+h-.06)]
        m = 3; w = np.linspace(cy-y, cy+y, m+1)
        for i in range(m): k.board(cx-x, cx+x, w[i]+g/2, w[i+1]-g/2, z+h-.016, z+h-.001*(i % 2), None if not k.dun else 'paint', col)
        if k.poo: k.rope([(cx+x*.3, cy-y-.002, z+.02), (cx+x*.3, cy-y-.004, z+h-.004), (cx+x*.32, cy-y+.01, z+h+.004), (cx+x*.28, cy+y-.01, z+h+.004), (cx+x*.28, cy+y+.004, z+h*.6)], .006)
        if k.dun: [k.board(cx+a*(x-.05)-.012, cx+a*(x-.05)+.012, cy-y-.002, cy-y+.004, z+.02, z+h-.02, 'strap', arris=.001, ends=(False, False)) for a in (-1, 1)]
    k.solid(cx-x, cx+x, cy-y, cy+y, z, z+h)
    if top: k.top(cx-x+.01, cx+x-.01, cy-y+.01, cy+y-.01, z+h, ('stores', 'for sale'))


@shape('small firewood stack', 'Firewood', 'store', (.50, .35, .44), tried='the held stacks are 1.0 and 0.62 wide', rooms='beside a hearth or an oven, a smokehouse, a potter', stand=False)
def _(k):
    W, D = .50, .34; x = W/2-.016
    for s in (-1, 1):
        for y in (-D+.05, -.05): k.round([(s*x, y, 0), (s*(x+.0), y, .24), (s*(x+.002), y, .43)], [.016, .014, .011], 'beam1', 6) if not k.dun and not k.imp else k.board(s*x-.014, s*x+.014, y-.014, y+.014, 0, .42)
        (k.rail((s*x, -D+.03, .05), (s*x, -.02, .05), .024))
        if k.arg or k.poo: [k.tie((s*x, y, .05), (0, 0, 1), .034, .034, 3, .0045) for y in (-D+.05,)]
        elif k.dun: k.pin((s*x, -D+.034, .39), (0, -1, 0), .010, 'strap', sides=6)
    for y in (-D+.07, -.07): k.rail((-x, y, .035), (x, y, .035), .026, ends=(False, False))
    z = .058; i = ord(k.make[0]) % 7; row = 0; S = k.S; dye = np.array((1., 1., 1.) if not k.dun else (.80, 1.15, 1.10))      # kindling is not the red wood the rack is made of
    while z < .36:
        r = .040; n = 5 if row % 2 == 0 else 4
        for j in range(n):
            q = r*(.88+.26*chance(i, 5, row)); a = (j-(n-1)/2)*.087+(chance(i, 2)-.5)*.010; s = (chance(i, 8)-.5)*.05; c = z+q*.9; yaw = (chance(i, 6)-.5)*.03; kind = (0, 1, 2, 1, 0, 2, 0)[(i*3+row) % 7]; turn = chance(i, 11)*math.tau if kind == 0 else (.0, math.pi, .5)[i % 3]+(chance(i, 12)-.5)*.5
            arc = {0: math.tau, 1: math.pi, 2: math.pi*.55}[kind]; m = {0: 12, 1: 7, 2: 4}[kind]; T = np.linspace(0, arc, m+1); size = {0: 1., 1: 1.12, 2: 1.55}[kind]; bark = np.array([(math.cos(t), math.sin(t)) for t in T])*size*(1+.09*np.array([math.sin(2*t+i)+.5*math.sin(5*t+2*i) for t in T]))[:, None]      # a round, a half or a quarter of a log
            if kind == 0: bark[-1] = bark[0]
            heart = np.zeros(2); mid = (np.vstack((bark, heart)).max(0)+np.vstack((bark, heart)).min(0))/2; rot = np.array([(math.cos(turn), math.sin(turn)), (-math.sin(turn), math.cos(turn))]); bark = (bark-mid) @ rot; heart = (heart-mid) @ rot
            at = lambda uv, e, y_: np.array([(a+e+u*q, y_, c+w*q) for u, w in np.atleast_2d(uv)]); yf, yb = -D+.015+s*.6, -.015+s*.3; F, B = at(bark, -yaw, yf), at(bark, yaw, yb); u0 = chance(i, 31); wood = k.tone(dye, .16); v = np.linspace(.04, .96, len(bark)) if kind else 1-np.abs(np.linspace(-1, 1, len(bark)))
            k.m.grid(S.mat, np.array([F, B]), np.array([[(u0+g*.32/S.metres, S.v('beam1', w)) for w in v] for g in (0, 1)]), wood*(.66, .60, .56), True, flip=True)      # its bark
            if kind:                                      # the split faces, pale and straight in the grain
                hf, hb = at(heart, -yaw, yf)[0], at(heart, yaw, yb)[0]
                for p, p_, h, h_ in ((F[-1], B[-1], hf, hb), (hf, hb, F[0], B[0])): k.m.quad(S.mat, p_, h_, h, p, [(u0+.16, S.v('board0', .2)), (u0+.16, S.v('board0', .4)), (u0, S.v('board0', .4)), (u0, S.v('board0', .2))], wood*(1.1, 1.02, .92))
            fr = np.array((0, -1., 0)); o = at(heart, -yaw, yf)[0]; uc = (math.floor(chance(i, 9)*16)+.5)/16; tall = S.tall('end')/2*.94; ring = lambda g: o+(F-o)*g      # its cut end: bark, pale sapwood, darker heart, a ring or two, a check
            uv = lambda P: np.column_stack((uc+(P-o)[:, 0]/(size*q*1.15)*tall/S.metres, S.v('end', .5)+(P-o)[:, 2]/(size*q*1.15)*tall/S.metres)); K_ = [(1., .30), (.90, .34), (.875, 1.22), (.46, .84), (.0, .66)]
            G = np.array([ring(g) for g, _ in K_]); k.m.grid(S.mat, G, np.array([uv(g) for g in G]), np.array([[(t*(1-.05*(h % 2)),)*3 for h in range(len(F))] for _, t in K_])*wood*(1.12, 1.0, .84), False)
            t = T[len(T)//3]; w = F[len(T)//3]-o; k.m.quad(S.mat, *(o+fr*.0008+p for p in (np.zeros(3), w*.86+np.cross(w, fr)*.035, w*.88, w*.86-np.cross(w, fr)*.035)), [(uc, S.v('end', .5))]*4, .10) if i % 2 else None; i += 1
        z += .070; row += 1


@shape('narrow chest of drawers', 'Drawers', 'shelf', (.80, .42, .82), tried='the held chest of drawers is 1.27 wide', rooms='a bedroom, a shop\'s back wall')
def _(k):
    W, D, H = .80, .375, .82; a, b, y, z0 = case(k, W, D, H, goods=('household', 'offerings'), fits='a lamp, a bowl, folded clothes'); Z = [z0+.034, .32, .54, H-.058]
    for i in range(3):
        if i: k.rail((a, y+.018, Z[i]-.0), (b, y+.018, Z[i]), .022, ends=(False, False))
        lo, hi = Z[i]+(.012 if i else 0), Z[i+1]-(.012 if i < 2 else 0)
        if k.poo and i == 1: k.deck(a, (a+b)/2, y+.02, -.02, lo+.012, .012, ('household',), 'a folded cloth', front=False, ends=(False, False)); drawer(k, (a+b)/2, b, lo, hi, y, 1); k.board((a+b)/2-.008, (a+b)/2+.008, y+.02, -.02, lo, hi, ends=(False, False)); k.sheet((a, y+.02, hi), ((a+b)/2, y+.02, hi), ((a+b)/2, -.02, hi), (a, -.02, hi), 'board0', .6) if 0 else None
        elif i == 2: drawer(k, a, 0, lo, hi, y, 1); drawer(k, 0, b, lo, hi, y, 1, .022)
        else: drawer(k, a, b, lo, hi, y, 2)


@shape('narrow low cupboard', 'LowCupboard', 'shelf', (.80, .45, .82), tried='the Saxhleel low cupboard is 1.97 wide and a household chest opens: a player expects something in it', rooms='any home, in the place of a chest; a kitchen, a shrine\'s store')
def _(k):
    W, D, H = .80, .43, .82; a, b, y, z0 = case(k, W, D, H, goods=('household', 'kitchen', 'offerings'), fits='a jug and bowls, a lamp'); lo, hi = z0+.034, H-.058
    if k.dun or k.imp: k.board(-.016, .016, y+.002, y+.02, lo, hi, ends=(False, False)); door(k, a, -.014, lo, hi, y+.006, -1); door(k, .014, b, lo, hi, y+.006, 1)
    else: door(k, a, 0, lo, hi, y+.006, -1); door(k, 0, b, lo, hi, y+.006, 1)
