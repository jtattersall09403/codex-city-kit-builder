"""The sheets of grown root. Painted as root grows: hundreds of strands, each with its own path, thickness and colour, the nearer over the further.

    python kits/root-and-sap/sheets.py OUT [name ...]

GRAIN RUNS ALONG U, the way the root grows. RooStrand is a bundle of running roots; RooSkin is the same wood where the strands have
closed into one smooth skin with scales of bark; RooMud is wet marsh mud with fine root in it; RooMoss is a cut-out: hanging root hair above, moss below.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

sys.path[:0] = [str(Path(__file__).resolve().parents[1]/"core")]
from sheets import field  # noqa: E402
from sheets.field import blur, ease, mix, noise  # noqa: E402

lin = lambda *c: ((np.array(c, "f4")/255+.055)/1.055)**2.4


def strands(N, seed, count, wide, sway, layers=3, ratio=1.):
    """Height 0..1, strand number, place across it -1..1, for `count` half-round roots along u. wide: least and most width in pixels."""
    g = np.random.default_rng(seed)
    H = np.full((N, N), -9., "f4")
    I = np.zeros((N, N), "i4")
    X = np.zeros((N, N), "f4")
    u = np.arange(N)/N*2*math.pi
    for i in range(count):
        big = g.random()**2.2
        w = wide[0]+(wide[1]-wide[0])*big
        v = g.random()*N
        for f in (1, 2, 3, 5, 8):
            v = v+sway*w**.4*g.normal()/f**1.15*np.sin(f*u+g.random()*6.28)*6
        ww = w*(1+.22*np.sin(g.integers(1, 4)*u+g.random()*6)+.10*np.sin(g.integers(5, 11)*u+g.random()*6))
        top = big*.30+g.random()*(.75-.15*big)+.10*np.sin(g.integers(1, 3)*u+g.random()*6)
        m = int(ww.max())+2
        o = np.arange(-m, m+1)
        rows = np.rint(v[None]+o[:, None]).astype(int)
        x = (rows-v[None])/ww[None]
        h = top[None]+(np.sqrt(np.maximum(1-x*x, 0))-1)*ww[None]/wide[1]*1.25
        h = np.where(abs(x) < 1, h, -9)
        r = rows % N
        c = np.broadcast_to(np.arange(N), r.shape)
        on = h > H[r, c]
        H[r[on], c[on]], I[r[on], c[on]], X[r[on], c[on]] = h[on], i, x[on]
    return H, I, X


def strand(N=2048, metres=2.4, seed=5, age=.5):
    H, I, X = strands(N, seed, 620, (8, 58), 1.15)
    g = np.random.default_rng(seed+1)
    lo = np.percentile(H, .5)
    H = np.clip(H, lo, None)
    fib = noise(seed+2, 6, 500, .7, stretch=.06, shape=(N, N))       # fibres along the root
    ring = noise(seed+3, 30, 260, .5, stretch=1.6, shape=(N, N))       # the small wrinkles across it
    crack = np.clip(noise(seed+4, 8, 240, .8, stretch=.12, shape=(N, N))-1.15, 0, 1)
    h = (H-lo)*.030+fib*.00055+ring*.00022-crack*.0032*(H > lo+.05)
    hue = g.random((620, 3))
    a, b, c = lin(128, 116, 98), lin(98, 84, 68), lin(148, 141, 126)
    t, q = hue[I, 0], hue[I, 1]
    C = mix(mix(a, b, t), c, ease(q, .62, 1.)*.8)
    depth = np.clip((H-lo)/(H.max()-lo), 0, 1)
    C = C*(.36+.74*ease(depth, .05, .75))[..., None]*(1+.13*fib+.03*ring)[..., None]
    C = mix(C, C*lin(120, 142, 92)*3.0, ease(noise(seed+7, 2, 24, 1.3, shape=(N, N)), .35, 1.7)*.55)       # a green damp in patches
    C = mix(C, lin(40, 32, 25), np.clip(crack*1.6, 0, .85))
    shine = np.clip(.20+.22*(1-depth)+.05*fib, 0, 1)
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), shine.astype("f4"), metres, "wood", .75)
    return C, h, shine, metres


def skin(N=1024, metres=1.6, seed=31):
    """The strands have closed: long low waves of grain, and scales of bark that lie along it."""
    g = np.random.default_rng(seed)
    H, I, X = strands(N, seed, 260, (9, 40), .8)
    H = blur(np.clip(H, np.percentile(H, 2), None), 2.2)
    # scales: lozenges in staggered rows, longer than wide, fading in and out in patches
    nu, nv = 40, 64
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    xx += 9*noise(seed+1, 1, 6, 1.4, shape=(N, N))
    yy += 9*noise(seed+2, 1, 6, 1.4, shape=(N, N))
    u, v = xx/N*nu, yy/N*nv
    r = np.floor(v)
    best = np.full((N, N), -9., "f4")
    who = np.zeros((N, N), "i4")
    for dv in (-1, 0, 1):
        rr = r+dv
        s = u+.5*(rr % 2)
        for du in (-1, 0, 1):
            cc = np.floor(s)+du
            x, y = s-cc-.5, v-rr-.5
            d = 1-np.sqrt((x/.86)**2+(y/.92)**2+1.1*abs(x*y))       # a leaf-shaped scale, its free end down the grain
            d = np.where(d > 0, d+.42*(.5-x), -9)       # each lies over the next
            on = d > best
            best = np.where(on, d, best)
            who = np.where(on, ((rr % nv)*nu+(cc % nu)).astype("i4"), who)
    patch = ease(noise(seed+5, 2, 9, 1.4, shape=(N, N)), -.7, .8)
    scale = np.clip(best, 0, .95)
    fib = noise(seed+3, 6, 400, .75, stretch=.08, shape=(N, N))
    H = (H-H.min())/(H.max()-H.min())
    h = H*.006+scale*.0062*patch+fib*.00035
    tone = g.random(nu*nv+1)[who]
    C = mix(lin(134, 120, 100), lin(112, 98, 78), H)
    C = mix(C, lin(156, 146, 126), ease(tone, .55, 1)*patch*.55)
    C = C*(.62+.5*ease(scale, .02, .35)*patch+.42*(1-patch))[..., None]*(1+.10*fib)[..., None]
    C = mix(C, C*lin(120, 142, 92)*3.0, ease(noise(seed+7, 2, 20, 1.3, shape=(N, N)), .5, 1.8)*.45)
    shine = np.clip(.30+.16*patch*scale+.04*fib, 0, 1)
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), shine.astype("f4"), metres, "wood", .6)
    return C, h, shine, metres


def mud(N=1024, metres=2.4, seed=51):
    big, mid, fine = noise(seed, 2, 12, 1.4, shape=(N, N)), noise(seed+1, 8, 70, 1.3, shape=(N, N)), noise(seed+2, 60, 480, .8, shape=(N, N))
    H, I, X = strands(N, seed+3, 46, (2, 9), 2.2)
    root = np.clip(H+.2, 0, 1)*(H > -5)*ease(big, -.6, .8)
    h = big*.007+mid*.0032+fine*.0006+root*.007
    wet = ease(-big-.4*mid, .1, 1.4)
    C = mix(lin(104, 92, 74), lin(78, 68, 53), ease(mid, -1, 1))
    C = mix(C, lin(56, 50, 40), wet*.75)
    C = mix(C, lin(134, 118, 94), np.clip(root*1.2, 0, 1)*.6)*(1+.08*fine)[..., None]
    shine = .10+.62*wet
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), shine.astype("f4"), metres, "stone", .35)
    return C, h, shine, metres


def moss(N=1024, seed=71):
    """A cut-out in two bands: 0 to .5 of the height root hair hanging from its upper edge, .5 to 1 a cushion of moss."""
    g = np.random.default_rng(seed)
    A = np.zeros((N, N), "f4")
    C = np.zeros((N, N, 3), "f4")
    C[:N//2], C[N//2:] = lin(92, 78, 58), lin(74, 86, 36)
    h = np.zeros((N, N), "f4")
    y = np.arange(N//2)
    for i in range(330):
        x0, L, w = g.random()*N, (N//2-14)*(.25+.75*g.random()**1.3), g.uniform(1.3, 4.2)
        t = y/L
        x = x0+g.normal()*34*t**1.5+9*np.sin(t*g.uniform(3, 9)+g.random()*6)*t
        ww = np.where(t < 1, w*(1-t*.7), 0)
        col = mix(lin(120, 104, 80), lin(66, 54, 40), np.full(1, g.random()))[0]*g.uniform(.7, 1.15)
        for d in range(-5, 6):
            on = abs(d) < ww
            xi = np.rint(x+d).astype(int) % N
            A[y[on], xi[on]] = 1
            C[y[on], xi[on]] = col*(1-.35*abs(d)/5)
            h[y[on], xi[on]] = .003*(1-abs(d)/5)
    A[:10] = 1
    # moss: sprigs over sprigs
    for i in range(5200):
        x, z = g.random()*N, g.random()
        yb = N-1-z**1.0*(N*.36+N*.09*math.sin(x/N*2*math.pi*3+1)+N*.03*math.sin(x/N*2*math.pi*11))
        a, L = g.normal(0, .7), g.uniform(12, 30)
        col = mix(lin(62, 78, 28), lin(132, 142, 62), np.full(1, g.random()*.6+.4*z))[0]*(.45+.65*z)
        s = np.linspace(0, 1, 16)
        px, py = x+np.sin(a)*L*s, yb-np.cos(a)*L*s
        for d in (-2, -1, 0, 1, 2):
            xi, yi = np.rint(px+d*(1-s*.6)).astype(int) % N, np.clip(np.rint(py).astype(int), N//2+2, N-1)
            A[yi, xi], C[yi, xi], h[yi, xi] = 1, col*(1-.14*abs(d)), .004*z
    A[N-int(N*.06):] = 1
    return C, h, np.full((N, N), .10, "f4"), 1., A


def amber(N=512, seed=91):
    """Sap showing through a skin of root: what glows at the end of a chamber."""
    H, I, X = strands(N, seed, 90, (5, 26), 1.6)
    H = np.clip(H, -1.2, None)
    gap = ease(-H, -.35, .55)
    v = ease(noise(seed+1, 2, 20, 1.2, shape=(N, N)), -1, 1.5)
    C = mix(lin(92, 74, 52)*np.ones((N, N, 3), "f4"), mix(lin(150, 74, 14), lin(232, 150, 44), v), gap)
    C = C*np.clip(.62+.42*H, .22, 1.35)[..., None]          # the dark between the strands
    G = mix(lin(110, 46, 6), lin(238, 142, 34), v)*(gap**1.3)[..., None]
    return C, (H*.012).astype("f4"), np.clip(.25+.5*gap, 0, 1), 1.2, None, G


MADE = dict(RooStrand=strand, RooSkin=skin, RooMud=mud, RooMoss=moss, RooAmber=amber)


def paint(out, want=()):
    """Every sheet that is not there yet, or those asked for. The viewer's copy has the plain name."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for k, f in MADE.items():
        if k in want or not want and not (out/f"{k}_d.png").exists():
            C, h, s, m, *more = f()
            field.save(out, k, C, h, s, m, *more)
            (out/f"{k}.png").write_bytes((out/f"{k}_d.png").read_bytes())
            print("painted", k)


if __name__ == "__main__":
    paint(sys.argv[1], sys.argv[2:])
