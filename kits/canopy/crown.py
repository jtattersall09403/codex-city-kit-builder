"""Boughs and leaves for a trunk: flat and broad as a wind-worn cypress, hanging as a willow, or bare.

    ends = boughs(t, [(angle, height, length, rise), ...])       big limbs out of the trunk, forked; gives where each ends
    leaves(M, ends, "flat" | "hang", spread=2.2, seed=1)
    mossed(M, t, n, z0, z1)                                      moss laid flat on a trunk's bark, thick at its foot and on its shaded side
    vines(M, points, n)                                          trailers and moss let down from a deck's edge, a bridge or a bough
    moss(M, points)                                              grey locks under what they are given (the library's)
"""
import math

import numpy as np

import rootkit as rk
from rootkit import STRAND, spline, tube, unit


def boughs(t, rows, fork=2, thick=.26, seed=3, sides=8, droop=.0):
    M, g, ends = t.M, rk.rng(seed), []
    for a, z, L, rise in rows:
        r = thick*t.r*g.uniform(.85, 1.15)
        d = np.array([math.cos(a), math.sin(a), 0])
        s = np.array([-d[1], d[0], 0])
        p = t.point(a, z, -r*1.1)
        k = g.uniform(-1, 1)
        P = spline([p, p+d*(r*2.2)+(0, 0, r*.5), p+d*L*.38+s*k*L*.06+(0, 0, rise*.45), p+d*L*.7+s*k*L*.02+(0, 0, rise*.95-droop*.3), p+d*L-s*k*L*.10+(0, 0, rise-droop)], 13)
        q_ = np.linspace(0, 1, 13)          # a limb turns at each place where it once lost a branch
        P = spline(P+(s*(.035*L*np.sin(q_*9+k*7))[:, None]+np.array([0, 0, 1.])*(.030*L*np.sin(q_*11+k*5))[:, None])*np.sin(q_*math.pi)[:, None]**.5, 22 if sides > 5 else 13)
        tube(M, P, [r*1.35, r, r*.80, r*.70, r*.5, r*.28], sides, t.mat, t.tint*.9, tip=True)
        P = P[np.linspace(0, len(P)-1, 13).round().astype(int)]
        ends.append((P[-1], unit(P[-1]-P[-3])))
        for f in range(fork):
            i = int(g.integers(4, 10))
            e = unit(d*g.uniform(.4, .9)+s*(1 if f % 2 else -1)*g.uniform(.5, 1.)+(0, 0, g.uniform(-.05, .45)))
            l = L*g.uniform(.30, .52)
            rr = r*np.interp(i, [0, 12], [1., .32])*.8
            Q = spline([P[i], P[i]+e*l*.5+(0, 0, .06*l), P[i]+e*l+(0, 0, .12*l-droop*.6)], 7)
            tube(M, Q, [rr*.95, rr*.7, rr*.3], 6, t.mat, t.tint*.85, tip=True)
            ends.append((Q[-1], unit(Q[-1]-Q[-2])))
            ends.append((Q[3], unit(Q[4]-Q[3])))
        ends.append((P[8], unit(P[9]-P[8])))
    if t.top == "bough":          # its leader goes on up into the leaves and forks: no trunk ends in a point over its own crown
        c = t.axis(t.h)+(0, 0, .55*t.r)
        w = float(t.rad(0., t.h))
        for i in range(3):
            a = i*2.1+g.uniform(-.4, .4)
            e = np.array([math.cos(a), math.sin(a), 0])
            l = g.uniform(2.6, 3.8)
            P = spline([c-(0, 0, 1.2), c+e*w*.25+(0, 0, .4), c+e*l*.35+(0, 0, l*.50), c+e*l*.75+(0, 0, l*.85)], 8)
            tube(M, P, [w*.62, w*.46, w*.26, w*.12], sides, t.mat, t.tint*.88, tip=True)
            ends += [(P[-1], unit(P[-1]-P[-2])), (P[4], unit(P[5]-P[4]))]
    return ends


def leaves(M, ends, kind="flat", spread=2.2, n=16, seed=5, tint=(1., 1., 1.), long=3.):
    g = rk.rng(seed)
    tint = np.array(tint, float)
    for p, d in ends:
        S = spread*g.uniform(.75, 1.2)
        if kind == "flat":
            for i in range(n):
                a, q = i*2.4+g.uniform(-.3, .3), math.sqrt((i+.5)/n)
                r = S*q
                e = np.array([math.cos(a), math.sin(a), 0])
                c = np.asarray(p)+e*r*.55+(0, 0, g.uniform(-.12, .22)*S*(1.15-q))
                v = unit(e*(.55+.5*q)+(0, 0, .55-.75*q+g.uniform(-.1, .1)))*S*g.uniform(.62, .9)
                u = unit(np.cross(v, (0, 0, 1.))+(0, 0, g.uniform(-.25, .25)))*S*g.uniform(.6, .85)
                k = (.50+.55*q+.25*(v[2] > 0))*g.uniform(.85, 1.1)
                rk.card(M, c, u, v, ("bush", "fern", "ivy", "bush")[i % 4], np.minimum(tint*k, 1.15), out=unit(e*.6+(0, 0, 1.)), bend=.14)
        elif kind == "hang":
            for i in range(n):
                a, q = i*2.4, math.sqrt((i+.5)/n)
                e = np.array([math.cos(a), math.sin(a), 0])
                c = np.asarray(p)+e*S*q*.8+(0, 0, .25*S*(1-q))
                l = long*g.uniform(.6, 1.15)
                u = np.array([-e[1], e[0], 0])*S*g.uniform(.42, .62)
                rk.card(M, c-(0, 0, l), u, (0, 0, l), ("curtain", "trails", "curtain", "beard")[i % 4], np.minimum(tint*(.55+.5*q)*g.uniform(.85, 1.1), 1.1), out=unit(e+(0, 0, .5)), bend=.10)
            for i in range(5):
                e = np.array([math.cos(i*1.26), math.sin(i*1.26), 0])
                rk.card(M, np.asarray(p)-e*S*.1, np.array([-e[1], e[0], 0])*S*.9, e*S*.8+(0, 0, .25*S), "bush", tint*.85, out=unit(e*.4+(0, 0, 1.)))


def moss(M, ends, every=2, seed=8):
    """Grey locks and green trailers under where each bough ends."""
    from lite import cover
    g = rk.rng(seed)
    P = [np.asarray(p)+g.uniform(-.25, .25, 3)*(1, 1, 0)-(0, 0, .05) for p, _ in ends[::every]]
    cover.moss(M, P, rk.MOSS, seed, (.6, 2.0), (.4, .8))
    vines(M, P[::2], 1, 2.2, seed)


def beards(M, t, rows, n=5, seed=9, long=1.7):
    """Grey moss along the limbs themselves: long locks by the trunk, shorter towards the leaves. rows: what `boughs` was given."""
    from lite import cover
    g = rk.rng(seed)
    P = []
    for a, z, L, rise in rows:
        d = np.array([math.cos(a), math.sin(a), 0])
        for i in range(n):
            q = g.uniform(.12, .8)
            P.append(t.point(a, z, 0)*(0, 0, 1)+t.axis(z)*(1, 1, 0)+d*(t.rad(a, z)+L*q)+(g.uniform(-.2, .2), g.uniform(-.2, .2), rise*min(1, q*1.2)))
    cover.moss(M, P, rk.MOSS, seed, (.5, long), (.35, .7))


def climb(M, t, n=30, z0=.2, z1=7., seed=4, tint=(.8, .95, .65), kinds=("ivy", "trails", "ivy", "fern"), size=1.):
    """Creepers on a trunk's bark: each a stem that feels its way up and forks, leaf lapping leaf along it; ferns where one has its foot. n: how many leaves' breadths in all."""
    g = rk.rng(seed)
    a0, m = g.uniform(-3, 3), max(2, round(n/11))
    free = lambda a, z: not any(abs((a-c+math.pi) % (2*math.pi)-math.pi) < da+.35/t.r and zz-.4 < z < zt+.35 for c, da, zz, zt in t.cuts)

    def stem(a, z, top, w, left):
        L = []
        drift = g.uniform(-.10, .10)
        while z < top:
            if not free(a, z):
                break
            L.append((a, z))
            z += .16*size
            drift = .8*drift+g.normal(0, .05)
            a += drift*.5/max(t.r, .6)*1.6
        if len(L) < 4:
            return
        P = np.array([t.point(a_, z_, w*.5) for a_, z_ in L])
        tube(M, spline(P, max(6, len(P)//2)), [w*1.2, w, w*.6, w*.25], 5, STRAND, np.array([.70, .62, .50]), tip=True)
        for i, ((a_, z_), p) in enumerate(zip(L, P)):
            o = unit(np.array([math.cos(a_), math.sin(a_), 0]))
            s = np.array([-o[1], o[0], 0])
            q = i/len(L)
            for k in range(2 if i % 2 else 1):
                S = size*g.uniform(.34, .58)*(1-.45*q)
                e = unit((0, 0, 1.)+s*g.uniform(-1.1, 1.1)-(0, 0, 1.5*(g.random() < .35)))
                r = unit(np.cross(e, o))
                rk.card(M, p+o*g.uniform(.02, .07)-e*S*.45+r*g.uniform(-.16, .16)*size, r*S*.85, e*S+o*S*.10, kinds[0] if kinds[0] != "fern" else "ivy", np.array(tint)*g.uniform(.55, 1.1), out=unit(o+(0, 0, .35)), bend=.16)
        if left and len(L) > 9:
            for k in range(left):
                j = int(g.integers(2, len(L)*2//3))
                stem(L[j][0]+g.choice([-1, 1])*.10/t.r, L[j][1], L[j][1]+(top-L[j][1])*g.uniform(.4, .8), w*.6, 0)
    for i in range(m):
        a = a0+g.normal(0, 1.0)
        stem(a, z0-.5, z0+(z1-z0)*g.uniform(.45, 1.), g.uniform(.022, .045), 2)
        if "fern" in kinds:
            o = np.array([math.cos(a), math.sin(a), 0])
            s = np.array([-o[1], o[0], 0])
            p = t.point(a+g.uniform(-.2, .2), z0+g.uniform(.0, .8), .02)
            for q in (-1., -.5, 0, .5, 1.):
                S = size*g.uniform(.45, .8)
                rk.card(M, p-o*.06, s*S*.42, unit(o*.8+s*q+(0, 0, .5))*S, "fern", np.array(tint)*g.uniform(.6, 1.05), out=unit(o+(0, 0, .8)), both=True)


def mossed(M, t, n=60, z0=-.1, z1=6., seed=6, tint=(.66, .74, .36), side=None, size=1.):
    """Moss that lies on the bark itself, in drifts that thin out as they climb; the ridges of the foot are thickest with it."""
    g = rk.rng(seed)
    a0 = g.uniform(-3, 3) if side is None else side
    for i in range(round(n*.25)):          # the bark's own colour carries most of it (hang.mossy)
        z = z0+(z1-z0)*g.random()**1.9
        a = a0+g.normal(0, .95+1.6*math.exp(-max(z, 0)/1.2))
        if any(abs((a-c+math.pi) % (2*math.pi)-math.pi) < da+.25/t.r and zz-.3 < z < zt+.3 for c, da, zz, zt in t.cuts):
            continue
        S, e_ = size*g.uniform(.45, 1.05), .06
        p = t.point(a, z, .03)
        u, v = unit(t.point(a+e_, z)-t.point(a-e_, z)), unit(t.point(a, z+.2)-t.point(a, max(z-.2, -1.)))
        o = np.cross(u, v)
        o = o if o @ (math.cos(a), math.sin(a), 0) > 0 else -o
        h = g.uniform(0, 6.28)
        f, s = u*math.cos(h)+v*math.sin(h), v*math.cos(h)-u*math.sin(h)
        rk.card(M, p-f*S*.45, s*S*.85, f*S*.9, "mat", np.array(tint)*.72*g.uniform(.55, 1.1), bend=.06, out=o)


def vines(M, P, n=1, long=1.4, seed=7, tint=(.62, .74, .42), kinds=("trails", "curtain", "beard", "trails")):
    g = rk.rng(seed)
    P = [np.asarray(p, float) for p in P]
    for i, p in enumerate(P):
        for j in range(n):
            a = g.uniform(0, 6.28)
            d = np.array([math.cos(a), math.sin(a), 0])
            l, k = long*g.uniform(.35, 1.15), kinds[int(g.integers(len(kinds)))]
            q = p+d*g.uniform(0, .18)
            rk.card(M, q-(0, 0, l), np.array([-d[1], d[0], 0])*l*g.uniform(.28, .42), (0, 0, l), k, np.array(tint)*g.uniform(.6, 1.1), out=unit(d+(0, 0, .4)), bend=.16, both=True)
