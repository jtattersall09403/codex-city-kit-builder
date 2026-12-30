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
from sheets import cliff, cloth, fibre, field, glass, goods, masonry, metal, plaster, wood

ORANGE, ORANGE2, BROWN, SKY, CREAM, INK = (204, 98, 30), (170, 66, 22), (92, 58, 34), (104, 124, 128), (222, 202, 160), (44, 30, 22)


def lin(c):
    c = np.asarray(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def scored(c, h, m, seed, sets=70, stones=46, roots=16):
    """Dug earth: the marks of claws in fours, small stones the digger left in, root ends. Laid over a painted sheet, wrapped at its edges."""
    n = len(h)
    k, g = n/m, np.random.default_rng(seed)
    cut, lump, root = (Image.new("L", (n, n), 0) for _ in range(3))
    dc, dl, dr = map(ImageDraw.Draw, (cut, lump, root))
    def wrapped(draw, P, *a, **q):
        for i in (-n, 0, n):
            for j in (-n, 0, n):
                draw([(x+i, y+j) for x, y in P], *a, **q)
    for _ in range(sets):                                   # four grooves side by side, drawn down and a little across
        x, y, a, L = g.uniform(0, n), g.uniform(0, n), g.normal(1.35, .42), g.uniform(.18, .42)*k
        for i in range(4):
            o = (i-1.5)*g.uniform(.030, .038)*k
            l = L*(1-.13*abs(i-1.3))
            P = [(x-math.sin(a)*o+math.cos(a+.25*t)*l*t, y+math.cos(a)*o+math.sin(a+.25*t)*l*t) for t in np.linspace(0, 1, 7)]
            wrapped(dc.line, P, fill=int(g.uniform(120, 240)), width=max(2, int(.011*k)))
    for _ in range(stones):
        x, y, r = g.uniform(0, n), g.uniform(0, n), g.uniform(.018, .055)*k
        wrapped(dl.polygon, [(x+r*g.uniform(.75, 1.15)*math.cos(t), y+.7*r*g.uniform(.75, 1.1)*math.sin(t)) for t in np.arange(9)*math.tau/9], fill=255)
    for _ in range(roots):
        x, y, a = g.uniform(0, n), g.uniform(0, n), g.uniform(0, math.tau)
        P = [(x, y)]
        for _i in range(14):
            a += g.normal(0, .33)
            x, y = x+math.cos(a)*.05*k, y+math.sin(a)*.05*k
            P.append((x, y))
        wrapped(dr.line, P, fill=255, width=max(2, int(g.uniform(.008, .020)*k)), joint="curve")
    f = lambda im, s_: np.asarray(im.filter(ImageFilter.GaussianBlur(s_)), "f4")/255
    cut, lump, root = f(cut, .003*k), f(lump, .004*k), f(root, .003*k)
    c = field.mix(c*(1-.42*cut)[..., None], lin((132, 124, 108))*(.75+.5*lump)[..., None], .85*(lump > .5)*lump)
    c = field.mix(c, lin((96, 74, 52))*(.5+.7*root)[..., None], .9*root)
    return c.astype("f4"), (h-.010*cut+.012*lump+.010*root).astype("f4")


def earth():
    c, h, s, m = plaster.plaster(plaster.Plaster(base=(116, 92, 68), under=(102, 79, 57), washes=(((128, 104, 78), .22), ((98, 78, 58), .18)), beneath="mud", beneathcolour=(88, 68, 50), joint=(66, 51, 38), grain="clay_plaster",
                                             relief=.005, trowel=.1, ribs=.5, wave=.016, drift=.14, flaked=.10, fallen=.012, thick=.02, mends=0., cracks=.2, runs=.12, damp=.35, grime=(70, 54, 40), moss=.12, shine=.06, depth=1.15, seed=31))
    c, h = scored(c, h, m, 31)
    return c, h, s, m, None


def floor():
    return (*plaster.plaster(plaster.Plaster(base=(120, 96, 70), under=(100, 78, 56), beneath="mud", beneathcolour=(86, 68, 50), grain="clay_plaster", relief=.003, trowel=.1, wave=.010, drift=.16, flaked=.3, fallen=.02, thick=.01, mends=0.,
                                             cracks=.35, shine=.05, seed=37)), None)


def lime():
    return (*plaster.plaster(plaster.Plaster(base=(206, 184, 140), under=(170, 136, 96), washes=(((196, 160, 108), .2), ((214, 198, 160), .15)), beneath="mud", beneathcolour=(124, 92, 64), grain="grey_plaster_03", relief=.0016, trowel=.3, ribs=.25,
                                             wave=.006, drift=.08, flaked=.20, fallen=.010, thick=.016, cracks=.6, runs=.1, damp=.5, grime=(96, 76, 54), seed=41)), None)


def stone():
    return (*masonry.stone(masonry.Stone(base=(118, 118, 112), pale=(156, 156, 146), joint=(52, 52, 48), others=(((96, 100, 100), .25), ((136, 128, 112), .15)), grain="rock_08", high=(.34, .56), long=(.5, 1.0), gap=.010, deep=.016, proud=.012, tilt=.006,
                                         corner=.05, chips=.8, split=.12, pits=.6, tool="peck", tooled=.5, vary=.7, moss=.3, mosscolour=(70, 84, 48), belly=.012, stain=.6, runs=.35, seed=43)), None)


def flag():
    return (*masonry.stone(masonry.Stone(base=(104, 104, 98), pale=(144, 142, 130), joint=(44, 42, 36), grain="rock_05", lay="slabs", slabs=34, gap=.018, deep=.014, proud=.006, corner=.05, chips=.6, worn=.5, wet=.4, vary=.5, moss=.15, runs=0., seed=47)), None)


def blot(n, seed, count, draw, size=2):
    """A picture drawn at twice its size and wrapped at its edges: draw(pen, x, y, i, random)."""
    N = n*size
    im = Image.new("F", (N, N), 0.)
    return im, ImageDraw.Draw(im), np.random.default_rng(seed)


def shell(n=2048):
    """A bank of shell in its layers: cockle, clam and mussel lying flat, seen on edge, white and grey, with a thin line of black hearth earth now and then. Level beds, so it may be laid in bands."""
    g = np.random.default_rng(5)
    N = n
    H, C = np.zeros((N, N), "f4"), np.zeros((N, N, 3), "f4")
    C[:] = lin((132, 122, 104))
    beds = []
    y = 0
    while y < N:                                            # beds of 7 to 22 cm, each of one meal's shell
        t = int(g.uniform(45, 150))
        beds.append((y, min(N, y+t), g.choice(3, p=(.55, .3, .15))))
        y += t
    pal = [((226, 218, 200), (196, 186, 168)), ((168, 164, 156), (126, 124, 122)), ((104, 100, 104), (66, 64, 70))]
    big, mid, fine = field.noise(3, 2, 9, 1.4, shape=(N, N)), field.noise(4, 10, 80, 1., shape=(N, N)), field.noise(6, 120, 900, .4, shape=(N, N))
    ppm = N/3.
    for a, b, kind in beds:
        size = (.062, .085, .05)[kind]*ppm
        for _ in range(int((b-a)*N/(size*size*.55))):
            x, yy, w = g.uniform(0, N), g.uniform(a-3, b+3), size*g.uniform(.6, 1.35)
            h = w*g.uniform(.20, .42)
            tilt = g.normal(0, .16)
            up = 1 if g.random() < .6 else -1               # hollow down, mostly, as shells settle
            r = int(w)+2
            xx = np.arange(int(x)-r, int(x)+r+1)
            yv = np.arange(int(yy)-r, int(yy)+r+1)
            X, Y = np.meshgrid(xx-x, yv-yy)
            u, v = X*math.cos(tilt)+Y*math.sin(tilt), -X*math.sin(tilt)+Y*math.cos(tilt)
            arc = h*(1-(u/w)**2)*up
            d = np.abs(v+arc)/np.maximum(.13*w*(1-(u/w)**2*.6), 1.4)
            k = np.clip(1.35-d, 0, 1)*(np.abs(u) < w)
            if not k.any():
                continue
            iy, ix = np.ix_(yv % N, xx % N)
            tall = .35+.65*g.random()
            new = k*tall
            up_ = new > H[iy, ix]
            col = lin(np.array(pal[kind][0], float)*(1-(t := g.random()))+np.array(pal[kind][1], float)*t)
            line = 1-.35*(np.cos(u/w*22) > .55)*(kind < 2)
            C[iy, ix] = np.where(up_[..., None], col*(.70+.32*k*line)[..., None], C[iy, ix])
            H[iy, ix] = np.maximum(H[iy, ix], new)
    row = np.zeros(N, "f4")
    for a, b, kind in beds[::4]:                            # a black line where a hearth was raked out over the heap
        row[max(0, a-9):a+9] = 1
    dark = field.ease(np.roll(row[:, None]*np.ones((1, N), "f4"), 0, 0)+.35*mid, .55, 1.1)
    C = field.mix(C, lin((38, 32, 28)), .85*dark)
    C = C*(1+.10*big+.06*fine)[..., None]
    h = .012*H+.004*big+.002*mid
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.10+.35*H*(1-dark)).astype("f4"), 3., "stone", .9), 3., None)


def mould(n=2048):
    """Clay furred with mould that shines blue-green: round colonies with a bright growing rim and a duller heart, dark clay between, bald where something rubbed."""
    g = np.random.default_rng(9)
    N = n
    F, Rm = np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    ppm = N/3.
    wob = field.noise(12, 6, 60, 1.1, shape=(N, N))
    for _ in range(420):
        x, y, r = g.uniform(0, N), g.uniform(0, N), ppm*float(np.clip(g.lognormal(-2.45, .55), .03, .34))
        q = int(r*1.4)+2
        xx, yy = np.arange(int(x)-q, int(x)+q+1), np.arange(int(y)-q, int(y)+q+1)
        iy, ix = np.ix_(yy % N, xx % N)
        d = np.hypot(*np.meshgrid(xx-x, yy-y))/r*(1+.22*wob[iy, ix])
        body, rim = np.clip(1.06-d, 0, 1)**.35*(d < 1.06), np.exp(-((d-.88)/.10)**2)
        F[iy, ix] = np.maximum(F[iy, ix], body*g.uniform(.6, 1.))
        Rm[iy, ix] = np.maximum(Rm[iy, ix]*(d > 1.0), rim*g.uniform(.5, 1.))
    big, mid, fine = field.noise(13, 2, 7, 1.3, shape=(N, N)), field.noise(14, 20, 200, .8, shape=(N, N)), field.noise(15, 200, 1000, .2, shape=(N, N))
    bald = field.ease(big+.3*mid, .35, .95)                 # hands and flanks have been here
    F, Rm = F*(1-bald), Rm*(1-bald)
    hair = np.clip(.72+.32*fine+.12*mid, .2, 1.4)
    C = field.mix(lin((74, 62, 50))*(1+.16*mid[..., None]+.12*big[..., None]), lin((128, 164, 146)), (.78*F*hair).clip(0, 1))
    glow = lin((70, 214, 176))*(F**1.6*hair*.32+Rm*hair*.95)[..., None]
    glow += lin((150, 240, 190))*(Rm**3*.35)[..., None]
    h = .010*F*hair+.008*mid+.012*big
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.08+.12*F).astype("f4"), 3., "plaster", 1.1), 3., None, glow.clip(0, 1).astype("f4"))


def leaf(n=1024):
    """Four big dry leaves for a roof, stalk up and tip down, each in a quarter of the width: brown, ochre, dull green, one torn. A rib, side veins, a curled dark edge."""
    N = n
    C, H, A = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    mid, fine = field.noise(22, 8, 90, 1., shape=(N, N)), field.noise(23, 90, 500, .5, shape=(N, N))
    pal = [((150, 110, 60), (96, 66, 36)), ((178, 138, 72), (120, 82, 40)), ((126, 116, 62), (82, 74, 40)), ((134, 92, 52), (78, 50, 30))]
    C[:] = lin((110, 80, 46))
    w = N/4
    for i, (a, b) in enumerate(pal):
        t = yy/N
        x = (xx-(i+.5)*w)/(w/2)-.05*np.sin(t*5+i*2)
        half = .97*np.clip(np.sin(np.pi*np.clip(t*.93+.05, 0, 1)**.72), 0, 1)**.62*(1+.035*np.sin(t*37+i)+.03*np.sin(t*61+2*i)*(np.abs(x) > .6))
        if i == 3:
            half = half*(1-.45*np.exp(-((t-.72)/.05)**2)*(x > 0))*(1-.3*np.exp(-((t-.45)/.03)**2)*(x < 0))
        inside = (np.abs(x) < half) & (np.floor(xx/w) == i) & (t < .985)
        e = np.abs(x)/np.maximum(half, .02)
        vein = np.abs(((t-.42*np.abs(x))*15) % 1-.5)*2
        ridge = np.exp(-((1-vein)/.13)**2)
        rib = np.exp(-(x/.045)**2)
        c = field.mix(np.broadcast_to(lin(a), C.shape), lin(b), field.ease(.5*mid+.55*e**2+.2*fine, .2, 1.3))
        c = c*(1+.35*ridge[..., None]*.5+.5*rib[..., None])*(1-.42*field.ease(e, .82, 1.)[..., None])
        spot = field.ease(field.noise(30+i, 20, 160, .8, shape=(N, N)), 1.5, 2.1)
        c = field.mix(c, lin((52, 34, 22)), .7*spot)
        C = np.where(inside[..., None], c, C)
        H = np.where(inside, .010*rib+.0045*ridge+.012*(1-e**2)+.002*mid, H)
        A = np.where(inside, 1., A)
    A = np.asarray(Image.fromarray((A*255).astype("u1")).filter(ImageFilter.GaussianBlur(.8)), "f4")/255
    return (*field.develop(C.clip(0, 1).astype("f4"), H.astype("f4"), np.full((N, N), .2, "f4"), 1., "wood", .8), 1., A)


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


FOX = [(.02, .50), (.10, .42), (.16, .40), (.18, .27), (.25, .37), (.36, .38), (.55, .36), (.66, .40), (.76, .52), (.86, .50), (.95, .34), (1.0, .16), (1.04, .34), (1.0, .56), (.90, .68), (.76, .68), (.71, .66), (.70, .84), (.735, .97), (.68, .97), (.645, .82),
       (.60, .68), (.42, .66), (.35, .72), (.30, .86), (.325, .97), (.27, .97), (.255, .82), (.24, .64), (.17, .56), (.08, .56)]          # a running fox with a great tail, snout to the left


class Pen:
    """Paint laid by a brush: layers of (mask, colour), drawn at three times the size."""
    def __init__(self, w, h, k=3):
        self.w, self.h, self.k, self.rows = w, h, k, []

    def shape(self, P, colour, wob=0.):
        im = Image.new("L", (self.w*self.k, self.h*self.k), 0)
        ImageDraw.Draw(im).polygon([(float(x)*self.k, float(y)*self.k) for x, y in P], fill=255)
        self.rows.append((np.asarray(im.resize((self.w, self.h), Image.LANCZOS), "f4")/255, lin(colour)))

    def line(self, P, wide, colour):
        im = Image.new("L", (self.w*self.k, self.h*self.k), 0)
        d = ImageDraw.Draw(im)
        q = [(float(x)*self.k, float(y)*self.k) for x, y in P]
        d.line(q, fill=255, width=max(1, int(wide*self.k)), joint="curve")
        for x, y in (q[0], q[-1]):
            r = wide*self.k/2
            d.ellipse((x-r, y-r, x+r, y+r), fill=255)
        self.rows.append((np.asarray(im.resize((self.w, self.h), Image.LANCZOS), "f4")/255, lin(colour)))

    def fox(self, x, y, w, colour, tip=CREAM, flip=False, tilt=0.):
        q = bez(FOX, 6)-(.5, .6)
        if flip:
            q = q*(-1, 1)
        c, s = math.cos(tilt), math.sin(tilt)
        put = lambda p: np.stack([x+w*(p[:, 0]*c-p[:, 1]*s), y+w*(p[:, 0]*s+p[:, 1]*c)], -1)
        self.shape(put(q), colour)
        t = np.array([(.945, .36), (1.0, .16), (1.04, .34), (1.01, .44)])-(.5, .6)
        self.shape(put(bez(t*((-1, 1) if flip else (1, 1)), 6)), tip)
        b = np.array([(.10, .53), (.17, .555), (.26, .64), (.42, .655), (.40, .62), (.28, .57), (.18, .50)])-(.5, .6)
        self.shape(put(bez(b*((-1, 1) if flip else (1, 1)), 6)), tip)
        e = np.array([(.135, .46), (.15, .455), (.155, .47), (.14, .475)])-(.5, .6)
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
        col = c*(1+.09*mid+.09*brush)[..., None]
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
        for k in range(3):
            p.line([(x-90+k*26, y+k*20), (x+90-k*20, y+k*20)], 13, (170, 190, 190))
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
    # drawings in ash and red earth: a teacher and her kits, a hand, a moon, a tally
    ax, ay = 760, h+70
    ash = (58, 50, 46)
    p.fox(ax+150, ay+130, 210, ash, (150, 140, 124))
    for i in range(5):
        p.fox(ax+330+i*70, ay+185+8*(i % 2), 64, ash, (150, 140, 124))
    for i in range(13):
        p.line([(ax+20+i*22, ay+300), (ax+24+i*22, ay+352)], 7, ORANGE2)
        if i % 5 == 4:
            p.line([(ax+20+(i-4)*22-8, ay+348), (ax+24+i*22+4, ay+302)], 7, ORANGE2)
    p.line([(ax+470+52*math.cos(a), ay+350+52*math.sin(a)) for a in np.linspace(.7, 5.4, 20)], 13, ash)
    for i in range(3):
        hx, hy = ax+90+i*170, ay+520+20*(i % 2)
        p.shape([(hx+34*math.cos(a), hy+38*math.sin(a)) for a in np.linspace(0, math.tau, 20)], ORANGE if i != 1 else ash)
        for k in range(4):
            a = -math.pi/2+(k-1.5)*.36
            p.line([(hx+26*math.cos(a), hy+26*math.sin(a)), (hx+72*math.cos(a), hy+72*math.sin(a))], 17, ORANGE if i != 1 else ash)
    # the coast: a cut line, with a ring for each den and a thread between them
    X, Y = 1370, h+40
    coast = np.array([(0, 640), (60, 560), (40, 470), (120, 420), (170, 330), (140, 250), (230, 190), (330, 210), (370, 130), (470, 90), (560, 120), (640, 60)], float)+(X, Y)
    C_ = bez(coast, 10)[:110]
    for k in range(3):
        p.line(C_+(k*17, k*19), (17, 7, 5)[k], ((54, 34, 24), (96, 64, 44), (120, 84, 58))[k])
    dens = [(120, 330), (210, 480), (320, 340), (430, 240), (470, 430), (330, 590), (580, 330), (540, 560)]
    for i, (a, b) in enumerate(dens):
        p.line([(X+a+24*math.cos(t), Y+b+24*math.sin(t)) for t in np.linspace(0, math.tau, 22)], 9, (54, 34, 24))
        p.line([(X+a+8*math.cos(t), Y+b+8*math.sin(t)) for t in np.linspace(0, math.tau, 12)], 8, ORANGE)
        if i:
            c, d = dens[i-1]
            u = np.array([a-c, b-d])/math.hypot(a-c, b-d)*30
            p.line([(X+c+u[0], Y+d+u[1]), (X+(a+c)/2+14, Y+(b+d)/2-12), (X+a-u[0], Y+b-u[1])], 5, (96, 64, 44))
    C, A, keep, mid = worn(p, 51, .42)
    return (*field.develop(C.clip(0, 1), (.0008*mid*A).astype("f4"), np.full((n, n), .06, "f4"), 4., "plaster", .5), 4., (A*keep).astype("f4"))


MURALS = dict(frieze=(0., .5, 1., 1.), hearth=(.02, .02, .33, .47), ash=(.36, .10, .66, .47), coast=(.665, .13, .99, .485))        # u0, v0, u1, v1 of the sheet, v up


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
    p.shape([(524, 810), (1012, 810), (1012, 1004), (524, 1004)], (226, 150, 62))
    C, A, keep, mid = worn(p, 61, .02)
    q = field.noise(66, 40, 500, .5, stretch=.3, shape=(field.N, field.N))[:n, :n]
    crease = field.noise(67, 3, 20, 1., shape=(field.N, field.N))[:n, :n]
    C = C*(1+.09*q+.07*crease)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), (.0006*q+.0016*crease).astype("f4"), np.full((n, n), .1, "f4"), 1., "plaster", .7), 1., A)


PAPERS = dict(kite=(0., .30, .5, 1.), ribbon=(.02, .02, .48, .28), mask0=(.51, .66, .74, .97), mask1=(.76, .66, .99, .97), strip=(.51, .23, .99, .395), plain=(.515, .02, .985, .205), **{f"charm{i}": ((560+i*124-52)/1024, 1-604/1024, (560+i*124+52)/1024, 1-402/1024) for i in range(4)})


def bone():
    """Bone that has lain in earth: yellow, long pores, cracks along its length."""
    N = 1024
    n = lambda s, *a, **k: field.noise(s, *a, shape=(N, N), **k)
    big, mid, pore, crack = n(71, 2, 8, 1.3), n(72, 12, 120, .9), n(73, 60, 480, .5, stretch=.05), n(74, 8, 90, .8, stretch=.05)
    k = field.ease(-pore, 1.2, 1.9)
    c = np.exp(-(crack/.05)**2)*field.ease(big, .1, .9)
    C = field.mix(np.broadcast_to(lin((196, 172, 122)), (N, N, 3)), lin((140, 104, 62)), field.ease(.7*big+.5*mid, -.3, 1.5))
    C = field.mix(C, lin((54, 38, 26)), np.maximum(.75*k, .85*c))
    h = .004*big+.002*mid-.0025*k-.003*c
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.2+.1*mid).clip(.05, .5).astype("f4"), 2., "stone", .8), 2., None)


def turf():
    return cliff.cover(7, grass=((.020, .022, .007), (.094, .096, .030), (.215, .190, .078)))


def timber():
    return (*wood.timber(wood.Wood(base=(98, 70, 48), grey=.18, smoke=.22, wear=.5, checks=.7, knots=9., rings=110., tool="adze", joints=False, moss=.08, seed=11)), None)


def grey():
    return (*wood.timber(wood.Wood(base=(120, 98, 74), grey=.62, smoke=.05, wear=.6, checks=.9, knots=6., tool="adze", moss=.14, seed=12)), None)


def fibres():
    return fibre.sheet(fibre.Fibre(straw=(150, 122, 74), cane=(132, 100, 62), rope=(146, 118, 78), dark=(56, 42, 28), dye=ORANGE2, age=.3, wet=.12, weave="lozenge", seed=13))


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


PAINT = {D.EARTH: earth, D.FLOOR: floor, D.LIME: lime, D.STONE: stone, D.FLAG: flag, D.SHELL: shell, D.MOULD: mould, D.LEAF: leaf, D.MURAL: mural, D.PAPER: paper, D.BONE: bone, D.COVER: turf, D.WOOD: timber, D.GREY: grey, D.FIBRE: fibres, D.CLOTH: cloths, D.GOODS: pots, D.IRON: iron, D.PANE: pane}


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
    with ProcessPoolExecutor(4) as ex:
        for k in ex.map(one, W_):
            print(k, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
