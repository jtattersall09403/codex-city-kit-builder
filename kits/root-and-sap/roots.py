"""Great roots in the open: along the ground, over water, through a wall, round a place, on edge.

    great(M, P, R, state)              one root as thick as a house or as an arm, braided of three or four, its bark along it
    arch(span, high, r)                a root arch with treads pared along its back; returns (mesh, top(x) -> height of its back)
    curtain(M, a, b, z)                hair roots hanging along a line;  breach(M, at, turn, w, h)  roots thrust through a wall
    cage(r, high, ways)                roots grown over a round place and shut above it, open where a way goes in
    disc(r)                            a root plate torn up on edge;  stilts(trunk, n, high)  the bowed legs of a mangrove
state: rk.LIVE, rk.DEAD or rk.STONE.
"""
import math

import numpy as np

import hang
import rootkit as rk
from lite import craft
from rootkit import HEART, LIVE, MUD, STRAND, frames, mesh, sheet, spline, tube, unit


def great(M, P, R, state=LIVE, sides=18, plies=3, twist=.22, col=1., n=None, seed=1, strands=4, ends=(False, False), solid=True, moss=.5, blunt=False, mat=None):
    """The mass is one skin whose cross-section has `plies` lobes that wind along it; thinner roots lie in its valleys."""
    g = rk.rng(seed)
    mat = mat or (rk.BARK if np.asarray(state)[2] > 1 else STRAND)          # dead wood has the deep bark of its age
    P = np.asarray(P, float)
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    R = np.atleast_1d(np.asarray(R, float))
    n = n or int(np.clip(L/(R.mean()*.75), 6, 60))
    P = spline(P, n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    T, A, B = frames(P, (0, 0, 1.) if abs(unit(P[1]-P[0])[2]) < .8 else None)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    th = np.linspace(0, 2*math.pi, sides+1)
    w = twist/max(r.mean(), .1)*s
    ph = g.uniform(0, 6.28, 4)

    def rad(i, t):
        x = plies*(t-w[i])/2+ph[0]
        lob = abs(np.cos(x))**.7-.62
        if sides >= 48:          # near enough to be walked under: the cords it is made of, which part and close again, the clefts between them a hand deep, and knots
            m, u = round(sides/5.3), s[i]/max(r.mean(), .3)
            c_ = np.sin(m/2*t+1.5*np.sin(u*.8+ph[1]+2*np.sin(t+ph[2]))+.8*np.sin(u*2.1+3*t+ph[0]))
            k_ = np.exp(-(((u*.55+ph[3]) % 1.-.5)/.10)**2-((np.cos(t-2.4*np.floor(u*.55+ph[3])+ph[2])-1)/.05)**2)
            e_ = 1 if not blunt else np.clip((s[-1]-s[i])/(1.3*r[-1]), .22, 1)          # towards a worn stump the clefts close
            lob = lob*.75+e_*.62*(abs(c_)**.55-.62)*(.6+.4*np.sin(u*1.3+2*t+ph[1]))+.12*np.sin(m*1.7*t+2*np.sin(u*1.9+ph[0]))+e_*.55*k_
        return r[i]*(1+.30*lob+.05*np.sin(5*t+ph[1]+s[i]*1.3)+.045*np.sin(round(sides/2.6)*t+ph[3]-.5*s[i]/max(r.mean(), .3))+.05*np.sin(s[i]*1.1/max(r.mean(), .3)+ph[2]))
    I = np.arange(n)[:, None]
    q = rad(I, th[None])
    d = A[:, None]*np.cos(th)[None, :, None]+B[:, None]*np.sin(th)[None, :, None]
    X = P[:, None]+d*q[..., None]
    X[:, -1] = X[:, 0]
    N = np.zeros_like(X)
    du, dv = np.gradient(X, axis=0), np.gradient(X[:, :-1], axis=1)
    dv = np.concatenate([(np.roll(X[:, :-1], -1, 1)-np.roll(X[:, :-1], 1, 1)), ], 1)
    N[:, :-1] = unit(np.cross(du[:, :-1], dv))
    N[:, -1] = N[:, 0]
    N = np.where((N*d).sum(-1, keepdims=True) < 0, -N, N)
    rep = max(1, round(2*math.pi*r.mean()/2.4))
    UV = np.stack(np.broadcast_arrays((s/2.4+ph[3])[:, None], th[None]/(2*math.pi)*rep), -1)
    c = np.repeat((np.clip(.50+.55*(q/r[:, None]-.80)/.28, .42 if sides < 48 else .20, 1.15))[..., None], 3, -1)*state*col
    up = np.clip(N[..., 2:], 0, 1)*moss*(.6+.4*np.sin(s*1.7+ph[0]))[:, None, None]
    c = c*(1-up)+c*np.array([.66, .98, .42])*up
    sheet(M, mat, X, UV, N, c)
    for e, on in zip((0, -1), ends):
        if on:          # a torn end: dark heart in a ragged rim
            k = P[e]+T[e]*(-1 if e == 0 else 1)*r[e]*.05
            Q = X[e, :-1] if e else X[e, :-1][::-1]
            w_ = T[e]*(-1 if e == 0 else 1)
            q_ = np.array([1., .93, .80, .62, .40, .18, .0])          # its rings, each worn to a depth of its own, and the splinters it tore in
            Y = np.stack([P[e]+(X[e]-P[e])*k_+w_*r[e]*(d_+.03*np.sin(th*5+k_*9)+.05*np.sin(th*11+k_*4)*(k_ > .3))[:, None] for k_, d_ in zip(q_, (0., .05, -.02, .03, -.06, -.12, -.16))])
            NN = unit(np.cross(np.gradient(Y, axis=0), np.gradient(Y, axis=1))+w_*1e-4)
            sheet(M, HEART, Y, np.stack([np.broadcast_to(th/(2*math.pi)*.35, Y.shape[:2]), np.broadcast_to(q_[:, None]*r[e]/2.4+.2, Y.shape[:2])], -1), np.where((NN @ w_)[..., None] < 0, -NN, NN), np.array([.50, .95, .62, .90, .58, .40, .22])[:, None, None]*np.ones((1, sides+1, 1))*state)
            for _ in range(13):
                a_, k_ = g.uniform(0, 6.28), g.uniform(.45, .98)
                s_ = P[e]+(A[e]*math.cos(a_)+B[e]*math.sin(a_))*r[e]*k_
                l_ = r[e]*g.uniform(.25, .95)
                tube(M, [s_-w_*.15, s_+w_*l_*.5+g.normal(0, .02, 3), s_+w_*l_+g.normal(0, .05, 3)], [r[e]*.11, r[e]*.075, .004], 4, HEART, state*g.uniform(.5, 1.05), tip=True)
    if blunt:          # its last end is a worn stump: the bark drawn in over a dark, rotted heart
        E, c0 = X[-1], P[-1]
        e1 = c0+(E-c0)*.90+T[-1]*r[-1]*.34+T[-1]*(.16*r[-1]*np.sin(th*3+ph[1])+.10*r[-1]*np.sin(th*7+ph[2]))[:, None]
        e2 = c0+(E-c0)*.52+T[-1]*r[-1]*.42+T[-1]*(.12*r[-1]*np.sin(th*5+ph[3]))[:, None]
        e3 = c0+(E-c0)*.12+T[-1]*r[-1]*.05
        for a_, b_, m_, k_ in ((E, e1, STRAND, (.8, .75)), (e1, e2, HEART, (.7, .4)), (e2, e3, HEART, (.4, .10))):
            Y = np.stack([a_, b_])
            NN = unit(np.cross(np.gradient(Y, axis=1), np.broadcast_to(b_-a_, Y.shape)))
            NN = np.where((NN*(T[-1]+.6*unit(Y-c0)*(1 if m_ == STRAND else .2))).sum(-1, keepdims=True) < 0, -NN, NN)
            sheet(M, m_, Y, np.stack([np.stack([0*th, 0*th+.4]), np.stack([th/(2*math.pi)*rep]*2)], -1), NN, np.array(k_)[:, None]*state)
        M.poly(HEART, e3[:-1] if np.cross(e3[1]-e3[0], e3[2]-e3[1]) @ T[-1] > 0 else e3[:-1][::-1], None, .08)
    for j in range(strands):          # roots laid in the valleys
        t = ph[0]*-2/plies+(2*j+1)*math.pi/plies*(1 if j < plies else .5)+g.uniform(-.2, .2)
        a, b = sorted(g.choice(n, 2, replace=False)) if j >= plies else (0, n-1)
        if b-a < 4:
            continue
        i = np.arange(a, b+1)
        tt = t+w[i]+.18*np.sin(s[i]*.9+j)
        rr = r[i].mean()*g.uniform(.12, .22)
        sink = np.interp(np.arange(len(i)), [0, 2, len(i)-3, len(i)-1], [rr*1.3, 0, 0, rr*1.3])          # it comes out of the wood and goes back into it: cut off on top, it reads as a plank nailed on
        p = P[i]+(A[i]*np.cos(tt)[:, None]+B[i]*np.sin(tt)[:, None])*(rad(i, tt)+.02-sink)[:, None]
        tube(M, spline(p, 2*len(p)-1), [rr*.45, rr*.9, rr, rr*.8, rr*.35], 8, mat, state*col*g.uniform(.8, 1.05), tip=False)
    if solid:
        for i in range(0, n-1, 2):
            j = min(i+2, n-1)
            M.hull(np.concatenate([P[k]+d[k, ::3]*r[k]*.98 for k in (i, j)]))
    return P, r


def treads(M, path, wide=1.25, seed=2, rise=.24, r=0., stock=None):
    """Treads along a line that climbs: each a root pared flat, bedded in what it lies on, with a solid of its own."""
    g = rk.rng(seed)
    path = spline(path, 400)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(path[:, :2], axis=0).T))]
    z, out, last = path[:, 2], [], None
    i = 0
    marks = [0]
    for k in range(1, len(path)):
        if abs(z[k]-z[marks[-1]]) >= rise or s[k]-s[marks[-1]] >= .62:
            marks.append(k)
    for a, b in zip(marks, marks[1:]+[len(path)-1]):
        if b <= a:
            continue
        p, q = path[a], path[b]
        f = unit((q-p)*(1, 1, 0))
        if not np.isfinite(f).all() or np.hypot(*(q-p)[:2]) < .05:
            continue
        side = np.array([-f[1], f[0], 0])
        d = np.hypot(*(q-p)[:2])+.10
        top = max(p[2], q[2])
        w = wide*g.uniform(.92, 1.08)
        c = (p+q)/2*(1, 1, 0)
        k = g.uniform(-.05, .05)
        n = 7
        u = np.linspace(-w/2, w/2, n)
        lo, hi = -d/2-.02*np.sin(u*5+a), d/2+.02*np.sin(u*4+b)
        X = np.stack([c+side*u[:, None]+f*(lo+k*u)[:, None], c+side*u[:, None]+f*(hi+k*u)[:, None]], 0)
        sagz = top+.0*u-.03*abs(u/w*2)**4
        X[..., 2] = sagz
        U = np.stack([np.broadcast_to(u/2.4+a*.13, (2, n)), np.stack([lo, hi])/2.4+a*.31], -1)[..., ::-1]
        sheet(M, HEART, X, U, np.broadcast_to((0, 0, 1.), X.shape), g.uniform(.72, .95))
        for sgn, e in ((-1, 0), (1, 1)):          # the rounded bark left on its front and back
            Y = np.stack([X[e], X[e]+f*sgn*.055-(0, 0, .07), X[e]+f*sgn*.02-(0, 0, .20)])
            NN = np.stack([np.broadcast_to(unit(f*sgn*.4+(0, 0, 1.)), X[e].shape), np.broadcast_to(f*sgn, X[e].shape), np.broadcast_to(unit(f*sgn-(0, 0, .8)), X[e].shape)])
            sheet(M, STRAND, Y, np.stack([np.broadcast_to(u/2.4+a*.17, (3, n)), np.broadcast_to(np.array([0, .04, .1])[:, None]+a*.23, (3, n))], -1), NN, LIVE*g.uniform(.7, .95))
        for e, sgn in ((0, -1), (-1, 1)):          # its two sawn ends
            Y = np.stack([np.stack([X[0, e], X[1, e]]), np.stack([X[0, e], X[1, e]])-(0, 0, .20)-side*sgn*.04])
            sheet(M, HEART, Y, np.stack([np.stack([[0, d], [0, d]]), np.stack([[0, 0], [.2, .2]])], -1)/2.4+a*.17, np.broadcast_to(side*sgn, Y.shape), .8)
        M.hull(np.array([[*(c+side*i*w/2+f*j*d/2)[:2], v] for i in (-1, 1) for j in (-1, 1) for v in (top, top-.22)]))
        out.append((c+(0, 0, top), f))
    if len(out) > 2:          # a root led up each side, that the treads are let into
        T = np.array([c for c, _ in out])
        F = np.array([f for _, f in out])
        S = np.stack([-F[:, 1], F[:, 0], 0*F[:, 0]], 1)
        for q in (-1, 1):
            E = T+S*q*(wide/2-.03)-(0, 0, .13)
            E = np.vstack([E[0]-F[0]*.45-(0, 0, .30), E, E[-1]+F[-1]*.35-(0, 0, .22)])
            tube(M, spline(E, len(E)*2), [.10, .115, .10, .11, .09], 7, STRAND, LIVE*g.uniform(.68, .85), tip=False)
    return out


def arch(span=16., high=5.2, r=.85, state=LIVE, seed=1, steps=True, wide=1.2, dive=1.6, rail=True, twin=True, grown=True):
    """A root arch from bank to bank along x, its middle at 0. Its slopes are ones a person climbs; its crown is round."""
    M, g = mesh.Mesh(), rk.rng(seed)
    x = np.array([-.5, -.42, -.28, -.14, 0, .14, .28, .42, .5])*span
    k = 1-np.abs(x)/(span/2)
    z = high*np.array([-.02, .17, .52, .84, .97, .86, .54, .18, -.02])
    y = .35*np.sin(x*.4+seed)
    P = np.vstack([(x[0]-dive*.5, y[0], -dive), np.stack([x, y, z-r], 1), (x[-1]+dive*.5, y[-1], -dive)])
    C, w_ = great(M, P, [r*1.35, r*1.2, r, r*.92, r, r*1.2, r*1.35], state, seed=seed, plies=3, twist=.35, strands=7, sides=48, n=46, mat=rk.BARK)
    if grown:
        hang.hair(M, C, w_, 70, 1.8, seed, state, floor=.2)
        hang.green(M, C, w_, 190, seed+1, 1.05, side=1.3, bare=.75)
    if twin:          # a second root beside the first, crossing it at the crown
        Q = P+np.stack([0*P[:, 0], np.interp(P[:, 0], [-span/2, 0, span/2], [1.25, -.5, -1.35])*r, -.35*r-.25*r*np.cos(P[:, 0]*.5)], 1)
        great(M, Q, [r*.75, r*.6, r*.55, r*.6, r*.75], state, seed=seed+7, plies=2, twist=.5, strands=3, sides=14, solid=False, mat=rk.BARK)
    top = lambda q: np.interp(q, x, z)
    if steps:
        c = spline(np.stack([x[1:-1]*1.10, y[1:-1], np.r_[.12, z[2:-2]+.10, .12]], 1), 60)
        T = treads(M, c, wide, seed)
        if rail:
            led(M, T, wide, state, seed)
    for i in range(0 if grown else 5):          # hair roots under the crown
        q = g.uniform(-.3, .3)*span
        p = np.array([q, g.uniform(-.4, .4), top(q)-2*r+.1])
        tube(M, [p, p-(g.uniform(-.1, .1), g.uniform(-.1, .1), .8), p-(g.uniform(-.2, .2), 0, g.uniform(1.2, 2.2))], [.05, .03, .012], 4, STRAND, state*.8)
    return M, top


def led(M, T, wide, state=LIVE, seed=1):
    """Hand rails by a stair pared in a root: young roots led along over forked withies, a second wound about each, a cord below. T: what `treads` gave."""
    g = rk.rng(seed+40)
    for q in (-1, 1):
        H = []
        for i, (p, f) in enumerate(T):
            if i % 3 == 0 or i == len(T)-1:
                e = np.array([-f[1], f[0], 0])
                c = p+e*q*(wide/2-.02)
                h = c+(0, 0, .95*g.uniform(.94, 1.06))+e*q*g.uniform(.06, .15)+f*g.uniform(-.07, .07)
                tube(M, spline([c-(0, 0, .35), c+(0, 0, .4)+e*q*.06+f*g.uniform(-.05, .05), h+(0, 0, .05)], 6), [.056, .042, .034], 7, STRAND, state*g.uniform(.66, .9), tip=True)
                rk.gripping.hang(M, [c+(0, 0, .02)], rk.ROOT_, .25, .008, i, each=2)
                H.append(h)
                craft.bind(M, h-(0, 0, .02), (0, 0, 1.), .044, 3, rk.FIBRE, .011)
        n = len(H)*5
        Q = spline(H, n)
        t = np.arange(n)
        Q = Q+np.array([0, 0, 1.])*(.030*np.sin(t*1.1+q)+.014*np.sin(t*2.7))[:, None]
        tube(M, Q, [.060, .050, .058, .046, .055], 8, STRAND, state*.95, tip=True)
        S = np.cross(unit(np.gradient(Q, axis=0)), (0, 0, 1.))
        w = t*1.25+seed
        tube(M, Q+(S*np.cos(w)[:, None]+np.array([0, 0, 1.])*np.sin(w)[:, None])*.062, [.014, .026, .022, .012], 6, STRAND, state*.78, tip=True)
        rk.wand(M, spline(np.array(H)-(0, 0, .44), n), .018, row="rope", sides=5, col=.8)


def ramp(a, b, r=.7, wide=1.3, state=LIVE, seed=1, rail=True, grown=True, arched=0):
    """A root that comes out of the ground at a and leads up to a deck's edge at b, treads pared along its back. a and b: walked points. arched: 1 or -1, the side a second root leaps from, over the way; 0 none."""
    M = mesh.Mesh()
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit((b-a)*(1, 1, 0))
    s = np.array([-f[1], f[0], 0])
    m, q = a*.5+b*.5+s*.35, np.array([0, 0, r])
    C, w_ = great(M, [a-f*2.4-(0, 0, 2.0), a-f*.6-q-(0, 0, .15), a*.72+b*.28+s*.2-q-(0, 0, .05), m-q-(0, 0, .02), a*.22+b*.78+s*.2-q-(0, 0, .06), b-f*.1-q-(0, 0, .22), b+f*1.6-(0, 0, 2.4*r+.3)], [r*1.2, r*1.15, r*1.05, r, r*.95, r*.85, r*.6], state, seed=seed, plies=3, twist=.4, strands=9, sides=22, n=26)
    if grown:
        hang.hair(M, C, w_, 26, 1.1, seed, state, floor=min(a[2], b[2])+.1)
        hang.green(M, C, w_, 90, seed+1, .50, side=1.1, bare=1.1)
    great(M, [a-f*1.6+s*1.3-(0, 0, 1.4), a+(b-a)*.25+s*1.1-(0, 0, r*1.5), m-s*.2-(0, 0, 2.2*r), a+(b-a)*.75-s*.9-(0, 0, 1.6*r), b+f*.8-s*.7-(0, 0, 2.*r)], [r*.6, r*.5, r*.45, r*.4, r*.3], state, seed=seed+5, plies=2, twist=.5, strands=2, sides=10, solid=False)
    T = treads(M, [a, a*.72+b*.28+s*.2, m, a*.22+b*.78+s*.2, b-f*.05], wide, seed, rise=.22)
    if rail:
        led(M, T, wide, state, seed)
    if arched:          # a second root that leaps over the way up, as high as two men over it, and goes down by the deck
        o = -s*(wide/2+r*.75)*arched
        h = [a-f*1.9+o*1.5-(0, 0, 1.2), a+f*.1+o*1.35+(0, 0, 1.3), a*.72+b*.28+o*1.15+(0, 0, 3.3), m+o*.55+(0, 0, 4.1), a*.26+b*.74-o*.55+(0, 0, 3.75), b-o*1.35-f*.25+(0, 0, 1.7), b-o*1.75-f*.1-(0, 0, 1.2), b-o*1.5-f*.4-(0, 0, 3.4)]
        C, w_ = great(M, h, [r*.74, r*.66, r*.56, r*.50, r*.48, r*.46, r*.44, r*.40], state, seed=seed+9, plies=3, twist=.5, strands=5, sides=48, n=52, solid=False, moss=.8, mat=rk.BARK)
        hang.hair(M, C[8:-10], w_[8:-10], 30, 1.0, seed+2, state, floor=min(a[2], b[2])+2.3)
        hang.green(M, C, w_, 100, seed+3, .48, ("fern", "fern", "ivy", "trails", "mat"), 1.1, (.85, 1., .7), k0=3, k1=len(C)-6)
    return M


def curtain(M, a, b, long=2.4, n=None, state=LIVE, seed=1, thick=.045, gap=.17, sway=.18):
    """Roots hanging side by side from the line a-b."""
    g = rk.rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = n or max(3, round(np.linalg.norm(b-a)/gap))
    f = unit(b-a)
    s = np.array([-f[1], f[0], 0])
    for i in range(n):
        p = a+(b-a)*((i+g.uniform(.1, .9))/n)+s*g.uniform(-.12, .12)
        l = long*g.uniform(.45, 1.)
        w = g.uniform(-sway, sway, (3, 2))
        P = [p+(0, 0, .15)]+[p+f*w[k, 0]*(k+1)/2+s*w[k, 1]*(k+1)/2-(0, 0, l*(k+1)/3) for k in range(3)]
        r = thick*g.uniform(.4, 1.5)
        tube(M, spline(P, 6), [r, r*.8, r*.55, r*.2], 5 if r > .04 else 4, STRAND, state*g.uniform(.62, 1.))


def breach(M, at, turn, w=1.8, h=2.3, deep=2.2, state=LIVE, seed=1, n=9, r=.20):
    """Roots that came through a wall at `at` and spread over the floor on this side (the way `turn` looks); a person walks between them."""
    g = rk.rng(seed)
    f, s = np.array([math.cos(turn), math.sin(turn), 0]), np.array([-math.sin(turn), math.cos(turn), 0])
    at = np.asarray(at, float)
    for i in range(n):
        q = -1 if i % 2 else 1
        x = q*(w/2+g.uniform(.0, .45))
        z = g.uniform(.2, h+.3)
        rr = r*g.uniform(.45, 1.25)
        P = [at-f*.7+s*x*.7+(0, 0, z), at+f*.1+s*x+(0, 0, z*.95), at+f*deep*.35+s*(x+q*.35)+(0, 0, z*.55), at+f*deep*.7+s*(x+q*g.uniform(.2, .9))+(0, 0, rr*.5), at+f*deep*g.uniform(.9, 1.3)+s*(x+q*g.uniform(.4, 1.4))-(0, 0, rr*.8)]
        tube(M, spline(P, 12), [rr, rr*1.1, rr*.8, rr*.35], 6, STRAND, state*g.uniform(.7, 1.), tip=False)


def cage(r=4., high=4.2, ways=(0.,), n=14, state=LIVE, seed=1, thick=.24, weave=2, way=1.5, eye=.5):
    """Roots that rise round a circle and lean together over it. ways: angles left open, `way` metres wide."""
    M, g = mesh.Mesh(), rk.rng(seed)
    A = np.linspace(0, 2*math.pi, n, endpoint=False)+g.uniform(-.06, .06, n)
    near = lambda a: min(abs((a-w+math.pi) % (2*math.pi)-math.pi) for w in ways)*r if ways else 9.
    for i, a in enumerate(A):
        if near(a) < way/2+.12:          # led aside: it frames the way in
            w = min(ways, key=lambda w: abs((a-w+math.pi) % (2*math.pi)-math.pi))
            q = 1 if (a-w+math.pi) % (2*math.pi) > math.pi else -1
            a = w+q*(way/2+.25)/r
        t = g.uniform(.75, 1.3)*thick
        w = g.uniform(-.25, .25)
        P = []
        for k, (q, z) in enumerate(((1.10, -.5), (1.02, .5), (1.0, high*.42), (.86, high*.74), (.55, high*.95), (.16, high*(1.02+.05*g.random())))):
            b = a+w*k/3+.05*math.sin(k*2+i)
            P.append((r*q*math.cos(b), r*q*math.sin(b), z))
        tube(M, spline(P, 14), [t*1.5, t*1.15, t, t*.8, t*.45], 7, STRAND, state*g.uniform(.75, 1.), tip=True)
        M.hull(np.array([[P[k][0]+u, P[k][1]+v, P[k][2]] for k in (0, 2) for u in (-t, t) for v in (-t, t)]))
        if i % 2 == 0:
            tube(M, spline([P[1], (P[1][0]*1.2, P[1][1]*1.2, .15), (P[1][0]*1.5, P[1][1]*1.5, -.25)], 6), [t, t*.7, t*.4], 5, STRAND, state*.8, tip=False)
    for k in range(weave*3):          # thinner ones across them, out of the way of a head
        z = high*(.52+.42*k/(weave*3))
        rr = r*math.cos(min(1.45, max(0, (z/high-.42)*1.75)))**.55*1.02
        a0 = g.uniform(0, 6.28)
        q = np.linspace(0, g.uniform(2.2, 4.4), 16)
        P = np.stack([rr*np.cos(a0+q), rr*np.sin(a0+q), z+.28*np.sin(q*3+k)], 1)
        tube(M, P, [thick*.18, thick*.38, thick*.15], 5, STRAND, state*g.uniform(.7, .95))
    return M


def disc(r=3.6, seed=1, state=rk.DEAD, n=40, hole=None):
    """The root plate of a fallen tree, on edge: its face looks along -x, its middle at 0, 0, 0; the trunk leaves it along +x. Earth is still packed between
    its roots: big ones that turn out of the trunk and fork, a tangle over the face, and hair that hangs down. n sets how many; none is a straight horn."""
    M, g = mesh.Mesh(), rk.rng(seed)
    a, q = np.linspace(0, 2*math.pi, 49), np.array([0, .22, .42, .60, .76, .89, 1.])
    ph = g.uniform(0, 6.28, 7)
    edge = .80*(1+.10*np.sin(3*a+ph[0])+.10*np.sin(5*a+ph[1])+.09*np.sin(9*a+ph[2])+.07*np.sin(17*a+ph[4]))
    rr = q[:, None]*edge[None]*r
    lump = .10*np.sin(6*a[None]+q[:, None]*9+ph[3])+.09*np.sin(11*a[None]-q[:, None]*13+ph[5])+.06*np.sin(19*a[None]+q[:, None]*21+ph[6])
    face = lambda k, t: -.24*r*(1-np.asarray(k)**2)-.05
    dep = face(q[:, None], a)+lump*r*.42*np.sin(np.clip(q[:, None]*1.1, 0, 1)*math.pi)**.5
    F = np.stack([np.broadcast_to(dep, rr.shape), rr*np.cos(a), rr*np.sin(a)], -1)
    F[:, -1] = F[:, 0]
    B = np.stack([F[-1], F[-1]*(0, .97, .97)+(.16*r, 0, 0)+np.stack([.05*r*np.sin(7*a), 0*a, 0*a], -1), F[-1]*(0, .70, .70)+(.34*r, 0, 0), F[-1]*(0, .46, .46)+(.62*r, 0, 0)])
    B[:, -1] = B[:, 0]
    red = np.array([1.12, .84, .66])
    for X, look, tone in ((F, (-1., 0, 0), .55+.30*q[:, None]+2.2*lump), (B, None, np.array([.75, .62, .5, .4])[:, None]*np.ones((1, 49)))):
        N = unit(np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))+1e-9)
        o = np.broadcast_to(np.array(look), X.shape) if look else unit(X*(0, 1, 1)+(.5, 0, 0))
        N = np.where((N*o).sum(-1, keepdims=True) < 0, -N, N)
        sheet(M, MUD, X, np.stack([X[..., 1]+X[..., 0]*.5, X[..., 2]+X[..., 0]*.5], -1)/2.4, N, np.repeat(np.clip(tone, .25, 1.)[..., None], 3, -1)*red)
    k_ = n/40
    ring = lambda b: float(np.interp(b % (2*math.pi), a, edge))*r

    def gnarl(P, amp, m):          # a root's line with bends of its own
        P = spline(P, m)
        t = np.linspace(0, 1, m)
        w = np.sin(t*g.uniform(7, 12)+g.uniform(0, 6))[:, None]*g.normal(0, 1, 3)+np.sin(t*g.uniform(14, 22)+g.uniform(0, 6))[:, None]*g.normal(0, .5, 3)
        return P+w*amp*np.sin(np.clip(t*1.15, 0, 1)*math.pi*.5)[:, None]
    for i in range(round(24*k_)):
        b = i*2*math.pi/round(24*k_)+g.uniform(-.12, .12)
        e, s = np.array([0, math.cos(b), math.sin(b)]), np.array([0, -math.sin(b), math.cos(b)])
        R0, L, w = r*g.uniform(.055, .105), ring(b)*(g.uniform(1.30, 2.05) if e[2] > -.2 else g.uniform(1.05, 1.42)), g.uniform(-.6, .6)
        if L*e[2] < -r*1.0:
            L = r*1.0/abs(e[2])
        x = g.uniform(-.30, .22)*r
        P = gnarl([e*r*.30+(.85*r, 0, 0), e*r*.52+(.42*r, 0, 0), e*ring(b)*.88+(.10*r, 0, 0), e*(ring(b)*.5+L*.5)+s*w*.25*r+(x*.4, 0, 0), e*L+s*w*.6*r+(x, 0, -.10*r*g.random())], R0*.55, 15)
        c = state*g.uniform(.68, 1.05)
        tube(M, P, [R0*1.5, R0*1.35, R0*1.1, R0*.75, R0*.42, R0*.12], 8, STRAND, c)
        for f in range(2):
            j = int(g.integers(7, 12))
            h = e*g.uniform(.3, .9)+s*g.choice([-1, 1])*g.uniform(.5, 1.)+(g.uniform(-.6, .3), 0, -.25)
            l, R1 = r*g.uniform(.22, .55), R0*np.interp(j, [0, 14], [1.3, .3])*.75
            tube(M, gnarl([P[j], P[j]+h*l*.4, P[j]+h*l+(0, 0, -.12*l)], R1*.7, 8), [R1, R1*.7, R1*.4, R1*.1], 6, STRAND, c*.95)
    for i in range(round(34*k_)):          # the tangle over its face
        b, u0, u1 = g.uniform(0, 6.28), g.uniform(.0, .35), g.uniform(.6, 1.12)
        t = np.linspace(0, 1, 12)
        u, bb = u0+(u1-u0)*t, b+g.uniform(-1.0, 1.0)*t+.12*np.sin(t*9+i)
        R0 = r*g.uniform(.014, .045)
        E = np.array([ring(v) for v in bb])
        P = np.stack([face(np.clip(u, 0, 1), 0)-R0*.6-.10*r*np.sin(t*7+i)**2*g.random(), u*E*np.cos(bb), u*E*np.sin(bb)], 1)
        P[0, 0] += R0*3
        tube(M, P, [R0*1.2, R0, R0*.8, R0*.25], 6, STRAND, state*g.uniform(.6, 1.05))
    for i in range(round(110*k_)):          # hair
        b, u = g.uniform(0, 6.28), g.uniform(.25, 1.1)
        p = np.array([face(min(u, 1), 0)-.02 if u < .95 else g.uniform(-.05, .3)*r, u*ring(b)*math.cos(b), u*ring(b)*math.sin(b)])
        l, o = r*g.uniform(.10, .38), np.array([-g.uniform(.2, .7), .5*math.cos(b), .4*math.sin(b)])
        R0 = r*g.uniform(.0035, .009)
        tube(M, spline([p-o*.06, p+o*l*.5, p+o*l*.8-(0, 0, l*.45), p+o*l*.9-(0, 0, l*1.1)], 6), [R0*1.4, R0, R0*.6, R0*.2], 4, STRAND, state*g.uniform(.5, .95))
    k = np.linspace(0, 2*math.pi, 9)[:-1]
    M.hull(np.array([[x, r*.80*math.cos(t), r*.80*math.sin(t)] for x in (-.35, .5) for t in k]))
    return M


def stilts(t, n=8, high=4.5, out=2.2, r=.30, seed=1, ground=None):
    """Bowed legs under a trunk whose foot hangs `high` over the ground."""
    M, g = t.M, rk.rng(seed)
    ground = ground or (lambda x, y: 0.)
    for i in range(n):
        a = i*2*math.pi/n+g.uniform(-.18, .18)
        d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-d[1], d[0], 0])
        R0, w = r*g.uniform(.75, 1.25), g.uniform(-.5, .5)
        o = t.r+out*g.uniform(.8, 1.25)
        f = d*o+s*w
        P = [t.point(a, high+1.6, -R0*.6), t.point(a, high+.3, R0*.4), d*(t.r+out*.62)+(0, 0, high*.80), f*1.0+(0, 0, high*.40), f*1.06+(0, 0, ground(*(f*1.06)[:2])+.1), f*1.12+(0, 0, ground(*(f*1.12)[:2])-.9)]
        tube(M, spline(P, 14), [R0*1.3, R0*1.1, R0*.9, R0*.8, R0*.9], 7, STRAND, t.tint*g.uniform(.75, .95), tip=False)
        for u, v in zip(P[1:-1], P[2:]):
            M.hull(np.array([np.asarray(q)+(x, y, 0) for q in (u, v) for x in (-R0, R0) for y in (-R0, R0)]))
