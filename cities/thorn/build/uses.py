"""What the city's people and stories need outside (PROGRAMME.md): the boardable ship, the ferry bench, spots to stand at.

place(p) adds the structures; spots(p) gives every named point; SERVES and extra() tie buildings and grounds to the needs.
"""
import json, math
import numpy as np
import shapely as sh
from shapely.geometry import Point, Polygon, shape
import harbour, plan, props, skins, wares
from ground import SITE, G, district
import nature
from lite import craft
from lite.mesh import Mesh
from lite.parts import Face, opening, outline, panel, band
from skins import OPEN, cell

NEEDS = json.loads((SITE/'programme.json').read_text())['needs']; SQ = [(0, 0), (1, 0), (1, 1), (0, 1)]; DECK = harbour.DECK
SHIP = dict(id='SaltriceQueen', at=(72.5, -51.95, 0.), L=22., B=6.4, deck=2.5, gap=(-1.5, .3), castle=-5.2, poop=4.95)


def serves(name): return [n['id'] for n in NEEDS if name in n.get('where', []) or (n['id'] == name)]


def beamed(x):
    s = 2*np.asarray(x, float)/SHIP['L']; return SHIP['B']/2*np.where(s > 0, (1-np.clip(s, 0, 1)**2.6)**.62, 1-.26*np.abs(np.minimum(s, 0))**2.2)


def deckline(inset=.0, x0=None, x1=None):
    L = SHIP['L']; X = np.r_[np.linspace(x0 if x0 is not None else -L/2, 0, 5), np.linspace(1.6, x1 if x1 is not None else L/2-.25, 8)] if x1 is None or x1 > 0 else np.linspace(x0, x1, 4); w = np.maximum(beamed(X)-inset, .03); return np.r_[np.column_stack((X, -w)), np.column_stack((X, w))[::-1]]


def ship():
    """A saltrice trader: deep bellied, high in the stern, two slanting yards with their sails furled, a painted strake and an eye at the bow."""
    m = Mesh(); L, D, a, b, c, poop = SHIP['L'], SHIP['deck'], *SHIP['gap'], SHIP['castle'], SHIP['poop']; h = L/2; sheer = lambda x: D+.85+1.5*np.clip(np.asarray(x, float)/h, 0, 1)**2.4; keel = lambda x: -1.5*(1-abs(x/h)**5)+(1.7*max(0, x/h)**7)
    X = [(-h, 1), (-8.2, 1), (c, 1), (c, 0), (-3.4, 0), (a, 0), (a, 2), (b, 2), (b, 0), (2.4, 0), (4.8, 0), (6.2, 0), (7.4, 0), (8.5, 0), (9.4, 0), (10.1, 0), (10.6, 0), (h-.05, 0)]
    for g in (-1, 1):
        R = []; I = []; col = []
        for x, k in X:
            top = {1: poop+.75, 0: float(sheer(x)), 2: D if g > 0 else float(sheer(x))}[k]; w = float(beamed(x)); lo = keel(x)
            R.append([(x*.97, 0, lo), (x*.98, g*w*.62, lo+.35), (x, g*w*.95, max(.75, lo+.6)), (x, g*w*1.02, D-.25), (x-.0, g*w*(.93 if k == 1 else 1.), top)]); I.append([(x, g*max(w*(.93 if k == 1 else 1.)-.13, .02), top), (x, g*max(w*(.95 if k == 1 else 1.)-.13, .02), D)]); col.append([.35, .45, .7, .95, 1.])
        R = np.array(R, float); U = np.dstack((R[..., 0]/2, np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[4], axis=0), axis=1))][None].repeat(len(X), 0)/2)); m.grid('wood', R, U, np.array(col), True, g < 0)
        I = np.array(I); m.grid('wood', I, np.dstack((I[..., 0]/2, I[..., 2]/2)), .8, False, g < 0)
        for (x, k), (x2, k2), q, q2, r, r2 in zip(X, X[1:], R, R[1:], I, I[1:]):
            if x == x2: continue
            if k == k2 != 2 or (k == 2 and g < 0): m.beam('wood', (q[4]+r[0])/2+[0, 0, .05], (q2[4]+r2[0])/2+[0, 0, .05], .24, .12, .75)
            if not (k == 2 and g > 0): e = r2[1]-r[1]; n = np.hypot(*e[:2]); z0, z1 = D-.3, max(q[4][2], q2[4][2]); m.solid([*((r[1]+r2[1])/2+[0, g*.06, 0])[:2], (z0+z1)/2], (n, .16, z1-z0), math.atan2(e[1], e[0]))
            s0, s1 = q[3]+[0, g*.05, -.05], q2[3]+[0, g*.05, -.05]; m.beam('trim', s0, s1, .10, .30, .95, (.38, .42))
        for x in (9.0,): w = float(beamed(x)); y = g*(w*1.02+.07); f = 1 if g > 0 else -1; m.lathe('gilt', (x, y-g*.05, 2.62), [(.30, 0), (.30, .01)], 10); m.quad('openings', *[(x+f*i*.34*-1, y+g*.02, 2.62+j*.22) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], cell(OPEN['win_amber'], SQ), .9)
    P = deckline(.1); m.poly('wood', [(*q, D) for q in P], [(q[0]/2, q[1]/2) for q in P], .95); m.hull([(*q, z) for q in deckline(.05) for z in (D-.5, D)])
    # The stern house: its front wall and door stand on the deck, the steering deck is its roof.
    w = float(beamed(c))-.12; F = Face([c, -w, D], [c, w, D], [c, -w*.98, poop], [c, w*.98, poop]); o = outline('round', w, 0., 1.1, 2.1, 4); win = [outline('round', w+s, .85, .55, .85, 2) for s in (1.75,)]
    opening(m, F, o, .3, 'wood', rect=lambda uv: cell(OPEN['dark'], uv)); [opening(m, F, q, .15, 'wood', rect=lambda uv: cell(OPEN['win_amber'], uv)) for q in win]; panel(m, F, 'wood', [o, *win]); band(m, F, o, .16, .07, 'trim', (.38, .42))
    for y0, y1 in ((-w, -.55), (.55, w)): m.solid((c-.15, (y0+y1)/2, (D+poop)/2), (.3, y1-y0, poop-D))
    m.solid((c-.15, 0, (D+2.12+poop)/2), (.3, 1.12, poop-D-2.12)); Q = deckline(.1, -h, c); m.poly('wood', [(*q, poop) for q in Q], [(q[0]/2, q[1]/2) for q in Q], .95); m.hull([(q[0], q[1], z) for q in Q for z in (poop-.2, poop)])
    for y0, y1 in ((-1.15, w),): m.beam('wood', (c+.04, y0, poop+.75), (c+.04, y1, poop+.75), .12, .12, .8); [m.box('wood', (c+.04, y, poop), (.09, .09, .72), 0, .9, 1., 'tb') for y in np.linspace(y0+.05, y1-.1, 7)]; m.solid((c+.04, (y0+y1)/2, poop+.4), (.12, y1-y0, .8))
    n = 8
    for i in range(n): z = D+(poop-D)*(i+1)/n; x = c+2.5-(i+1)*2.5/n+.16; m.box('wood', (x, -w+.55, z-.09), (.36, .95, .09), 0, .95)
    m.beam('wood', (c+2.55, -w+1.02, D), (c+.05, -w+1.02, poop-.02), .08, .26, .7); m.hull([(c+2.6, y, z) for y in (-w+.05, -w+1.05) for z in (D-.05, D+.1)]+[(c-.05, y, z) for y in (-w+.05, -w+1.05) for z in (D, poop)])
    # Transom with its lit windows, rudder, hatch, masts.
    t = float(beamed(-h)); T = np.array([(-h, -t*.62, keel(-h)+.35), (-h, -t*1.02, D-.25), (-h, -t*.93, poop+.75), (-h, t*.93, poop+.75), (-h, t*1.02, D-.25), (-h, t*.62, keel(-h)+.35)]); m.poly('wood', T, [(q[1]/2, q[2]/2) for q in T], .85); m.poly('wood', (T+[.14, 0, 0])[1:5][::-1], None, .8); m.solid((-h+.07, 0, poop+.3), (.16, 2*t*.93, 1.))
    for y in (-1.3, 0, 1.3): m.quad('openings', (-h-.05, y+.42, 3.2), (-h-.05, y-.42, 3.2), (-h-.05, y-.42, 4.3), (-h-.05, y+.42, 4.3), cell(OPEN['win_amber'], SQ)); [m.beam('wood', (-h-.07, y+g*.5, 3.1), (-h-.07, y+g*.5, 4.4), .1, .1, .8) for g in (-1, 1)]
    for g in (-1, 1):
        W = lambda x, z: np.array([x, g*float(beamed(x))*(1.02-.09*(z-D+.25)/(poop+1.-D))+g*.03, z])
        for x in (-10.6, -8.9, -7.1, c-.12): m.beam('wood', W(x, D-.1), W(x, poop+.75), .16, .14, .75)
        for a_, b_ in ((-h, -8.2), (-8.2, c)): m.beam('trim', W(a_, poop-.02), W(b_, poop-.02), .10, .26, 1., (.38, .42)); m.beam('wood', W(a_, 3.05), W(b_, 3.05), .1, .12, .8)
        for x in (-9.75, -8.0, -6.2): q = [W(x-.36, 3.35), W(x+.36, 3.35), W(x+.36, 4.3), W(x-.36, 4.3)]; m.quad('openings', *(q if g < 0 else [q[1], q[0], q[3], q[2]]), cell(OPEN['win_lattice'], SQ)); [m.beam('wood', q[k], q[(k+1) % 4], .1, .1, .7) for k in range(4)]
    for z in (3.05, 4.45): m.beam('trim', (-h-.08, -t*.97, z), (-h-.08, t*.97, z), .12, .24, 1., (.38, .42))
    m.box('wood', (-h-.32, 0, -1.2), (.6, .14, 3.6), 0, .8, .7); m.box('wood', (3.6, 0, D), (2.3, 1.9, .42), 0, .97, .85, 'b'); [m.beam('wood', (2.6+.42*i, -.85, D+.44), (2.6+.42*i, .85, D+.44), .12, .06, 1.) for i in range(6)]; m.solid((3.6, 0, D+.2), (2.3, 1.9, .5)); m.beam('wood', (-9.6, 0, poop+.95), (-7.4, 0, poop+1.05), .1, .1, .9); m.box('wood', (-9.7, 0, poop), (.3, .3, 1.), 0, .8, .9, 'b')
    def line(a, b, sag=.0, r=.024):
        P = craft.sag(a, b, sag, 7) if sag else [np.asarray(a, float), np.asarray(b, float)]; [nature.tube(m, np.asarray(p, float), np.asarray(q, float), r, r, 4, 'bark', 0., .8) for p, q in zip(P, P[1:])]
    for x, top, y0, y1 in ((1.35, 12.6, (-4.6, 5.4), (5.4, 13.2)), (7.4, 9.4, (3.2, 5.2), (10.3, 9.6))):
        m.lathe('bark', (x, 0, D-.1), [(.24, 0), (.17, (top-D)*.6), (.10, top-D)], 8, np.array([.6, .95, 1.])); m.lathe('gilt', (x, 0, top-.05), [(.05, 0), (.16, .16), (.0, .42)], 6); m.solid((x, 0, D+2), (.4, .4, 4)); A, B = np.array([y0[0], .28, y0[1]]), np.array([y1[0], .28, y1[1]]); m.beam('wood', A, B, .15, .17, .85, ends=True)
        q = np.linspace(.04, .96, 9); ang = np.linspace(0, math.tau, 7); u = (B-A)/np.linalg.norm(B-A); v = np.array([0, 1., 0]); k = np.cross(u, v); r = .13+.17*np.sin(math.pi*q)**.6*(1+.25*np.cos(q*34)); C = A+(B-A)*q[:, None]+k*(.2+.1*np.sin(math.pi*q))[:, None]*(1 if k[2] < 0 else -1); R = C[:, None]+r[:, None, None]*(np.cos(ang)[None, :, None]*v+np.sin(ang)[None, :, None]*k); m.grid('wares', R, wares.band('sack', q[:, None]*3+.62, ang[None]/math.tau), np.broadcast_to(.78+.2*np.cos(ang+.6), R.shape[:2]), True, False); [m.poly('wares', e, [tuple(np.ravel(wares.band('sack', np.array([.1+.1*math.cos(t)]), np.array([.7+.1*math.sin(t)])))) for t in ang[:-1]], .55) for e in (R[0][:-1], R[-1][:-1][::-1])]          # the roll is closed at both ends
        for i in range(1, 9, 2): o_ = A+(B-A)*q[i]; m.lathe('bark', o_-[0, 0, .05]+k*.1, [(.02, -.25), (.02, .2)], 4)
        s_ = (x-A[0])/(B[0]-A[0]); X_ = A+(B-A)*s_          # where the yard crosses its mast it is lashed, hoisted and steadied at both ends
        for d_ in (-.16, 0, .16): m.lathe('bark', (x, .13, X_[2]+d_-.04), [(.33, 0), (.36, .04), (.33, .08)], 7, .75)
        line((x, .1, top-.35), X_+[0, .1, .3], .0); line(A+[.1, 0, 0], (A[0]-.9, float(beamed(A[0]-.9))*.8, D+.9 if A[0]-.9 > c else poop+.7), .12); line(B-(B-A)*.03, (x-2.6, -float(beamed(x-2.6))+.12, float(sheer(x-2.6))), .3); line(B-(B-A)*.03, (x-2.6, float(beamed(x-2.6))-.12, float(sheer(x-2.6))), .3)
        for g in (-1, 1):
            feet = [np.array([x+dx, g*(float(beamed(x+dx))-.05), float(sheer(x+dx))+.22]) for dx in (-1.1, 0, 1.1)]; head = np.array([x, g*.08, top-1.])
            for q_ in feet: line(head, q_, .0, .032); m.box('wood', q_-[0, 0, .22], (.16, .12, .26), 0, .7)
            for t_ in np.arange(.40, .94, .09): m.beam('bark', head+(feet[0]-head)*t_, head+(feet[2]-head)*t_, .03, .03, .8)          # rungs between the shrouds
    line((7.4, 0, 9.), (11.6, 0, 5.4), .1, .032); line((1.35, 0, 12.), (7.4, 0, 9.2), .15); m.beam('wood', (h-.35, 0, 1.6), (h+.95, 0, 5.6), .34, .3, .9, ends=True); m.lathe('gilt', (h+.95, 0, 5.5), [(.1, 0), (.24, .2), (.2, .42), (.0, .7)], 7); m.lathe('gilt', (h-.62, -.42, 3.05), [(.13, 0), (.13, .02)], 8, .6); line((h-.5, -.45, 3.1), (h+5.2, -3.2, -1.6), .9, .045)          # the anchor cable leads forward and sinks under its own weight
    props.cloth(m, [(1.35, .05, 12.45), (1.35, .05, 11.7), (-.9, .5, 11.75), (-.9, .5, 12.1)], 'wine', .1)
    for x, y in ((c+.12, 1.1),): props.lantern(m, (x+.12, y, D+1.75))
    props.brass(m); return m


def gangplank():
    """From the jetty's edge to the gap in the bulwark, cleats across, a rope rail one side."""
    m = Mesh(); y0, y1 = -.55, 1.15; z = lambda t: .03+.12*math.sin(math.pi*min(1, max(0, t))); n = 5
    for i in range(n):
        a, b = i/n, (i+1)/n; A, B = y1+(y0-y1)*a, y1+(y0-y1)*b; za, zb = z(a), z(b)+.08*b; za += .08*a; m.quad('wood', (-.6, B, zb), (.6, B, zb), (.6, A, za), (-.6, A, za), [(b, 0), (b, .5), (a, .5), (a, 0)], 1.); m.quad('wood', (-.6, A, za-.08), (.6, A, za-.08), (.6, B, zb-.08), (-.6, B, zb-.08), None, .5); m.beam('wood', (-.58, (A+B)/2, (za+zb)/2+.02), (.58, (A+B)/2, (za+zb)/2+.02), .07, .05, .8)
    for g in (-1, 1): m.quad('wood', *[(g*.6, y, h) for y, h in (((y1, 0), (y0, .06), (y0, .14), (y1, .05)) if g < 0 else ((y0, .06), (y1, 0), (y1, .05), (y0, .14)))], None, .7)
    [m.box('wood', (.62, y, 0), (.08, .08, 1.), 0, .8) for y in (y1-.1, y0+.1)]; m.beam('bark', (.62, y1-.1, .95), (.62, y0+.1, .98), .04, .04, .9); m.hull([(x, y, h) for x in (-.6, .6) for y, h in ((y1, -.1), (y1, .02), (y0, 0), (y0, .12), (.3, .14))]); return m


def ferry():
    """The boatman's bench under its little roof, with the board of fares beside it."""
    m = Mesh(); m.box('wood', (0, 0, .42), (2.2, .5, .08), 0, 1.); [m.box('ashlar', (x, 0, 0), (.32, .44, .42), 0, .92, .9, 'bt') for x in (-.85, .85)]; m.box('wood', (0, .26, .5), (2.2, .07, .55), 0, 1., .9); m.solid((0, .02, .25), (2.2, .5, .5)); m.solid((0, .27, .8), (2.2, .1, .6))
    for x in (-1.3, 1.3): m.box('wood', (x, .3, 0), (.15, .15, 2.75), 0, .85, .9, 'b'); m.beam('wood', (x, .45, 2.62), (x, -1.05, 2.42), .11, .14, .85, ends=True); m.beam('wood', (x, .3, 1.75), (x, -.55, 2.42), .08, .1, .8); m.solid((x, .3, 1.3), (.18, .18, 2.6))
    m.quad('thatch', (-1.6, -1.2, 2.5), (1.6, -1.2, 2.5), (1.6, .62, 2.78), (-1.6, .62, 2.78)); m.quad('thatch', (-1.6, .62, 2.70), (1.6, .62, 2.70), (1.6, -1.2, 2.40), (-1.6, -1.2, 2.40), None, .5); m.quad('thatch', (-1.6, -1.2, 2.40), (1.6, -1.2, 2.40), (1.6, -1.2, 2.5), (-1.6, -1.2, 2.5), None, .8); [m.quad('thatch', *(q if g < 0 else q[::-1]), None, .8) for g in (-1, 1) for q in [[(g*1.6, .62, 2.70), (g*1.6, -1.2, 2.40), (g*1.6, -1.2, 2.5), (g*1.6, .62, 2.78)]]]
    x = 2.15; [m.box('wood', (x+g*.5, .3, 0), (.12, .12, 2.1), 0, .85, .9, 'b') for g in (-1, 1)]; m.box('wood', (x, .3, .95), (.98, .06, .95), 0, 1., .85); m.beam('trim', (x-.62, .28, 2.), (x+.62, .28, 2.), .16, .22, 1., (.38, .42)); m.solid((x, .3, 1.), (1.1, .14, 2.))
    for i in range(4): m.quad('wares', (x-.4, .262, 1.02+.21*i), (x+.4, .262, 1.02+.21*i), (x+.4, .262, 1.18+.21*i), (x-.4, .262, 1.18+.21*i), wares.band('sack', [.7, 1.3, 1.3, .7], [0, 0, .15, .15]), .9); [m.box('wood', (x-.32+.17*j, .255, 1.06+.21*i), (.09 if j < 3 else .05, .012, .05), 0, 1., .5) for j in range(1+(i*2+3) % 4)]
    return m


def shelter():
    """A field shelter: four poles, a reed roof, a raised sleeping shelf along the back."""
    m = Mesh(); [m.box('wood', (x, y, -.3), (.13, .13, h+.3), 0, .85, .9, 'b') for x in (-1.7, 1.7) for y, h in ((-1.2, 2.2), (1.2, 2.75))]
    for y, h in ((-1.2, 2.2), (1.2, 2.75)): m.beam('wood', (-1.95, y, h), (1.95, y, h), .11, .13, .85, ends=True)
    a, b = (-1.6, 2.2), (1.6, 2.92); m.quad('thatch', (-2.2, a[0], a[1]), (2.2, a[0], a[1]), (2.2, b[0], b[1]), (-2.2, b[0], b[1])); m.quad('thatch', (-2.2, b[0], b[1]-.12), (2.2, b[0], b[1]-.12), (2.2, a[0], a[1]-.12), (-2.2, a[0], a[1]-.12), None, .5); m.quad('thatch', (-2.2, a[0], a[1]-.12), (2.2, a[0], a[1]-.12), (2.2, a[0], a[1]), (-2.2, a[0], a[1]), None, .8); m.quad('thatch', (2.2, b[0], b[1]-.12), (-2.2, b[0], b[1]-.12), (-2.2, b[0], b[1]), (2.2, b[0], b[1]), None, .8)
    m.box('wood', (0, .65, .3), (3.1, 1.0, .08), 0, 1.); [m.box('wood', (x, .65, -.2), (.1, .9, .5), 0, .9, .8, 'bt') for x in (-1.4, 0, 1.4)]; m.solid((0, .65, .15), (3.1, 1., .46)); m.quad('weave', (1.6, 1.16, .38), (-1.6, 1.16, .38), (-1.6, 1.16, 2.6), (1.6, 1.16, 2.6), None, .8); m.quad('weave', (-1.6, 1.14, .38), (1.6, 1.14, .38), (1.6, 1.14, 2.6), (-1.6, 1.14, 2.6), None, .7); m.solid((0, 1.16, 1.4), (3.3, .1, 2.6)); return m


def iron():
    """Llaros Seloth's lantern: black iron, larger and squarer than the city's brass ones."""
    m = Mesh()
    m.beam('glyph', (0, 0, 0), (0, -.55, .1), .06, .07, .7); m.beam('glyph', (0, 0, -.4), (0, -.45, .05), .05, .05, .7); c = (0, -.5, -.72); m.box('glyph', c, (.40, .40, .06), 0, .9, .7); m.box('glyph', (0, -.5, -.18), (.44, .44, .16), 0, .2, .7); m.beam('glyph', (0, -.5, -.05), (0, -.5, .1), .03, .03, .7)
    for k in range(4): a = k*math.pi/2; u = np.array([math.cos(a), math.sin(a), 0]); n = np.array([u[1], -u[0], 0]); o = np.array([0, -.5, -.66])+n*.15; m.quad('openings', o-u*.15, o+u*.15, o+u*.15+[0, 0, .48], o-u*.15+[0, 0, .48], cell(OPEN['win_amber'], SQ), 1.2); m.box('glyph', o-u*.16+[0, 0, 0], (.045, .045, .49), a, 1., .7, 'tb')
    return skins.lamp(m)


def plate(): m = Mesh(); m.box('wood', (0, -.04, 0), (1.25, .07, .34), 0, 1., .85); m.beam('trim', (-.66, -.05, .37), (.66, -.05, .37), .1, .08, 1., (.38, .42)); m.beam('trim', (-.66, -.05, -.02), (.66, -.05, -.02), .1, .08, 1., (.38, .42)); m.quad('wares', (-.56, -.078, .05), (.56, -.078, .05), (.56, -.078, .3), (-.56, -.078, .3), wares.band('sack', [.7, 1.3, 1.3, .7], [0, 0, .2, .2]), .8); return m


def tollbar():
    """The toll: a stone post each side, the bar raised beside a cart's way."""
    m = Mesh(); [(m.box('rubble', (g*2.6, 0, -.4), (.7, .7, 1.75), 0, .9, .9, 'b'), m.box('ashlar', (g*2.6, 0, 1.33), (.8, .8, .16), 0, .8), m.solid((g*2.6, 0, .6), (.7, .7, 1.9))) for g in (-1, 1)]; m.beam('wood', (-2.95, -.42, .75), (-1.35, -.42, 5.6), .15, .17, .95, ends=True); m.box('ashlar', (-3.15, -.42, .2), (.5, .4, .5), 0, .9, .8); return m


def fortjetty(height):
    """Steps from the fort's north door down the bank to the watch boat."""
    m = Mesh(); y = -22.; xs = np.arange(-223.2, -192.5, .75); z = np.array([float(height(x, y)) for x in xs])+.05; z[-3:] = np.maximum(z[-3:], .75); z = np.minimum.accumulate(z)
    for x, a, b in zip(xs, z, np.r_[z[1:], z[-1]]): m.box('ashlar', (x, y, a-.9), (.78, 2.1, .9), 0, 1., np.clip(.75+.03*a, .7, 1.), 'bw')
    m.hull([(xs[0]-.4, y+g*1.05, q) for g in (-1, 1) for q in (z[0]-.6, z[0])]+[(xs[12]+.3, y+g*1.05, q) for g in (-1, 1) for q in (z[12]-.8, z[12]-.05)]); k = len(xs)//4
    for i in range(12, len(xs)-1, 5): j = min(i+5, len(xs)-1); m.hull([(xs[i], y+g*1.05, q) for g in (-1, 1) for q in (z[i]-.8, z[i])]+[(xs[j]+.35, y+g*1.05, q) for g in (-1, 1) for q in (z[j]-.8, z[j])])
    harbour.jetty(m, (xs[-1]+.2, y), 0., 15., 2.2, z=float(z[-1])); return m, float(z[-1])


def place(p, height):
    x, y, _ = SHIP['at']; own = 'SaltriceQueen'
    for k, f in dict(SaltriceQueen=ship, Gangplank=gangplank, FerryBench=ferry, FieldShelter=shelter, LampIron=iron, NamePlate=plate, TollBar=tollbar, HouseStandard=standard).items(): p.piece(k, f())
    p.put('SaltriceQueen', SHIP['at'], 0., 1., own); p.put('Gangplank', (x+sum(SHIP['gap'])/2, -48.55, DECK), 0., 1., own); p.put('DoorPlank', (x+SHIP['castle']-.22, y, SHIP['deck']), math.pi/2, (1.1, 1, 2.1), own+'|'+own+'.door')
    p.put('FerryBench', (59.05, -88.7, DECK), -math.pi/2, 1., 'Arrival'); p.put('LampPost', (58.7, -91.8, DECK), math.pi/2, 1., 'Arrival')
    m, z = fortjetty(height); JET[:] = [z]; p.world('FortJetty', m, 'FortThornmoth'); p.put('Skiff', (-181.5, -19.6, -.02), .06, 1.15, 'FortThornmoth'); p.put('LampPost', (-193.6, -24.2, float(height(-193.6, -24.2))), 0., 1., 'FortThornmoth')
    B = plan.buildings(); f = [r for r in p.refs if r[0].startswith('WallLamp') and r[4].startswith('TwoLanterns.')]; [p.refs.remove(r) for r in f]; d = next(r for r in p.refs if r[4] == 'TwoLanterns.1|TwoLanterns.1.door'); u, n = np.array([math.cos(d[2]), math.sin(d[2]), 0]), np.array([math.sin(d[2]), -math.cos(d[2]), 0]); o = np.array(d[1])+n*.32
    for g in (-1, 1): p.put('LampIron', o+u*g*1.12+[0, 0, 2.25], d[2], 1., 'TwoLanterns.1')
    p.put('NamePlate', o+u*2.05*PLATE+[0, 0, 1.5], d[2], 1., 'TwoLanterns.1')
    d = next(r for r in p.refs if r[4].startswith('Ulvarys.') and '|' in r[4]); n = np.array([math.sin(d[2]), -math.cos(d[2]), 0]); ULV[:] = [np.array(d[1])+n*.5, d[2]]
    p.put('FieldShelter', (*SHELTER[:2], float(height(*SHELTER[:2]))), SHELTER[2], 1., 'fields'); p.put('TollBar', (-219., -36., float(height(-219., -36.))+.05), math.pi/4, 1., 'FortThornmoth')

    st = [i for i, r in enumerate(p.refs) if r[0].startswith('Stall') and inside('Market', r[1])]; best = max(st, key=lambda i: p.refs[i][4] == 'square' and p.refs[i][1][0]); p.refs[best] = r = pitch(p, best)
    for i in st: q = p.refs[i]; p.refs[i] = ('StallIndigo' if i == best else q[0].replace('Indigo', 'Rust'), *q[1:])
    F = front(r[2]); p.put('HouseStandard', np.array(r[1])+F*1.5+side(r[2])*2.25, r[2], 1., 'cardruhn-stall'); CARD[:] = [np.array(r[1]), r[2], round(room(p, best), 2)]
    w = [i for i, r in enumerate(p.refs) if r[0].startswith('Stall') and inside('WeighYard', r[1])]; r = p.refs[max(w, key=lambda i: room(p, i))]; FOOD[:] = [np.array(r[1]), r[2]]
    for g in (-1, 1): q = np.array(r[1])+front(r[2])*3.1+side(r[2])*g*1.35; p.put('Bench', (*q[:2], float(plan.street_level(*q[:2]))), r[2], .9, 'midday-food')


def pitch(p, i):
    """The best pitch in the Market: its back near a wall, the largest clear square before it."""
    if CARD: return (p.refs[i][0], tuple(map(float, CARD[0])), CARD[1], 1., 'cardruhn-stall')          # the far cut takes the same pitch
    g = shape(district()['spaces']['Market']['footprint']); solid = sh.union_all([shape(v['footprint']) for v in district()['plots'].values()]); busy = [q[1][:2] for j, q in enumerate(p.refs) if j != i and q[0].startswith(('Stall', 'Tree', 'Lamp', 'FireBowl', 'Well', 'Bench', 'Pot', 'Shrub', 'Stele', 'Mark_Market'))]+[r[:2] for r in rills()]; doors = [q[1][:2] for q in p.refs if '|' in q[4]]; found = []; steles = [q for q in p.refs if q[4] == 'monument' and not q[0].startswith('Bloom')]; b = np.array(busy); d = np.array(doors); a0, b0, a1, b1 = g.bounds
    for x in np.arange(a0, a1, .75):
        for y in np.arange(b0, b1, .75):
            w = solid.distance(Point(x, y))
            if not g.contains(Point(x, y)) or not 2.1 < w < 9 or np.hypot(*(b-[x, y]).T).min() < 2.9 or np.hypot(*(d-[x, y]).T).min() < 3.: continue
            for k in range(12):
                f = front(k*math.pi/6)[:2]; c = np.array([x, y])+f*4.3; 
                if not g.contains(Point(c)): continue
                v = min(solid.distance(Point(c)), np.hypot(*(b-c).T).min()-.6, min([np.hypot(*(np.array(q[1][:2])-c))-3. for q in steles], default=9)); lv = [float(plan.street_level(*(np.array([x, y])+f*s))) for s in (-1.4, 0, 1.4, 6.5)]
                if np.ptp(lv) < .25: found.append((float(v), (x, y, lv[1]), k*math.pi/6))
    from lite import faces
    near = [q for j, q in enumerate(p.refs) if j != i and q[0] in p.pieces and inside_box(p, q, g.bounds)]; T, _ = faces.world(p.pieces, near, ()); S = faces._scene(T); a, b = np.meshgrid(np.arange(-2.6, 3., .2), np.arange(-1.9, 6.9, .2)); a, b = a.ravel(), b.ravel(); high = np.where(b > 1.7, 2.3, 3.4)
    ok = [q for q in found if q[0] > 2.5]
    for best in sorted(ok, key=lambda q: solid.distance(Point(np.array(q[1][:2])-front(q[2])[:2]*1.8))):
        O = np.array(best[1])+a[:, None]*side(best[2])+b[:, None]*front(best[2])+[0, 0, .25]
        if (S.run(O.astype('f4'), np.tile(np.array([0, 0, 1.], 'f4'), (len(O), 1)), query='DISTANCE', dists=high.astype('f4')) >= high-.05).all(): break
    r = p.refs[i]; return (r[0], tuple(map(float, best[1])), best[2], 1., 'cardruhn-stall')


def inside_box(p, q, b):
    lo, hi = p.pieces[q[0]].bounds(); r = float(np.hypot(*np.maximum(np.abs(lo[:2]), np.abs(hi[:2]))))*float(np.max(q[3])); return b[0]-r < q[1][0] < b[2]+r and b[1]-r < q[1][1] < b[3]+r


def rills():
    import scene; return [q for r in scene.RILL for q in r]


def inside(k, at): return shape(district()['spaces'][k]['footprint']).contains(Point(at[:2]))
def front(yaw): return np.array([math.sin(yaw), -math.cos(yaw), 0])
def side(yaw): return np.array([math.cos(yaw), math.sin(yaw), 0])


def room(p, i):
    """Half the side of the clear square in front of a stall's counter."""
    r = p.refs[i]; c = np.array(r[1])+front(r[2])*4.2; solid = min(shape(v['footprint']).distance(Point(c[:2])) for v in district()['plots'].values()); return min([solid]+[float(np.hypot(*(np.array(q[1][:2])-c[:2])))-1.2 for j, q in enumerate(p.refs) if j != i and q[0] != 'HouseStandard' and q[0].startswith(('Stall', 'Tree', 'Lamp', 'FireBowl', 'Well', 'Bench', 'Pavilion'))])


def standard():
    m = Mesh(); m.box('ashlar', (0, 0, 0), (.5, .5, .3), 0, .8, .9, 'b'); m.box('wood', (0, 0, .3), (.11, .11, 4.), 0, .8, .9, 'b'); m.beam('wood', (-.1, 0, 4.1), (1.15, 0, 4.1), .07, .08, .9, ends=True); V = cell(skins.CLOTH['indigo'], np.array(SQ)); m.quad('cloth', (.12, 0, 1.9), (1.05, 0, 1.9), (1.05, 0, 4.06), (.12, 0, 4.06), V, 1.); m.solid((0, 0, 1.), (.45, .45, 2.)); return m


def heading(d): return round(float(math.atan2(d[0], d[1]) % math.tau), 5)     # a person at 0 faces north, clockwise


def spots(p, height, world, turn):
    """Every named point: need, what it is for, where, which way a person there looks (or how the thing is turned)."""
    out = []; lv = lambda x, y: float(plan.street_level(x, y))
    def add(need, name, kind, at, look=(0, 1), why=''): out.append(dict(id=f'{need}.{name}', need=need, kind=kind, at=world(at), turn=heading(look), **({'for': why} if why else {}), metres=[round(float(v), 2) for v in at]))
    D = DECK; x, y, _ = SHIP['at']
    add('ferry-landing', 'sit', 'sit', (59.05, -88.7, D+.5), (-1, 0), 'the boatman on his bench'); add('ferry-landing', 'stand', 'stand', (57.7, -90.4, D), (-1, -.4), 'the boatman on his feet, under the lamp'); add('ferry-landing', 'arrive', 'arrive', (55.8, -94., D), (.4, 1), 'where a passenger lands'); add('ferry-landing', 'fares', 'read', (57.6, -91., D), (1, 0), 'reading the board of fares')
    for i, (a, b) in enumerate(((-3.4, .6), (-1.8, -1.4), (.2, -1.3), (5.7, .2))): add('saltrice-queen', f'deck{i+1}', 'stand', (x+a, y+b, SHIP['deck']), (0, 1), 'standing room on deck')
    for i, a in enumerate((-9., -7.2, -5.4, -3.6)): add('saltrice-queen', f'quay{i+1}', 'stand', (x+a, -46.2, D), (.4, -1), 'standing room on the quay beside her')
    add('saltrice-queen', 'door', 'stand', (x+SHIP['castle']+1.1, y, SHIP['deck']), (-1, 0), 'before the locked cabin door')
    c, yaw, half = CARD; F = front(yaw); S = side(yaw); add('cardruhn-stall', 'keeper', 'stand', c-F*.25, F, 'Ervyn behind his counter'); add('cardruhn-stall', 'strongbox', 'thing', c-F*1.05+S*1.2, F, 'his strongbox'); add('cardruhn-stall', 'show', 'stand', c+F*4.2, -F, f'the clear floor where the spell is shown; at least 5 by 5 m clear')
    for n, a, b, w in (('workbench', -141.8, -96., 'armour workbench'), ('smelter', -133., -96.4, 'smelter'),): add('smith', n, 'thing', (a, b, lv(a, b)), (0, -1), w)
    add('smith', 'huzei', 'stand', (-137.2, -98.4, lv(-137.2, -98.4)), (0, -1), "Huzei's place in the yard"); g = shape(district()['spaces']['HideYard']['footprint']).buffer(-1.); L = np.array([q[1][:2] for q in p.lamps]); a0, b0, a1, b1 = g.bounds
    X = [(a, b) for a in np.arange(a0, a1, .5) for b in np.arange(b0, b1, .5) if g.contains(Point(a, b)) and all(np.hypot(q[1][0]-a, q[1][1]-b) > 1.2 for q in p.refs if q[0].startswith(('Stall', 'Crane', 'Lamp', 'Bench')))]; q = max(X, key=lambda v: np.hypot(*(L-v).T).min()); add('quay-fence', 'stand', 'stand', (*q, D), (.2, 1), f'the darkest corner by the hide store, {np.hypot(*(L-q).T).min():.0f} m from any lamp')
    sx, sy, sa = SHELTER; F = front(sa); S = side(sa); o = np.array([sx, sy, 0]); at = lambda v: (v[0], v[1], float(height(v[0], v[1]))); add('owing-work', 'bedroll', 'thing', (*(o-F*.65)[:2], float(height(sx, sy))+.38), S, 'the bedroll on the shelf under the roof'); add('owing-work', 'work1', 'work', at(o+F*3.4+S*1.2), F, 'labour the law sets'); add('owing-work', 'work2', 'work', at(o+F*3.4-S*1.6), F, 'a second at the same labour (Ervyn, in one ending)')
    h = district()['spaces']['Hearing']['footprint']; c = np.array(shape(h).representative_point().coords[0]); add('owing-work', 'letgo', 'stand', (*c, lv(*c)), (0, -1), 'where a person is let go')
    ripe = max((q for q, _, k in RICE() if k == 'ripe' and q.distance(Point(-80, -165)) < 12), key=lambda q: q.area); e = ripe.buffer(-.9).exterior; near = e.project(Point(-79, -166)); [add('paddies', f'harvest{i+1}', 'harvest', at(np.array(e.interpolate((near+(i-2.5)*2.6) % e.length).coords[0])), (.5, -1), 'a patch of saltrice to cut') for i in range(6)]; b = ripe.buffer(1.1).exterior; n2 = b.project(Point(-79, -166)); [add('paddies', f'gang{i+1}', 'work', at(np.array(b.interpolate((n2+(i-1.5)*3.6) % b.length).coords[0])), (.5, -1), 'a cutter on the bank') for i in range(4)]; add('paddies', 'foreman', 'stand', at((-77.4, -163.2)), (.4, -1), 'the foreman by the road')
    H = np.array([-181., -92.]); t0 = math.atan2(-66+92, -165+181); add('field-hist', 'offering', 'thing', at(H+13.2*np.array([math.cos(t0), math.sin(t0)])), (-math.cos(t0), -math.sin(t0)), 'small gifts, on the city side'); [add('field-hist', f'stand{i+1}', 'stand', at(H+(16.2+.9*(i % 2))*np.array([math.cos(t0+(i-4.5)*.13), math.sin(t0+(i-4.5)*.13)])), (-math.cos(t0+(i-4.5)*.13), -math.sin(t0+(i-4.5)*.13)), 'worship in the evening') for i in range(10)]
    f = district()['composition']['fort']; add('fort-road', 'city-end', 'road', at(f['tollRoad'][-1]), (1, 0), 'our paving meets the west gate'); add('fort-road', 'fort-end', 'road', at((-266.5, -35.)), (-1, 0), 'our paving ends at the fort west gate: the road from the world joins here'); s = json.loads((SITE/'fields/network.json').read_text())['paths'][0]['xy'][-1]; add('fort-road', 'south-end', 'road', at(s), (-.6, -1), 'our south road ends here')
    c, yaw = FOOD; F = front(yaw); S = side(yaw); add('midday-food', 'cook', 'stand', c-F*.25, F, 'the cook behind the counter'); [add('midday-food', f'seat{i+1}', 'sit', c+F*3.1+S*g+[0, 0, .45], -F, 'an eater') for i, g in enumerate((-1.75, -.95, .95, 1.75))]
    for n, a, b, l, w in (('guard', -217.2, -32.6, (.7, -.7), 'the toll guard, day and night'), ('cart', -215.4, -39.6, (-.7, .7), 'a cart stops here'), ('gate', -222.8, -38.9, (1, 0), 'the second guard, by the gate')): add('fort-toll', n, 'stand', at((a, b)), l, w)
    add('fort-jetty', 'watchman', 'stand', (-179., -22., JET[0]), (1, 0), 'the watch boat hand'); add('fort-jetty', 'mooring', 'mooring', (-181.5, -19.6, 0), (1, 0), 'the watch boat'); add('fort-jetty', 'door', 'stand', at((-223.4, -22.)), (1, 0), 'outside the north door')
    z = harbour.FORT_Z+.03; add('fort-services', 'workbench', 'thing', (-250., -19.2, z), (0, -1), 'armour workbench'); add('fort-services', 'shrine', 'thing', (-240., -19., z), (0, -1), 'small Imperial shrine'); add('fort-services', 'grindstone', 'thing', (-253.5, -19.4, z), (0, -1), 'grindstone'); u, yaw = ULV; add('ulvarys', 'name', 'thing', u+[0, 0, 2.6], front(yaw), "the family's name at the door"); d = next(r for r in p.refs if r[0] == 'NamePlate'); add('two-lanterns', 'name', 'thing', d[1], front(d[2]), "Llaros Seloth's name, beside his door, which has two iron lanterns")
    return out


def grounds(world, height):
    """Outdoor places beyond the city's own streets, in the form of draft/spaces.json."""
    rows = []; z = harbour.FORT_Z
    for k, use, why, holder, g, h, ways in (('QuestBerth', 'quay', 'the Saltrice Queen, her gangplank and the jetty beside her', 'the ship', sh.box(59.6, -48, 73, -44), DECK, [((60, -46), 'ShipQuay')]), ('SaltriceQueenDeck', 'deck', 'standing room on the ship', 'the ship', Polygon(deckline(.4, SHIP['castle']+.2)+np.array(SHIP['at'][:2])), SHIP['deck'], [((71.9, -48.9), 'QuestBerth')]), ('PublicBerth', 'quay', 'boats for hire', 'the boatman', sh.box(59.6, -96, 73, -92), DECK, [((60, -94), 'Arrival')]), ('FortYard', 'yard', 'drill, the quartermaster and the prisoners', 'Fort Thornmoth', sh.box(-263, -53, -227, -17), z, [((-226, -35), 'FortToll'), ((-264, -35), 'the world road'), ((-226, -22), 'FortJetty')]), ('FortToll', 'gate', 'the toll on the road', 'Fort Thornmoth', Polygon([(-224, -41), (-224, -29), (-216, -29), (-209, -40), (-213, -45)]), z, [((-224, -35), 'FortYard'), ((-211, -43), 'TollRoad')]), ('FortJetty', 'quay', "the watch boat, reached from the north door", 'Fort Thornmoth', sh.box(-193, -23.1, -178, -20.9), JET[0], [((-193, -22), 'FortYard')]), ('field-hist', 'shrine', 'worship at the Hist', 'the Argonians of Thorn', Point(-181, -92).buffer(18, 6).difference(Point(-181, -92).buffer(11, 6)).intersection(sh.box(-181, -92, -160, -70)), None, [((-170, -76), 'TollRoad')]), ('FieldShelter', 'yard', 'the labour the law sets', 'the Vicecanons', Point(-86, -163.4).buffer(4.4, 4), None, [((-83.5, -165.2), 'SouthRoad')])):
        c = np.array(g.representative_point().coords[0]); lv = lambda q: float(height(*q)) if h is None else h; w = [dict(at=world([*q, lv(q)]), **{'from': o}, main=i == 0) for i, (q, o) in enumerate(ways)]
        rows.append(dict(id=k, name=k, use=use, **{'for': why}, holder=holder, outline=[world(q) for q in np.array(sh.orient_polygons(g).exterior.coords)[:-1]], ground=round(lv(c)*70, 1), ways_in=w, ways=[dict(line=[v['at'], world([*c, lv(c)])], wide=2., **{'for': 'people'}) for v in w], pitches=[], walls=[], edges=[], cover=[], seams=[], views=[dict(eye=[*w[0]['at'][:2], round(w[0]['at'][2]+119, 1)], target=world([*c, lv(c)+1.5]))], outside=True, serves=serves(dict(SaltriceQueenDeck='saltrice-queen', FortToll='fort-toll', FortJetty='fort-jetty', FortYard='fort-services', FieldShelter='owing-work').get(k, k))))
    return rows


def vessel():
    """The ship as buildings.json has it: one lot, one door, a hold below and a cabin in the stern."""
    x, y, _ = SHIP['at']; P = deckline(.2)+[x, y]; c = SHIP['castle']; n = len(P)
    return dict(id='SaltriceQueen', role='SaltriceQueen', district='Island', style='ship', kind='ship', use='trading ship: hold, crew bunks and master cabin', occupants='master and a crew of three', operator='the ship master', player_can_enter=True, serves=['saltrice-queen'], lots=[dict(id='SaltriceQueen.0', outline=P.round(3).tolist(), floor=SHIP['deck'], foot=-1.5, storeys=[dict(floor=-.2, height=2.6), dict(floor=SHIP['deck'], height=2.4)], eave=SHIP['poop'], roof='deck', doors=[dict(id='SaltriceQueen.door', wall=None, at=[round(x+c-.22, 3), y, SHIP['deck']], outward=[1., 0.], width=1.1, height=2.1, opens_on='SaltriceQueenDeck', lock='master')], window_walls=[], walls=[dict(a=P[i].round(3).tolist(), b=P[(i+1) % n].round(3).tolist(), faces='open') for i in range(n)])],
        note='The upper storey is the stern cabin only, from the stern to 5.2 m aft of midships: about 5.4 by 5.6 m inside. The hold runs under the deck, about 17 by 5.4 m. Everything with section SaltriceQueen in refs.jsonl, the gangplank and door among them, goes together when she sails; the jetty is a separate model.')


def RICE():
    import scene; return scene.rice()


JET = [.75]; PLATE = -1; CARD = []; FOOD = []; ULV = []; SHELTER = (-87.4, -161.8, math.pi/4)
