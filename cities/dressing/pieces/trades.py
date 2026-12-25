"""Shop, bookshop and workshop: what stands where the work or the selling is done."""
import math
import numpy as np
from lite import craft
from make import chance, Z
from shapes import shape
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
        k.m.grid(S.mat, np.array([[q+(math.cos(a)*r*sag(a, j), math.sin(a)*r*1.12*sag(a, j), z*(1+.04*math.sin(2*a+i))) for a in A] for j, z, r in ((4, h-.07, .118), (4, h, .124), (5, h+.030, .150), (5, h+.014, .171), (5, h-.026, .169))]), U[[2, 3, 4, 3, 2]], (fold[[1, 3, 4, 5, 4]]*np.array([.5, .7, 1.02, 1., .8])[:, None])[..., None]*col, True, flip=True)
        k.loose(q+(0, 0, h-.062), .246, .278, .060, 'clay', np.array(grain[i])*1.0, 14, i+3, .03)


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
    G = np.array([[p-x*w/2, p+x*w/2] for p in P]); U = np.array([[(u0+q, v[0]), (u0+q, v[1])] for q in run]); k.m.grid(S.mat, G, U, k.tone(col), True); k.back(.72, .0008)


PALE = dict(arg=(1., .92, .76), imp=(1., .90, .76), dun=(1., .84, .78), poo=(1., .94, .82))


def heap(k, c, W, D, H, seed, col, n=22):
    """A poured heap: knolls and hollows, no two stretches of its edge alike, thinning out to nothing on the floor."""
    c = np.asarray(c, float); A = np.linspace(0, math.tau, n+1); S = k.S; rim = lambda i: .80+.13*math.sin(3*A[i % n]+seed)+.10*math.sin(5*A[i % n]+2*seed)+.22*(chance(i % n, seed)-.5)
    R = [(1., 0.), (.88, .10), (.70, .42), (.45, .80), (.20, .97), (0., 1.)]; G = np.array([[c+(math.cos(a)*W/2*r*(1+(rim(i)-1)*min(1, r*1.3)), math.sin(a)*D/2*r*(1+(rim(i)-1)*min(1, r*1.3)), H*h*(1+(.50*(chance(i % n, j, seed)-.5)+.16*math.sin(2*a+j+seed) if 0 < j < 5 else 0))) for i, a in enumerate(A)] for j, (r, h) in enumerate(R)])
    U = np.stack((.3+(G[..., 0]-c[0]+.4*G[..., 1])/S.metres, S.v('bone', np.abs(((G[..., 1]-c[1]-.3*G[..., 0])/S.tall('bone')+.5) % 2-1))), -1); t = np.array([[(.84, .92, 1., 1.04, 1.06, 1.06)[j]*(.70+.54*chance(i % n, j, seed, 2)) for i in range(n+1)] for j in range(6)])      # grain by grain it is never one colour
    k.m.grid(S.mat, G, U, t[..., None]*col, True)


def dust(k, c, W, D, H, seed, col=None, crumbs=1500, shade_=1.):
    """Sawdust: a low soft mound, all of it covered in loose grain that lies thinner and thinner over the floor beyond. No edge is drawn anywhere: the mound ends under its own grain. Returns the height of the mound over a place."""
    col = np.array(col or dict(arg=(1., .80, .54), imp=(1., .78, .50), dun=(.92, .58, .40), poo=(.90, .80, .62))[k.make]); c = np.asarray(c, float); S = k.S; n = 26; lobes = [(1., 0., 0., 1.), (.55, .22, -.16, .75), (.45, -.25, .15, .6)]
    def high(x, y):
        """Height over (x, y), measured from the mound's middle: three pourings that ran together."""
        return max(H*q*max(0, 1-((x-a*W)/(W*.44*w))**2-((y-b*D)/(D*.44*w))**2)**1.35 for w, a, b, q in lobes)*(1+.25*math.sin(23*x+seed)*math.sin(19*y+2*seed))
    A = np.linspace(0, math.tau, n+1); G = []; T = []; R = [1., .84, .66, .46, .24, 0.]; edge = lambda a: 1+.10*math.sin(3*a+seed)+.07*math.sin(5*a+2.1*seed)+.04*math.sin(9*a+seed)
    for g, r in enumerate(R):                             # a soft outline, lying down on the floor all round
        row = []
        for u, a in enumerate(A): o = r*(1+(edge(a)-1)*r); x, y = math.cos(a)*W*.36*o, math.sin(a)*D*.36*o; row.append(c+(x, y, 0. if g == 0 else high(x, y)+.0022))
        G.append(row); T.append([(.74, .86, .94, 1., 1.04, 1.06)[g]*(.76+.36*chance(i % n, g, seed)) for i in range(n+1)])
    k.m.grid(S.mat, np.array(G), np.array([[(.3+a*.20, S.v('dust', g % 2)) for a in A] for g in range(len(R))]), np.array(T)[..., None]*col*shade_, True)       # the row of grain runs round it, there and back from ring to ring
    P, U, C_ = [], [], []; luck = np.random.default_rng(seed+40)      # chance() falls in step with an angle that is stepped too, and left the front bare
    for i in range(crumbs):                               # loose grain: thick over the outline, fewer and fewer beyond it, coarse chips among the fine
        a = luck.random()*math.tau; e = luck.random(); q = (.34*math.sqrt(e) if i % 6 == 0 else .315-.060*math.log(1-.985*e))*edge(a); x, y = math.cos(a)*W*q, math.sin(a)*D*q; far = max(0., q-.36); g = (.0032+.0050*chance(i, seed, 4)**2)*(1.5 if i % 17 == 0 else 1.)*(1-min(.4, far*2)); b = chance(i, 9)*6; p = c+(x, y, high(x, y)+(.0030 if q < .36 else .0008)); e = .40*g
        P += [p+(math.cos(b)*g, math.sin(b)*g, 0), p+(math.cos(b+2.2)*g, math.sin(b+2.2)*g, e), p+(math.cos(b+4.1)*g, math.sin(b+4.1)*g, e*chance(i, 5))]; U += [(.3, S.v('dust', .4)), (.306, S.v('dust', .4)), (.3, S.v('dust', .5))]; C_ += [col*shade_**.5*(.62+.60*chance(i, 6))]*3
    k.m.tris(S.mat, P, U, np.array(C_)); return lambda x, y: high(x-c[0], y-c[1])


def shaving(k, p, d, L, w, r, col, seed, ground=lambda x, y: 0., steps=(7, 12)):
    """One long thin shaving off a plane, lying where it fell: loose turns that tighten toward its end, always resting on what is under them. Both faces drawn."""
    p, d = np.asarray(p, float), craft.unit(np.array((d[0], d[1], 0.))); s = np.array((-d[1], d[0], 0.)); turns_ = L/(math.tau*r*.8); m = max(steps[0], min(steps[1], round(turns_*steps[0]))); S = k.S; k.n += 1; P = []; bend = 1.6*(chance(seed, 21)-.5)
    for i in range(m+1):
        t = i/m; a = t*turns_*math.tau; q = r*(1.15-.55*t); f = d*math.cos(bend*t)+s*math.sin(bend*t); o = p+f*(t*L*.40+math.sin(a)*q); P.append(np.array((o[0], o[1], p[2]*(1-.6*t)+ground(o[0], o[1])+q*(1-math.cos(a))+.0015)))
    u0 = chance(k.n, 4); G = np.array([[q-s*w/2*(1-.5*(i == m)), q+s*w/2*(1-.5*(i == m))+Z*.15*w] for i, q in enumerate(P)]); U = np.array([[(u0+i*L/m/S.metres, S.v('bone', .1)), (u0+i*L/m/S.metres, S.v('bone', .6))] for i in range(m+1)]); T = np.array([[(1.06, .92)[g]*(.86+.14*math.sin(i*1.7+seed)) for g in (0, 1)] for i in range(m+1)])[..., None]*np.asarray(col); k.m.grid(S.mat, G, U, T, True); k.back(.80, .0006)


CURL = dict(arg=(1., .82, .54), imp=(1., .80, .52), dun=(.94, .62, .42), poo=(.94, .84, .64))      # new wood is far paler than the sheet's old boards, so shavings and dust are cut from the palest row


@shape('sawdust on the floor', 'Sawdust', 'heap', (.78, .54, .10), tried='no dust or chip is held', rooms='under any bench or trestle where wood is cut', wall=False, stand=False)
def _(k):
    q = k.no; high = dust(k, (0, -.24, 0), .60, .42, .058, 3+3*q, shade_=.86)
    luck = np.random.default_rng(21+q)
    for i in range(16):                                   # thin curls lying loose on top, a few beside the heap
        a, r, b, L = i*2.4+q+luck.random(), .25*math.sqrt((i+.6)/16), luck.random()*math.tau, .09+.09*luck.random(); d = np.array((math.cos(b), math.sin(b), 0)); shaving(k, np.array((math.cos(a)*r*1.1, -.24+math.sin(a)*r*.74, 0))-d*L*.2, d, L, .008+.006*luck.random(), .009+.006*luck.random(), np.array(CURL[k.make])*(1.10+.35*luck.random()), i+q, lambda x, y: high(x, y)+.004, (10, 13))


@shape('heap of shavings', 'Shavings', 'heap', (.80, .56, .17), tried='no dust or chip is held', rooms='beside a joiner\'s bench, a cooper, a boat builder', wall=False, stand=False)
def _(k):
    q = k.no; high = dust(k, (0, -.25, 0), .46, .32, .040, 7+3*q, crumbs=420, shade_=.62); pile = lambda x, y: .100*max(0, 1-(x/.215)**2-((y+.25)/.16)**2)**.8      # the dust under them lies in their shade
    luck = np.random.default_rng(31+q)
    for i in range(66):                                   # curls from the floor to the top of the heap, large and small, narrow and wide, the last ones lying by themselves
        a = i*2.39996+q; r = .225*((i+.5)/62)**.52; deep = .62+.38*luck.random(); big = .55+.9*luck.random()**2; L = min(.19, (.12+.10*luck.random())*big); b = math.tau*luck.random(); d = np.array((math.cos(b), math.sin(b), 0))
        shaving(k, np.array((math.cos(a)*r, -.25+math.sin(a)*r*.72, 0))-d*L*.2, d, L, (.008+.013*luck.random())*big+.003, .013*big+.002, np.array(CURL[k.make])*(.80+.60*luck.random()), i+3*q, lambda x, y: max(high(x, y), pile(x, y)*deep), (8, 12))


@shape('heap of offcuts', 'Offcuts', 'heap', (.62, .42, .26), tried='held wood is whole logs', rooms='under a bench, beside a hearth, a joiner, a boat builder', wall=False, stand=False)
def _(k):
    for i in range(17):
        a = chance(i, 2)*math.pi; L = .13+.17*chance(i, 4); r = (1-i/20)*.17; c = np.array((math.cos(i*2.4)*r*1.0, -.21+math.sin(i*2.4)*r*.50, .013+.0105*i)); d = np.array((math.cos(a), math.sin(a)*.6, (chance(i, 6)-.5)*.38))*L/2; w, h = .035+.045*chance(i, 7), .012+.020*chance(i, 8)
        k.bar(c-d*(1, 1, .5), c+d*(1, 1, .5), w, h, ('paint' if i % 6 == 4 and not k.arg else None), np.array(PALE[k.make])*(1. if i % 3 else .85), up=(.2*(chance(i, 9)-.5), .3*(chance(i, 5)-.5), 1), arris=.002)
    for i in range(5): a = i*2.1; c = np.array((.24*math.cos(i*2.4+1), -.21+.15*math.sin(i*2.4+1), .010)); k.round([c, c+(.05*math.cos(a), .05*math.sin(a), .002)], [.008, .006], 'beam1', 5)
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
    f1, f2 = (lambda t: .700+.34*abs(t)**2.3), (lambda t: .690+.24*abs(t)**2.); new = np.array(PALE[k.make]); S = k.S
    T = np.linspace(-1, 1, 17); G = []                    # the shaped one: hewn, so its faces are never quite flat, thicker at its throat
    for i, t in enumerate(T):
        d = craft.unit((.74, 0, .34*2.3*abs(t)**1.3*(1 if t > 0 else -1))); u = np.array((-d[2], 0, d[0])); w, h = .036-.006*abs(t)+.003*(chance(i, 1)-.5), .050-.012*abs(t)+.004*(chance(i, 2)-.5); e = .008; c = np.array((t*.74, -.36, f1(t))); G.append([c+np.array((0, a, 0))+u*b for a, b in ((-w, -h+e), (-w, h-e), (-w+e, h), (w-e, h), (w, h-e), (w, -h+e), (w-e, -h), (-w+e, -h), (-w, -h+e))])
    G = np.array(G); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]/S.metres; va = np.array([.05, .60, .66, .95, 1., .5, .45, .1, .05]); C = np.array([[(.80+.26*chance(i, g % 8, 4))*(1.12 if g % 8 in (1, 2, 0, 7) else 1.) for g in range(9)] for i in range(17)])[..., None]*new; k.m.grid(S.mat, G, np.stack(np.broadcast_arrays(run[:, None], S.v('beam0', va)[None]), -1), C, False, flip=True)
    for i, n_ in ((0, (-1, 0, 0)), (-1, (1, 0, 0))): k.cap(G[i][:-1], np.array(n_, float), 'end', new)
    Q = [(t*.66-.03, -.17, f2(t)) for t in np.linspace(-1, 1, 9)]; k.round(Q, [.030, .036, .042, .046, .048, .046, .042, .038, .034], 'beam1', 8)                 # the next one, still in its bark
    for s in (-1, 1):                                    # both lie in a notched cradle on each trestle, wedged, and the shaped one is tied down
        x = s*.44; t1, t2 = .44/.74, (.44+.03*s)/.66; lo1, lo2 = f1(t1)-.052, f2(t2)-.044; slope = .34*2.3*t1**1.3/.74*s; ring = [(-.445, .640), (-.095, .640), (-.095, lo2+.045), (-.122, lo2+.050), (-.140, lo2+.012), (-.170, lo2), (-.200, lo2+.012), (-.222, lo2+.040), (-.300, lo1+.040), (-.318, lo1+.010), (-.402, lo1+.010), (-.420, lo1+.050), (-.445, lo1+.045)]
        k.plate(ring, x-.030, x+.030, 'board1'); k.wind((x, -.36, f1(t1)), .053, 2, .0068, 1., (1, 0, slope), seg=9, tail=False) if k.arg or k.poo else [k.bar((x-.05, y, lo1+.060), (x+.05, y, lo1+.060+.05*s*.8), .014, .030, None, new) for y in (-.312, -.408)]
    for x in (-.56, -.27, -.09, .09, .27, .56): c = np.array((x, -.3965+.006*abs(x), f1(x/.74))); k.turned(c, (0, -1, 0), [(0, .0085), (.0010, .0085)], 'beam0', 7, .10, (False, True), grain=False, capcol=1.)      # holes bored for the planks' pegs
    k.ribbon([(t*.74, -.3975+.005*abs(t), f1(t)+.016) for t in np.linspace(-.30, .30, 7)], .0024, (0, -1, 0), 'cloth', (.16, .13, .12)); [k.ribbon([(x, -.3975, f1(x/.74)-.03), (x+.004, -.3975, f1(x/.74)+.03)], .003, (0, -1, 0), 'cloth', (.16, .13, .12)) for x in (-.18, .18)]      # a line struck in charcoal
    dust(k, (.05, -.33, 0), .66, .40, .022, 4, crumbs=30)
    for i in range(12): a, r = i*2.4, .10+.20*chance(i, 3); shaving(k, (math.cos(a)*r*1.2, -.32+math.sin(a)*r*.8, .010), (math.cos(3*a), math.sin(3*a), 0), .10+.10*chance(i, 5), .020, .012, CURL[k.make], i)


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


@shape('half-carved block', 'CarvedBlock', 'store', (.56, .50, .87), tried='no half-made work is held', rooms='a carver, a shrine\'s workshop, a home', wall=False, stand=[0., -1.0])
def _(k):
    c = np.array((0, -.24, 0)); S = k.S; new = np.array(PALE[k.make])*1.25; m = 14; k.solid(-.18, .18, -.42, -.06, 0, .5)
    # the stump it stands on: bark in slabs with cracks between, roots at its foot, a chopped top
    P = [(0, .225, .55), (.05, .200, .8), (.28, .188, 1.), (.485, .184, 1.), (.500, .172, .9)]; k.staves(c, Z, [(z, r, t) for z, r, t in P], 9, 'beam1', (.86, .82, .78), .07)
    g = k.m.parts[S.mat][-1]; a = np.arctan2(g[0][..., 1]-c[1], g[0][..., 0]); q = 1+.05*np.sin(3*a+1)+.035*np.sin(7*a); V = g[0].copy(); V[..., 0] *= q; V[..., 1] = c[1]+(V[..., 1]-c[1])*q; k.m.parts[S.mat][-1] = (V, g[1], g[2], g[3])
    top = np.array([c+(math.cos(t)*.172*(1+.05*math.sin(3*t+1)+.035*math.sin(7*t)), math.sin(t)*.172*(1+.05*math.sin(3*t+1)+.035*math.sin(7*t)), .4995) for t in np.linspace(0, math.tau, 19)[:-1]]); k.cap(top, Z, 'end', new*.9)
    for x, y, t, L in ((-.10, -.36, .3, .07), (-.05, -.38, -.4, .06), (.09, -.355, 1.2, .08), (.11, -.18, .5, .06)): d = np.array((math.cos(t), math.sin(t), 0)); p = np.array((x, y, .5008)); k.ribbon([p-d*L/2, p, p+d*L/2], [.001, .006, .001], Z, 'beam1', .18)      # axe cuts
    # A great carp coming out of a squared block: its tail is still in the wood, its head and shoulders are cut. Rough where the adze left it, smooth where the knife has been.
    L, H, D, z0, N = .50, .27, .17, .512, 16; X = [0, .09, .17, .205, .24, .27, .30, .335, .37, .40, .425, .447, .465, .478]
    def ring(i, x, rough):
        t = np.clip((x-.17)/.15, 0, 1); t = t*t*(3-2*t); h = np.interp(x, [0, .17, .27, .33, .40, .45, .478], [H, H, H*1.0, H*.98, H*.84, H*.60, H*.40]); d = np.interp(x, [0, .17, .27, .33, .40, .45, .478], [D, D, D*1.0, D*1.02, D*.90, D*.72, D*.54]); p = 10*(1-t)+2.1*t; out = []
        for j in range(N+1): a = j*math.tau/N+math.pi/N; q = (abs(math.cos(a))**p+abs(math.sin(a))**p)**(-1/p)*(1-rough*.10*chance(i, j % N, 5)); out.append((x-L/2+rough*.012*(chance(i, j % N, 6)-.5), c[1]+math.cos(a)*q*d/2, z0+H/2+.010*max(0, x-.30)/.18+math.sin(a)*q*h/2))
        return out
    G = np.array([ring(i, x, 0. if x <= .09 else 1. if x < .25 else .45 if x < .28 else 0.) for i, x in enumerate(X)]); vv = .1+.8*np.abs(2*(np.linspace(0, 4, N+1) % 1.)-1); U = np.stack((G[..., 0]/S.metres+.3, S.v('board0', np.broadcast_to(vv, G.shape[:2]))), -1)
    old, cut = new*.62, new; C = np.array([[(old if x < .10 else cut*(.76+.30*chance(i, j % N, 8)) if x < .28 else cut*(1.02+.05*chance(i, j % N, 9)))*(.62 if x > .28 and j/N > .5 and 0 else 1.) for j in range(N+1)] for i, x in enumerate(X)])
    k.m.grid(S.mat, G[:7], U[:7], C[:7], False, flip=False); k.m.grid(S.mat, G[6:], U[6:], C[6:], True); k.cap(G[0][:-1], np.array((-1., 0, 0)), 'end', old)
    side = lambda x, z: c[1]-np.interp(x, [.27, .33, .40, .45, .478], [D*1.0, D*1.02, D*.90, D*.72, D*.54])/2*math.sqrt(max(.05, 1-((z-zc(x))/(np.interp(x, [.27, .33, .40, .45, .478], [H*1.0, H*.98, H*.84, H*.60, H*.40])/2))**2)); zc = lambda x: z0+H/2+.010*max(0, x-.30)/.18
    mouth = np.array((.478-L/2, c[1], zc(.478)))         # an open mouth with thick lips
    k.turned(mouth-(.006, 0, .008), (1, 0, .10), [(0, .050), (.012, .058), (.026, .056), (.032, .046), (.018, .036, .3), (.002, .003, .08)], 'beam0', 14, cut*1.02, (False, False), squash=.80, grain=False)
    for s in (-1, 1):
        y = lambda x, z, o=.0: c[1]+s*((c[1]-side(x, z))+o); at = lambda x, z, o=.0: (x-L/2, y(x, z, o), z)
        k.turned(at(.398, zc(.40)+.040, -.006), (.15, s, .1), [(0, .034), (.007, .034), (.008, .025, .25), (.012, .024), (.021, .017), (.025, .003)], 'beam0', 10, cut, (False, False), grain=False)       # a round eye in its rim
        gill = [at(.348+.026*math.cos(a), zc(.34)+.108*math.sin(a), .003) for a in np.linspace(-1.25, 1.25, 8)]; k.round(gill, [.003, .008, .010, .011, .011, .010, .008, .003], 'beam0', 6, cut*1.05, (False, False)); k.ribbon([(p[0]-.012, p[1]+s*.0006, p[2]) for p in gill], [.004, .010, .012, .012, .012, .012, .010, .004], (0, s, 0), 'beam1', .20)      # the gill's edge stands out over a dark cut
        for r_ in range(4):                              # rows of scales, each a lifted shell of wood, fading out where the carver stopped
            for j in range(5-(r_ == 3)):
                x, z = .312-.030*r_, zc(.3)+.034*(j-2+.5*(r_ % 2)); R = .019; A = np.linspace(-1.35, 1.35, 5); base = at(x, z, .0005); rim = [at(x-.004+R*.0-R*math.cos(a), z+R*math.sin(a), .0065) for a in A]; k.m.grid(S.mat, np.array([[base]*5, rim]), np.array([[(.3, S.v('beam0', .3))]*5, [(.31, S.v('beam0', .3+.1*g)) for g in range(5)]]), np.array([[cut*.50]*5, [cut*(1.10-.10*r_)]*5]), False, flip=s > 0)
                k.m.grid(S.mat, np.array([rim, [at(x-.004-R*1.08*math.cos(a), z+R*1.08*math.sin(a), .0002) for a in A]]), np.array([[(.3, S.v('beam1', .3))]*5]*2), .28, False, flip=s > 0)
    ray = lambda x, z, r, a, n: [(x-L/2+r*(1 if q % 2 == 0 else .80)*math.cos(t), z+r*(1 if q % 2 == 0 else .80)*math.sin(t)) for q, t in enumerate(np.linspace(*a, n))]
    k.face([(.150-L/2, z0+H-.02), *[(x-L/2, z0+H+h) for x, h in ((.150, .012), (.172, .050), (.186, .036), (.208, .066), (.224, .046), (.248, .072), (.264, .046), (.290, .064), (.304, .036), (.330, .040), (.345, .010))], (.355-L/2, z0+H-.03)], c[1]-.010, c[1]+.010, 'board0', cut)      # a sail of spines along its back, roughed out
    for s in (-1, 1): y = c[1]+s*(D/2+.012); k.face([(.318-L/2, z0+.085), *ray(.318, z0+.080, .105, (math.pi*1.02, math.pi*1.42), 9)], *sorted((y-.006, y+.006)), 'board0', cut*1.05)      # the fin behind its gill
    k.ribbon([(-.235, c[1]-D/2-.0012, z0+.14), (-.20, c[1]-D/2-.0012, z0+.045), (-.13, c[1]-D/2-.0012, z0+.075), (-.09, c[1]-D/2-.0012, z0+.03)], .0035, (0, -1, 0), 'cloth', (.16, .12, .10)); k.ribbon([(-.235, c[1]-D/2-.0012, z0+.15), (-.20, c[1]-D/2-.0012, z0+.235), (-.13, c[1]-D/2-.0012, z0+.205), (-.09, c[1]-D/2-.0012, z0+.24)], .0035, (0, -1, 0), 'cloth', (.16, .12, .10))      # the tail, drawn and not yet cut
    k.bar((-.17, c[1]-.10, .5055), (-.17, c[1]+.10, .5055), .040, .014, None, new*.8); k.plate([(c[1]-.05, .500), (c[1]+.05, .500), (c[1]+.04, .575), (c[1]+.015, .560), (c[1]-.015, .560), (c[1]-.04, .575)], .100, .135, 'board1')      # it lies on a batten and in a notched block
    k.solid(-.25, .25, c[1]-D/2, c[1]+D/2, z0, z0+H)
    for i in range(12): a = i*2.4; r = .215+.05*chance(i, 3); shaving(k, c+(math.cos(a)*r, math.sin(a)*r*.9, .002), (math.cos(a*3), math.sin(a*3), 0), .05+.05*chance(i, 4), .016, .008, CURL[k.make], i)
    for i in range(5): shaving(k, c+(-.06+.03*i, -.13+.012*(i % 2), .502), (math.cos(i*1.9), math.sin(i*1.9), 0), .05, .013, .007, CURL[k.make], i)
