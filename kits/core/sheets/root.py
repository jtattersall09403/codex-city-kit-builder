"""What grows: running root and bark, the skin it closes into, marsh mud, heartwood cut by hand, wicker, Hist sap, and the flesh, cap and light of a giant fungus.

    from sheets import root
    colour, height, shine, metres = root.strand()              the grain runs along U, the way a root grows
    colour, height, shine, metres, _, glow = root.sap()        `sap`, `amber` and `glow` give light: save them with glow=

Painted as root grows: hundreds of strands, each with its own path, thickness and colour, the nearer over the further. From Teel-Fen (strand, skin, mud,
amber) and the root-canopy lane (the rest). A second people changes `seed` and the vertex colour, or adds a setting here.
"""
import math

import numpy as np
from scipy import ndimage as ndi  # noqa: F401

from . import field
from .field import blur, ease, mix, noise
from .hide import laced as hide  # noqa: F401   its old address still answers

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
    """Old bark over roots that grew together: furrows that part and join along it, plates between them broken across, a rough skin, moss that roots in the furrows and
    climbs out. One hue throughout: strands each of a tone of their own, and damp laid on as a tint, read as camouflage cloth."""
    s = (N, N)
    H, I, X = strands(N, seed, 300, (14, 74), 1.15)
    H = blur(np.clip(H, np.percentile(H, .5), None), 1.6)
    H = (H-H.min())/(H.max()-H.min())
    net = np.full(s, 9., "f4")          # the furrows: where any of three long wandering fields crosses nought
    for k, (lo, hi, st, w) in enumerate(((2, 9, .11, .20), (4, 20, .12, .19), (10, 60, .13, .30))):
        net = np.minimum(net, abs(noise(seed+10+k, lo, hi, 1.25, stretch=st, shape=s))/w)
    plate = ease(net, .10, .95)          # 0 in a furrow, 1 on a plate
    snap = np.clip(1-abs(noise(seed+20, 14, 90, 1.1, stretch=2.6, shape=s))/.10, 0, 1)*ease(noise(seed+21, 3, 24, 1.2, shape=s), -.2, .9)          # breaks across the plates
    fib = noise(seed+2, 8, 520, .75, stretch=.10, shape=s)
    grain = noise(seed+3, 40, 700, .55, shape=s)
    flake = noise(seed+4, 10, 90, 1., stretch=.35, shape=s)
    deep = np.full(s, 9., "f4")          # and the great ones, a hand apart: what a trunk shows from across a yard
    for k, (lo, hi) in enumerate(((1, 3.2), (1.5, 6))):          # waves along it; six times as many across
        deep = np.minimum(deep, abs(noise(seed+30+k, lo, hi, .6, stretch=(.17, .15)[k], shape=s)+.10*noise(seed+40+k, 6, 50, 1.2, stretch=.3, shape=s))/(.62, .50)[k])
    ridge = ease(deep, .04, .95)
    top = plate*(1-.75*snap)*(.25+.75*ridge)
    h = H*.014+ridge*.024+top*.0090+flake*.0009*plate+fib*.0006+grain*.00035
    damp = ease(noise(seed+7, 3, 60, 1.15, shape=s)+.35*(1-plate)-.25*flake,  .95, 1.9)
    tuft = noise(seed+8, 60, 640, .7, shape=s)
    C = mix(lin(38, 30, 23), mix(lin(98, 83, 66), lin(136, 122, 101), ease(flake+.6*fib, -1.1, 1.5)), np.clip(top*.92+.08, 0, 1))
    C = C*(.30+.80*ridge)[..., None]*(1+.12*fib+.11*grain)[..., None]
    g = np.clip(damp*(.75+.45*tuft), 0, 1)
    C = mix(C, mix(lin(36, 42, 22), lin(88, 98, 52), ease(tuft, -1.2, 1.6))*(.72+.4*plate)[..., None], g*.88)
    h = h+g*(.0022+.0016*tuft)
    shine = np.clip(.24+.10*(1-top)+.05*fib-.12*g, 0, 1)
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), shine.astype("f4"), metres, "wood", .85)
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


def heart(N=2048, metres=2.4, seed=71):
    """Heartwood cut by hand from inside a living trunk: adze scallops in uneven rows across a grain that runs up the wall (along v)."""
    g = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    H = np.full((N, N), 9., "f4")
    who = np.zeros((N, N), "i4")
    nu, nv = 17, 13
    jx, jy, dp = g.uniform(-.30, .30, (3, nv, nu)), g.uniform(-.34, .34, (3, nv, nu)), g.uniform(.6, 1.3, (3, nv, nu))
    for k in range(2):          # two passes of the adze, the second between the first
        for r in range(nv):
            for c in range(nu):
                x, y = (c+.5*(r % 2)+.5*k+jx[k][r, c])*N/nu, (r+.5*k+jy[k][r, c])*N/nv
                a, b = N/nu*.62, N/nv*.80
                m = int(b)+4
                ys, xs = np.arange(int(y)-m, int(y)+m) % N, np.arange(int(x)-m, int(x)+m) % N
                dx, dy = (np.arange(-m, m)+int(x)-x)[None]/a, (np.arange(-m, m)+int(y)-y)[:, None]/b
                q = (dx*dx+dy*dy)*(.9+.25*dy)-1.15*dp[k][r, c]          # a scoop, steeper at its upper end where the blade went in
                w = np.ix_(ys, xs)
                on = q < H[w]
                H[w] = np.where(on, q, H[w])
                who[w] = np.where(on, k*nv*nu+r*nu+c, who[w])
    H = np.clip(H, -1.6, .4)
    ridge = H-blur(H, 16)
    ridge = blur(ridge/ridge.std(), 1.5)
    fib = noise(seed+2, 5, 520, .8, stretch=16., shape=(N, N))
    ring = np.sin((xx/N*2*math.pi*21)+3.2*noise(seed+3, 1, 9, 1.6, stretch=5., shape=(N, N)))
    crack = np.clip(noise(seed+4, 5, 160, .9, stretch=9., shape=(N, N))-2.0, 0, 1)*.6
    h = H*.0115+fib*.0007-crack*.012          # deeper than this, a scallop reads as a scale and its grain is lost
    t = g.random(2*nv*nu)[who]
    C = mix(lin(138, 105, 71), lin(104, 76, 50), ease(ring, -.9, .9)*.55)
    C = mix(C, lin(172, 138, 96), ease(t, .55, 1.)*.20)*(1+.17*fib)[..., None]*(1-.20*np.clip(ridge, 0, 2.2)+.10*np.clip(-ridge, 0, 1.5))[..., None]          # each scoop is clean at its middle, and dirt holds along the edge between two
    C = mix(C, lin(52, 36, 26), ease(noise(seed+8, 2, 14, 1.3, stretch=6., shape=(N, N)), .7, 1.7)*.6)          # black rot that ran down the grain
    C = mix(C, lin(46, 32, 22), np.clip(crack*2.2, 0, .9))
    C = mix(C, C*lin(150, 126, 84)*2.2, ease(noise(seed+7, 1, 8, 1.4, shape=(N, N)), .4, 1.8)*.4)
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.22+.10*ease(H, -1, .3), 0, 1).astype("f4"), metres, "wood", .6)
    return C, h, shine, metres


def wicker(N=1024, metres=1.2, seed=141, rows=46, stakes=12):
    """Basket work as strong as a wall: withies as thick as a thumb driven over and under upright stakes, dark between them. The withies run along u."""
    g = np.random.default_rng(seed)
    s = (N, N)
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")/N
    bow = .0035*noise(seed, 1, 6, 1.6, stretch=.4, shape=s)
    v = (yy+bow)*rows
    j = np.floor(v).astype(int) % rows
    q = (v % 1)*2-1          # across one withy, -1 to 1
    wide = g.uniform(.66, .98, rows)[j]*(1+.13*np.sin(xx*2*math.pi*g.integers(1, 4, rows)[j]+g.uniform(0, 6, rows)[j]))
    r = np.sqrt(np.clip(1-(q/wide)**2, 0, 1))
    p = xx*stakes+.05*np.sin(yy*2*math.pi*3)
    over = np.cos(math.pi*(p+j))          # in front of a stake at 1, behind the next at -1
    st = np.sqrt(np.clip(1-(((p+.5) % 1-.5)/.20)**2, 0, 1))
    A = r*.55+over*.42
    B = np.where(st > 0, st*.55-.10, -9)
    on = (A > B) & (r > 0)
    h = np.where(on, A, np.where(B > -1, B, -.75))
    fib = noise(seed+1, 6, 400, .7, stretch=.06, shape=s)
    tone = np.where(on, g.uniform(.58, 1.18, rows)[j]*(.74+.34*r), .46)*(1+.16*fib)          # round, each of its own age; the stake behind stands in its shadow
    hue = g.random(rows)[j]
    C = np.where(on[..., None], mix(lin(112, 86, 56), lin(142, 118, 78), hue), lin(98, 78, 56))*tone[..., None]*(.05+1.05*ease(h, -.62, .72))[..., None]
    C = mix(C, C*lin(118, 142, 92)*3., ease(noise(seed+3, 1, 9, 1.4, shape=s), .5, 1.8)*.35)
    C, H, shine = field.develop(np.clip(C, 0, 1).astype("f4"), (h*.0125+fib*.0004).astype("f4"), np.clip(.14+.16*r*on, 0, 1).astype("f4"), metres, "wood", .55)
    return C, H, shine, metres


def sap(N=1024, metres=1.2, seed=95):
    """Hist sap, thick as honey: deep amber with lighter veils in it, bubbles, and specks of bark that sank."""
    s = (N, N)
    deep, veil = noise(seed, 1, 7, 1.5, shape=s), noise(seed+1, 2, 26, 1.4, stretch=.6, shape=s)
    swirl = np.sin(6*noise(seed+2, 1, 6, 1.8, shape=s)+3*veil)
    k = np.clip(.55+.18*deep+.14*swirl+.10*veil, 0, 1)
    g = np.random.default_rng(seed)
    B, D = np.zeros(s, "f4"), np.zeros(s, "f4")
    for i in range(260):
        x, y, r = g.random()*N, g.random()*N, g.uniform(2, 11)
        m = int(r)+3
        ys, xs = np.arange(int(y)-m, int(y)+m) % N, np.arange(int(x)-m, int(x)+m) % N
        d = np.hypot((np.arange(-m, m)+int(x)-x)[None], (np.arange(-m, m)+int(y)-y)[:, None])/r
        w = np.ix_(ys, xs)
        if i % 4:
            B[w] = np.maximum(B[w], np.exp(-((d-.8)/.20)**2)*.8+np.clip(1-d, 0, 1)*.25)
        else:
            D[w] = np.maximum(D[w], np.clip(1.4-d*1.4, 0, 1))
    C = mix(lin(44, 16, 3), lin(148, 84, 10), k**1.4)
    C = mix(mix(C, lin(206, 144, 40), B*.55), lin(44, 26, 14), D*.8)
    G = mix(lin(40, 12, 0), lin(196, 116, 12), k**1.8)*(.16+.60*k)[..., None]*(1-.85*D)[..., None]*(1+.4*B)[..., None]
    h = (.0018*swirl+.0022*B+.0012*veil).astype("f4")
    return np.clip(C, 0, 1).astype("f4"), h, np.full(s, .85, "f4"), metres, None, np.clip(G, 0, 1).astype("f4")


def flesh(N=1024, metres=2., seed=101):
    """Pale fungus flesh: long threads up the stem (along u), torn in places into hanging flakes, bruised brown where it was touched."""
    s = (N, N)
    thread = noise(seed, 4, 300, .9, stretch=.07, shape=s)
    long = noise(seed+1, 2, 40, 1.2, stretch=.12, shape=s)
    flake = noise(seed+2, 3, 30, 1.3, stretch=.5, shape=s)
    edge = np.exp(-((flake-.55)/.10)**2)
    bruise = ease(noise(seed+3, 1, 12, 1.4, shape=s), .5, 1.9)
    pore = np.clip(noise(seed+4, 60, 420, .4, shape=s)-1.5, 0, 1)
    h = .0042*long+.0009*thread+.0060*ease(flake, .5, .62)-.002*pore
    C = mix(lin(196, 184, 156), lin(150, 134, 104), ease(-long, -.4, 1.6)*.7)*(1+.10*thread)[..., None]
    C = mix(C, lin(214, 204, 178), ease(flake, .55, .8)*.5)
    C = mix(C, lin(112, 86, 58), np.clip(edge*.40+bruise*.24+pore*.35, 0, .7))
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.full(s, .20, "f4"), metres, "plaster", .9)
    return C, h, shine, metres


def gill(N=1024, metres=1., seed=131, n=17):
    """The under side of a fungus and the gills that hang in one: thin pale flesh with veins that run up it (along v), wander, and fork toward the rim, and soft folds between."""
    s = (N, N)
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")/N
    g = np.random.default_rng(seed)
    bend = .30*noise(seed, 1, 4, 1.6, stretch=3.5, shape=s)+.05*noise(seed+3, 4, 24, 1.2, stretch=2., shape=s)
    q = abs(((xx*n+bend) % 1)*2-1)          # the long veins
    p = abs(((xx*n*3+bend*3.2+.35*np.sin(yy*2*math.pi)) % 1)*2-1)          # finer ones that leave them and come back
    vein = np.exp(-(1-q)**2/.012)
    fine = np.exp(-(1-p)**2/.010)*ease(noise(seed+4, 1, 7, 1.4, stretch=2., shape=s), -.3, .8)
    fold = .5+.5*np.cos(q*math.pi)
    fib, mid = noise(seed+1, 8, 260, .8, stretch=8., shape=s), noise(seed+2, 1, 8, 1.4, shape=s)
    C = mix(lin(84, 92, 90), lin(136, 144, 138), .35+.65*fold)*(1+.08*fib+.16*mid)[..., None]
    C = mix(C, lin(206, 212, 200), np.clip(vein*.75+fine*.45, 0, 1))
    h = .0030*fold+.0045*vein+.0022*fine+.0004*fib
    return np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.full(s, .20, "f4"), metres


def cap(N=1024, metres=3., seed=111):
    """The cap's skin, dark and wet, cracked into plates with the pale flesh under them."""
    s = (N, N)
    g = np.random.default_rng(seed)
    n = 170
    X, Y = g.random(n)*N, g.random(n)*N
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")
    xx, yy = xx+9*noise(seed+1, 2, 24, 1.2, shape=s), yy+9*noise(seed+2, 2, 24, 1.2, shape=s)
    a, b = np.full(s, 1e9, "f4"), np.full(s, 1e9, "f4")
    who = np.zeros(s, "i4")
    for i in range(n):
        d = np.hypot((xx-X[i]+N/2) % N-N/2, (yy-Y[i]+N/2) % N-N/2)
        on = d < a
        b = np.where(on, a, np.minimum(b, d))
        who = np.where(on, i, who)
        a = np.minimum(a, d)
    gap = 1-ease(b-a, 3, 15)
    fine, mid = noise(seed+3, 30, 400, .7, shape=s), noise(seed+4, 4, 40, 1.2, shape=s)
    C = mix(lin(104, 46, 32), lin(58, 30, 28), ease(mid, -1, 1.2))
    C = mix(C, lin(136, 66, 40), g.random(n)[who]*.55)*(1+.09*fine)[..., None]
    C = mix(C, lin(120, 78, 54), gap*.45)*(1-.35*np.exp(-((b-a-20)/9)**2))[..., None]
    h = -.0095*gap+.0030*ease(b-a, 15, 60)+.0022*mid+.0004*fine
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.42-.3*gap+.08*mid, 0, 1).astype("f4"), metres, "stone", .7)
    return C, h, shine, metres


def glow(N=512, seed=121):
    """Flesh with its own light, blue-green at its heart: caps in beds, the fringe of a gill, a lit shelf."""
    s = (N, N)
    ray = noise(seed, 5, 160, .9, stretch=.10, shape=s)
    spot, soft = np.clip(noise(seed+1, 10, 90, 1., shape=s)-1.1, 0, 1), noise(seed+2, 1, 8, 1.5, shape=s)
    k = np.clip(.50+.22*soft+.24*ray, .03, 1)
    C = mix(lin(48, 84, 82), lin(168, 206, 178), k)
    G = mix(lin(10, 66, 60), lin(120, 226, 178), k**1.5)*(.16+.60*k+.8*spot)[..., None]
    return np.clip(C, 0, 1).astype("f4"), (.0012*ray+.002*spot).astype("f4"), np.full(s, .35, "f4"), 1., None, np.clip(G, 0, 1).astype("f4")
