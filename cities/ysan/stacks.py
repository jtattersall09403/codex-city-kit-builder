"""The stone waiting for its place in the giant: square piles, each of one size of block, every pile its own height.

A pile is a shell of blocks round a dark core. Two courses, then hewn bearers right through it, so a sling can be passed
under the next lift: their ends stand out of every face and mark the piles from far off. The top course is never full. The five sizes are the sizes in the giant's courses.
Tried first for the blocks: Skyrim's stone blocks and Tsonac's yard stones, all single loose ones with no pile among them.
"""
import math

import numpy as np

from stock import ROPE, RUBBLE, SEA, SLAB, STONE, WOOD, beam, block, craft, mesh, rand, spin, tone

# name: blocks a side, one block's length, its height, courses, how much of the last course is gone, a stair or not
PILES = dict(
    Great=dict(n=4, a=1.72, h=1.22, courses=6, gone=.45),
    Middle=dict(n=5, a=1.38, h=.98, courses=6, gone=.55),
    Small=dict(n=6, a=1.14, h=.74, courses=9, gone=.5),
    Low=dict(n=5, a=1.38, h=.98, courses=3, gone=.6),
    Stair=dict(n=6, a=1.14, h=.74, courses=7, gone=0, stair=True))
SLUNG = dict(Great=[(0, .6), (1, -1.4)], Middle=[(3, .4)], Small=[(0, -.9)], Stair=[(3, 1.2)])        # which side, how far along
GAP, BEARER, DEEP = .035, .11, .35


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
        long = {}       # on two faces some blocks are two lengths in one: no course has the joints of the one under it
        if not last and k != courses-2 and not (stair and k == 0):
            for face in range(4):
                q = R.choice((0, 1, 1, 2))
                while q+1 < n-1 or (q+1 == n-1 and q > 0):
                    if q > 0 and q+1 < n-1 and R.random() < .55:
                        u, v = ((q, 0), (q+1, 0)) if face == 0 else ((q, n-1), (q+1, n-1)) if face == 1 else ((0, q), (0, q+1)) if face == 2 else ((n-1, q), (n-1, q+1))
                        long[u], long[v] = v, None
                        q += 1
                    q += 1
        for i in range(n):
            for j in range(n):
                edge = i in (0, n-1) or j in (0, n-1)
                if long.get((i, j), 0) is None:
                    top[i, j] = z+h
                    continue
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
                if (i, j) in long:
                    hi = (hi[0]+a*(long[i, j][0]-i), hi[1]+a*(long[i, j][1]-j), hi[2])
                if last or (under and not edge):
                    show = "nsewt" if last else "t"
                else:
                    show = ("w" if i == 0 else "")+("e" if i == n-1 else "")+("s" if j == 0 else "")+("n" if j == n-1 else "")+("t" if under else "")
                c = tone(R)*(.80 if k == 0 else 1.)*R.choice([(1., 1., 1.), (.74, .72, .68), (.90, .84, .72), (.84, .87, .86), (1., .96, .88)])       # each block out of its own bed of the quarry
                out = R.uniform(-.045, .05) if edge else 0.       # no two stand quite in line
                push = np.array([out*((i == n-1)-(i == 0)), out*((j == n-1)-(j == 0)), 0])
                sea = edge and R.random() < (.22 if k < courses/2 else .07)       # some came up from the bight and have not been dressed again
                mid = (np.array(lo)+hi)/2+push
                yaw = spin(R.gauss(0, .012))
                block(M, lo, hi, R, np.array([.70, .69, .60])*R.uniform(.80, 1.05) if sea else c, show=show, mat=SEA if sea else STONE, chip=.8, turn=(yaw, mid), wear=.05 if sea else .032)
                if not sea and R.random() < (.45 if h > .8 else .20):
                    knobs(M, R, lo, hi, yaw, mid, show, c)
                if last and R.random() < .7:
                    lewis(M, R, lo, hi, yaw, mid, c)
                top[i, j] = z+h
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
    ropes(M, R, w, full, SLUNG.get(name, ()))
    shade(M, w, z)
    return M


def ropes(M, R, w, full, which):
    """A sling left over the edge of a pile where the last lift was made: two falls of rope down the face, a loop at each foot, and the boards that spare the arris."""
    for side, x in which:
        A = spin(side*math.pi/2)
        put = lambda p: A @ np.array(p, float)
        foot = []
        for q in (-.34, .34):
            f = full-R.uniform(1.5, 2.6)
            foot.append(put((x+q*1.1, -w-.13, f)))
            P = [put((x+q*.6, -w+1.1, full+.05)), put((x+q, -w+.25, full+.09)), put((x+q, -w-.09, full+.05)), put((x+q, -w-.14, full-.35)), foot[-1]]
            craft.rope(M, P, .034, ROPE, sides=5, tail=False)
            beam(M, put((x+q-.16, -w-.02, full+.03)), put((x+q+.16, -w-.02, full+.03)), .16, .055, R, arris=0)
        craft.rope(M, craft.sag(*foot, .32, 6), .034, ROPE, sides=5, tail=False)


def knobs(M, R, lo, hi, yaw, mid, show, c):
    """The two bosses left on a face for the sling to catch on; they are dressed off when the stone is set."""
    h = (np.array(hi)-lo)/2
    for s, a, k in (("e", 0, 1), ("w", 0, -1), ("n", 1, 1), ("s", 1, -1)):
        if s not in show:
            continue
        b, z0 = 1-a, h[2]*R.uniform(-.55, .10)
        how = R.random()       # many faces are dressed already; one boss in five was knocked off; some blocks had one in the middle
        for x in () if how < .38 else (R.uniform(-.15, .15),) if how < .52 else (-R.uniform(.30, .58), R.uniform(.30, .58)):
            if R.random() < .2:
                continue
            q, z = x*h[b], z0+R.uniform(-.07, .07)
            def p(u, v, o):
                P = np.zeros(3)
                P[a], P[b], P[2] = k*(h[a]+o), q+u, z+v
                return yaw @ P+mid
            r, t = R.uniform(.085, .11), R.uniform(.05, .085)
            F, B = ([p(u*r*m, v*r*m*.8, o) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for m, o in ((.58, t), (1., -.004)))
            if (k > 0) == (a == 1):
                F, B = F[::-1], B[::-1]
            M.quad(STONE, *F, None, c*1.06)
            for i in range(4):
                j = (i+1) % 4
                M.quad(STONE, B[i], B[j], F[j], F[i], None, c*.88)


def lewis(M, R, lo, hi, yaw, mid, c):
    """The slot in a block's head for the lifting iron."""
    h = (hi[2]-lo[2])/2+.004
    p = lambda x, y, z=0.: yaw @ np.array([x, y, h+z])+mid
    M.quad(STONE, p(-.11, -.035), p(.11, -.035), p(.11, .035), p(-.11, .035), None, c*.22)


def flight(M, w, top, R):
    """The masons' stair: long half blocks up two sides, a landing at the corner, onto the top of the pile."""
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
    """A finished lintel for a Thorn door, on its sledge and rollers. Its carving is squares within squares."""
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
    def boss(s, x, hw, hh, out, col):       # squares within squares, cut and never painted
        p = lambda i, j, k, d: (x+i*s*-1*(hw-k), s*(.30+d), (z0+z1)/2+j*(hh-k))
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        f, b = [p(*c, .02, out) for c in q], [p(*c, 0, -.01) for c in q]
        M.quad(STONE, *f, None, col)
        for i in range(4):
            j = (i+1) % 4
            M.quad(STONE, b[i], b[j], f[j], f[i], None, col*.8)
    for s in (-1, 1):
        for i in range(6):
            x = (i-2.5)*.46
            boss(s, x, .195, .20, .028, 1.)
            boss(s, x, .125, .125, .055, .96)
            boss(s, x, .05, .05, .075, .5)
    M.solid((0, 0, .53), (3.4, 1.3, 1.06))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .5, 1.], [.62, .85, 1.]))
    return M


def timbers():
    """Hewn jungle timber for Thorn, in layers with sticks between: squared trunks of unlike length and thickness, their ends painted with lime against the sun, some still round on one side; the top layer half used."""
    M, R = mesh.Mesh(), rand("ysan timbers")
    z = .02
    for k, n in enumerate((8, 7, 7, 3)):
        for x in (-2.4, 0, 2.4):
            x += R.uniform(-.2, .2)
            craft.turned(M, (x, -1.95+R.uniform(-.15, .1), z+.05), (R.uniform(-.03, .03), 1, 0), [(0, .055), (3.9, .045)], WOOD, "b4", sides=5, col=.8)
        z += .10
        y, top = -1.80+.12*(k % 2), 0.
        for i in range(n):
            w, h = R.uniform(.34, .47), R.uniform(.34, .42)
            a, b = -3.3+R.uniform(-.55, .5), 3.3+R.uniform(-.8, .45)
            t = R.uniform(-.05, .05)
            c = R.uniform(.62, .98)*np.array([1., R.uniform(.92, 1.), R.uniform(.82, 1.)])
            if (k*3+i) % 5 == 2:       # a trunk only half hewn
                craft.turned(M, (a, y+w/2, z+h/2), (1, t*.15, 0), [(0, h*.52), ((b-a)*.5, h*.50), (b-a, h*.42)], WOOD, "b6", sides=8, col=c)
            else:
                craft.member(M, (a, y+w/2, z+h/2), (b, y+w/2+t, z+h/2), w-.03, h, WOOD, f"b{R.randrange(7)}", arris=R.uniform(.02, .05), col=c, seed=R.randrange(999))
            y += w+R.uniform(.02, .07)
            top = max(top, h)
        z += top
    for x, a in ((-1.55, .05), (1.75, -.04)):       # bound down with a rope over all, pegged at its feet
        P = [(x, -2.25, .02), (x+a, -1.98, .9), (x+a, -1.80, 1.52), (x+a*.5, -1.2, 1.98), (x, -.3, 2.02), (x, .4, 1.62), (x-a, 1.75, 1.45), (x-a, 1.95, .8), (x-a, 2.2, .02)]
        craft.rope(M, P, .026, ROPE, sides=5)
        for y in (-2.25, 2.2):
            craft.turned(M, (x, y, -.15), (0, .2 if y > 0 else -.2, 1.), [(0, .04), (.42, .035)], WOOD, "b1", sides=5)
    for k, (h0, h1, w) in enumerate(((0, 1.06, 3.75), (1.06, 1.58, 3.2), (1.58, 2.0, 1.5))):
        M.solid((0, -.15*k-(.9 if k == 2 else 0), (h0+h1)/2), (6.8, w, h1-h0))
    M.shade(lambda P, N: np.interp(P[:, 2], [0, .5, 1.6], [.55, .82, 1.]))
    return M


def pieces():
    out = {"Pile"+k: pile(k, **v) for k, v in PILES.items()}
    out["Lintel"], out["Timbers"] = lintel(), timbers()
    return out
