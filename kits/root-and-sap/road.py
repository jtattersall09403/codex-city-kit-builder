"""The inside of a root, as pieces that meet: every open end is one ring, END (half as wide as it is, how high), so any piece joins any other.

    road(line, seed, state)                       a length along any line of floor points, level or climbing: straight, bend, climb, drop
    chamber(r, high, ways, seed, state)           a round place with a ring at each angle of `ways`, `out` metres from its middle: fork, den, nest, hall
    fallen(...)                                   an end choked with splinters and earth;  mouth()  the ring in a bank, seen from outside
Each returns a Way: its mesh M, ends [(point, angle it leaves by)], skin(s, f) and inward(s, f) for what is hung on its wall.
Climbs stay under 32 degrees. LIVE roads are brown and damp with green in their hollows; DEAD ones grey, dry and cracked.
"""
import math

import numpy as np

import rootkit as rk
from rootkit import DEAD, HEART, LIVE, MUD, STRAND, loft, mesh, sheet, spline, tube, unit

END = (1.75, 3.05)
F0 = np.linspace(-.02, math.pi+.02, 25)
F1 = np.linspace(-.02, math.pi+.02, 41)


def ring(p, a, w=END[0], h=END[1], f=F0):
    """The ring every piece ends in: at floor point p, crossed by someone who walks along angle a. From his right hand over his head to his left."""
    c, s = np.cos(f), np.sin(f)
    X, Z = np.sign(c)*abs(c)**.70*w, np.sign(s)*abs(s)**.82*h
    side = np.array([math.sin(a), -math.cos(a), 0])
    return np.asarray(p, float)+side*X[..., None]+np.array([0, 0, 1.])*Z[..., None]


def dangle(M, p, l, state, g, r=.024, out=None, near=False):
    """A root that came through overhead and hangs, `l` long: it wanders, kinks where it met a stone, and forks, and its forks fork. A straight one reads as a stick. out: the way off a wall behind it."""
    q = np.linspace(0, 1, 13)
    a, b, c, e = g.uniform(-.22, .22)*l, g.uniform(-.22, .22)*l, g.uniform(0, 6.28), g.uniform(.03, .07)*min(1.4, l+.3)
    T = np.asarray(p)+np.stack([a*q+e*np.sin(q*7+c)+.4*e*np.sin(q*19+c*3), b*q+e*np.cos(q*6+c*2)+.4*e*np.cos(q*17+c), .1-(l+.1)*q], 1)
    if out is not None:
        T += np.asarray(out)*(.22*l*np.sin(q*2.2))[:, None]
    T[0] = p+np.array([0, 0, .06])-(0 if out is None else np.asarray(out)*.06)
    tube(M, spline(T, 20 if near else 12), [r*1.5, r, r*.8, r*.55, r*.18], 6 if near else 5, STRAND, state*.85, tip=True)
    for j, w in ((3, .55), (5, .7), (7, .5), (9, .35))[::1 if near else 2]:
        t, v = np.linspace(0, 1, 7), g.uniform(-.5, .5, 2)*l*w
        m = l*w*g.uniform(.35, .8)
        F = T[j]+np.stack([v[0]*t**.8+.25*e*np.sin(t*9+j), v[1]*t**.8+.25*e*np.cos(t*8+j), -m*t**1.3], 1)
        tube(M, F if near else F[::2], [r*.62, r*.4, r*.12], 5 if near else 4, STRAND, state*.85, tip=True)
        for k in (3, 5) if near else (4,):
            v2 = v*.5+g.uniform(-.3, .3, 2)*l*w
            tube(M, F[k]+np.stack([v2[0]*t[::2]*.7, v2[1]*t[::2]*.7, -m*.45*t[::2]**1.2], 1), [r*.28, r*.18, r*.06], 4, STRAND, state*.85, tip=True)


def braided(M, c, a, n=9, seed=1, state=LIVE, span=(-.5, 1.3), thick=(.10, .24), w=END[0], h=END[1], foot=1.2, line=None):
    """A round mouth as roots make it: n of them one behind another, each up one side of the way, over it and down the other, none quite beside the next; at the floor they turn
    aside and run out along it before they dive. line: the way it goes, foot to foot, if it lies on a wall. c: the floor point in the middle of the way; a: the angle it leaves by; span: how far before and behind c they stand."""
    g = rk.rng(seed*7+3)
    d, s_, up = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.])
    c = np.asarray(c, float)
    for i in range(n):
        x0 = span[0]+(span[1]-span[0])*(i+g.uniform(.2, .8))/n
        r = g.uniform(*thick)*(1.35 if i % 4 == 0 else 1.)
        t = np.linspace(-.62, math.pi+.62, 23)          # an ellipse whose middle is over the floor: the lower corners of the way are round
        k = np.linspace(-1, 1, 23)
        rx, rz, zc = w+.02+r*.55+g.uniform(-.04, .07), h-1.25-.06+r*.7+g.uniform(-.05, .10), 1.25
        y, z = rx*np.cos(t), zc+rz*np.sin(t)
        y, z = np.sign(y)*rx*(abs(y)/rx)**.88, np.where(z < zc, zc+(z-zc)*1.12, z)
        p1, p2, tw = g.uniform(0, 6.28), g.uniform(0, 6.28), g.uniform(-.45, .45)
        y = y+.07*np.sin(k*4+p1)*np.sign(y)*abs(np.cos(t))
        x = x0+tw*k+.11*np.sin(k*5+p2)+.05*np.sin(k*11+p1)
        P = c+d*x[:, None]+s_*y[:, None]+up*z[:, None]
        if line is not None:
            P = np.asarray(line, float)
            y = (P-c) @ s_
        R = r*(1+.16*np.sin(k*6+p2)+.10*np.sin(k*13+p1))*(1+.55*np.clip(abs(k)-.72, 0, 1)/.28)
        E = []
        for q in (0, -1):          # its feet: out over the floor, along the way or into the room, and under
            o = s_*np.sign(y[q])
            f = unit(d*g.choice([-1, 1])*g.uniform(.5, 1.)+o*g.uniform(-.35, .25))
            l = foot*g.uniform(.5, 1.25)
            b = P[q]*(1, 1, 0)+up*c[2]
            E.append([b+f*l*.28+o*.04+up*r*.75, b+f*l*.66+up*r*.30, b+f*l-up*r*1.2])
        P = np.vstack([E[0][::-1], P, E[1]])
        R = np.r_[r*.45, r*1.0, r*1.35, R, r*1.35, r*1.0, r*.45]
        tube(M, spline(P, 34), np.interp(np.linspace(0, 1, 34), np.linspace(0, 1, len(R)), R), 9 if r > .15 else 8, STRAND, state*g.uniform(.66, 1.06), tip=True)
        if i % 2:          # a thin one that has wound itself about it
            j = np.arange(4, 30)
            q_ = spline(P, 34)[j]
            th = np.linspace(0, g.uniform(4, 9), len(j))+p1
            v = unit(q_-(c+d*x0+up*zc))
            tube(M, q_+(v*np.cos(th)[:, None]+d*np.sin(th)[:, None])*r*1.06, [.02, .035, .03, .012], 5, STRAND, state*g.uniform(.8, 1.15), tip=True)


class Throat:
    """Where a way opens into a hall: no row of pipes but one mass, grown in ring upon ring round the opening as bark closes round a wound. Ridges as thick as a thigh run up one wall, over and
    down the other, part, close again and lap one another; between them it is a hand deep and dark. at: the floor point it starts from; a: the way one walks; long: how far; floor(x): its floor.
    skin(x, f) and inward(x, f) like a Way's, for what is hung on it."""

    def __init__(s, at, a, long=4., seed=1, state=LIVE, n=15, floor=None, w=END[0], h=END[1], flare=1.3, fine=.045):
        g = s.g = rk.rng(seed*11+5)
        s.at0, s.L, s.state, s.w, s.h, s.flare, s.fine = np.asarray(at, float), long, np.asarray(state), w, h, flare, fine
        s.d, s.s_ = np.array([math.cos(a), math.sin(a), 0]), np.array([math.sin(a), -math.cos(a), 0])
        s.floor = floor or (lambda x: 0*x)
        x = (np.arange(n)+g.uniform(.15, .85, n))/n*(long+.3)-.1
        gap = (long+.3)/n
        s.R = [(x_, gap*g.uniform(.46, .70)*(1.35 if i % 4 == 0 else 1), g.uniform(.15, .27)*(1.5 if i % 4 == 0 else 1)*(1 if x_ < long-1.6 else .75), g.uniform(-.14, .14), g.uniform(.03, .08), *g.uniform(0, 6.28, 3)) for i, x_ in enumerate(x)]
        s.ph = g.uniform(0, 6.28, 6)

    def rise(s, x, f):
        """(how far it stands in, how deep in a cleft 0..1)"""
        t = (f-math.pi/2)
        H, base = np.zeros(np.broadcast(x, f).shape), np.zeros(np.broadcast(x, f).shape)
        for c, w, h, lean, wan, p0, p1, p2 in s.R:
            m = c+lean*t/1.57+wan*np.sin(f*2.3+p0)+.05*np.sin(f*5.7+p1)
            ww = w*(1+.22*np.sin(f*3.1+p2))
            q = np.clip(1-((x-m)/(ww*np.where(x < m, .62, 1.38)))**2, 0, 1)          # steep towards whoever comes
            r = q**.75*h*(1+.18*np.sin(f*4.3+p1)+.10*np.sin(f*9+p0))
            base = np.maximum(base, q**.8*(.72+.9*h))
            H = np.maximum(H, r)
        u = x*34+1.9*np.sin(f*2.1+s.ph[0])+.9*np.sin(f*6.3+x*3+s.ph[1])          # the cords each ridge is made of
        H = H+.028*(abs(np.sin(u))**.6-.5)+.014*np.sin(x*57+3*np.sin(f*4+s.ph[2])+f*2)
        knot = np.exp(-(((x*.9+s.ph[3]) % 1.-.5)/.13)**2-(((f*1.9+s.ph[4]+np.floor(x*.9+s.ph[3])*1.7) % 2.1-1.05)/.16)**2)
        return H+.085*knot, base

    def _wall(s, x, f, off):
        foot = np.clip(1-np.sin(np.clip(f, 0, math.pi))/.42, 0, 1)**2
        off = off*(1+.9*foot)+.10*foot
        out = np.clip((x-(s.L-.55))/.55, 0, 1)**2*s.flare+np.clip(1-x/.35, 0, 1)*.30
        fun = np.clip(1-x/(s.L-1.), 0, 1)**.9
        w, h = s.w-.06+1.05*fun+out-off, s.h-.04+.95*fun+out-off          # it narrows towards the hall, so that each ring turns its face to whoever comes
        c, z = np.cos(f), np.sin(f)
        X, Z = np.sign(c)*abs(c)**.72*w, np.sign(z)*abs(z)**.82*h
        return s.at0+s.d*x[..., None]+s.s_*X[..., None]+np.array([0, 0, 1.])*(Z+s.floor(x))[..., None]

    def skin(s, x, f, o=0.):
        x, f = np.broadcast_arrays(np.asarray(x, float), np.asarray(f, float))
        return s._wall(x, f, s.rise(x, f)[0]+o)

    def inward(s, x, f):
        x = np.asarray(x, float)
        return unit(s.at0+s.d*x[..., None]+np.array([0, 0, 1.25])+np.array([0, 0, 1.])*s.floor(x)[..., None]-s.skin(x, f))

    def build(s, M, moss=.5, feet=True):
        X = np.linspace(0, s.L, round(s.L/s.fine)+1)
        F = np.linspace(-.05, math.pi+.05, 95)
        x, f = np.meshgrid(X, F, indexing="ij")
        H, b = s.rise(x, f)
        P = s._wall(x, f, H)
        N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))+1e-12)
        I = s.inward(x, f)
        N = np.where((N*I).sum(-1, keepdims=True) < 0, -N, N)
        c1 = H-s.rise(np.clip(x+.03, 0, s.L), f)[0], H-s.rise(np.clip(x-.03, 0, s.L), f)[0]
        k = np.clip(.06+1.02*b+3.*np.clip(c1[0]+c1[1], -.1, .1), .05, 1.15)*np.interp(x, [0, .5], [.7, 1.])
        col = k[..., None]*s.state
        q = .5+.5*np.sin(x*2.3+f*3+s.ph[5])*np.sin(f*5-x*1.7+s.ph[1])+.25*np.sin(x*9+f*13)          # moss keeps to the clefts and the feet
        q = np.clip((q-.62)*3+1.2*np.clip(.5-np.sin(np.clip(f, 0, math.pi)), 0, 1), 0, 1)*moss*np.clip(1.4-1.0*b, .3, 1)
        col = col*(1-q[..., None])+np.clip(k*1.05, .25, 1)[..., None]*np.array([.52, .66, .22])*q[..., None]
        q_ = (x+1.1*b*.30+.5*(H-b*.25))/1.35          # measured up the face of each ring as well as along the way, or the steep faces are smeared
        sheet(M, rk.BARK, P, np.stack([f*2.6/1.5+.04*np.sin(x*2), q_], -1), N, col)
        for c, w, h, lean, wan, p0, p1, p2 in s.R if feet else ():          # every ridge goes to ground as a root: out over the floor, forked, and under
            for side in (0, 1):
                if s.g.random() < .4:
                    continue
                f0 = .05 if side == 0 else math.pi-.05
                x0 = float(np.clip(c+lean*(f0-1.57)/1.57+wan*math.sin(f0*2.3+p0), .1, s.L-.3))
                v_ = s.g.uniform(.12, .42)
                a_ = s.skin(x0, f0+(v_ if side == 0 else -v_))
                fl = np.array([0, 0, float(s.floor(np.array(x0)))+s.at0[2]])
                o = -s.s_*(1 if side == 0 else -1)
                r, l = .5*w+.03, s.g.uniform(.5, 1.15)
                e = unit(o*s.g.uniform(.25, .75)+s.d*s.g.choice([-1, 1, 1])*s.g.uniform(.5, 1.))
                n_ = np.array([-e[1], e[0], 0])*s.g.uniform(-.25, .25)
                g0 = a_*(1, 1, 0)+fl
                i_ = s.inward(np.array(x0), np.array(f0+(v_ if side == 0 else -v_)))
                L = [a_-i_*(r*2.3)+(0, 0, .22), a_*(1, 1, .55)+fl*.45-o*r*.9, g0+o*.05+(0, 0, r*.8), g0+e*l*.35+n_+(0, 0, r*.45), g0+e*l*.7+n_*.3+(0, 0, r*.22), g0+e*l-(0, 0, r*.9)]
                Y = spline(np.array(L), 17)
                tube(M, Y, [r*1.25, r*1.15, r*.85, r*.55, r*.25], 9, rk.BARK, s.state*s.g.uniform(.66, 1.), tip=True)
                for j in (8, 11):
                    v = unit((Y[j+1]-Y[j-1])*(1, 1, 0)+np.array([-e[1], e[0], 0])*s.g.choice([-1, 1])*s.g.uniform(.5, 1.))
                    m = l*s.g.uniform(.3, .6)
                    tube(M, spline(np.array([Y[j], Y[j]*(1, 1, 0)+fl+v*m*.5+(0, 0, r*.2), Y[j]*(1, 1, 0)+fl+v*m-(0, 0, r*.5)]), 9), [r*.5, r*.32, r*.10], 7, rk.BARK, s.state*s.g.uniform(.66, 1.), tip=True)
        return s


def near_wall(M, skin, inward, spans, seed=1, state=LIVE, n=14, moss=60, sap_=3):
    """What the eye meets on a wall it stands beside: fine roots that grip it, moss in the hollows, and sap that has run down a split and set.
    skin, inward: of a Way (along, round); spans: ((from, to along), (from, to round)) in those measures."""
    import hang
    import sap
    g = rk.rng(seed)
    for (q0, q1), (f0, f1) in spans:
        side = 1 if (f0+f1)/2 < math.pi/2 else -1
        F = lambda a, h: (skin(np.clip(a, q0-.3, q1+.3), np.clip(h if side > 0 else math.pi-h, .02, math.pi-.02)), inward(np.clip(a, q0-.3, q1+.3), np.clip(h if side > 0 else math.pi-h, .02, math.pi-.02)))
        lo, hi = (f0, f1) if side > 0 else (math.pi-f1, math.pi-f0)
        for i in range(n):
            r = g.uniform(.008, .034)
            rk.gripping.grip(M, F, (g.uniform(q0, q1), g.uniform(lo+.5*(hi-lo), hi)), rk.ROOT_, r, g.uniform(.7, 1.9), (g.normal(0, .5), -1), (0, -.7), seed*50+i, 3, 1 if r < .02 else 2, .34, .2, col=state*g.uniform(.72, 1.15), moss=.3)
        for c_ in range(moss//16):          # in cushions, where the wet stands, never one leaf here and one there
            a0, h0, w0 = g.uniform(q0, q1), lo+(hi-lo)*g.random()**2.2*.8, g.uniform(.06, .16)
            for i in range(16):
                p, o = F(a0+g.normal(0, w0), max(.03, h0+g.normal(0, w0*.5)))
                hang.tuft(M, p+o*.004, g.uniform(.025, .05), 6, g, np.array((.34, .42, .15))*g.uniform(.7, 1.15), up=o, spread=1.8, w=.018)
        for i in range(sap_):
            a, h = q0+(q1-q0)*(i+g.uniform(.3, .7))/max(1, sap_), lo+(hi-lo)*g.uniform(.5, .9)
            L = [F(a+.05*math.sin(j*1.3+i), h*(1-.11*j)) for j in range(8)]
            for k, w in ((0, .030), (.035, .016), (-.04, .012)):
                m = 8 if k == 0 else 5
                P = np.array([p+o*.055 for p, o in L[:m]])+k*np.array([math.cos(a), math.sin(a), 0])
                tube(M, spline(P, 14), [w*.7, w*1.5, w, w*.8, w*1.2, w*1.9], 7, rk.AMBER, 1., tip=True, flat=.8)


def column(M, foot, head, skin=None, n=9, r=.34, turns=.8, seed=1, state=LIVE, thick=.19, out=(1.0, 2.3), moss=.0, floor=None):
    """Roots that came down from the vault and wound round each other on their way to the floor. Above they part over the vault (skin(angle, v), a chamber's own), below they part
    over the floor and dive: one root from end to end, so there is no joint at either. foot, head: where its middle stands and where it meets the vault; r: how thick the bundle is at its waist."""
    g = rk.rng(seed*13+1)
    foot, head = np.asarray(foot, float), np.asarray(head, float)
    up, T = np.array([0, 0, 1.]), head[2]-foot[2]
    bow = np.array([g.uniform(-.25, .25), g.uniform(-.25, .25), 0])
    way = g.choice([-1, 1])
    for i in range(n):
        a = 2*math.pi*(i+g.uniform(-.2, .2))/n
        rr = thick*g.uniform(.70, 1.30)
        u = np.linspace(0, 1, 15)
        R = r*(1+1.15*np.exp(-u/.085)+2.2*np.exp(-(1-u)/.15))-rr*.25          # a waist, and a flare at both ends
        th = a+way*turns*2*math.pi*(u+.04*np.sin(u*7+i))
        C = foot+(head-foot)*u[:, None]+bow*np.sin(u*math.pi)[:, None]
        P = C+np.stack([R*np.cos(th), R*np.sin(th), 0*u], 1)
        P[:, 2] = foot[2]+T*(.045+.90*u)
        l, b, sw = g.uniform(*out), th[0]-way*.25, g.uniform(-.7, .7)          # over the floor
        q = np.array([1., .72, .44, .20])
        rad = R[0]+l*q
        A = b-way*.35*q+sw*q*q
        F = np.stack([foot[0]+rad*np.cos(A), foot[1]+rad*np.sin(A), foot[2]+rr*np.array([-1.3, .22, .42, .85])+T*.045*np.array([0, 0, .05, .35])], 1)
        if floor is not None:
            F[1:, 2] += [floor(x, y) for x, y in F[1:, :2]]
        if skin is not None:          # over the vault
            b = math.atan2(P[-1][1], P[-1][0])
            v0 = max(.30, 1-.16*math.hypot(*(P[-1][:2])))
            b2 = math.atan2(*(P[-1]-C[-1])[[1, 0]])
            H = []
            for w in (.33, .66, 1.):
                e = P[-1]+np.array([math.cos(b2+way*.5*w), math.sin(b2+way*.5*w), 0])*w*g.uniform(1.6, 3.2)
                rho, be = math.hypot(e[0], e[1]), math.atan2(e[1], e[0])
                vs = np.linspace(0, 1, 41)
                S_ = skin(np.full(41, be), vs)
                j = int(np.argmin(abs(np.hypot(S_[:, 0], S_[:, 1])-rho)))
                H.append(S_[j]+(0, 0, rr*(-.2 if w < .5 else .2 if w < .9 else 1.2)))
            H = np.array(H)
        else:
            H = np.array([P[-1]+(0, 0, .5)])
        Q = np.vstack([F, P, H])
        W = np.r_[rr*.22, rr*.62, rr*.95, rr*1.2, rr*(1.15+.10*np.sin(u*9+i)), rr*np.linspace(1.1, .5, len(H))]
        m = 44
        Y = spline(Q, m)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        tube(M, Y, np.interp(np.linspace(0, 1, m), s/s[-1], W), 9, STRAND, state*g.uniform(.72, 1.10), tip=True)
        for k in (0, 1):          # each forks on the floor
            j = 3+2*k+int(g.integers(0, 2))
            p, e = Y[j], unit((Y[j-2]-Y[j+1])*(1, 1, 0))
            e = unit(e+np.array([-e[1], e[0], 0])*g.choice([-1, 1])*g.uniform(.5, 1.1))
            l2 = l*g.uniform(.3, .6)
            z_ = [p[2], foot[2]+rr*.16, foot[2]+rr*.10, foot[2]-rr*.6]
            tube(M, spline(np.stack([p+e*l2*w for w in (0, .35, .7, 1.)])*(1, 1, 0)+np.array([[0, 0, z] for z in z_]), 8), [rr*.55, rr*.45, rr*.3, rr*.08], 7, STRAND, state*g.uniform(.72, 1.), tip=True)
    for i in range(round(n*1.3)):          # thin ones wound about the whole of it
        u = np.linspace(g.uniform(0, .25), g.uniform(.6, .95), 18)
        R = r*(1+1.15*np.exp(-u/.085)+2.2*np.exp(-(1-u)/.15))+thick*.62
        th = g.uniform(0, 6.28)+way*(turns+g.uniform(-.55, .25))*2*math.pi*u+.12*np.sin(u*17+i)
        P = foot+(head-foot)*u[:, None]+bow*np.sin(u*math.pi)[:, None]+np.stack([R*np.cos(th), R*np.sin(th), 0*u], 1)
        P[:, 2] = foot[2]+T*(.045+.90*u)
        tube(M, P, [.014, .045, .060, .045, .012], 7, STRAND, state*g.uniform(.75, 1.15), tip=True)
    core = np.linspace(0, 1, 9)
    tube(M, foot+(head-foot)*core[:, None]+bow*np.sin(core*math.pi)[:, None], [r*1.5, r*.95, r*.85, r*.95, r*1.6], 8, STRAND, state*.35, tip=False)
    M.hull(np.array([foot+bow*.6*(z > 1)+(r*1.5*math.cos(t), r*1.5*math.sin(t), z) for t in np.arange(8)*math.pi/4 for z in (-.1, min(3.2, T))]))


class Way:
    def __init__(s, line, half=None, seed=1, state=LIVE, step=.62, loose=(1., 1.)):
        s.M, s.g, s.state = mesh.Mesh(), rk.rng(seed), np.asarray(state)
        s.P = spline(line, 300)
        s.len = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P[:, :2], axis=0).T))]
        s.L = float(s.len[-1])
        s.ph = s.g.uniform(0, 6.28, 6)
        s.half = half or (lambda q: (0*q+END[0], 0*q+END[1]))
        s.n = max(3, round(s.L/step)+1)
        s.loose = loose
        a0 = math.atan2(*(s.P[3]-s.P[0])[[1, 0]])
        a1 = math.atan2(*(s.P[-1]-s.P[-4])[[1, 0]])
        s.ends = [(s.P[0], a0+math.pi), (s.P[-1], a1)]
        s.a0, s.a1 = a0, a1

    def at(s, q):
        q = np.asarray(q, float)
        return np.stack([np.interp(q, s.len, s.P[:, i]) for i in range(3)], -1)

    def way(s, q):
        q = np.asarray(q, float)
        d = unit((s.at(np.clip(q+.25, 0, s.L))-s.at(np.clip(q-.25, 0, s.L)))*(1, 1, 0))
        for e, a in ((0., s.a0), (s.L, s.a1)):
            k = np.clip(1-abs(q-e)/.5, 0, 1)[..., None]
            d = unit(d*(1-k)+np.array([math.cos(a), math.sin(a), 0])*k)
        return d

    def skin(s, q, f, out=0.):
        q, f = np.broadcast_arrays(np.asarray(q, float), np.asarray(f, float))
        w, h = s.half(q)
        e = np.clip(np.minimum(q/.9+(1-s.loose[0])*9, (s.L-q)/.9+(1-s.loose[1])*9), 0, 1)
        p = s.ph
        b = (.13*np.sin(f*3+q*1.0+p[0])+.10*np.sin(f*5-q*1.7+p[1])+.07*np.sin(q*2.6+f*2+p[2])+.13*(abs(np.sin(f*4.5+.45*np.sin(q*.9+p[3])+p[4]))**.6-.6))*e          # the last: roots as thick as a thigh that run on with the way, side by side
        k = np.clip(np.sin(f), 0, 1)
        c, z = np.cos(f), np.sin(f)
        X = np.sign(c)*abs(c)**.70*(w-(out+b*(.35+.65*k)))
        Z = np.sign(z)*abs(z)**.82*(h-(out+b)*k)
        d = s.way(q)
        return s.at(q)+np.stack([d[..., 1]*X, -d[..., 0]*X, Z], -1)

    def inward(s, q, f):
        c = s.at(q)+(0, 0, 1.25)
        return unit(c-s.skin(q, f))

    def shell(s, floor=MUD, holes=()):
        M = s.M
        Q = np.linspace(0, s.L, s.n)
        Qf = np.linspace(0, s.L, max(4, round(s.L/.34)+1))
        q, f = np.meshgrid(Qf, F1, indexing="ij")
        end = np.clip(np.minimum(q, s.L-q)/.5, 0, 1)*np.clip(np.sin(np.clip(f, 0, math.pi))*3, 0, 1)

        def deep(q, f):          # the small relief: cords as thick as a wrist that wander along the wall, knots where they part, hollows between
            p = s.ph
            a = f*11+1.3*np.sin(q*.9+p[0])+.8*np.sin(q*2.3+f*2+p[1])
            return .060*(abs(np.sin(a))**.7-.55)+.035*np.sin(f*23+q*1.3+2*np.sin(q*1.7+p[2]))+.050*np.exp(-(((q*.55+p[3]) % 1-.5)/.10)**2-((np.sin(f*3+p[4])-.3)/.25)**2)
        face = lambda q, f: s.skin(q, f)+s.inward(q, f)*(deep(q, f)*end)[..., None]
        P, e = face(q, f), .03
        N = unit(np.cross(face(np.clip(q+e, 0, s.L), f)-face(np.clip(q-e, 0, s.L), f), face(q, f+e)-face(q, f-e))+1e-12)
        N = np.where((N*s.inward(q, f)).sum(-1, keepdims=True) < 0, -N, N)
        UV = np.stack([q*1.25, (f-math.pi/2)*2.2*1.2+.3*np.sin(q*.7)], -1)/2.4
        rel = deep(q, f)
        w, h = s.half(q)
        dep = np.linalg.norm(P-s.at(q)-(0, 0, 1.2), axis=-1)
        k = np.clip(.62+.22*np.sin(f*3+q+s.ph[0])*-1+.10*np.sin(q*2.1)+.34*(abs(np.sin(f*4.5+.45*np.sin(q*.9+s.ph[3])+s.ph[4]))**.6-.6)*-1+5.5*rel, .22, 1.12)
        col = np.repeat(k[..., None], 3, -1)*s.state
        low = np.clip(1-np.sin(np.clip(f, 0, math.pi))*2.4, 0, 1)[..., None]*(.7 if s.state[2] < 1 else .15)
        col = col*(1-low)+col*np.array([.62, .92, .42])*low
        sheet(M, STRAND, P, UV, N, col)
        x = np.array([-1, -.8, -.45, 0, .45, .8, 1])
        d = s.way(Q)
        W = s.half(Q)[0]
        X = x[None]*W[:, None]*1.0
        G = s.at(Q)[:, None]+np.stack([d[:, 1:2]*X, -d[:, :1]*X, 0*X], -1)
        e = np.clip(np.minimum(Q, s.L-Q)/.6, 0, 1)[:, None]
        G[..., 2] += (.018*np.sin(G[..., 0]*2.7)*np.sin(G[..., 1]*2.2)+.10*np.clip((abs(x)-.7)/.3, 0, 1)**2)*e
        sheet(M, floor, G, G[..., :2]/2.4, np.broadcast_to((0, 0, 1.), G.shape), np.repeat((np.interp(abs(x), [.4, 1], [1., .5])[None]*np.ones((len(Q), 1)))[..., None], 3, -1)*(np.array([1, .96, .9]) if s.state[2] < 1 else np.array([.95, .98, 1.])))
        return s

    def roots(s, n=None, thick=(.06, .19), sides=8, across=.6, braid=True, upto=None):
        """Roots over the wall: some run with it, some come up one side, cross overhead and go down the other."""
        n = n or round(s.L*2.2)
        for i in range(n):
            r = s.g.uniform(*thick)
            t = np.linspace(0, 1, 17)
            if braid and s.g.random() < across:          # one that goes up, over and down, its feet run out along the floor
                a = min(s.g.uniform(.12, .88)*s.L, (upto or s.L)-.8)
                f = np.linspace(.0, math.pi, 23)
                q = np.clip(a+s.g.uniform(-.7, .7)*np.linspace(-1, 1, 23)+.14*np.sin(f*3+i)+.06*np.sin(f*7+i*2), .1, s.L-.1)
                P = s.skin(q, f)
                for _ in range(4):          # stiff: it does not follow every fold of the wall
                    P[1:-1] = (P[:-2]+2*P[1:-1]+P[2:])/4
                P = P+s.inward(q, f)*r*(.55+.25*np.sin(f*5+i))[:, None]
                d_ = s.way(np.array(a))
                braided(s.M, s.at(a), math.atan2(d_[1], d_[0]), 1, int(s.g.integers(1 << 20)), s.state, (-.25, .25), (r*.95, r*1.05), foot=.8, line=P)
                continue
            if s.g.random() < across:
                a = s.g.uniform(.1, .9)*s.L
                q = np.clip(a+s.g.uniform(-1.3, 1.3)*(t-.5)+.2*np.sin(t*6+i), .06, (upto or s.L)-.06)
                f = np.linspace(-.03, math.pi+.03, 17)
                if s.g.random() < .5:
                    f = f[::-1]
                k = s.g.uniform(.55, 1.)
                q, f = q[:max(8, int(17*k))], f[:max(8, int(17*k))]
            else:
                a = s.g.uniform(.0, .55)*s.L
                q = np.clip(a+t*s.g.uniform(.4, .6)*s.L, .06, (upto or s.L)-.06)
                f = np.clip(s.g.uniform(.15, 3.)+.30*np.sin(t*s.g.uniform(3, 6)+i), .06, math.pi-.06)
            P = s.skin(q, f)+s.inward(q, f)*r*.25
            P[0] -= s.inward(q[0], f[0])*r*1.8
            P[1] -= s.inward(q[1], f[1])*r*.7
            P[-1] -= s.inward(q[-1], f[-1])*r*1.2
            P[-2] -= s.inward(q[-2], f[-2])*r*.7
            tube(s.M, P, [r*.6, r*1.05, r*1.1, r, r*.85, r*.25], sides, STRAND, s.state*s.g.uniform(.66, 1.12), tip=False)
        return s

    def crawl(s, n):
        """Roots half sunk in the floor along the foot of the wall, that wander in a step and out again."""
        for i in range(n):
            k, a, l, e = s.g.uniform(.025, .07), s.g.uniform(0, .7)*s.L, s.g.uniform(.9, 2.6), s.g.choice([-1, 1])
            t = np.linspace(0, 1, 11)
            q = np.clip(a+l*t, .05, s.L-.05)
            d, w = s.way(q), s.half(q)[0]
            x = e*(w*.97-s.g.uniform(.15, .75)*np.sin(t*math.pi)**.8-.04*np.sin(t*15+i))
            P = s.at(q)+np.stack([d[..., 1]*x, -d[..., 0]*x, k*(.5+.35*np.sin(t*13+i))], -1)
            tube(s.M, spline(P, 21), [k*1.2, k, k*.8, k*.5], 7, STRAND, s.state*s.g.uniform(.55, .95), tip=True)
        return s

    def hair(s, n=8, long=.9):
        for i in range(n):
            q, f = s.g.uniform(.1, .9)*s.L, math.pi/2+s.g.uniform(-.7, .7)
            p = s.skin(q, f)
            l = min(long*s.g.uniform(.4, 1.1), max(.2, p[2]-s.at(q)[2]-2.15))
            dangle(s.M, p, l, s.state, s.g)
        return s

    def solids(s, step=1.6):
        c = np.linspace(0, s.L, max(2, round(s.L/step)+1))
        for a, b in zip(c, c[1:]):
            for u, v in ((-.02, .7), (.7, 1.3), (1.84, 2.44), (2.44, math.pi+.02)):
                s.M.hull(np.concatenate([s.skin(q, np.array([u, v]), o) for q in (a, b) for o in (0, -.35)]))
            s.M.hull(np.concatenate([s.skin(q, np.array([1.1, 2.04]), o) for q in (a, b) for o in (0, -.35)]))
            d = [s.way(q) for q in (a, b)]
            s.M.hull(np.array([s.at(q)+np.array([e[1], -e[0], 0])*k*(float(s.half(np.array(q))[0])+.3)+(0, 0, z) for q, e in zip((a, b), d) for k in (-1, 1) for z in (0, -.4)]))
        return s


def road(line, seed=1, state=LIVE, half=None, n=None, hair=6, floor=MUD, upto=None, **k):
    w = Way(line, half, seed, state, **k).shell(floor)
    return w.roots(n, upto=upto).crawl(round(w.L*1.1)).hair(hair).solids()


def chamber(r=4., high=4.4, ways=(0., math.pi), seed=1, state=LIVE, out=None, floor=MUD, roots=26, z=0., hair=10, around=None, vault=.62, fold=.15, mouths=8, clear=(), bare=(), throat=()):
    """A round place. ways: angles, or (angle, metres its ring stands over the floor). mouths: how many roots braid each way in; clear: (x, y, r) where something stands, so no root crawls; bare: (from, to), angles whose wall carries no root."""
    M, g = mesh.Mesh(), rk.rng(seed)
    out = out or r+.8
    ph = g.uniform(0, 6.28, 6)
    W = [(w if isinstance(w, tuple) else (w, 0.)) for w in ways]
    state = np.asarray(state)
    ply = 2*round(math.pi*r/1.5)          # roots that stand side by side as the wall, each about 0.75 m through

    def skin(a, v, o=0.):
        """a: angle; v: 0 at the floor, 1 overhead."""
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
        p = v*math.pi/2
        b = (.11*np.sin(3*a+4*v+ph[0])+.09*np.sin(5*a-3*v+ph[1])+.06*np.sin(8*a+7*v+ph[2])-fold*(abs(np.sin(a*ply/2+.7*np.sin(v*4+ph[3])+ph[4]))**.6-.6))*min(1.6, r/3.2)*np.cos(p)**.3
        if fold:
            b = b+(.040*(abs(np.sin(a*r*4.2+1.3*np.sin(v*7+ph[0])))**.7-.55)+.03*np.sin(a*r*7.1+v*9+2*np.sin(v*5+ph[1])))*np.cos(p)**.5
        R = np.cos(p)**vault*(r-b-o)
        return np.stack([R*np.cos(a), R*np.sin(a), z+np.sin(p)**.92*(high-o)-.02], -1)
    inward = lambda a, v: unit(np.array([0, 0, z+min(high*.4, 1.8)])-skin(a, v))
    A = np.linspace(-math.pi, math.pi, (around or int(np.clip(2*math.pi*r/(.24 if r > 6 else .30), 48, 150)))+1)+.5*math.pi/180
    V = np.linspace(0, 1, 19 if r > 6 else 12)**.9
    cuts = []
    for a, dz in W:
        a = (a+math.pi) % (2*math.pi)-math.pi
        da = (END[0]+.12)/r
        v1 = np.interp(dz+END[1]+.2, z*0+np.sin(V*math.pi/2)**.92*high, V)
        v0 = np.interp(dz, np.sin(V*math.pi/2)**.92*high, V) if dz > .3 else 0.
        cuts.append((a, da, v0, v1))
    for a, da, v0, v1 in cuts:
        for v in (a-da, a+da):
            v = (v+math.pi) % (2*math.pi)-math.pi
            A = np.append(A[abs(A-v) > .022], v) if abs(abs(v)-math.pi) > .022 else A
        for v in (v0, v1):
            if v > 0:
                V = np.append(V[(abs(V-v) > .03) | (V == 0) | (V == 1)], v)
    A, V = np.unique(A), np.unique(V.round(6))
    if A[-1]-A[0] < 2*math.pi-1e-6:
        A = np.append(A, A[0]+2*math.pi)
    a, v = np.meshgrid(A, V)
    P, e = skin(a, v), .02
    N = unit(np.cross(skin(a+e, v)-skin(a-e, v), skin(a, np.clip(v+e, 0, 1))-skin(a, np.clip(v-e, 0, 1)))+1e-9)
    N = np.where((N*inward(a, v)).sum(-1, keepdims=True) < 0, -N, N)
    N[-1] = (0, 0, -1)
    k = np.clip(.66-.20*np.sin(3*a+4*v+ph[0])+(.75*(abs(np.sin(a*ply/2+.7*np.sin(v*4+ph[3])+ph[4]))**.6-.6) if fold else .12*np.sin(9*a)), .26, 1.08)*(1-.35*v)
    col = np.repeat(k[..., None], 3, -1)*state
    dead = np.zeros((len(V)-1, len(A)-1), bool)
    UV = np.stack([v*(high+r)*.62/2.4*1.3, a*r/2.4/1.0*(round(2*math.pi*r/2.4)*2.4/(2*math.pi*r))], -1)
    am, vm = (A[:-1]+A[1:])/2, (V[:-1]+V[1:])/2
    ends = []
    for (w, da, v0, v1), (w_, dz) in zip(cuts, W):
        j = np.flatnonzero(abs((am-w+math.pi) % (2*math.pi)-math.pi) < da)
        i = np.flatnonzero((vm > v0) & (vm < v1))
        if len(j) and j.max()-j.min() >= len(j):          # over the seam
            j = np.concatenate([j[j > len(am)//2], j[j <= len(am)//2]])
        dead[np.ix_(i, j)] = True
        jj = list(j)+[(j[-1]+1)]
        i0, i1 = i.min(), i.max()+1
        L = np.array([P[q, jj[0]] for q in range(i0, i1+1)]+[P[i1, q] for q in jj[1:]]+[P[q, jj[-1]] for q in range(i1-1, i0-1, -1)])
        R = ring((out*math.cos(w), out*math.sin(w), z+dz), w)
        if np.linalg.norm(L[0]-R[0]) > np.linalg.norm(L[0]-R[-1]):
            L = L[::-1]
        loft(M, STRAND, L, R, .52*state, n=53, look=("to", np.array([(out*.9)*math.cos(w), (out*.9)*math.sin(w), z+dz+1.4])))
        # the floor of the way: it starts well inside the chamber and a finger under its floor, so that no seam is ever open between them
        c, s_ = np.array([math.cos(w), math.sin(w), 0]), np.array([-math.sin(w), math.cos(w), 0])
        y = np.linspace(-1, 1, 7)*(END[0]+.28)
        x = np.array([r*math.cos(min(1.2, da))-.55, r*.93, r*1.04, (r+out)/2+.05, out+.02]) if dz < .3 else np.array([r*math.cos(min(1.2, da))+.02, r*1.02, (r*1.05+out)/2, out+.02])
        h = np.interp(x, [r*.97, r*1.06], [-.035, -.004]) if dz < .3 else x*0-.004
        Y = c*x[:, None, None]+s_*y[None, :, None]+np.array([0, 0, 1.])*(z+dz+h)[:, None, None]
        sheet(M, floor, Y, Y[..., :2]/2.4, np.broadcast_to((0, 0, 1.), Y.shape), np.interp(abs(y), [1.2, 2.], [.9, .6])[None, :, None]*np.ones((len(x), 1, 3)))
        M.hull(np.array([c*x+s_*y*END[0]+(0, 0, z+dz+h) for x in (r*.85, out) for y in (-1, 1) for h in (0, -.4)]))
        for y in (-1, 1):
            M.hull(np.array([c*x+s_*y*(END[0]+t)+(0, 0, z+dz+h) for x in (r*.96, out) for t in (.05, .5) for h in (0, 2.6)]))
        ends.append((np.array([out*math.cos(w), out*math.sin(w), z+dz]), w))
        if dz > .3:          # a way with a ledge: its jambs go on down to the floor
            for i in range(5):
                t_ = np.linspace(0, 1, 15)
                q_ = ring((0, 0, 0), w, END[0]*(1.10+.05*i), END[1]*(1.03+.035*i), -.02+t_*(math.pi+.04))
                y_ = q_ @ s_
                rr = min(.30, .11+.030*r)*g.uniform(.7, 1.15)
                xx = np.sqrt(np.clip((r*.985)**2-y_**2, .2, None))*np.interp(q_[:, 2]/high, [0, .4, .9], [1., .95, .74])-rr*(.1+.35*i if i < 4 else -.25)
                q_ = c*xx[:, None]+s_*(y_+.06*np.sin(t_*11+i*2+ph[0]))[:, None]+np.array([0, 0, 1.])*(q_[:, 2]+z+dz)[:, None]
                q_ = np.vstack([q_[0]*(1, 1, 0)+(0, 0, z-.25), q_, q_[-1]*(1, 1, 0)+(0, 0, z-.25)])
                tube(M, q_, [rr*1.35, rr, rr*.85, rr, rr*1.3], 8, STRAND, state*g.uniform(.62, 1.), tip=False)
        elif w not in throat:
            braided(M, c*(r*.93)+np.array([0, 0, z+dz]), w, mouths, seed+int(abs(w)*10), state, (-.55, out-r*.93+.25), (.085, .19) if mouths > 9 else (.10, .24))
        t_ = np.linspace(0, 1, 15)          # the widest lies against the wall itself, and shuts what is seen past the others from aside
        for k_ in (1.24, 1.42):
            rr = min(.34, .13+.032*r)*1.3
            q_ = ring((0, 0, 0), w, END[0]*k_, END[1]*(1.12+(k_-1.24)*.6), -.02+t_*(math.pi+.04))
            y_ = q_ @ s_
            xx = np.sqrt(np.clip((r*.985)**2-y_**2, .2, None))*np.interp(q_[:, 2]/high, [0, .4, .9], [1., .95, .74])+rr*.25
            q_ = c*xx[:, None]+s_*(y_+.06*np.sin(t_*11+ph[0]))[:, None]+np.array([0, 0, 1.])*(q_[:, 2]+z+dz)[:, None]
            q_[[0, -1], 2] = z-.25
            tube(M, q_, [rr*1.35, rr, rr*.85, rr, rr*1.3], 9, STRAND, state*g.uniform(.62, 1.), tip=False)
    ii = np.arange(len(V)*len(A)).reshape(len(V), len(A))
    q = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1)[~dead]
    t = q[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    T, NN = P.reshape(-1, 3)[t], N.reshape(-1, 3)[t]
    flip = (np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])*NN.sum(1)).sum(1) < 0
    t[flip] = t[flip][:, ::-1]
    M.tris(STRAND, P.reshape(-1, 3)[t], UV.reshape(-1, 2)[t], col.reshape(-1, 3)[t].clip(0, 1), N.reshape(-1, 3)[t])
    lip = np.array([0. if any(abs((x-w+math.pi) % (2*math.pi)-math.pi) < (END[0]+.5)/r for w, _ in W) else 1. for x in A])
    Q = np.linspace(0, 1, 6)          # the floor, up at its edge but where a way goes out
    G = np.stack([Q[:, None]*P[0, :, 0], Q[:, None]*P[0, :, 1], z+.05*np.clip((Q-.8)/.2, 0, 1)[:, None]*lip[None]], -1)
    G[..., 2] += .018*np.sin(G[..., 0]*2.7)*np.sin(G[..., 1]*2.2)
    sheet(M, floor, G, G[..., :2]/2.4, np.broadcast_to((0, 0, 1.), G.shape), np.repeat(np.interp(Q, [.6, 1], [1, .55])[:, None, None]*np.ones((1, len(A), 1)), 3, -1))
    near = lambda x: min((abs((x-w+math.pi) % (2*math.pi)-math.pi) for w, _ in W), default=9.)
    for i in range(roots):          # roots that rise from the floor and lean over
        b = g.uniform(-math.pi, math.pi)
        rr = g.uniform(.09, .20)*min(1.7, max(1, r/4))
        t_ = np.linspace(0, 1, 16)
        aa = b+g.uniform(-.55, .55)*t_+.06*np.sin(t_*8+i)
        vv = t_*g.uniform(.55, .96)
        if min(near(x) for x in aa[:10]) < (END[0]+.25)/r:
            vv = .52+t_*.40
        if any(a0 < x < a1 for a0, a1 in bare for x in aa):
            continue
        p = skin(aa, vv)+inward(aa, vv)*rr*.3
        p[0] = p[0]-(0, 0, .15) if vv[0] < .1 else skin(aa[0], vv[0], -rr*1.6)
        p[-1] = skin(aa[-1], vv[-1], -rr*1.5)
        tube(M, p, [rr*1.3, rr, rr*.8, rr*.4], 8, STRAND, state*g.uniform(.66, 1.1), tip=False)
    for i in range(int(r*3.2)):          # roots that leave the wall's foot and crawl out over the floor, half sunk in it
        b = g.uniform(-math.pi, math.pi)
        if near(b) < (END[0]+.1)/r:
            continue
        t_ = np.linspace(0, 1, 10)
        l, w_, k_ = r*g.uniform(.22, .55), g.uniform(-.5, .5), g.uniform(.025, .075)
        q_, aa = r*.99-l*t_, b+w_*t_+.05*np.sin(t_*11+i)
        P_ = np.stack([q_*np.cos(aa), q_*np.sin(aa), z+k_*(.45+.35*np.sin(t_*13+i))*(1-t_)+.018*np.sin(q_*np.cos(aa)*2.7)*np.sin(q_*np.sin(aa)*2.2)], 1)
        if any(math.hypot(*(P_[:, :2]-(x_, y_))[j_]) < rr_ for x_, y_, rr_ in clear for j_ in range(10)):          # never under what stands there
            continue
        P_[0, 2] += k_*1.5
        P_[-1, 2] -= k_
        tube(M, P_, [k_*1.5, k_, k_*.7, k_*.3], 6, STRAND, state*g.uniform(.55, .95), tip=True)
    for i in range(hair):
        b, vv = g.uniform(-3, 3), g.uniform(.6, .95)
        p = skin(b, vv)
        l = g.uniform(.3, .30*high)
        dangle(M, p, l, state, g)
    m = 16
    for i in range(m):
        b = np.array([i, i+1])*2*math.pi/m
        for v0, v1 in ((0, .34), (.34, .7), (.7, 1.)):
            if v0 < .7 and any(abs((b.mean()-w+math.pi) % (2*math.pi)-math.pi) < math.pi/m+END[0]/r-.02 and z+dz < skin(0, v1)[2] and z+dz+END[1] > skin(0, v0)[2]+.2 for w, dz in W):
                continue
            M.hull(np.concatenate([skin(b, u, o) for u in (v0, v1) for o in (0, -.4)]))
    k = np.linspace(0, 2*math.pi, 13)[:-1]
    M.hull(np.array([[r*1.03*math.cos(x), r*1.03*math.sin(x), z+h] for x in k for h in (0, -.4)]))
    w = Way([(0, 0, z), (1, 0, z)], seed=seed, state=state)
    w.M, w.ends, w.skin, w.inward, w.r, w.high, w.z = M, ends, skin, inward, r, high, z
    return w


def fallen(seed=1, state=DEAD, long=2.6):
    """The end of a dead road: its roof came in. A ring at the origin, the way in from -x."""
    w = Way([(0, 0, 0), (long, 0, 0)], seed=seed, state=state, loose=(1., 0.)).shell()
    M, g = w.M, w.g
    x = np.linspace(-1, 1, 11)
    q = np.linspace(0, 1, 8)
    H = np.interp(q, [0, .25, .6, 1], [0, .55, 1.7, 3.2])[:, None]*(1-.22*x**2)+.16*np.sin(x*7+q[:, None]*9)*np.sin(q[:, None]*3.1)
    X = np.stack([np.broadcast_to(q[:, None]*long, H.shape), np.broadcast_to(x[None]*END[0]*1.02, H.shape), H-.02], -1)
    N = unit(np.cross(np.gradient(X, axis=1), np.gradient(X, axis=0)))
    N = np.where(N[..., 2:] < 0, -N, N)
    sheet(M, MUD, X, X[..., :2]/2.4, N, .72)
    for i in range(13):
        c = np.array([g.uniform(.3, .85)*long, g.uniform(-1.3, 1.3), 0])
        c[2] = np.interp(c[0]/long, q, H[:, 5])*.8
        d = unit(np.array([g.uniform(-1, .2), g.uniform(-.8, .8), g.uniform(-.1, .9)]))
        l, r = g.uniform(.7, 1.9), g.uniform(.05, .17)
        tube(M, [c-d*l/2, c+(0, 0, .05), c+d*l/2], [r, r*1.1, r*.5], 6, STRAND if i % 3 else HEART, state*g.uniform(.6, 1.), tip=True)
    M.hull(np.array([[a, y, h] for a, h in ((.1, 0), (long*.6, 1.5), (long, 3.), (long, 0)) for y in (-1.8, 1.8)]))
    return w


def mouth(seed=1, state=LIVE, deep=4.4):
    """The end ring as it is met outside: roots braided into a round lip, and the way in behind it till it is dark. It opens towards -y at the origin."""
    w = Way([(0, 0, 0), (0, deep*.5, 0), (-.10*deep, deep*.8, 0), (-.28*deep, deep, 0)] if deep > 5 else [(0, 0, 0), (0, deep, 0)], seed=seed, state=state).shell()          # it turns, so that nobody sees its end
    w.roots(7 if deep < 5 else 13, (.10, .20))
    M = w.M
    braided(M, (0, .2, 0), math.pi/2, 15, seed, state, (-.95, 1.0), (.10, .25), foot=1.0)
    M.shade(lambda P, N: np.clip(1.15-P[:, 1]/deep*1.0, .10, 1))
    e_ = ring(w.at(w.L-.05), w.a1)
    for r in (e_, e_[::-1]):          # the dark where it turns: earth, which gives no gleam
        M.poly(MUD, r, None, .0)
    g = rk.rng(seed*3+1)
    for i in range(9):          # and roots across it, the last that any light finds
        x0, x1 = g.uniform(-1.5, 1.5), g.uniform(-1.5, 1.5)
        y = deep-g.uniform(.15, .8)
        r_ = g.uniform(.03, .10)
        q = np.linspace(0, 1, 9)
        tube(M, spline(np.stack([x0+(x1-x0)*q+.18*np.sin(q*6+i), y+.12*np.sin(q*5+2*i), 2.9-3.1*q*g.uniform(.6, 1.05)], 1), 15), [r_*1.3, r_, r_*.8, r_*.5], 8, STRAND, np.asarray(state)*.30, tip=True)
    return w
