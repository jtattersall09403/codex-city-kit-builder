"""python kits/lilmothiit-den/den_paint.py OUT [sheet ...]     Every sheet of the den kit, painted into OUT; one that is there is left. Four at once, about a minute.

The people's colours stand here: leaf brown, orange cloth, mould light, grey stone at Blackrose. Another place changes a colour by `of(...)` and paints again under its own names.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import den_stock as D
from sheets import beast, cliff, cloth, fibre, field, glass, goods, masonry, metal, plaster, sand, soil, wild, wood

ORANGE, ORANGE2, BROWN, SKY, CREAM, INK = (204, 98, 30), (170, 66, 22), (92, 58, 34), (104, 124, 128), (222, 202, 160), (44, 30, 22)


def lin(c):
    c = np.asarray(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def earth():
    return soil.dug()


def floor():
    return soil.trodden()


def lime():
    return soil.limewash()


def mould():
    return soil.mould()


def bone():
    return soil.bone()


def stone():
    return (*masonry.stone(masonry.Stone(base=(112, 110, 98), pale=(146, 142, 126), joint=(44, 42, 35), others=(((92, 94, 86), .25), ((126, 114, 92), .22)), grain="rock_08", high=(.34, .56), long=(.5, 1.0), gap=.014, deep=.024, proud=.020, tilt=.012,
                                         corner=.07, chips=1., split=.2, pits=.7, tool="peck", tooled=.5, vary=.6, moss=.45, mosscolour=(70, 84, 48), belly=.012, stain=.6, runs=.35, seed=43)), None)


def flag():
    return (*masonry.stone(masonry.Stone(base=(104, 104, 98), pale=(144, 142, 130), joint=(44, 42, 36), grain="rock_05", lay="slabs", slabs=34, gap=.018, deep=.014, proud=.006, corner=.05, chips=.6, worn=.5, wet=.4, vary=.5, moss=.15, runs=0., seed=47)), None)


def shell():
    return wild.shell()


def sand():
    return sand.sand()


def rock():
    return wild.river_stone()


def scree():
    """Loose shell without its beds, for heaps and slopes. Two metres a repeat."""
    return wild.shell(1024, bands=(), seed=7, metres=2.)


def shine():
    return wild.shine()


def carve(n=1024):
    """Stone carved for Blackrose: a band of running foxes, tail to snout, between two rolls (the upper half); a ring of tails side by side (the lower half). Two metres a repeat, worn by hands and weather."""
    p = Pen(n, n)
    for i in range(4):
        p.fox(128+i*256, 258, 226, (255, 255, 255), (255, 255, 255), tilt=(-.05, .05, -.02, .04)[i])
    for i in range(-1, 9):                                  # tails that lie each over the next
        x = i*128
        p.shape(bez([(x+4, 980), (x+20, 820), (x+70, 690), (x+128, 610), (x+168, 600), (x+160, 660), (x+140, 780), (x+104, 900), (x+62, 990)], 8), (255, 255, 255))
    m = np.zeros((n, n), "f4")
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    for k, _ in p.rows:
        q = np.clip(distance_transform_edt(k > .5)/26, 0, 1)
        m = np.where(k > .5, np.sqrt(1-(1-q)**2)*.9+.1, m)
    y = np.arange(n)/n
    roll = lambda c, w: np.sqrt(np.clip(1-((y-c)/w)**2, 0, 1))
    rolls = np.max([roll(c, w) for c, w in ((.030, .026), (.082, .018), (.418, .018), (.470, .026), (.53, .024), (.975, .022))], 0)
    H = np.maximum(m, rolls[:, None]*1.15)
    f = lambda s, *a, **k: field.noise(s, *a, shape=(n, n), **k)
    big, mid, fine = f(81, 2, 9, 1.3), f(82, 12, 120, 1.), f(83, 120, 500, .3)
    H = gaussian_filter(H, 2.2)*(1-.32*field.ease(big, .2, 1.4))      # worn down where hands reach
    seam = np.zeros(n, bool)
    for x in (0, 256, 640, 900):
        seam[max(0, x-3):x+3] = True
    H = np.where(seam[None], -.35, H)
    C = field.mix(np.broadcast_to(lin((112, 111, 102)), (n, n, 3)), lin((78, 79, 74)), field.ease(.6*mid+.5*big, -.4, 1.4))
    C = C*(1+.16*fine)[..., None]*(.55+.50*np.clip(H, 0, 1))[..., None]
    C = field.mix(C, lin((62, 76, 40)), .55*field.ease(.7*big+.5*mid-.9*H, .1, .9))
    return (*field.develop(C.clip(0, 1).astype("f4"), (.030*H+.0025*mid+.001*fine).astype("f4"), (.18+.1*mid).clip(.05, .4).astype("f4"), 2., "stone", .9), 2., None)


def leaf():
    return wild.leaf()


# ---- drawn by hand: the fox-folk's line. Closed curves only, no knots, no beasts that bite each other
def bez(P, n=24):
    """A smooth closed or open line through points."""
    P = np.asarray(P, float)
    Q = np.r_[P[-1:], P, P[:2]]
    out = []
    for i in range(1, len(P)+1):
        a, b, c, d = Q[i-1:i+3]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(out)


FOX = [(x*.92, y) for x, y in [(.00, .475), (.08, .405), (.13, .375), (.130, .245), (.180, .345), (.205, .235), (.235, .365), (.31, .425), (.43, .445), (.56, .420), (.67, .430), (.76, .405), (.88, .330), (1.02, .320), (1.15, .405), (1.02, .465), (.88, .500), (.775, .505),
       (.76, .570), (.82, .670), (.92, .765), (.885, .795), (.76, .715), (.665, .630), (.635, .725), (.60, .830), (.560, .825), (.578, .690), (.550, .590), (.43, .575), (.35, .600), (.25, .690), (.125, .755), (.10, .720), (.205, .625), (.245, .550), (.195, .505), (.12, .515), (.04, .505)]]
# a fox at full stretch: its snout to the left, two ears, legs thrown out before and behind, its brush streaming


class _Rows:
    """A pen's layers, one at a time: a thousand strokes would not all fit in memory."""
    def __init__(self, done):
        self.done = done

    def __iter__(self):
        return ((q.astype("f4")/255, c) for q, c in self.done)


class Pen:
    """Paint laid by a brush: layers of (mask, colour), drawn at three times the size. Strokes of one colour that follow each other are one layer."""
    def __init__(self, w, h, k=3):
        self.w, self.h, self.k, self.done, self.now, self.ink = w, h, k, [], None, None

    def _to(self, colour):
        c = tuple(colour)
        if c != self.ink:
            self.close()
            self.now, self.ink = Image.new("L", (self.w*self.k, self.h*self.k), 0), c
        return ImageDraw.Draw(self.now)

    def close(self):
        if self.now is not None:
            self.done.append((np.asarray(self.now.resize((self.w, self.h), Image.LANCZOS)), lin(self.ink)))
        self.now = self.ink = None

    @property
    def rows(self):
        self.close()
        return [(q.astype("f4")/255, c) for q, c in self.done] if len(self.done) < 8 else _Rows(self.done)

    def shape(self, P, colour, wob=0.):
        self._to(colour).polygon([(float(x)*self.k, float(y)*self.k) for x, y in P], fill=255)

    def line(self, P, wide, colour):
        d = self._to(colour)
        Q = [(float(x)*self.k, float(y)*self.k) for x, y in P]
        d.line(Q, fill=255, width=max(1, int(wide*self.k)), joint="curve")
        r = wide*self.k/2
        for x, y in (Q[0], Q[-1]):
            d.ellipse([x-r, y-r, x+r, y+r], fill=255)

    def fox(self, x, y, w, colour, tip=CREAM, flip=False, tilt=0.):
        q = bez(FOX, 6)-(.5, .6)
        if flip:
            q = q*(-1, 1)
        c, s = math.cos(tilt), math.sin(tilt)
        put = lambda p: np.stack([x+w*(p[:, 0]*c-p[:, 1]*s), y+w*(p[:, 0]*s+p[:, 1]*c)], -1)
        self.shape(put(q), colour)
        t = np.array([(.90, .325), (.945, .322), (1.058, .405), (.94, .462), (.915, .40)])-(.5, .6)
        self.shape(put(bez(t*((-1, 1) if flip else (1, 1)), 6)), tip)
        b = np.array([(.05, .500), (.11, .508), (.18, .500), (.23, .545), (.30, .585), (.29, .555), (.21, .475), (.12, .480)])-(.5, .6)
        self.shape(put(bez(b*((-1, 1) if flip else (1, 1)), 6)), tip)
        e = np.array([(.092, .425), (.107, .418), (.112, .432), (.097, .438)])-(.5, .6)
        self.shape(put(e*((-1, 1) if flip else (1, 1))), INK)


def worn(pen, seed, loss=.5, base=None):
    """The pen's layers as old paint: brushed, thin in places, lost in flakes."""
    n = lambda s, lo, hi, b, **k: field.noise(s, lo, hi, b, shape=(field.N, field.N), **k)[:pen.h, :pen.w]
    big, mid, brush = n(seed, 2, 8, 1.3), n(seed+1, 10, 120, .9), n(seed+2, 12, 260, 1.0, stretch=.12)
    C = np.zeros((pen.h, pen.w, 3), "f4") if base is None else base.copy()
    A = np.zeros((pen.h, pen.w), "f4") if base is None else np.ones((pen.h, pen.w), "f4")
    if base is None:
        C[:] = lin(CREAM)*.7
    for m, c in pen.rows:
        k = m*(1-.26*field.ease(brush, .4, 1.6))
        col = c*(1+.020*mid+.05*brush)[..., None]
        C = field.mix(C, col, k)
        A = np.maximum(A, m)
    keep = 1-field.ease(n(seed+3, 5, 40, 1.3)*.9+big*.7+mid*.15, 1.75-1.2*loss, 1.95-1.2*loss)
    return C, A, keep, mid


def mural(n=2048):
    """Paint to lay on a wall, cut out: a frieze of foxes under a blue sky (the upper half), the fox of the hearth, the school's ash drawings, and the line of the coast with its dens (the lower half)."""
    p = Pen(n, n)
    h = n//2
    sky = [(0, 30), *[(x, 22+14*math.sin(x/170)) for x in range(0, n+1, 64)], (n, 560), *[(x, 560+34*math.sin(x/n*4*math.pi)+18*math.sin(x/n*14*math.pi)) for x in range(n, -1, -64)]]
    p.shape(sky, SKY)
    for i in range(9):                                      # birds of three strokes, and clouds of one
        x, y = 90+i*225, 110+70*math.sin(i*2.1)
        p.line([(x-26, y-10), (x-8, y+4), (x, y+8), (x+8, y+4), (x+26, y-12)], 7, CREAM)
    for i in range(5):
        x, y = 200+i*410, 270+40*math.sin(i*3.)
        w = (110, 64, 150, 88, 120)[i]
        q = np.linspace(-1, 1, 14)
        p.line([(x+w*t, y-24*(1-t*t)*(1+.4*math.sin(t*6+i))) for t in q], (15, 9, 18, 12, 14)[i], (176, 194, 190))      # a cloud: a back, a flat belly, a curl
        p.line([(x+w*(.85*t+.1), y+12+5*math.sin(t*4+i)) for t in q], (9, 12, 8, 14, 10)[i], (158, 180, 180))
        p.line([(x-w*.5+20*math.cos(t), y+30+12*math.sin(t)) for t in np.linspace(.2, 4.6, 12)], 7, (170, 190, 188))
    hill = lambda y0, a, c, f: p.shape([(0, h), *[(x, y0+a*math.sin(x/n*2*math.pi*f)+.4*a*math.sin(x/n*2*math.pi*(f+3)+1)) for x in range(0, n+1, 32)], (n, h)], c)
    hill(640, 46, (124, 118, 62), 2)
    hill(730, 36, (148, 112, 52), 3)
    hill(850, 24, (116, 74, 40), 2)
    for i, (x, y, w, c, t) in enumerate(((190, 640, 250, ORANGE, .06), (560, 760, 330, ORANGE2, -.05), (960, 650, 270, ORANGE, .04), (1330, 780, 300, (196, 112, 44), .0), (1690, 660, 340, ORANGE, -.06), (1960, 860, 150, ORANGE2, 0.), (760, 900, 130, (214, 128, 56), .05))):
        p.fox(x, y, w, c, tilt=t)
    for i in range(26):                                     # grass in tufts of three
        x, y = 40+i*78, 900+30*math.sin(i*1.7)
        for d in (-12, 0, 13):
            p.line([(x+d*.3, y+40), (x+d, y)], 6, (74, 84, 44))
    # the fox of the hearth, curled round its own fire
    cx, cy = 330, h+390
    q = []
    for t in np.linspace(0, 1, 60):
        a = -1.9+t*5.3
        q.append((cx+math.cos(a)*(250-30*t), cy+math.sin(a)*(250-30*t)))
    for i in range(len(q)-1):
        w = 40+78*math.sin(min(1, i/42)*math.pi*.62)
        p.line([q[i], q[i+1]], w*(1 if i < 50 else 1-(i-50)/14), ORANGE)
    for i in range(48, 59):
        p.line([q[i], q[i+1]], 58*(1-(i-46)/16), CREAM)
    x, y = q[0]
    p.shape(bez([(x-70, y-60), (x+30, y-120), (x+42, y-60), (x+86, y-104), (x+92, y-28), (x+76, y+44), (x+14, y+70), (x-96, y+66), (x-150, y+44), (x-110, y+12)], 8), ORANGE)
    p.line([(x+6, y-22), (x+26, y-18)], 12, INK)
    p.shape(bez([(x-150, y+44), (x-60, y+44), (x+10, y+62), (x-60, y+74)], 6), CREAM)
    for i in range(7):                                      # the fire in the middle
        a = -math.pi/2+(i-3)*.27
        L = 118-13*abs(i-3)
        p.line([(cx+(i-3)*15, cy+66), (cx+math.cos(a)*L*.55, cy+30+math.sin(a)*L*.7), (cx+math.cos(a)*L*.8, cy+40+math.sin(a)*L)], 15, (226, 166, 62) if i % 2 else (188, 60, 24))
    # drawings in ash and red earth, by children: a hill with a fox on it, two more below, the sun, a kite, bamboo, and a tally of days
    ax, ay, ash = 700, 1030, (92, 78, 68)
    coal, red = (52, 44, 40), (158, 82, 46)
    gj = np.random.default_rng(23)
    def drawn(P, w=5, c=coal, jit=1.2):                     # one stroke of charcoal, gone over once more
        P = np.asarray(P, float)
        for k in range(2):
            p.line(P+gj.normal(0, jit, P.shape)+gj.normal(0, 1.2, 2), w*(1-.45*k), c)
    def drew(x, y, w, flip=False, tilt=0., fill=red):       # a fox: red earth rubbed in, then its outline, its legs, an eye, whiskers
        q = (bez(FOX, 6)-(.5, .6))*((-1, 1) if flip else (1, 1))
        c_, s_ = math.cos(tilt), math.sin(tilt)
        put = lambda e: np.stack([x+w*(e[:, 0]*c_-e[:, 1]*s_), y+w*(e[:, 0]*s_+e[:, 1]*c_)], -1)
        p.shape(put(q*.96), fill)
        drawn(put(np.r_[q, q[:2]]), max(3.5, w*.017), coal, .7)
        f = -1 if flip else 1
        for e in ([(-.41*f, -.175), (-.392*f, -.172)], [(-.46*f, -.13), (-.54*f, -.15)], [(-.45*f, -.11), (-.54*f, -.105)], [(.36*f, -.25), (.40*f, -.19), (.36*f, -.15)], [(-.30*f, -.20), (-.26*f, -.14)], [(-.16*f, -.14), (-.12*f, -.09)], [(0, -.14), (.03*f, -.09)], [(.12*f, -.15), (.15*f, -.10)]):
            drawn(put(np.array(e)), max(2.5, w*.010), coal, .5)
    hill_ = lambda x0, x1, y0, h_, n_=24: [(ax+x, ay+y0-h_*math.sin((x-x0)/(x1-x0)*math.pi)**.8) for x in np.linspace(x0, x1, n_)]
    for i in range(26):                                     # the hill's shade, in strokes side by side
        x = 90+i*17
        y_ = 236-118*math.sin(min(1, max(0, (x-40)/760))*math.pi)**.8
        drawn([(ax+x, ay+y_+8), (ax+x-26, ay+y_+34+10*math.sin(i*1.7))], 3.2, (122, 100, 78), 1.)
    drawn(hill_(20, 800, 250, 140), 6)
    drawn(hill_(640, 1180, 268, 66), 5.5)
    p.line(hill_(660, 1170, 280, 58), 9, (186, 140, 88))
    drew(ax+400, ay+66, 178)
    drew(ax+330, ay+322, 300)
    drew(ax+800, ay+340, 330, True)
    drew(ax+590, ay+400, 92, True)
    sx, sy = ax+1010, ay+92                                 # the sun
    p.shape([(sx+33*math.cos(q_), sy+33*math.sin(q_)) for q_ in np.linspace(0, math.tau, 24)], (204, 146, 62))
    drawn([(sx+36*math.cos(q_), sy+36*math.sin(q_)) for q_ in np.linspace(0, 6.4, 26)], 5, (92, 66, 40))
    for i in range(12):
        q_ = i*math.tau/12
        drawn([(sx+50*math.cos(q_), sy+50*math.sin(q_)), (sx+(76+9*(i % 2))*math.cos(q_), sy+(76+9*(i % 2))*math.sin(q_))], 4, (120, 86, 48), .8)
    for i, (x, h_, y0) in enumerate(((70, 150, 238), (110, 116, 214), (1130, 120, 262), (1160, 84, 270))):      # bamboo, leaning
        st = [(ax+x+7*k*k/4, ay+y0-h_*k/5) for k in range(6)]
        drawn(st, 4.5)
        for k in range(1, 6):
            for s_ in (-1, 1):
                drawn([st[k], (st[k][0]+s_*24, st[k][1]+13)], 3, coal, .6)
    kx, ky = ax+720, ay+70                                  # a kite on its line
    p.shape([(kx, ky-32), (kx+24, ky), (kx, ky+36), (kx-24, ky)], (196, 104, 52))
    drawn([(kx, ky-32), (kx+24, ky), (kx, ky+36), (kx-24, ky), (kx, ky-32), (kx, ky+36)], 3.6)
    drawn([(kx, ky+36), (kx-18, ky+64), (kx+6, ky+88), (kx-20, ky+116), (kx+2, ky+140)], 3)
    for i in range(22):                                     # grass in threes
        x, y_ = ax+40+i*52+9*math.sin(i*3.), ay+434+10*math.sin(i*1.9)-(120 if i % 4 == 1 else 0)
        for d_ in (-12, -4, 5, 14):
            drawn([(x+d_*.3, y_), (x+d_, y_-26+abs(d_)*.7)], 2.8, coal, .6)
    for i in range(38):                                     # days
        x = ax+90+i*17+(i//5)*16
        if i % 5 == 4:
            drawn([(x-4*17-8, ay+508), (x+6-17, ay+466)], 4.2)
        else:
            drawn([(x+gj.normal(0, 1.5), ay+462), (x+gj.normal(0, 1.5), ay+514)], 4.2)
    for i in range(3):
        hx, hy = 850+i*170, 1674+20*(i % 2)
        p.shape([(hx+30*math.cos(a), hy+34*math.sin(a)) for a in np.linspace(0, math.tau, 20)], ORANGE if i != 1 else ash)
        for k in range(4):
            a = -math.pi/2+(k-1.5)*.34
            L = (62, 72, 70, 60)[k]
            p.line([(hx+22*math.cos(a), hy+24*math.sin(a)), (hx+L*math.cos(a), hy+L*math.sin(a))], 14, ORANGE if i != 1 else ash)
        p.line([(hx+18, hy+10), (hx+46, hy-14)], 13, ORANGE if i != 1 else ash)
    # a band of runners between two lines, for any wall; and signs, one to a bed
    y = n-128
    p.shape([*[(x, y-106+5*math.sin(x/70)) for x in range(-20, n+40, 32)], *[(x, y+94+5*math.sin(x/83)) for x in range(n+40, -20, -32)]], (196, 160, 112))      # lime wash under it
    for q in (y-108, y+96):
        p.line([(x, q+4*math.sin(x/90)) for x in range(-20, n+40, 24)], 12, (150, 70, 30))
    for i in range(7):
        p.fox(146+i*n/7, y-4+7*math.sin(i*2.3), 250, ((176, 84, 34), (150, 66, 28), (196, 112, 52))[i % 3], (214, 178, 122), tilt=.05*math.sin(i*1.7))
    C, A, keep, mid = worn(p, 51, .14)
    keep[1030:1570, 690:1910] = 1-(1-keep[1030:1570, 690:1910])*.45      # what children drew has been left alone
    return (*field.develop(C.clip(0, 1), (.00015*mid*A).astype("f4"), np.full((n, n), .06, "f4"), 4., "plaster", 0.), 4., (A*keep).astype("f4"))


MURALS = dict(frieze=(0., .5, 1., 1.), hearth=(.02, .02, .33, .47), ash=(700/2048, 1-1562/2048, 1900/2048, 1-1026/2048), run=(0., .003, 1., .122), tally=(770/2048, 1-1552/2048, 1530/2048, 1-1484/2048), **{f"hand{i}": ((850+i*170-84)/2048, 1-(1674+20*(i % 2)+44)/2048, (850+i*170+84)/2048, 1-(1674+20*(i % 2)-124)/2048) for i in range(3)})        # u0, v0, u1, v1 of the sheet, v up


def paper(n=1024):
    """Oiled paper, cut out: a fox-kite (the left half), two masks, four charms, a plain panel that may be bent. Orange, brown and cream, the fibre and the folds showing."""
    p = Pen(n, n)
    # the kite: a fox seen from below, legs out, on crossed canes
    K = [(256, 40), (300, 92), (352, 30), (366, 150), (470, 232), (492, 262), (384, 300), (360, 420), (470, 560), (452, 588), (330, 520), (290, 640), (268, 700)]
    body = K+[(512-x, y) for x, y in K[::-1][:-1]]
    p.shape(body, ORANGE)
    p.shape([(256, 200), (330, 330), (300, 520), (256, 600), (212, 520), (182, 330)], (226, 140, 58))
    p.shape([(300, 92), (346, 44), (352, 128)], BROWN)
    p.shape([(212, 92), (166, 44), (160, 128)], BROWN)
    p.shape([(256, 214), (300, 150), (278, 120), (234, 120), (212, 150)], CREAM)
    for s in (-1, 1):
        p.shape(bez([(256+s*30, 118), (256+s*52, 98), (256+s*62, 112), (256+s*40, 126)], 5), INK)
        p.shape([(256+s*200, 236), (256+s*236, 262), (256+s*180, 276)], INK)
        p.shape([(256+s*180, 540), (256+s*212, 560), (256+s*196, 588)], INK)
        for k in range(3):
            p.line([(256+s*(40+k*22), 330+k*44), (256+s*(74+k*18), 318+k*46)], 8, ORANGE2)
    p.shape(bez([(256, 196), (268, 206), (256, 220), (244, 206)], 5), INK)
    p.line([(256, 60), (256, 690)], 6, BROWN)
    p.line([(40, 262), (256, 236), (472, 262)], 6, BROWN)
    p.line([(70, 574), (256, 470), (442, 574)], 6, BROWN)
    # the tail's ribbon, and a plain panel
    p.shape([(20, 740), (492, 740), (492, 1004), (20, 1004)], (214, 116, 40))
    for i in range(6):
        p.line([(20, 762+i*44), (492, 758+i*44)], 9, ORANGE2 if i % 2 else (232, 160, 78))
    # two masks
    for i, (c, d) in enumerate(((ORANGE, CREAM), (BROWN, (214, 128, 56)))):
        x, y = 640+i*256, 190
        M = [(0, 150), (-34, 118), (-92, 60), (-112, -30), (-104, -150), (-40, -78), (0, -86), (40, -78), (104, -150), (112, -30), (92, 60), (34, 118)]
        p.shape(bez(np.array(M, float)+(x, y), 6), c)
        for s in (-1, 1):
            p.shape([(x+s*98, y-124), (x+s*52, y-76), (x+s*98, y-62)], d)
            p.shape(bez([(x+s*20, y+12), (x+s*52, y-22), (x+s*76, y-26), (x+s*58, y+10)], 6), INK)
            p.line([(x+s*28, y+34), (x+s*70, y+30)], 5, INK)
            p.line([(x+s*24, y+48), (x+s*64, y+56)], 5, INK)
        p.shape(bez([(x, y+148), (x-32, y+108), (x-20, y+40), (x, y+18), (x+20, y+40), (x+32, y+108)], 6), d)
        p.shape(bez([(x, y+150), (x-14, y+128), (x+14, y+128)], 6), INK)
    # four charms: a strip, a leaf, a tail, a ring of tails
    for i in range(4):
        x, y = 560+i*124, 500
        if i == 0:
            p.shape([(x-34, y-90), (x+34, y-92), (x+32, y+40), (x+10, y+92), (x-2, y+44), (x-14, y+96), (x-34, y+42)], ORANGE)
            p.fox(x, y-20, 54, INK, ORANGE)
        elif i == 1:
            p.shape(bez([(x, y-92), (x+44, y-20), (x+30, y+50), (x, y+96), (x-30, y+50), (x-44, y-20)], 6), (222, 132, 48))
            p.line([(x, y-86), (x, y+84)], 5, BROWN)
            for k in range(4):
                p.line([(x-26, y-40+k*26), (x, y-22+k*26), (x+26, y-40+k*26)], 4, BROWN)
        elif i == 2:
            p.shape(bez([(x-10, y-92), (x+12, y-90), (x+40, y+10), (x+22, y+70), (x-8, y+98), (x-14, y+40), (x-40, y-10)], 6), ORANGE2)
            p.shape(bez([(x+22, y+66), (x-8, y+98), (x-13, y+44)], 6), CREAM)
        else:
            p.shape([(x+46*math.cos(a), y+46*math.sin(a)) for a in np.linspace(0, math.tau, 40)]+[(x+20*math.cos(a), y+20*math.sin(a)) for a in np.linspace(math.tau, 0, 30)], ORANGE)
            for k in range(5):
                a = k*math.tau/5
                p.line([(x+30*math.cos(a), y+30*math.sin(a)), (x+38*math.cos(a+.5), y+38*math.sin(a+.5))], 9, CREAM)
            p.line([(x, y-46), (x, y-92)], 6, BROWN)
    # a long strip of cut figures to hang along a cord, and cream paper
    p.shape([(524, 620), (1012, 620), (1012, 790), (524, 790)], CREAM)
    for i in range(4):
        p.fox(590+i*120, 712, 104, (ORANGE, BROWN)[i % 2], CREAM)
    x, y = 624, 908                                         # a wheel of folded paper, and a fox cut out to hang from a cord
    for i in range(12):
        a, b = i*math.tau/12, (i+1)*math.tau/12
        p.shape([(x, y), (x+94*math.cos(a), y+94*math.sin(a)), (x+86*math.cos((a+b)/2), y+86*math.sin((a+b)/2)), (x+94*math.cos(b), y+94*math.sin(b))], (ORANGE, (226, 132, 52))[i % 2])
        p.line([(x, y), (x+90*math.cos(a), y+90*math.sin(a))], 4, ORANGE2)
    p.shape([(x+20*math.cos(a), y+20*math.sin(a)) for a in np.linspace(0, math.tau, 20)], CREAM)
    p.fox(868, 910, 270, ORANGE, CREAM)
    C, A, keep, mid = worn(p, 61, .02)
    q = field.noise(66, 40, 500, .5, stretch=.3, shape=(field.N, field.N))[:n, :n]
    crease = field.noise(67, 3, 20, 1., shape=(field.N, field.N))[:n, :n]
    C = C*(1+.09*q+.07*crease)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), (.0006*q+.0016*crease).astype("f4"), np.full((n, n), .1, "f4"), 1., "plaster", .7), 1., A)


PAPERS = dict(kite=(0., .30, .5, 1.), ribbon=(.02, .02, .48, .28), mask0=(.51, .66, .74, .97), mask1=(.76, .66, .99, .97), strip=(.51, .23, .99, .395), wheel=((624-98)/1024, 1-1006/1024, (624+98)/1024, 1-810/1024), fox=((868-140)/1024, 1-1000/1024, (868+150)/1024, 1-806/1024), **{f"charm{i}": ((560+i*124-52)/1024, 1-604/1024, (560+i*124+52)/1024, 1-402/1024) for i in range(4)})


def turf():
    return cliff.cover(7, grass=((.020, .022, .007), (.094, .096, .030), (.215, .190, .078)))


def timber():
    return (*wood.timber(wood.Wood(base=(84, 64, 48), grey=.38, smoke=.22, wear=.5, checks=.7, knots=9., rings=110., tool="planed", joints=False, moss=.08, seed=11)), None)


def grey():
    return (*wood.timber(wood.Wood(base=(120, 98, 74), grey=.62, smoke=.05, wear=.6, checks=.9, knots=6., tool="planed", moss=.14, seed=12)), None)


def fibres():
    return fibre.sheet(fibre.Fibre(straw=(150, 122, 74), cane=(132, 100, 62), rope=(146, 118, 78), dark=(56, 42, 28), dye=ORANGE2, age=.3, wet=.12, weave="lozenge", seed=13))


def hung_():
    from sheets import hung
    return hung.hung(hung.Hung())


def reeds():
    return fibre.sheet(fibre.Fibre(straw=(136, 124, 96), cane=(120, 106, 80), rope=(134, 120, 92), dark=(48, 44, 34), dye=(), age=.65, wet=.2, weave="twill", seed=17))


def cloths():
    return cloth.cloth(CLOTHS)


def pots():
    W1, W2 = goods.Ware(base=(152, 98, 62), belt=(120, 70, 42), line=(206, 172, 122), foot=(134, 86, 56), pattern="comb", glaze=.12, chips=1.4), goods.Ware(base=(92, 74, 60), belt=(64, 50, 42), line=(196, 108, 48), foot=(100, 74, 54), pattern="coil", glaze=.1, chips=1.4)
    return goods.goods(goods.Goods(wares=(W1, W2), sack=(150, 122, 84), mark=(), heaps=("roots", "rice", "shell"), age=.35, seed=14))


CLOTHS = cloth.Cloth(cells=dict(orange=(ORANGE, (232, 176, 96), "fringe:step"), brown=((112, 74, 46), ORANGE, "dagged:stripe"), eel=((86, 88, 74), (52, 52, 44), "hide"), hide=((138, 104, 72), (84, 58, 40), "hide")), fade=.3, dirt=.45, seed=15)


def iron():
    return (*metal.pair(metal.IRON, metal.BRONZE), None)


def pane():
    c, h, s, m, light = glass.window(glass.Window(pattern="square", panes=(3, 4), tints=(((204, 150, 84), .7), ((188, 128, 66), .3)), lead=(70, 50, 34), bar=.016, raised=.012, clear=0., lamp=(236, 150, 66), dirt=.5, seed=16))
    return c, h, s, m, None, light


PAINT = {D.HUNG: hung_, D.EARTH: earth, D.FLOOR: floor, D.LIME: lime, D.STONE: stone, D.FLAG: flag, D.SHELL: shell, D.CARVE: carve, D.ROCK: rock, D.SAND: sand, D.MOULD: mould, D.SHINE: shine, D.SCREE: scree, D.LEAF: leaf, D.MURAL: mural, D.PAPER: paper, D.BONE: bone, D.COVER: turf, D.WOOD: timber, D.GREY: grey, D.FIBRE: fibres, D.REED: reeds, D.CLOTH: cloths, D.GOODS: pots, D.IRON: iron, D.PANE: pane}


def one(a):
    out, k = a
    r = list(PAINT[k]())
    r += [None]*(6-len(r))
    c, h, s, m, alpha, glow = r[:6]
    field.save(out, k, c, h, s, m, alpha=alpha, glow=glow)
    (Path(out)/f"{k}.png").unlink(missing_ok=True)
    (Path(out)/f"{k}.png").symlink_to(f"{k}_d.png")
    return k


def main(out, want=()):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    W_ = [(out, k) for k in (want or PAINT) if want or not (out/f"{k}_d.png").exists()]
    with ProcessPoolExecutor(3) as ex:
        for k in ex.map(one, W_):
            print(k, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
