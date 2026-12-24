"""The inside of the Pale Harvest: the great hold, a broken bulkhead, and the after hold where the captain put his strongbox.

Drawn from the same lines as her outside (form.py). Metres in the ship's frame until `heel` lays all of it over: the water
that got in lies level along her low side. The crop is part of the room: it was stowed in her and grew into her.
"""
import math
import numpy as np
from lite import craft, mesh
from lite.mesh import Mesh
from form import *
from cargo import HULL, IN, IRON, SACK, cell, heap, sack, shoots
from ship import BURST, leafplane, tapered
TOP = lambda x: float(deck(x))-.16          # the underside of the deck planks
BOW, STERN = 12.2, -12.6
XI = np.r_[np.linspace(STERN, BULK, 6), np.linspace(BULK, 10.4, 15)[1:], 11.3, BOW]
RIBS = np.arange(-12.0, 12.1, 1.2)
DEEP = 2.0                                   # and this far in from her side
LAND = 2.0                                   # the landing inside the door stands this high over the floor
inner = lambda x, z, s, off=0.: skin(x, z, s, -THICK-off)
wide = lambda x, z, off=0.: float(abs(inner(x, z, 1, off)[1]))
wet = lambda x, y, z: z*math.cos(HEEL)-y*math.sin(HEEL)          # height once she is laid over


def door_hole(s, x, z): return s < 0 and abs(x-DOOR['x']) < DOOR['wide']/2+.02 and DOOR['sill'] < z < DOOR['sill']+DOOR['high']


def lining(k0, k1):
    """Ceiling planks between two stations of XI, both sides, the floor and the deck over it."""
    m = Mesh(); X = XI[k0:k1+1]; n = 21
    if X[0] < DOOR['x'] < X[-1]: X = np.unique(np.r_[X[np.abs(X-DOOR['x']) > .95], DOOR['x']-.76, DOOR['x']+.76])
    for s in (-1, 1):
        for j in range(n):
            g = np.random.default_rng([s+2, j, 7]); row = f'board{int(g.integers(4))}'; u0 = g.random(); tone = g.uniform(.72, 1.05); va, vb = IN.v(row, .985), IN.v(row, .015)
            for a, b in zip(X, X[1:]):
                za, zb = [np.linspace(FLOOR-.12, TOP(q)+.02, n+1) for q in (a, b)]
                cuts = [(0, 1)]
                if s < 0 and abs((a+b)/2-DOOR['x']) < .1:          # the wall stops at the door's edges, wherever the board lies
                    l, h = za[j], za[j+1]; cuts = [(max(0, (u-l)/(h-l)), min(1, (v-l)/(h-l))) for u, v in ((l, min(h, DOOR['sill'])), (max(l, DOOR['sill']+DOOR['high']), h)) if v-u > .005]
                for c0, c1 in cuts:
                    p = [inner(q, zz[j]+(zz[j+1]-zz[j])*c, s) for q, zz, c in ((a, za, c0), (b, zb, c0), (b, zb, c1), (a, za, c1))]; N = [-(skin(q, zz[j], s, 1.)-skin(q, zz[j], s)) for q, zz in ((a, za), (b, zb), (b, zb), (a, za))]
                    v = [va+(vb-va)*c for c in (c0, c0, c1, c1)]; craft._quad(m, 'lining', p, [(u0+q/2, w) for q, w in zip((a, b, b, a), v)], tone, N)
        for a, b in zip(X, X[1:]):          # what stops a person: three blocks up the round of her side
            zs = [FLOOR-.3, 2.1, 3.7, 6.6]
            for z0, z1 in zip(zs, zs[1:]):
                if s < 0 and abs((a+b)/2-DOOR['x']) < .1:
                    for u, v in ((z0, min(z1, DOOR['sill'])), (max(z0, DOOR['sill']+DOOR['high']), z1)):
                        if v-u > .05: m.hull([inner(q, z, s, d) for q in (a, b) for z in (u, v) for d in (0, -.25)])
                    continue
                m.hull([inner(q, z, s, d) for q in (a, b) for z in (z0, z1) for d in (0, -.25)])
    W = lambda x: wide(x, FLOOR)+.03
    for name, hi, row0, flip in (('floor', lambda x: FLOOR, 5, 1), ('deck', lambda x: TOP(x), 9, -1)):
        w = (lambda x: wide(x, FLOOR)+.03) if name == 'floor' else (lambda x: wide(x, TOP(x))+.05)
        for j in range(-17, 17):
            y0, y1 = j*.28, (j+1)*.28; g = np.random.default_rng([j+50, row0]); row = f'board{int(g.integers(4))}'; u0 = g.random(); tone = g.uniform(.72, 1.02)
            for a, b in zip(X, X[1:]):
                q = [(a, np.clip(y0, -w(a), w(a))), (b, np.clip(y0, -w(b), w(b))), (b, np.clip(y1, -w(b), w(b))), (a, np.clip(y1, -w(a), w(a)))]
                if abs(q[0][1]-q[3][1])+abs(q[1][1]-q[2][1]) < .02: continue
                P = [(x, y, hi(x)) for x, y in q]; U = [(u0+x/2, IN.v(row, .02+.96*(y-y0)/.28)) for x, y in q]; m.quad('lining', *(P if flip > 0 else P[::-1]), U if flip > 0 else U[::-1], tone)
        for a, b in zip(X, X[1:]): m.hull([(x, y, hi(x)+d) for x in (a, b) for y in (-w(x), w(x)) for d in ((0, -.3) if flip > 0 else (0, .3))])
    return m


def bones(x0, x1):
    """Ribs, deck beams, hanging knees, stringers, and the posts down her middle."""
    m = Mesh()
    for x in RIBS[(RIBS >= x0) & (RIBS < x1)]:
        for s in (-1, 1):
            if s < 0 and abs(x-DOOR['x']) < 1.0: zs = [np.linspace(FLOOR, DOOR['sill']-.3, 5)]
            else: zs = [np.linspace(FLOOR, TOP(x), 9)]
            for z in zs: craft.bent(m, [inner(x, q, s, .08) for q in z], .24, .20, IN, 'beam0', arris=.015, seed=int(x*10))
            if len(zs[0]) == 9:          # the knee that ties rib to beam
                w = wide(x, TOP(x)-.2); craft.bent(m, [(x+.02, s*(wide(x, TOP(x)-1.15)-.18), TOP(x)-1.15), (x+.02, s*(w-.42), TOP(x)-.72), (x+.02, s*(w-1.05), TOP(x)-.34)], .17, .20, IN, 'beam1', arris=.015)
        w = wide(x, TOP(x)-.15); craft.member(m, (x, -w, TOP(x)-.15), (x, w, TOP(x)-.15), .26, .30, IN, 'beam1', arris=.018, ends=(False, False), seed=int(x*7))
    for x in [q for q in (-9.6, -3.6, -1.2, 1.2, 3.6, 6.0, 9.6) if x0 <= q < x1]:
        craft.member(m, (x, 0, FLOOR), (x, 0, TOP(x)-.62), .27, .27, IN, 'beam0', up=(1, 0, 0), arris=.022, seed=int(x*3)); m.solid((x, 0, 3.2), (.3, .3, 4.6))
        craft.member(m, (x, 0, FLOOR), (x, 0, FLOOR+.11), .46, .46, IN, 'beam1', up=(1, 0, 0), arris=.02); craft.hoop(m, (x, 0, TOP(x)-.78), (0, 0, 1), .27, .27, .07, IRON, 'bar', up=(1, 0, 0))
    a, b = max(x0, STERN), min(x1, BOW)
    craft.bent(m, [(x, 0, TOP(x)-.46) for x in np.linspace(a, b, 5)], .26, .30, IN, 'beam0', arris=.02)
    for s in (-1, 1):
        for z in (1.9, 3.9):
            X = [x for x in np.linspace(a, b, 8) if not (s < 0 and abs(x-DOOR['x']) < 1.05)]; run = []
            for x in np.linspace(a, b, 15):
                if s < 0 and abs(x-DOOR['x']) < 1.05:
                    if len(run) > 1: craft.bent(m, run, .10, .26, IN, 'beam1', arris=.012)
                    run = []
                else: run.append(inner(x, z, s, .20))
            if len(run) > 1: craft.bent(m, run, .10, .26, IN, 'beam1', arris=.012)
    return m


def ends():
    """The bow and stern timbers that close the room, and the bulkhead, its door long gone and boards torn out of it."""
    m = Mesh()
    for x, d, lo in ((STERN, 1, FLOOR), (BOW, -1, FLOOR)):
        T = TOP(x)
        for i, y in enumerate(np.arange(-4.2, 4.2, .42)):
            Y = y+.21; zs = np.linspace(lo-.1, T+.1, 12); ok = [z for z in zs if wide(x, z) > abs(Y)-.21]
            if len(ok) > 1: craft.member(m, (x, Y, min(ok)-.35), (x, Y, max(ok)+.1), .415, .08, IN, f'board{i % 4}', up=(1, 0, 0), arris=.005, seed=i)
        for z in (1.9, 3.9): w = wide(x, z); craft.member(m, (x+d*.10, -w, z), (x+d*.10, w, z), .18, .24, IN, 'beam1', arris=.015)
        m.solid((x-d*.12, 0, 3.3), (.3, 9, 5.6))
    x = BULK; T = TOP(x); g = np.random.default_rng(3); gap = lambda y: -1.05 < y < .55
    for i, y in enumerate(np.arange(-4.2, 4.2, .30)):
        Y = y+.15; zs = np.linspace(FLOOR, T, 14); ok = [z for z in zs if wide(x, z) > abs(Y)-.12]
        if len(ok) < 2: continue
        lo, hi = min(ok), T
        if gap(Y): lo = 3.15+g.uniform(0, .5)
        elif i in (6, 17, 18): lo = FLOOR+g.uniform(1.0, 2.0)
        elif i == 20: hi = 3.4
        craft.member(m, (x+g.normal(0, .012), Y, lo-.05), (x, Y, hi), .292, .06, IN, f'board{i % 4}', up=(1, 0, 0), arris=.005, seed=i+60)
    for z in (2.0, 3.35): w = wide(x, z)-.1; [craft.member(m, (x+.09, p, z), (x+.09, q, z), .12, .22, IN, 'beam1', arris=.012) for p, q in (((-w, -1.05), (.55, w)) if z < 3 else ((-w, w),))]
    for y in (-1.12, .62): craft.member(m, (x, y, FLOOR), (x, y, 3.4), .16, .20, IN, 'beam0', up=(1, 0, 0), arris=.014)
    for y0, y1 in ((-4.2, -1.05), (.55, 4.2)): m.solid((x, (y0+y1)/2, 3.4), (.2, y1-y0, 5.2))
    m.solid((x, -.25, 4.7), (.2, 1.6, 2.6))
    return m


def landing():
    """The stage inside her port and the steep stair from it, forward to aft along the wall, with a rail."""
    m = Mesh(); X = DOOR['x']; z = FLOOR+LAND; w = wide(X, z)+.05; y1 = -w+DEEP; n = 7
    for i in range(n): y = -w+(i+.5)*DEEP/n; craft.member(m, (X-1.05, y, z-.03), (X+1.05, y, z-.03), DEEP/n-.008, .06, IN, f'board{i % 4}', arris=.005, seed=i)
    m.hull([(x, y, h) for x in (X-1.05, X+1.05) for y in (-w-.3, y1) for h in (z-.2, z)])
    for x in (X-.98, X+.98): craft.member(m, (x, y1-.09, FLOOR), (x, y1-.09, z+(.95 if x > X else .95)), .15, .15, IN, 'beam0', up=(1, 0, 0), arris=.012); craft.member(m, (x, -w, z-.15), (x, y1, z-.15), .14, .18, IN, 'beam1', arris=.012)
    craft.member(m, (X-1.05, y1-.09, z-.15), (X+1.05, y1-.09, z-.15), .10, .18, IN, 'beam1', arris=.012); craft.member(m, (X-.98, y1-.09, z+.92), (X+.98, y1-.09, z+.92), .10, .09, IN, 'edge', arris=.01); m.solid((X, y1-.09, z+.5), (2.1, .1, 1.0))
    craft.member(m, (X+.98, y1-.09, z+.92), (X+.98, -w+.2, z+.92), .10, .09, IN, 'edge', arris=.01); m.solid((X+1.02, -w+DEEP/2, z+.5), (.1, DEEP, 1.))
    k = 9; rise = LAND/k; go = .29          # nine treads down, aft of the landing
    ys = (y1-1.30, y1-.12)
    for i in range(k-1): h = z-(i+1)*rise; x = X-1.05-(i+.5)*go; craft.member(m, (x, ys[0], h-.03), (x, ys[1], h-.03), .31, .055, IN, f'board{i % 4}', arris=.006, seed=i)
    for y in ys: craft.member(m, (X-1.05, y, z-.16), (X-1.05-(k-1)*go-.1, y, FLOOR+.10), .07, .28, IN, 'beam1', arris=.01)
    m.hull([(X-1.05, y, h) for y in ys for h in (z, z-.25)]+[(X-1.05-k*go, y, h) for y in ys for h in (FLOOR, FLOOR-.2)])
    craft.member(m, (X-1.05-(k-1)*go, ys[1], FLOOR), (X-1.05-(k-1)*go, ys[1], FLOOR+1.05), .11, .11, IN, 'beam0', up=(1, 0, 0), arris=.01); craft.member(m, (X-1.0, ys[1], z+.92), (X-1.05-(k-1)*go, ys[1], FLOOR+1.02), .08, .09, IN, 'edge', arris=.01)
    p = lambda a, h, o=0.: leafplane(a, h)+[0, o, 0]          # the port's own depth: jambs, sill and head run out to the lid
    b = DOOR['wide']/2; s = DOOR['sill']; h = s+DOOR['high']; yi = -w+.1
    for q in ([p(-b, s), p(b, s)], [p(b, h), p(-b, h)], [p(-b, h), p(-b, s)], [p(b, s), p(b, h)]): (u0, v0) = q; craft._quad(m, 'lining', [u0, v0, [v0[0], yi, v0[2]], [u0[0], yi, u0[2]]], [(0, IN.v('beam0', 0)), (.8, IN.v('beam0', 0)), (.8, IN.v('beam0', 1)), (0, IN.v('beam0', 1))], .6, [np.array([X, 0, (s+h)/2])-(np.array(u0)+v0)/2*[1, 0, 1]]*4)
    m.hull([(X+a, y, q) for a in (-b, b) for y in (float(p(0, s)[1]), yi) for q in (s-.2, s-.0)])
    for a in (-1, 1): m.hull([(X+a*b+a*o, y, q) for o in (0, .2) for y in (float(p(0, s)[1]), yi) for q in (s, h)])
    return m


# Her stowage. (x, y, along x, sacks long, sacks wide, high, ragged): rows down her middle and along her sides, an aisle each side.
MID = [(4.55, 0, 2, 3, 1.15, .1), (2.4, 0, 2, 3, 3.6, .34), (-2.4, 0, 2, 3, 1.25, .25), (-4.4, 0, 2, 2, 2.3, .4)]
SIDE = [(-1, .25, 3, 2, 2.6, .45), (-1, -2.05, 2, 2, 1.7, .4), (-1, -4.45, 2, 2, 3.0, .35), (1, 7.6, 3, 2, 2.4, .5), (1, 4.2, 2, 2, 1.35, .3), (1, 1.4, 3, 2, 3.6, .35), (1, -2.4, 2, 2, 1.5, .4), (1, -4.9, 2, 2, 2.9, .4)]
AFT = [(-8.55, .25, 2, 2, 1.15, .1), (-10.9, 1.75, 2, 1, 2.0, .4), (-7.2, -2.15, 2, 1, 1.6, .4)]
BLOCKS = []


JOBS = [(x, y, a, b, h, r) for x, y, a, b, h, r in MID+AFT]+[(x, s*(wide(x, FLOOR)-.36), a, b, h, r) for s, x, a, b, h, r in SIDE]
ROLLED = [(1.05, .75, 1.1), (1.9, -2.7, .3), (-3.3, -1.7, 2.0), (6.0, 1.5, .5), (-1.4, 2.2, 1.2), (-7.0, .9, .4), (-10.0, -1.6, 1.9), (9.0, .6, .9), (10.2, -.9, 2.4)]


def stack(i):
    """One stack of sacks as one model, and the block that stops a person."""
    m = Mesh(); inside = lambda X, Y, z: abs(Y)+.22 < wide(X, z+.13); x, y, a, b, h, r = JOBS[i]
    q = heap(m, x, y, 0., b, a, min(h, TOP(x)-.35-FLOOR), 400+i, FLOOR, r, wall=inside, fine=h < 2.); (cx, cy, cz), (w, d, t), _ = q; BLOCKS.append(q); k = .12
    m.hull([(cx+u*(w/2-e), cy+v*(d/2-e), z) for z, e in ((FLOOR, .02), (FLOOR+t*.75, .06), (FLOOR+t*.98, k*2)) for u in (-1, 1) for v in (-1, 1)]); return m


def strewn(x0, x1):
    """Sacks that rolled off, those that stop the sprung seams, and what grows down from the beams."""
    m = Mesh(); g = np.random.default_rng(int(77+x0*3))
    for x, y, t in ROLLED:
        if x0 <= x < x1:
            e, f, s, up = sack(m, (x, y, FLOOR), t, seed=int(g.integers(1 << 30)), col=.95); m.hull([np.array([x, y, FLOOR])+f*a*.36+s*b*.2+up*c for a in (-1, 1) for b in (-1, 1) for c in (0, .24)])
            for o in (-1, 1): shoots(m, np.array([x, y, FLOOR+.24])+s*o*.2, s*o, .5, .25, int(g.integers(1 << 30)))
    for s, bx0, bx1, z0, z1 in BURST:
        if not x0 <= (bx0+bx1)/2 < x1: continue
        for x in np.arange(bx0+.2, bx1, .55):
            for z in np.arange(z0-.05, z1-.1, .27):
                q = inner(x, z, s, -.10); sack(m, q-[0, 0, .1], math.pi/2+g.normal(0, .2), size=(.8, .6, .34), seed=int(g.integers(1 << 30)), col=.8, fine=False)
                if g.random() < .6: shoots(m, q+[0, -s*.32, .14], (0, -s, 0), .5, g.uniform(.4, .9), int(g.integers(1 << 30)))
    for x in RIBS[(RIBS >= x0) & (RIBS < x1)]:
        for y in (-1.9, -.9, 1.0, 2.1):
            if g.random() < .5: shoots(m, (x, y+g.normal(0, .2), TOP(x)-.31), (g.choice([-1, 1]), .01, 0), .5, g.uniform(.4, .9), int(g.integers(1 << 30)))
    return m


GLEAMS = []


def gleam():
    """Where the deck and her high side have opened a finger's breadth, the sea shows: thin green slits of light."""
    m = Mesh(); g = np.random.default_rng(21); GLEAMS.clear()
    for x, y, l in ((8.2, -1.2, .9), (5.3, .9, 1.1), (3.1, -1.5, .8), (.6, 1.3, 1.2), (-1.8, -1.1, 1.), (-4.9, .7, .8), (-7.7, -.8, 1.), (-11.3, -.35, 1.1), (-10.2, 1.2, .7)):
        z = TOP(x+l/2)-.012; m.quad('gleam', (x, y+.022, z), (x+l, y+.022, TOP(x+l)-.012), (x+l, y-.022, TOP(x+l)-.012), (x, y-.022, TOP(x)-.012), [(0, 0), (1, 0), (1, 1), (0, 1)], 1.); GLEAMS.append((x+l/2, y, z-.5))
    for x, z, l in ((4.4, 4.45, .8), (-2.8, 4.7, .9), (-8.8, 4.3, .8)):
        P = [inner(x, z, -1, .012), inner(x+l, z, -1, .012), inner(x+l, z+.035, -1, .012), inner(x, z+.035, -1, .012)]; craft._quad(m, 'gleam', P, [(0, 0), (1, 0), (1, 1), (0, 1)], 1., [np.array([0, 1., 0])]*4); GLEAMS.append((x+l/2, float(P[0][1])+.6, z))
    return m


def pieces():
    n = len(XI)-1; r = dict(ShellAft=lining(0, 5), ShellMid=lining(5, 13), ShellFore=lining(13, n), RibsAft=bones(STERN, BULK), RibsMid=bones(BULK, 3.), RibsFore=bones(3., BOW), Ends=ends(), Landing=landing())
    BLOCKS.clear(); r.update({f'Stack{i+1:02d}': stack(i) for i in range(len(JOBS))}); r.update(StrewnAft=strewn(STERN, BULK), StrewnMid=strewn(BULK, 2.), StrewnFore=strewn(2., BOW), Gleam=gleam()); return r
