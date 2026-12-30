"""The ground that the show's scenes stand on: metres, water at 0. Each scene has its own country round its middle; between them it is low wet grassland."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]/"kits"/"lilmothiit-den"), str(HERE.parents[1]/"kits"/"core")]
import den_form as F  # noqa: E402

U = 70.
AT = dict(den=(0., 0.), kites=(210., 0.), shell=(420., 0.), lake=(0., 210.), mould=(210., 210.))
PADDIES = ((-15., -9., 5.2), (-18., 4.5, 5.4), (-2.5, -15.5, 4.6), (-8.5, 15., 5.), (22.5, -12., 5.), (25., 6., 5.2))
STEP = 1.
XS, YS = np.arange(-70, 491, STEP), np.arange(-70, 281, STEP)


def ease(x, a, b):
    t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def wander(x, y, seed, wave):
    return F.noise3(np.stack([np.asarray(x, float), np.asarray(y, float), 0*np.asarray(x, float)], -1), seed, wave, 3)


def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    z = 1.25+.35*wander(x, y, 3, 38.)+.10*wander(x, y, 4, 9.)
    def near(k, r0, r1):
        d = np.hypot(x-AT[k][0], y-AT[k][1])
        return 1-ease(d, r0, r1), x-AT[k][0], y-AT[k][1]
    k, u, v = near("den", 26, 48)                           # the den field: level, with a pool in it, and low banks behind
    q = 1.2+.10*wander(x, y, 5, 7.)+1.6*ease(v+.25*u, 17, 34)
    d = np.hypot((u-1.)/1.25, v+5.+.6*np.sin(u*.5))+.5*wander(x, y, 6, 6.)
    q = q-2.1*(1-ease(d, 3.6, 7.2))
    z = z*(1-k)+q*k
    k, u, v = near("kites", 30, 50)                         # the kite hill: a round rise, steeper to the south where the door is
    d = np.hypot(u, v)
    q = 1.2+5.4*np.clip(1-(d/22.)**2, 0, 1)**1.25+.16*wander(x, y, 7, 8.)*ease(d, 3, 12)
    way = np.exp(-(u/2.6)**4)*(1-ease(v, -14.8, -12.6))*ease(v, -26, -19)     # a hollow way cut to the door
    q = q*(1-way)+1.25*way
    lee = 1-ease(np.hypot(u-11.2, v-21.2), 3.4, 5.6)          # the scholar's level ground
    q = q*(1-lee)+1.22*lee
    z = z*(1-k)+q*k
    k, u, v = near("shell", 34, 54)                         # the beach: the sea to the south, the bank behind it
    q = 1.3-2.6*(1-ease(v, -26, -9))+.10*wander(x, y, 8, 8.)+.2*ease(v, 6, 20)
    z = z*(1-k)+q*k
    k, u, v = near("lake", 44, 60)                          # the lake, with the island's shore to the north
    q = -2.7+.35*wander(x, y, 9, 11.)+3.9*ease(v+2.2*np.sin(u*.13), 15.5, 23)
    z = z*(1-k)+q*k
    k, u, v = near("mould", 30, 50)                         # paddies round a sunk hollow, and the long bone hill beside it
    q = 2.1+.12*wander(x, y, 10, 9.)
    q = q-1.85*(1-ease(np.hypot(u, v), 3.0, 5.4))+.75*np.exp(-((np.hypot(u, v)-6.3)/1.2)**2)
    for a, b, r in PADDIES:                                 # flooded fields, a step lower, with their banks between
        e = np.hypot((u-a)/1.25, v-b)+.35*wander(x, y, 12, 4.)
        q = q-.62*(1-ease(e, r-.9, r+.1))+.16*np.exp(-((e-r-.5)/.45)**2)
    z = z*(1-k)+q*k
    return z


def world(x, y, z=0.):
    return [round(float(v)*U, 1) for v in (x, y, z)]


def patch(k, r=46., step=.8):
    """The ground round a scene for a picture: (X, Y, Z)."""
    x, y = np.arange(AT[k][0]-r, AT[k][0]+r+.1, step), np.arange(AT[k][1]-r, AT[k][1]+r+.1, step)
    X, Y = np.meshgrid(x, y)
    return X, Y, ground(X, Y)
