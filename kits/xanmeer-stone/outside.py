"""What a xanmeer is built of, seen from outside. Every function gives one Mesh; the same arguments give the same piece.

Tiers are laid along the line of their top edge, which is on the module; the foot stands out from it by `batter(h)`. A run ends square on the
module, so any run, corner, breach and stair of one height meet. `who` is 'old' (before the Duskfall) or 'sleeper' (the Stone-Sleepers).
`state` is 'whole', 'worn' or, for a run, 'broken'.
"""
import math
import random

import numpy as np

import look
from lite import climber, craft, parts
from lite.mesh import Face, Mesh
from stones import SLAB, U, block, course, cuts, hull, noise, off, prism, rot, sweep, weather

WALL = dict(old='XanWall', sleeper='XanRed')
TRIM = dict(old='XanTrim', sleeper='XanPaint')
COPE, DEEP = .24, .62                       # the coping: how high, how deep
WORN = dict(whole=(.010, 0., .0), worn=(.030, .10, .16), broken=(.040, .30, .24))


def batter(h): return .13*h


def profile(h, who='old', band='fret'):
    """(rows for sweep, where the plinth ends): battered foot below, a framed band standing out above it, as on the pyramids of the Maya."""
    w, t, b = WALL[who], TRIM[who], batter(h)
    if h < 1.5:            # a low step: a plain foot under one framed line of carving
        k = h-COPE; e = k-.34 if h > .9 else k; return [(b, 0, .05, e, w, None)]+([(.05, e, .12, e, SLAB, .5), (.12, e, .12, e+.07, SLAB, None), (.12, e+.07, .03, e+.07, SLAB, .85), (.03, e+.07, .03, k, t, 'meander' if who == 'old' else 'fret')] if h > .9 else []), None
    e = max(.95, .52*h); r = .17; k = h-COPE; f0, f1 = e+r, k-r
    return [(b, 0, .03, e-.03, w, None), (.03, e-.03, .17, e, SLAB, .55), (.17, e, .17, e+r-.03, SLAB, None), (.17, e+r-.03, .14, e+r, SLAB, .95), (.14, e+r, .0, f0, SLAB, .8), (.0, f0, .0, f1, t, band), (.0, f1, .14, f1, SLAB, .42), (.14, f1, .17, f1+.03, SLAB, .8), (.17, f1+.03, .17, k, SLAB, None)], (f0, f1)


def tier(L=4*U, h=2.44, corner=None, who='old', state='whole', band='fret', seed=1):
    """A length of a step's face. corner: 'out' or 'in', then L is the length of each of its two arms and the corner stands at (L, 0)."""
    m = Mesh(); R = random.Random(f'tier{L:.2f}{h}{corner}{who}{state}{seed}'); path = [(0, 0), (L, 0)]+({'out': [(L, L)], 'in': [(L, -L)]}[corner] if corner else []); loose, gone, rough = WORN[state]; b = batter(h)
    rows, panel = profile(h, who, band); sweep(m, path, rows)
    line = off(path, 0.)
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); d = (c-a)/np.hypot(*(c-a)); n = np.array([d[1], -d[0]]); at = i and corner; ends = lambda o: (o if corner == 'out' else -o)
        s, e = (0 if not i else (ends(.22)-DEEP if corner == 'out' else ends(.22))), (np.hypot(*(c-a))+(ends(.22) if corner and i == 0 else 0))
        course(m, a+d*s, a+d*e, h-COPE, COPE, .22, DEEP, R, 1.25, .035, 'd' if state != 'whole' else 'kd', loose, gone, rough=rough)
        if state != 'whole': m.quad(SLAB, *[(*(a+n*q+d*(np.hypot(*(c-a)) if t else 0)), h-COPE) for q, t in ((.17, 0), (.17, 1), (-DEEP+.2, 1), (-DEEP+.2, 0))], None, .5)        # the bed the fallen stones have left
        s, e = (0 if not i else (ends(b+.14)-.3 if corner == 'out' else ends(b+.14))), np.hypot(*(c-a))+(ends(b+.14) if corner and i == 0 else 0)
        course(m, a+d*s, a+d*e, 0, .30, b+.14, .34, R, 1.5, .04, 'kd', loose, 0, rough=rough)
        if panel:           # uprights that part the band, one a two modules
            n_ = max(1, round(np.hypot(*(c-a))/(2*U)))
            for j in range(n_+1):
                x = np.hypot(*(c-a))*j/n_; x = min(max(x, .11), np.hypot(*(c-a))-.11)
                if corner == 'in' and x > np.hypot(*(c-a))-.4: continue
                q = a+d*x+n*.075; block(m, (*q, panel[0]-.01), (.22, .15, panel[1]-panel[0]+.02), rot(math.atan2(d[1], d[0])), .02, 'kdu', R=R)
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); d = (c-a)/np.hypot(*(c-a)); n = np.array([d[1], -d[0]]); more = d*(b if corner == 'out' and i == 0 else 0); less = -d*(b if corner == 'out' and i == 1 else 0)
        hull(m, [(*(p+n*o), z) for p in (a, c) for o, z in ((-.9, h), (.2, h), (-.9, 0))]+[(*(a+n*(b+.1)+less), 0), (*(c+n*(b+.1)+more), 0)])
    return weather(m)


def rubble(m, F, nx, ny, mat='XanRock', tone=.8, k=4.):
    """A broken surface from F(s, t) with s and t from 0 to 1, faceted."""
    S, T = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); P = np.array([[F(s, t) for s, t in zip(a, b)] for a, b in zip(S, T)]); UV = np.stack([P[..., 0]/k+P[..., 1]*.13, P[..., 2]/k+P[..., 1]/k*.8], -1); m.grid(mat, P, UV, tone*(1+.16*noise(P, 2.4).reshape(P.shape[:2]))[..., None]*np.ones(3), smooth=False)


def breach(L=4*U, h=2.44, who='old', bite=.72, deep=1.5, seed=1, spill=1.):
    """A run of the same length and height that has fallen in: its ends still stand in courses, its core shows, its stones lie before it."""
    m = Mesh(); R = random.Random(f'breach{L:.2f}{h}{seed}'); b = batter(h); rows, _ = profile(h, who); n = max(3, round(h/.44)); H = h/n; half = L*bite/2; mid = L/2+R.uniform(-.06, .06)*L
    edge = lambda s, z: half*(.42+.58*(z/h)**.8)+.18*math.sin(5*z+s*2+seed)
    face = lambda z: b+(.03-b)*min(z/(.52*h), 1)+(.10 if z > .55*h else 0)
    for i in range(n):
        z = i*H; e0, e1 = edge(-1, z+H/2), edge(1, z+H/2)
        for a, c, tip in ((0, mid-e0, 1), (mid+e1, L, 0)):
            if c-a < .12: continue
            q = cuts(R, c-a, .95, .22)
            for j, (s, e) in enumerate(zip(q, q[1:])):
                last = j == (len(q)-2 if tip else 0); D = .5+R.uniform(0, .5); block(m, (a+(s+e)/2, D/2-face(z+H/2)+R.uniform(-.02, .02), z), (e-s-.008, D, H-.006), rot(R.uniform(-.05, .05)*last), .032, 'd' if last else 'kd', SLAB if last or i == n-1 else WALL[who], R=R, rough=.30 if last else .08)
    lump = np.random.default_rng(seed+9).uniform(-1, 1, (9, 13))
    def core(s, t):
        x = .15+s*(L-.3); w = np.clip(1-abs(x-mid)/(half*.95), 0, 1)
        if t > .999: return x, deep+.45, h-.03
        t = t/.875; back = .18+deep*w**.6*(.30+.70*t); j = lump[int(t*8), int(s*12)]; return x, back+.13*j, max(0, t*h*(1-.10*w)+.10*j*(0 < t < 1)) if t < 1 else h-.30*w
    rubble(m, core, 12, 8)
    for i in range(int(9*spill*L/7)):                          # what came out of it
        far = R.random()**1.3; s = R.uniform(.35, 1.)*(1-.4*far); x = mid+R.uniform(-1, 1)*half*(.5+.8*far); y = .9-far*(3.0*spill+.4*h)-(b if far > .3 else 0); z = max(-.12*s, (.8-far*1.8)*h*.42) if y > -b else -.14*s
        A = rot(R.uniform(0, 6.3), R.uniform(-.5, .5), R.uniform(-.4, .4)); q = block(m, (x, y, z), (s*R.uniform(.9, 1.7), s*R.uniform(.6, 1.), s*.62), A, .04, '', R=R, rough=.25); hull(m, q)
    for s, e in ((0, mid-edge(-1, h/2)), (mid+edge(1, h/2), L)):
        if e-s > .3: hull(m, [(x, y, z) for x in (s, e) for y, z in ((-b, 0), (.9, 0), (-.05, h), (.9, h))])
    hull(m, [(mid-half, .25, 0), (mid+half, .25, 0), (mid-half, deep*.9, h*.95), (mid+half, deep*.9, h*.95), (mid-half, deep+.6, 0), (mid+half, deep+.6, 0)]); return weather(m)


def tumble(w=2.6, d=2., n=9, seed=1, big=.9):
    """A heap of fallen blocks to lie at the foot of anything broken."""
    m = Mesh(); R = random.Random(f'tumble{w}{d}{n}{seed}')
    for i in range(n):
        s = big*R.uniform(.45, 1.); r = R.random()**.7; a = R.uniform(0, 6.28); z = max(-.15*s, (.55-r)*big*1.0) if i > n//3 else -.12*s
        hull(m, block(m, (r*w/2*math.cos(a), r*d/2*math.sin(a), z), (s*R.uniform(.9, 1.6), s*R.uniform(.6, 1.), s*.6), rot(R.uniform(0, 6.3), R.uniform(-.45, .45), R.uniform(-.35, .35)), .045, '', R=R, rough=.28))
    return weather(m)


def cheek(m, x, w, y0, z0, y1, z1, R, rise=.34, who='old', loose=.01, down=None):
    """The sloped side of a stair at x: its coping of long stones over a wall. It falls from (y0, z0) at the head to (y1, z1) at the foot."""
    L = math.hypot(y1-y0, z1-z0); p = math.atan2(z1-z0, y0-y1); q = cuts(R, L, 1.5); f = lambda s: (x, y0+(y1-y0)*s/L, z0+(z1-z0)*s/L)
    A = np.stack([np.array([0, (y1-y0)/L, (z1-z0)/L]), np.array([1., 0, 0]), np.cross([0, (y1-y0)/L, (z1-z0)/L], [1., 0, 0])], 1)
    if A[2, 2] < 0: A[:, 1:] *= -1
    for s, e in zip(q, q[1:]): c = np.array(f((s+e)/2))+A[:, 2]*(rise-.26+R.uniform(-1, 1)*loose); block(m, c, (e-s-.008, w+.10+R.uniform(-1, 1)*loose, .26), A, .04, 'd', R=R)
    low = min(z0, z1) if down is None else down
    for s in (-1, 1):
        X = x+s*w/2; a, b = (X, y0, z0+rise-.2), (X, y1, z1+rise-.2); c, d = (X, y1, low), (X, y0, low); Q = [d, c, b, a] if s > 0 else [a, b, c, d]; Q = Q if s < 0 else [d, a, b, c]; P = np.array([d, c, b, a] if s < 0 else [c, d, a, b], float); n = np.cross(P[1]-P[0], P[2]-P[0]); P = P if n[0]*s > 0 else P[::-1]
        m.poly(WALL[who], P, np.stack([P[:, 1]/4, P[:, 2]/4], 1), .92)
    m.quad(WALL[who], (x-w/2, y1, low), (x+w/2, y1, low), (x+w/2, y1, z1+rise-.1), (x-w/2, y1, z1+rise-.1), None, .9)
    hull(m, [(x+i*w/2, y, z) for i in (-1, 1) for y, z in ((y0, z0+rise), (y1, z1+rise), (y1, low), (y0, low))])


def flight(w=2*U, h=2.44, rise=.203, going=.30, cheeks=.52, who='old', state='whole', down=0., seed=1):
    """A stair that comes down from the line of a tier's edge towards you. cheeks: the width of its two sloped sides, 0 for none. down: how far below its foot it runs on, into water."""
    m = Mesh(); R = random.Random(f'flight{w:.2f}{h}{state}{seed}'); n = max(1, round(h/rise)); r = h/n; k = n+round(down/r); loose = WORN[state][0]
    for i in range(k):
        z = h-i*r; y = -i*going; q = cuts(R, w, 1.35, .2) if k <= 40 else [0, w]
        for s, e in zip(q, q[1:]):
            t = R.uniform(.88, 1.06); dz = R.uniform(-1, .2)*loose*.7; o = R.random(); a, b = s-w/2, e-w/2; c = .025+(.03*R.random() if state != 'whole' else 0); g = lambda x, v: (x/4+o, v/4+o*3)
            f = [(a, y+.03, z+dz), (a, y-going+c, z+dz), (a, y-going, z-c+dz), (a, y-going, z-r-.02)]; F = [(b, *v[1:]) for v in f]; run = [0, going-c, going-c+c*1.4, going+r]
            for j in range(3): m.quad(SLAB, f[j+1], F[j+1], F[j], f[j], [g(a, -run[j+1]), g(b, -run[j+1]), g(b, -run[j]), g(a, -run[j])], t*(1. if j < 2 else np.array([.42, .42, .86, .86])))
    m.steps = [(0, -(i+.5)*going, h-i*r-.3, w, going, .6, 0.) for i in range(k)]+[(g*(w/2+cheeks/2), -(i+1)*going, h-i*r+.0-.5, cheeks, 2*going, 1.5, 0.) for i in range(0, k, 2) for g in ((-1, 1) if cheeks else ())]       # for a check that reads boxes only
    run, H = k*going, k*r; hull(m, [(x, y, z) for x in (-w/2, w/2) for y, z in ((.3, h), (-going*.5, h), (-run-going*.5, h-H), (.3, h-H))])
    if cheeks:
        for s in (-1, 1): cheek(m, s*(w/2+cheeks/2), cheeks, .1, h+.02, -run-.05, h-H+.10, R, who=who, loose=loose, down=h-H)
    return weather(m, foot=min(0, h-H))


def newel(w=.72, h=.95, who='old', seed=1):
    """The block that ends a stair's side, and carries a head or a bowl."""
    m = Mesh(); R = random.Random(f'newel{w}{h}{seed}'); block(m, (0, 0, 0), (w+.14, w+.14, .20), None, .035, 'd', R=R); block(m, (0, 0, .20), (w, w, h-.40), None, .03, 'du', R=R, taper=.04); block(m, (0, 0, h-.20), (w+.10, w+.10, .20), None, .035, 'd', R=R); m.solid((0, 0, h/2), (w+.08, w+.08, h)); return weather(m)


def paving(w=2*U, d=2*U, seed=1, lie=.010):
    """Flags, a corner at the origin. Laid as one skin that rises and dips a little, as old paving does."""
    m = Mesh(); nx, ny = max(1, round(w/U)), max(1, round(d/U)); X, Y = np.meshgrid(np.linspace(0, w, nx+1), np.linspace(0, d, ny+1)); r = np.random.default_rng(seed); Z = r.uniform(-1, .3, X.shape)*lie; Z[[0, -1]] = 0; Z[:, [0, -1]] = 0
    P = np.stack([X, Y, Z], -1); m.grid('XanFlag', P, np.stack([X/4, Y/4], -1)+r.integers(0, 4, 2)*.25, np.clip(.94+.10*noise(P, .8, seed), 0, 1).reshape(X.shape)[..., None]*np.ones(3)); m.solid((w/2, d/2, -.2), (w, d, .4)); return m


def kerb(L=2*U, h=.24, seed=1, w=.5):
    """The edge of a court or a causeway."""
    m = Mesh(); course(m, (0, 0), (L, 0), 0, h, 0, w, random.Random(f'kerb{L}{seed}'), 1.2, .04, 'd', .02, rough=.1); m.solid((L/2, w/2, h/2), (L, w, h)); return weather(m)


def _hole(m, f, s, h0, w, high, lean, deep, R, who, back=None, door=True, lintel='glyph'):
    """An opening that narrows upwards, its jambs and lintel single stones, its reveal drawn. Gives its outline for the wall."""
    t = w/2-lean*high; o = [(s-w/2, h0), (s+w/2, h0), (s+t, h0+high), (s-t, h0+high)]; O = [f.at(*q, .0) for q in o]; I = [f.at(*q, -deep) for q in o]; run = 0.
    for i in ((1, 2, 3) if door else range(4)):
        j = (i+1) % 4; d = np.linalg.norm(O[j]-O[i]); m.quad(SLAB, O[i], O[j], I[j], I[i], [(run/4, 0), ((run+d)/4, 0), ((run+d)/4, deep/4), (run/4, deep/4)], np.array([.8, .8, .5, .5])); run += d
    if back: m.quad(back, *I, [(0, 0), (w, 0), (w, high), (0, high)] if back == 'XanGlow' else None, 1. if back == 'XanGlow' else .12)
    y = f.yaw(); J = .34 if door else .22; A = rot(y)
    for g in (-1, 1):
        n = 2 if door else 1
        for i in range(n):
            z0, z1 = high*i/n, high*(i+1)/n; zz = (z0+z1)/2; x = s+g*(w/2-lean*zz+J/2-.01); B = A @ rot(0, 0, 0); q = f.at(x, h0+z0, .06-.13); L = A @ np.array([[1, 0, -g*lean], [0, 1, 0], [0, 0, 1.]]); block(m, q, (J+(.08 if i == 0 and door else 0), .26, z1-z0), L, .03, 'k', R=R, rough=.04)
    W = 2*(w/2-lean*high)+2*J+.42; tall = .46 if door else .26; block(m, f.at(s, h0+high, .09-.16), (W, .32, tall), A, .035, 'k', R=R, rough=.04)
    if door and lintel:
        v0, v1, z = look.BAND[lintel]; b = tall-.12; k = z/b/4; u = R.random(); m.quad(TRIM[who], *[f.at(s+x*(W/2-.10), h0+high+.06+q*b, .10) for x, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(u, v0), (u+(W-.2)*k, v0), (u+(W-.2)*k, v1), (u, v1)], 1.05)
    if not door: block(m, f.at(s, h0-.14, .10-.15), (w+.5, .30, .14), A, .03, 'k', R=R)
    return [(s-w/2, h0), (s+w/2, h0), (s+t, h0+high), (s-t, h0+high)]


DOOR = 1.24, 2.36                      # the clear opening at the foot, as at Tsonac: its leaf fits
LEAF = 1.20, 2.32, .09


def house(w=4*U, d=3*U, h=3.05, doors=((0, .5),), windows=(), who='sleeper', state='whole', crown='wave', parapet=.55, walls=(0, 1, 2, 3), blind=(), seed=1, open_doors=False, roof=True):
    """A house of one mass: battered walls, a painted crown, a flat roof with a parapet. Its middle is the origin. Sides 0 front (-y), 1 right, 2 back, 3 left.

    doors, windows, blind (a niche cut in the wall): (side, share along it[, sill, wide, high]). walls: the sides that are built, for a house let into a step. roof=False: a ruin open to the sky, with its inner faces and its floor.
    """
    m = Mesh(); R = random.Random(f'house{w:.2f}{d:.2f}{h}{doors}{windows}{who}{seed}'); loose, gone, rough = WORN[state]; b = .05*h
    c = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; low = off(c, b, True); top = h
    for i in walls:
        j = (i+1) % 4; f = Face((*low[i], 0), (*low[j], 0), (*c[i], h), (*c[j], h)); f.u0 = R.uniform(0, 4); H = []
        for q in doors:
            if q[0] == i: H.append(_hole(m, f, f.L*q[1], 0, *DOOR, .035, .46, R, who, back=None if open_doors else SLAB))
        for q in windows:
            if q[0] == i: z, ww, hh = (*q[2:], 1.15, .62, .82)[:3] if len(q) > 2 else (1.15, .62, .82); H.append(_hole(m, f, f.L*q[1], z, ww, hh, .05, .30, R, who, 'XanGlow', False))
        for q in blind:
            if q[0] == i: H.append(_hole(m, f, f.L*q[1], 1.05, .60, .70, .05, .34, R, who, SLAB, False))
        parts.panel(m, f, WALL[who], H, tint=lambda P: np.ones((len(P), 3)))
    if h <= 1: m.poly(SLAB, [(*q, 0) for q in low][::-1], None, .5)         # a roof on posts: its underside
    for i in walls:
        j = (i+1) % 4; a, e = np.array(low[i]), np.array(low[j]); u = (e-a)/np.hypot(*(e-a)); gaps = sorted((np.hypot(*(e-a))*q[1]-DOOR[0]/2-.40, np.hypot(*(e-a))*q[1]+DOOR[0]/2+.40) for q in doors if q[0] == i); s = -.12
        for g0, g1 in [*gaps, (np.hypot(*(e-a))+.12, 0)]:
            if g0-s > .2 and h > 1: course(m, a+u*s, a+u*g0, 0, .36, .12, .30, R, 1.2, .04, 'kd', loose, rough=rough)
            s = g1
    ring = [c[i] for i in range(4)]
    v = look.BAND[crown][2]*.92; z = h-.10; t = TRIM[who]
    path = ring if len(walls) == 4 else [c[i] for i in walls]+[c[(walls[-1]+1) % 4]]; shut = len(walls) == 4
    sweep(m, path, [(.0, z-.12, .10, z-.12, SLAB, .5), (.10, z-.12, .10, z, SLAB, None), (.10, z, .06, z, SLAB, .9), (.06, z, .06, z+v, t, crown), (.06, z+v, .12, z+v, SLAB, .5), (.17, z+v, .17, z+v+.20, SLAB, .45), (-.10, z+v+.18, -.10, z+v+.18+parapet*.86, SLAB, .45), (-.26, z+v+.18+parapet*.86, -.26, z+v+.18, SLAB, .45)], shut)
    z += v; k = len(path) if shut else len(path)-1
    for i in range(k):
        a, e = np.array(path[i], float), np.array(path[(i+1) % len(path)], float); u = (e-a)/np.hypot(*(e-a)); L = np.hypot(*(e-a)); course(m, a-u*.26*(shut or i > 0), a+u*(L-(.40 if shut or i < k-1 else 0)), z, .26, .26, .66, R, 1.5, .045, 'd', loose, 0, rough=rough)
        course(m, a-u*.02*(shut or i > 0), a+u*(L-(.44 if shut or i < k-1 else 0)), z+.24, parapet-.02, .02, .42, R, 1.4, .045, 'd', loose*1.5, gone, rough=rough+.05)
        n = max(1, round(L/(2.4*U)))
        for j in range(n+(0 if shut else 1)): q = a+u*(.20+(L-.4)*j/n)+np.array([-u[1], u[0]])*.20; block(m, (*q, z+.24), (.52, .52, parapet+.12), rot(math.atan2(u[1], u[0])), .04, 'd', R=R, rough=rough); block(m, (*q, z+.24+parapet+.12), (.34, .34, .16), rot(math.atan2(u[1], u[0])), .04, 'd', R=R, rough=rough)       # stepped posts
    flat, roof = roof, z+.22
    if flat: m.poly('XanFlag', [(x*(1-.3/w), y*(1-.3/d), roof) for x, y in c], None, .95)
    else:
        n = [(-w/2+.56, -d/2+.56), (w/2-.56, -d/2+.56), (w/2-.56, d/2-.56), (-w/2+.56, d/2-.56)]; m.poly('XanFlag', [(*q, .03) for q in n], None, .85); m.solid((0, 0, -.17), (w, d, .4))
        for i in walls:
            j = (i+1) % 4; f = Face((*n[j], 0), (*n[i], 0), (*n[j], roof+.05), (*n[i], roof+.05)); H = []
            for q in doors:
                if q[0] == i: x = f.L-(np.hypot(*(np.array(low[j])-low[i]))*q[1]-(.56+b)); t = DOOR[0]/2-.035*DOOR[1]; H.append([(x-DOOR[0]/2, 0), (x+DOOR[0]/2, 0), (x+t, DOOR[1]), (x-t, DOOR[1])]); o = [f.at(*v) for v in H[-1]]; I = [f.at(*v, -.16) for v in H[-1]]; [m.quad(SLAB, o[a], o[(a+1) % 4], I[(a+1) % 4], I[a], None, .7) for a in (1, 2, 3)]
            parts.panel(m, f, 'XanInner', H, tint=lambda P: np.full((len(P), 3), .92))
    m.roof = roof; deep = .55
    for i in walls:                                 # the walls are solid, and a doorway that is open is open
        j = (i+1) % 4; a, e = np.array(c[i]), np.array(c[j]); L = np.hypot(*(e-a)); u = (e-a)/L; n = np.array([u[1], -u[0]]); y = math.atan2(u[1], u[0]); s = 0.
        for q in sorted((q[1]*L for q in doors if q[0] == i)) if open_doors else []: m.solid((*(a+u*(s+q-.62)/2-n*(deep/2-b*.5)), h/2), (q-.62-s, deep+b, h), y); m.solid((*(a+u*q-n*(deep/2-b*.5)), (h+DOOR[1])/2), (1.24, deep+b, h-DOOR[1]), y); s = q+.62
        m.solid((*(a+u*(s+L)/2-n*(deep/2-b*.5)), h/2), (L-s, deep+b, h), y); m.solid((*(a+u*L/2-n*.1), roof+(parapet+.1)/2), (L+.3, .5, parapet+.1), y)
    if flat: m.solid((0, 0, roof-.3), (w, d, .6))
    return weather(m, green=.42 if who == 'old' else .28)


def leaf():
    """The door's own leaf: a slab of planks bound with bronze. Its hinge is the origin, it runs along +x."""
    m = Mesh(); w, h, t = LEAF; R = random.Random('leaf'); q = cuts(R, w, .24, .12)
    for i, (a, b) in enumerate(zip(q, q[1:])): craft.member(m, ((a+b)/2, 0, 0), ((a+b)/2, 0, h), b-a-.006, t-.02, look.WOOD, f'board{i % 4}', col=.78, seed=i, up=(0, 1, 0))
    for z in (.42, 1.2, 1.95):
        for s in (-1, 1): block(m, (w/2, s*(t/2-.004), z), (w-.03, .022, .13), None, .006, '', 'XanMetal', .9, R)
    m.solid((w/2, 0, h/2), (w, t, h)); return m


def portal(w=2.1, h=3.1, who='old', lintel='eye', teeth=0, seed=1, deep=1.1):
    """A gateway that stands by itself or against a wall: two battered piers, a lintel of one stone, a carved band. teeth: fangs hanging from it."""
    m = Mesh(); R = random.Random(f'portal{w}{h}{who}{lintel}{teeth}{seed}')
    for s in (-1, 1):
        z = 0.; x = s*(w/2+.52)
        block(m, (x+s*.03, 0, 0), (1.24, deep+.24, .32), None, .045, 'd', R=R, rough=.1); z = .32
        while z < h-.05: q = min(R.uniform(.55, .85), h-z); q = h-z if h-z-q < .3 else q; block(m, (x+R.uniform(-.015, .015)+s*.05*(1-z/h), R.uniform(-.015, .015), z), (1.02+.12*(1-z/h), deep+.10*(1-z/h), q-.006), None, .04, 'd', R=R, rough=.12); z += q
        hull(m, [(x+i*.62, y*(deep/2+.1), k) for i in (-1, 1) for y in (-1, 1) for k in (0, h)])
        x0, y0, x1, y1 = look.PANEL[('keeper', 'tree', 'serpent', 'maze')[(seed+(s > 0)) % 4]]
        for f in (-1, 1): Q = [(x+f*a*-1*-.36, f*(deep/2+.075), b) for a, b in ((-1, .55), (1, .55), (1, .55+1.44), (-1, .55+1.44))]; Q = Q if f < 0 else [(2*x-q[0], q[1], q[2]) for q in Q]; Q = [(q[0], q[1], q[2]) for q in Q]; m.quad('XanRelief', *(Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0 else Q[::-1]), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)] if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0 else [(x0, y1), (x1, y1), (x1, y0), (x0, y0)], 1.1)
    W = w+2.5; block(m, (0, 0, h), (W, deep+.16, .74), None, .05, '', R=R, rough=.06); v0, v1, z = look.BAND[lintel]; k = z/.56/4
    for f in (-1, 1): Q = [(-f*-1*a*(W/2-.12), f*(deep/2+.09), h+.09+b*.56) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; Q = Q if f < 0 else [(-q[0], q[1], q[2]) for q in Q]; g = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1]*f > 0; uv = [(0, v0), (W*k, v0), (W*k, v1), (0, v1)]; m.quad(TRIM[who], *(Q if g else Q[::-1]), uv if g else uv[::-1], 1.05)
    block(m, (0, 0, h+.74), (W+.34, deep+.44, .26), None, .05, '', R=R, rough=.08); block(m, (0, 0, h+1.0), (W*.52, deep*.8, .34), None, .05, 'd', R=R, rough=.1); m.solid((0, 0, h+.5), (W, deep+.2, 1.))
    for i in range(teeth): x = (i-(teeth-1)/2)*w/teeth; long = .62-.16*abs(i-(teeth-1)/2)/max(1, teeth/2); block(m, (x, 0, h+.01), (.30, .34, long), rot(0, 0, math.pi), .03, 'd', R=R, taper=.82)
    return weather(m)


def pier(h=3.66, w=.92, who='old', panel='serpent', state='whole', seed=1):
    """A square pier of single stones, wider at the foot, with a carved face and a stepped head."""
    m = Mesh(); R = random.Random(f'pier{h}{w}{who}{panel}{seed}'); loose, _, rough = WORN[state]; block(m, (0, 0, 0), (w+.30, w+.30, .30), None, .045, 'd', R=R, rough=rough); block(m, (0, 0, .30), (w+.14, w+.14, .22), None, .04, 'd', R=R, rough=rough); z = .52; top = h-.60; n = max(2, round((top-z)/.72))
    for i in range(n): t = 1-.10*i/n; block(m, (R.uniform(-1, 1)*loose, R.uniform(-1, 1)*loose, z+(top-z)*i/n), (w*t, w*t, (top-z)/n-.005), None, .035, 'd', R=R, rough=rough)
    if panel:
        x0, y0, x1, y1 = look.PANEL[panel]; a, b = w*.33, min(top-z-.2, w*1.32)
        for i in range(4): A = rot(i*math.pi/2); m.quad('XanRelief', *[A @ np.array((s*a, -w/2-.012+.05*w*q*b/(top-z), z+.10+q*b)) for s, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.1)
    for k, (o, q) in enumerate(((.06, .16), (.24, .18), (.44, .26))): block(m, (0, 0, top+sum((.16, .18, .26)[:k])), (w+o, w+o, q), None, .04, '', R=R, rough=rough*.6)
    m.solid((0, 0, h/2), (w+.05, w+.05, h)); return weather(m)


def drum(r=2.4, h=3.66, who='old', taper=.0, band=None, n=20, seed=1, cope=True):
    """A round wall of coursed stone, for a tower or a column: it stacks. band: a carved ring at its head."""
    m = Mesh(); R = random.Random(f'drum{r}{h}{seed}'); a = np.linspace(0, math.tau, n+1); k = round(math.tau*r/4)/n; r1 = r-taper; top = h-(.26 if cope else 0)
    m.lathe(WALL[who], (0, 0, 0), [(r, 0), (r+(r1-r)*.5, top*.5), (r1, top)], n, wraps=max(1, round(math.tau*r/4)), smooth=True)
    if band: v0, v1, z = look.BAND[band]; t = z*1.15; w = max(1, round(math.tau*r1*z/t/4)); [m.quad(TRIM[who], *[((r1+.05)*math.cos(q), (r1+.05)*math.sin(q), top-.16-t*(1-v)) for q, v in ((a[i], 0), (a[i+1], 0), (a[i+1], 1), (a[i], 1))], [(w*i/n, v0), (w*(i+1)/n, v0), (w*(i+1)/n, v1), (w*i/n, v1)]) for i in range(n)]
    if cope:
        c = max(8, round(math.tau*r1/1.25))
        for i in range(c): q = math.tau*(i+.5)/c; block(m, ((r1-.12)*math.cos(q), (r1-.12)*math.sin(q), top+R.uniform(-.01, .01)), (math.tau*(r1+.14)/c-.01, .62, .26), rot(q+math.pi/2), .04, '', R=R, rough=.08)
    for i in range(8): q = math.tau*(i+.5)/8; m.solid(((r-.5)*math.cos(q), (r-.5)*math.sin(q), h/2), (2*r*math.tan(math.pi/8), 1., h), q+math.pi/2)
    return weather(m)


def channel(L=2*U, w=.55, seed=1, spout=False):
    """A dry stone water channel; the water in it, and its fall from the spout, are the game's own."""
    m = Mesh(); R = random.Random(f'channel{L}{seed}{spout}')
    for s in (-1, 1): course(m, (0, s*(w/2+.17)+.17), (L, s*(w/2+.17)+.17), 0, .40, 0, .34, R, 1.1, .035, 'd', .015, rough=.1); m.solid((L/2, s*(w/2+.17), .2), (L, .34, .4))
    m.quad(SLAB, (0, -w/2-.05, .12), (L, -w/2-.05, .12), (L, w/2+.05, .12), (0, w/2+.05, .12), None, .55); m.solid((L/2, 0, 0), (L, w, .24))
    if spout: block(m, (L+.42, 0, -.06), (1.0, w+.30, .20), None, .04, '', R=R); [block(m, (L+.42, s*(w/2+.06), .14), (1.0, .16, .20), None, .035, 'd', R=R) for s in (-1, 1)]; m.solid((L+.42, 0, .04), (1., w+.3, .2))
    return weather(m)


def quay(L=4*U, h=2.2, who='sleeper', steps=0, seed=1):
    """The river's edge: a wall of great blocks with a lip, ground behind it. steps: how many modules of it are a stair down to the water."""
    m = Mesh(); R = random.Random(f'quay{L}{h}{steps}{seed}'); sweep(m, [(0, 0), (L, 0)], [(.16, -h, .02, -.30, WALL[who], None)]); course(m, (0, 0), (L, 0), -.30, .32, .16, .8, R, 1.4, .05, 'd', .02, rough=.12); hull(m, [(x, y, z) for x in (0, L) for y, z in ((-.16, -h), (.8, -h), (-.1, .02), (.8, .02))]); return weather(m, foot=-h)


def mooring(seed=1):
    """A mooring stone with a rope's groove."""
    m = Mesh(); R = random.Random(f'mooring{seed}'); block(m, (0, 0, -.3), (.42, .42, .78), None, .06, 'd', R=R); block(m, (0, 0, .48), (.32, .32, .10), None, .02, 'du', R=R); block(m, (0, 0, .58), (.46, .46, .22), None, .07, '', R=R); m.solid((0, 0, .25), (.44, .44, 1.1)); craft.turns(m, (0, 0, .53), (0, 0, 1), .33, .33, 3, .022, look.REED, 'rope', up=(1, 0, 0)); return weather(m)


def creeper(L=3., h=2.4, seed=1, full=.8):
    """Green that hangs over a step's edge, on a run that starts at the origin and looks towards -y. A model of its own, laid on any tier."""
    m = Mesh(); f = Face((0, -.24, 0), (L, -.24, 0), (0, -.24, h), (L, -.24, h)); from sheets import leaf as lf; c = climber.Look(cells=lf.cells(look.LEAF), leaf='XanLeaf', stem='XanWood', flower=.0, full=full, size=1.1); climber.spill(m, f, .1, L-.1, c, drop=min(h*.8, 1.9), back=.35, seed=seed); return m


PIECES = {f.__name__: f for f in (tier, breach, tumble, flight, newel, paving, kerb, house, leaf, portal, pier, drum, channel, quay, mooring, creeper)}


def storey(crown='wave'):
    """The height to give `house` so that its flat roof lies one storey, 3.66 m, over its foot: the next street."""
    return round(2*U-.12-look.BAND[crown][2]*.92, 4)


def loggia(L=4*U, d=3*U, crown='eye', who='sleeper', bays=3, parapet=.55, sides=(1, 1), seed=1):
    """An open-fronted room under a street: piers before, a back and side walls of the same stone, a flat roof one storey up. Its front line is y 0, it runs from x 0."""
    from inside import wall as inner, ceiling
    m = Mesh(); R = random.Random(f'loggia{L}{d}{crown}{bays}{seed}'); h = storey(crown); low = 2.70; w = .62
    def add(p, at, yaw=0.): m.add(p, at, yaw)
    add(inner(L=round(L-.9, 4), h=low+.5, kind=who, band=None, seed=seed, niches=((round((L-.9)*.5, 3), 1.05, 1.1, .8, .36),)), (.45, d-.5, 0)); add(inner(L=round(d-.7, 4), h=low+.5, kind=who, band=None, seed=seed+1), (.45, .2, 0), math.pi/2); add(inner(L=round(d-.7, 4), h=low+.5, kind=who, band=None, seed=seed+2), (L-.45, d-.5, 0), -math.pi/2)
    add(ceiling(round(L-.6, 4), round(d-.5, 4), who, 0, seed), (.3, .1, low+.36)); m.quad('XanFlag', (.4, -.06, .02), (L-.4, -.06, .02), (L-.4, d-.45, .02), (.4, d-.45, .02), None, .85); m.solid((L/2, d/2, -.18), (L, d, .4))
    n = bays; xs = [w/2+.10+(L-w-.2)*i/n for i in range(n+1)]
    for i, x in enumerate(xs):
        block(m, (x, .28, 0), (w+.22, w+.22, .26), None, .04, 'd', R=R); block(m, (x, .28, .26), (w, w, low-.62), None, .035, 'du', R=R, taper=.08); block(m, (x, .28, low-.36), (w+.06, w+.06, .14), None, .03, '', R=R); block(m, (x, .28, low-.22), (w+.34, w+.12, .24), None, .04, '', R=R); m.solid((x, .28, low/2), (w+.05, w+.05, low))
        x0, y0, x1, y1 = look.PANEL['tree' if i % 2 else 'keeper']; m.quad('XanRelief', *[(x+s*w*.32, .28-w/2-.008+.03*q, .42+q*w*1.28) for s, q in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1.05)
    course(m, (0, 0), (L, 0), low, h-.22-low+.02, .02, .62, R, 1.9, .04, '', .006); v = look.BAND[crown][2]*.92; z = h-.10
    sweep(m, [(0, 0), (L, 0)], [(.0, z-.12, .10, z-.12, SLAB, .5), (.10, z-.12, .10, z, SLAB, None), (.10, z, .06, z, SLAB, .9), (.06, z, .06, z+v, TRIM[who], crown), (.06, z+v, .12, z+v, SLAB, .5), (.17, z+v, .17, z+v+.20, SLAB, .45), (-.26, z+v+.18+parapet*.86, -.26, z+v+.18, SLAB, .45)]); z += v
    course(m, (0, 0), (L, 0), z, .26, .26, .66, R, 1.5, .045, 'd', .010); course(m, (.02, 0), (L-.02, 0), z+.24, parapet-.02, .02, .42, R, 1.4, .045, 'd', .015)
    m.quad('XanFlag', (0, .1, z+.22), (L, .1, z+.22), (L, d, z+.22), (0, d, z+.22), None, .95); m.solid((L/2, .3, (low+z+.22)/2), (L, .6, z+.22-low)); m.solid((L/2, d/2, z), (L, d, .44)); m.solid((L/2, .2, z+.22+(parapet+.1)/2), (L, .45, parapet+.1))
    for s, k in ((0, sides[0]), (1, sides[1])):
        if k: X = L if s else 0; q = [(X, 0, 0), (X, d, 0), (X, d, z+.2), (X, 0, z+.2)]; m.quad(WALL[who], *(q if s else q[::-1]), None, .92)
    for x in (.22, L-.22): m.solid((x, d/2, low/2), (.44, d, low))
    m.solid((L/2, d-.25, low/2), (L, .5, low)); return weather(m, green=.2)


def crane(seed=1):
    """The masons' tread-wheel crane of Tsonac, from the shared proof of it, in this kit's timber and stone. It lifts over the water to +x."""
    import sys
    sys.path.append(str(look.ROOT/'tools'))
    import cranes_proof as cp
    pins = craft.Stock('XanMetal', {**look.BRONZE.rows, 'a': look.BRONZE.rows['bar']}, 1., 'bronze'); cp.stocks = lambda: (look.WOOD, pins, look.REED); m = Mesh(); cp.tsonac(m); rows = m.parts.pop('block'); m.parts[SLAB] = [(P, UV, C*.95, N) for P, UV, C, N in rows]; m.solid((-.3, 0, 1.6), (3.6, 2.4, 3.2)); return m


def fall(w=1.1, h=3.4, seed=1):
    """Falling water for our own pictures. In the game the game's own fall stands here."""
    m = Mesh(); n = 7
    for k, (o, t) in enumerate(((.0, 1.), (.10, .7))):
        S = np.linspace(-w/2, w/2, 6); T = np.linspace(0, 1, n); P = np.array([[(s*(1+.12*t_), -o-.42*math.sqrt(t_)-.03*math.cos(9*s+k*2), h*(1-t_)) for s in S] for t_ in T]); UV = np.array([[(s/w*.5+.5*k+.5, 1-t_*h/4) for s in S] for t_ in T]); m.grid('XanFall', P, UV, np.ones(3)*t, flip=True)
    return m


PIECES.update({f.__name__: f for f in (loggia, crane, fall)})


EARTH = np.array([.40, .31, .22])


def bed(L=2*U, w=.95, h=.44, seed=1):
    """A stone-edged bed of earth for a roof or a court. What grows in it are rows of `plants`."""
    m = Mesh(); R = random.Random(f'bed{L}{w}{seed}'); t = .20
    for i in range(4):
        A = rot(i*math.pi/2); a, y = ((L, w) if i % 2 == 0 else (w-2*t, L)); q = cuts(R, a, .95)
        for s, e in zip(q, q[1:]): block(m, A @ np.array(((s+e)/2-a/2, -y/2+t/2, 0)), (e-s-.008, t, h), A, .035, 'd', R=R, rough=.10)
        m.solid(A @ np.array((0, -y/2+t/2, h/2)), (a, t, h), i*math.pi/2)
    n = max(2, round(L/.6)); X = np.linspace(-L/2+t-.02, L/2-t+.02, n+1); g = np.random.default_rng(seed); P = np.array([[(x, y, h-.09+g.uniform(-.03, .04)) for x in X] for y in (-w/2+t-.02, 0, w/2-t+.02)]); m.grid('XanRock', P, P[..., :2]/2, EARTH*.9); m.solid((0, 0, h/2-.06), (L-.1, w-.1, h-.12)); return weather(m, damp=.3, green=.35)


def crossing(w=1.0, wide=1.5, h=.40, seed=1):
    """Two slabs over a channel, with a step up on each side: a way across for feet."""
    m = Mesh(); R = random.Random(f'cross{w}{wide}{seed}'); k = w+.9
    for i in (-1, 1): block(m, (0, i*wide/4, h+.005), (k, wide/2-.01, .13), None, .03, '', R=R, rough=.05); block(m, (i*(k/2+.17), 0, 0), (.42, wide, .27), None, .04, 'd', R=R, rough=.08); m.solid((i*(k/2+.17), 0, .135), (.42, wide, .27))
    m.solid((0, 0, h+.07), (k, wide, .13)); return weather(m, damp=.3, green=.2)


def flue(h=.85, seed=1):
    """The head of a smoke-hole in a roof that people walk on: a square stone collar with a slab on four stubs."""
    m = Mesh(); R = random.Random(f'flue{h}{seed}')
    for i in range(4): A = rot(i*math.pi/2); block(m, A @ np.array((.11, -.36, 0)), (.72, .22, h-.30), A, .03, 'd', R=R, rough=.06); block(m, A @ np.array((.36, -.36, h-.30)), (.18, .18, .20), A, .02, 'd', R=R)
    m.quad(SLAB, (-.26, -.26, h-.45), (.26, -.26, h-.45), (.26, .26, h-.45), (-.26, .26, h-.45), None, .10); block(m, (0, 0, h-.10), (1.12, 1.12, .12), None, .035, '', R=R, rough=.06); m.solid((0, 0, h/2), (.96, .96, h)); return weather(m, damp=.2, green=.15)


PIECES.update({f.__name__: f for f in (bed, crossing, flue)})


def ramp(L=4*U, w=2*U, h=2.44, seed=1):
    """A way for sledges, from its head at y 0 down towards you: packed rubble between kerbs, with the ruts of the runners."""
    m = Mesh(); R = random.Random(f'ramp{L}{w}{h}{seed}'); n = max(3, round(L/.9)); g = np.random.default_rng(seed); X = np.array([-w/2, -w*.31, -w*.24, -w*.12, 0, w*.12, w*.24, w*.31, w/2]); D = np.array([0, .02, -.07, .01, .03, .01, -.07, .02, 0]); P = np.array([[(x, -L*i/n, h*(1-i/n)+d+(g.uniform(-.03, .03) if 0 < i < n else 0)) for x, d in zip(X, D)] for i in range(n+1)]); m.grid('XanRock', P[:, ::-1], P[:, ::-1, :2]/4, .85*(1+.12*noise(P, 1.6).reshape(P.shape[:2]))[..., None]*np.ones(3), smooth=False)
    for s in (-1, 1): cheek(m, s*(w/2+.2), .40, .05, h, -L, 0, R, rise=.26, loose=.03, down=-.3)
    hull(m, [(x, y, z) for x in (-w/2, w/2) for y, z in ((0, h), (0, h-1.), (-L, 0), (-L, -.6))]); m.steps = [(0, -L*(i+.5)/12, h*(1-(i+.5)/12)-.3, w, L/12, .6, 0.) for i in range(12)]; return weather(m, green=.25)


def blocks(nx=3, ny=2, nz=2, size=(1.3, .85, .62), seed=1):
    """Cut stone stacked for the sledge, on two baulks of timber."""
    m = Mesh(); R = random.Random(f'blocks{nx}{ny}{nz}{seed}'); a, b, c = size
    for x in (-nx*a*.3, nx*a*.3): craft.member(m, (x, -ny*b/2-.12, .07), (x, ny*b/2+.12, .07), .16, .14, look.WOOD, 'beam0', seed=1)
    for k in range(nz):
        for i in range(nx-(k > 0)*(nx > 2)):
            for j in range(ny):
                if k == nz-1 and R.random() < .25: continue
                hull(m, block(m, ((i-(nx-(k > 0)*(nx > 2)-1)/2)*(a+.03)+R.uniform(-.03, .03), (j-(ny-1)/2)*(b+.03)+R.uniform(-.02, .02), .14+k*(c+.005)), size, rot(R.uniform(-.03, .03)), .022, '', R=R, rough=.03))
    return weather(m, damp=.2, green=.1)


def quarry(L=4*U, h=3.05, corner=None, wedges=True, seed=1):
    """A bench of a quarry: the living rock cut back in slabs, with the grooves of the picks, ledges where a block came away, and a row of wedge holes. Runs and corners as `tier`."""
    m = Mesh(); R = random.Random(f'quarry{L}{h}{corner}{seed}'); g = np.random.default_rng(seed*7+int(L*10)); path = [(0, 0), (L, 0)]+({'out': [(L, L)], 'in': [(L, -L)]}[corner] if corner else []); n = 4; Z = [0, h*.30, h*.62, h*.86, h]; run = 0.
    for i in range(len(path)-1):
        a, c = np.array(path[i], float), np.array(path[i+1], float); Q = np.hypot(*(c-a)); d = (c-a)/Q; nn = np.array([d[1], -d[0]]); k = max(2, round(Q/1.25)); xs = np.r_[0, np.sort((np.arange(1, k)+g.uniform(-.25, .25, k-1))*Q/k), Q]; O = np.zeros((k, n)); O = .06+g.uniform(0, .20, (k, n)); O[0] = O[-1] = .06
        for j in range(k):
            for z in range(n):
                o = O[j, z]; P = lambda x, zz, q: (*(a+d*x+nn*q), zz); t = R.uniform(.84, 1.04); u = R.random(); x0, x1, z0, z1 = xs[j], xs[j+1], Z[z], Z[z+1]; m.quad('XanRock', P(x0, z0, o), P(x1, z0, o), P(x1, z1, o), P(x0, z1, o), [((run+x)/4+u, y/4+u) for x, y in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], t)
                up = O[j, z+1] if z < n-1 else -.3
                if abs(o-up) > .005: q = [P(x0, z1, o), P(x1, z1, o), P(x1, z1, up), P(x0, z1, up)]; m.quad('XanRock', *q, None, 1.02 if o > up else .5)
                if j < k-1 and abs(o-O[j+1, z]) > .005: v = O[j+1, z]; q = [P(x1, z0, o), P(x1, z0, v), P(x1, z1, v), P(x1, z1, o)]; m.quad('XanRock', *q, None, .74)
        if wedges:
            x0 = R.uniform(.3, .5)*Q
            for w in range(6): X = x0+w*.24; q = O[min(np.searchsorted(xs, X)-1, k-1), 1]+.004; zz = Z[1]+.42; X < Q-.3 and m.quad(SLAB, *[(*(a+d*(X+s*.045)+nn*q), zz+t*.10) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))], None, .16)
        hull(m, [(*(p+nn*o), z) for p in (a, c) for o in (-.8, .12) for z in (0, h)]); run += Q
    return weather(m, green=.3)


PIECES.update({f.__name__: f for f in (ramp, blocks, quarry)})


def lamp(h=1.1, w=.46, seed=1):
    """A street lamp of this people: a post of one stone, a box with four panes of horn, a stepped lid. The light is a row at h+.32."""
    m = Mesh(); R = random.Random(f'lamp{h}{seed}'); block(m, (0, 0, 0), (w+.22, w+.22, .16), None, .035, 'd', R=R, rough=.05); block(m, (0, 0, .16), (w, w, h-.30), None, .035, 'd', R=R, taper=.16); block(m, (0, 0, h-.14), (w+.14, w+.14, .14), None, .03, '', R=R, rough=.05); s = w/2
    for i in range(4):
        A = rot(i*math.pi/2); block(m, A @ np.array((s-.05, -s+.05, h)), (.12, .12, .50), A, .02, 'du', R=R); m.quad('XanGlow', *[A @ np.array(p) for p in ((-s+.10, -s+.075, h), (s-.10, -s+.075, h), (s-.10, -s+.075, h+.50), (-s+.10, -s+.075, h+.50))], [(.1, .1), (.6, .1), (.6, .85), (.1, .85)], 1.)
    for z, k, t in ((h+.50, w+.20, .12), (h+.62, w-.04, .11), (h+.73, w*.45, .12)): block(m, (0, 0, z), (k, k, t), None, .03, 'd', R=R, rough=.05)
    m.solid((0, 0, (h+.7)/2), (w+.12, w+.12, h+.7)); return weather(m, damp=.4, green=.3)


PIECES['lamp'] = lamp


def tube(m, path, r0, r1, col=(.62, .50, .36), sides=6, mat='XanRock', seed=0):
    """A root or a liana along a path, thinning from r0 to r1."""
    P = np.asarray(path, float); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; g = np.random.default_rng(seed); a = np.linspace(0, math.tau, sides+1); ref = np.where(np.abs(T[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); A = np.cross(T, ref); A /= np.maximum(np.linalg.norm(A, axis=1), 1e-9)[:, None]; B = np.cross(T, A)
    r = (r0+(r1-r0)*np.linspace(0, 1, n))*g.uniform(.88, 1.14, n); V = P[:, None]+r[:, None, None]*(np.cos(a)[None, :, None]*A[:, None]+np.sin(a)[None, :, None]*B[:, None]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; UV = np.stack([np.tile(np.linspace(0, .5, sides+1), (n, 1)), np.tile(run[:, None]/2, (1, sides+1))], -1); shade = g.uniform(.8, 1.05, n)[:, None, None]*np.asarray(col)
    q = V[1, 1]-V[0, 0]; flip = np.dot(np.cross(V[0, 1]-V[0, 0], V[1, 0]-V[0, 0]), V[0, 0]-P[0]) < 0; m.grid(mat, V, UV, np.broadcast_to(shade, V.shape), flip=flip)


def roots(h=2.44, wide=3.4, n=11, r=.17, out=1.5, trunk=True, seed=1):
    """The roots of a tree that has taken hold on a step: they grip its edge, run down its face and go in at its foot. The step's edge is y 0, the tree stands at (0, .7, h): a game tree goes there."""
    m = Mesh(); R = random.Random(f'roots{h}{wide}{seed}'); b = batter(h); col = (.60, .50, .37)
    for i in range(n):
        t = (i+.5)/n*2-1; x1 = t*wide/2+R.uniform(-.2, .2); x0 = t*.35; q = R.uniform(.55, 1.); far = R.uniform(.35, 1.)*out; w = lambda k: R.uniform(-k, k)
        path = [(x0*.6, .62, h+.55*q), (x0, .30, h+.22), (x0+(x1-x0)*.25, -.05, h+.10), (x0+(x1-x0)*.38, -.32, h-.10), (x0+(x1-x0)*.55+w(.1), -.24, h*.72), (x0+(x1-x0)*.72+w(.16), -.22-b*.2, h*.48), (x0+(x1-x0)*.88+w(.16), -.22-b*.7, h*.22), (x1, -.40-b, .06), (x1+w(.3), -.40-b-far*.5, .03), (x1+w(.5), -.40-b-far, -.12)]
        tube(m, craft.smooth_path(path, .34), r*q, r*q*.32, col, 5, seed=i+seed*50)
        for j in range(2):                                     # finer ones that leave it and find their own way down
            k = R.randrange(3, 6); p = np.array(path[k]); tube(m, craft.smooth_path([p, p+(w(.35), -.05, -h*.16), p+(w(.6), -.03-b*.3, -h*.34), (p[0]+w(.7), -.30-b, .0)], .45), r*.32*q, r*.10, col, 4, seed=i*7+j)
    if trunk: a = np.linspace(0, math.tau, 13); m.lathe('XanRock', (0, .7, h-.05), [(.86, 0), (.60, .30), (.46, .75), (.40, 1.5), (.37, 2.2)], 12, [.45, .52, .56, .58, .6], wraps=2); m.solid((0, .7, h+1.), (.9, .9, 2.1))
    return weather(m, damp=.6, green=.4)


def curtain(L=2.4, drop=1.0, y=-.30, seed=1):
    """Hanging moss along an edge: it starts at the origin and hangs from z 0. For lips, lintels, jaws and the slot of a roof."""
    m = Mesh(); R = random.Random(f'curtain{L}{drop}{seed}'); x = 0.
    while x < L-.2:
        w = R.uniform(.45, .9); d = drop*R.uniform(.55, 1.15); c = R.randrange(4); k = R.randrange(2); u0, u1 = c*.25+.012, c*.25+.238; v1, v0 = (.998, .56) if k == 0 else (.485, .06); yy = y+R.uniform(-.05, .05); o = R.uniform(-.06, .10)
        m.quad('XanMoss', (x, yy-o, -d), (x+w, yy+o, -d), (x+w, yy, .02), (x, yy, .02), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], R.uniform(.7, .95)); x += w*R.uniform(.6, 1.3)
    return m


def lianas(L=3.6, drop=2.6, n=9, seed=1):
    """Roots that have come through a roof and hang: along x from the origin, from z 0 down."""
    m = Mesh(); R = random.Random(f'lianas{L}{drop}{seed}')
    for i in range(n):
        x, y, d = L*(i+.5)/n+R.uniform(-.2, .2), R.uniform(-.25, .25), drop*R.uniform(.35, 1.); q = R.uniform(-.3, .3); tube(m, craft.smooth_path([(x, y, .3), (x+q*.2, y, -d*.3), (x+q*.8, y+q*.3, -d*.65), (x+q*.6, y+q*.5, -d)], .3), R.uniform(.03, .08), .008, (.60, .48, .34), 5, seed=i)
    return m


PIECES.update({f.__name__: f for f in (roots, curtain, lianas)})
