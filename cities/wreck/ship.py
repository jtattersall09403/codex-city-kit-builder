"""The Pale Harvest as she lies: her hull in two lengths, deck and stern house, the leaning mainmast with its one yard,
the broken foremast fallen against it, and the door in her flank.

Held pieces tried first: Skyrim's Katariah hull and the Icerunner and Brinehammer hulls (northern, and every one a known ship
of the vanilla coast), and Thorn's Saltrice Queen (a slim trader made to float: no underside, no burst seams, no port in
her flank). None is a round-bellied freighter with a loading port.
"""
import math
import numpy as np
from lite import craft, mesh
from lite.mesh import Mesh
from form import *
import form
from cargo import HULL, IRON, SACK, cell, sack, shoots
mesh.TILE.update(hull=2., lining=2., sack=2., iron=.5, growth=1., gleam=1.)
G = np.random.default_rng(8)
XS = np.r_[np.linspace(-H, -9, 6), np.linspace(-7.4, 7.6, 11), np.linspace(9, 12, 4), 12.9, 13.6, H-.02]
CUT = XS[11]                          # the two lengths of the hull meet here
# where the swelling cargo sprang her seams: (side, x0, x1, z0, z1)
BURST = [(-1, .4, 3.0, 3.3, 4.25), (-1, -6.6, -4.4, 3.0, 3.8), (-1, 9.6, 11.0, 3.6, 4.3), (1, -2.6, .6, 3.2, 4.2), (1, 6.0, 8.0, 3.0, 3.8)]


def rows_z(x, n):
    """Strake edges at x: n boards from the keel to the rail, equal round the bilge."""
    z = np.linspace(0, float(deck(x))+RAIL, 60); y = half(x, z); run = np.r_[0, np.cumsum(np.hypot(np.diff(z), np.diff(y)))]
    return np.interp(np.linspace(0, run[-1], n+1), run, z)


def in_burst(side, x, z): return any(s == side and a < x < b and c < z < d for s, a, b, c, d in BURST)


def port(side, x, z): return side < 0 and abs(x-DOOR['x']) < DOOR['wide']/2+.10 and DOOR['sill']-.12 < z < DOOR['sill']+DOOR['high']+.12


def hull(a, b):
    """Planks from station a to station b of XS, both sides."""
    m = Mesh(); n = 34; X = XS[a:b+1]
    if a <= int(np.searchsorted(XS, DOOR['x'])) <= b: X = np.unique(np.r_[X[np.abs(X-DOOR['x']) > 1.05], DOOR['x']-.85, DOOR['x']+.85])
    Z = np.array([rows_z(x, n) for x in X]); names = ('board0', 'board1', 'board2', 'board3')
    for side in (-1, 1):
        for j in range(n):
            g = np.random.default_rng([side+2, j]); row = names[int(g.integers(4))]; u0 = g.random(); tone = g.uniform(.74, 1.06); va, vb = HULL.v(row, .985), HULL.v(row, .015)
            for i in range(len(X)-1):
                zm, xm = (Z[i, j]+Z[i+1, j+1])/2, (X[i]+X[i+1])/2
                if zm < .9 and j < 3: pass
                if in_burst(side, xm, zm) or port(side, xm, zm): continue
                P = np.array([skin(X[i], Z[i, j], side), skin(X[i+1], Z[i+1, j], side), skin(X[i+1], Z[i+1, j+1], side), skin(X[i], Z[i, j+1], side)])
                N = [skin(x, z, side, 1.)-skin(x, z, side) for x, z in ((X[i], Z[i, j]), (X[i+1], Z[i+1, j]), (X[i+1], Z[i+1, j+1]), (X[i], Z[i, j+1]))]
                craft._quad(m, 'hull', P, [(u0+X[i]/2, va), (u0+X[i+1]/2, va), (u0+X[i+1]/2, vb), (u0+X[i]/2, vb)], tone, N)
        # inside of the bulwark, and its rail
        for i in range(len(X)-1):
            d0, d1 = float(deck(X[i])), float(deck(X[i+1])); T = lambda x, z: skin(x, z, side, -.12)
            craft._quad(m, 'hull', [T(X[i], d0-.05), T(X[i+1], d1-.05), T(X[i+1], d1+RAIL), T(X[i], d0+RAIL)], [(X[i]/2, HULL.v('board0', 1)), (X[i+1]/2, HULL.v('board0', 1)), (X[i+1]/2, HULL.v('board3', 0)), (X[i]/2, HULL.v('board3', 0))], .8, [np.array([0, -side, 0.])]*4)
        gone = {(-1, 6), (-1, 7), (1, 11), (1, 12), (1, 3)}
        for i in range(len(X)-1):
            if (side, i+a) in gone: continue
            p, q = [skin(x, float(deck(x))+RAIL+.05, side, -.05) for x in (X[i], X[i+1])]; craft.member(m, p, q, .30, .13, HULL, 'beam0', seed=i, ends=(True, True), arris=.02)
        # three wales, heavier strakes that stand proud and carry her along the water
        for z, w in ((3.05, .26), (4.75, .30), (5.62, .24)):
            pts = [skin(x, z+float(sheer(x)), side, .05) for x in np.linspace(X[0], X[-1], 2*len(X))]; xs = np.linspace(X[0], X[-1], 2*len(X)); run = []
            for x, p in zip(xs, pts):
                if in_burst(side, x, z+float(sheer(x))) or (side < 0 and abs(x-DOOR['x']) < .95 and DOOR['sill']-.25 < z+float(sheer(x)) < DOOR['sill']+DOOR['high']+.25):
                    if len(run) > 1: craft.bent(m, run, .12, w, HULL, 'beam1', arris=.02)
                    run = []
                else: run.append(p)
            if len(run) > 1: craft.bent(m, run, .12, w, HULL, 'beam1', arris=.02)
    for s, x0, x1, z0, z1 in BURST:
        if X[0]-.5 < (x0+x1)/2 < X[-1]+.01 and (b == len(XS)-1 or (x0+x1)/2 < X[-1]): burst(m, s, x0, x1, z0, z1)
    # the keel and what closes the ends
    if a == 0:
        t = [skin(-H+.001, z, s)*[1, 1, 1] for s, zz in ((1, np.linspace(0, float(deck(-H))+RAIL, 12)), (-1, np.linspace(float(deck(-H))+RAIL, 0, 12))) for z in zz]
        t = np.array([(float(rake(-H, p[2])), p[1], p[2]) for p in t]); mid = [np.interp(p[2], [0, 9], [0, 9]) for p in t]
        for i in range(11):
            A, B_, C, D_ = t[i], t[i+1], t[22-i], t[23-i]; craft._quad(m, 'hull', [A, B_, C, D_], [(A[1]/2, HULL.v('board1', 0)+A[2]/2), (B_[1]/2, HULL.v('board1', 0)+B_[2]/2), (C[1]/2, HULL.v('board1', 0)+C[2]/2), (D_[1]/2, HULL.v('board1', 0)+D_[2]/2)], .72+.03*(i % 3), [np.array([-1., 0, 0])]*4)
        craft.member(m, (-H-.35, 0, -.1), (-H-.75, 0, 5.4), .22, .8, HULL, 'beam0', up=(1, 0, 0), arris=.03)          # the rudder, still hung
        for z in (1.2, 2.8, 4.4): craft.member(m, (-H-.05-.06*z, 0, z), (-H-1.05-.03*z, 0, z), .30, .11, IRON, 'strap')
        craft.member(m, (-H, 0, -.35), (X[-1], 0, -.35), .42, .8, HULL, 'beam1', arris=.03)
    else:
        craft.member(m, (X[0], 0, -.35), (11.2, 0, -.35), .42, .8, HULL, 'beam1', arris=.03)
        craft.bent(m, [(11.0, 0, -.35), (12.5, 0, 0), (13.3, 0, 1.4), (14.3, 0, 3.6), (15.05, 0, 5.8), (15.6, 0, 7.7)], .40, .55, HULL, 'beam0', up=(0, 0, 1), arris=.03)
    return m


def burst(m, side, x0, x1, z0, z1):
    """A sprung seam: dark behind, sacks swelling out of it, the broken strakes standing off and split."""
    g = np.random.default_rng(int(x0*100)+1000); n = 8; Xb = np.linspace(max(x0-1.7, -H+.1), min(x1+1.7, H-1.), n)
    P = np.array([[skin(x, z, side, -.45) for x in Xb] for z in (z0-.7, z1+.7)]); m.grid('sack', P, np.stack(np.broadcast_arrays(Xb[None]/2, np.array([SACK.v('mat', .9), SACK.v('mat', .1)])[:, None]), -1), .16, True, side < 0)
    x = x0+.2
    while x < x1-.1:
        for z in np.arange(z0-.05, z1-.12, .26):
            o = craft.unit(skin(x, z, side, 1.)-skin(x, z, side)); q = skin(x+g.normal(0, .06), z, side, g.uniform(-.34, -.04)); sack(m, q-[0, 0, .1], math.pi/2*side+g.normal(0, .25), size=(.8, .62, .34), up=(0, -side*g.uniform(0, .25), 1), seed=int(g.integers(1 << 30)), col=.85, fine=False)
            if g.random() < .45: shoots(m, q+o*.36+[0, 0, .12], o*[1, 1, 0], .5, g.uniform(.3, .6), int(g.integers(1 << 30)))
        x += g.uniform(.46, .58)
    for k in range(5):          # strakes that let go at one end
        z = z0+(k+.4)*(z1-z0)/5; e = k % 2; a, b = (x0-.35, x1-g.uniform(.5, 1.1)) if e else (x1+.35, x0+g.uniform(.5, 1.1)); T = np.linspace(0, 1, 6); path = [skin(a+(b-a)*t, z+(-.22*t*t), side, .03+.62*g.uniform(.6, 1.)*t**2.2) for t in T]
        craft.bent(m, path, .055, .22, HULL, f'board{k % 4}', arris=.004, seed=k, taper=.9)


def frame():
    """The loading port: sill, jambs and head as thick as the hull, standing proud, and iron eyes for its bar."""
    m = Mesh(); x, w, s, h = DOOR['x'], DOOR['wide']/2, DOOR['sill'], DOOR['high']; P = lambda a, z, o=.0: leafplane(a, z)+[0, -o, 0]
    for a in (-1, 1): craft.member(m, P(a*(w+.12), s-.24, -.10), P(a*(w+.12), s+h+.24, -.10), .24, .62, HULL, 'beam0', up=(0, 1, 0), arris=.02)
    for z, t in ((s-.13, .26), (s+h+.13, .26)): craft.member(m, P(-w-.30, z, -.06), P(w+.30, z, -.06), .70, t, HULL, 'beam1', arris=.02)
    for a in (-1, 1):
        for z in (s+.5, s+1.4): craft.pin(m, P(a*(w+.12), z, .02), P(a*(w+.12), z, .24), .035, IRON, 'worn')
    m.quad('hull', *[P(a, z, -.42) for a, z in ((-w, s), (w, s), (w, s+h), (-w, s+h))], None, .05)
    return m


def leafplane(a, z):
    """A flat, upright plane where the port stands in the round of her flank."""
    y = -float(np.max(half(DOOR['x']+np.array([-.9, 0, .9]), DOOR['sill']+1.)))-.16; return np.array([DOOR['x']+a, y, z])


def leaf():
    """The port's own lid: four thick planks, two iron straps on hinges, a ring. Its hinge is at its own forward edge."""
    m = Mesh(); w, h = DOOR['wide'], DOOR['high']; n = 5
    for i in range(n): craft.member(m, ((i+.5)*w/n, 0, .01), ((i+.5)*w/n, 0, h-.01), w/n-.008, .09, HULL, f'board{i % 4}', up=(0, 1, 0), arris=.006, col=.92+.05*(i % 3), seed=i)
    for z in (.38, h-.42):
        craft.member(m, (-.02, -.055, z), (w-.16, -.055, z), .13, .022, IRON, 'strap', up=(0, 1, 0)); craft.turned(m, (-.03, -.05, z-.10), (0, 0, 1), [(0, .035), (.20, .035)], IRON, 'worn', 8)
        for x in (.18, .55, .92, 1.22): craft.pin(m, (x, -.068, z), (x, .04, z), .017, IRON, 'worn', heads=(True, False))
    a = np.linspace(0, math.tau, 13); craft.rope(m, [(w-.28+.10*math.cos(t), -.075, h*.50-.10+.10*math.sin(t)) for t in a], .014, IRON, 'worn', 6, tail=False); craft.turned(m, (w-.28, -.045, h*.5), (0, -1, 0), [(0, .045), (.05, .03)], IRON, 'worn', 8)
    m.solid((w/2, 0, h/2), (w, .10, h)); return m


def decks():
    """The main deck with its shut hatch, the windlass, and the stern house, its roof gone."""
    m = Mesh(); xs = np.linspace(-H+.2, 13.2, 15); n = 30
    for j in range(-n//2, n//2):          # planks fore and aft, ending where the hull does
        y0, y1 = j*.30, (j+1)*.30; g = np.random.default_rng(j+99); row = f'board{int(g.integers(4))}'; u0 = g.random(); tone = g.uniform(.78, 1.08)
        for a, b in zip(xs, xs[1:]):
            wa, wb = [float(half(x, deck(x)))-.10 for x in (a, b)]
            q = [(a, np.clip(y0, -wa, wa)), (b, np.clip(y0, -wb, wb)), (b, np.clip(y1, -wb, wb)), (a, np.clip(y1, -wa, wa))]
            if abs(q[0][1]-q[3][1])+abs(q[1][1]-q[2][1]) < .02: continue
            m.quad('hull', *[(x, y, float(deck(x))) for x, y in q], [(u0+x/2, HULL.v(row, .02+.96*(y-y0)/.30)) for x, y in q], tone)
    D = float(deck(3.6)); hw, hl = 1.35, 1.9          # the main hatch, battened down: its boards bulge
    for s in (-1, 1): craft.member(m, (3.6-hl-.1, s*hw, D+.20), (3.6+hl+.1, s*hw, D+.20), .16, .44, HULL, 'beam0', arris=.015); craft.member(m, (3.6+s*hl, -hw, D+.20), (3.6+s*hl, hw, D+.20), .16, .42, HULL, 'beam1', arris=.015)
    for i in range(9):
        x = 3.6-hl+.21+i*.4225; k = .16*math.sin(math.pi*(i+.5)/9)
        if i == 5: continue
        craft.bent(m, [(x, -hw+.02, D+.40), (x, -.5, D+.42+k), (x, .5, D+.42+k*.9), (x, hw-.02, D+.40)], .40, .06, HULL, f'board{i % 4}', arris=.006, seed=i)
    for y in (-.8, 0, .7): sack(m, (3.6-hl+.21+5*.4225, y, D+.22), math.pi/2, seed=int(50+y*10), size=(.8, .5, .36))
    shoots(m, (3.72, .2, D+.60), (1, 0, 0), .5, .3, 5)
    # windlass on the foredeck
    d = float(deck(10.2)); craft.turned(m, (10.2, -1.5, d+.62), (0, 1, 0), [(0, .16), (.25, .16), (.27, .24), (2.73, .24), (2.75, .16), (3., .16)], HULL, 'beam0', 10)
    for s in (-1, 1): craft.member(m, (10.2, s*1.2, d-.05), (10.2, s*1.2, d+1.15), .22, .34, HULL, 'beam1', up=(1, 0, 0), arris=.02)
    for i in range(5): t = np.linspace(-.9, math.pi+.9, 8); craft.rope(m, [(10.2+.29*math.cos(q), -.35+i*.09, d+.62+.29*math.sin(q)) for q in t], .04, SACK, 'rope', 5)
    # the stern house: four walls of upright boards, its doorway empty, its roof beams bare
    x0, x1 = -12.9, -7.4
    for s in (-1, 1):
        for i, x in enumerate(np.linspace(x0, x1, 12)[:-1]):
            if (s, i) in ((1, 3), (1, 4), (-1, 8), (-1, 1)): continue
            X = x+.25; y = s*(float(half(X, deck(X)))-.34); dd = float(deck(X)); top = 1.75+.10*math.sin(3*i+s)-(.8 if (s, i) in ((1, 5), (-1, 7), (1, 2)) else 0); craft.member(m, (X, y, dd-.03), (X, y*.965, dd+top), .485, .07, HULL, f'board{i % 4}', up=(0, 1, 0), arris=.006, seed=i, col=.95)
        for x in (x0, (x0+x1)/2, x1): y = s*(float(half(x, deck(x)))-.42); dd = float(deck(x)); craft.member(m, (x, y, dd-.05), (x, y*.965, dd+1.95), .20, .20, HULL, 'beam0', up=(1, 0, 0), arris=.015)
    for x, gap in ((x1, .62), (x0, 0)):
        w = float(half(x, deck(x)))-.40; dd = float(deck(x)); ys = np.arange(-w+.22, w, .45)
        for i, y in enumerate(ys):
            if abs(y) < gap or (x == x1 and i == len(ys)-2): continue
            craft.member(m, (x, y, dd-.03), (x, y*.97, dd+1.75+.08*math.sin(5*i)), .43, .07, HULL, f'board{(i+1) % 4}', up=(1, 0, 0), arris=.006, seed=i)
    for x in (x1, -9.2, -11.1): w = float(half(x, deck(x)))-.40; dd = float(deck(x)); craft.member(m, (x, -w, dd+1.98), (x, w if x != -9.2 else .3, dd+(1.98 if x != -9.2 else .1)), .20, .22, HULL, 'beam1', arris=.015)
    for i, (x, y, t) in enumerate(((-8.8, 1.1, .5), (-10.4, -.9, 2.1), (-6.1, -1.9, 1.2))): dd = float(deck(x)); craft.member(m, (x, y, dd+.05), (x+2.2*math.cos(t), y+2.2*math.sin(t), dd+.12), .30, .05, HULL, f'board{i}', arris=.006)
    return m


def mast_line(z):
    """The mainmast: her heel is not the whole of its lean, since its step has given."""
    t = z-DECK; return np.array([-1.5-.10*t, .06*t, z])


TOP, YARD = 15.9, 13.35


def tapered(m, a, b, r0, r1, sides=10, stock=HULL, row='beam0', n=5, col=1.):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; q = np.linalg.norm(d); craft.turned(m, a, d, [(q*t, r0+(r1-r0)*t) for t in np.linspace(0, 1, n)], stock, row, sides, col)


def rig():
    """All that stands of her: the mainmast, its one cross-yard over the water with a rag of sail, shrouds, the fallen foremast."""
    m = Mesh(); a, b = mast_line(DECK-.3), mast_line(TOP); f = craft.unit(b-a); tapered(m, a, b, .27, .11, 12, n=7); craft.turned(m, b-f*.02, f, [(0, .13), (.05, .17), (.12, .17), (.2, .05)], HULL, 'beam1', 10)
    for z in (7.2, 9.0, 11.2): craft.turned(m, mast_line(z), f, [(0, .245-.012*(z-6)), (.01, .262-.012*(z-6)), (.10, .262-.012*(z-6)), (.11, .245-.012*(z-6))], IRON, 'bar', 12)
    c = mast_line(YARD)+[.22, 0, 0]; u = craft.unit([.10, 1, .20]); A, E = c-u*4.3, c+u*4.6; tapered(m, c, A, .125, .07, 8, row='beam1'); tapered(m, c, E, .125, .07, 8, row='beam1')
    for d in (-.09, 0, .09): craft.rope(m, [mast_line(YARD+d)+[.30*math.cos(t)+.06, .24*math.sin(t), 0] for t in np.linspace(0, math.tau, 11)], .028, SACK, 'rope', 5, tail=False)
    # the rag of sail: four cloths, each hung from the yard and sagging between its lashings
    def rag(s0, s1, long, k, lift=0.):
        ns, nt = 7, 5; S, T = np.linspace(0, 1, ns), np.linspace(0, 1, nt); P = np.zeros((nt, ns, 3))
        for j, t in enumerate(T):
            for i, s in enumerate(S): p = c+u*(s0+(s1-s0)*s); P[j, i] = p+[.10+.24*math.sin(math.pi*t*.8)*(.6+.4*math.sin(5*s+k)), .10*t*math.sin(3*s+k), -.13-(long*t)+.18*math.sin(math.pi*s*2)**2*(t < .01)*-1]
        m.grid('growth', P, cell('sail', np.stack(np.broadcast_arrays((S*.98+.01)[None], (1-T*.98)[:, None]), -1)), .95-.12*np.broadcast_to(T[:, None], (nt, ns)), True, False)
    rag(-4.0, -1.9, 2.6, 1); rag(-1.9, -.2, 1.7, 2.); rag(.5, 2.3, 1.3, 3.1); rag(2.4, 4.4, 2.3, .4)
    for s in np.r_[np.linspace(-3.9, -.25, 9), np.linspace(.75, 4.25, 8)]: p = c+u*s; r = .125-.013*abs(s); craft.rope(m, [p+[(r+.012)*math.cos(t), 0, (r+.012)*math.sin(t)] for t in np.linspace(0, math.tau, 8)], .013, SACK, 'rope', 4, tail=False)
    line = lambda p, q, drop, r=.022, n=6: craft.rope(m, craft.sag(p, q, drop, n), r, SACK, 'rope', 5)
    line(mast_line(TOP-.35), A+u*.3, .06); line(mast_line(TOP-.35), E-u*.4, .05); line(A+u*.15, A+u*.15+[.3, .1, -3.9], .0, n=4); line(E-u*.2, E-u*.2+[-.2, -.35, -5.4], .0, n=5); line(mast_line(TOP-.6), (13.6, 0, 7.4), .7, .026, 10)
    head = mast_line(12.6)
    for s in (-1, 1):          # shrouds to the rail, three a side, some parted, ratlines where two still stand
        feet = [skin(x, float(deck(x))+RAIL, s, .02) for x in (-3.4, -2.3, -1.2)]; on = (0, 1, 2) if s < 0 else (0, 1)
        for i in on: line(feet[i], head-[0, s*-.1, 0], .05, .026, 5); craft.turned(m, feet[i]-[0, 0, .16], (0, 0, 1), [(0, .02), (.02, .09), (.14, .09), (.16, .02)], HULL, 'edge', 7)
        for t in np.arange(.07, .86, .062):
            if (int(t*100)+s) % 5 == 0: continue
            p, q = feet[on[0]]+(head-feet[on[0]])*t, feet[on[-1]]+(head-feet[on[-1]])*t; craft.rope(m, [p, (p+q)/2-[0, 0, .03], q], .012, SACK, 'rope', 4, tail=False)
    # the foremast snapped at the height of a man and fell back into the mainmast
    d = float(deck(8.2)); tapered(m, (8.2, 0, d-.2), (8.12, .05, d+1.7), .25, .23, 10, n=3); r = np.random.default_rng(2)
    for i in range(9): t = i*.7; craft.member(m, (8.12+.16*math.cos(t), .05+.16*math.sin(t), d+1.62), (8.10+.19*math.cos(t), .05+.19*math.sin(t), d+1.62+r.uniform(.2, .65)), .10, .07, HULL, 'edge', taper=.25, seed=i)
    q = mast_line(8.55)+[.12, -.40, 0]; p = np.array([7.75, -.55, d+.30]); w = craft.unit(q-p); tapered(m, p, q+w*2.1, .23, .13, 10, row='beam1', n=6)
    for i in range(7): t = i*.9; o = np.array([0, math.cos(t)*.15, math.sin(t)*.15]); craft.member(m, p+o+w*.1, p+o*1.15-w*r.uniform(.2, .55), .09, .06, HULL, 'edge', taper=.25, seed=i+20)
    for k in (-.1, 0, .1): craft.rope(m, [q+w*k+[.0, .27*math.cos(t)+.2, .30*math.sin(t)] for t in np.linspace(0, math.tau, 10)], .026, SACK, 'rope', 5, tail=False)
    line(p+w*2.6, (5.9, -3.9, float(deck(5.9))+RAIL), .25); line(p+w*4.4, (3.0, 3.6, float(deck(3.))+.1), .5)
    tapered(m, (12.2, 0, float(deck(12.2))+.35), (18.6, .1, 8.6), .22, .10, 10, n=5); line((18.2, .1, 8.55), (15.0, 0, 4.2), .1); line((17.6, .1, 8.5), (19.0, 1.3, 3.2), .0, n=4)
    return m, [c, A, E, b]


def grown(m, lo=-1.2):
    """Barnacles over her flanks, weed from her wales and rails."""
    g = np.random.default_rng(12)
    for k in range(150):
        side = -1 if g.random() < .6 else 1; x = g.uniform(-13, 12.6); z = g.uniform(1.2, 5.9); s = g.uniform(.55, 1.15); 
        if in_burst(side, x, z) or port(side, x, z) or (side < 0 and abs(x-DOOR['x']) < 1.7 and abs(z-DOOR['sill']-.95) < 1.7): continue
        t = g.uniform(0, math.tau); q = [(math.cos(t+a)*.7*s, math.sin(t+a)*.7*s) for a in (0, 1.571, 3.142, 4.712)]; P = [skin(np.clip(x+a, -H+.02, H-.05), np.clip(z+b, .3, 7), side, .022) for a, b in q]; craft._quad(m, 'growth', P, cell('barnacle', [(0, 0), (1, 0), (1, 1), (0, 1)]), g.uniform(1., 1.3), [skin(x, z, side, 1.)-skin(x, z, side)]*4)
    for k in range(64):
        side = -1 if g.random() < .55 else 1; x = g.uniform(-12.5, 11.8); z = float(deck(x))+g.choice([RAIL, .05, -.9, -2.5]); w, l = g.uniform(.5, 1.), g.uniform(.6, 1.5)
        if in_burst(side, x, z) or (side < 0 and abs(x-DOOR['x']) < 1.4 and z < DOOR['sill']+2.4): continue
        P = np.array([[skin(x-w/2, z, side, .13), skin(x+w/2, z, side, .13)], [skin(x-w/2, z-l*.5, side, .22), skin(x+w/2, z-l*.5, side, .22)], [skin(x-w*.4, z-l, side, .17), skin(x+w*.4, z-l, side, .17)]]); m.grid('growth', P, cell('weed', np.stack(np.broadcast_arrays(np.array([0, 1.])[None], np.array([1., .5, 0])[:, None]), -1)), g.uniform(.6, 1.), True, side > 0)
    return m
