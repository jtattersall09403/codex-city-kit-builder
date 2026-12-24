"""Shop, bookshop and workshop: what stands where the work or the selling is done."""
import math
import numpy as np
from lite import craft
from make import chance, Z
from register import shape
from pieces.common import case, drawer, legs
from pieces.shelves import shells


@shape('hanging rail over a counter', 'CounterRail', 'hung', (1.24, .14, .62), tried='no rail to hang goods from is held but iron meat hooks', rooms='over a shop\'s counter, a stall, a kitchen table', wall=False, hang=1.95, stand=False, note='hangs from the ceiling or a beam 0.62 over its lowest point; not over a floor people walk')
def _(k):
    z = .10; y = -.07; k.rail((-.62, y, z), (.62, y, z), .036, .040)
    for s in (-1, 1):
        x = s*.46
        if k.imp or k.dun: craft.chain(k.m, [(x, y, z+.02), (x, y, .60)], k.S, 'strap', .075, .010); craft.hoop(k.m, (x, y, z), (1, 0, 0), .029, .040, .020, k.S, 'strap', gauge=.004)
        else: k.rope([(x, y, z+.018), (x+.004, y, .35), (x, y, .60)], .009); k.tie((x, y, z), (1, 0, 0), .038, .044, 3, .008)
        k.turned((x, y, .588), Z, [(0, .022), (.012, .030), (.030, .030)], 'beam0', 7) if not k.dun and not k.imp else k.turned((x, y, .600), Z, [(0, .030), (.006, .030)], 'strap', 8, grain=False)
    for i, x in enumerate(np.linspace(-.54, .54, 7)):
        k.round([(x, y, z+.024), (x+.0, y-.022, z+.014), (x, y-.020, z-.030), (x, y+.004, z-.062), (x, y+.026, z-.044)], [.0055, .0055, .0055, .005, .003], k.pick('bone', 'strap', 'strap', 'strap'), 5, cap='strap'); k.spot('anything with a loop: a bag, a pan, a string of onions', (x, y, z-.062))


@shape('open sack stand', 'SackStand', 'shelf', (1.02, .46, .62), tried='held sacks are shut and lie on the floor', rooms='a shop, a mill, a market stall, a kitchen store', stand=[0., -.95])
def _(k):
    W, D = 1.0, .44; x = W/2-.022
    for s in (-1, 1): k.upright(s*x, -.415, 0, .47, .040, (0, -1)); k.upright(s*x, -.030, 0, .60, .040); k.rail((s*x, -.415, .10), (s*x, -.03, .10), .028, ends=(False, False)); k.rail((s*x, -.415, .43), (s*x, -.03, .52), .028, ends=(False, False)); k.joint((s*x, -.435, .43), (0, -1, 0), (0, 0, 1), .040)
    k.rail((-x, -.415, .43), (x, -.415, .43), .030, ends=(False, False)); k.rail((-x, -.030, .54), (x, -.030, .54), .030, ends=(False, False)); k.deck(-x, x, -.42, -.02, .12, .020, keep=False, bear=False)
    grain = [(.86, .70, .42), (.62, .30, .20), (.90, .86, .74)] if not k.dun else [(.80, .62, .34), (.44, .22, .20), (.86, .80, .68)]
    for i, c in enumerate((-.32, 0., .32)):
        q = np.array((c, -.222, .12)); col = np.array(((.86, .78, .62), (.78, .70, .56), (.90, .84, .70))[i])*(.9 if k.poo else 1.); h = .36+.02*(i % 2); sag = lambda a, j: 1+.05*math.sin(3*a+i*2+j)
        A = np.linspace(0, math.tau, 15); R = [(0., .118, .7), (.03, .146, .8), (.14, .152, .95), (.27, .140, 1.), (h, .136, 1.), (h+.030, .150, 1.05)]; S = k.S; t = k.tone(1., .05)
        G = np.array([[q+(math.cos(a)*r*sag(a, j)*1.0, math.sin(a)*r*1.12*sag(a, j), z*(1+.04*math.sin(2*a+i))) for a in A] for j, (z, r, _) in enumerate(R)]); run = np.r_[0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(R, R[1:])])]/S.tall('cloth')
        U = np.stack(np.broadcast_arrays((np.abs(A/math.pi-1)*.24+.3*i)[None], S.v('cloth', np.abs((run+1) % 2-1))[:, None]), -1); fold = np.array([[u*(.93+.07*math.sin(6*a+j)) for a in A] for j, (_, _, u) in enumerate(R)]); k.m.grid(S.mat, G, U, fold[..., None]*col*t, True)
        k.m.grid(S.mat, np.array([[q+(math.cos(a)*r*sag(a, 4), math.sin(a)*r*1.12*sag(a, 4), z*(1+.04*math.sin(2*a+i))) for a in A] for z, r in ((h-.07, .134), (h, .135), (h+.030, .150), (h+.014, .171), (h-.026, .169))]), U[[2, 3, 4, 3, 2]], (fold[[1, 3, 4, 5, 4]]*np.array([.5, .7, 1.02, 1., .8])[:, None])[..., None]*col, True, flip=True)
        k.loose(q+(0, 0, h-.062), .262, .294, .060, 'clay', np.array(grain[i])*1.0, 14, i+3, .03)


@shape('scroll rack', 'ScrollRack', 'shelf', (.80, .32, 1.24), tried='the pigeonhole case of Gideon is 1.90 wide and stands for a trading house; the Dunmer roll rack is 2.62 high', rooms='a bookshop, a scholar, a temple\'s store')
def _(k):
    W, D, H = .80, .31, 1.22; a, b, y, z0 = case(k, W, D, H, goods=('papers', 'household'), fits='books lying flat, a lamp', lining=False); lo, hi = z0+.034, H-.05; n, m = 4, 6; yb = -.02; yf = -D+.030
    if k.arg:                                            # clay pipes bedded in their frame, as a potter's house would do it
        r = (b-a)/n/2; q = 0; z = lo+r*.96; yf = -D+.048; holes = []
        while z+r*.8 < hi:
            for i in range(n-(q % 2)): x = a+r*(1+q % 2)+i*2*r; k.turned((x, yb, z), (0, -1, 0), [(-yf+yb-.03, r*.97, .85), (-yf+yb+.004, r*.96, 1.05), (-yf+yb, r*.87, .95), (.02, r*.80, .3)], 'clay', 8, (.95, .90, .84), (False, False), grain=False); holes.append([(x+r*.9*math.cos(t), yf+.022, z+r*.9*math.sin(t)) for t in np.linspace(0, math.tau, 9)[:-1]]); k.spots.append(dict(word='scroll', at=[round(x, 3), round((yf+yb)/2, 3), round(z-r*.7, 3)], lies='along'))
            z += 2*r*.875; q += 1
        P = [(a-.01, yf+.022, lo-.02), (b+.01, yf+.022, lo-.02), (b+.01, yf+.022, hi+.02), (a-.01, yf+.022, hi+.02)]; F = np.concatenate([P]+holes); S = k.S; w = (F[:, 2]-F[0, 2])/S.tall('clay')
        k.m.poly(S.mat, P, np.column_stack((F[:, 0]/S.metres, S.v('clay', .5+.4*np.sin(w*.8)))), (.55, .47, .40), holes)
        return
    c = (b-a)/n; r = (hi-lo)/m
    for i in range(1, n): k.board(a+c*i-.005, a+c*i+.005, yf, yb, lo, hi, 'paint' if k.dun else None, ends=(False, False), arris=.002)
    for j in range(m):
        if j: k.board(a, b, yf+.002, yb, lo+r*j-.005, lo+r*j+.005, 'paint' if k.dun else None, ends=(False, False), arris=.002) if not (k.poo and j == 3) else [k.board(a+c*i, a+c*(i+1), yf+.002, yb, lo+r*j-.005, lo+r*j+.005) for i in (0, 1, 3)]
        else: k.board(a, b, yf+.002, yb, lo-.012, lo, ends=(False, False))
        for i in range(n): k.spots.append(dict(word='scroll', at=[round(a+c*(i+.5), 3), round((yf+yb)/2, 3), round(lo+r*j+.006, 3)], lies='along'))


@shape('map case', 'MapCase', 'shelf', (.96, .60, .88), tried='nothing held has drawers wide and shallow enough for a chart', rooms='a scholar, a captain, a boat builder')
def _(k):
    W, D, H = .94, .54, .86; a, b, y, z0 = case(k, W, D, H, floor=.26, goods=('papers', 'household'), fits='a chart held flat, a lamp'); lo, hi = z0+.034, H-.058; n = 5; r = (hi-lo)/n
    for i in range(n): drawer(k, a, b, lo+r*i, lo+r*(i+1), y, 2, .022 if i == 3 else 0.)


@shape('reading slope', 'ReadingSlope', 'top', (.52, .40, .24), tried='the lectern of Gideon stands on the floor; no slope for a desk is held', rooms='on a table or a counter: a scholar, a bookshop, a temple, a home with books', wall=False, stand=False, note='stands on a table; its foot is the table\'s top')
def _(k):
    W, D, h0, h1 = .50, .38, .050, .220; x = W/2-.012
    for s in (-1, 1):
        if k.arg or k.poo: k.round([(s*x, -D+.02, .012), (s*x, -.012, .012)], .012, 'beam1', 6); k.round([(s*x, -.02, .0), (s*x, -.02, h1-.016)], .011, 'beam0', 6); k.round([(s*x, -D+.014, h0-.02), (s*x, 0, h1-.012)], .011, 'beam0', 6); k.tie((s*x, -.02, .016), (0, 1, 0), .026, .030, 3, .0035); k.tie((s*x, -D+.03, .022), (0, 1, 0), .026, .040, 3, .0035)
        else: k.plate([(-D+.010, 0), (-D+.09, 0), (-D+.12, .018), (-.12, .018), (-.09, 0), (-.004, 0), (-.004, h1-.014), (-D+.010, h0-.014)], s*x-.009, s*x+.009, 'paint' if k.dun else None)
    n = 2; f = craft.unit(np.array((0, D, h1-h0))); up = np.cross((1., 0, 0), f); p0 = np.array((0, -D, h0)); L = math.hypot(D, h1-h0)
    if k.arg:
        q = [p0+up*.0+(sx*W/2, 0, 0)+f*t for sx, t in ((-1, 0), (1, 0), (1, L), (-1, L))]; k.sheet(*q, 'reed'); k.sheet(*[p-up*.012 for p in (q[1], q[0], q[3], q[2])], 'reed', .7); [k.round([q[i], q[j]], .009, 'beam0', 6) for i, j in ((0, 1), (3, 2))]; [k.ribbon([q[i]+up*.002, q[j]+up*.002], .020, up, 'braid') for i, j in ((0, 3), (1, 2))]
    else:
        for i in range(n): c = p0+f*(L*(i+.5)/n); k.bar(c-(W/2, 0, 0)-up*.008, c+(W/2, 0, 0)-up*.008, L/n-.003, .016, f'board{i}' if not k.poo or i else 'paint', up=up)
        if k.imp or k.dun: c = p0+f*(L*.53); w = W*.38; q = [c+(sx*w, 0, 0)+f*t+up*.0008 for sx, t in ((-1, -L*.34), (1, -L*.34), (1, L*.34), (-1, L*.34))]; k.sheet(*q, 'cloth', k.dye[1 if k.imp else 0]); [k.pin(p+up*.001, up, .004, 'strap') for p in q]
    c = p0+f*.012+up*.012; k.bar(c-(W/2-.01, 0, 0), c+(W/2-.01, 0, 0), .014, .026, None if not k.arg else 'beam0', up=up); k.spot('open book', p0+f*L*.5+up*.004, 'slopes to the front'); k.solid(-W/2, W/2, -D, 0, 0, h0); k.m.hull([p+(0, 0, 0) for p in np.array([(-W/2, -D, 0), (W/2, -D, 0), (W/2, 0, 0), (-W/2, 0, 0), (-W/2, -D, h0), (W/2, -D, h0), (W/2, 0, h1), (-W/2, 0, h1)])])


@shape('book ladder', 'BookLadder', 'store', (.44, .62, 1.92), tried='held ladders are 3 m and more and go through a ceiling', rooms='against a run of tall shelves', stand=[0., -1.05])
def _(k):
    H, D = 1.88, .54; x = .185; at = lambda z: -D+(D-.03)*z/H
    for s in (-1, 1):
        if k.arg or k.poo: k.round([(s*(x+.012), at(0)-.0, 0), (s*(x+.004), at(.9)+.006, .9), (s*x, at(H), H)], [.024, .022, .018], 'beam1', 7)
        else:
            k.bar((s*x, at(0), 0), (s*x, at(H), H), .028, .062, None, up=(0, 1, 0))
            k.turned((s*x, at(H)+.008, H+.0), (0, 0, 1), [(0, .014), (.012, .020), (.024, .012), (.028, .003)], 'beam0' if k.imp else 'strap', 7, grain=None if k.imp else False)
    for i, z in enumerate(np.arange(.24, H-.1, .27)):
        y = at(z)
        if k.arg: k.round([(-x-.02, y, z), (x+.02, y, z)], .016, 'beam0', 6); k.round([(-x+.016, y-.030, z+.002), (x-.016, y-.030, z+.002)], .015, 'beam1', 6); [k.tie((s*(x+.006), y-.006, z), (0, 0, 1), .044, .050, 3, .005) for s in (-1, 1)]
        elif k.poo: k.board(-x-.02+.015*(i % 2), x+.03-.02*(i % 3), y-.055, y+.020, z-.011, z+.011, 'paint' if i == 3 else None) if i != 4 else k.round([(-x-.03, y, z), (x+.03, y, z+.012)], .017, 'beam1', 6); [k.tie((s*(x+.004), y, z), (0, 0, 1), .046, .056, 2, .006) for s in (-1, 1)]
        else: k.board(-x+.012, x-.012, y-.058, y+.040, z-.011, z+.011, 'paint' if k.dun else None, ends=(False, False)); [k.pin((s*(x+.014), y, z), (s, 0, 0), .006) for s in (-1, 1)]
    k.m.hull([(s*.2, y, z) for s in (-1, 1) for y, z in ((-D-.03, 0), (-D+.08, 0), (0, H), (-.07, H))])


# ---- the workshop ----
def trestle(k, x, y, W, H):
    """A trestle across x: a beam on two pairs of legs."""
    k.rail((x, y-W/2, H-.03), (x, y+W/2, H-.03), .060, .060)
    for s in (-1, 1):
        c = y+s*(W/2-.07)
        for q in (-1, 1): k.bar((x+q*.17, c+s*.02, 0), (x+q*.018, c, H-.035), .032, .040, None, up=(0, 1, 0), ends=(True, False)) if not (k.arg or k.poo) else k.round([(x+q*.17, c+s*.02, 0), (x+q*.018, c, H-.02)], [.019, .017], 'beam1', 6)
        k.rail((x-.12, c+s*.012, H*.34), (x+.12, c+s*.012, H*.34), .026)
        if k.arg or k.poo: k.tie((x, c, H-.045), (0, 1, 0), .070, .066, 3, .006)
        else: k.pin((x, c+s*.026, H-.08), (0, s, 0), .007)
    k.solid(x-.16, x+.16, y-W/2, y+W/2, 0, H)


def curl(k, c, r, w, yaw, turns_=1.3, col=1., lift=0.):
    """One shaving: a ribbon rolled up on itself, both its faces drawn."""
    A = np.linspace(0, turns_*math.tau, max(4, round(turns_*5))); x, y = np.array((math.cos(yaw), math.sin(yaw), 0)), np.array((-math.sin(yaw), math.cos(yaw), 0)); S = k.S; c = np.asarray(c, float); u0 = chance(k.n, 4); k.n += 1
    P = [c+y*(math.sin(a)*r*(1+.10*a))+Z*(r+lift-math.cos(a)*r*(1+.03*a))+x*.006*a for a in A]; run = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(P, P[1:])])]/S.metres; v = [S.v('cloth', q) for q in (.2, .2+min(.5, w/S.tall('cloth')))]; col = np.asarray(col)*(.92, .74, .50)
    G = np.array([[p-x*w/2, p+x*w/2] for p in P]); U = np.array([[(u0+q, v[0]), (u0+q, v[1])] for q in run]); k.m.grid(S.mat, G, U, k.tone(col), True); k.m.grid(S.mat, G, U, k.tone(np.asarray(col)*.72), True, flip=True)


PALE = dict(arg=(1., .92, .76), imp=(1., .90, .76), dun=(1., .84, .78), poo=(1., .94, .82))


def heap(k, c, W, D, H, seed, col):
    """A poured heap: knolls and hollows, a darker foot, no straight edge."""
    c = np.asarray(c, float); n = 18; A = np.linspace(0, math.tau, n+1); S = k.S; rim = lambda i: .84+.16*math.sin(3*A[i % n]+seed)*.6+.14*(chance(i % n, seed)-.5)
    R = [(1., 0.), (.86, .22), (.62, .62), (.32, .92), (0., 1.)]; G = np.array([[c+(math.cos(a)*W/2*r*rim(i), math.sin(a)*D/2*r*rim(i), H*h*(1+(.55*(chance(i % n, j, seed)-.5) if 0 < j < 4 else 0))) for i, a in enumerate(A)] for j, (r, h) in enumerate(R)])
    U = np.stack((.3+(G[..., 0]-c[0])/S.metres, S.v('cloth', np.abs(((G[..., 1]-c[1])/S.tall('cloth')+.5) % 2-1))), -1); t = np.array([[(.78, .92, 1., 1.04, 1.04)[j]*(.88+.24*chance(i % n, j, seed, 2)) for i in range(n+1)] for j in range(5)])
    k.m.grid(S.mat, G, U, t[..., None]*col, True)


def dust(k, c, W, D, H, seed, col=None):
    """Sawdust: a low uneven heap, and the crumbs of it lying thinner and thinner round its edge."""
    col = np.array(col or dict(arg=(.60, .44, .27), imp=(.62, .43, .27), dun=(.54, .35, .24), poo=(.55, .47, .36))[k.make]); heap(k, c, W, D, H, seed, col)
    for i in range(26):
        a = i*2.4; q = .44+.22*chance(i, seed, 3); g = .006+.012*chance(i, seed, 4); p = np.array(c, float)+(math.cos(a)*W*q, math.sin(a)*D*q, .0015); e = np.array([p+(math.cos(a+t)*g*u, math.sin(a+t)*g*u, .003*(j == 1)) for j, (t, u) in enumerate(((0, 1.6), (1.7, .9), (3.3, 1.3), (4.7, .8)))]); k.patch(e, Z, 'cloth', col*(.85+.3*chance(i, 6)))


@shape('sawdust on the floor', 'Sawdust', 'heap', (.72, .50, .06), tried='no dust or chip is held', rooms='under any bench or trestle where wood is cut', wall=False, stand=False)
def _(k):
    dust(k, (-.04, -.22, 0), .50, .36, .046, 3); dust(k, (.19, -.15, 0), .20, .15, .014, 5)
    for i in range(9): a, r = i*2.4, .10+.15*chance(i, 3); curl(k, (math.cos(a)*r*1.25-.02, -.22+math.sin(a)*r*.85, .016*(1-r*2.5)), .011+.006*chance(i, 5), .014, a, .6+.5*chance(i, 7), PALE[k.make])


@shape('heap of shavings', 'Shavings', 'heap', (.62, .46, .17), tried='no dust or chip is held', rooms='beside a joiner\'s bench, a cooper, a boat builder', wall=False, stand=False)
def _(k):
    dust(k, (0, -.22, 0), .48, .36, .085, 7)
    for i in range(30): a, r = i*2.4, .25*math.sqrt(chance(i, 3)); curl(k, (math.cos(a)*r*1.05, -.22+math.sin(a)*r*.80, .088*(1-(r/.26)**1.6)), .016+.014*chance(i, 5), .020+.014*chance(i, 6), a+chance(i, 8)*2, .7+.7*chance(i, 7), np.array(PALE[k.make])*(.85+.15*chance(i, 9)))


@shape('heap of offcuts', 'Offcuts', 'heap', (.62, .42, .26), tried='held wood is whole logs', rooms='under a bench, beside a hearth, a joiner, a boat builder', wall=False, stand=False)
def _(k):
    for i in range(17):
        a = chance(i, 2)*math.pi; L = .13+.17*chance(i, 4); r = (1-i/20)*.17; c = np.array((math.cos(i*2.4)*r*1.0, -.21+math.sin(i*2.4)*r*.50, .013+.0105*i)); d = np.array((math.cos(a), math.sin(a)*.6, (chance(i, 6)-.5)*.38))*L/2; w, h = .035+.045*chance(i, 7), .012+.020*chance(i, 8)
        k.bar(c-d*(1, 1, .5), c+d*(1, 1, .5), w, h, ('paint' if i % 6 == 4 and not k.arg else None), np.array(PALE[k.make])*(1. if i % 3 else .85), up=(.2*(chance(i, 9)-.5), .3*(chance(i, 5)-.5), 1), arris=.002)
    for i in range(5): k.round([(-.24+.11*i, -.36+.03*(i % 2), .010), (-.18+.11*i, -.31-.05*(i % 2), .012)], .008, 'beam1', 5)
    k.solid(-.24, .24, -.36, -.06, 0, .15)


@shape('narrow workbench', 'Workbench', 'table', (1.10, .62, .92), tried='the held workbenches are Nordic, or 1.9 wide', rooms='a joiner, a cobbler, a carver, a boat builder\'s corner')
def _(k):
    W, D, H = 1.10, .54, .84; x, y0, y1 = legs(k, W-.10, D, H-.050, .062, .20); 
    for i, (a, b) in enumerate(((-D, -.36), (-.355, -.18), (-.175, -.004))): k.board(-W/2+.006*(i % 2), W/2-.008*(i == 1), a, b, H-.050, H-.0015*i, f'board{i%2}', (1., .96, .90))
    k.top(-W/2+.02, W/2-.02, -D+.02, -.02, H, ('tools',), 'a plane, a hammer, a bowl of pegs', True); k.deck(-x+.02, x-.02, y0+.01, y1, .225, .020, ('stores', 'tools'), 'offcuts, a basket 0.30 across', bear=False)
    if not k.arg and not k.poo:                          # the vice at its left end
        k.board(-W/2+.04, -W/2+.34, -D-.050, -D-.016, H-.17, H-.012); k.turned((-W/2+.19, -D-.004, H-.105), (0, -1, 0), [(0, .017), (.050, .017), (.052, .024), (.064, .024)][:2] if 0 else [(.044, .024), (.052, .026), (.060, .024)], 'beam0', 8, grain=True); k.round([(-W/2+.19, -D-.054, H-.19), (-W/2+.19, -D-.054, H-.03)], .008, 'beam0', 6)
    else: k.board(-W/2+.10, -W/2+.14, -D+.08, -.10, H-.002, H+.055); k.tie((-W/2+.12, -.40, H+.0), (0, 1, 0), .046, .116, 3, .006) if k.arg else k.tie((-W/2+.12, -.36, H+.0), (0, 1, 0), .046, .116, 2, .008)
    for i in range(5): px = -.10+.13*i; k.patch([(px+.011*math.cos(a), -D+.07+.011*math.sin(a), H+.0006) for a in np.linspace(0, math.tau, 7)[:-1]], (0, 0, 1), 'end', .16)
    k.turned((.29, -D+.07, H-.01), Z, [(0, .010), (.052, .010), (.056, .015), (.066, .013)], 'beam0', 6); dust(k, (.18, -.20, H-.001), .34, .22, .010, 9)
    for i in range(5): curl(k, (.08+.07*i, -.24+.08*(i % 2), H+.002), .012+.004*(i % 3), .018, i*1.7, .9, PALE[k.make])


@shape('boat\'s rib on trestles', 'BoatRib', 'store', (1.56, .62, 1.12), tried='no half-made work is held', rooms='a boat builder, a quay shed, a joiner\'s yard', wall=False, stand=[0., -1.15])
def _(k):
    for s in (-1, 1): trestle(k, s*.44, -.31, .56, .66)
    T = np.linspace(-1, 1, 13); P = [(t*.74, -.36, .700+.34*abs(t)**2.3) for t in T]; craft.bent(k.m, P, .070, .085, k.S, 'beam0', (0, 1, 0), .006, 1., k.tone(PALE[k.make]), 5)      # shaped
    Q = [(t*.66-.03, -.17, .690+.24*abs(t)**2.) for t in np.linspace(-1, 1, 9)]; k.round(Q, [.030, .036, .042, .046, .048, .046, .042, .038, .034], 'beam1', 7)                 # the next one, still in its bark
    for t in (-.5, .5): k.board(t*.74-.05, t*.74+.05, -.395, -.12, .755+.07, .775+.07) if 0 else None
    for x in (-.44, .44): (k.tie((x, -.36, .725), (1, 0, 0), .080, .100, 3, .007) if k.arg or k.poo else k.board(x-.06, x+.06, -.440, -.405, .662, .760))
    for i, x in enumerate((-.20, -.05, .10)): k.ribbon([(x, -.3955, .672), (x+.004, -.3955, .735)], .004, (0, -1, 0), 'cloth', (.20, .16, .14))
    dust(k, (.05, -.33, 0), .70, .44, .022, 4)
    for i in range(12): a, r = i*2.4, .10+.24*chance(i, 3); curl(k, (math.cos(a)*r*1.2, -.32+math.sin(a)*r*.8, .008), .014+.012*chance(i, 5), .024, a, .6+.7*chance(i, 7), PALE[k.make])


@shape('chair with no seat', 'ChairUnfinished', 'store', (.50, .52, .96), tried='no half-made work is held', rooms='a joiner, a weaver of seats, a home that mends its own', wall=False, stand=False, note='nobody sits on it: it has no seat yet')
def _(k):
    x = .205; yf, yb = -.46, -.06; S = .44; col = PALE[k.make]
    for s in (-1, 1):
        k.round([(s*x, yf, 0), (s*x, yf, .20), (s*x, yf, S+.02)], [.017, .021, .018], 'beam0', 7, col); k.round([(s*x, yb-.02, 0), (s*x, yb-.03, S), (s*(x-.006), yb+.035, .94)], [.018, .021, .015], 'beam0', 7, col)
        for z in (.16, .30, S-.03): k.round([(s*x, yf, z), (s*x, yb-.03, z)], .0105 if z < .4 else .014, 'beam0', 6, col, (False, False))
    for y in (yf, yb-.03):
        for z in ((.20, S-.02) if y == yf else (.24, S-.02)): k.round([(-x, y, z), (x, y, z)], .0105 if z < .4 else .014, 'beam0', 6, col, (False, False))
    for i, z in enumerate((.60, .74, .87)): y = yb-.03+.065*(z-S)/.5; k.bar((-x+.008, y, z), (x-.008, y, z), .014, .058, None, col, arris=.004, ends=(False, False)) if i < 2 else None
    for i in range(6): t = -.165+i*.022; k.round([(t, yf-.014, S-.022), (t, yf+.01, S-.004), (t, yb-.04, S-.006), (t, yb-.016, S-.022)], .0085, 'bark', 5, caps=(False, False))      # the seat is begun: six withies are on
    k.rope([(-.055, yb-.03, S-.004), (-.02, yb-.05, S-.05), (-.03, yb-.10, S-.18), (.0, yb-.14, .10), (.05, yb-.18, .012), (.12, yb-.22, .008)], .006, 1., 4)
    k.bar((-.10, -.30, .024), (.12, -.20, .024), .055, .014, None, col); k.solid(-.22, .22, -.48, -.05, 0, .46); k.solid(-.22, .22, -.10, 0, .46, .94)


@shape('unfinished basket', 'BasketUnfinished', 'store', (.46, .46, .52), tried='no half-made work is held', rooms='a basket maker, a home, a net maker', wall=False, stand=False)
def _(k):
    c = np.array((0, -.23, 0)); k.basket(c, .115, .145, .150, 1., 14, 1., 'cane', rim=False, belly=1.02); n = 16
    for i in range(n):
        a = i*math.tau/n; q = .85+.3*chance(i, 4); r = lambda t: .143+.055*t*q; d = lambda t, da=0.: c+(math.cos(a+da)*r(t), math.sin(a+da)*r(t), .13+.33*t*q)
        k.round([d(0), d(.55, .03*(i % 3-1)), d(1., .08*(chance(i, 2)-.5))], [.0045, .004, .0028], 'bark', 4, (1., .95, .82), (False, True))
    k.ring(c+(0, 0, .152), .145, .010, 'braid', 14); A = np.linspace(.3, 1.9, 6); k.rope([c+(math.cos(a)*.152, math.sin(a)*.152, .160) for a in -A]+[c+(-.07, -.200, .10), c+(-.10, -.215, .012), c+(-.02, -.222, .006)], .0055, 1., 4)
    for i in range(5): k.round([c+(-.16+.07*i, -.19+.02*(i % 2), .006), c+(-.02+.05*i, -.12-.03*(i % 3), .008)], .0042, 'bark', 4, (1., .95, .82))


@shape('half-carved block', 'CarvedBlock', 'store', (.56, .50, .84), tried='no half-made work is held', rooms='a carver, a shrine\'s workshop, a home', wall=False, stand=[0., -1.0])
def _(k):
    c = np.array((0, -.24, 0)); k.turned(c, Z, [(0, .215), (.05, .195), (.30, .185), (.500, .180)], 'beam1', 12, 1., (False, True)); k.solid(-.18, .18, -.42, -.06, 0, .5); S = k.S; L = .50; H, D = .27, .17; z0 = .50; col = np.array(PALE[k.make]); N = 14
    # A fish coming out of a squared block: its left end is still the block, its right end is done.
    X = [0, .10, .20, .26, .31, .36, .40, .43, .455, .478, .50]; G = []
    for i, x in enumerate(X):
        t = np.clip((x-.16)/.20, 0, 1); t = t*t*(3-2*t); h = np.interp(x, [0, .2, .30, .40, .45, .48, .50], [H, H, H*.90, H*.66, H*.46, H*.30, H*.10]); d = np.interp(x, [0, .2, .30, .40, .46, .50], [D, D, D*.95, D*.74, D*.46, D*.10]); p = 9*(1-t)+2.1*t; ring = []
        for j in range(N+1): a = j*math.tau/N+math.pi/N; q = (abs(math.cos(a))**p+abs(math.sin(a))**p)**(-1/p); ring.append((x-L/2, c[1]+math.cos(a)*q*d/2, z0+H/2-.0+math.sin(a)*q*h/2))
        G.append(ring)
    G = np.array(G); U = np.stack((G[..., 0]/S.metres+.3, S.v('board0', .1+.8*np.broadcast_to(np.abs(np.linspace(0, 2, N+1)-1), G.shape[:2]))), -1); k.m.grid(S.mat, G, U, np.broadcast_to(col, G.shape)*k.tone(1.), True); k.cap(G[0][:-1], np.array((-1., 0, 0)), 'end', col*.95)
    for s in (-1, 1):
        k.turned((.165, c[1]+s*.052, z0+H*.60), (0, s, 0), [(0, .017), (.007, .015), (.010, .006)], 'end' if 0 else 'beam0', 7, col*.62, (False, True))                              # an eye, a gill, the first rows of scales
        k.ribbon([(.115+.014*math.cos(a), c[1]+s*(.066+.004*math.cos(a)), z0+H*.48+.075*math.sin(a)) for a in np.linspace(-1.2, 1.2, 6)], .008, (0, s, 0), 'beam1', .5)
        for i in range(3):
            for j in range(4): x, z = .058-.036*i, z0+H*(.24+.17*j)+.022*(i % 2); y = c[1]+s*D*(.485 if i else .468); k.ribbon([(x+.018*math.cos(a), y+s*.0015, z+.022*math.sin(a)) for a in np.linspace(1.9, 4.4, 4)], .005, (0, s, 0), 'beam1', .45)
    k.ribbon([(-.13, c[1]-D/2-.0012, z0+.05), (-.17, c[1]-D/2-.0012, z0+.13), (-.13, c[1]-D/2-.0012, z0+.22), (-.06, c[1]-D/2-.0012, z0+.235)], .0035, (0, -1, 0), 'cloth', (.22, .16, .14)); k.solid(-.25, .25, c[1]-D/2, c[1]+D/2, z0, z0+H)
    for i in range(9): a = i*2.4; r = .19+.045*chance(i, 3); curl(k, c+(math.cos(a)*r, math.sin(a)*r*.95, .002), .010+.008*chance(i, 4), .018, a, .8, col)
    for i in range(4): curl(k, c+(.10+.02*i, -.12+.035*i, z0+.002), .010, .014, i*1.3, .8, col)
