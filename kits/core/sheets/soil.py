"""Earth and what is laid on it, seen from arm's length: every crumb, stone and thread of root is there. 2048, 4 m, for walls a player stands before.

    colour, height, shine, metres, alpha = soil.dug()                 # clods, crumb, stones bedded in it, root threads, cracks
    soil.trodden()                                                    # the same beaten to a floor: dents, scuffs, stones worn level
    soil.limewash()                                                   # lime over daub: net cracks, scales gone from it with a white lip, runs
    *sheet, glow = soil.mould()                                       # soft mould that lights itself and thins grain by grain, with no edge: LOOKS glow=1.
    soil.bone()                                                       # smooth old bone, honey and brown in clouds, pits in patches: 1024, 2 m

From the Lilmothiit den kit. Tried first: `plaster.plaster` with a mud coat, which is smooth between its flakes and turns orange by firelight; `wild.mould`, whose mats have
an edge like cut paper from a pace away; `beast.bone`, whose grain reads as thatch on anything broad. The two last are right for what is far or thin."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import field


def lin(c):
    c = np.asarray(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def crackle(n, count, seed, long=1., wide=.0026):
    """Cracks as a dry coat gets them: each runs on by small sharp turns, forks, thins and gives out; they come up against one another and stop. Returns the lines, 0 to 1, that wrap at the sheet's edges."""
    g = np.random.default_rng(seed+900)
    ss = 2
    N_ = n*ss
    im = Image.new("L", (N_, N_), 0)
    d = ImageDraw.Draw(im)
    def run(x, y, a, w, steps, deep):
        a0 = a
        for i in range(steps):
            a = a0+g.normal(0, .55)
            a0 += g.normal(0, .10)
            l = g.uniform(.004, .013)*N_
            x1, y1 = x+math.cos(a)*l, y+math.sin(a)*l
            q = max(1, int(w*(1-.85*i/steps)*g.uniform(.6, 1.25)))
            for u in (-N_, 0, N_):
                for v in (-N_, 0, N_):
                    if -80 < x+u < N_+80 and -80 < y+v < N_+80:
                        d.line([(x+u, y+v), (x1+u, y1+v)], fill=int(255*(1-.45*i/steps)), width=q)
            x, y = x1 % N_, y1 % N_
            if deep < 3 and g.random() < .14:
                run(x, y, a0+g.choice((-1, 1))*g.uniform(.6, 1.35), w*.62*(1-.5*i/steps), int(steps*g.uniform(.25, .6))+1, deep+1)
    for _ in range(count):
        run(*g.uniform(0, N_, 2), g.uniform(0, math.tau), wide*N_*g.uniform(.6, 1.3), int(g.integers(14, 46)*long)+3, 0)
    return (np.asarray(im.resize((n, n), Image.LANCZOS), "f4")/255,)


def ground(seed, base, dark, pale, metres=4., n=2048, stones=620, threads=330, cracks=1., packed=0.):
    """Earth as a spade leaves it: clods and crumb of every size, small stones bedded in it with the earth pulled away from them, root threads that go in and out, cracks where it has dried.
    packed: how far feet have trodden it flat. Returns (colour, height, shine), before `develop`."""
    from scipy.ndimage import gaussian_filter, distance_transform_edt
    k, g = n/metres, np.random.default_rng(seed)
    f = lambda s, lo, hi, b_=1., **q: field.noise(seed*100+s, lo, min(hi, n//2), b_, shape=(n, n), **q)
    m = metres
    big, mid, clod, crumb, grit = f(1, 2, 3*m, 1.3), f(2, 3*m, 14*m, 1.1), f(3, 10*m, 46*m, 1.0), f(4, 40*m, 150*m, .8), f(5, 130*m, 420*m, .3)
    ridge = 1-np.abs(clod)                                  # clods stand up with creases between them
    H = .012*big+.009*mid+(.0062*ridge+.0021*crumb+.0006*grit)*(1-.72*packed)
    C = field.mix(np.broadcast_to(lin(base), (n, n, 3)), lin(dark), field.ease(.8*big+.45*mid-.35*ridge, -.2, 1.5))
    C = field.mix(C, lin(pale), .60*field.ease(.75*f(6, 2, 7*m, 1.2)+.55*ridge+.12*crumb, .5, 1.9))
    C = C*(1+.16*clod+.09*crumb+.05*grit)[..., None]
    ss = 2                                                  # drawn at twice the size, brought down: no stair on an edge
    im, th = (Image.new("L", (n*ss, n*ss), 0) for _ in range(2))
    di, dt = ImageDraw.Draw(im), ImageDraw.Draw(th)
    N_ = n*ss
    def wrapped(draw, P, *a_, **q):
        x, y = np.array(P).T
        for i in ((-N_, 0, N_) if x.min() < 200 or x.max() > N_-200 else (0,)):
            for j in ((-N_, 0, N_) if y.min() < 200 or y.max() > N_-200 else (0,)):
                draw([(u+i, v+j) for u, v in P], *a_, **q)
    for _ in range(stones):
        x, y = g.uniform(0, N_, 2)
        r = k*ss*min(.034, .0045*g.pareto(1.7)+.0045)
        a, e = g.uniform(0, math.pi), g.uniform(.55, .95)
        q = np.arange(10)*math.tau/10
        w = 1+g.uniform(-.16, .16, 10)
        X, Y = r*w*np.cos(q), r*w*e*np.sin(q)
        wrapped(di.polygon, list(zip(x+X*math.cos(a)-Y*math.sin(a), y+X*math.sin(a)+Y*math.cos(a))), fill=int(g.uniform(90, 255)))
    def thread(x, y, a, w, long, deep=0):
        P = [(x, y)]
        for i in range(int(long)):
            a += g.normal(0, .30)
            x, y = x+math.cos(a)*.018*k*ss, y+math.sin(a)*.018*k*ss
            P.append((x, y))
            if deep < 2 and g.random() < .10:
                thread(x, y, a+g.choice((-1, 1))*g.uniform(.4, 1.1), w*.6, long*.45, deep+1)
        for i in range(0, len(P)-1, 3):
            wrapped(dt.line, P[i:i+4], fill=int(g.uniform(130, 255)), width=max(1, int(w*(1-.7*i/len(P)))), joint="curve")
    for _ in range(threads):
        thread(*g.uniform(0, N_, 2), g.uniform(0, math.tau), g.uniform(.0018, .0062)*k*ss, g.uniform(9, 34))
    st, rt = (np.asarray(q.resize((n, n), Image.LANCZOS), "f4")/255 for q in (im, th))
    on = field.ease(st, .12, .34)
    dome = np.sqrt(np.clip(distance_transform_edt(st > .2)/(.010*k), 0, 1))
    round_ = gaussian_filter(on, .012*k)*(1-on)             # the earth has drawn away from each stone
    tone = lin((104, 92, 76))*(.45+.75*st)[..., None]*(1+.12*grit+.10*mid)[..., None]
    C = field.mix(C*(1-.75*np.clip(round_*2.2, 0, 1))[..., None], tone, .9*on)
    H = H-.010*np.clip(round_*2, 0, 1)+.009*dome*on
    C = field.mix(C, lin((112, 86, 58))*(.55+.6*rt)[..., None], .85*field.ease(rt, .12, .5))
    H = H+.0045*rt
    line = crackle(n, 46, seed+2)[0]*cracks*(1-on)*(.6+.4*field.ease(big, -.8, .6))      # where it has dried it has parted
    C = C*(1-.72*line)[..., None]
    H = H-.011*line
    return C, H, (.10+.05*field.ease(-big, .4, 1.4)+.05*on).astype("f4")


def dug(base=(104, 78, 54), dark=(62, 47, 35), pale=(138, 108, 76), seed=31, **k):
    """The wall of a dug room, a bank, a grave's side."""
    C, H, s = ground(seed, base, dark, pale, **k)
    return (*field.develop(C.clip(0, 1).astype("f4"), H.astype("f4"), s, 4., "plaster", .14), 4., None)


def trodden(base=(108, 86, 64), dark=(70, 55, 42), pale=(136, 112, 82), seed=37):
    """Dug earth trodden to a floor: beaten flat, polished in the middle of its ways, dents and scuffs in it, stones worn level."""
    C, H, s = ground(seed, base, dark, pale, stones=1500, threads=60, cracks=.8, packed=.75)
    n = len(H)
    f = lambda k, *a, **q: field.noise(3700+k, *a, shape=(n, n), **q)
    dent = field.ease(f(11, 8, 40, 1.2), .9, 1.9)
    scuff = field.ease(f(12, 20, 300, .8, stretch=.12), 1.0, 2.0)*field.ease(f(13, 2, 9), -.2, .8)
    C = C*(1-.28*dent+.16*scuff)[..., None]
    return (*field.develop(C.clip(0, 1).astype("f4"), (H-.012*dent-.002*scuff).astype("f4"), (s+.10*field.ease(f(14, 2, 8), .2, 1.4)).astype("f4"), 4., "plaster", .5), 4., None)


def limewash(wash=(206, 192, 160), old_=(176, 152, 112), daub=((128, 98, 68), (86, 65, 46), (158, 126, 88)), gone_=.095, seed=44, n=2048):
    """Lime wash over daub: many coats brushed on over the years, hair cracks in nets, flakes gone from it in scales with a white lip and the daub behind, rain runs, hand height rubbed and the foot sooted by the picture of the wall itself."""
    from scipy.ndimage import gaussian_filter
    f = lambda k, *a, **q: field.noise(seed*100+k, *a, shape=(n, n), **q)
    big, mid, brush, fine, grit = f(1, 2, 9, 1.3), f(2, 9, 70, 1.1), f(3, 14, 420, .8, stretch=.22), f(4, 90, 420, .7), f(5, 420, 1000, .3)
    under, hu, _ = ground(seed, *daub, stones=700, threads=90, cracks=1.)
    d = f(6, 2, 13, 1.5)+.24*f(7, 13, 120, 1.2)+.05*fine     # over the line the coat has gone, in scales
    edge = np.quantile(d, 1-gone_)
    gone = field.ease(d, edge-.012, edge+.022)
    lip = np.exp(-((d-edge+.07)/.055)**2)*(1-gone)
    old = field.ease(d, edge-.55, edge-.10)*(1-gone)        # and round each the last coat only is left, thinner and yellower
    C = field.mix(np.broadcast_to(lin(wash), (n, n, 3)), lin(old_), .65*field.ease(.8*big+.5*mid, -.3, 1.6))
    C = C*(1+.028*brush+.05*mid+.030*fine+.02*grit)[..., None]
    C = field.mix(C, lin((168, 138, 96)), .55*old)
    run = field.ease(f(8, 6, 180, .7, stretch=5.), .9, 2.2)*field.ease(f(9, 2, 8), 0, 1.2)
    C = field.mix(C, lin((112, 88, 60)), .42*run)
    line = np.maximum(crackle(n, 34, seed)[0], .55*crackle(n, 90, seed+1, long=.35, wide=.0014)[0])*(1-gone)
    soft = gaussian_filter(line, 10)*2.                      # the coat has curled up on both sides of a crack
    C = C*(1-.72*line)[..., None]*(1-.10*np.clip(soft, 0, 1))[..., None]
    C = field.mix(C, lin((226, 216, 190)), .55*lip)
    C = field.mix(C, under*(.80-.35*np.clip(gaussian_filter(1-gone, 9)*2, 0, 1))[..., None], gone)
    h = .014*big+.0006*brush+.0005*fine+.0002*grit+.0015*mid-.0075*line+.004*lip-.0025*old+.0035*soft
    h = h*(1-gone)+(hu*.8-.020)*gone
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.10+.03*big).clip(.03, .3).astype("f4"), 4., "plaster", .22), 4., None)


def mould(clay=((74, 58, 44), (42, 33, 26), (98, 78, 58)), fur=(70, 118, 106), light=(52, 208, 180), edge=(160, 246, 216), cover=.26, seed=33, n=2048, metres=3.):
    """Mould on dug earth: soft fur in drifts that fades out grain by grain, thick and bright at its heart, spore dust round it, and threads too fine to count at its edge. Most of the wall stays dark. It lights itself."""
    from scipy.ndimage import gaussian_filter
    c, hb, s = ground(seed, *clay, metres=metres, stones=500, threads=140, cracks=1.)
    f = lambda k, *a, **q: field.noise(seed*100+k, *a, shape=(n, n), **q)
    big, mid, wool, pile, spore, hair = f(1, 2, 6, 1.4), f(2, 6, 60, 1.25), f(3, 40, 260, 1.0), f(4, 260, 1000, .2), f(5, 200, 700, .1), f(6, 30, 500, .9, stretch=.3)
    d = big+.55*mid
    d = d-np.quantile(d, 1-cover)
    soft = field.ease(d+.20*wool, -.30, 1.0)                # no edge anywhere: it thins into single grains
    grain = field.ease(soft*2.0+.42*pile+.18*wool-.62, 0, 1.15)
    vein = np.exp(-(np.abs(f(7, 16, 110, 1.2)+.12*wool)/.030)**2)*field.ease(d, -.80, -.02)*(1-field.ease(d, .25, .8))
    dust = field.ease(spore, 2.55, 3.2)*field.ease(d, -1.1, .1)
    fluff = np.clip(.50+.34*wool+.20*pile+.18*hair, .04, 1.6)
    C = field.mix(c, lin(fur)*(.42+.62*fluff)[..., None], .88*grain)
    L = lin(light)*(grain*fluff*(.035+.150*soft**2)+.22*vein*(.5+.5*fluff)+.42*dust)[..., None]+lin(edge)*(.060*(grain*np.clip(fluff-.75, 0, 1))*soft+.25*dust**2)[..., None]
    h = hb+.016*soft*grain*(.35+.65*fluff)+.002*vein
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.20-.13*grain).astype("f4"), metres, "plaster", 1.), metres, None, (gaussian_filter(L, (.6, .6, 0))*.62).clip(0, 1).astype("f4"))


def bone(pale=(208, 192, 154), deep=(158, 124, 80), stain=(96, 72, 48), seed=71, n=1024):
    """Bone out of earth: ivory gone honey and brown where the wet lay, smooth, its grain only just seen, pits and pores in patches, a few long hair cracks. Two metres a repeat, its length along the sheet."""
    f = lambda k, *a, **q: field.noise(seed*100+k, *a, shape=(n, n), **q)
    big, cloud, grain, fine, pits, pore, crack = f(1, 2, 6, 1.4), f(2, 4, 26, 1.3), f(3, 10, 220, 1.0, stretch=.10), f(4, 120, 500, .4), f(5, 30, 110, .7), f(6, 110, 300, .3), f(7, 4, 34, 1.1, stretch=.10)
    C = field.mix(np.broadcast_to(lin(pale), (n, n, 3)), lin(deep), .80*field.ease(.7*big+.55*cloud, -.2, 1.7))
    C = field.mix(C, lin(stain), .60*field.ease(.6*cloud+.5*pits+.4*big, 1.1, 2.4))
    C = C*(1+.030*grain+.015*fine+.05*cloud)[..., None]
    c = np.exp(-(crack/.018)**2)*field.ease(big, .1, 1.1)
    p = field.ease(pore, 1.7, 2.6)*field.ease(cloud, -.1, 1.1)
    C = field.mix(C, lin((70, 52, 36)), np.maximum(.55*c, .62*p))
    h = .005*big+.0030*cloud+.0008*grain+.0002*fine-.0022*c-.0026*p-.0016*field.ease(pits, .8, 2.)
    return (*field.develop(C.clip(0, 1).astype("f4"), h.astype("f4"), (.24+.04*cloud).clip(.05, .5).astype("f4"), 2., "stone", 0.), 2., None)
