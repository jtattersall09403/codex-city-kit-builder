"""Stand-ins for the game's own held things: books, bowls, bottles, a table. For a picture only, never exported and never in a piece."""
import math
import numpy as np
from make import K, chance, Z
from lite import shade

GLASS = [(.34, .44, .30), (.42, .30, .18), (.30, .36, .42), (.55, .48, .34)]
COVER = [(.30, .12, .09), (.14, .20, .16), (.36, .25, .13), (.17, .16, .23), (.25, .17, .11), (.44, .35, .23), (.22, .10, .12), (.12, .13, .13)]
CLAY = [(1., .86, .74), (.86, .66, .52), (.96, .94, .88), (.62, .50, .44)]


Y_ = np.array((0., 1., 0.))


def thick(i): return .026+.026*chance(i, 2)


def book(k, i, z=0., lie=False):
    """A bound book on its foot, its spine to the front: round-backed, raised bands, rubbed at its corners, a block of pages set in."""
    h, d, t = .19+.065*chance(i), .15, thick(i); c = np.array(COVER[i % 8])*(.8+.5*chance(i, 4)); S = k.S; r = h/2
    k.slab(-t/2+.003, t/2-.003, -d+.008, -.005, .005, h-.006, 'bone', 'bone', (.86, .74, .54), 'sb')
    for s in (-1, 1): a, b = sorted((s*t/2, s*(t/2-.0032))); k.board(a, b, -d+.004, 0, 0, h, 'bark', c*2.0, .0)
    Z_ = [0, .006]; bands = (.14, .34, .66, .86) if i % 3 else (.2, .5, .8)
    for q in bands: Z_ += [h*q-.0055, h*q-.003, h*q+.003, h*q+.0055]
    Z_ += [h-.006, h]; A = np.linspace(-math.pi/2, math.pi/2, 6); up = [0 if (j < 2 or j >= len(Z_)-2) else (.0032 if (j-2) % 4 in (1, 2) else 0) for j in range(len(Z_))]
    G = np.array([[((t/2+u*.6)*math.sin(a), -d+.004-(.011+u)*math.cos(a), z_) for a in A] for z_, u in zip(Z_, up)]); T = np.array([[c*(2.0*(1.6 if j in (0, len(Z_)-1) else 1.35 if u else 1.)*(.8+.3*math.cos(a))) for a in A] for j, u in enumerate(up)]); U = np.array([[(.1*i+z_/S.metres, S.v('bark', .1+.8*g/5)) for g in range(6)] for z_ in Z_]); k.m.grid(S.mat, G, U, T, True)
    if i % 2: q = (h*(bands[1]+.03), h*(bands[-2]-.03)) if len(bands) == 4 else (h*.56, h*.74); k.ribbon([(0, -d-.0082, q[0]), (0, -d-.0082, q[1])], t*.62, (0, -1, 0), 'bark', (.62, .44, .20) if i % 4 == 1 else c*.8)      # a gilt or a dark panel, no writing on it


def turned_(k, f):
    for mat, rows in k.m.parts.items(): k.m.parts[mat] = [(f(P), U, C, f(N)-f(np.zeros(3))) for P, U, C, N in rows]


def lean(k, i):
    """The last book of a run, leaning on the one to its left: turned about its lower left edge's far side so that it stands on the shelf."""
    book(k, i); a = .20+.12*chance(i, 9); t = thick(i); ca, sa = math.cos(a), math.sin(a); turned_(k, lambda V: np.stack(((V[..., 0]+t/2)*ca-V[..., 2]*sa+.20*sa, V[..., 1], (V[..., 0]+t/2)*sa+V[..., 2]*ca), -1))


def lying(k, i):
    z = 0.
    for j in range(2+i % 2):
        n = K(k.make); n.n = k.n+j; q = (i*3+j*5) % 24; book(n, q); t = thick(q); a = .25*(chance(i, j)-.5); ca, sa = math.cos(a), math.sin(a); hh = .19+.065*chance(q); turned_(n, lambda V: np.stack(((V[..., 2]-hh/2)*ca-(V[..., 1]+.075)*sa, (V[..., 2]-hh/2)*sa+(V[..., 1]+.075)*ca, -V[..., 0]+z+t/2), -1)); k.m.add(n.m); z += t+.0015


def openbook(k, i):
    """A book lying open: two banks of pages that fall to the gutter, lines of writing too small to be any, a ribbon."""
    S = k.S; w, d = .150, .215; X = np.linspace(-w, w, 13); f = lambda x: .010+.022*math.sin(min(1, abs(x)/w*1.25)*math.pi*.62)*(abs(x) > .002)-.006*(abs(x)/w)**3; k.board(-w-.008, w+.008, -d/2-.006, d/2+.006, 0, .006, 'bark', (.55, .26, .18), .0)
    G = np.array([[(x, y, f(x)) for x in X] for y in (-d/2, -d/2, d/2, d/2)]); G[0, :, 2] = G[3, :, 2] = .006; k.m.grid(S.mat, G, np.array([[(x, S.v('bone', v)) for x in X] for v in (0, .1, .9, 1)]), np.array([[np.array((.92, .84, .66))*(.55 if j in (0, 3) else 1-.35*math.exp(-abs(x)/.012)) for x in X] for j in range(4)]), False)
    for s in (-1, 1):
        for q in range(9):
            y = d/2-.030-q*.018; e = .115 if q % 4 != 3 else .07; P = [(s*x, y, f(x)+.0012) for x in np.linspace(.020, .020+e, 5)]; k.ribbon(P if s > 0 else P[::-1], .0042, Z, 'bark', (.42, .34, .26))
    k.ribbon([(.004, d/2, .013), (.004, 0, .013), (.008, -d/2-.004, .012), (.014, -d/2-.03, .002)], .008, Z, 'cloth', k.dye[0])


def slopebook(k, i):
    """The open book on the reading slope: its foot lower than its head."""
    openbook(k, i); a = math.radians(24); ca, sa = math.cos(a), math.sin(a); turned_(k, lambda V: np.stack((V[..., 0], V[..., 1]*ca-V[..., 2]*sa, V[..., 1]*sa+V[..., 2]*ca), -1))


def ink(k, i):
    """An ink pot with a quill in it, and a knife to trim it."""
    k.pot((0, 0, 0), [(.022, 0), (.030, .012), (.028, .030), (.014, .040), (.017, .046)], (.55, .52, .55), 10); k.round([(.0, 0, .02), (.035, .01, .11), (.085, .02, .215)], [.0022, .0020, .0010], 'bone', 5)
    P = [(.030, .009, .10), (.052, .014, .145), (.085, .02, .215)]; k.ribbon(P, [.010, .026, .004], (.2, -1, .3), 'bone', (1., .96, .88)); k.back(.9, .001)


def papers(k, i):
    for j in range(4): a = .5*(chance(i, j)-.5); c = np.array((.03*(chance(i, j, 2)-.5), .03*(chance(i, j, 3)-.5), .0015+.0016*j)); x, y = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); k.sheet(c-x*.07-y*.10, c+x*.07-y*.10, c+x*.07+y*.10, c-x*.07+y*.10, 'bone', (.92, .84, .66)); n = 7 if j == 3 else 0; [k.ribbon([c+x*(-.052)+y*(.075-.018*q)+Z*.001, c+x*(.050 if q % 3 != 2 else .01)+y*(.075-.018*q)+Z*.001], .004, Z, 'bark', (.40, .32, .24)) for q in range(n)]


def bowl(k, i): r = .065+.03*chance(i); k.turned((0, 0, 0), Z, [(0, r*.45), (.008, r*.5), (r*.45, r*.92), (r*.62, r), (r*.58, r*.93, .85), (r*.2, r*.5, .6), (r*.14, .003, .5)], 'clay' if i % 3 else 'beam1', 12, CLAY[i % 4], (True, False), grain=False if i % 3 else None)
def jug(k, i): k.pot((0, 0, 0), [(.045, 0), (.070, .05), (.074, .10), (.045, .16), (.040, .19), (.050, .205)], CLAY[i % 4], 10); k.round([(.044, 0, .185), (.088, 0, .165), (.092, 0, .11), (.066, 0, .07)], .008, 'clay', 6, CLAY[i % 4], (False, False))
def jar(k, i): q = .85+.35*chance(i); k.pot((0, 0, 0), [(a*q, b*q) for a, b in (((.050, 0), (.078, .04), (.086, .10), (.066, .17), (.050, .19), (.060, .21)), ((.062, 0), (.070, .03), (.070, .13), (.060, .165), (.054, .18), (.060, .21)), ((.044, 0), (.086, .03), (.098, .07), (.088, .12), (.060, .18), (.060, .21)))[i % 3]], CLAY[(i+1) % 4], 10, band=(.09*q, .125*q, CLAY[(i+3) % 4])); k.turned((0, 0, .20*q), Z, [(0, .052*q), (.016, .056*q), (.030, .03*q), (.040, .010)], 'cloth' if i % 2 else 'beam0', 10, k.dye[i % 5] if i % 2 else 1., (False, True), grain=False if i % 2 else None)
def bottle(k, i):
    """A blown bottle, half full, stopped with bark."""
    q = .9+.3*chance(i); f = .35+.4*chance(i, 4); k.turned((0, 0, 0), Z, [(0, .030, .5), (.004, .036, .5), (.12*q*f, .036, .55), (.12*q*f+.001, .036, 1.25), (.12*q, .036, 1.1), (.155*q, .015), (.205*q, .013), (.210*q, .017), (.222*q, .016)], 'shell', 12, GLASS[i % 4], (False, True), grain=False); k.m.parts.setdefault('blown', []).append(k.m.parts[k.S.mat].pop()); k.turned((0, 0, .218*q), Z, [(0, .011), (.022, .012)], 'bark', 6, (.8, .62, .42), grain=False)
def basket(k, i):
    """A basket, and one of five things in it."""
    k.basket((0, 0, 0), .075, .10, .10, 1., 12, .85, 'cane'); n = i % 5; o = [np.array((.066*math.sqrt((q+.5)/14)*math.cos(q*2.4), .056*math.sqrt((q+.5)/14)*math.sin(q*2.4), 0)) for q in range(14)]
    if n == 0: [k.turned((math.cos(a)*r, math.sin(a)*r*.8, .085), Z, [(0, .004), (.012, .030), (.036, .032), (.054, .010)], 'clay', 7, c, (False, True), grain=False) for a, r, c in ((0, .045, (.9, .5, .3)), (2.1, .045, (.86, .62, .28)), (4.2, .045, (.7, .72, .34)), (1., .0, (.92, .46, .3)))]
    elif n == 1: [k.round([p*.7+Z*.05, p+Z*(.10+.03*chance(q, 1)), p*1.5+Z*(.12+.07*chance(q, 2))], [.013, .010, .003], 'reed', 5, np.array((.80, .60, .42))*(.7+.5*chance(q, 3)), (False, False)) for q, p in enumerate(o[:11])]
    elif n == 2:
        from pieces.houses import leaf
        [leaf(k, p+Z*.085, p*9+Z*.5, (-p[1]*20, p[0]*20, .1), .07+.03*chance(q, 1), .026, np.array((.50, .58, .30))*(.7+.6*chance(q, 2)), .8, .7, 2) for q, p in enumerate(o)]
    elif n == 3: [k.turned(p+Z*(.080+.012*chance(q, 1)), (chance(q, 2)-.5, chance(q, 3)-.5, 1), [(0, .003), (.007, .013), (.018, .013), (.026, .003)], 'bone', 6, np.array((.62, .44, .28))*(.7+.6*chance(q, 4)), (False, False), grain=False) for q, p in enumerate(o)]
    else: [k.round([p-(.03, 0, -.085), p+(.03, .01*chance(q, 1), .095+.02*chance(q, 2))], .007, 'bark', 5, np.array((.95, .72, .52))*(.7+.6*chance(q, 3)), (True, True)) for q, p in enumerate(o[:11])]
def pouch(k, i): q = .85+.3*chance(i, 2); k.turned((0, 0, 0), (.06*(chance(i)-.5), .04, 1), [(0, .052*q), (.015, .068*q), (.055*q, .070*q), (.092*q, .042*q), (.104*q, .018*q), (.122*q, .034*q), (.120*q, .004, .5)], 'cloth', 10, k.dye[i % 5] if i % 3 == 0 else (.80, .72, .56), (True, False), grain=False); k.wind((0, 0, .103*q), .019*q, 2, .0030, 1., seg=8, tail=False)
def powder(k, i): bowl(k, i); r = .065+.03*chance(i); k.turned((0, 0, r*.40), Z, [(0, r*.86, .8), (r*.18, r*.45), (r*.27, .004)], 'bone', 12, ((.86, .56, .20), (.62, .30, .20), (.52, .58, .32), (.74, .66, .48), (.40, .30, .26))[i % 5], (False, False), grain=False)
def loaf(k, i):
    """A baked loaf: brown on top, floury and paler low down, three cuts that opened."""
    L, W, H = .115+.02*chance(i), .062, .070; S = k.S; A = np.linspace(0, math.tau, 17); X = np.linspace(-1, 1, 11); G, T = [], []
    for x in X:
        r = max(.02, (1-abs(x)**2.6))**.5; cut = math.exp(-((x*3.1+.25-round(x*3.1+.25))/.16)**2)*(abs(x) < .75); G.append([(x*L+.012*math.cos(a), math.sin(a)*W*r*(1+.04*math.sin(5*x+i)), max(0, H*.45+math.cos(a)*H*.55*r-(.007*cut if math.cos(a) > .4 else 0))) for a in A]); T.append([np.array((.74, .47, .25))*(1.25 if cut > .5 and math.cos(a) > .3 else .95-.40*max(0, math.cos(a))+.10*(chance(x, a)-.5)) for a in A])
    k.m.grid(S.mat, np.array(G), np.array([[(.1+x*L/2, S.v('bone', abs((a/math.pi) % 2-1))) for a in A] for x in X]), np.array(T), True, flip=True)


def box(k, i): w, h, r = .066+.030*chance(i, 1), .055+.040*chance(i, 2), ('board0', 'board1', 'paint')[i % 3] if k.imp or k.dun else f'board{i%2}'; k.board(-w, w, -.06, .06, 0, h, r); k.board(-w-.004, w+.004, -.064, .064, h, h+.012, r, .85); k.board(-.012, .012, -.068, -.062, h-.025, h+.008, 'strap') if i % 2 else k.wind((0, 0, h*.5), .001, 1, .001, 1.) if 0 else k.tie((0, 0, h/2+.006), (1, 0, 0), .126, h+.014, 2, .0032)
def cloth(k, i): k.folds(-.13, .13, -.10, .10, 0, .10, k.dye[i % 5], 3)
def plate(k, i): k.turned((0, -.016, .10), (0, -1, .16), [(0, .05), (.004, .085), (.012, .098), (.014, .094, .9), (.008, .07, .8), (.006, .003, .8)], 'clay', 14, CLAY[i % 4], (True, False), grain=False)
def cup(k, i): k.pot((0, -.052, -.092), [(.026, 0), (.034, .03), (.036, .078)], CLAY[i % 4], 10); k.round([(0, -.020, -.026), (0, -.006, -.013), (0, .006, -.008), (0, .013, -.028), (0, .010, -.055), (0, -.016, -.070)], .0062, 'clay', 6, CLAY[i % 4], (False, False))      # it hangs by its handle
def scroll(k, i): c = np.array((.90, .80, .60))*(.75+.3*chance(i, 5)); r = .015+.009*chance(i, 6); k.round([(-.15, 0, r), (.15, 0, r)], r, 'cloth', 9, c, cap='cloth', capcol=.55); k.round([(-.151, 0, r), (.151, 0, r)], r*.35, 'bark', 6, .3); k.tie((.07, 0, r), (1, 0, 0), r*2.08, r*2.08, 2, .003, col=k.dye[i % 5])
def flame(k, i): S = k.S; k.m.parts.clear(); A = np.linspace(0, math.tau, 9); k.m.grid('flame', np.array([[(math.cos(a)*r, math.sin(a)*r, z) for a in A] for z, r in ((0, .002), (.006, .0062), (.014, .0070), (.026, .0040), (.040, .0004))]), np.zeros((5, 9, 2)), 1., True, flip=False)
def candle(k, i): k.turned((0, 0, 0), Z, [(0, .05), (.006, .055), (.012, .05), (.013, .02), (.10, .018), (.106, .012)], 'cloth', 9, (.95, .90, .75), (True, True), grain=False)


def tool(k, i, w='mallet'):
    """A trade's tool, hung flat on its board: the board's own outline, given a thickness."""
    from pieces.sets import TOOLS, soft
    metal = {'saw': (0,), 'chisel': (0,), 'knife': (0,), 'plane': (), 'pick': (1,), 'trowel': (0,), 'tongs': (0, 1), 'shears': (0, 1, 2, 3), 'awl': (0,), 'axe': (1,), 'adze': (1,), 'hammer': (1,)}.get(w, ())
    for q, r in enumerate(TOOLS[w]):
        if r and not (w == 'needle' and q): r = [(a*.93, b*.965) for a, b in soft(r, 1)]; k.face(r, -.014-.004*q if q not in metal else -.012, -.004, 'strap' if q in metal else 'beam0', 1. if q in metal else (1.15, 1., .8))


def bag(k, i):
    """What hangs on a hook in a shop: a string of roots, a pan, a tied bag."""
    if i % 3 == 0:
        k.rope([(0, 0, 0), (.004, 0, -.12), (0, 0, -.30)], .004, 1., 4); [k.turned((.026*math.cos(j*2.4), .020*math.sin(j*2.4), -.09-.024*j), (math.cos(j*2.4), math.sin(j*2.4), -.6), [(0, .004), (.010, .018), (.028, .020), (.042, .006)], 'clay', 8, ((.86, .56, .30), (.72, .40, .28))[j % 2], (False, True), grain=False) for j in range(9)]
    elif i % 3 == 1: k.round([(0, 0, .004), (0, -.004, -.10)], [.006, .008], 'beam0', 6); k.turned((0, .010, -.205), (0, -1, 0), [(0, .075), (.006, .092), (.034, .102), (.032, .096, .7), (.006, .080, .5), (.004, .003, .4)], 'strap', 14, 1., (True, False), grain=False)
    else: k.rope([(0, 0, 0), (0, 0, -.07)], .0045, 1., 4); k.turned((0, 0, -.27), Z, [(0, .030, .8), (.015, .062, .9), (.07, .076), (.13, .058), (.175, .020, .7), (.19, .016, .6), (.215, .034)], 'cloth', 12, k.dye[i % 5], (True, True), squash=.8, grain=False); k.wind((0, 0, -.088), .017, 2, .004, 1., seg=8, tail=False)


def cloak(k, i):
    """A cloak on its peg: gathered at the neck, falling in deep folds, its foot uneven."""
    S = k.S; c = np.array(k.dye[i % 5]); A = np.linspace(-1, 1, 23); Zs = np.array([.03, .0, -.04, -.12, -.30, -.55, -.80, -.84]); W_ = [.02, .045, .075, .12, .15, .17, .185, .185]
    G = np.array([[(w*a, -.02-.05*min(1, w/.12)*(1-a*a)-.022*min(1, w/.1)*math.cos(a*11+i), z+(.03*math.cos(3*a+i) if v > 5 else 0)-.02*abs(a)*(v < 3)) for a in A] for v, (z, w) in enumerate(zip(Zs, W_))]); T = np.array([[c*(.62+.30*(.5+.5*math.cos(a*11+i))+(.12 if v == 6 else 0)) for a in A] for v in range(8)]); V_ = [np.array([[(a*.10, S.v('cloth', abs((z/S.tall('cloth')) % 2-1))) for a in A] for z in Zs])]; k.m.grid(S.mat, G, V_[0], T, True, flip=True); k.m.grid(S.mat, G+(0, .004, 0), V_[0], T*.5, True)


def mortar(k, i): k.turned((0, 0, 0), Z, [(0, .048), (.012, .050), (.022, .036), (.040, .052), (.095, .068), (.093, .058, .7), (.050, .040, .5), (.040, .003, .5)], 'bone', 14, (.80, .74, .66), (True, False), grain=False); k.round([(.0, 0, .05), (.055, -.02, .15)], [.017, .011], 'beam0', 7)
def cutherbs(k, i):
    k.board(-.15, .15, -.10, .10, 0, .016, 'board0'); k.board(.05, .09, -.09, .03, .016, .022, 'strap', arris=.001); k.board(.058, .082, .03, .11, .016, .034, 'beam1')
    from pieces.houses import leaf
    for j in range(22): a = j*2.4; r = .075*math.sqrt(chance(j, 3)); leaf(k, (-.05+r*math.cos(a), r*math.sin(a)*.9, .018+.012*chance(j, 4)), (math.cos(a*3), math.sin(a*3), .1), (-math.sin(a*3), math.cos(a*3), 0), .030+.05*chance(j, 5), .014, (.50, .56, .28) if j % 3 else (.66, .60, .32), .4, .5, 2)
def straw(k, i):
    for j in range(34): a = j*2.4; r = .55*math.sqrt(chance(j, 3, i)); b = chance(j, 4, i)*6; p = np.array((r*math.cos(a), r*math.sin(a), .004)); k.round([p, p+(.05*math.cos(b), .05*math.sin(b), .004)], .0018, 'reed', 3, .9, (False, False))
def stones(k, i):
    for j in range(15): a = j*2.4; r = .60*math.sqrt(chance(j, 3, i)); q = .010+.030*chance(j, 4, i)**2; k.turned((r*math.cos(a), r*math.sin(a), -q*.4), (.2, .1, 1), [(0, q*.8), (q*.5, q*1.15), (q*1.1, q*.75), (q*1.3, .002)], 'bone', 7, np.array((.44, .42, .38))*(.6+.6*chance(j, 5)), (False, False), grain=False, squash=.75)
def puddle(k, i): A = np.linspace(0, math.tau, 25); P = lambda q, z: [(math.cos(a)*(.55+.10*math.sin(3*a+i)+.05*math.sin(5*a))*q, math.sin(a)*(.30+.05*math.sin(2*a+i)+.02*math.sin(7*a))*q, z) for a in A[:-1]]; k.m.poly('wet', P(1., .006), None, 1.); k.m.poly('mud', P(1.16, .003), None, 1.)
def tuft(k, i):
    from pieces.houses import leaf
    for j in range(16): a = j*2.4; o = np.array((math.cos(a), math.sin(a), 0)); leaf(k, o*.03*chance(j, 2), o*(.25+.5*chance(j, 3))+Z, np.array((-o[1], o[0], 0)), .16+.20*chance(j, 4, i), .014, np.array((.42, .50, .24))*(.7+.6*chance(j, 5)), -.35, .3, 3)


def mat(k, i, W=1.7, D=1.15):
    """A floor mat: woven, bound at its edge, trodden paler down its middle."""
    X, Y = np.linspace(-W/2, W/2, 13), np.linspace(-D/2, D/2, 9); S = k.S; row = k.pick('cane', 'cloth', 'cloth', 'cane'); lift = lambda a, b: .009+.004*math.sin(5*a+3*b)+(.020*max(0, abs(a)-W*.46)/(W*.04) if a > 0 and b < 0 else 0); base = np.array(k.pick((1., .95, .85), k.dye[0], k.dye[0], (.9, .85, .75)), float)
    st = lambda j: 1. if k.poo else np.array(k.dye[0])*1.1 if k.arg and j in (1, 7) else np.array(k.dye[2])*1.1 if k.arg and j == 4 else 1. if k.arg else (1., .55, 1.35, .8, 1., .8, 1.35, .55, 1.)[j]; k.m.grid(S.mat, np.array([[(a, b, lift(a, b)) for a in X] for b in Y]), np.array([[(a/S.metres*1.3, S.v(row, abs((b/S.tall(row)+1) % 2-1))) for a in X] for b in Y]), np.array([[np.minimum(base*st(j)*1., 1.4)*(.72+.34*math.exp(-(b/(D*.28))**2))*(.9+.2*chance(u, j)) for u, a in enumerate(X)] for j, b in enumerate(Y)]), True)
    for a, b in (((-W/2, -D/2), (W/2, -D/2)), ((W/2, -D/2), (W/2, D/2)), ((W/2, D/2), (-W/2, D/2)), ((-W/2, D/2), (-W/2, -D/2))): k.round([(a[0]*(1-t)+b[0]*t, a[1]*(1-t)+b[1]*t, .008+lift(a[0]*(1-t)+b[0]*t, a[1]*(1-t)+b[1]*t)*.6) for t in np.linspace(0, 1, 7)], .009, 'braid', 5, .85, (False, False))
    if k.imp or k.dun: [k.round([(s*W/2, b, .006), (s*(W/2+.05), b+.01*chance(u), .003)], .0028, 'rope', 3, .9, (False, False)) for s in (-1, 1) for u, b in enumerate(np.linspace(-D/2+.02, D/2-.02, 26))]


def window(k, i, W=.80, H=.86):
    """A small opening with bars and daylight behind it, a cloth drawn half back (0); from the street two shutters pulled to (1)."""
    if i == 1:
        for a, b in ((-W/2+.01, -.004), (.004, W/2-.01)): [k.board(a+(b-a)*q/3+.002, a+(b-a)*(q+1)/3-.002, -.050, -.020, .02, H-.02, 'paint' if k.imp or k.dun else f'board{q%2}', k.pick((.8, .72, .56), (.62, .72, .72), .9, .8)*np.array(1.)*(.85+.2*chance(q, a))) for q in range(3)]; [k.board(a+.01, b-.01, -.066, -.050, z-.03, z+.03, 'beam0', .85) for z in (.17, H-.17)]
        k.board(-.12, .12, -.082, -.066, H*.5-.018, H*.5+.018, 'beam1')
    else:
        k.m.quad('day', (-W/2, -.012, 0), (W/2, -.012, 0), (W/2, -.012, H), (-W/2, -.012, H))
        for x in (-W/4, 0, W/4): k.round([(x, -.030, 0), (x, -.030, H)], .016, 'beam0', 6)
        k.rail((-W/2, -.034, H*.5), (W/2, -.034, H*.5), .025, .03)
        k.round([(-W/2-.10, -.105, H+.02), (W/2+.10, -.105, H+.02)], .011, 'beam0', 6); k.hang((-W/2-.08, -.105, H+.015), (-W*.12, -.105, H+.015), H*1.02, 'cloth', k.dye[1 if not k.poo else 2], 5, .024); k.hang((W*.30, -.105, H+.015), (W/2+.08, -.105, H+.015), H*1.0, 'cloth', k.dye[1 if not k.poo else 2], 4, .024)
    for x in (-W/2, W/2): k.rail((x, -.045, -.10), (x, -.045, H+.10), .075, .10) if not k.arg else k.round([(x, -.045, -.10), (x, -.045, H+.10)], .042, 'beam1', 8)
    for z in (0, H): k.rail((-W/2-.10, -.045, z), (W/2+.10, -.045, z), .07, .09)


def oars(k, i):
    """Two oars and a paddle leaning on a wall, a painted band on each blade."""
    for q, (x, L, a) in enumerate(((-.16, 2.05, .10), (.02, 1.95, .16), (.20, 1.40, -.08))):
        f = np.array((a*.4, .17, 1.)); f = f/np.linalg.norm(f); o = np.array((x, -.20-.0*q, .01)); at = lambda t: o+f*t; k.round([at(.40), at(L*.6), at(L)], [.020, .019, .015], 'beam0', 7, (1.2, 1.05, .85)); y = np.cross((1., 0, 0), f)
        R = [(-.020, .52), (-.062, .40), (-.078, .12), (-.060, .0), (.060, .0), (.078, .12), (.062, .40), (.020, .52)]; P = [at(v)+np.array((u, 0, 0)) for u, v in R]
        for s_, e in ((1, -.010), (-1, .010)): Q = [p_+y*e*-1 for p_ in P]; k.m.poly(k.S.mat, Q[::s_], [(.2*q+v/2, k.S.v('board0', .5+u*4)) for u, v in R][::s_], (1.2, 1.02, .82) if q != 1 else (.55, .75, .78))


def hanging(k, i, W=1.0, H=.80):
    """A woven hanging on a pole, for a bare upper wall."""
    k.round([(-W/2-.05, -.030, H), (W/2+.05, -.030, H)], .014, 'beam0', 7); S = k.S; nx, ny = 30, 24; D_ = [np.array(q) for q in k.dye]; D_ = D_[i % 3:]+D_[:i % 3]
    def cell(u, j):                                       # woven thread by thread in steps, so every colour ends at a thread and nothing runs into the next
        a, b = abs(u-14.5), abs(j-11.5)
        if u in (0, nx-1) or j in (0, 1, ny-2, ny-1): return D_[0]*.8
        if j in (2, ny-3): return D_[1] if u % 2 else D_[0]
        if i % 3 == 0: q = (a % 10+b) % 10; return D_[2] if q < 3 else D_[1]*.9 if q < 5 else D_[3]*.72
        if i % 3 == 1: q = (j-3) % 6; return D_[1] if q == 0 else D_[3]*.72 if q < 3 else (D_[2] if (u+j) % 6 < 3 else D_[3]*.72)
        q = (j+abs(u % 10-5)) % 8; return D_[2] if q < 2 else D_[1] if q == 4 else D_[0]*1.1
    P = lambda u, j: (lambda x, y: (x*(1-.03*math.sin(math.pi*y/H)), -.032-.010*(1+math.sin(9*x+2+i))*(1-y/H), y))(-W/2+W*u/nx, H*j/ny)
    for j in range(ny):
        for u in range(nx): v0, v1 = (S.v('cloth', abs((H*(j+g)/ny/S.tall('cloth')+1) % 2-1)) for g in (0, 1)); x0 = W*u/nx/2; x1 = x0+W/nx/2; k.m.quad(S.mat, P(u, j), P(u+1, j), P(u+1, j+1), P(u, j+1), [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], cell(u, j)*(.86+.20*chance(j, u))*(.92+.12*math.sin(9*(-W/2+W*u/nx)+2+i)))
    [k.round([(x, -.036, .0), (x+.004, -.034, -.055)], .004, 'rope', 4, k.dye[0]) for x in np.linspace(-W/2+.01, W/2-.01, 22)]


def hearth(k, i):
    """A brick hearth against the wall: a back and two cheeks in broken courses, a beam across them, a plastered hood, a kerb of stones, burnt logs over embers, a pot on an iron hook."""
    S = k.S; c = np.array(k.pick((.78, .82, .80), (.80, .84, .84), (.62, .60, .62), (.62, .74, .80))); A = np.linspace(math.pi, math.tau, 17)
    def brick(x0, x1, y0, y1, z0, dark, *q):               # fired clay: pitted, no two alike, set a little in or out, in pale mortar
        g = .007*chance(*q, 3); t = np.array(((.66, .33, .22), (.58, .30, .21), (.72, .40, .27), (.52, .29, .22))[int(4*chance(*q))])*(.85+.25*chance(*q, 7))*dark; k.m.box('plain', ((x0+x1)/2, (y0-g+y1)/2, z0+.005), (x1-x0-.010, y1-y0+g, .078+.004*chance(*q, 5)), .012*(chance(*q, 9)-.5), t, .985)
    k.m.box('plain', (0, -.018, 0), (.96, .030, 1.28), 0., (.20, .18, .16)); [k.m.box('plain', (s*.43, -.182, 0), (.119, .310, 1.24), 0., (.50, .46, .40)) for s in (-1, 1)]
    for g in range(14):
        z = .09*g; x = -.38-(.10 if g % 2 else 0)
        for q in range(6):                                 # the back, black where the smoke goes up
            b = x+.19*(.94+.12*chance(g, q)); a_, b_ = max(x, -.38), min(b, .38)
            if b_-a_ > .03: m_ = (a_+b_)/2; brick(a_, b_, -.046, -.028, z, min(.85, .13+1.35*max(0, abs(m_)-.08-.06*z)+.10*chance(g, q, 2)), g, q)
            x = b
        for s in (-1, 1):                                  # a cheek: a header at its end, stretchers down its sides
            brick(s*.43-.064, s*.43+.064, -.345-.008*chance(g, s+2), -.24 if g % 2 else -.17, z, (.72+.28*chance(g, s+5))*(1-.35*max(0, z-.7)), g, s+11)
            for y0, y1 in (((-.235, -.02),) if g % 2 else ((-.165, -.02),)): brick(s*.43-.064, s*.43+.064, y0, y1, z, .85, g, s+17)
    k.rail((-.56, -.300, 1.285), (.56, -.300, 1.285), .10, .085, .75, ends=(True, True)); [k.board(s*.43-.075, s*.43+.075, -.36, -.0, 1.225, 1.245, 'beam0', .8) for s in (-1, 1)]
    HD = [(1.325, .515, .345), (1.345, .520, .350), (1.375, .505, .340), (1.40, .485, .325), (1.50, .43, .30), (1.62, .35, .265), (1.76, .28, .235), (1.90, .245, .222), *[(1.90+.15*q, .235-.004*q, .216-.003*q) for q in range(1, 7)]]
    G = np.array([[(math.cos(a)*r*(1+.018*math.sin(7*a+5*z)), math.sin(a)*d*(1+.022*math.sin(5*a+9*z)), z+.008*math.sin(4*a+z*7)) for a in A] for z, r, d in HD]); k.m.grid('plain', G, np.array([[(a*.36, z/2.) for a in A] for z, *_ in HD]), np.array([[np.array((.92, .84, .74))*(.40 if g == 0 else min(1., .52+.5*(z-1.325)/.5+.22*abs(u-8)/8))*(.88+.16*chance(g, u, 2)) for u in range(17)] for g, (z, *_) in enumerate(HD)]), True)
    for q in range(9):                                     # kerb stones, no two alike, bedded in mortar
        a = math.pi+(q+.5)*math.pi/9; t = np.array((.62, .58, .52))*(.72+.40*chance(q, 4)); p = np.array((math.cos(a)*.50, -.30+math.sin(a)*.24, 0.)); w_ = math.atan2(math.cos(a)*.24, -math.sin(a)*.50); k.m.box('plain', p, (.172+.02*chance(q, 5), .110, .125+.028*chance(q, 6)), w_+.10*(chance(q, 8)-.5), t, .90)
    M = np.linspace(math.pi, math.tau, 19); k.m.grid('plain', np.array([[(math.cos(a)*(.50+o), -.30+math.sin(a)*(.24+o), z) for a in M] for o, z in ((.050, 0), (.046, .100), (.0, .116), (-.046, .100), (-.050, .0))]), np.array([[(a*.3, g*.05) for a in M] for g in range(5)]), (.44, .40, .35), True)
    k.m.poly(S.mat, [(math.cos(a)*.42, -.28+math.sin(a)*.21, .092) for a in np.linspace(0, math.tau, 19)[:-1]], [(.3, S.v('bone', .5))]*18, (.40, .37, .34))
    def lump(mat, p, g, col, q):                           # a burnt lump: eight uneven faces
        V = [np.array(p)+np.array(v)*g*(.7+.6*chance(q, u)) for u, v in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, .9), (0, 0, -.6)))]; F = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]; k.m.tris(mat, [V[u] for f in F for u in f], [(.3, S.v('dust', .5))]*24, np.asarray(col)*np.ones(3))
    ash = [[(math.cos(a)*r*1.35, -.26+math.sin(a)*r*.72, .093+.034*math.exp(-(r/.13)**2)+.006*chance(u % 16, g)) for u, a in enumerate(np.linspace(0, math.tau, 17))] for g, r in enumerate((.29, .23, .17, .11, .05, 0.))]; k.m.grid(S.mat, np.array(ash), np.array([[(a*.2, S.v('dust', g % 2)) for a in np.linspace(0, math.tau, 17)] for g in range(6)]), np.array([(.55, .75, .8, .6, .4, .3)[g] for g in range(6)])[:, None, None]*np.ones((6, 17, 3))*(.80, .84, .92), True)
    for a, p, L_, r in ((.25, (-.04, -.21, .150), .27, .042), (-.40, (.06, -.24, .165), .25, .038), (1.15, (.0, -.23, .215), .18, .034)):
        d = np.array((math.cos(a), math.sin(a)*.6, .05)); p = np.array(p); [k.round([p+d*L_*u, p+d*L_*v], [r*q0, r*q1], 'beam1', 8, t, (False, u_), cap='end') for u, v, q0, q1, t, u_ in ((.35, 1., .92, 1., .75, True), (-.35, -1., .92, 1., .75, True), (-.36, .36, .82, .82, .12, False))]
    for j in range(130): a = j*2.4; r = .21*math.sqrt(chance(j, 3)); h_ = chance(j, 5); g = .007+.013*chance(j, 6); lump('flame' if h_ < .5 and r < .17 else S.mat, (r*1.2*math.cos(a), -.26+r*.62*math.sin(a), .100+.040*max(0, 1-r/.17)), g, np.array((1., .26+.20*h_, .03))*(.5+1.7*chance(j, 8)) if h_ < .5 and r < .17 else .10 if h_ < .8 else (.7, .7, .72), j)
    k.round([(0, -.24, 1.27), (0, -.24, .82)], .0055, 'strap', 6, .8, (False, False), cap='strap'); k.round([(0, -.24, .83), (.014, -.24, .80), (.012, -.24, .775), (0, -.24, .765), (-.014, -.24, .78), (-.012, -.24, .80)], .0055, 'strap', 6, .8, (False, True), cap='strap')
    k.round([(-.138, -.24, .545), (-.120, -.24, .66), (-.060, -.24, .745), (0, -.24, .770), (.060, -.24, .745), (.120, -.24, .66), (.138, -.24, .545)], .006, 'strap', 6, 1., (True, True), cap='strap'); k.turned((0, -.24, .35), Z, [(0, .05), (.03, .10), (.08, .138), (.13, .145), (.18, .130), (.195, .138), (.210, .138), (.205, .122, .5), (.12, .11, .2), (.10, .003, .1)], 'strap', 16, .55, (True, False), grain=False)


def mask(k, i):
    """An ancestor's face in bronze and dark wood, for the wall over an altar: long, closed-eyed, with a ring of rays."""
    S = k.S; c = np.array((0, -.03, .30)); A = np.linspace(0, math.tau, 25); R = [(1., 0.), (.96, .020), (.82, .042), (.60, .058), (.35, .066), (.0, .070)]
    k.turned(c+(0, .028, 0), (0, -1, 0), [(0, .235), (.012, .245), (.020, .235), (.022, .15)], 'paint', 24, .8, (False, False), grain=False)
    for q in range(16): a = q*math.tau/16; d = np.array((math.cos(a), 0, math.sin(a))); k.round([c+d*.215, c+d*(.315 if q % 2 else .275)-Y_*.006], [.013, .002], 'strap', 5, 1., (False, False), cap='strap')
    k.m.grid(S.mat, np.array([[c+(math.cos(a)*.115*r*(1-.18*max(0, -math.sin(a))*r), -y-.004, math.sin(a)*.180*r) for a in A] for r, y in R]), np.array([[(.2+a*.1, S.v('strap', .2+.6*r)) for a in A] for r, y in R]), np.array([[(.62, .85, 1., 1.05, 1.1, 1.1)[g]*(.9+.15*chance(g, u)) for u in range(25)] for g in range(6)])[..., None]*np.ones(3), True, flip=False)
    k.round([c+(0, -.066, .055), c+(0, -.088, .0), c+(0, -.092, -.035), c+(0, -.070, -.048)], [.008, .012, .017, .008], 'strap', 6, 1.1, (False, False), cap='strap')
    for s in (-1, 1): k.round([c+(s*.020, -.068, .052), c+(s*.050, -.064, .066), c+(s*.082, -.050, .046)], [.006, .009, .004], 'strap', 5, 1.1, (False, False), cap='strap'); k.round([c+(s*.024, -.066, .020), c+(s*.048, -.064, .008), c+(s*.074, -.052, .020)], [.004, .0055, .003], 'strap', 5, .16, (False, False), cap='strap')
    k.round([c+(-.034, -.058, -.092), c+(0, -.064, -.086), c+(.034, -.058, -.092)], [.003, .0065, .003], 'strap', 5, .16, (False, False), cap='strap')


def arms(k, i, d=.35):
    """Two arms from the wall, each through one eye of a clothes line that hangs clear of it."""
    for s in (-1, 1): k.round([(s*.790, 0, .772), (s*.790, -d-.125, .790)], [.013, .010], 'beam0', 7); k.rail((s*.790, -.012, .60), (s*.790, -.012, .92), .05, .03); k.round([(s*.790, -.02, .62), (s*.790, -d*.55, .775)], .011, 'beam0', 6)


def nailed(k, i):
    """A string of onions: their dry necks plaited, a loop at the top, each bulb close against the plait."""
    k.rope([(0, 0, .010), (.012, 0, -.005), (.004, 0, -.030), (0, 0, -.045), (-.004, 0, -.030), (-.012, 0, -.005), (0, 0, .010)], .0036, 1., 4, False); L = .24+.08*chance(i, 1); k.round([(0, 0, -.035), (.004, 0, -L*.5), (0, 0, -L-.02)], [.009, .011, .005], 'braid', 6, (.95, .86, .60), (True, True))
    for j in range(9): a = j*2.4+i; d = np.array((math.cos(a), math.sin(a), 0)); z = -.075-(L-.07)*j/8; g = .85+.3*chance(j, i); p = d*.006+Z*(z+.024); k.turned(p, d*.75-Z, [(0, .0045), (.014*g, .0075), (.026*g, .0205*g), (.040*g, .0235*g), (.054*g, .015*g), (.060*g, .003)], 'reed', 9, ((.80, .48, .26), (.86, .60, .34), (.66, .34, .28))[(j+i) % 3]*np.array(1.)*(.85+.3*chance(j, i, 2)), (False, False), grain=True)


def pan(k, i): k.turned((0, .006, -.27), (0, -1, .06), [(0, .070), (.004, .088), (.030, .100), (.032, .094, .7), (.010, .080, .5), (.007, .003, .5)], 'strap', 16, .8, (True, False), grain=False); k.round([(0, -.004, -.18), (0, .004, -.10), (0, .002, -.030)], [.010, .007, .008], 'strap', 6, .9, (False, False), cap='strap'); k.round([(math.sin(a)*.013, .002, -.018+math.cos(a)*.015) for a in np.linspace(0, math.tau, 9)], .0036, 'strap', 5, .9, (False, False), cap='strap')


def urn(k, i): k.turned((0, 0, 0), Z, [(0, .075), (.018, .082), (.028, .045), (.050, .040), (.10, .095), (.19, .125), (.27, .105), (.325, .055), (.345, .062)], 'strap', 16, 1., (True, False), grain=False); k.turned((0, 0, .340), Z, [(0, .066), (.012, .070), (.045, .040), (.060, .014), (.075, .020), (.090, .010)], 'strap', 14, .9, (False, True), grain=False); [k.round([(s*.110, 0, .165), (s*.142, 0, .172), (s*.166, 0, .200), (s*.172, 0, .235), (s*.162, 0, .268), (s*.138, 0, .288), (s*.105, 0, .290), (s*.078, 0, .282)], .009, 'strap', 6, 1., (False, False), cap='strap') for s in (-1, 1)]; k.wind((0, 0, .335), .058, 2, .006, k.dye[0], seg=10)
def cushion(k, i): k.pad(0, 0, 0, .50, .44, .11, k.dye[i % 5], k.dye[(i+1) % 5])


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
    S = k.S; X = np.linspace(-W/2+.05, W/2-.05, 9); Y = np.linspace(-L+.07, -.06, 11); full = lambda x, y: H+.045+.022*math.cos(x*3)+.010*math.sin(7*y+4*x)      # a stuffed tick, dented; then a blanket that lies on it and hangs over both rails
    k.slab(-W/2+.05, W/2-.05, -L+.07, -.06, H-.10, H+.03, 'cloth', 'cloth', (.74, .66, .52), 't'); k.m.grid(S.mat, np.array([[(x, y, full(x, y)-.03*(abs(x) > W/2-.06)) for x in X] for y in Y]), np.array([[(x/2, S.v('cloth', abs((y/S.tall('cloth')+1) % 2-1))) for x in X] for y in Y]), np.array([[np.array((.84, .77, .62))*(.85+.2*chance(u, v)) for u in range(9)] for v in range(11)]), True)
    T = [(-W/2-.035, -.30), (-W/2-.032, -.16), (-W/2-.012, .02), *[(x, None) for x in np.linspace(-W/2+.06, W/2-.06, 9)], (W/2+.012, .02), (W/2+.032, -.16), (W/2+.035, -.30)]; Y = np.linspace(-L+.10, -.66, 15); G = np.array([[(x+(.018*math.sin(17*y+x) if z is not None else 0)*(1 if x > 0 else -1), y+.04*math.sin(3*x), (full(x, y)+.012+.008*math.sin(9*x+5*y)) if z is None else H+(z*(1+.12*math.sin(5*y))*min(1, .30+(y+L-.10)/.30) if z < 0 else z)) for x, z in T] for y in Y]); C = np.array([[np.array(k.dye[0] if v not in (12, 13) else k.dye[1])*(.80+.22*chance(u, v)+.08*math.sin(13*G[v, u, 1])) for u in range(len(T))] for v in range(15)]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]; k.m.grid(S.mat, G, np.array([[(r/2, S.v('cloth', abs((y/S.tall('cloth')+1) % 2-1))) for r in run] for y in Y]), C, True)
    k.round([(x, -.62, full(max(-W/2+.06, min(W/2-.06, x)), -.62)+.020) for x in np.linspace(-W/2+.04, W/2-.04, 9)], .030, 'cloth', 8, k.dye[1], squash=.7, cap='cloth'); k.pad(0, -.27, H+.05, .62, .36, .13, (.88, .80, .66), k.dye[1])


SMALL = dict(papers=('book',), kitchen=('bowl', 'jug', 'powder', 'loaf', 'basket', 'jar', 'pouch', 'bowl'), household=('jug', 'bowl', 'cloth', 'pouch', 'box', 'basket', 'candle'), stores=('jar', 'powder', 'bottle', 'basket', 'pouch', 'jar', 'powder', 'box'), tools=('box', 'bowl'), offerings=('bowl', 'basket', 'candle', 'bowl', 'jug'))
SMALL['pitch'] = ('jug', 'box', 'bowl', 'basket', 'box')
SMALL['for sale'] = ('jar', 'bottle', 'pouch', 'cloth', 'basket', 'powder', 'jug', 'box')
TALL = dict(pouch=.14, powder=.08, mortar=.16, cutherbs=.05, openbook=.05, ink=.22, papers=.02, book=.26, lying=.16, bowl=.07, jug=.22, jar=.28, bottle=.29, basket=.15, loaf=.10, box=.11, cloth=.11, candle=.12, scroll=.04, plate=.20)
WIDE = dict(pouch=.16, powder=.19, mortar=.16, cutherbs=.32, openbook=.33, ink=.12, papers=.20, book=.045, lying=.27, bowl=.19, jug=.20, jar=.22, bottle=.09, basket=.22, loaf=.22, box=.20, cloth=.31, candle=.12, scroll=.30, plate=.20)


def made(word, make, i=0):
    """The stand-in as a mesh, shaded."""
    k = K(make); w, _, more = word.partition(':'); globals()[w](k, i, *([more] if more else [])); shade.place({word: k.m}, [(word, (0, 0, 0), 0., 1., None)], [], low=.46, reach=.30, near=.004) if word in ('table', 'counter', 'bed', 'hearth', 'window') else None; return k.m


def fill(tops, seed=0, amount=.8, goods=None, back=True):
    """Where stand-ins go on a piece's flat places: rows (word, which, x, y, z, turn)."""
    out = []
    for n, t in enumerate(tops):
        x0, y0, x1, y1 = t['box']; head = t.get('head') or 1.; kinds = SMALL.get(goods or t['goods'][0], SMALL['household']); x = x0+.03; j = 0; deep = y1-y0
        if amount <= 0: continue
        if 'papers' in t['goods'] and goods is None:
            while x < x1-.05:                             # books in runs, tight together, one leaning at the end of a run, a pile, a small gap
                q = chance(j, n, seed)
                if head > .27:
                    for g in range(3+int(9*chance(j, seed, n, 2))):
                        b = int(97*chance(j, seed, n, g)) % 24; t = thick(b)
                        if x+t > x1-.01: break
                        out.append(('book', b, x+t/2, y1-.012-.02*chance(g, j, 3), tops[n]['z'], 0.)); x += t+.0012
                    if x < x1-.11: b = int(97*chance(j, n)) % 24; out.append(('lean', b, x+thick(b)/2+.004, y1-.02, tops[n]['z'], math.pi*0.)) if q > .35 else None; x += .105 if q > .35 else .02
                if x < x1-.30 and q > .25 and head > .2 or (head <= .27 and x < x1-.28): out.append(('lying', int(24*chance(j, n, 5)), x+.145, (y0+y1)/2, tops[n]['z'], .2*(q-.5))); x += .29
                elif q > amount: x += .10
                x += .012; j += 1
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
