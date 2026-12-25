"""The drowned hall: the old temple under the giant. Metres; the sea stands at z = 0 everywhere, west is -x.

    passage   from the slab in the last arch (x 0, y 0) south, then west: down eight steps, under water twice, a pocket of air between
    hall      waist deep, two benches of six seated figures, an empty block under a shaft of daylight
    chamber   dry, round, vaulted like a beehive; the eye's block; steps up into the shaft under the giant's seat
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from lay import DEEP as OLD, lay, plain, unit, wash  # noqa: E402
from bands import row  # noqa: E402
from stock import BAND, FIBRE, SEA, STONE, block, mesh, rand  # noqa: E402

FLOOR, AXIS = -1.05, -2.6                      # the wading floor; the line of doorways, y
DEEP = -3.0                                    # the passage's floor
HX = (-28., -14.)                              # the hall from its west wall to its east wall
HY = (-7.4, 2.2)
BENCH = (.45, 2.1)                             # high, deep
BLOCK = (-24.4, AXIS)
UP = 1.25                                      # the dry floor
CH = (-36.0, AXIS, 3.6)                        # the round chamber: middle, radius
DOOR = (1.4, 1.2)                              # an old doorway: wide, its lintel's under side
CELL = (-21.2, 5.1, .15)                       # the side cell: middle, its dry floor
HEAD = 1.42                                    # its doorway's lintel's under side
STAND = 3.30                                   # the top step under the lid
LID = (-42.6, AXIS, 5.45)                      # the under side of the lid
THICK = 1.05                                   # the old walls between rooms at a doorway
E, W, N, S, T = (1., 0, 0), (-1., 0, 0), (0, 1., 0), (0, -1., 0), (0, 0, 1.)


def floor(M, R, x0, x1, y0, y1, z, **k):
    lay(M, (x0, y0, z), E, N, x1-x0, y1-y0, R, **{**dict(long=1.5, course=1.2, rough=.012), **k})


def soffit(M, R, x0, x1, y0, y1, z, z1=None, **k):
    """The under side of a roof, level or falling from z at x0 to z1 at x1."""
    a, b = np.array([x0, y1, z]), np.array([x1, y1, z if z1 is None else z1])
    lay(M, a, b-a, S, np.linalg.norm(b-a), y1-y0, R, **{**dict(long=1.7, course=1.1, tone=.85), **k})


def wall(M, R, a, b, z0, z1, holes=(), **k):
    """An upright face from a to b (x, y), seen with a on the left; holes (s0, s1, low, high) in heights of the room."""
    a, b = np.array([*a, z0], float), np.array([*b, z0], float)
    lay(M, a, b-a, T, np.linalg.norm(b-a), z1-z0, R, holes=[(h[0], h[1], h[2]-z0, h[3]-z0) for h in holes], **k)


def flight(M, R, x0, z0, x1, z1, half, n=None, axis=AXIS):
    """Steps along x from the lower or upper landing at x0 to the other at x1. Returns [(west, east, top)]."""
    n = n or max(2, round(abs(z1-z0)/.256))
    out, up = [], z1 > z0
    lo = min(z0, z1)
    for i in range(n):
        a, b = sorted((x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n))
        z = z0+(z1-z0)*(i+(1 if up else 0))/n if up else z0+(z1-z0)*(i+1)/n
        out.append((a, b, z))
        y, e1 = axis-half-.05, axis+half+.05       # its ends go into the walls
        while y < e1-.01:
            w = R.uniform(.7, 1.3)
            w = e1-y if e1-y-w < .5 else w
            c = R.uniform(.82, 1.05)
            block(M, (a-.02, y+.004, max(z-.42, lo-.1)), (b+.02, y+w-.004, z+R.uniform(-.012, .008)), R, c, wear=.035, show="t"+("e" if up == (x1 < x0) else "w"), mat=OLD)
            y += w
        for q in (((a, axis-half-.05, z-.03), (b, axis-half-.05, z-.03), (b, axis+half+.05, z-.03), (a, axis+half+.05, z-.03)), ):       # dark behind the joints
            M.quad(OLD, *q, None, .2)
        e, d = ((a, 1) if (up == (x1 > x0)) else (b, -1))
        q = [(e+.03*d, axis+half, z-.45), (e+.03*d, axis-half, z-.45), (e+.03*d, axis-half, z-.03), (e+.03*d, axis+half, z-.03)]
        M.quad(OLD, *(q if d > 0 else q[::-1]), None, .2)
    return out


def rinse(M):
    """The water's mark on what block() made (its colour is plain)."""
    M.shade(lambda P, N: wash(P))


def slope(M, R, x0, x1, z0, z1, half, k0, k1, wide=1.0, **q):
    """A slanting vault over a stair."""
    soffit(M, R, x0, x1, AXIS-half, AXIS+half, z0, z1, **q)


# ---------------------------------------------------------------- the passage
def passage():
    M, B, R = mesh.Mesh(), mesh.Mesh(), rand("ysan drowned passage")
    y0, y1 = -3.9, -.0
    lo, hi = AXIS-1.15, AXIS+1.15
    door = (.70, 1.90, FLOOR, .67)       # the slab's opening in the north wall, seen from inside: s from the west... (x -1.3 .. 1.3)
    # the little room behind the slab
    wall(M, R, (-1.3, y1), (1.3, y1), FLOOR, 1.35, [door])
    wall(M, R, (1.3, y1), (1.3, y0), FLOOR, 1.35)
    wall(M, R, (1.3, y0), (-1.3, y0), FLOOR, 1.35)
    wall(M, R, (-1.3, hi), (-1.3, y1), FLOOR, 1.35)
    wall(M, R, (-1.3, y0), (-1.3, lo), FLOOR, 1.35, long=.6)
    floor(M, R, -1.3, 1.3, y0, y1, FLOOR)
    soffit(M, R, -1.3, 1.3, y0, y1, 1.35)
    # down
    s1 = flight(B, R, -1.3, FLOOR, -4.1, DEEP, 1.15)
    slope(M, R, -4.3, -1.3, -.45, .95, 1.15, 0, 0, course=.8)
    wall(M, R, (-1.3, lo), (-1.3, hi), .95, 1.35)       # over the stair's mouth
    cut = lambda s, t, Q: True
    for a, b in (((-1.3, hi), (-4.3, hi)), ((-4.3, lo), (-1.3, lo))):
        d = 1 if a[0] > b[0] else -1
        zc = lambda s, d=d, a=a: a[0]-d*s
        top = lambda x: np.interp(x, [-4.3, -1.3], [-.45, .95])
        bot = lambda x: np.interp(x, [-4.1, -1.3], [DEEP-.1, FLOOR-.1])
        wall(M, R, b, a, DEEP, 1.0, keep=lambda s, t, Q, b=b, d=d: (Q[:, 1].min()+DEEP < max(top(b[0]+d*q) for q in Q[:, 0])) and Q[:, 1].max()+DEEP > min(bot(b[0]+d*q) for q in Q[:, 0]))
    # under water, a corbel along each side; the pocket where one bay of the roof fell
    p0, p1 = -8.5, -6.9
    floor(M, R, -11.2, -4.1, lo, hi, DEEP, course=1.15)
    wall(M, R, (-11.2, hi), (-4.3, hi), DEEP, -.9)
    wall(M, R, (-4.3, lo), (-11.2, lo), DEEP, -.9)
    for x0, x1 in ((-11.2, p0), (p1, -4.3)):
        soffit(M, R, x0, x1, lo+.38, hi-.38, -.45, course=1.6, long=1.0)
        soffit(M, R, x0, x1, hi-.38, hi, -.9, course=.4)
        soffit(M, R, x0, x1, lo, lo+.38, -.9, course=.4)
        wall(M, R, (x0, hi-.38), (x1, hi-.38), -.9, -.45)
        wall(M, R, (x1, lo+.38), (x0, lo+.38), -.9, -.45)
    for x, d in ((-11.2, -1), (p0, 1), (p1, -1), (-4.3, 1)):       # the ledges' ends
        for ya, yb in ((lo, lo+.38), (hi-.38, hi)):
            plain(M, (x, ya if d > 0 else yb, -.9), (0, d, 0), T, yb-ya, .45, .8)
    wall(M, R, (p0, hi), (p1, hi), -.9, 1.25, long=.8)
    wall(M, R, (p1, lo), (p0, lo), -.9, 1.25, long=.8)
    wall(M, R, (p1, hi), (p1, lo), -.45, 1.25, long=.8)
    wall(M, R, (p0, lo), (p0, hi), -.45, 1.25, long=.8)
    soffit(M, R, p0, p1, lo, hi, 1.25, tone=.6)
    # up again to the hall
    s2 = flight(B, R, -11.2, DEEP, -13.44, FLOOR, 1.15)
    slope(M, R, -13.44, -11.2, 1.2, -.45, 1.15, 0, 0, course=.8)
    for a, b in (((-13.44, hi), (-11.2, hi)), ((-11.2, lo), (-13.44, lo))):
        d = 1 if b[0] > a[0] else -1
        top = lambda x: np.interp(x, [-13.44, -11.2], [1.2, -.45])
        bot = lambda x: np.interp(x, [-13.44, -11.2], [FLOOR-.1, DEEP-.1])
        wall(M, R, a, b, DEEP, 1.25, keep=lambda s, t, Q, a=a, d=d: (Q[:, 1].min()+DEEP < max(top(a[0]+d*q) for q in Q[:, 0])) and Q[:, 1].max()+DEEP > min(bot(a[0]+d*q) for q in Q[:, 0]))
    w = DOOR[0]/2
    wall(M, R, (-13.44, lo), (-13.44, hi), FLOOR, 1.2, [(1.15-w, 1.15+w, FLOOR, 1.2)], long=.5)
    floor(M, R, HX[1], -13.44, AXIS-w-.05, AXIS+w+.05, FLOOR, long=1.4, course=1.4)       # through the thickness of the hall's wall: its sill and its sides
    wall(M, R, (HX[1], AXIS+w), (-13.44, AXIS+w), FLOOR, DOOR[1], long=1.1)
    wall(M, R, (-13.44, AXIS-w), (HX[1], AXIS-w), FLOOR, DOOR[1], long=1.1)
    # what fell from the pocket's roof
    for x, y, z, sx, sy, sz, a in ((-7.9, -3.2, DEEP+.18, 1.0, .7, .45, .3), (-7.2, -2.1, DEEP+.15, .8, .6, .4, -.5), (-8.1, -2.2, DEEP+.12, .6, .45, .3, 1.1)):
        c, s = math.cos(a), math.sin(a)
        rot = np.array([[c, -s, 0], [s, c, .12], [0, -.12, 1.]])
        block(B, (-sx/2, -sy/2, -sz/2), (sx/2, sy/2, sz/2), R, R.uniform(.8, 1.), wear=.06, turn=(rot, np.array([x, y, z])), mat=OLD)
    rinse(B)
    M.add(B)
    # solids
    M.solid((0, (y0+y1)/2, FLOOR-.25), (3.2, y1-y0+1.2, .5))
    M.solid((0, (y0+y1)/2, 1.6), (3.2, y1-y0+1.2, .5))
    M.solid((1.55, (y0+y1)/2, .1), (.5, 4.9, 2.8))
    M.solid((0, y0-.25, .1), (3.2, .5, 2.8))
    for a, b in ((-1.3, -.6), (.6, 1.3)):
        M.solid(((a+b)/2, .25, .1), (b-a, .5, 2.8))
    M.solid((0, .25, .67+.4), (1.2, .5, .8))
    M.solid((-1.55, (hi+.3)/2, .1), (.5, -hi+.3, 2.8))
    M.solid((-1.55, (y0-.3+lo)/2, .1), (.5, lo-y0+.3, 2.8))
    for s in (-1, 1):
        M.solid((-7.6, AXIS+s*1.4, -.9), (12.6, .5, 4.6))
        for x0, x1 in ((-11.2, p0), (p1, -4.3)):
            M.solid(((x0+x1)/2, AXIS+s*.96, -.6), (x1-x0, .38, .6))
        M.solid((-13.7, AXIS+s*(w+.4), .1), (.5, .8, 2.8))
    for x0, x1 in ((-11.2, p0), (p1, -4.3)):
        M.solid(((x0+x1)/2, AXIS, -.2), (x1-x0, 2.3, .5))
    M.solid(((p0+p1)/2, AXIS, 1.5), (1.8, 2.5, .5))
    M.solid((-7.7, AXIS, DEEP-.25), (7.4, 2.5, .5))
    ramp(M, -1.3, FLOOR, -4.1, DEEP, 1.15)
    ramp(M, -11.2, DEEP, -13.44, FLOOR, 1.15)
    for (x0, z0), (x1, z1) in (((-4.3, -.45), (-1.3, .95)), ((-13.44, 1.2), (-11.2, -.45))):
        M.hull([(x, AXIS+s*1.2, z+q) for x, z in ((x0, z0), (x1, z1)) for s in (-1, 1) for q in (0, .4)])
    return M, dict(steps=[s1, s2])


def ramp(M, x0, z0, x1, z1, half, axis=AXIS):
    """A stair's solid: one slope through the middle of its steps, as a stair in the game is walked."""
    M.hull([(x, axis+s*half, z+q) for x, z in ((x0, z0), (x1, z1)) for s in (-1, 1) for q in (0, -.5)])


# ---------------------------------------------------------------- the hall
def carved(M, R, a, b, z0, z1, k, long, plain_=.07):
    """A course of the vault with its worn carved band running on from stone to stone; here and there a stone that was mended and never carved."""
    a, b = np.array([*a, z0], float), np.array([*b, z0], float)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    n = np.cross(u, T)
    n_ = max(1, round(L/long))
    cut = [0, *[L*(i+R.uniform(-.2, .2))/n_ for i in range(1, n_)], L]
    start, h = R.uniform(0, 4), z1-z0
    M.quad(OLD, *[a+u*s+np.array([0, 0, t])-n*.045 for s, t in ((0, -.03), (L, -.03), (L, h+.03), (0, h+.03))], None, .12)       # dark behind the joints
    tint = np.array([1., .97, .88])
    for s0, s1 in zip(cut, cut[1:]):
        blank = R.random() < plain_
        r0, r1 = (0. if s0 == 0 else .028), (0. if s1 == L else .028)       # at the end walls it runs right in
        P = lambda s, t, d: a+u*s+np.array([0, 0, t])+n*d
        F = [P(s0+r0, 0, 0), P(s1-r1, 0, 0), P(s1-r1, h, 0), P(s0+r0, h, 0)]
        B = [P(s0-.01, 0, -.05), P(s1+.01, 0, -.05), P(s1+.01, h, -.05), P(s0-.01, h, -.05)]
        c = tint*R.uniform(.80, 1.02)
        cf, cb = np.clip(c*wash(np.array(F)), 0, 1), np.clip(c*wash(np.array(B))*.4, 0, 1)
        flat_ = lambda Q: mesh.planar(np.array(Q), OLD, n)
        uv = flat_(F) if blank else row(k, start+np.array([s0+r0, s1-r1, s1-r1, s0+r0]), np.array([0, 0, 1., 1.]))
        M.quad(OLD if blank else BAND, *F, uv, np.minimum(cf*(1.1 if blank else 1.5), 1))
        for j in (1, 3):       # a course on its own needs a rim only between its stones
            if (r1 if j == 1 else r0) == 0:
                continue
            i = (j+1) % 4
            M.quad(OLD, B[j], B[i], F[i], F[j], None, np.array([cb[j], cb[i], cf[i], cf[j]]))


def lime(M, R, a, b, z, n, long):
    """Lime that has grown down from a course's foot: bunches of thin spikes, each bunch on one curtain, thickest where the seams weep."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    out = np.cross(u, T)
    for _ in range(n):
        s, w = R.uniform(min(.6, L*.3), L-min(.6, L*.3)), R.uniform(.12, .42)
        m = R.randrange(4, 9)
        for i in range(m):
            t = (i+.5)/m*2-1
            l = long*R.uniform(.35, 1.)*(1-.6*t*t)
            r = R.uniform(.028, .055)
            c = a+u*(s+t*w)+out*R.uniform(-.05, -.02)
            q = [c+(u*math.cos(k)+out*math.sin(k))*r for k in (0, 2.1, 4.2)]
            tip = c-np.array([0, 0, l])
            col = np.array([.98, .95, .84])*R.uniform(.62, .90)
            for k in range(3):
                M.tris(STONE, np.array([[q[k], q[(k+1) % 3], tip]] if np.cross(q[(k+1) % 3]-q[k], tip-q[k]) @ (q[k]+q[(k+1) % 3]-2*c) > 0 else [[q[(k+1) % 3], q[k], tip]]), np.array([[k*.03, 0], [k*.03+.03, 0], [k*.03, l/4]])+s, np.array([col*.7, col*.7, col])[None])


def mussels(M, R, a, b, n):
    """Mussels along a wall, crowded up to the one line where the tide stops. Each is two dark shells, four triangles."""
    a, b = np.array([*a, 0.]), np.array([*b, 0.])
    L = np.linalg.norm(b-a)
    u = (b-a)/L
    out = np.cross(u, T)
    for _ in range(n):
        s0 = R.uniform(.3, L-.3)
        for _ in range(R.randrange(12, 26)):
            s, z = min(max(s0+R.gauss(0, .26), .05), L-.05), .15-abs(R.gauss(0, .13))
            t, l = R.gauss(0, .6), R.uniform(.028, .058)
            f = u*math.sin(t)+np.array([0, 0, 1.])*math.cos(t)
            g = np.cross(f, out)
            c = a+u*s+np.array([0, 0, z])
            P = [c-f*l, c+g*l*.52+f*l*.25, c+f*l*.75, c-g*l*.52+f*l*.25]
            top = c+out*l*.75+f*l*.15
            col = np.array([.30, .32, .40])*R.uniform(.7, 1.4)
            for i in range(4):
                p, q = P[i], P[(i+1) % 4]
                V = [p, q, top] if np.cross(q-p, top-p) @ out > 0 else [q, p, top]
                M.tris(SEA, np.array([V]), np.array([[0, 0], [.02, 0], [.01, .02]])+s, np.array([[col*.5, col*.5, col*1.3]]))


def root(M, R, p, d, r, long, down, fork=2):
    """A root that has found a crack: it creeps along the stone, thins and forks. p where it comes out, d its way, down how it hangs."""
    from lite import craft
    from stock import ROPE
    p, d = np.array(p, float), unit(d)
    P = [p-d*.05]
    n = max(4, int(long/.28))
    for i in range(n):
        d = unit(d+np.array([R.gauss(0, .22), R.gauss(0, .22), R.gauss(-down, .12)]))
        P.append(P[-1]+d*long/n)
    P = np.array(P)
    for k in range(0, n, 2):       # thinner by steps
        craft.rope(M, P[k:min(k+3, n+1)], r*(1-.75*k/n), ROPE, sides=4, col=np.array([.62, .50, .36]), tail=False)
    if fork and long > .7:
        for k in (n//3, 2*n//3)[:fork]:
            root(M, R, P[k], P[k+1]-P[k]+np.array([R.gauss(0, .15), R.gauss(0, .15), 0]), r*.55, long*.5, down, fork-1)


def nave():
    M, B, R = mesh.Mesh(), mesh.Mesh(), rand("ysan sleepers' hall")
    x0, x1 = HX
    y0, y1 = HY
    h, w = BENCH
    s = DOOR[0]/2
    cx, cy, cz = CELL
    top = 2.0
    floor(M, R, x0, x1, y0+w, y1-w, FLOOR, course=1.9, long=2.6)
    for ya, yb, out in ((y0, y0+w, 1), (y1-w, y1, -1)):       # the benches
        floor(M, R, x0, x1, ya, yb, FLOOR+h, course=2.1, long=2.0)
        if out > 0:
            wall(M, R, (x1, yb), (x0, yb), FLOOR, FLOOR+h, long=2.4, sides=True)
        else:
            wall(M, R, (x0, ya), (x1, ya), FLOOR, FLOOR+h, long=2.4, sides=True)
    wall(M, R, (x0, y1), (x1, y1), FLOOR+h, top, [(cx-s-x0, cx+s-x0, FLOOR+h, HEAD)], long=2.1, course=.80)
    wall(M, R, (x1, y0), (x0, y0), FLOOR+h, top, long=2.1, course=.80)
    mid = AXIS-y0
    wall(M, R, (x0, y0), (x0, y1), FLOOR, top, [(mid-s, mid+s, FLOOR, DOOR[1])], long=2.1, course=.80)
    wall(M, R, (x1, y1), (x1, y0), FLOOR, top, [(y1-AXIS-s, y1-AXIS+s, FLOOR, DOOR[1])], long=2.1, course=.80)
    z, q, g = top, 0., 0.
    for i in range(6):       # corbels: each course a hand further in, end walls too
        q2, g2 = .16+i*.52, 0.
        plain(M, (x0, y1-q, z), E, S, x1-x0, q2-q, .42)
        plain(M, (x0, y0+q2, z), E, S, x1-x0, q2-q, .42)
        q, g, z2 = q2, g2, z+.5
        for a_, b_, l_ in (((x0+g, y1-q), (x1-g, y1-q), 2.4), ((x1-g, y0+q), (x0+g, y0+q), 2.4), ((x0+g, y0+q), (x0+g, y1-q), 1.6), ((x1-g, y1-q), (x1-g, y0+q), 1.6)):
            carved(M, R, a_, b_, z, z2, (0, 2, 5, 1, 4, 6)[i], l_, .07 if l_ > 2 or i in (0, 3) else 1.)       # the end walls have two bands only
        z = z2
    for p_, r_ in (((x0, y1), (cx-s, y1)), ((cx+s, y1), (x1, y1)), ((x1, y0), (x0, y0)), ((x0, y0), (x0, AXIS-s)), ((x0, AXIS+s), (x0, y1))):
        mussels(M, R, p_, r_, round(2.2*math.dist(p_, r_)))
    for i, n_ in ((1, 7), (2, 10), (3, 6), (4, 9), (5, 5)):       # lime under the courses' edges
        q = .16+i*.52
        for p_, r_ in (((x0+.3, y1-q), (x1-.3, y1-q)), ((x1-.3, y0+q), (x0+.3, y0+q))):
            lime(M, R, p_, r_, top+i*.5+.01, n_, (.42, .60, .75)[i % 3])
    for sy, x_ in ((1, x0+.12), (-1, x0+.12), (1, x0+2.6), (-1, x0+3.4)):       # roots, out of the joints at the far end and of the roof beside the shaft
        for j in range(3):
            root(M, R, (x_+j*.10, AXIS+sy*(2.2+j*.34), top+3.0-j*.5 if x_ < x0+1 else top+2.98), (.05, sy*.25, -1. if x_ < x0+1 else -.35), (.075-.012*j), 2.6-.4*j if x_ < x0+1 else 1.5-.2*j, .10)
    bx, by = BLOCK
    a = .8
    soffit(M, R, x0+g, bx-a, y0+q, y1-q, z, course=1.8, long=2.2, tone=.6)
    soffit(M, R, bx+a, x1-g, y0+q, y1-q, z, course=1.8, long=2.2, tone=.6)
    soffit(M, R, bx-a, bx+a, y0+q, by-a, z, tone=.6)
    soffit(M, R, bx-a, bx+a, by+a, y1-q, z, tone=.6)
    for p, r in (((bx-a, by-a), (bx-a, by+a)), ((bx-a, by+a), (bx+a, by+a)), ((bx+a, by+a), (bx+a, by-a)), ((bx+a, by-a), (bx-a, by-a))):
        wall(M, R, p, r, z, z+2.6, long=1.6, course=1.3, tone=1.1)
    for i in range(2):       # a step up to the bench before the side doorway
        block(B, (cx-.8+i*.8+.004, y1-w-.42, FLOOR), (cx+i*.8-.004, y1-w, FLOOR+h/2), R, R.uniform(.85, 1.), wear=.04, show="ts"+"we"[i], mat=OLD)
    M.solid((cx, y1-w-.21, FLOOR+h/4), (1.6, .42, h/2))
    rinse(B)
    M.add(B)
    # solids
    M.solid(((x0+x1)/2, AXIS, FLOOR-.25), (x1-x0+1.4, y1-y0-2*w, .5))
    for sy in (-1, 1):
        M.solid(((x0+x1)/2, AXIS+sy*(4.8-w/2), FLOOR+h-.5), (x1-x0, w, 1.))
        for i in range(6):
            M.solid(((x0+x1)/2, AXIS+sy*(4.8-(.16+i*.52)+.6), top+i*.5+.25), (x1-x0, 1.2, .5))
    M.solid(((x0+x1)/2, y0-.3, .5), (x1-x0+.6, .6, 3.2))
    for a_, b_ in ((x0-.3, cx-s), (cx+s, x1+.3)):
        M.solid(((a_+b_)/2, y1+THICK/2, .5), (b_-a_, THICK, 3.2))
    M.solid((cx, y1+THICK/2, HEAD+.5), (2*s, THICK, 1.))
    for xw, sx in ((x0, -1), (x1, 1)):
        for sy in (-1, 1):
            M.solid((xw+sx*.28, AXIS+sy*(s+4.8)/2, .5), (.56, 4.8-s, 3.2))
        M.solid((xw+sx*.28, AXIS, DOOR[1]+1.8), (.56, 3., 3.6))
        M.solid((xw+sx*.25, AXIS, 3.6), (.5, 9., 3.4))
    for p, d in (((x0+bx-a)/2, bx-a-x0), ((bx+a+x1)/2, x1-bx-a)):
        M.solid((p, AXIS, z+.25), (d, 4.6, .5))
    for sy in (-1, 1):
        M.solid((bx, by+sy*(a+.9), z+.25), (1.6, 1.8, .5))
    return M, {}


def cell():
    """The side cell behind the north bench: three steps through the wall, dry floor, a low vault."""
    M, B, R = mesh.Mesh(), mesh.Mesh(), rand("ysan side cell")
    y1, h, s = HY[1], BENCH[0], DOOR[0]/2
    cx, cy, cz = CELL
    low = FLOOR+h
    y2, ym, y3, c, top = y1+THICK, y1+THICK+.96, y1+THICK+3.0, 1.35, cz+2.05
    floor(M, R, cx-s, cx+s, y1, y2, low, long=1.4)
    soffit(M, R, cx-s, cx+s, y1, y2, HEAD, tone=.7)
    wall(M, R, (cx+s, y2), (cx+s, y1), low, HEAD, long=.8)
    wall(M, R, (cx-s, y1), (cx-s, y2), low, HEAD, long=.8)
    for i in range(3):
        t = low+(cz-low)*(i+1)/3
        x = cx-c
        while x < cx+c-.01:
            w = min(R.uniform(.7, 1.2), cx+c-x)
            w = cx+c-x if cx+c-x-w < .4 else w
            block(B, (x+.004, y2+i*.32, t-.4), (x+w-.004, y2+.34+i*.32, t), R, R.uniform(.85, 1.), wear=.035, show="ts", mat=OLD)
            x += w
        plain(B, (cx-c, y2+i*.32, t-.03), E, N, 2*c, .34, .2, shade=lambda P: np.ones((len(P), 3)))
        plain(B, (cx-c, y2+i*.32+.03, t-.4), E, T, 2*c, .37, .2, shade=lambda P: np.ones((len(P), 3)))
    floor(M, R, cx-c, cx+c, ym, y3, cz)
    wall(M, R, (cx-c, y3), (cx+c, y3), cz, top)
    wall(M, R, (cx-c, y2), (cx-c, y3), low, top)
    wall(M, R, (cx+c, y3), (cx+c, y2), low, top)
    wall(M, R, (cx+c, y2), (cx-c, y2), low, top, [(c-s, c+s, low, HEAD)], long=.7)
    soffit(M, R, cx-c, cx+c, y2, y3, top, tone=.7)
    rinse(B)
    M.add(B)
    M.solid((cx, (y1+ym)/2, low-.25), (2*c, ym-y1, .5))
    M.solid((cx, (ym+y3)/2, cz-.5), (2*c+.4, y3-ym, 1.))
    M.hull([(cx+u*c, y, zz) for u in (-1, 1) for y, zz in ((y2, low), (y2, low-.3), (ym, cz), (ym, cz-.5))])
    M.solid((cx, (y2+y3)/2, top+.25), (2*c+.6, y3-y2+.6, .5))
    M.solid((cx, y3+.25, .8), (2*c+.6, .5, 3.4))
    for u in (-1, 1):
        M.solid((cx+u*(c+.25), (y2+y3)/2, .8), (.5, y3-y2+.6, 3.4))
    return M, {}


# ---------------------------------------------------------------- the round chamber
SIDES = 12


def ring(r):
    return [np.array([CH[0]+r*math.cos((i+.5)*math.tau/SIDES), CH[1]+r*math.sin((i+.5)*math.tau/SIDES)]) for i in range(SIDES+1)]


def flat(r):       # a side's middle stands this far out where its corners stand at r
    return r*math.cos(math.pi/SIDES)


def chamber():
    M, B, R = mesh.Mesh(), mesh.Mesh(), rand("ysan dry chamber")
    x, y, r = CH
    m = flat(r)
    top, spring = UP+2.1, .70
    # the way up from the hall: through the wall, a stair, a mouth
    a, b = HX[0]-THICK+.4, x+m
    foot = HX[0]-.55
    s1 = flight(B, R, foot, FLOOR, foot-3.15, UP, spring)
    floor(M, R, foot, HX[0], AXIS-spring, AXIS+spring, FLOOR, long=1.4, course=1.4)
    floor(M, R, b, foot-3.15, AXIS-spring, AXIS+spring, UP, long=1.4, course=1.4)
    vault = lambda q: np.interp(q, [b, foot-3.15, foot-.2, HX[0]], [top, top, DOOR[1], DOOR[1]])
    for q0, q1 in ((b, foot-3.15), (foot-3.15, foot-.2), (foot-.2, HX[0])):
        soffit(M, R, q0, q1, AXIS-spring, AXIS+spring, vault(q0), vault(q1), course=1.4, long=.9)
    low = lambda q: np.interp(q, [foot-3.15, foot], [UP-.1, FLOOR-.1])
    for p, q, u in (((b, AXIS+spring), (HX[0], AXIS+spring), 1), ((HX[0], AXIS-spring), (b, AXIS-spring), -1)):
        wall(M, R, p, q, FLOOR, top, long=1.1, keep=lambda s, t, Q, p=p, u=u: Q[:, 1].min()+FLOOR < max(vault(p[0]+u*k) for k in Q[:, 0]) and Q[:, 1].max()+FLOOR > min(low(p[0]+u*k) for k in Q[:, 0]))
    half = .64
    # the round: one stone to a side and a course; east and west sides are open
    C = ring(r)
    side = 2*r*math.sin(math.pi/SIDES)
    for i in range(SIDES):
        p, q = C[i+1], C[i]       # seen from inside, left to right
        mid = (i+1) % SIDES*math.tau/SIDES
        gate, v = i in (SIDES-1, SIDES//2-1), spring if i == SIDES-1 else half
        wall(M, R, p, q, UP-.05, UP+2.4, [(side/2-v, side/2+v, UP-.05, top)] if gate else (), long=1.9, course=.60)
    piers(M, R)
    lay_floor(M, R)
    z, now = UP+2.4, r
    for i in range(6):
        nxt = r-(.16+.42*i+.035*i*i)
        Ca, Cb = ring(now), ring(nxt)
        h = .50-.02*i
        Rr = R.random()
        for j in range(SIDES):
            P = [Ca[j], Ca[j+1], Cb[j+1], Cb[j]]
            Q = np.array([[*v, z] for v in P])
            if np.cross(Q[1]-Q[0], Q[2]-Q[0])[2] > 0:
                Q = Q[::-1]
            M.quad(OLD, *Q, None, .36*R.uniform(.8, 1.1))
            if i in (0, 2, 4):       # three of the rings are carved, each with its own band
                carved(M, R, Cb[j+1], Cb[j], z, z+h, (6, 3, 7)[i//2], 1.6, .10)
                if i < 4 and R.random() < .45:
                    lime(M, R, Cb[j+1], Cb[j], z+.01, R.randrange(1, 3), .34)
            else:
                wall(M, R, Cb[j+1], Cb[j], z, z+h, long=3., course=.6, tone=R.uniform(.9, 1.08))
        z, now = z+h, nxt
    P = ring(now)[:SIDES]
    M.poly(OLD, [(*v, z) for v in P[::-1]], None, .4)
    offerings(M, R)
    # the steps up into the shaft, and the shaft to the lid
    g = x-m
    s2 = flight(B, R, g-.15, UP, LID[0]+.70, STAND, half)
    floor(M, R, g-.15, g, AXIS-half, AXIS+half, UP)
    floor(M, R, LID[0]-.64, LID[0]+.70, AXIS-half, AXIS+half, STAND, long=1.3, course=1.3)
    e = LID[0]+.62
    up = lambda q: np.interp(q, [e, g], [LID[2]-.1, top])
    soffit(M, R, e, g, AXIS-half, AXIS+half, up(e), up(g), course=1.3, long=.9)
    lo2 = lambda q: np.interp(q, [LID[0]+.70, g-.15], [STAND-.1, UP-.1])
    for p, q, u in (((LID[0]-.64, AXIS+half), (g, AXIS+half), 1), ((g, AXIS-half), (LID[0]-.64, AXIS-half), -1)):
        wall(M, R, p, q, UP, LID[2]+.02, long=.95, keep=lambda s, t, Q, p=p, u=u: Q[:, 1].min()+UP < max(up(p[0]+u*k) if p[0]+u*k > e else 99 for k in Q[:, 0]) and Q[:, 1].max()+UP > min(lo2(p[0]+u*k) for k in Q[:, 0]))
    wall(M, R, (LID[0]-.64, AXIS-half), (LID[0]-.64, AXIS+half), STAND, LID[2]+.02, long=.8)
    rinse(B)
    M.add(B)
    # solids
    M.solid((x, y, UP-.25), (2*r+.4, 2*r+.4, .5))
    for i in range(SIDES):
        p, q = C[i], C[i+1]
        c = (p+q)/2
        n = unit(c-CH[:2])
        ang = math.atan2(q[1]-p[1], q[0]-p[0])
        if i in (SIDES-1, SIDES//2-1):
            t = unit(q-p)
            for u in (-1, 1):
                M.solid((*(c+n*.3+t*u*(spring+side/2)/2), UP+1.6), (side/2-spring+.1, .6, 3.2), ang)
            d = .2 if i == SIDES//2-1 else .6       # the stair's ceiling rises straight behind its gate: the head over it is no thicker than that
            M.solid((*(c+n*d/2), top+.8), (2*spring, d, 1.6), ang)
        else:
            M.solid((*(c+n*.3), UP+1.6), (side+.3, .6, 3.2), ang)
        for j, d in ((2, .55), (4, 1.6)):
            M.solid((*(c-n*(d-.35)), UP+2.4+.5*j), (side, .7, 1.), ang)
    M.solid((x, y, z+.25), (2.4, 2.4, .5))
    for u in (-1, 1):
        M.solid(((b+HX[0])/2, AXIS+u*(spring+.25), .9), (HX[0]-b, .5, 5.2))
        M.solid(((g+LID[0]-.64)/2, AXIS+u*(half+.25), (UP+LID[2])/2), (g-LID[0]+.64, .5, LID[2]-UP+.6))
    M.solid((LID[0]-.89, AXIS, (UP+LID[2])/2), (.5, 1.8, LID[2]-UP+.6))
    M.solid((foot/2+HX[0]/2, AXIS, FLOOR-.25), (.6, 1.4, .5))
    M.solid(((b+foot-3.15)/2, AXIS, UP-.25), (foot-3.15-b, 1.4, .5))
    ramp(M, foot, FLOOR, foot-3.15, UP, spring)
    ramp(M, g-.15, UP, LID[0]+.70, STAND, half)
    M.solid((LID[0], AXIS, STAND-.25), (1.4, 1.4, .5))
    M.hull([(q, AXIS+u*spring, v+k) for q, v in ((foot-3.15, top), (foot-.2, DOOR[1])) for u in (-1, 1) for k in (0, .4)])
    M.hull([(q, AXIS+u*half, up(q)+k) for q in (e, g) for u in (-1, 1) for k in (0, .4)])
    return M, dict(steps=[s1, s2])


def offerings(M, R):
    """What was left for the eye, all of it stone and never moved since: a ring of small seated figures on the floor round the block, each looking at it, some fallen over; four lamp bowls, black inside."""
    from life import idol, small
    x, y, _ = CH
    T0, N0 = small(480)
    for i in range(11):
        a = math.radians(24+i*30+R.uniform(-7, 7))
        if i in (3, 6, 7):
            continue
        s, d = R.uniform(.24, .36), R.uniform(1.22, 1.42)
        yaw = a+math.pi/2+R.uniform(-.2, .2)
        A = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.]])
        z = UP
        if i in (1, 9):       # on its side
            A = A @ np.array([[0, 0, 1.], [0, 1., 0], [-1., 0, 0]])
            z = UP+.36*s
        idol(M, np.array([x+d*math.cos(a), y+d*math.sin(a), z]), A, s, T0, N0, OLD if i % 3 else STONE, R.uniform(.8, 1.1)*np.array([1.1, 1.06, .95]))
    for a in (72, 162, 268, 338):
        a = math.radians(a)
        c = (x+1.75*math.cos(a), y+1.75*math.sin(a), UP)
        M.lathe(OLD, c, [(.15, 0), (.13, .05), (.07, .10), (.07, .20), (.17, .27), (.20, .33), (.175, .34)], n=9, col=1.05, wraps=1, vscale=1.)
        M.lathe(OLD, c, [(.175, .34), (.12, .285), (0, .27)], n=9, col=.16, wraps=1, vscale=1.)


def piers(M, R):
    """Between the round's twelve sides: a pier at each corner with a stepped foot and head under the first ring, and in each closed side a great eye cut in low relief."""
    x, y, r = CH
    C = ring(r)
    def set_(ang, c, w, d, z0, z1, tone_):
        A = np.array([[-math.sin(ang), math.cos(ang), 0], [-math.cos(ang), -math.sin(ang), 0], [0, 0, 1.]]).T       # across, towards the middle, up
        if np.linalg.det(A) < 0:
            A[:, 0] *= -1
        block(M, (-w/2, -.18, 0), (w/2, d, z1-z0), R, tone_, show="nsewt" if z0 < UP+.5 else "nsewtb", mat=OLD, turn=(A, np.array([*c, z0])+A @ np.array([0, (d-.18)/2, (z1-z0)/2])), chip=.35, wear=.03)
    for i in range(SIDES):
        ang = (i+.5)*math.tau/SIDES
        c = C[i]
        z = UP
        for w, d, h in ((.62, .34, .16), (.52, .28, .14), (.40, .20, .62), (.40, .20, .60), (.40, .20, .36), (.52, .27, .13), (.64, .34, .15)):
            set_(ang, c, w, d, z, z+h-.008, np.array([1., .98, .94])*R.uniform(.78, 1.04))
            z += h
    for i in range(SIDES):
        if i in (SIDES-1, SIDES//2-1):
            continue
        p, q = C[i+1], C[i]
        m = (p+q)/2
        n = unit(np.array([x, y])-m)
        t = unit(q-p)
        o, T, U, N_ = np.array([*(m+n*.012), UP+1.18]), np.array([*t, 0]), np.array([0, 0, 1.]), np.array([*n, 0])
        k = 16
        a = np.linspace(0, math.tau, k+1)
        gone = i == 3        # one has been levered out, and its bed is bare
        prof = [(.50, -.02), (.47, .07), (.37, .08), (.345, .02), (.30, .02)]+([(.27, .005), (.10, -.004), (0., -.004)] if gone else [(.27, .085), (.10, .13), (0., .135)])
        G = np.array([o+T*(np.cos(a)*u)[:, None]*1.02+U*(np.sin(a)*u)[:, None]*.92+N_*v for u, v in prof])
        col = np.array([.55, 1.02, 1.05, .45, .45, 1.0, 1.06, 1.06])[:, None, None]*np.array([1., .98, .93])*R.uniform(.85, 1.)
        UV = np.stack(np.broadcast_arrays((T[None, None]*G).sum(-1)/3+R.random(), G[..., 2]/3), -1)
        up = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ N_ > 0
        col = col*np.ones(G.shape)
        M.grid(OLD, G[:6], UV[:6], col[:6]*([[[1.]]]*5+[[[.45 if gone else 1.]]]), flip=not up)
        M.grid(OLD if gone else STONE, G[5:], UV[5:], col[5:]*(.40 if gone else np.array([1., .80, .46])*R.uniform(.72, .95)), flip=not up)       # the ball is let in, of a yellow stone the walls have none of
        for s in range(9):       # a course of square studs under the first ring
            e = o+T*(s-4)*.158*np.linalg.norm(p-q)/1.86+U*1.0
            block(M, e+(-.05, -.05, -.055), e+(.05, .05, .055), R, np.array([1., .98, .94])*R.uniform(.7, 1.05), show="nsewtb", mat=OLD, turn=(np.stack([T, -N_, U], 1) if np.linalg.det(np.stack([T, -N_, U], 1)) > 0 else np.stack([-T, -N_, U], 1), e), wear=0) if R.random() > .1 else None
        if gone:
            continue
        s = [o+U*dz+T*dx+N_*.137 for dx, dz in ((0, -.20), (.035, 0), (0, .20), (-.035, 0))]       # its slit
        M.quad(OLD, *(s if np.cross(s[1]-s[0], s[2]-s[0]) @ N_ > 0 else s[::-1]), None, .22)


def lay_floor(M, R):
    """The chamber's floor: rings of wedge stones round the eye's block."""
    x, y, r = CH
    for r0, r1, n in ((0.55, 1.45, 8), (1.45, 2.5, 12), (2.5, 3.75, 16)):
        o = R.random()
        for i in range(n):
            a, b = (i+o)*math.tau/n+.012, (i+1+o)*math.tau/n-.012
            g = R.uniform(.82, 1.06)
            z = UP+R.gauss(0, .008)
            P = [np.array([x+q*math.cos(t), y+q*math.sin(t), z]) for q, t in ((r0+.02, a), (r1-.02, a), (r1-.02, b), (r0+.02, b))]
            M.quad(OLD, *P, None, np.array([1., .98, .93])*g*.95)
            for j in (0, 1, 2):
                u, v = P[j], P[j+1]
                k = np.array([0, 0, .035])
                M.quad(OLD, v-k, u-k, u, v, None, .4)
    M.poly(OLD, [(x+3.8*math.cos(t), y+3.8*math.sin(t), UP-.012) for t in np.arange(16)*math.tau/16], None, .22)


# ---------------------------------------------------------------- what stands in it: (piece, (x, y, z), turn)
def figures_at():
    out, bx, by = [], *BLOCK
    for side, xs in ((HY[1]-.98, (-15.2, -17.2, -19.0, -23.4, -25.3, -27.1)), (HY[0]+.98, (-15.4, -17.7, -20.0, -22.3, -24.7, -27.1))):
        for i, x in enumerate(xs):
            out.append((f"HallSleeper{'ABCABA'[(i*2+(side < 0)) % 6]}", (x, side, FLOOR+BENCH[0]), math.atan2(by-side, bx-x)-math.pi/2))
    return out


def placed():
    cx = CELL[0]
    return figures_at()+[("HallLintel1", (HX[1]-.07, AXIS, DOOR[1]-.004), math.pi/2), ("HallLintel2", (HX[0]+.07, AXIS, DOOR[1]-.004), -math.pi/2), ("HallLintel3", (cx, HY[1]-.07, HEAD-.004), math.pi),
                         ("HallBlock", (*BLOCK, FLOOR), .03), ("HallEyeBlock", (*CH[:2], UP), .5), ("HallLid", LID, 0.), ("ArchDoor", (-.6, .13, FLOOR), 0.)]


ROOMS = dict(HallPassage=passage, HallNave=nave, HallCell=cell, HallChamber=chamber)


if __name__ == "__main__":
    for k in sys.argv[1:] or ROOMS:
        print(k, ROOMS[k]()[0].count)
