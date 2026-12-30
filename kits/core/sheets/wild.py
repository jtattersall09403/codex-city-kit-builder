"""What the wild leaves for people to build with: a bank of shell in its beds, clay furred with glowing mould, big dry leaves for a roof, bone out of the ground.

    colour, height, shine, metres, *more = wild.shell()          # each shell to be seen; lay it in level beds, whole repeats a course (kits/lilmothiit-den den_form.Chamber does)
    wild.mould(clay=(colour, height))    -> ..., metres, None, glow      grown on your own wall's sheet; it lights itself: LOOKS wants glow=1.
    wild.shine()   the same all light, for lines and shelves that are modelled;   wild.sand()   a grey beach;   wild.river_stone()   a boulder's skin with lichen and moss
    wild.leaf(pal=(((150, 110, 60), (96, 66, 36)), ...))  -> ..., metres, alpha      four leaves side by side, stalk up, a quarter of the width each: LOOKS wants cutout=True
    wild.bone(pale=(196, 172, 122))
From the Lilmothiit den kit.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import field


def lin(c):
    c = np.asarray(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def _fan(X, Y, r, a, ribs, kind):
    """One shell seen from its face, its hinge at the turn a: (inside, height 0..1, light of its ribs and rings). kind 0 cockle, 1 clam, 2 oyster, 3 a hollow one that shows its inside."""
    u, v = (X*np.cos(a)+Y*np.sin(a))/r, (-X*np.sin(a)+Y*np.cos(a))/r
    q = np.hypot(u+.92, v*1.02)                             # from the hinge
    t = np.arctan2(v, u+.92)
    lip = 1+(.045*np.cos(t*ribs*2) if kind == 0 else .06*np.sin(t*5+a*7) if kind == 2 else 0)
    d = np.hypot(u*(.96 if kind != 2 else .84), v*(1. if kind != 1 else 1.18))/lip
    on = np.clip((1-d)*r*.6, 0, 1)
    dome = np.sqrt(np.clip(1-d*d, 0, 1))
    if kind == 3:
        return on, .55-.42*dome+.35*np.exp(-((d-.93)/.07)**2), 1.08-.16*dome-.30*np.exp(-(np.hypot(u-.1, np.abs(v)-.5)/.16)**2)
    ring = np.cos(q*(26 if kind == 1 else 13)+(1.2*np.sin(t*4) if kind == 2 else 0))
    rib = np.cos(t*ribs*2) if kind == 0 else 0*t
    return on, dome*(.80 if kind != 2 else .55)+.10*rib*dome+.05*ring, 1+.17*rib+(.10 if kind == 0 else .15)*ring


def shell(n=2048, pal=((236, 230, 214), (214, 208, 194), (186, 184, 180), (150, 152, 158), (206, 178, 150), (226, 206, 176)), earth=(78, 62, 48), ash=(46, 38, 33), bands=((.10, .035), (.43, .020), (.72, .045)), seed=5, metres=3.):
    """A bank of shell as the sea or a spade cuts it: cockles, clams, oysters and broken bits, each to be seen, packed face over face in brown earth, with thin dark beds of raked hearth ash. Level beds, so it may be laid in bands. bands: (how high up the sheet, half its thickness)."""
    g = np.random.default_rng(seed)
    N = n
    ppm = N/metres
    big, mid, fine = field.noise(3, 2, 9, 1.4, shape=(N, N)), field.noise(4, 10, 80, 1., shape=(N, N)), field.noise(6, 120, 900, .4, shape=(N, N))
    yy = np.arange(N)[:, None]/N
    wav = .010*field.noise(8, 2, 12, 1.2, shape=(N, N))
    bed = np.zeros((N, N), "f4")
    for y, t in bands:
        bed = np.maximum(bed, np.exp(-(np.abs((yy-y+wav+.5) % 1-.5)/t)**4))
    H = (.05+.05*mid).astype("f4")
    C = (lin(earth)*(1+.18*mid+.12*fine)[..., None]).astype("f4")
    m = (np.array((5200, 4600, 1100))*(metres/3)**2).astype(int)
    size = np.concatenate([g.uniform(*q, k) for q, k in zip(((.014, .026), (.026, .050), (.045, .078)), m)])*ppm
    top = np.concatenate([g.uniform(*q, k) for q, k in zip(((0, .5), (.15, .8), (.35, 1.)), m)])
    for i in np.argsort(top+g.uniform(0, .25, len(top))):   # the deep ones first
        r = size[i]
        x, y = g.uniform(0, N), g.uniform(0, N)
        if g.random() < .86*bed[int(y) % N, int(x) % N]:
            continue
        e = int(r*1.2)+2
        X, Y = np.meshgrid(np.arange(-e, e+1), np.arange(-e, e+1))
        iy, ix = np.ix_((int(y)+np.arange(-e, e+1)) % N, (int(x)+np.arange(-e, e+1)) % N)
        kind = int(g.choice(4, p=(.36, .27, .20, .17)))
        a, sq = g.uniform(0, math.tau), g.uniform(.45, 1.)  # leaning away from the eye, so foreshortened
        b = g.uniform(0, math.pi)
        Xs, Ys = X*math.cos(b)+Y*math.sin(b), (-X*math.sin(b)+Y*math.cos(b))/sq
        on, dome, light = _fan(Xs, Ys, r, a, int(g.integers(7, 12)), kind)
        if r < .03*ppm and g.random() < .5:                 # broken: half of it is gone
            on = on*(np.cos(a*3)*X+np.sin(a*3)*Y > -.1*r)
        lean = (X*math.cos(b*2)+Y*math.sin(b*2))/r*g.uniform(-.22, .22)
        z = .22+top[i]*.5+dome*.45*min(1., r/(.045*ppm))+lean
        new = on > .5
        shade = np.exp(-np.clip(np.hypot(Xs, Ys)/r-1, 0, 1)/.14)*.62      # each throws its shade on those under it
        C[iy, ix] *= (1-shade*(1-on))[..., None]
        c = lin(np.array(pal[int(g.choice(len(pal), p=(.28, .24, .16, .10, .10, .12)))], float)*g.uniform(.80, 1.06))
        C[iy, ix] = np.where(new[..., None], c*(light*(.70+.34*dome))[..., None], C[iy, ix])
        H[iy, ix] = np.where(new, z, H[iy, ix])
    dirt = field.ease(.8*big+.7*mid-1.2*H, .1, 1.1)
    C = field.mix(C, lin(earth)*(.9+.2*fine)[..., None], .62*dirt)
    C = field.mix(C, lin(ash)*(1+.25*fine+.2*mid)[..., None], (.86*bed*(1-.5*(H > .75))).clip(0, 1))
    h = .034*H+.006*big-.012*bed
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.08+.42*(H > .3)*(1-dirt)*(1-bed)).astype("f4"), metres, "stone", .8), metres, None)


def mould(n=2048, clay=None, fur=(70, 118, 108), light=(52, 214, 188), edge=(150, 246, 214), cover=.17, seed=9, metres=3.):
    """Dark clay on which mould shines blue-green: velvet mats that grow in drifts, brightest at their torn edges, running out in threads and single specks; most of the wall stays dark.
    clay: (colour, height) of a painted sheet to grow on, or none. cover: the share of the wall that is furred."""
    g = np.random.default_rng(seed)
    N = n
    f = lambda s, *a, **k: field.noise(s, *a, shape=(N, N), **k)
    big, mid, fine, hair = f(13, 2, 7, 1.3), f(14, 14, 160, 1.0), f(15, 160, 1000, .3), f(16, 60, 420, .5, stretch=.35)
    level = np.quantile(big+.42*mid, 1-cover)
    d = big+.42*mid+.10*hair-level                          # over 0 it is furred
    mat = field.ease(d, -.02, .16)
    rim = np.exp(-((d-.10)/.11)**2)
    vein = np.zeros((N, N), "f4")                            # threads that feel their way out over bare clay
    im = Image.new("L", (N, N), 0)
    dr = ImageDraw.Draw(im)
    ys, xs = np.nonzero((np.abs(d[::8, ::8]) < .05))
    for k in g.choice(len(ys), min(1100, len(ys)), replace=False):
        x, y, a = xs[k]*8., ys[k]*8., g.uniform(0, math.tau)
        P = [(x, y)]
        for _ in range(int(g.integers(5, 16))):
            a += g.normal(0, .5)
            x, y = x+math.cos(a)*13, y+math.sin(a)*13
            P.append((x, y))
        for i in (-N, 0, N):
            for j in (-N, 0, N):
                if any(-20 < p+i < N+20 and -20 < q+j < N+20 for p, q in P[:1]+P[-1:]):
                    dr.line([(p+i, q+j) for p, q in P], fill=int(g.uniform(70, 210)), width=int(g.integers(1, 4)))
    vein = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), "f4")/255*(1-mat)
    spot = np.zeros((N, N), "f4")
    near = field.ease(d, -.75, .05)
    x, y, r = g.integers(0, N, 9000), g.integers(0, N, 9000), g.uniform(1.2, 4.2, 9000)
    k = g.random(9000) < .03+.75*near[y, x]**2
    for a, b, q in zip(x[k], y[k], r[k]):
        e = int(q*2.5)+1
        iy, ix = np.ix_(np.arange(b-e, b+e+1) % N, np.arange(a-e, a+e+1) % N)
        z = np.hypot(*np.meshgrid(np.arange(-e, e+1), np.arange(-e, e+1)))/q
        spot[iy, ix] = np.maximum(spot[iy, ix], np.exp(-z*z*.9))
    pile = np.clip(.62+.30*fine+.26*hair+.16*mid, .05, 1.5)
    base, hb = clay if clay is not None else (lin((60, 48, 38))*(1+.2*mid+.1*fine)[..., None], .006*mid)
    C = field.mix(base, lin(fur)*(.55+.5*pile)[..., None], .85*mat)
    glow = lin(light)*(mat*pile*(.050+.10*np.clip(d, 0, 1))+rim*pile*.17+vein*.16+spot*.42)[..., None]+lin(edge)*(rim**2*pile*.05+spot**2*.30+.05*vein)[..., None]
    glow = glow*.42
    h = hb+.012*mat*(.6+.4*pile)+.002*vein
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.22-.14*mat).astype("f4"), metres, "plaster", 1.1), metres, None, glow.clip(0, 1).astype("f4"))


def sand(n=1024):
    """Grey beach sand, rippled, with broken shell and weed in it. Four metres a repeat."""
    f = lambda s, *a, **k: field.noise(s, *a, shape=(n, n), **k)
    big, mid, fine, rip = f(101, 2, 8, 1.3), f(102, 10, 90, 1.), f(103, 160, 500, .2), f(104, 8, 30, 1., stretch=.25)
    y = np.arange(n)[:, None]/n
    r = np.sin(y*math.tau*26+2.2*rip+1.4*big)*field.ease(big, -.8, .8)
    C = field.mix(np.broadcast_to(lin((158, 150, 132)), (n, n, 3)), lin((116, 108, 94)), field.ease(.8*big+.3*mid-.25*r, -.6, 1.5))
    C = C*(1+.12*fine)[..., None]
    g = np.random.default_rng(5)
    im, dk = Image.new("L", (n, n), 0), Image.new("L", (n, n), 0)
    a, b = ImageDraw.Draw(im), ImageDraw.Draw(dk)
    for _ in range(900):
        x, yy, q, t = g.uniform(0, n), g.uniform(0, n), g.uniform(1.2, 5.5), g.uniform(0, math.pi)
        a.polygon([(x+q*math.cos(t+k)*(1.5 if k in (0, math.pi) else .7), yy+q*math.sin(t+k)) for k in (0, 1.2, 2.2, math.pi, 4.4, 5.3)], fill=int(g.uniform(120, 255)))
    for _ in range(60):
        x, yy, t = g.uniform(0, n), g.uniform(0, n), g.uniform(-.5, .5)
        b.line([(x+k*9*math.cos(t+.3*math.sin(k)), yy+k*9*math.sin(t+.3*math.sin(k))) for k in range(int(g.integers(3, 9)))], fill=200, width=2)
    sh, wd = np.asarray(im, "f4")/255, np.asarray(dk, "f4")/255
    C = field.mix(field.mix(C, lin((228, 222, 206)), .85*sh), lin((58, 48, 34)), .7*wd)
    return (*field.develop(C.clip(0, 1).astype("f4"), (.012*r*.5+.006*big+.002*mid+.004*sh).astype("f4"), (.10+.2*sh).astype("f4"), 4., "plaster", .8), 4., None)


def river_stone(n=1024):
    """A river stone's skin: grey-brown, pitted, blotched with lichen and moss. Two metres a repeat."""
    f = lambda s, *a, **k: field.noise(s, *a, shape=(n, n), **k)
    big, mid, fine, pit, vein = f(91, 2, 8, 1.3), f(92, 10, 90, 1.1), f(93, 90, 500, .4), f(94, 40, 300, .7), f(95, 4, 40, 1.1)
    C = field.mix(np.broadcast_to(lin((118, 114, 102)), (n, n, 3)), lin((78, 74, 66)), field.ease(.7*big+.6*mid, -.6, 1.4))
    C = C*(1+.14*fine+.10*vein)[..., None]
    hole = field.ease(-pit, .9, 1.8)
    C = C*(1-.45*hole)[..., None]
    k = field.ease(f(96, 6, 60, 1.)+.4*mid, .75, 1.25)
    C = field.mix(C, lin((150, 152, 128))*(.8+.2*fine)[..., None], .6*k)
    g = field.ease(f(97, 3, 30, 1.2)+.35*mid, .55, 1.3)
    C = field.mix(C, lin((74, 88, 40))*(.8+.35*fine)[..., None], .65*g)
    h = .012*big+.008*mid+.003*fine-.006*hole+.002*k+.004*g
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.18+.08*mid-.1*g).clip(.03, .4).astype("f4"), 2., "stone", 1.), 2., None)


def shine(n=128, light=(110, 232, 200), fur=(120, 170, 150)):
    """Mould so thick that it is all light: for lines, shelves and threads that are modelled. Small, and the same everywhere."""
    f = field.noise(17, 6, 60, .6, shape=(n, n))
    C = lin(fur)*(1+.2*f)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), (.002*f).astype("f4"), np.full((n, n), .1, "f4"), .5, "plaster", .8), .5, None, (lin(light)*(.24+.08*f)[..., None]).clip(0, 1).astype("f4"))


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


def bone(pale=(206, 188, 146), deep=(150, 116, 72)):
    """Bone that has lain in earth: ivory, stained brown in clouds, its grain and its cracks along its length (the sheet's across), a few pores. Two metres a repeat."""
    N = 1024
    n = lambda s, *a, **k: field.noise(s, *a, shape=(N, N), **k)
    big, cloud, grain, fine, crack, pore = n(71, 2, 6, 1.4), n(75, 3, 16, 1.4), n(72, 10, 160, .9, stretch=.06), n(73, 60, 480, .5, stretch=.05), n(74, 5, 40, 1., stretch=.05), n(76, 60, 200, .5, stretch=.35)
    C = field.mix(np.broadcast_to(lin(pale), (N, N, 3)), lin(deep), .85*field.ease(.7*big+.6*cloud, -.1, 1.6))
    C = C*(1+.10*grain+.06*fine)[..., None]
    c = np.exp(-(crack/.035)**2)*field.ease(big+.5*cloud, .0, .8)
    k = field.ease(pore, 2.0, 2.6)
    C = field.mix(C, lin((74, 54, 36)), np.maximum(.65*c, .5*k))
    h = .003*big+.0007*grain+.0003*fine-.003*c-.0015*k
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.24+.05*grain).clip(.05, .5).astype("f4"), 2., "stone", .5), 2., None)
