"""The marsh the six scenes stand on: one ground, water at 0, each scene with its own hill, bowl or pit. ground(x, y) in metres; `patch` draws the part round a scene."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[1]/"kits"/"ayleid-white"
sys.path[:0] = [str(HERE), str(KIT), str(HERE.parents[1]/"kits"/"core")]
AT = dict(theatre=(0., 0.), sculptor=(220., 0.), bath=(440., 0.), library=(0., 220.), gemin=(220., 220.), arches=(440., 220.))
STEP = 128/70                                               # the game's own land grid


def ease(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def fen(x, y):
    """Hummocks and black water."""
    h = np.sin(x*.093+1.3*np.sin(y*.041))*np.sin(y*.087+1.1*np.sin(x*.053))+.5*np.sin(x*.21+y*.13)*np.sin(y*.19-x*.07)
    return -.25+.75*h


def theatre(x, y, h):
    r = np.hypot(x, y*1.05)
    a = np.arctan2(y, x)
    hill = 9.1+.5*np.sin(a*3)*ease(20, 40, r)
    top = 24+3*np.sin(a*2+1)
    h = h+(hill-h)*(1-ease(top, top+27+4*np.sin(a*5), r))
    q = np.hypot(x, y)
    bowl = np.where(y > 0, np.clip(4.45+(q-8.4)*.53, 4.45, 8.75), 4.45)
    inn = (y > 0) & (q < 17.) | (y <= 0) & (y > -10.4) & (np.abs(x) < 17.3)
    h = np.where(inn, np.minimum(bowl, h), h)
    # The coarse land grid used to poke through the outer walk (8.8 m).
    # Lower its full apron to just below the paving, within one step
    # of the raised kerb. Retain the planted slope beyond it.
    lip = 8.77+.35*ease(20.,23.,q)
    h = np.where((y>=0)&(q<23.), np.minimum(h,lip), h)
    way = (np.abs(x-7.5) < 3.4) & (y <= -8.) & (y > -13.6)     # the singers' way behind the stage
    return np.where(way, 4.45, h)


def sculptor(x, y, h):
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    walk = ease(4, 12, y)*(1-ease(4, 16, np.abs(x+1.2)))
    h = h+(4.62-h)*(1-ease(12+11*walk, 31+4*np.sin(a*3)+10*walk, r))
    s = np.hypot(x-24, y+17)                                 # the silted forecourt
    h = np.where(s < 14, np.maximum(h*.45, 1.6*(1-ease(6, 14, s))+.35), h)
    return np.where(r < 8.1, .12, h)


def bath(x, y, h):
    r = np.hypot(x, y)
    h = h+(.55-h)*(1-ease(15, 30, r))
    # A wooded bar behind the open water. Preserve the channel under the arches.
    bar = ease(23,32,y)*(1-ease(45,54,y))*(1-ease(27,36,np.abs(x-3)))
    h += bar*(.79+.23*np.cos(x*.22+y*.35)+.19*np.sin(x*.11-y*.5)-h)
    return np.where(r < 12.4, -1.7, np.where((x > 26) & (np.abs(y-6) < 6), np.minimum(h, -1.3), h))


def library(x, y, h):
    r = np.hypot(x, y)
    # Reed shallows abut the slide, with a dry toe under the trodden path.
    shore = 14.7+2.1*np.cos(x*.32+y*.24)+1.4*np.sin(y*.48)
    shelf = np.maximum(shore, 16.8-2*ease(1.,7.,np.abs(x)))
    bank = ease(25.,33.,y)*(1-ease(47.,57.,y))*(1-ease(26.,40.,np.abs(x)))
    wings = ease(25.,33.,np.abs(x))*(1.-ease(42.,54.,np.abs(x)))
    bank = np.maximum(bank,wings*ease(-15.,-6.,y)*(1.-ease(27.,38.,y)))
    h += bank*(.84+.18*np.sin(.3*x+.67*y)-h)
    behind = 1.-ease(15.5,20.,np.maximum(np.abs(x),np.maximum(-y-2.,y+6.)))
    return h+(.955-h)*np.maximum(behind,1-ease(shelf,shelf+6.,r))


def gemin(x, y, h):
    """A ridge descending from the west and a knee of dry land above the ford."""
    d = np.hypot((x+4.)*.78,y+4.)
    field = .45+.38*np.sin(x*.48+y*.12)*np.cos(y*.41)+.24*np.sin(y*.66)
    field += 6.7*(1-ease(1.,13.,d))+.91*(1-ease(3.,22.,d))
    field -= (1-ease(1.,4.,np.abs(y-14.)))*.36
    # Low banks along the drowned path and open water east of the stones.
    c = np.abs(x)-.46*np.sin(y*.62)
    ford = np.maximum(1-ease(2.46,4.8,c),ease(5,10,x)*(1-ease(1,6,np.abs(y-3))))
    field += (-.074-field)*ford*ease(-4.,-.1,y)*(1-ease(15,20,y))
    field += (.38-field)*ease(2.1,3.55,x)*(1-ease(11,14,x))*(1-ease(4.3,7.7,np.abs(y-9.5)))
    return h+(field-h)*(1-ease(29.,47.,np.hypot(x,y)))


def arches(x, y, h):
    """A level apron of earth above the creek, patchy woodland on the far shore."""
    edge = np.maximum(np.abs(y+5.)-15.,np.abs(x)-16.)
    hill = .67+.46*np.sin(.28*x+.36*y)*np.cos(.45*y)+.32*np.sin(x*.38)
    h = h+(hill-h)*(1-ease(26,45,np.hypot(x,y)))
    h += (.75-h)*(1-ease(.8,7.,edge))
    channel = np.abs(x+13.18+.82*np.sin(.42*y)*ease(7.,15.,np.abs(y)))
    channel -= 2.72*ease(10.74,17.7,-y)*(1-ease(21.,31.,-y))
    return h+(-1.08-h)*(1-ease(2.18,3.96,channel))


def ground(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    h = fen(x, y)
    for k, (a, b) in AT.items():
        near = (np.abs(x-a) < 80) & (np.abs(y-b) < 80)
        if near.any():
            h = np.where(near, globals()[k](x-a, y-b, h), h)
    return h


def sampler(scene, half=64.):
    """Height of the drawn terrain triangle for a local plant or footing."""
    ox, oy = AT[scene]
    n = round(half/STEP)
    coords = np.arange(-n, n+1)*STEP
    field = ground(ox+coords[:,None], oy+coords[None,:])

    def soil(x, y):
        u, v = x/STEP+n, y/STEP+n
        if not (0 <= u <= 2*n and 0 <= v <= 2*n):
            raise ValueError(f"{scene} sample outside the drawn land at {(x,y)}")
        i, j = min(int(u),2*n-1), min(int(v),2*n-1)
        u, v = u-i, v-j
        return float(field[i:i+2,j:j+2].T.ravel() @
                     [1-max(u,v), max(0.,u-v), max(0.,v-u), min(u,v)])
    return soil


def patch(k, half=64., step=STEP):
    """The land round a scene as a drawn piece in the scene's own metres."""
    from lite.mesh import Mesh
    a, b = AT[k]
    n = round(half/step)
    X, Y = np.meshgrid(np.arange(-n, n+1)*step, np.arange(-n, n+1)*step, indexing="ij")
    Z = ground(X+a, Y+b)
    P = np.stack([X, Y, Z], -1)
    c = np.interp(Z, [-1, .05, .5, 1.2], [.45, .55, .85, 1.])[..., None]*np.array((1., 1., 1.))
    c = np.where((Z < .35)[..., None], c*np.array((1.15, .95, .75)), c)
    m = Mesh()
    m.grid("land", P, P[..., :2]/3., c, True)
    return m


def water(k, half=64.):
    return dict(outline=[(-half, -half), (half, -half), (half, half), (-half, half)], at=[0, 0, 0.])


def far(x, y):
    return math.hypot(x, y)
