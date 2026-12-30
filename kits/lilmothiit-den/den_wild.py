"""What some dens are dug through or grown over by: a shell bank and its pits' lips, a giant crocodile's bones and back-plates, giant bamboo, a shored door of ship's timber. Metres."""
import math

import numpy as np

import den_fit as K
import den_form as F
from den_stock import BONE, LEAF, R, SHELL, W, craft

B = craft.Stock(BONE, dict(all=(0., 1.)), 2., "bone")
BLACK, OLD = (.105, .125, .165), (1., .96, .86)
PLATES = dict(low=1.4, mid=2.3, high=3.2)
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
        craft.turned(m, c-o*step*.40, o, [(0, .19*k), (.05, .235*k), (.16, .19*k), (step*.5, .165*k), (step*.66, .19*k), (step*.76, .235*k), (step*.80, .20*k)], B, "all", 9, OLD)
        for q in (-1, 1):                                   # a wing to each side, and the spur below that a tall head meets
            F.limb(m, [c+s*q*.12, c+s*q*.34+[0, 0, .05], c+s*q*.52-[0, 0, .03]], [.10, .075, .03], B, "all", 6, np.array(OLD)*.95, tip=False)
            if ribs:
                A = F.arch(2*w-.10, h-.06, 15)
                half = A[7:] if q > 0 else A[:8][::-1]
                P = [p+s*-x+[0, 0, z] for x, z in half]
                P = [v+o*(.05*math.sin(j*.6)) for j, v in enumerate(P)]
                cut = 8 if g.random() > .16 else 5
                F.limb(m, P[:cut], np.array([.085, .09, .085, .08, .072, .065, .055, .035])[:cut], B, "all", 6, np.linspace(1., .72, 8)[:cut, None]*OLD)


def plate(m, at, a, size="mid", seed=0, sunk=.5, lean=0.):
    """A black back-plate, saw-toothed on its hinder edge, ridged down its middle, standing in split turf. at: its foot; a: the way the beast looked."""
    h = PLATES.get(size, size)
    g = np.random.default_rng(seed)
    at, o, s = np.asarray(at, float), K.out(a), K.side(a)
    t = np.linspace(0, 1, 9)
    front = -.42*h*np.sin(np.pi*(.18+.82*(1-t)))**.7*(1-t*.25)
    back = .40*h*np.sin(np.pi*(.20+.80*(1-t)))**.6
    back = back*(1-.17*(np.arange(9) % 2))
    front[-1], back[-1] = -.02*h, .05*h
    z = t*(h+sunk)-sunk
    th = .085*h*(1-t)**.6+.012
    up = np.array([0, 0, 1.])
    for k in (-1, 1):
        G = []
        for i in range(9):
            row = []
            for x in (0., .25, .5, .75, 1.):
                q = front[i]+(back[i]-front[i])*x
                bump = th[i]*(1-abs(2*x-1)**1.6)+.010*g.normal()*(0 < x < 1)
                row.append(at+o*q+up*z[i]+s*(k*bump+lean*z[i]))
            G.append(row)
        G = np.array(G)
        nn = np.cross(G[3, 3]-G[3, 1], G[5, 2]-G[3, 2]) @ s
        c = np.array(BLACK)*np.interp(t, [0, .35, 1.], [.7, 1., 1.75])[:, None, None]*np.array([1.5, 1., 1.25, 1., 1.5])[None, :, None]
        m.grid(BONE, G, np.stack([G @ o/2, G[..., 2]/2], -1), c, True, back=bool((nn > 0) != (k > 0)))
    m.solid(at+up*h*.45, (.62*h, .16*h, h*.9), a)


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
