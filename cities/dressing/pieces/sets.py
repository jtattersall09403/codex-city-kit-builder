"""Fixed sets: what a trade hangs on its wall and nobody carries off."""
import math
import numpy as np
from make import chance
from shapes import shape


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
        X = -W/2+.040+(W-.08)*np.array([(0, .36, .66, 1.), (0, .30, .68, 1.)][(j+ord(k.make[0])) % 2])
        for i in range(3):
            h = z+.001; top = 2+(i*2+j+k.no) % 3
            if (i+2*j+k.no) % 5 == 1 or (i, j) == (k.no % 3, 1):          # one place holds rolls and not a pile: two below, one in the dip between, each with its loose edge
                wide = X[i+1]-X[i]; r = min(.052, wide*.21); m_ = (X[i]+X[i+1])/2
                for q, (a, b) in enumerate(((-1, 0), (1, 0), (0, 1))): x = m_+a*r*1.03; zz = z+.002+r+b*r*1.74; k.bolt((x+.004*q, -D+.022+.010*q, zz), (x, -.024, zz), r*(1-.05*q), k.dye[(i*2+q+j) % 5], 12, core=False); k.ribbon([np.array((x+.004*q+math.cos(b_)*r*g_, -D+.0205+.010*q, zz+math.sin(b_)*r*g_)) for g_, b_ in ((.90-.10*u, .9*u+q+j) for u in range(9))], [.0050]*8+[.002], (0, -1, 0), 'cloth', np.array(k.dye[(i*2+q+j) % 5])*.42)
                continue
            for q in range(top): t = .034+.020*((i+q+j) % 2); h = k.folds(X[i]+.008, X[i+1]-.008, -D+.030+.012*((i+q) % 2), -.018, h, t, k.dye[(i*2+q+j*3) % 5], 2); n += 1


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


PAPER = dict(arg=(.84, .76, .58), imp=(.90, .84, .68), dun=(.84, .72, .54), poo=(.74, .64, .48))


def chart(k, F, n, a, b, seed, lands, lines=True):
    """A drawn chart, 2a by 2b, on a hide or sheet: F(x, y, lift) puts a point of it. Creases, stains and a dark edge in the sheet; washed land with an inked coast, a second line in the water, hills, rivers, soundings, a wind rose. No writing."""
    from pieces.narrow import coast
    paper = np.array(PAPER[k.make]); ink = np.array((.20, .13, .10)); S = k.S; n = np.asarray(n, float); X = np.linspace(-a, a, 13); Y = np.linspace(-b, b, 9); u0 = chance(seed, 3)
    rag = lambda i, j: (.010*(chance(i, j, seed)-.5) if i in (0, 12) else 0, .010*(chance(j, i, seed+1)-.5) if j in (0, 8) else 0); blot = [(a*(2*chance(q, seed, 5)-1), b*(2*chance(q, seed, 6)-1), .05+.07*chance(q, seed, 7)) for q in range(4)]
    G = np.array([[F(x+rag(i, j)[0], y+rag(i, j)[1]) for i, x in enumerate(X)] for j, y in enumerate(Y)]); U = np.array([[(u0+x/S.metres, S.v('cloth', abs(((y+b)/S.tall('cloth')+1) % 2-1))) for x in X] for y in Y])
    def shade(i, j, x, y):
        edge = max(abs(x)/a, abs(y)/b); c = 1.-.30*max(0, edge-.72)/.28; c *= 1-.14*sum(math.exp(-((x-p)**2+(y-q)**2)/r/r) for p, q, r in blot); c *= .90 if i in (4, 8) else 1.; c *= .92 if j == 4 else 1.; return c*(.96+.08*chance(i, j, seed+9))      # creases where it was folded, stains, a dark edge
    k.m.grid(S.mat, G, U, np.array([[shade(i, j, x, y)*paper for i, x in enumerate(X)] for j, y in enumerate(Y)]), True)
    line = lambda P, w, c=ink, d=.0022: k.ribbon([F(x, y, d) for x, y in P], w, n, 'cloth', c); wash = paper*np.array(k.pick((.74, .70, .52), (.78, .82, .66), (.72, .50, .42), (.72, .70, .62)))
    rose = (a*.70, -b*.62) if seed % 2 else (-a*.72, b*.62)
    if lines:
        for q in range(8):                                # wind lines ruled from the rose, thin and pale
            t = q*math.pi/4+.1; d = np.array((math.cos(t), math.sin(t))); e = min(((a*.95-abs(rose[0])*(1 if rose[0]*d[0] > 0 else -1))/max(abs(d[0]), 1e-6)), ((b*.93-abs(rose[1])*(1 if rose[1]*d[1] > 0 else -1))/max(abs(d[1]), 1e-6))); line([rose+d*g for g in np.linspace(.02, e, 3)], .0013, paper*.62, .0010)
    for i, (x, y, p, q) in enumerate(lands):
        L = coast(seed+3*i, x, y, p, q, 26 if p > .08 else 16); L = np.array([q for g in range(len(L)) for q in (L[g]*.75+L[(g+1) % len(L)]*.25, L[g]*.25+L[(g+1) % len(L)]*.75)]) if p > .16 else L; c = L.mean(0); L = np.clip(L, (-a*.95, -b*.95), (a*.95, b*.95)); ring = lambda s: [tuple(c+(v-c)*s) for v in [*L, L[0]]]
        k.patch([F(*v, .0016) for v in L], n, 'cloth', wash*(1+.08*(i % 2))); line(ring(1.), [.0036+.0026*chance(g, seed, i) for g in range(len(L)+1)], ink); line(ring(1.10), .0015, paper*.55, .0012)
        if p > .06: k.patch([F(*(c+(v-c)*.52+(p*.12, q*.08)), .0024) for v in L[::2]], n, 'cloth', wash*.82)
        for g in range(5 if p > .1 else 2 if p > .06 else 0):             # hills: a tick and its shaded side
            h = c+np.array(((chance(g, i, seed)-.4)*p*.8, (chance(g, i, seed+2)-.5)*q*.7)); line([h+(-.010, -.004), h+(0, .009), h+(.011, -.005)], .0024, ink, .0034)
        if p > .08: line([c+(p*.1, q*.15), c+(-p*.15, -q*.12), c+(-p*.05, -q*.42), c+(-p*.22, -q*.80)], [.0018, .0026, .0034, .0046], paper*.55*np.array((.62, .82, .92)), .0030)
        t = c+np.array((p*.22, q*.05)); k.patch([F(t[0]+.0055*math.cos(g), t[1]+.0055*math.sin(g), .0040) for g in np.arange(6)*math.tau/6], n, 'cloth', (.56, .15, .10))
    for q in range(16):                                    # soundings
        x, y = a*.86*(2*chance(q, seed, 11)-1), b*.82*(2*chance(q, seed, 12)-1)
        if all(((x-u)/p)**2+((y-v)/r)**2 > 1.9 for u, v, p, r in lands): line([(x-.0035, y), (x+.0035, y)], .0024, paper*.45)
    for q in range(8):
        t = q*math.pi/4+.1; r = .030 if q % 2 == 0 else .018; d, e = np.array((math.cos(t), math.sin(t))), np.array((-math.sin(t), math.cos(t))); o = np.array(rose)
        k.patch([F(*v, .0030) for v in (o, o+d*r*.3+e*r*.16, o+d*r)], n, 'cloth', ink); k.patch([F(*v, .0030) for v in (o, o+d*r, o+d*r*.3-e*r*.16)], n, 'cloth', (.60, .22, .14) if q % 2 == 0 else paper*.8)
    for i, (x, y, p, q) in enumerate(lands):               # strokes of the pen out from the shore, as a map maker shades water
        L = coast(seed+3*i, x, y, p, q, 26 if p > .08 else 16); c = L.mean(0)
        for g, v in enumerate(L): o = (v-c)/max(np.linalg.norm(v-c), 1e-6); v = v+o*.003; w_ = v+np.array((.011+.007*(g % 2), 0))*(1 if o[0] > 0 else -1); line([v, w_], [.0016, .0008], paper*.45, .0014) if abs(w_[0]) < a*.93 and abs(v[1]) < b*.9 else None
    for g in range(26):                                    # a ruled border in light and dark lengths
        t0, t1 = -a*.95+2*a*.95*g/26, -a*.95+2*a*.95*(g+1)/26
        if g % 2 == 0: [line([(t0, s_*b*.965), (t1, s_*b*.965)], .0060, ink*1.6, .0012) for s_ in (-1, 1)]
    m = .95; line([(-a*m, -b*m), (a*m, -b*m), (a*m, b*m), (-a*m, b*m), (-a*m, -b*m)], .0022, paper*.42)


@shape('chart board', 'ChartBoard', 'top', (.82, .56, .12), tried='no chart lies open in any held piece but a Nordic war table', rooms='on a table: a captain, a boat builder, a scholar, a scout', wall=False, stand=False, note='stands on a table; its foot is the table\'s top')
def _(k):
    W, D, t = .80, .56, .022; k.solid(-W/2, W/2, -D, 0, 0, t+.02); k.deck(-W/2+.012, W/2-.012, -D+.012, -.012, t, t-.002, keep=False, front=False, bear=False)
    for a, b in (((-W/2, -.012), (W/2, -.012)), ((-W/2+.012, -D+.024), (-W/2+.012, -.024)), ((W/2-.012, -D+.024), (W/2-.012, -.024)), ((-W/2, -D+.012), (W/2, -D+.012))): k.rail((*a, .020), (*b, .020), .024, .038)
    for x in (-W/2+.012, W/2-.012):
        for y in (-.012, -D+.012): k.joint((x, y, .022), (0, 0, 1), (0, 1, 0), .030) if k.arg or k.poo else k.pin((x, y, .039), (0, 0, 1), .005)
    k.rail((-W/2+.02, -D+.095, .020), (W/2-.02, -D+.095, .020), .016, .030, ends=(False, False))
    n = (0, 0, 1); q = ord(k.make[0]); curlz = lambda x, y: t+.003+.012*max(0, abs(x)-.26)/.075*(1.4 if x > 0 else .6)
    chart(k, lambda x, y, d=0.: (x, y-.245, curlz(x, y)+d), (0, 0, 1), .335, .200, q, [(-.10, .02, .165, .12), (.17, .10, .065, .05), (.17, -.10, .095, .055), (-.25, -.12, .045, .030)][:4 if q % 2 else 3])
    for i, (x, y) in enumerate(((-.29, -.40), (.29, -.39), (.28, -.075), (-.28, -.08))):
        z = t+.005
        if k.arg: k.turned((x, y, z), n, [(0, .020), (.010, .027), (.024, .020), (.032, .006)], 'shell' if i % 2 else 'bone', 8, cap=(False, True), grain=False)
        elif k.imp or k.dun: k.turned((x, y, z), n, [(0, .024), (.004, .025), (.020, .018), (.024, .008), (.032, .010), (.038, .004)], 'strap', 9, cap=(False, True), grain=False)
        else: k.turned((x, y, z), n, [(0, .020), (.012, .028), (.026, .018), (.030, .005)], 'clay', 8, (.60, .62, .64), (False, True), grain=False)
    # the rest of the hide, rolled at the front: an edge that curls, two thongs
    paper = PAPER[k.make]; c = np.array((0, -D+.052, t+.004)); A = np.linspace(0, 1.7*np.pi*2, 17); X = np.linspace(-.325, .325, 3); r = lambda a: .027-.0042*a/np.pi/2; Q = [(np.pi/2-.2+a, r(a)) for a in A]
    G = np.array([[(x, c[1]+np.cos(a)*q_*(1+.05*np.sin(9*x)), c[2]+.026+np.sin(a)*q_) for x in X] for a, q_ in Q]); run = np.cumsum([0]+[.02]*16)/k.S.tall('cloth'); k.m.grid(k.S.mat, G, np.stack(np.broadcast_arrays((X/2)[None], k.S.v('cloth', np.abs((run+1) % 2-1))[:, None]), -1), k.tone(np.array(paper)*.93), True, flip=True); k.back(.7, .0015)
    for x in (-.13, .12): k.tie((x, c[1], c[2]+.026), (1, 0, 0), .054, .054, 2, .0032, col=k.dye[0])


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
    for i in (2, 3):                                     # snares: a cord, a toggle knotted on it, a running loop drawn through its own eye
        for j in range(3-(i == 3)):
            R = (.052, .068, .060, .078, .050)[j+(i-2)*3]; y = .008-.013*j; top = np.array(q(i, 0, y)); eye = top+(.010*(j-1), -.004, -.085-.055*j-.03*(i == 3)); lean = .35*(chance(i, j)-.5); c = eye+(R*np.sin(lean), 0, -R*np.cos(lean)); A = np.linspace(0, 2*np.pi, 17)-lean; col = k.dye[4] if (i+j) % 2 else (1., .95, .85)
            k.rope([top, (top+eye)/2+(.004*(j-1), 0, 0), eye], .0034, col, 3, False); k.rope([c+(R*np.sin(a), .006*np.sin(2*a+j), R*np.cos(a)*1.08) for a in A], .0032, col, 3, False); k.tie(eye, (0, 0, 1), .010, .010, 2, .0036, col=col)
            tg = eye+(0, -.002, .034); k.round([tg+(-.024, 0, .004), tg+(.024, 0, -.003)], [.0045, .0060], k.pick('bone', 'beam0', 'beam0', 'beam1'), 6)
    k.coil((q(4)[0], q(4)[1], q(4)[2]-.003), (0, -1, 0), .085, .006, 1., 3, seg=13)
    for i in range(3): x = P[4][0]+.028*(i-1); k.round([(x, P[4][1]+.018, P[4][2]-.02), (x+.01*(i-1), P[4][1]+.016, P[4][2]-.32-.03*i)], [.008, .006], 'beam0', 5)


def soft(ring, n=1, q=.22):
    """An outline with its corners rounded, as a brush goes round a thing laid on a board."""
    P = np.asarray(ring, float)
    for _ in range(n): N = np.roll(P, -1, 0); P = np.stack((P+(N-P)*q, N-(N-P)*q), 1).reshape(-1, 2)
    return P


def oval(x, y, a, b, n=10, turn=0.): return [(x+a*np.cos(t)*np.cos(turn)-b*np.sin(t)*np.sin(turn), y+a*np.cos(t)*np.sin(turn)+b*np.sin(t)*np.cos(turn)) for t in np.linspace(0, 2*np.pi, n, endpoint=False)]


# Where a tool hangs, the board has a painted outline of it. Rings in metres about the tool's middle: its haft, its head.
def hafted(L, head): return [[(-.011, -L/2), (.011, -L/2), (.015, -L/2+.03), (.011, -L*.1), (.012, L/2-.02), (-.012, L/2-.02), (-.010, -L*.1), (-.015, -L/2+.03)], head]


TOOLS = dict(
    saw=[[(-.20, -.035), (-.05, -.062), (.13, -.085), (.13, .022), (-.05, .008), (-.20, -.004)], [(.12, -.092), (.16, -.095), (.20, -.075), (.19, -.045), (.215, .0), (.20, .046), (.15, .044), (.12, .03)]],
    mallet=hafted(.30, [(-.066, .09), (0, .083), (.066, .09), (.056, .168), (0, .174), (-.056, .168)]), hammer=hafted(.30, [(-.080, .118), (-.02, .108), (.045, .108), (.068, .118), (.095, .112), (.090, .130), (.060, .148), (0, .152), (-.080, .146)]),
    axe=hafted(.38, [(-.022, .11), (.02, .108), (.085, .062), (.108, .12), (.090, .19), (.02, .160), (-.022, .160)]), adze=hafted(.36, [(-.034, .142), (.03, .132), (.085, .088), (.125, .076), (.105, .118), (.05, .172), (-.034, .174)]),
    chisel=[[(-.013, -.11), (.013, -.11), (.011, -.05), (.006, .02), (-.006, .02), (-.011, -.05)], [(-.010, .02), (.010, .02), (.016, .06), (.014, .11), (-.014, .11), (-.016, .06)]], knife=[[(-.012, .02), (-.013, -.05), (-.002, -.125), (.011, -.09), (.014, -.03), (.010, .02)], [(-.009, .02), (.010, .02), (.015, .06), (.012, .105), (-.012, .105), (-.012, .05)]],
    plane=[[(-.125, -.032), (.125, -.032), (.128, .012), (.06, .026), (-.02, .022), (-.105, .030), (-.130, .010)], [(.035, .024), (.070, .024), (.082, .055), (.060, .078), (.040, .062)]], pick=hafted(.40, [(-.175, .085), (-.10, .135), (0, .150), (.10, .135), (.175, .085), (.12, .165), (0, .192), (-.12, .165)]),
    trowel=[[(0, -.150), (.026, -.105), (.052, -.040), (.040, -.016), (0, -.008), (-.040, -.016), (-.052, -.040), (-.026, -.105)], [(-.005, -.008), (.005, -.008), (.006, .020), (.015, .045), (.013, .108), (-.013, .108), (-.015, .045), (-.006, .020)]],
    tongs=[[(-.040, -.200), (-.026, -.200), (-.012, -.06), (.016, .055), (.004, .065), (-.022, -.05)], [(.040, -.200), (.026, -.200), (.012, -.06), (-.012, .050), (-.036, .100), (-.024, .160), (-.004, .172), (-.012, .110), (.010, .078), (.022, .115), (.010, .172), (.032, .150), (.036, .095), (.014, .05), (.022, -.05)]],
    shears=[oval(-.033, -.105, .026, .036), oval(.033, -.105, .026, .036), [(-.030, -.072), (-.016, -.076), (.004, -.01), (.022, .080), (.012, .140), (-.008, .02)], [(.030, -.072), (.016, -.076), (-.004, -.01), (-.022, .080), (-.012, .140), (.008, .02)]],
    awl=[[(-.004, -.02), (-.0035, -.09), (0, -.115), (.0035, -.09), (.004, -.02)], [(-.006, -.02), (.006, -.02), (.018, .015), (.016, .048), (0, .060), (-.016, .048), (-.018, .015)]],
    last=[[(-.026, -.130), (.012, -.135), (.040, -.085), (.036, -.030), (.022, .010), (.030, .055), (.018, .090), (-.018, .090), (-.030, .055), (-.020, .005), (-.036, -.060)], []], paddle=[[(-.040, -.165), (.040, -.165), (.058, -.10), (.054, -.02), (.018, .030), (-.018, .030), (-.054, -.02), (-.058, -.10)], [(-.011, .028), (.011, .028), (.016, .085), (.013, .142), (-.013, .142), (-.016, .085)]],
    rib=[[(-.060, .012), (-.050, -.028), (-.015, -.050), (.030, -.046), (.060, -.015), (.050, .010), (.015, -.004), (-.020, .002), (-.045, .024)], []], wire=[[(-.13, -.004), (.13, -.004), (.13, .004), (-.13, .004)], oval(-.137, 0, .010, .022, 8), oval(.137, 0, .010, .022, 8)],
    needle=[[(0, -.150), (.012, -.125), (.020, -.080), (.020, .085), (.014, .110), (.006, .085), (0, .076), (-.006, .085), (-.014, .110), (-.020, .085), (-.020, -.080), (-.012, -.125)], [(-.011, -.085), (-.004, -.095), (-.003, -.040), (.003, -.040), (.004, -.095), (.011, -.085), (.011, -.020), (-.011, -.020)]],
    gauge=[[(-.055, -.026), (.055, -.026), (.060, .0), (.055, .026), (-.055, .026), (-.060, 0)], oval(.040, 0, .008, .008, 6)], stick=[[(-.004, -.125), (.004, -.125), (.009, -.095), (.006, -.05), (.008, .06), (.014, .105), (.006, .125), (-.006, .125), (-.010, .105), (-.007, .06), (-.005, -.05), (-.008, -.095)], []])
BOARDS = {"joiner's": [('saw', -.16, .49), ('plane', .24, .47), ('mallet', -.29, .21), ('chisel', -.13, .19), ('chisel', -.05, .20), ('chisel', .03, .18), ('adze', .20, .22)],
          "mason's": [('pick', -.18, .30), ('hammer', .10, .400), ('chisel', -.045, .165), ('chisel', .025, .160), ('trowel', .19, .205), ('trowel', .315, .36)],
          "cobbler's": [('last', -.30, .40), ('last', -.17, .39), ('hammer', -.02, .30), ('shears', .14, .29), ('awl', -.31, .125), ('awl', -.24, .135), ('awl', -.17, .120), ('knife', .27, .40), ('knife', .32, .18)],
          "smith's": [('tongs', -.32, .29), ('tongs', -.21, .29), ('hammer', -.07, .30), ('hammer', .13, .33), ('chisel', .28, .42), ('chisel', .34, .40), ('chisel', .29, .17)],
          "potter's": [('paddle', -.28, .30), ('paddle', -.13, .29), ('rib', .03, .44), ('rib', .02, .31), ('wire', .237, .485), ('stick', .15, .24), ('stick', .21, .25), ('stick', .26, .23), ('knife', .33, .26), ('rib', .03, .17)],
          "netmaker's": [('needle', -.32, .31), ('needle', -.25, .30), ('needle', -.18, .31), ('gauge', -.04, .44), ('gauge', -.03, .34), ('knife', .09, .32), ('awl', .18, .37), ('shears', .29, .33), ('gauge', -.04, .23)]}


for who_, tools_ in BOARDS.items():
    def b_(k, tools=tools_):
        W, H = .84, .60; k.panel(-W/2, W/2, 0, H, -.024 if not k.arg else -.018, .014, w=.034, bat=.045, row=k.pick('board0', 'paint', 'paint', None), col=k.pick((.86, .80, .74), 1., 1., 1.)); f = np.array(k.pick((.74, .62, .42), (.80, .73, .56), (.66, .42, .23), (.72, .70, .62)))      # each tool's place is painted on the board
        y = {'arg': -.0085, 'imp': -.0145, 'dun': -.0145, 'poo': -.0275}[k.make]; mirror = -1 if k.dun or k.poo else 1; ghost = k.pick('board1', 'paint', 'paint', 'board0'); dark = k.pick(.50, .80, .62, .55)
        for t_, (w, x, z) in enumerate(tools):
            x = mirror*x+.008*(chance(k.n, t_, 1)-.5); S_ = [soft(np.array(r)*(mirror, 1), 1) for r in TOOLS[w] if r]; hang = max(p[1] for r in TOOLS[w] for p in r); wide = max(abs(p[0]) for r in TOOLS[w] for p in r); lo = min(p[1] for r in TOOLS[w] for p in r); z = min(max(z, .050-lo), H-.046-hang)
            for i, r in enumerate(S_):
                small = np.ptp(r, axis=0).max() < .02 or (w == 'needle' and i)
                if not small and (k.imp or k.dun): k.patch([(x+a, y-.0006*(i+1), z+b) for a, b in r], (0, -1, 0), ghost, dark)      # where the tool has kept the light and the hand from the wood
                m = len(r); s0 = int(m*chance(i, t_, 2)); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(r, -1, 0)-r, axis=1))][-1]; strokes = [(0, m)]      # painted by hand in one stroke round the tool: thicker where the brush is full, thin where it runs out
                for a_, b_n in strokes:
                    q = [r[(s0+g) % m] for g in range(a_, b_n+1)]; ln = [np.array((x+a+.0016*(chance(g, t_, 3)-.5), y-.0020-.0004*i, z+b+.0016*(chance(g, t_, 4)-.5))) for g, (a, b) in enumerate(q)]; k.ribbon(ln, [(.0066 if not small else .004)*(1-.45*g/(len(ln)-1))*(.88+.24*chance(g, t_, 6)) for g in range(len(ln))], (0, -1, 0), 'cloth', f*(.80+.25*chance(t_, i, 5)))
            pegs = [(x, z+hang-.012)] if wide < .055 or w in ('trowel',) else [(x-wide*.55, z+hang*.35), (x+wide*.55, z+hang*.35)] if w in ('saw', 'plane', 'wire', 'rib', 'gauge') else [(x-.024, z+hang*.52), (x+.024, z+hang*.52)]
            for a, b in pegs: k.hook((a, y, b), (0, -1, 0), .040, .0050)
            k.spot({'rib': 'scraper', 'last': 'wooden last', 'needle': 'netting needle', 'stick': 'modelling stick'}.get(w, w), (x, y-.02, z))
        if k.arg:                                        # it hangs by a cord that is wound and knotted on its top pole
            for s in (-1, 1): k.wind((s*(W/2-.07), -.0065, H-.017), .0125, 2, .0055, 1., (1, 0, 0), seg=8, tail=s > 0)
            k.rope([(-W/2+.07, -.010, H-.004), (-.20, -.008, H+.028), (0, -.006, H+.060), (.20, -.008, H+.028), (W/2-.07, -.010, H-.004)], .0055); k.pin((0, -.004, H+.056), (0, -1, 0), .011)
        elif k.poo: k.board(-W/2-.0, W/2+.0, -.045, 0, H, H+.018)
        elif k.imp or k.dun: k.board(-W/2-.006, W/2+.006, -.052, 0, H-.002, H+.016, 'paint' if k.dun else None)
    shape(f'{who_} tool board', f'Tools{who_[:-2].title()}', 'hung', (.86, .08, .67), tried='held tool racks are Nordic or weapon racks; the tools themselves are held and go on its hooks', rooms=f'a {who_[:-2]}', hang=1.05, stand=[0., -.65])(b_)
