"""What some dens are dug through or grown over by: a shell bank and its pits' lips, a giant crocodile's bones and back-plates, giant bamboo, a shored door of ship's timber. Metres."""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_stock import BONE, EARTH, LEAF, R, ROCK, SCREE, SHELL, W, craft
from lite import cliff

B = craft.Stock(BONE, dict(all=(0., 1.)), 2., "bone")
BLACK, OLD = (.105, .125, .165), (1.12, 1.06, .94)
PLATES = dict(low=2.0, mid=3.4, high=5.0)
BAMBOO = dict(young=6., grown=10., old=14.)


def lip(m, at, r=.75, h=.55, seed=0, mat=SHELL):
    """The raised lip of a store pit on a bank's crest: thrown-up shell round a dark throat."""
    at = np.asarray(at, float)
    A = np.linspace(0, math.tau, 19)
    prof = ((r*2.3, -.55, .8), (r*1.75, h*.35, 1.), (r*1.3, h*.95, 1.05), (r*1.08, h, 1.), (r*.95, h*.75, .55), (r*.86, .10, .14), (.01, .06, .02))
    G = np.array([[at+[q*math.cos(a), q*math.sin(a), z] for a in A] for q, z, _ in prof])
    G[:4] += F.noise3(G[:4], seed, 1.1)[..., None]*np.array([.10, .10, .07])
    G[:, -1] = G[:, 0]
    m.grid(mat, G, np.stack(np.broadcast_arrays(np.linspace(0, 3, 19)[None], np.array([0, .2, .4, .5, .6, .85, 1.1])[:, None]), -1), np.array([p[2] for p in prof])[:, None]*np.ones(19), True)


def backbone(m, run, t0=.04, t1=.96, step=.82, seed=0, ribs=True):
    """The roof of a passage made of a giant's backbone: a run of vertebrae down its crown, each with its two wings, and a pair of ribs a joint down the walls to the floor."""
    g = np.random.default_rng(seed)
    n = max(2, round(run.length*(t1-t0)/step))
    for i in range(n+1):
        p, a, w, h = run.at(t0+(t1-t0)*i/n)
        o, s = K.out(a), K.side(a)
        c = p+[0, 0, h-.10]
        k = g.uniform(.9, 1.1)
        craft.turned(m, c-o*step*.40, o, [(0, .12*k), (.015, .20*k), (.05, .245*k), (.10, .235*k), (.17, .18*k), (step*.45, .150*k), (step*.60, .170*k), (step*.70, .225*k), (step*.77, .245*k), (step*.80, .21*k), (step*.81, .12*k)], B, "all", 11, OLD)
        d = np.array([0, 0, -1.])                           # the keel that hangs from it, hooked back, and a knuckle to each side where the next one bears
        F.limb(m, [c+d*.12-o*.10, c+d*.26-o*.02, c+d*.36+o*.10, c+d*.38+o*.22], [.075, .060, .042, .012], B, "all", 6, np.array(OLD)*.95, tip=False)
        for q in (-1, 1):
            F.limb(m, [c+s*q*.10-o*.22+d*.08, c+s*q*.22-o*.36+d*.13, c+s*q*.20-o*.50+d*.12], [.06, .055, .022], B, "all", 6, np.array(OLD)*.9, tip=False)
        for q in (-1, 1):                                   # a wing to each side, and the spur below that a tall head meets
            F.limb(m, [c+s*q*.12, c+s*q*.34+[0, 0, .05], c+s*q*.52-[0, 0, .03]], [.10, .075, .03], B, "all", 6, np.array(OLD)*.95, tip=False)
            if ribs:
                A = F.arch(2*w-.10, h-.06, 15)
                half = A[7:] if q > 0 else A[:8][::-1]
                P = [p+s*-x+[0, 0, z] for x, z in half]
                P = [v+o*(.05*math.sin(j*.6)) for j, v in enumerate(P)]
                cut = 8 if g.random() > .16 else 5
                F.limb(m, P[:cut], np.array([.135, .105, .100, .098, .092, .085, .078, .070])[:cut]*g.uniform(.9, 1.12), B, "all", 8, np.linspace(1., .66, 8)[:cut, None]*OLD)
                if cut == 8:                                # earth has settled round its foot
                    from den_green import boulder
                    for j in range(3):
                        boulder(m, P[-1]+s*-q*.05+o*(j-1)*.16+[0, 0, .02], g.uniform(.10, .19), i*7+j, .8, (.66, .50, .36), .0)


def plate(m, at, a, size="mid", seed=0, sunk=.5, lean=0.):
    """A black back-plate of horn: a tall blade that hooks backward to a point, ribbed up its middle, its hinder edge broken into teeth, mossed at its foot. at: its foot; a: the way the beast looked."""
    h = PLATES.get(size, size)
    g = np.random.default_rng(seed)
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    N = 13
    t = np.linspace(0, 1, N)
    w = .215*h*(1-t**1.9)**.75*(1+.12*np.sin(t*5))
    bend = -.20*h*t**2.1                                     # it rakes back
    tooth = np.where(np.arange(N) % 3 == 1, 1., np.where(np.arange(N) % 3 == 2, .45, 0.))*.10*h*(1-t)**.5*(t > .08)
    front, back = bend+w+g.normal(0, .012*h, N), bend-w-tooth
    front[-1] = back[-1] = bend[-1]
    z = t*(h+sunk)-sunk
    th = .13*h*(1-t)**.55+.01
    up = np.array([0, 0, 1.])
    X = np.linspace(0, 1, 9)
    ridge = 1-np.abs(2*X-1)**1.35
    flute = .20*np.cos(X*math.tau*3.5)*ridge
    for k in (-1, 1):
        G = np.array([[at+o*(front[i]+(back[i]-front[i])*x)+up*z[i]+s*(k*(th[i]*(q+f*(.6+.4*math.sin(t[i]*17+seed)))+.012*g.normal()*(0 < x < 1))+lean*z[i]) for x, q, f in zip(X, ridge, flute)] for i in range(N)])
        G[:, 0] = [at+o*front[i]+up*z[i]+s*lean*z[i] for i in range(N)]
        G[:, -1] = [at+o*back[i]+up*z[i]+s*lean*z[i] for i in range(N)]
        nn = np.cross(G[3, 5]-G[3, 3], G[5, 4]-G[3, 4]) @ s
        c = np.interp(t, [0, .25, .6, 1.], [.18, .25, .29, .55])[:, None]*(np.array([1.6, 1.05, .85, 1.0, 1.25, 1.0, .85, 1.05, 1.7])*(1+.5*flute))[None]
        C = c[..., None]*np.array((.92, .96, 1.0))
        moss = np.clip(1-t*3.2, 0, 1)[:, None, None]
        C = C*(1-.6*moss)+np.array((.42, .62, .26))*.6*moss
        m.grid(ROCK, G, np.stack([(G-at) @ o*.55+.3*seed, (G-at)[..., 2]*.40], -1), C, True, back=bool((nn > 0) != (k > 0)))
    m.solid(at+up*h*.45-o*.05*h, (.55*h, .2*h, h*.9), a)


def scar(m, at, a, long=4., high=1.5, slope=.9, seed=0, ribs=5, spine=True, big=1.):
    """Where the turf has slid from a buried beast: raw earth in a hill's flank with roots over its lip, vertebrae in a row and the ends of ribs that come out of it. a: the way the flank looks."""
    g = np.random.default_rng(seed)
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    X, Y = np.linspace(-1, 1, 11), np.linspace(0, 1, 6)
    up = np.array([0, 0, 1.])
    f = lambda x, y: at+s*x*long/2+up*(high*y)-o*(slope*high*y)-o*.45*(1-x*x)*math.sin(math.pi*min(1, y*1.05))+o*.10
    G = np.array([[f(x, y) for x in X] for y in Y])
    G += (F.noise3(G, seed, .9, 3)*.10)[..., None]*o
    k = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ o
    m.grid(EARTH, G, np.stack(np.broadcast_arrays(X[None]*long/8, Y[:, None]*high/3), -1), np.interp(np.abs(X), [0, .8, 1.], [.62, .72, .5])[None, :, None]*np.ones(G.shape), True, back=bool(k < 0))
    from den_green import boulder, sward
    rim = [f(-1., y) for y in np.linspace(0, 1, 7)]+[f(x, 1.) for x in np.linspace(-.9, .9, 13)]+[f(1., y) for y in np.linspace(1, 0, 7)]
    from den_room import CLAY
    F.limb(m, [p-o*.03+[0, 0, .02]+g.normal(0, .05, 3) for p in rim], .10+.05*np.sin(np.arange(27)*1.9), CLAY[EARTH], "all", 6, (.55, .52, .38), tip=False)      # torn turf all round it, thick as a leg
    sward(m, [p-o*g.uniform(-.05, .30)+s*g.normal(0, .16) for p in rim for _ in range(3)], seed+60, "grass", (.2, .5))
    for i in range(26):                                     # and what slid lies in a fan below
        x = g.uniform(-1.05, 1.05)
        boulder(m, f(x, 0.)+o*g.uniform(-.1, 1.1)+[0, 0, -.04], g.uniform(.09, .27), i+seed*9, .65, (.70, .52, .38), .15)
    for i in range(13):                                     # sods and roots over its upper lip
        x = -1+2*(i+.5)/13
        p = f(x, 1.)+o*.16+up*.10
        cliff.card(m, p-s*.22, p+s*.22, -up*g.uniform(.3, .6)+o*.12, row="fringe", slide=i*.7, bow=.08, col=(1.3, 1.2, .85), N=o+[0, 0, .7])
        if i % 2:
            q = f(x, .97)+o*.10
            P = [q]
            for _ in range(5):
                P.append(P[-1]+[g.normal(0, .06), g.normal(0, .06), -high*g.uniform(.09, .17)])
            F.limb(m, P, np.linspace(.03, .006, 6), W, "beam0", 5, (1., .9, .78), tip=False)
    if spine:
        n = 6
        for i in range(n):
            x = -.62+1.24*i/(n-1)
            c = f(x, .30+.05*math.sin(i))+o*.05
            k = (1.25-.35*abs(x))*big
            craft.turned(m, c-s*.26*k, s, [(0, .13*k), (.05, .19*k), (.14, .14*k), (.30*k, .12*k), (.42*k, .18*k), (.48*k, .13*k)], B, "all", 9, OLD)
            for d in (up*.9+o*.25, o*.8-up*.1):
                d = F.unit(d)
                F.limb(m, [c+d*.10*k, c+d*.30*k, c+d*.46*k], [.075*k, .055*k, .022*k], B, "all", 6, np.array(OLD)*.95)
    for i in range(ribs):
        x = -.75+1.5*(i+.5+g.uniform(-.22, .22))/ribs
        c = f(x, .82)
        r = high*.75*g.uniform(.62, 1.1)
        q1 = 2.0 if g.random() > .35 else g.uniform(.9, 1.5)    # some have snapped
        P = [c+o*(r*math.sin(q)*.75-.1)+up*(r*(math.cos(q)-1)*1.05)+s*.12*q for q in np.linspace(-.25, q1, 9)]
        F.limb(m, P, np.linspace(.105, .03, 9)*(.5+.5*big), B, "all", 7, np.array(OLD)*np.linspace(.75, 1.05, 9)[:, None])


def shell_cliff(m, top, line, high=3.3, seed=0, lift=None, sea=(0, -1), ends=(1., .55), notch=()):
    """A bank of old shell as the sea leaves it: a raw face scalloped into buttresses, slopes of loose shell at its foot, and over it the turf it grew under, which hangs past the edge. The land side runs down in grass, but for each notch (x, half its width, how far back), where somebody has dug in from behind.
    m takes the shell, top the turf. line: its crest; sea: the way the face looks."""
    r = F.Run([tuple(p[:2])+(0.,) for p in line], (1., 1.), step=.55, floor=False)
    g = np.random.default_rng(seed)
    e = np.array([*sea, 0.])
    n = r.n+1
    s = r.s
    L = r.length
    cut = 1.25*np.abs(np.sin(s*.55+.6*np.sin(s*.23+seed)))**.8+.50*np.abs(np.sin(s*1.5+seed))+.25*F.noise3(np.stack([s, 0*s, 0*s], -1), seed, 2.2)
    cut = cut-cut.min()
    k = np.minimum(1, np.minimum(ends[0]*.25+s/3.2, ends[1]*.9+(L-s)/3.2))
    k = np.clip(k, .15, 1)
    face = [(4.9, -.25, -.9), (4.0, .42, -.75), (3.1, 1.05, -.45), (2.5, 1.55, .15), (2.2, 1.95, .80), (2.05, 2.35, 1.), (2.02, 2.78, .90), (2.12, 3.04, .62)]
    turf = [(2.18, 3.08, .58), (2.02, 3.26, .55), (1.2, 3.36, .22), (0., 3.36, 0.), (-1.6, 3.12, 0.), (-3.3, 2.25, 0.), (-4.9, 1.0, 0.), (-6.2, -.25, 0.)]
    def row(d, z, w):
        P = r.P+e*(d*(.45+.55*k)-cut*w)[:, None]
        base = lift(P[:, 0], P[:, 1]) if lift else 0.
        P[:, 2] = base*(1-np.clip(z/1.5, 0, 1))+(lift(r.P[:, 0], r.P[:, 1]) if lift else 0.)*np.clip(z/1.5, 0, 1)+z*high/3.36*k
        return P+F.noise3(P, seed+3, 1.3, 3)[:, None]*(e*.16+np.array([0, 0, .06]))*(0 if z < 0 else 1)
    A = np.array([row(*q) for q in face])
    up = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]
    nn = np.cross(A[5, 1:]-A[5, :-1], A[6, :-1]-A[5, :-1]).sum(0) @ e
    m.grid(SCREE, A[:4], np.stack(np.broadcast_arrays(s[None]/2, up[:4, None]/2), -1), np.array([1.1, 1.12, 1.05, .90])[:, None, None]*np.ones(A[:4].shape), True, back=bool(nn < 0))
    m.grid(SHELL, A[3:], np.stack(np.broadcast_arrays(s[None]/3, A[3:, :, 2].mean(1)[:, None]/3), -1), np.array([.86, .98, 1., .92, .62])[:, None, None]*np.ones(A[3:].shape), True, back=bool(nn < 0))
    B_ = np.array([row(*q) for q in turf])
    U = np.array([B_[0]+[0, 0, .02], B_[0]-e*.04-[0, 0, .20], (B_[0]+A[-1])/2-[0, 0, .30], A[-2]-e*.02])       # the soil under the turf, seen from below: no gap between the grass and the shell
    U[1:3] += F.noise3(U[1:3], seed+6, .6, 2)[..., None]*.06
    m.grid(EARTH, U, np.stack(np.broadcast_arrays(s[None]/4, np.array([0, .06, .14, .25])[:, None]), -1), np.array([.8, .7, .55, .5])[:, None, None]*np.ones(U.shape), True, back=bool(np.cross(U[0, 1]-U[0, 0], U[1, 0]-U[0, 0]) @ e < 0))
    for x0, half, back in notch:
        on = np.abs(r.P[:, 0]-x0) < half
        for i in range(4, len(turf)):
            d = -((B_[i]-r.P)*e).sum(1)
            far = on & (d > back)
            B_[i, far] += e*(d[far]-back)[:, None]
            B_[i, far, 2] = np.interp(i, [4, len(turf)-1], [B_[4, far, 2].max(initial=1.) if far.any() else 1., .0])
    q = np.arange(B_.shape[0]*n).reshape(-1, n)
    t = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:]], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)])
    N = F.unit(np.cross(np.gradient(B_, axis=0), np.gradient(B_, axis=1)))
    N = np.where(N[..., 2:] < 0, -N, N)
    P, NN = B_.reshape(-1, 3)[t], N.reshape(-1, 3)[t]
    f = np.sum(np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])*NN.mean(1), -1) < 0
    P[f], NN[f] = P[f][:, ::-1], NN[f][:, ::-1]
    c = np.clip(.5+.5*F.noise3(P, seed+4, 2.6, 3), 0, 1)[..., None]*.9
    cliff.lay(top, "turf", P, P[..., 0]*.9+P[..., 2]*.3, P[..., 1]*.9+P[..., 2]*.3, np.clip(((1., 1., .9)*(1-c)+np.array((1.3, 1.12, .74))*c)*1.4, 0, 1.6), NN)
    for i in range(0, n-1):                                 # what hangs over the edge
        a, b = B_[0, i]+e*.05+[0, 0, .10], B_[0, i+1]+e*.05+[0, 0, .10]
        cliff.card(top, a, b, np.array([0, 0, -g.uniform(.35, .95)])+e*.10, row="fringe", slide=i*.55, bow=.10, col=(1.35, 1.2, .8), N=e+[0, 0, .7])
        if g.random() < .30:
            p = B_[0, i]-e*.05
            Q = [p]
            for _ in range(6):
                Q.append(Q[-1]+[g.normal(0, .08), g.normal(0, .05), -g.uniform(.14, .30)])
            F.limb(top, Q, np.linspace(g.uniform(.02, .045), .005, 7), W, "beam0", 5, (1.15, 1.05, .9), tip=False)
        if g.random() < .22:
            w = K.side(math.atan2(e[1], e[0]))*.5
            cliff.card(top, a-w, a+w, np.array([0, 0, -g.uniform(1., 1.9)])+e*.05, ("beard", "moss")[int(g.integers(2))], bow=.06, col=(1.1, 1.2, .8), N=e+[0, 0, .5])
    for i in range(0, n-1, 3):
        j = min(i+3, n-1)
        m.hull(np.r_[A[[0, 2, 4, 7], i], A[[0, 2, 4, 7], j], B_[[3, 5, 7], i], B_[[3, 5, 7], j]])
    return A, B_


def bamboo(m, at, size="grown", n=16, r=1.1, seed=0, lean=(0, 0)):
    """A clump of giant bamboo: stems as thick as a thigh, jointed, bowing outward from one foot, feathered at the head."""
    H = BAMBOO.get(size, size)
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    green = np.array([(.62, .86, .34), (.78, .88, .38), (.95, .90, .45), (.52, .74, .32)])
    for i in range(n):
        a, d = i*2.4+g.normal(0, .3), r*math.sqrt((i+.5)/n)
        p = at+K.out(a)*d
        h = H*g.uniform(.72, 1.05)
        q = g.uniform(.055, .095)*(H/10)**.5
        o = K.out(a+g.normal(0, .3))*g.uniform(.10, .26)*h+np.array([*lean, 0])*h
        f = lambda t: p+o*t**2.3+np.array([0, 0, h*(t-.10*t**3)])
        T = np.linspace(0, 1, 13)
        Rr = q*(1-.72*T**1.5)
        P, rr, C = [], [], []
        c = green[int(g.integers(4))]
        for t, w in zip(T, Rr):                             # a joint: a ring that stands proud, pale over dark
            P += [f(max(0, t-.004)), f(t+.004)]
            rr += [w*1.17, w]
            C += [c*1.15, c*.62]
        F.limb(m, P, rr, R, "reed", 7, np.array(C)*1.15, tip=False)
        for j in range(9 if size != "young" else 7):        # sprays at the joints of its upper half
            t = g.uniform(.45, 1.)
            e, b = f(t), g.uniform(0, math.tau)
            L = g.uniform(.7, 1.3)*(1.25-.4*t)
            v = K.out(b)
            for k in range(3):
                u = F.unit(K.out(b+(k-1)*.55)+[0, 0, .25-.35*k])
                w = np.cross(u, [0, 0, 1.])*.10*L
                m_ = e+u*L*.5+[0, 0, .06*L]
                tip = e+u*L-[0, 0, .22*L]
                G = np.array([[e-w*.3, e+w*.3], [m_-w, m_+w], [tip-w*.4, tip+w*.4]])
                uu = 2/4
                m.grid(LEAF, G, [[(uu+.01, y), (uu+.24, y)] for y in (.98, .5, .02)], np.array((.95, 1.25, .8))*g.uniform(.75, 1.2), True)
    m.solid(at+[0, 0, 1.2], (r*1.6, r*1.6, 2.4))


def shored(m, at, a, w=1.3, h=2.15, seed=0, stock=None, deep=.9):
    """A square way cut by somebody in a hurry and shored with a ship's timbers: two sets of posts and a cap, wedges, boards behind to hold the bank. Door plane at `at`, looking out by a."""
    T = stock or W
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    g = np.random.default_rng(seed)
    for d in (.0, deep):
        for k in (-1, 1):
            q = at+o*d+s*k*(w/2+.12)
            craft.member(m, q-[0, 0, .2], q+[0, 0, h+.02], .20, .22, T, "beam0", up=o, col=g.uniform(.75, 1.), seed=seed+k)
            craft.member(m, q+[0, 0, h-.03]-s*k*.03, q+[0, 0, h+.05]+s*k*.10, .10, .05, T, "board1", col=1.2)
        craft.member(m, at+o*d-s*(w/2+.42)+[0, 0, h+.14], at+o*d+s*(w/2+.42)+[0, 0, h+.17], .24, .24, T, "beam1", col=.9, seed=seed+5)
    for k in (-1, 1):
        for z in np.arange(.1, h, .27):
            q = at+s*k*(w/2+.26)+[0, 0, z]
            craft.member(m, q-o*.1, q+o*(deep+.25+g.uniform(0, .2)), .05, .25, T, f"board{int(g.integers(4))}", up=(0, 0, 1), col=g.uniform(.6, .95), seed=int(z*9), arris=0.)
        m.solid(at+s*k*(w/2+.2)+o*deep/2+[0, 0, h/2], (deep+.3, .3, h), a)
    for y in np.arange(-w/2-.2, w/2+.2, .25):
        q = at+s*(y+.12)+[0, 0, h+.30]
        craft.member(m, q-o*.12, q+o*(deep+.3), .24, .05, T, f"board{int(g.integers(4))}", col=g.uniform(.6, .95), arris=0., seed=int(y*9))
