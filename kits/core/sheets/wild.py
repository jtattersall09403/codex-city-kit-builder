"""What the wild leaves for people to build with: a bank of shell in its beds, clay furred with glowing mould, big dry leaves for a roof, bone out of the ground.

    colour, height, shine, metres, *more = wild.shell()          # lay it in level beds, whole repeats a course (kits/lilmothiit-den den_form.Chamber does)
    wild.mould(light=(70, 214, 176))      -> ..., metres, None, glow      the sheet lights itself: LOOKS wants glow=1.
    wild.leaf(pal=(((150, 110, 60), (96, 66, 36)), ...))  -> ..., metres, alpha      four leaves side by side, stalk up, a quarter of the width each: LOOKS wants cutout=True
    wild.bone(pale=(196, 172, 122))
From the Lilmothiit den kit.
"""
import math

import numpy as np
from PIL import Image, ImageFilter

from . import field


def lin(c):
    c = np.asarray(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def shell(n=2048, pal=(((224, 216, 198), (202, 193, 175)), ((196, 190, 178), (170, 165, 155)), ((150, 145, 142), (122, 118, 118))), earth=(172, 161, 140), seed=5):
    """A bank of shell in its layers: cockle, clam and mussel lying flat, seen on edge, white and grey, with a thin line of black hearth earth now and then. Level beds, so it may be laid in bands."""
    g = np.random.default_rng(seed)
    N = n
    H, C = np.zeros((N, N), "f4"), np.zeros((N, N, 3), "f4")
    C[:] = lin(earth)
    beds = []
    y = 0
    while y < N:                                            # beds of 7 to 22 cm, each of one meal's shell
        t = int(g.uniform(45, 150))
        beds.append((y, min(N, y+t), g.choice(3, p=(.55, .3, .15))))
        y += t
    big, mid, fine = field.noise(3, 2, 9, 1.4, shape=(N, N)), field.noise(4, 10, 80, 1., shape=(N, N)), field.noise(6, 120, 900, .4, shape=(N, N))
    ppm = N/3.
    for a, b, kind in beds:
        size = (.085, .115, .07)[kind]*ppm
        for _ in range(int((b-a)*N/(size*size*.38))):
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
            d = np.abs(v+arc)/np.maximum(.24*w*(1-(u/w)**2*.6), 1.6)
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
    C = field.mix(C, lin((70, 60, 52)), .6*dark)
    C = C*(1+.10*big+.06*fine)[..., None]
    h = .012*H+.004*big+.002*mid
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.10+.35*H*(1-dark)).astype("f4"), 3., "stone", .9), 3., None)


def mould(n=2048, clay=(74, 62, 50), fur=(128, 164, 146), light=(70, 214, 176), edge=(150, 240, 190), seed=9):
    """Clay furred with mould that shines blue-green: round colonies with a bright growing rim and a duller heart, dark clay between, bald where something rubbed."""
    g = np.random.default_rng(seed)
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
    bald = field.ease(big+.25*mid, -.25, .55)                 # hands and flanks have been here
    F, Rm = F*(1-bald), Rm*(1-bald)
    hair = np.clip(.72+.32*fine+.12*mid, .2, 1.4)
    C = field.mix(lin(clay)*(1+.16*mid[..., None]+.12*big[..., None]), lin(fur), (.50*F*hair).clip(0, 1))
    dots = np.zeros((N, N), "f4")                            # what gives the light is its fruit: points no bigger than a pea, thick along the growing rims
    x, y, r = g.integers(0, N, 26000), g.integers(0, N, 26000), g.uniform(.0025, .0060, 26000)*ppm
    k = g.random(26000) < .10+.75*Rm[y, x]+.28*F[y, x]
    for a, b, q in zip(x[k], y[k], r[k]):
        e = int(q*2.5)+1
        iy, ix = np.ix_(np.arange(b-e, b+e+1) % N, np.arange(a-e, a+e+1) % N)
        d = np.hypot(*np.meshgrid(np.arange(-e, e+1), np.arange(-e, e+1)))/q
        dots[iy, ix] = np.maximum(dots[iy, ix], np.exp(-d*d*.8))
    dots *= 1-bald
    glow = lin(light)*(F**1.6*hair*.075+Rm*hair*.15+dots*1.1)[..., None]
    glow += lin(edge)*(dots**2*.8)[..., None]
    C = field.mix(C, lin(fur)*1.4, .5*dots)
    h = .010*F*hair+.008*mid+.012*big
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.08+.12*F).astype("f4"), 3., "plaster", 1.1), 3., None, glow.clip(0, 1).astype("f4"))


LEAVES = [((150, 110, 60), (96, 66, 36)), ((178, 138, 72), (120, 82, 40)), ((126, 116, 62), (82, 74, 40)), ((134, 92, 52), (78, 50, 30))]


def leaf(n=1024, pal=LEAVES):
    """Four big dry leaves for a roof, stalk up and tip down, each in a quarter of the width: brown, ochre, dull green, one torn. A rib, side veins, a curled dark edge."""
    N = n
    C, H, A = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    mid, fine = field.noise(22, 8, 90, 1., shape=(N, N)), field.noise(23, 90, 500, .5, shape=(N, N))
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


def bone(pale=(196, 172, 122), deep=(140, 104, 62)):
    """Bone that has lain in earth: yellow, long pores, cracks along its length."""
    N = 1024
    n = lambda s, *a, **k: field.noise(s, *a, shape=(N, N), **k)
    big, mid, pore, crack = n(71, 2, 8, 1.3), n(72, 12, 120, .9), n(73, 60, 480, .5, stretch=.05), n(74, 8, 90, .8, stretch=.05)
    k = field.ease(-pore, 1.2, 1.9)
    c = np.exp(-(crack/.05)**2)*field.ease(big, .1, .9)
    C = field.mix(np.broadcast_to(lin(pale), (N, N, 3)), lin(deep), field.ease(.7*big+.5*mid, -.3, 1.5))
    C = field.mix(C, lin((54, 38, 26)), np.maximum(.75*k, .85*c))
    h = .004*big+.002*mid-.0025*k-.003*c
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.2+.1*mid).clip(.05, .5).astype("f4"), 2., "stone", .8), 2., None)
