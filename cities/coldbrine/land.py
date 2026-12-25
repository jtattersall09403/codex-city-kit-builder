"""The one ground of Coldbrine Mine and Marshgate Watch: heights, the road, the hedge's line, the seven pans, and every cut and fill.

Kit metres from the mine's own point: x east, y north, z over the water. World units are x*70+202752, y*70+149094.4, z*70.
Both places import this file and nothing else says where a thing stands on the ground.
"""
import json
import math
from pathlib import Path

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ANCHOR, U = (202752., 149094.4), 70.
G = json.loads((HERE/"draft"/"heights.json").read_text())
RAW = np.array(G["z"], float)
X0, Y0 = G["x0"], G["y0"]
XS, YS = X0+np.arange(RAW.shape[1])*1., Y0+np.arange(RAW.shape[0])*1.
ROAD = np.array([(64, 95), (51, 61), (30, 38), (15, 18), (0, 0), (29, -23), (59, -41), (58, -70), (58, -150)], float)
ROAD_WIDE = 4.


def world(x, y, z):
    return [round(ANCHOR[0]+U*x, 1), round(ANCHOR[1]+U*y, 1), round(U*z, 1)]


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def fillet(P, r, step=.5, closed=False):
    """A line of straight runs with its corners rounded, as evenly spaced points."""
    P = [np.asarray(p, float) for p in P]
    out = []
    n = len(P)
    for i, p in enumerate(P):
        if not closed and i in (0, n-1):
            out.append(p)
            continue
        a, b = P[i-1]-p, P[(i+1) % n]-p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        q = min(r[i] if np.ndim(r) else r, .48*la, .48*lb)
        s, e = p+a/la*q, p+b/lb*q
        for t in np.linspace(0, 1, 7):
            out.append((1-t)**2*s+2*t*(1-t)*p+t*t*e)
    if closed:
        out.append(out[0])
    L = LineString(out)
    k = max(2, round(L.length/step))
    return np.array([L.interpolate(i/k, True).coords[0] for i in range(k+1)])


ROADLINE = LineString(fillet(ROAD, 9., 1.))


def road_x(y):
    """How far east the road is at a northing, on its way down the hill."""
    q = ROAD[:5][::-1]
    return float(np.interp(y, q[:, 1], q[:, 0]))


# ---- the hedge: its own frame. s runs from the inlet's end to the lake's, u is across it, + towards the mine and the north
H0, H1 = np.array((57., 12.)), np.array((-2., -55.))
HLEN = float(np.linalg.norm(H1-H0))
HD = (H1-H0)/HLEN
HN = np.array((HD[1], -HD[0]))                    # (-.75, .66): towards the mine
HTURN = math.atan2(HD[1], HD[0])
GAP = 44.7                                        # the road's middle along s


def hedge(s, u, z=0.):
    p = H0+HD*s+HN*u
    return (float(p[0]), float(p[1]), float(z))


def hedge_su(x, y):
    q = np.stack([np.asarray(x, float)-H0[0], np.asarray(y, float)-H0[1]], -1)
    return q @ HD, q @ HN


# ---- the pans
LEVEL = (5.95, 5.50, 5.05, 4.60, 4.15, 3.70, 3.20)               # each one's still water
NAMES = ("the top pan, green", "the second pan, green", "the third pan, red", "the fourth pan, red as wine", "the fifth pan, rose", "the sixth pan, grey-white", "the white pan")
LINES = (89., 77.5, 66., 54.5, 43., 31., 18.5, 4.)               # the walls across the slope, at x 0
WEST = (13., 6., 1., -9., -18., -29., -41.)
EAST = (49., 45., 99., 99., 99., 99., -6.)                       # 99: as far as the road lets it


def line(i, x):
    """The wall between pan i-1 and pan i: northing at an easting. It follows the hill and never runs straight."""
    x = np.asarray(x, float)
    return LINES[i]+.055*(x-5)+1.1*np.sin(x*.13+i*2.1)+.55*np.sin(x*.31+i*4.7)


def west(i, y):
    return WEST[i]+.9*np.sin(np.asarray(y, float)*.42+i*1.7)


def east(i, y):
    y = np.asarray(y, float)
    r = np.array([road_x(v) for v in np.atleast_1d(y)]).reshape(y.shape)-8.4
    e = np.minimum(EAST[i], r)
    if i == 5:                                    # past the rock that stands west of the road
        e = np.minimum(e, -5+10*smooth((y-23.)/5.))
    return e+.7*np.sin(y*.5+i*2.9)*(EAST[i] < 99)


def wall_path(i):
    """The middle of the wall that holds pan i: it starts at the wall above, goes round by the west, the foot and the east, and ends at the wall above."""
    yt, yb = LINES[i], LINES[i+1]
    w0, e0 = float(west(i, yt)), float(east(i, yt+.055*40))
    W = [(float(west(i, y)), y) for y in np.linspace(yt-2, yb+2, 4)]
    w1, e1 = float(west(i, yb)), float(east(i, yb+1.5))
    B = [(x, float(line(i+1, x))) for x in np.linspace(w1, e1, max(4, round((e1-w1)/3.)))]
    ys = np.linspace(B[-1][1]+2, float(line(i, e0))-1, 4)
    E = [(float(east(i, y)), float(y)) for y in ys]
    wa = float(line(i, w0))
    W = [(x, y) for x, y in W if y < wa-1.5 and y > B[0][1]+1.5]
    if i == 0:
        T = [(x, float(line(0, x))) for x in np.linspace(e0, w0, 11)]
        P = [*T, *W, *B, *E]
        return fillet(P, 2.6, .5, True)
    a = float(west(i-1, LINES[i]))+1.
    T = [(x, float(line(i, x))) for x in np.linspace(a, w0, 4)]
    x = E[-1][0]
    return fillet([*T, *W, *B, *E, (x, float(line(i, x)))], 2.6, .5)


WALLS = [wall_path(i) for i in range(7)]


def _floor(i):
    P = WALLS[i]
    if i == 0:
        return Polygon(P)
    top = [(x, float(line(i, x))) for x in np.linspace(P[-1][0], P[0][0], 14)]
    return Polygon([*P, *top]).buffer(0)


FLOORS = [_floor(i) for i in range(7)]            # to the middle of the walls
PANS = unary_union(FLOORS)


def pan_of(x, y):
    for i, f in enumerate(FLOORS):
        if f.contains(Point(x, y)):
            return i
    return None


# ---- what stands in the yard: x, y, turn (its own +x turned from east), and the floor it stands on
YARD = dict(PanHouse=(-24.5, -7.2, math.radians(6), None), Headframe=(-9.6, -7.6, math.radians(20), None), Hut=(-13.6, -22.6, math.radians(-8), None), Shed=(-30.4, -21.6, math.radians(4), None), CookFire=(-23.8, -15.6, 0., None))
PADS = dict(PanHouse=(18.8, 8., 2.42), Headframe=(7.2, 7.2, 2.16), Hut=(6.4, 5.6, 1.86), Shed=(9.2, 5.8, 1.96), CookFire=(5.4, 5.0, 2.05))        # wide, deep, level
HOLLOW = dict(at=(-50.2, 4.6), floor=1.05, turn=math.radians(202))          # the middle of its floor; its mouth looks west-south-west
ADIT = dict(at=(-55.5, 31.5), floor=1.15, turn=math.radians(188))           # the older shaft's mouth in the hill; it looks west
WELL = (30., 92.4)


def _pad(Z, x, y, a, w, d, z, soft):
    X, Y = np.meshgrid(XS, YS)
    c, s = math.cos(a), math.sin(a)
    p, q = (X-x)*c+(Y-y)*s, -(X-x)*s+(Y-y)*c
    far = np.hypot(np.maximum(np.abs(p)-w/2, 0), np.maximum(np.abs(q)-d/2, 0))
    k = 1-smooth(far/soft)
    return Z*(1-k)+z*k


def _along(P, X, Y):
    """Distance from a line and how far along it, 0 to 1."""
    best, at, run = np.full(X.shape, 1e9), np.zeros(X.shape), 0.
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]
    for a, b, l in zip(P, P[1:], L):
        d = b[:2]-a[:2]
        n = np.linalg.norm(d)
        t = np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/n**2, 0, 1)
        f = np.hypot(X-a[0]-d[0]*t, Y-a[1]-d[1]*t)
        m = f < best
        best, at = np.where(m, f, best), np.where(m, l+n*t, at)
    return best, at/L[-1]


DITCH = -1.5
BANK = 3.4          # half the ditch at the top of its bank


PIT = dict(w=(-5.6, 2.5), d=2.0, z=.07)              # the sunk way into the main shaft, in the headframe's own metres: its length, half its width, its floor


def _pit(Z):
    x, y, a, z = YARD["Headframe"]
    X, Y = np.meshgrid(XS, YS)
    c, s = math.cos(a), math.sin(a)
    p, q = (X-x)*c+(Y-y)*s, -(X-x)*s+(Y-y)*c
    k = (p > PIT["w"][0]+.2) & (p < PIT["w"][1]) & (np.abs(q) < PIT["d"])
    return np.where(k, np.minimum(Z, np.interp(p, [PIT["w"][0], -2.4], [PADS["Headframe"][2]-.45, PIT["z"]-.25])), Z)


def cut(Z):
    """Every change to the ground, and nothing else."""
    X, Y = np.meshgrid(XS, YS)
    xy = lambda poly: contains_xy(poly, X, Y)
    Z = Z.copy()
    # the yard is graded: one easy slope away from the last wall
    q = -(X+19)*.0+(-Y)
    y0 = np.array([float(line(7, min(max(x, -41.), -6.))) for x in XS])[None].repeat(len(YS), 0)
    want = np.interp(Y-y0, [-38, -30, -14, -2, 0], [1.6, 1.85, 2.2, 2.55, 2.6])
    inx = smooth((X+44)/6)*(1-smooth((X+5)/4))
    iny = smooth((Y+40)/9)*(Y < y0+1)
    k = inx*iny
    Z = np.where(k > 0, np.minimum(Z, Z*(1-k)+want*k), Z)
    for n, (w, d, z) in PADS.items():
        x, y, a, _ = YARD[n]
        Z = _pad(Z, x, y, a, w, d, z, 2.6)
    Z = _pit(Z)
    # the pans: the ground lies under each floor and under its walls; round the outside it comes to the wall by an easy slope
    from shapely import distance, points
    pts = points(X, Y)
    for i in range(7):
        top = LEVEL[i]+.12
        d = distance(FLOORS[i], pts)
        out = d-.9
        near = (out > 0) & (out < 5.5) & ~xy(PANS)
        k = (1-smooth(out/5.5))*near
        lim = np.where(Z > top, top, np.maximum(Z, top-1.05))
        Z = np.where(near, Z*(1-k)+lim*k, Z)
    for i in range(6, -1, -1):
        d = distance(FLOORS[i], pts)
        Z = np.where(d < .95, np.minimum(Z, LEVEL[i]-.45), Z)
    # the hollow and the way out of it
    x, y = HOLLOW["at"]
    a, z = HOLLOW["turn"], HOLLOW["floor"]
    way = np.array([(x, y, z-.15), (x+9*math.cos(a), y+9*math.sin(a), z-.02), (x+17*math.cos(a), y+17*math.sin(a), 1.12)])
    f, t = _along(way, X, Y)
    half = np.interp(t, [0, .5, 1], [5.2, 3.6, 2.4])
    want = np.interp(t, [0, .5, 1], way[:, 2])
    k = 1-smooth((f-half)/2.6)
    Z = np.where(k > 0, np.minimum(Z, Z*(1-k)+want*k), Z)
    c, s_ = math.cos(a), math.sin(a)                       # and the brine's own basin in its floor
    u, v = (X-x)*c+(Y-y)*s_, -(X-x)*s_+(Y-y)*c
    Z = np.where(np.hypot((u-.9)/2.3, (v+1.95)/1.9) < 1.1, np.minimum(Z, z-.85), Z)
    # the cut that goes in to the older shaft
    x, y = ADIT["at"]
    a, z = ADIT["turn"], ADIT["floor"]
    way = np.array([(x-3.*math.cos(a), y-3.*math.sin(a), z-.1), (x+5*math.cos(a), y+5*math.sin(a), z), (x+17*math.cos(a), y+17*math.sin(a), 1.95)])
    f, t = _along(way, X, Y)
    want = np.interp(t, [0, 8/20, 1], way[:, 2])
    k = 1-smooth((f-1.7)/3.2)
    Z = np.where(k > 0, np.minimum(Z, Z*(1-k)+want*k), Z)
    # the warden's ground beside the open bar, trodden level at the foot of the rock
    p = hedge(GAP-5.0, 13.9)
    Z = _pad(Z, p[0], p[1], HTURN+math.pi, 3.3, 3.4, 1.62, 1.3)
    # the ditch under the hedge, flat from water to water, its ends ramped to be waded
    s, u = hedge_su(X, Y)
    k = 1-smooth((np.abs(u)-1.7)/(BANK-1.7))
    k = k*(s > -9)*(s < HLEN+7)
    Z = np.where(k > 0, np.minimum(Z, Z*(1-k)+DITCH*k), Z)
    return Z


LAND = cut(RAW)


def ground(x, y, Z=None):
    Z = LAND if Z is None else Z
    i, j = np.clip(np.asarray(x, float)-X0, 0, Z.shape[1]-1.001), np.clip(np.asarray(y, float)-Y0, 0, Z.shape[0]-1.001)
    a, b = np.floor(i).astype(int), np.floor(j).astype(int)
    f, g = i-a, j-b
    r = Z[b, a]*(1-f)*(1-g)+Z[b, a+1]*f*(1-g)+Z[b+1, a]*(1-f)*g+Z[b+1, a+1]*f*g
    return float(r) if np.ndim(r) == 0 else r


def triangles(Z=None, step=1):
    Z = LAND if Z is None else Z
    X, Y = np.meshgrid(XS[::step], YS[::step])
    Q = np.stack([X, Y, Z[::step, ::step]], -1)
    a, b, c, d = Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]
    return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])


for _n, (_w, _d, _z) in PADS.items():
    YARD[_n] = (*YARD[_n][:3], _z)
