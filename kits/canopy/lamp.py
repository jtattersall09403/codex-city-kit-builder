"""The lane's lamp: scraped hide laced on four bent withies, a clay cup of oil in it. Its hook is at the origin; the wick is .62 under it.

Tried first: the library's `wares.lantern` (a metal cage or a gourd). These people work no metal, and the light of a whole village of these is what tells it from far off.
"""
import math

import numpy as np

import rootkit as rk
from lite import mesh
from rootkit import HIDE, LIVE, STRAND, sheet, tube, unit


def lamp(r=.20, h=.52, seed=1):
    M = mesh.Mesh()
    z = np.array([-.86, -.76, -.58, -.42, -.34])*h/.52
    q = np.array([.42, .92, 1., .72, .34])*r
    for k in range(4):
        a = np.linspace(k, k+1, 4)*math.pi/2
        X = np.stack([q[:, None]*np.cos(a), q[:, None]*np.sin(a), np.broadcast_to(z[:, None], (5, 4))], -1)
        N = unit(np.stack([np.broadcast_to(np.cos(a), (5, 4)), np.broadcast_to(np.sin(a), (5, 4)), np.broadcast_to(np.array([-.8, -.3, .1, .6, .8])[:, None], (5, 4))], -1))
        sheet(M, HIDE, X, np.stack([np.broadcast_to(np.linspace(.12, .45, 4)[None]+k*.5, (5, 4)), np.broadcast_to(np.linspace(0, .5, 5)[:, None]+k*.21, (5, 4))], -1), N, 1.)
        t = k*math.pi/2
        d = np.array([math.cos(t), math.sin(t), 0])
        tube(M, [d*r*.35+(0, 0, z[0]-.03), d*(q[1]+.012)+(0, 0, z[1]), d*(q[2]+.014)+(0, 0, z[2]), d*(q[3]+.012)+(0, 0, z[3]), d*.03+(0, 0, -.22)], [.013, .012, .010], 4, STRAND, LIVE*.7, tip=False)
    for i in (1, 3):
        a = np.linspace(0, 2*math.pi, 13)
        rk.wand(M, np.stack([(q[i]+.014)*np.cos(a), (q[i]+.014)*np.sin(a), 0*a+z[i]], 1), .010, row="rope", sides=3, col=.7)
    rk.wand(M, [(0, 0, -.24), (.004, 0, -.12), (0, 0, .0)], .014, row="rope", sides=4, col=.8)
    a = np.linspace(0, 2*math.pi, 9)
    for q0, q1, z0, z1, up in ((.0, r*.42, z[0], z[0], -1),):
        X = np.stack([np.stack([q0*np.cos(a), q0*np.sin(a), 0*a+z0], -1), np.stack([q1*np.cos(a), q1*np.sin(a), 0*a+z1], -1)])
        sheet(M, STRAND, X, X[..., :2], np.broadcast_to((0, 0, float(up)), X.shape), .5)
    return M
