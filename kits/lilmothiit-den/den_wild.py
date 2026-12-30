"""What some dens are dug through or grown over by: a shell bank and its pits' lips, a giant crocodile's bones and back-plates, giant bamboo, a shored door of ship's timber. Metres."""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_stock import BONE, EARTH, LEAF, R, ROCK, SCREE, SHELL, W, craft
from lite import beasts, cliff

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


def vertebra(m, c, o, s, k=1., step=.8, seed=0, down=(0, 0, -1.)):
    """One joint of a great spine seen from under: a waisted body, a broad saddle that hangs below it with a keel and two hollows, and on each side a stout horn that ends in the cup a rib turns in. Returns the two cups."""
    g = np.random.default_rng(seed)
    c, o, s, d = (np.asarray(v, float) for v in (c, o, s, down))
    craft.turned(m, c-o*step*.40, o, [(0, .10*k), (.015, .20*k), (.05, .255*k), (.10, .245*k), (.17, .19*k), (step*.45, .155*k), (step*.60, .180*k), (step*.70, .235*k), (step*.77, .255*k), (step*.80, .22*k), (step*.81, .12*k)], B, "all", 12, OLD)
    U, V = np.linspace(-1, 1, 15), np.linspace(-1, 1, 8)
    half = lambda u: step*(.50-.30*abs(u)**.8+.16*abs(u)**3)*k
    dip = lambda u, v: (.235-.17*abs(u)**1.4+.085*math.exp(-(u/.10)**2)*(1-.5*v*v)-.055*math.exp(-((abs(u)-.40)/.14)**2-(v/.55)**2)+.035*math.exp(-((abs(u)-.86)/.12)**2)-.05*v**4)*k
    G = np.array([[c+s*u*.50*k+o*(v*half(u)+.06*abs(u)*k)+d*dip(u, v) for u in U] for v in V])
    G += F.noise3(G, seed+3, .22, 2)[..., None]*d*.014
    way = np.cross(G[3, 7]-G[3, 6], G[4, 6]-G[3, 6]) @ d
    C = np.array([[.62+.50*min(1, dip(u, v)/.26)-.22*(abs(v) > .9) for u in U] for v in V])[..., None]*np.array(OLD)
    m.grid(B.mat, G, np.stack(np.broadcast_arrays(U[None]*.30+.37*seed % 1, V[:, None]*.20+.21*seed % 1), -1), C, True, back=bool(way < 0))
    E = np.array([[p-d*z for p in np.r_[G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:]]] for z in (0, .09)])      # its broken rim has a thickness
    out_ = E[0, 3]-c
    w_ = np.cross(E[0, 3]-E[0, 2], E[1, 2]-E[0, 2]) @ (out_-d*(out_ @ d))
    m.grid(B.mat, E, np.stack(np.broadcast_arrays(np.linspace(0, 1.4, E.shape[1])[None], np.array([0, .05])[:, None]), -1), np.array([.75, .4])[:, None, None]*np.array(OLD)*np.ones(E.shape), True, back=bool(w_ < 0))
    cups = []
    for q in (-1, 1):
        e = c+s*q*.60*k+d*.055*k
        beasts.bone(m, [c+s*q*.14*k+d*.05, c+s*q*.36*k+d*.02-o*.03, e], np.array([.105, .078, .085])*k, B, "all", 8, .85, (None, 1.55), OLD, seed*3+q+1)
        cups.append(e)
        for z in (-1, 1):                                   # and two small ones, fore and aft, where the next joint bears
            F.limb(m, [c+s*q*.17*k+o*z*step*.24+d*.12, c+s*q*.25*k+o*z*step*.40+d*.15, c+s*q*.22*k+o*z*step*.53+d*.12], [.055*k, .056*k, .020*k], B, "all", 6, np.array(OLD)*.88, tip=False)
    return cups


def backbone(m, run, t0=.04, t1=.96, step=.82, seed=0, ribs=True):
    """The roof of a passage made of a giant's backbone: a run of vertebrae down its crown, and a pair of ribs a joint, each with its head in a cup, that sweep out along the walls and come in again to a point in the earth."""
    g = np.random.default_rng(seed)
    n = max(2, round(run.length*(t1-t0)/step))
    for i in range(n+1):
        p, a, w, h = run.at(t0+(t1-t0)*i/n)
        o, s = K.out(a), K.side(a)
        c = p+[0, 0, h-.06]
        k = g.uniform(.92, 1.08)
        cups = vertebra(m, c, o, s, k, step, seed*40+i)
        if not ribs:
            continue
        for q, e in zip((-1, 1), cups):
            A = F.arch(2*w-.06, h-.05, 25)
            half = A[12:] if q < 0 else A[:13][::-1]
            half = [v for v in half if abs(v[0]) > .72*k and v[1] > .04]
            P = [e+s*q*.05-[0, 0, .015]]
            for x, z in half:
                lean = .13*max(0, 1-z/1.15)**1.6             # under the hip it comes in again
                P.append(p+s*q*(abs(x)-lean)+[0, 0, z]+o*(.10*math.sin((h-z)*1.3)))
            P.append(P[-1]+s*-q*.02-[0, 0, .34])
            broken = g.random() < .15
            if broken:
                P = P[:max(4, len(P)-int(g.integers(4, 7)))]
            u = np.linspace(0, 1, len(P))
            beasts.bone(m, P, np.interp(u, [0, .12, .45, .8, 1.], [.070, .080, .098, .078, .040 if not broken else .07])*g.uniform(.92, 1.12), B, "all", 9, .80, (1.65, None), np.array(OLD)*g.uniform(.85, 1.05), i*7+q+1, (0, 0, 1), .26)


def banks(m, r, wide=.40, high=.42, seed=0, col=(.70, .60, .52)):
    """Earth that has come down along both feet of a passage's walls and been pushed back by feet: heaped, slumped, running out to the floor."""
    I = np.arange(0, r.n+1)
    for k in (-1, 1):
        G = []
        for i in I:
            e = min(1, .15+min(i, r.n-i)*.6)
            w, p, s = r.w[i]/2, r.P[i], r.S[i]*k
            t = F.noise3((p+s*w)[None], seed+k+5, .8, 2)[0]
            ww, hh = wide*(1+.55*t)*e, high*(1+.7*t)*e
            G.append([p+s*(w+.10)+[0, 0, hh*1.15], p+s*(w-.02)+[0, 0, hh], p+s*(w-ww*.35)+[0, 0, hh*.62], p+s*(w-ww*.7)+[0, 0, hh*.22], p+s*(w-ww)-[0, 0, .03]])
        G = np.array(G)
        G[:, 1:4] += F.noise3(G[:, 1:4], seed+9, .35, 2)[..., None]*np.array([.03, .03, .04])
        f = np.cross(G[1, 2]-G[1, 1], G[2, 1]-G[1, 1])[2] < 0
        m.grid(EARTH, G, np.stack(np.broadcast_arrays((r.s/2.2)[:, None], np.array([0, .08, .16, .24, .33])[None]), -1), np.array([.62, .9, 1.05, .9, .6])[None, :, None]*np.array(col)*np.ones(G.shape), True, back=bool(f))


def loose_bone(m, at, a, long=.4, r=.03, seed=0):
    """One long bone on a floor, a knuckle at each end."""
    at, d = np.asarray(at, float), K.out(a)
    beasts.bone(m, [at-d*long/2+[0, 0, r*1.2], at+[0, 0, r*1.6]+K.side(a)*.02, at+d*long/2+[0, 0, r*1.2]], [r, r*.8, r], B, "all", 7, .9, (1.7, 1.6), OLD, seed)


def plate(m, at, a, size="mid", seed=0, sunk=.5, lean=0.):
    """A black back-plate of horn as old as the hill: a thick blade that rakes back, split down its length by deep checks, stepped where it grew year on year, its point worn round, mossed at its foot. at: its foot; a: the way the beast looked."""
    h = PLATES.get(size, size)
    g = np.random.default_rng(seed)
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    up = np.array([0, 0, 1.])
    N, M = 18, 26
    t = np.r_[np.linspace(0, .93, N-3), .965, .99, 1.]
    A = np.linspace(0, math.tau, M+1)
    w = np.interp(t, [0, .10, .34, .62, .84, .95, .99, 1.], [.155, .172, .178, .142, .082, .045, .020, .002])*h*g.uniform(.86, 1.14)
    th = w*np.interp(t, [0, .5, 1.], [.64, .58, .8])*g.uniform(.85, 1.1)
    bend = -(.16+.10*g.random())*h*t**1.9
    z = t*(h+sunk)-sunk
    checks = [(g.uniform(0, math.tau), g.uniform(.05, .13), g.uniform(.10, .26), g.uniform(0, .3), g.uniform(.6, .97)) for _ in range(9)]
    G, C = [], []
    for i in range(N):
        r = np.ones(M+1)
        dark = np.zeros(M+1)
        for q, wide, deep, lo, hi in checks:
            d = np.abs(np.angle(np.exp(1j*(A-q-.22*math.sin(t[i]*5+q))))) 
            k = np.exp(-(d/wide)**2)*np.clip((t[i]-lo)*8, 0, 1)*np.clip((hi-t[i])*8, 0, 1)
            r -= deep*k
            dark = np.maximum(dark, k)
        step = .05*((t[i]*11+.35*np.sin(A*2+seed)) % 1)     # each year's growth stands over the last
        r = (r+step)*(1+.10*np.sin(A*3+seed+t[i]*3))
        x = np.sign(np.cos(A))*np.abs(np.cos(A))**.9*w[i]*r+bend[i]
        y = np.sin(A)*th[i]*r+lean*z[i]
        G.append(at+o*x[:, None]+s*y[:, None]+up*(z[i]-.06*h*np.cos(A)*(.3+.7*t[i])*(t[i] < .97))[:, None])
        base = np.interp(t[i], [0, .25, .6, 1.], [.36, .46, .52, .74])
        m_ = np.clip(1-t[i]*3.4+.35*np.sin(A*4+seed), 0, 1)[:, None]
        c = base*(1.05-.75*dark)[:, None]*np.array((.94, .94, .96))
        C.append(c*(1-.65*m_)+np.array((.42, .64, .24))*.65*m_)
    G = np.array(G)
    G += F.noise3(G, seed+2, .40*h/3.4, 3)[..., None]*(G-(at+o*bend[:, None, None]+up*z[:, None, None]))*.16
    G[:, -1] = G[:, 0]
    f = np.cross(G[5, 1]-G[5, 0], G[6, 0]-G[5, 0]) @ (G[5, 0]-at-o*bend[5]-up*z[5]) < 0
    m.grid(ROCK, G, np.stack(np.broadcast_arrays((A*.16*h/2)[None]*.8+.3*seed, (z*.42)[:, None]), -1), np.array(C), True, back=bool(f))
    m.solid(at+up*h*.45-o*.05*h, (.38*h, .22*h, h*.9), a)


def scar(m, at, a, long=4., high=1.5, slope=.9, seed=0, ribs=5, spine=True, big=1.):
    """Where the turf has slid from a buried beast: raw earth in a hill's flank, hollowed under a torn lip that hangs over it with all its roots, a length of the backbone lying in the hollow joint to joint, and the ribs sweeping out of it. a: the way the flank looks."""
    import den_rich as R_
    from den_green import boulder, sward
    from den_room import CLAY
    g = np.random.default_rng(seed)
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    X, Y = np.linspace(-1, 1, 19), np.linspace(0, 1, 12)
    up = np.array([0, 0, 1.])
    edge = lambda x: 1+.10*math.sin(x*5+seed)+.07*math.sin(x*11+2*seed)
    f = lambda x, y: at+s*x*long/2*(1-.10*y)+up*(high*y*edge(x))-o*(slope*high*y)-o*.35*(1-abs(x)**3)*math.sin(math.pi*min(1, y*.98))+o*.80
    G = np.array([[f(x, y) for x in X] for y in Y])
    G += (F.noise3(G, seed, .8, 4)*.17)[..., None]*o+(F.noise3(G, seed+5, .3, 2)*.05)[..., None]*up
    k = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ o
    soil = np.array([.50, .50, .50])
    C = np.interp(np.abs(X), [0, .8, 1.], [1., .95, .7])[None, :, None]*np.interp(Y, [0, .5, .85, 1.], [1.05, .95, .62, .34])[:, None, None]*soil*(1+.22*F.noise3(G, seed+8, .5, 3))[..., None]
    m.grid(EARTH, G, np.stack(np.broadcast_arrays(X[None]*long/5, Y[:, None]*high/2), -1), C, True, back=bool(k < 0))
    # the torn lip: a mat of turf as thick as a forearm, its under side all roots
    E = np.linspace(-.93, .93, 27)
    L = []
    for x in E:
        d = max(0, abs(x)-.72)/.24
        p = f(np.clip(x, -1, 1), 1-.42*d*d)
        h_ = .20*(1+.4*math.sin(x*13+seed))
        out_ = .24*(1-d)*(1+.5*math.sin(x*8+seed*2))
        L.append([p-o*.55+up*.22, p-o*.12+up*.20, p+o*out_+up*.10, p+o*(out_+.05)-up*.02, p+o*(out_-.02)-up*h_, p-o*.10-up*(h_+.05)])
    L = np.array(L)
    L[:, 1:] += F.noise3(L[:, 1:], seed+4, .35, 2)[..., None]*.05
    f_ = np.cross(L[5, 2]-L[5, 1], L[6, 1]-L[5, 1]) @ (up+o*.3) < 0
    m.grid(EARTH, L, np.stack(np.broadcast_arrays(E[:, None]*long/4, np.array([0, .2, .32, .36, .42, .55])[None]), -1), np.array([[.40, .52, .22], [.42, .55, .24], [.44, .52, .26], [.42, .42, .36], [.30, .29, .27], [.15, .15, .14]])[None]*np.ones(L.shape), True, back=bool(f_))
    sward(m, [L[i, j]*(1-q)+L[i, j+1]*q+s*g.normal(0, .06) for i in range(27) for j in (0, 1) for q in (.2, .7)], seed+60, "mixed", (.14, .42))
    sward(m, [L[i, 2]+s*g.normal(0, .08)-up*.03 for i in range(27)], seed+61, "grass", (.2, .5))
    n = max(4, round(long*1.1))
    for i in range(n):                                      # its roots, that held it, and hold a clod here and there
        x = -.88+1.76*(i+g.uniform(.2, .8))/n
        R_.root_mass(m, f(x, .97)+o*.06-up*.10, o*.7-up*.4, high*g.uniform(.22, .42), seed*20+i, 3, 9)
    for i in range(34):                                     # what slid lies in a fan below: clods, stones
        x, q = g.uniform(-1.05, 1.05), g.uniform(0, 1)**1.5
        boulder(m, f(x, 0.)+o*(q*1.5-.2)+up*(-.05), g.uniform(.06, .24)*(1.2-.6*q), i+seed*9, .65, np.array((.48, .46, .44))*g.uniform(.7, 1.15) if i % 3 else (.70, .70, .64), .15+.4*(i % 4 == 0))
    if spine:
        n = max(4, round(long*.80/(.62*big*.72)))
        st = .62*big*.72
        for i in range(n):
            x = (i-(n-1)/2)*st/(long/2)
            c = f(x, .40+.06*math.sin(i*.8))+o*.10+up*.02*g.normal()
            c2 = f(x+.05, .40+.06*math.sin(i*.8+.2))+o*.10
            ax = F.unit(c2-c)
            d = F.unit(o*.75+up*.65+s*g.normal(0, .05))
            d = F.unit(d-ax*(d @ ax))
            q = F.unit(np.cross(ax, d))
            vertebra(m, c+d*.10*big, ax, q, .72*big*g.uniform(.94, 1.05), st, seed*50+i, d)
            beasts.bone(m, [c+d*.20*big, c+d*.52*big-ax*.05, c+d*.78*big-ax*.16*big], np.array([.085, .060, .040])*big, B, "all", 8, .45, (1.2, 1.5), np.array(OLD)*g.uniform(.9, 1.05), i+seed)      # the blade that stood up from its back
        for i in range(8):                                  # threads of root over the bones
            x = g.uniform(-.7, .7)
            p = f(x, .62)+o*.10
            R_.strand(m, p, o*.6-up+s*g.normal(0, .5), g.uniform(.5, 1.0), .014, g, o, .6, 4, .9, 6)
    for i in range(ribs):
        x = (-.75+1.5*(i+.5+g.uniform(-.12, .12))/ribs)
        c = f(x, .86)-o*.10-up*.05
        r = high*.62*g.uniform(.85, 1.1)*(1-.25*abs(x))
        q1 = 2.15 if g.random() > .25 else g.uniform(1.1, 1.6)      # some have snapped
        P = [c+o*(r*math.sin(q)*.95-.1)+up*(r*(math.cos(q)-1)*1.1)+s*.16*q for q in np.linspace(-.35, q1, 11)]
        beasts.bone(m, P, np.array([.105, .110, .112, .110, .105, .098, .088, .076, .062, .046, .026])*(.45+.45*big)*(1 if q1 > 2 else 1.1), B, "all", 9, .62, (1.2, None), np.array(OLD)*g.uniform(.86, 1.06), i+seed*3, (0, 0, 1), .22)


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
    import den_rich as R_
    from den_room import CLAY
    for j, (q, w_) in enumerate(((4, .11), (5, .09), (6, .12))):      # beds of charred earth stand out of the shell as ledges, broken where it has fallen
        run = []
        for i in range(n+1):
            if i < n and math.sin(s[i]*.9+j*2.1+seed) > -.72:
                run.append(A[q, i]-e*(.02+.05*math.sin(i*1.3+j)))
            else:
                if len(run) > 2:
                    R__ = np.array(run)
                    F.limb(m, R__, w_*(1+.4*np.sin(np.arange(len(run))*2.1+j)), CLAY[EARTH], "all", 6, (.22, .27, .33), tip=False)
                run = []
    nn = np.cross(A[5, 1:]-A[5, :-1], A[6, :-1]-A[5, :-1]).sum(0) @ e
    m.grid(SCREE, A[:4], np.stack(np.broadcast_arrays(s[None]/2, up[:4, None]/2), -1), np.array([1.1, 1.12, 1.05, .90])[:, None, None]*np.ones(A[:4].shape), True, back=bool(nn < 0))
    m.grid(SHELL, A[3:], np.stack(np.broadcast_arrays(s[None]/3, A[3:, :, 2].mean(1)[:, None]/3), -1), np.array([.86, .98, 1., .92, .62])[:, None, None]*np.ones(A[3:].shape), True, back=bool(nn < 0))
    B_ = np.array([row(*q) for q in turf])
    U = np.array([B_[0]+[0, 0, .02], B_[0]-e*.04-[0, 0, .20], (B_[0]+A[-1])/2-[0, 0, .30], A[-2]-e*.02])       # the soil under the turf, seen from below: no gap between the grass and the shell
    U = np.insert(U, 1, B_[0]+e*.10-[0, 0, .06], 0)       # it stands out over the shell, as thick as a man's arm is long
    U[2] = B_[0]+e*.12-[0, 0, .26]
    U[1:4] += F.noise3(U[1:4], seed+6, .6, 2)[..., None]*(e*.12+np.array([0, 0, .07]))
    m.grid(EARTH, U, np.stack(np.broadcast_arrays(s[None]/4, np.array([0, .05, .12, .22, .33])[:, None]), -1), np.array([.95, .85, .66, .46, .36])[:, None, None]*np.array([.40, .46, .50])*np.ones(U.shape), True, back=bool(np.cross(U[0, 1]-U[0, 0], U[1, 0]-U[0, 0]) @ e < 0))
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
        if g.random() < .42:                                # and its roots, out of the soil under it
            R_.root_mass(top, (B_[0, i]*.4+A[-1, i]*.6)+e*.04-[0, 0, .16], e*.8-np.array([0, 0, .5]), g.uniform(.5, 1.05), seed*30+i, 3, 8)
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
