"""The stone waiting for a ship: square piles, each of one size of block, every pile its own height.

A pile is a shell of blocks round a dark core. Two courses, then hewn bearers right through it, so a sling can be passed
under the next lift: their ends stand out of every face and mark the piles from far off. The top course is never full.
Tried first for the blocks: Skyrim's stone blocks and Tsonac's yard stones, all single loose ones with no pile among them.
"""
import math

import numpy as np

from stock import CARVE, RUBBLE, SLAB, TRIM, WOOD, beam, block, craft, mesh, rand, tone

# name: blocks a side, one block's length, its height, courses, how much of the last course is gone, a stair or not
PILES = dict(
    Great=dict(n=4, a=1.72, h=1.22, courses=8, gone=.45),      # 10.6 m
    Tall=dict(n=5, a=1.38, h=.98, courses=12, gone=.35),       # 12.9 m
    Middle=dict(n=5, a=1.38, h=.98, courses=7, gone=.55),      # 7.4 m
    Small=dict(n=6, a=1.14, h=.74, courses=11, gone=.5),       # 8.8 m
    Low=dict(n=5, a=1.38, h=.98, courses=5, gone=.6),          # 5.3 m
    Tally=dict(n=6, a=1.14, h=.74, courses=8, gone=0, stair=True))
GAP, BEARER, DEEP = .035, .11, .35
MARKS = [(.525, .80, .19, .17), (.735, .80, .19, .17), (.565, .32, .16, .20)]       # rings, a fret and a sun: cells of the carving sheet, from its top


def pile(name, n, a, h, courses, gone, stair=False):
    M, R = mesh.Mesh(), rand("ysan "+name)
    w, z = n*a/2, -DEEP
    every = 2 if h > .8 else 3
    top = np.zeros((n, n))
    for k in range(courses):
        last = k == courses-1
        if k and k % every == 0:
            for i in range(3 if a > 1.5 else 4):       # the bearers, laid across the pile, turn about
                q = -w+w*2*(i+.5)/(3 if a > 1.5 else 4)+R.uniform(-.1, .1)
                e = [w+R.uniform(.05, .28), w+R.uniform(.05, .28)]
                p0, p1 = ((q, -e[0]), (q, e[1])) if (k//every) % 2 else ((-e[0], q), (e[1], q))
                beam(M, (*p0, z+BEARER/2), (*p1, z+BEARER/2), .15, BEARER, R, arris=0)
            z += BEARER
        shift = R.uniform(-.03, .03, ), R.uniform(-.03, .03)
        cx, cy = R.choice([(-1, -1), (1, -1), (1, 1), (-1, 1)])       # the last course is being taken from one corner
        for i in range(n):
            for j in range(n):
                edge = i in (0, n-1) or j in (0, n-1)
                near = (cx*(i-(n-1)/2)+cy*(j-(n-1)/2))/(n-1)
                if last and gone and near > 1-2*gone+R.uniform(-.12, .12):
                    continue
                under = k == courses-2 and gone
                if not (edge or last or under):
                    continue
                x0, y0 = -w+i*a+shift[0], -w+j*a+shift[1]
                j1, j2 = R.uniform(0, .035), R.uniform(0, .035)       # none sits quite true
                lo = (x0+GAP/2+(j1 if i == 0 else 0), y0+GAP/2+(j2 if j == 0 else 0), z)
                hi = (x0+a-GAP/2-(j2 if i == n-1 else 0), y0+a-GAP/2-(j1 if j == n-1 else 0), z+h+R.uniform(-.012, 0))
                if last or (under and not edge):
                    show = "nsewt" if last else "t"
                else:
                    show = ("w" if i == 0 else "")+("e" if i == n-1 else "")+("s" if j == 0 else "")+("n" if j == n-1 else "")+("t" if under else "")
                c = tone(R)*(.80 if k == 0 else 1.)
                block(M, lo, hi, R, c, show=show)
                top[i, j] = z+h
                if not last and R.random() < (.07 if k in (1, 2) else .02):       # the tally: a mark in paint on a block's face
                    side = R.choice([s for s in show if s in "nsew"] or ["-"])
                    if side != "-":
                        mark(M, lo, hi, side, R)
        z += h
    # the dark heart of the pile, seen only between the stones
    core, zt = w-.24, z-(h if gone else 0)-.05
    M.box(RUBBLE, (0, 0, -DEEP), (2*core, 2*core, zt+DEEP), col=.30, skip="tb")
    full = z-(h if gone else 0)
    M.solid((0, 0, (full-DEEP)/2), (2*w, 2*w, full+DEEP))
    if gone:
        for i in range(n):
            run = [j for j in range(n) if top[i, j] > full+.1]
            for j0 in run:
                if j0-1 in run:
                    continue
                j1 = j0
                while j1+1 in run:
                    j1 += 1
                M.solid((-w+(i+.5)*a, -w+(j0+j1+1)/2*a, full+h/2), (a, (j1-j0+1)*a, h))
    if stair:
        flight(M, w, full, R)
    shade(M, w, z)
    return M


def mark(M, lo, hi, side, R):
    s = min(hi[2]-lo[2], .9)*.62
    x, y, z = [(p+q)/2 for p, q in zip(lo, hi)]
    n, t = dict(s=((0, -1), (1, 0)), n=((0, 1), (-1, 0)), e=((1, 0), (0, 1)), w=((-1, 0), (0, -1)))[side]
    o = (hi[0]-lo[0])/2+.004 if n[0] else (hi[1]-lo[1])/2+.004
    c = np.array([x+n[0]*o, y+n[1]*o, z])
    t = np.array([*t, 0])*s/2
    u = np.array([0, 0, s/2])
    q = R.choice(MARKS)
    U0, V0, U1, V1 = q[0], 1-q[1]-q[3], q[0]+q[2], 1-q[1]
    M.quad(CARVE, c-t-u, c+t-u, c+t+u, c-t+u, [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], .92)


def flight(M, w, top, R):
    """The tallyman's stair: long half blocks up two sides, a landing at the corner, onto the top of the pile."""
    wide, rise, run = 1.25, .32, .56
    half = top/2
    n = round(half/rise)
    rise = half/n
    x0 = w-n*run-wide+.1
    for k in range(n):       # along the south side, going east
        x = x0+k*run
        block(M, (x, -w-wide, -.35), (x+run+.06, -w-.02, (k+1)*rise), R, tone(R), show="swt")
    M.hull([(x0-.3, y, z) for y in (-w-wide, -w) for z in (-.35, .02)]+[(x0+n*run, y, z) for y in (-w-wide, -w) for z in (-.35, half)])
    x = x0+n*run
    zz = -.35
    while zz < half-.05:       # the landing's pier
        z1 = min(zz+.74, half)
        block(M, (x, -w-wide, zz), (w+wide, -w, z1), R, tone(R), show="set" if z1 == half else "se")
        zz = z1
    M.solid(((x+w+wide)/2, -w-wide/2, (half-.35)/2), (w+wide-x, wide, half+.35))
    for k in range(n):       # up the east side, going north
        y = -w+k*run
        z1 = half+(k+1)*rise
        if k == 0:
            block(M, (w+.02, y, -.35), (w+wide, y+run+.06, z1), R, tone(R), show="set")
        else:
            block(M, (w+.02, y, z1-1.1 if k > 3 else -.35), (w+wide, y+run+.06, z1), R, tone(R), show="set")
            if k > 3:
                block(M, (w+.02, y, -.35), (w+wide, y+run+.06, z1-1.1), R, tone(R), show="e"+("n" if k == n-1 else ""))
    yn = -w+n*run
    block(M, (w+.02, yn, -.35), (w+wide, yn+1.2, top), R, tone(R), show="ent")
    M.hull([(xx, -w, z) for xx in (w, w+wide) for z in (-.35, half)]+[(xx, yn, z) for xx in (w, w+wide) for z in (-.35, top)])
    M.solid((w+wide/2, yn+.6, (top-.35)/2), (wide, 1.2, top+.35))


def shade(M, w, top):
    def f(P, N):
        k = np.interp(P[:, 2], [-.2, .5, 1.8], [.60, .86, 1.])
        out = np.maximum(abs(P[:, 0]), abs(P[:, 1]))
        k = k*np.where(out < w-.045, .72, 1.)
        g = np.clip((1.1-P[:, 2])/1.3, 0, 1)[:, None]       # a green foot, where the damp climbs
        streak = (.5+.5*np.sin(P[:, 0]*5.1+3*np.sin(P[:, 1]*2.3)))[:, None]
        damp = np.array([.80, .92, .66])
        return k[:, None]*(1-g*streak*.7*(1-damp))
    M.shade(f)


def lintel():
    """A finished lintel for a Thorn door, on its sledge and rollers. The carving is Tsonac's own band."""
    M, R = mesh.Mesh(), rand("ysan lintel")
    for y in (-.45, .45):
        beam(M, (-1.7, y, .30), (1.7, y, .30), .16, .20, R)
        beam(M, (1.7, y, .30), (2.15, y, .46), .15, .18, R)
    for x in (-1.3, 0, 1.3):
        beam(M, (x, -.6, .45), (x, .6, .45), .16, .10, R)
    for x in (-1.1, -.2, .8):
        craft.turned(M, (x, -.8, .10), (0, 1, 0), [(0, .10), (1.6, .10)], WOOD, "b2", sides=8)
    z0, z1 = .50, 1.06
    block(M, (-1.45, -.30, z0), (1.45, .30, z1), R, np.array([1., .97, .92]), show="nsewt")
    v1, v0 = 1-.005, 1-.135       # the top band of the trim sheet: the wave
    for s in (-1, 1):
        y = s*.306
        P = [(-1.38*s*-1, y, z0+.07), (1.38*s*-1, y, z0+.07), (1.38*s*-1, y, z1-.07), (-1.38*s*-1, y, z1-.07)]
        M.quad(TRIM, *P, [(0, v0), (.76, v0), (.76, v1), (0, v1)], .97)
    M.solid((0, 0, .53), (3.4, 1.3, 1.06))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .5, 1.], [.62, .85, 1.]))
    return M


def timbers():
    """Hewn jungle timber for Thorn, in layers with sticks between."""
    M, R = mesh.Mesh(), rand("ysan timbers")
    z = .02
    for k, n in enumerate((8, 8, 7, 5)):
        for x in (-2.4, 0, 2.4):
            beam(M, (x, -1.9, z+.05), (x, 1.9, z+.05), .10, .10, R, arris=0)
        z += .10
        for i in range(n):
            y = -1.75+i*.46+R.uniform(-.02, .02)+.2*(k == 2)
            d = R.uniform(-.35, .35)
            beam(M, (-3.3+d, y, z+.21), (3.3+d, y, z+.21), .40, .42, R, col=R.uniform(.72, 1.))
        z += .42
    for k, (h0, h1, w) in enumerate(((0, 1.06, 3.75), (1.06, 1.58, 3.2), (1.58, 2.1, 2.3))):
        M.solid((0, -.15*k, (h0+h1)/2), (6.8, w, h1-h0))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .5, 1.6], [.55, .82, 1.]))
    return M


def pieces():
    out = {"Pile"+k: pile(k, **v) for k, v in PILES.items()}
    out["Lintel"], out["Timbers"] = lintel(), timbers()
    return out
