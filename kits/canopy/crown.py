"""Boughs and leaves for a trunk: flat and broad as a wind-worn cypress, hanging as a willow, or bare.

    ends = boughs(t, [(angle, height, length, rise), ...])       big limbs out of the trunk, forked; gives where each ends
    leaves(M, ends, "flat" | "hang", spread=2.2, seed=1)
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
        tube(M, P, [r*1.35, r, r*.72, r*.5, r*.28], sides, t.mat, t.tint*.9, tip=True)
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
    from lite import cover
    g = rk.rng(seed)
    P = [np.asarray(p)+g.uniform(-.25, .25, 3)*(1, 1, 0)-(0, 0, .05) for p, _ in ends[::every]]
    cover.moss(M, P, rk.MOSS)
