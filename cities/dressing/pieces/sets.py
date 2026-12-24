"""Fixed sets: what a trade hangs on its wall and nobody carries off."""
import numpy as np
from register import shape


def pegrail(k, W, z, h=.09, pegs=4, L=.07, t=.022, inset=.09, board=None):
    """A rail on a wall with pegs in it; gives the place where each peg holds."""
    if k.arg:
        k.round([(-W/2, -.021, z), (0, -.022, z+.003), (W/2, -.021, z)], .021, 'beam1', 7); 
        for x in (-W/2+.05, W/2-.05): k.tie((x, -.021, z), (1, 0, 0), .040, .040, 4, .0045)
        y = -.038
    elif k.poo: k.board(-W/2, W/2-.015, -t, 0, z-h/2, z+h/2-.006, 'board1'); y = -t
    else:
        k.board(-W/2, W/2, -t, 0, z-h/2, z+h/2, board); y = -t
        if k.imp: k.board(-W/2+.004, W/2-.004, -t-.006, -t+.002, z+h/2-.022, z+h/2-.006)
        for x in (-W/2+.03, W/2-.03): k.pin((x, y, z), (0, -1, 0), .007 if k.imp else .010)
    X = np.linspace(-W/2+inset, W/2-inset, pegs)
    return [k.hook((x, y, z-.004), (0, -1, 0), L, .0085) for x in X]


@shape('rope coils on a rail', 'RopeRail', 'hung', (1.00, .17, .66), tried='the held rope coil lies on the floor and is one coil; no rail of rope is held', rooms='a rope seller, a boat builder, a ship\'s store, a quay shed', hang=1.05, stand=False)
def _(k):
    P = pegrail(k, .95, .585, pegs=4, L=.095); cols = [(1., .98, .92), (.80, .74, .62), (1., .95, .85), (.66, .60, .52)]
    for i, (p, R, r, n) in enumerate(zip(P, (.095, .125, .075, .11), (.0085, .011, .006, .009), (3, 3, 4, 3))):
        k.coil((p[0], p[1]+.012, p[2]-.004), (0, -1, 0), R, r, cols[(i+ord(k.make[0])) % 4], n, seg=14)
        q = np.array(p)+(R*.45, -.004, -R*2.0); k.rope([q+(0, .006, .05), q, q+(.012, -.006, -.05), q+(.004, .0, -.115)], r, cols[(i+ord(k.make[0])) % 4], 4)


def spool(k, p, axis, L, r, col, wood='beam0'):
    """A spool: two flanges and thread wound between them."""
    p = np.asarray(p, float); f = np.asarray(axis, float)
    for t in (0, L-.010): k.turned(p+f*t, f, [(0, r*1.22), (.010, r*1.22)], wood, 8)
    k.turned(p+f*.008, f, [(0, r*.95), (L*.30, r*1.04), (L*.62, r*1.02), (L-.016, r*.95)], 'bark', 9, col, (False, False), grain=False)


@shape('spools of twine on a rail', 'TwineSpools', 'hung', (.70, .12, .36), tried='no spool or twine is held', rooms='a weaver, a net maker, a cobbler, a seller of cloth or cord', hang=1.20, stand=False)
def _(k):
    W = .68
    for x in (-W/2+.02, W/2-.02):
        if k.arg: k.round([(x, -.022, 0), (x, -.022, .35)], .016, 'beam1', 6)
        else: k.board(x-.018, x+.018, -.100, 0, .0, .345, None if not k.dun else 'paint')
    for j, z in enumerate((.09, .25)):
        y = -.060 if not k.arg else -.058; k.round([(-W/2+.022, y, z), (W/2-.022, y, z)], .007, 'beam0' if not k.dun else 'strap', 6, caps=(False, False))
        if k.arg: [k.round([(x, -.02, z-.006), (x, y-.012, z-.004)], .009, 'beam0', 5) for x in (-W/2+.02, W/2-.02)]; [k.tie((x, -.022, z), (0, 0, 1), .034, .034, 2, .004) for x in (-W/2+.02, W/2-.02)]
        x = -W/2+.052
        for i in range(5):
            L = .085+.025*((i*7+j*3) % 3)/2; r = .026+.010*((i*5+j) % 3)/2
            if x+L < W/2-.045: spool(k, (x, y, z), (1, 0, 0), L, r, (np.array(k.dye[(i+j*2) % 5])*1.1).clip(0, 1)); x += L+.018
        if j: k.rope([(x-.06, y-.034, z), (x-.055, y-.044, z-.05), (x-.062, y-.040, z-.12), (x-.05, y-.036, z-.17)], .0022, k.dye[4 % 5], 3)
    if not k.arg: k.board(-W/2+.03, W/2-.03, -.016, 0, .28 if 0 else .325, .345)


@shape('shelf of folded cloth', 'ClothShelf', 'hung', (.80, .33, .66), tried='held folded cloth is one piece on a floor; no shelf of it is held', rooms='a seller of cloth, a weaver, a dyer, a home with a good store', hang=1.05, stand=False)
def _(k):
    W, D = .80, .30; Z = (.10, .42)
    for x in (-W/2+.018, W/2-.018):
        if k.arg or k.poo: k.round([(x, -.022, 0), (x+.002, -.022, .62)], .016, 'beam1', 6); k.round([(x, -D+.02, .08), (x, -D+.022, .50)], .013, 'beam0', 6); [k.rail((x, -.02, z-.03), (x, -D+.01, z-.03), .024) for z in Z]; k.rope([(x, -D+.02, .49), (x, -.12, .56), (x, -.03, .615)], .005)
        else: k.plate([(0, 0), (-.05, 0), (-D+.01, .07), (-D+.01, .46), (-D+.06, .50), (-.13, .56), (-.08, .64), (0, .65)], x-.012, x+.012, 'paint' if k.dun else None)
    n = 0
    for j, z in enumerate(Z):
        k.deck(-W/2+.02, W/2-.02, -D+.012, -.004, z, .020, keep=False, ends=(False, False), bear=False)
        X = np.linspace(-W/2+.045, W/2-.045, 4)
        for i in range(3):
            h = z+.001; top = 2+((i*2+j) % 3 > 0)
            for q in range(top): t = .038+.018*((i+q+j) % 2); h = k.folds(X[i]+.008, X[i+1]-.008, -D+.030+.012*((i+q) % 2), -.018, h, t, k.dye[(i*2+q+j*3) % 5], 2); n += 1


@shape('rack of cloth bolts', 'BoltRack', 'store', (.92, .46, 1.50), tried='the held cloth rack is 0.88 wide and shows two hides', rooms='a seller of cloth, a weaver, a dyer', stand=[0., -.95])
def _(k):
    W, H = .90, 1.48; x = W/2-.025; back = lambda z: -.03; foot = lambda z: -.36+.30*(z/H)
    for s in (-1, 1):
        k.upright(s*x, -.032, 0, H, .042); 
        if k.arg or k.poo: k.round([(s*x, -.385, 0), (s*x, -.24, .62), (s*x, -.062, 1.40)], [.020, .019, .016], 'beam1', 6)
        else: k.bar((s*x, -.372, 0), (s*x, -.055, 1.42), .040, .036, None, up=(0, 1, 0))
        k.rail((s*x, -.350, .10), (s*x, -.03, .10), .030, ends=(False, False)); k.joint((s*x, -.062, 1.36), (0, -1, 0), (0, 0, 1), .044)
    k.rail((-x, -.036, H-.04), (x, -.036, H-.04), .030, ends=(False, False)); k.rail((-x, -.350, .10), (x, -.350, .10), .030, ends=(False, False))
    for i, z in enumerate((.20, .50, .80, 1.10)):
        t = z/1.42; y = -.372+.317*t-.055; r = (.070, .060, .066, .052)[i]; L = (.37, .34, .36, .33)[i]; dx = (.01, -.03, .02, -.01)[i]; col = k.dye[(i*2+1) % 5]
        for s in (-1, 1):
            if k.arg: k.hook((s*x, y+.045, z-r*.2), (0, -1, 0), .085, .010)
            elif k.imp or k.poo: k.board(s*x-.013, s*x+.013, y-.045, y+.045, z-.034, z-.012); 
            else: k.hook((s*x, y+.040, z-.012), (0, -1, 0), .085, .011)
        k.round([(-W/2+.0, y, z), (W/2-.0, y, z)], .012, 'beam0', 6); k.bolt((-L+dx, y, z+.001), (L+dx, y, z+.001), r, col, 10, False)
        if i in (1, 3): d = .20 if i == 1 else .17; k.hang((-L+dx+.004, y-r+.002, z), (L+dx-.004, y-r+.002, z), d, 'cloth', np.array(col)*1.03, 3, .007, seed=i+2, rows=3)


@shape('chart board', 'ChartBoard', 'top', (.82, .56, .12), tried='no chart lies open in any held piece but a Nordic war table', rooms='on a table: a captain, a boat builder, a scholar, a scout', wall=False, stand=False, note='stands on a table; its foot is the table\'s top')
def _(k):
    from pieces.narrow import coast
    W, D, t = .80, .56, .022; k.solid(-W/2, W/2, -D, 0, 0, t+.02); k.deck(-W/2+.012, W/2-.012, -D+.012, -.012, t, t-.002, keep=False, front=False, bear=False)
    for a, b in (((-W/2, -.012), (W/2, -.012)), ((-W/2+.012, -D+.024), (-W/2+.012, -.024)), ((W/2-.012, -D+.024), (W/2-.012, -.024)), ((-W/2, -D+.012), (W/2, -D+.012))): k.rail((*a, .020), (*b, .020), .024, .038)
    for x in (-W/2+.012, W/2-.012):
        for y in (-.012, -D+.012): k.joint((x, y, .022), (0, 0, 1), (0, 1, 0), .030) if k.arg or k.poo else k.pin((x, y, .039), (0, 0, 1), .005)
    k.rail((-W/2+.02, -D+.095, .020), (W/2-.02, -D+.095, .020), .016, .030, ends=(False, False))
    F = lambda P, d=0.: [(x, y, t+.003+d) for x, y in P]; n = (0, 0, 1); sea, soil, ink = ((.86, .80, .62), (.60, .52, .34), (.26, .19, .14)) if not k.dun else ((.82, .70, .50), (.44, .20, .15), (.24, .12, .10))
    G = []; X = np.linspace(-.335, .335, 9)
    for q in (0, 1): G.append([(x, (-.445, -.045)[q]+.006*np.sin(7*x+q), t+.003+.010*max(0, abs(x)-.27)/.065*(1.4 if x > 0 else .6)) for x in X])
    v = lambda q: k.S.v('cloth', q); k.m.grid(k.S.mat, np.array(G), np.array([[(x/2, v(q)) for x in X] for q in (.02, .98)]), k.tone(sea), True)
    for s, c, a, b in ((2, (-.08, -.23), .17, .13), (5, (.19, -.13), .06, .045), (8, (.17, -.34), .09, .05)): L = coast(s, *c, a, b, 24); m = L.mean(0); k.patch(F(m+(L-m)*1.05, .0012), n, 'cloth', ink); k.patch(F(L, .0024), n, 'cloth', soil)
    k.ribbon(F([(-.03, -.12), (-.07, -.19), (-.05, -.25), (-.10, -.32)], .0036), .006, n, 'cloth', (.40, .50, .50)); k.ribbon(F([(.06, -.40), (.10, -.26), (.04, -.20), (.12, -.10), (.19, -.13)], .004), .0028, n, 'cloth', (.62, .20, .14))
    for i, (x, y) in enumerate(((-.29, -.40), (.29, -.39), (.28, -.075), (-.28, -.08))):
        z = t+.005
        if k.arg: k.turned((x, y, z), n, [(0, .020), (.010, .027), (.024, .020), (.032, .006)], 'shell' if i % 2 else 'bone', 8, cap=(False, True), grain=False)
        elif k.imp or k.dun: k.turned((x, y, z), n, [(0, .024), (.004, .025), (.020, .018), (.024, .008), (.032, .010), (.038, .004)], 'strap', 9, cap=(False, True), grain=False)
        else: k.turned((x, y, z), n, [(0, .020), (.012, .028), (.026, .018), (.030, .005)], 'clay', 7, (.60, .62, .64), (False, True), grain=False)
    k.bolt((-.31, -D+.052, t+.027), (.27, -D+.052, t+.027), .026, sea, 9, False); k.tie((-.12, -D+.052, t+.027), (1, 0, 0), .044, .044, 2, .003, col=k.dye[0]); k.tie((.11, -D+.052, t+.027), (1, 0, 0), .044, .044, 2, .003, col=k.dye[0])


@shape('spice stand', 'SpiceStand', 'shelf', (.80, .46, 1.0), tried='the apothecary\'s cabinet of Gideon is 1.26 wide and 0.72 deep', rooms='a shop, a kitchen, a herbalist, a market stall')
def _(k):
    from pieces.shelves import shells
    W, D = .80, .46; S = [(.46, -.45, -.30), (.68, -.32, -.16), (.90, -.18, -.02)]; x = W/2-.024
    for s in (-1, 1):
        k.upright(s*x, -.425, 0, .50, .040, (0, -1)); k.upright(s*x, -.030, 0, .99, .040)
        for a, b in (((-.425, .12), (-.03, .12)), ((-.425, .425), (-.03, .425))): k.rail((s*x, a[0], a[1]), (s*x, b[0], b[1]), .028, ends=(False, False))
        if k.arg or k.poo: k.round([(s*x, -.452, .470), (s*x, -.310, .705), (s*x, -.172, .930), (s*x, -.034, .945)], .013, 'beam1', 6)
        else: k.plate([(-.44, .435), (-.44, .50), (-.315, .52), (-.30, .70), (-.18, .73), (-.165, .93), (-.03, .95), (-.03, .435)], s*x-.010, s*x+.010, 'paint' if k.dun else None)
        k.joint((s*x, -.445, .425), (0, -1, 0), (0, 0, 1), .040)
    for i, (z, a, b) in enumerate(S):
        k.deck(-x+.012, x-.012, a, b, z, .020, ('kitchen', 'for sale'), 'small pots and bowls to 0.13 across, one to a bay', ends=(False, False), bear=False); n = 5
        for j in range(1, n): q = -x+2*x*j/n; k.board(q-.005, q+.005, a+.018, b, z, z+.045, None if not k.dun else 'paint', ends=(True, False)) if not k.arg else k.round([(q, a+.010, z+.034), (q, b, z+.034)], .006, 'beam0', 5, caps=(True, False))
        k.rail((-x, a+.010, z+.034), (x, a+.010, z+.034), .014, .020, ends=(False, False)); k.sheet((-x, b-.002, z), (x, b-.002, z), (x, b-.002, z+.19 if i < 2 else z+.085), (-x, b-.002, z+.19 if i < 2 else z+.085), k.pick('cane', 'board1', 'board1', 'board0'), .8)
    k.deck(-x+.01, x-.01, -.43, -.02, .145, .020, ('stores', 'for sale'), 'a sack or two baskets 0.30 across', bear=False)
    if k.arg: shells(k, -.30, -.44, .44, 3); shells(k, .29, -.44, .44, 2)


@shape('net and snare rail', 'NetRail', 'hung', (1.00, .19, .95), tried='the held net hangs 2 m wide, and no snare is held', rooms='a hunter, a fisher, a net maker, a quay shed', hang=.95, stand=False)
def _(k):
    P = pegrail(k, 1.0, .885, pegs=5, L=.095); q = lambda i, dz=0., dy=.010: (P[i][0], P[i][1]+dy, P[i][2]+dz)
    foot = k.net(q(0, -.004), q(1, -.004), .62, 7, 9, .0024, (.92, .88, .76), gather=.62, sag=.05); k.rope(foot, .004, 1., 4)
    for f in foot[::2]: k.turned(f, (0, 0, 1), [(-.018, .008), (-.008, .019), (.008, .019), (.018, .008)], k.pick('beam0', 'beam0', 'beam0', 'beam1'), 7)
    for i in (2, 3):                                     # snares: a running loop, a toggle, a peg to drive in
        for j in range(3): R = .055+.014*j; c = np.array(q(i, -R-.09-.05*j, .008-.012*j)); A = np.linspace(.15, 2*np.pi-.15, 15); k.rope([q(i, 0, .008-.012*j)]+[c+(R*np.sin(a), .004*np.sin(2*a), R*np.cos(a)) for a in A]+[c+(0, 0, R+.02)], .0028, k.dye[4] if j % 2 else 1., 3, False); k.round([c+(-.022, -.004, R+.02), c+(.022, -.004, R+.024)], .0055, k.pick('bone', 'beam0', 'beam0', 'beam1'), 5)
    k.coil((q(4)[0], q(4)[1], q(4)[2]-.003), (0, -1, 0), .085, .006, 1., 3, seg=13)
    for i in range(3): x = P[4][0]+.028*(i-1); k.round([(x, P[4][1]+.018, P[4][2]-.02), (x+.01*(i-1), P[4][1]+.016, P[4][2]-.32-.03*i)], [.008, .006], 'beam0', 5)


# Worn outlines: where a tool hangs, the board has kept its own colour. (handle, head) rings in metres about the tool's middle.
def hafted(L, head): return [[(-.013, -L/2), (.013, -L/2), (.011, L/2-.02), (-.011, L/2-.02)], head]


TOOLS = dict(
    saw=[[(-.19, -.05), (.13, -.085), (.13, .02), (-.19, -.005)], [(.12, -.09), (.20, -.07), (.215, .01), (.19, .045), (.12, .03)]],
    mallet=hafted(.30, [(-.065, .09), (.065, .09), (.058, .165), (-.058, .165)]), hammer=hafted(.30, [(-.075, .115), (.055, .108), (.085, .125), (.055, .148), (-.075, .150)]),
    axe=hafted(.38, [(-.02, .10), (.085, .07), (.10, .125), (.085, .185), (-.02, .165)]), adze=hafted(.36, [(-.03, .135), (.09, .09), (.115, .098), (.04, .175), (-.03, .172)]),
    chisel=[[(-.011, -.11), (.011, -.11), (.009, .02), (-.009, .02)], [(-.014, .02), (.014, .02), (.012, .11), (-.012, .11)]], knife=[[(-.010, -.10), (.004, -.12), (.013, -.09), (.012, .02), (-.010, .02)], [(-.012, .02), (.012, .02), (.012, .10), (-.012, .10)]],
    plane=[[(-.12, -.03), (.12, -.03), (.12, .025), (-.12, .025)], [(.02, .025), (.07, .025), (.05, .07), (.03, .07)]], pick=hafted(.40, [(-.16, .10), (-.05, .15), (.05, .15), (.16, .10), (.05, .19), (-.05, .19)]),
    trowel=[[(0, -.14), (.045, -.02), (-.045, -.02)], [(-.010, -.02), (.010, -.02), (.014, .10), (-.014, .10)]], tongs=[[(-.03, -.20), (-.015, -.20), (.012, .05), (-.012, .05)], [(.03, -.20), (.015, -.20), (-.012, .05), (.025, .16), (.012, .17), (-.004, .10), (-.012, .17), (-.025, .16)]],
    shears=[[(-.05, -.13), (-.03, -.13), (.012, .02), (-.010, .02)], [(.05, -.13), (.03, -.13), (-.010, .02), (-.012, .14), (.012, .14), (.012, .02)]], awl=[[(-.004, -.08), (.004, -.08), (.004, .0), (-.004, .0)], [(-.013, .0), (.013, .0), (.010, .055), (-.010, .055)]],
    last=[[(-.035, -.13), (.025, -.13), (.040, -.02), (.028, .06), (-.028, .06), (-.030, -.02)], [(-.020, .06), (.020, .06), (.018, .12), (-.018, .12)]], paddle=[[(-.05, -.16), (.05, -.16), (.055, 0), (.02, .03), (-.02, .03), (-.055, 0)], [(-.013, .02), (.013, .02), (.013, .14), (-.013, .14)]],
    rib=[[(-.05, -.02), (0, -.045), (.05, -.02), (.05, .015), (0, .03), (-.05, .015)], []], wire=[[(-.13, -.006), (.13, -.006), (.13, .006), (-.13, .006)], []], needle=[[(0, -.14), (.018, -.09), (.018, .10), (-.018, .10), (-.018, -.09)], []], gauge=[[(-.05, -.03), (.05, -.03), (.05, .03), (-.05, .03)], []], stick=[[(-.007, -.13), (.007, -.13), (.009, .12), (-.009, .12)], []])
BOARDS = {"joiner's": [('saw', -.16, .50), ('plane', .24, .48), ('mallet', -.29, .20), ('chisel', -.13, .20), ('chisel', -.05, .20), ('chisel', .03, .20), ('adze', .20, .19)],
          "mason's": [('pick', -.19, .30), ('hammer', .08, .405), ('chisel', .01, .15), ('chisel', .09, .13), ('trowel', .28, .18), ('trowel', .28, .44)],
          "cobbler's": [('last', -.29, .33), ('last', -.18, .33), ('hammer', -.02, .30), ('shears', .13, .30), ('awl', -.30, .11), ('awl', -.24, .11), ('awl', -.18, .11), ('knife', .26, .36), ('knife', .31, .16)],
          "smith's": [('tongs', -.32, .28), ('tongs', -.23, .28), ('hammer', -.07, .30), ('hammer', .13, .30), ('chisel', .27, .37), ('chisel', .32, .37), ('chisel', .28, .13)],
          "potter's": [('paddle', -.26, .30), ('paddle', -.12, .30), ('rib', .03, .41), ('rib', .03, .31), ('wire', .22, .43), ('stick', .13, .22), ('stick', .18, .22), ('stick', .23, .22), ('knife', .31, .24), ('rib', .02, .19)],
          "netmaker's": [('needle', -.30, .31), ('needle', -.23, .31), ('needle', -.16, .31), ('gauge', -.02, .42), ('gauge', -.02, .32), ('knife', .11, .33), ('awl', .19, .37), ('shears', .29, .32), ('gauge', -.03, .21)]}


for who_, tools_ in BOARDS.items():
    def b_(k, tools=tools_):
        W, H = .84, .60; k.panel(-W/2, W/2, 0, H, -.024 if not k.arg else -.018, .014, w=.034, bat=.045, row=k.pick('board0', 'paint', 'paint', None), col=k.pick((.86, .80, .74), 1., 1., 1.)); y = -.0255+(.012 if k.arg else .0); f = k.pick((.74, .62, .42), (.78, .70, .52), (.62, .38, .20), (.70, .68, .60))      # each tool's place is painted on the board
        y = {'arg': -.0085, 'imp': -.0145, 'dun': -.0145, 'poo': -.0275}[k.make]
        for w, x, z in tools:
            hang = max(p[1] for r in TOOLS[w] for p in r); wide = max(abs(p[0]) for r in TOOLS[w] for p in r)
            for i, r in enumerate(TOOLS[w]):
                if r:                                    # the ghost of the tool in the wood, and the thin line painted round it
                    k.patch([(x+a, y-.0006*(i+1), z+b) for a, b in r], (0, -1, 0), k.pick('board1', 'board1', 'board1', 'board0'), k.pick(.50, .82, .95, .55))
                    line = [np.array((x+a, y-.0020-.0004*i, z+b)) for a, b in r]; mid = (line[0]+line[1])/2; k.ribbon([mid, *line[1:], line[0], mid], .0052, (0, -1, 0), 'cloth', np.array(f))
            pegs = [(x, z+hang-.012)] if wide < .05 or w in ('trowel',) else [(x-wide*.55, z+hang*.35), (x+wide*.55, z+hang*.35)] if w in ('saw', 'plane', 'wire', 'rib', 'gauge') else [(x-.024, z+hang*.52), (x+.024, z+hang*.52)]
            for a, b in pegs: k.hook((a, y, b), (0, -1, 0), .040, .0045)
            k.spot({'rib': 'scraper', 'last': 'wooden last', 'needle': 'netting needle', 'stick': 'modelling stick'}.get(w, w), (x, y-.02, z))
        if k.arg: k.rope([(-W/2+.05, -.02, H+.0), (0, -.006, H+.06), (W/2-.05, -.02, H+.0)], .006); k.pin((0, -.004, H+.058), (0, -1, 0), .010)
        elif k.poo: k.board(-W/2-.0, W/2+.0, -.045, 0, H, H+.018)
        elif k.imp or k.dun: k.board(-W/2-.006, W/2+.006, -.052, 0, H-.002, H+.016, 'paint' if k.dun else None)
    shape(f'{who_} tool board', f'Tools{who_[:-2].title()}', 'hung', (.86, .08, .67), tried='held tool racks are Nordic or weapon racks; the tools themselves are held and go on its hooks', rooms=f'a {who_[:-2]}', hang=1.05, stand=[0., -.65])(b_)
