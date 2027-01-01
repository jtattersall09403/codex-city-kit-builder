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


def sinew(N=2048, metres=2.4, seed=5, bark=((46, 34, 24), (112, 86, 60), (160, 130, 94)), moss=.22, wet=0., cleft=0., n1=11):
    """Living root, close before the eye: long fibres that flow and swell like muscle, thinner roots grown over them, skin that has split along the grain and lifts in
    slivers. It has no plates: for the plated bark of an old trunk take strand(). bark: its hollows, its body, its rubbed ridges. moss: how much has rooted in its hollows.
    cleft: 1 for an old trunk, whose greater ridges stand a hand deep with dark between them, n1 of them across the sheet; 0 for a root.

    Every line is a height that never turns back across the grain (each warp is less than the line's own width), so no furrow closes into a ring, which is what reads as a hide."""
    s, g = (N, N), np.random.default_rng(seed)
    v = np.mgrid[0:N, 0:N][0].astype("f4")/N
    slow = .050*noise(seed+1, 1, 3, 1.4, stretch=.30, shape=s)+.0075*noise(seed+2, 2, 9, 1.2, stretch=.20, shape=s)
    def lines(k, sway, e, seed_):          # k round strands side by side, no two of one width
        w = np.cumsum(g.uniform(.45, 1.6, k)); w = np.r_[0, w/w[-1]]
        p = (v+slow+sway*noise(seed_, 2, 16, 1.1, stretch=.16, shape=s)) % 1
        i = np.clip(np.searchsorted(w, p, "right")-1, 0, k-1); a = (p-w[i])/(w[i+1]-w[i])
        return np.clip(4*a*(1-a), 0, 1)**e, i
    a1, i1 = lines(n1, .006, .55, seed+11)
    a2, i2 = lines(46, .0028, .60, seed+12)
    a3, i3 = lines(170, .0011, .8, seed+13)
    swell = ease(noise(seed+5, 1, 8, 1.2, stretch=.35, shape=s), -1.3, 1.2)
    R, I, X = strands(N, seed+3, 42, (7, 40), .9)          # roots of their own, laid over it
    on = ease(R, -.55, -.05)*(1-.55*X*X)
    fib = noise(seed+6, 8, 560, .7, stretch=.055, shape=s)
    grain = noise(seed+7, 60, 760, .5, shape=s)
    split = np.clip(1-abs(noise(seed+8, 6, 44, .8, stretch=.06, shape=s))/.050, 0, 1)*ease(noise(seed+9, 1, 10, 1.3, stretch=.4, shape=s), .0, 1.1)
    flake = ease(noise(seed+14, 8, 70, 1., stretch=.22, shape=s), .7, 1.7)
    if cleft:          # clefts of their own, that open, part and close again
        c1 = np.clip(1-abs(noise(seed+21, 1, 8, .8, stretch=.085, shape=s))/(.34*cleft), 0, 1)*ease(noise(seed+22, 1, 9, 1.2, stretch=.35, shape=s), -1.2, .6)
        c2 = np.clip(1-abs(noise(seed+23, 3, 22, .9, stretch=.10, shape=s))/(.30*cleft), 0, 1)*ease(noise(seed+24, 2, 14, 1.2, stretch=.35, shape=s), -.6, 1.)
        c0 = np.maximum(c1, .7*c2)
    else: c0 = 0.
    h0 = .024*a1+.011*a2*(.35+.65*swell)+.0034*a3
    h = h0*(1-.55*on)+on*.020*(1+.35*a2)-split*.006-.030*cleft*c0+.0016*flake+.0009*fib+.0003*grain
    top = np.clip(.42*a1+.36*a2+.16*a3+.06, 0, 1)
    top = top*(1-on)+on*np.clip(.42+.55*(1-X*X)+.10*(a3-.5), 0, 1)
    tone = 1+.11*(g.random(46)[i2]-.5)*2*(1-on)+.10*(g.random(200)[I % 200]-.5)*2*on+.13*fib+.07*grain+.05*(g.random(170)[i3]-.5)
    C = mix(lin(*bark[0]), lin(*bark[1]), ease(top, .10, .78))
    C = mix(C, lin(*bark[2]), .62*ease(top+.18*fib+.25*flake, .74, 1.15))
    C = C*tone[..., None]*(1-.62*split)[..., None]*(1-.80*np.asarray(c0)*np.ones(s, 'f4'))[..., None]*(.62+.38*ease(top, .0, .45))[..., None]
    if moss:
        tuft = noise(seed+15, 60, 640, .7, shape=s)
        q = np.clip(ease(noise(seed+16, 3, 50, 1.2, shape=s)+.9*(1-top)-.55, .75-.5*moss, 1.9-.6*moss)*(.7+.5*tuft), 0, 1)
        C = mix(C, mix(lin(38, 44, 22), lin(92, 100, 50), ease(tuft, -1.2, 1.6)), q*.85); h = h+q*(.0016+.0014*tuft)
    else: q = 0.
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.24+.16*ease(top, .5, 1.)+.25*wet-.1*q, 0, 1).astype("f4"), metres, "wood", .8)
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
    """Trodden marsh earth: clods and hollows, grit and small stones in it, bits of leaf and stalk pressed flat, thin roots half sunk, wet where it lies low."""
    s = (N, N)
    g = np.random.default_rng(seed)
    big, mid, fine = noise(seed, 2, 14, 1.3, shape=s), noise(seed+1, 9, 90, 1.05, shape=s), noise(seed+2, 60, 480, .7, shape=s)
    clod = 1-np.clip(abs(noise(seed+4, 10, 60, 1.0, shape=s))/.9, 0, 1)
    R, _, _ = strands(N, seed+3, 40, (2, 7), 2.6)
    root = np.clip(R+.2, 0, 1)*(R > -5)*ease(big+.4*mid, -.3, .9)
    bits, tone, stone = np.zeros(s, "f4"), np.zeros(s, "f4"), np.zeros(s, "f4")
    for i in range(1500):          # litter: each a short blade at its own slant; and grit
        x, y, l, w, a = g.integers(N), g.integers(N), g.uniform(5, 19), g.uniform(1.2, 3.6), g.uniform(0, math.pi)
        m = int(l)+2
        dy, dx = np.mgrid[-m:m+1, -m:m+1]
        p, q = (dx*math.cos(a)+dy*math.sin(a))/l, (-dx*math.sin(a)+dy*math.cos(a))/w
        d = np.clip(1-p*p-q*q, 0, 1)**.5
        ix = np.ix_((y+np.arange(-m, m+1)) % N, (x+np.arange(-m, m+1)) % N)
        if i % 9:
            on = d > bits[ix]
            bits[ix] = np.where(on, d, bits[ix])
            tone[ix] = np.where(on, g.random(), tone[ix])
        else:
            r = np.hypot(dx, dy*g.uniform(.8, 1.3))/g.uniform(2.5, 9)
            stone[ix] = np.maximum(stone[ix], np.clip(1-r*r, 0, 1)**.5)
    h = big*.006+mid*.0036+clod*.0050+fine*.0009+root*.0065+bits*.0013+stone*.0052
    low = -big-.55*mid-.5*clod
    wet = ease(low, .3, 1.7)
    C = mix(lin(100, 84, 62), lin(66, 54, 39), ease(mid-.8*clod, -1.1, 1.1))*(1+.14*fine)[..., None]
    C = mix(C, mix(lin(86, 66, 40), lin(142, 122, 78), tone), np.clip(bits*1.3, 0, .8))
    C = mix(C, lin(92, 82, 68), np.clip(stone*1.1, 0, .6))
    C = mix(C, lin(104, 84, 60), np.clip(root*1.2, 0, 1)*.6)
    C = C*(1-.52*wet)[..., None]
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.08+.60*wet, 0, 1).astype("f4"), metres, "stone", .45)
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
    """Heartwood hewn from inside a living trunk: long flats of the adze that run with the grain (along v), each a little out of true with the next, the grain figured
    by its rings, checks that opened as it dried, soot and hands. No cut is outlined: outlined, a wall of cuts reads as scales."""
    s = (N, N)
    g = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:N, 0:N].astype("f4")/N
    wob = .030*noise(seed, 1, 6, 1.4, stretch=4., shape=s)+.004*noise(seed+1, 6, 40, 1.2, stretch=6., shape=s)
    nu = 13
    u = (xx+wob)*nu
    col = np.floor(u).astype(int) % nu
    a = u % 1          # across one flat
    nv = g.integers(4, 7, nu)[col]
    v = (yy+g.random(nu)[col]+.005*noise(seed+2, 3, 30, 1.2, shape=s))*nv
    row = np.floor(v).astype(int) % nv
    b = v % 1          # down it, 0 where the blade went in
    k = (col*7+row) % 97
    tilt = g.uniform(-1, 1, 97)[k]
    H = tilt*(a-.5)*.55-.50*b**.8-.35*(1-(2*a-1)**2)+g.uniform(-.2, .2, 97)[k]
    H = blur(H.astype("f4"), 5.)
    chat = np.sin((b*nv*1.0)*g.uniform(18, 30, 97)[k]+1.2*noise(seed+3, 3, 60, 1.2, shape=s))*np.clip(.9-2.2*b, 0, 1)          # the blade's chatter where it bit
    fib = noise(seed+4, 5, 620, .75, stretch=14., shape=s)
    ring = np.sin(2*math.pi*(xx*17+1.15*noise(seed+5, .8, 5, 1.6, stretch=6., shape=s)))
    late = np.clip(ring, 0, 1)**3
    check = np.clip(1-abs(noise(seed+6, 9, 60, .7, stretch=22., shape=s))/.05, 0, 1)*ease(noise(seed+7, 1, 9, 1.3, stretch=3., shape=s), .1, 1.2)
    grain = noise(seed+8, 60, 700, .5, shape=s)
    h = H*.010+chat*.0006+fib*.0008+late*.0007-check*.011+grain*.0003
    C = mix(lin(134, 101, 68), lin(92, 66, 43), np.clip(late*.62+.18*(g.random(97)[k]), 0, 1))*(1+.20*fib+.07*grain)[..., None]
    worn = ease(H-blur(H, 22), .02, .22)
    C = mix(C, lin(168, 134, 94), worn*.14)          # the arrises are rubbed pale
    soot = ease(noise(seed+9, 1, 14, 1.35, stretch=2.4, shape=s)-.4*worn, .3, 1.9)
    C = mix(C, lin(50, 36, 26), soot*.55)
    C = mix(C, lin(34, 24, 17), np.clip(check*1.3, 0, .94))
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.20+.14*worn-.06*soot, 0, 1).astype("f4"), metres, "wood", .75)
    return C, h, shine, metres


def withies(N=2048, metres=1.6, seed=7, pitch=.032, stakes=12, tones=((124, 96, 62), (92, 68, 44), (150, 124, 84), (104, 84, 62), (78, 54, 36)), wild=1., green=.25):
    """A wall of wicker laid rod by rod: each withy has its own thickness, colour and wander, bellies over one stake and sinks behind the next, ends, and is overlapped by the next one,
    its butt standing proud; here and there two thin ones run as a pair, one has slipped and shows the stake, one has lost its bark. The withies run along u and both ways close on themselves.
    pitch: metres from one withy to the next. wild: 0 a fine basket's evenness, 1 a wall woven in a week, 1.6 an old one."""
    stakes += stakes % 2                                       # over one and under the next comes round whole only by pairs
    g = np.random.default_rng(seed); px = N/metres; n = round(metres/pitch); pit = N/n; x = np.arange(N, dtype='f4'); tau = 2*math.pi
    Z_, C_, S_ = np.full((N, N), -1.6*pit, 'f4'), np.zeros((N, N, 3), 'f4'), np.zeros((N, N), 'f4')
    wave = lambda lo, hi, k=5: sum(np.sin(tau*int(f)*x/N+g.uniform(0, tau))/math.sqrt(k/2)/2 for f in g.integers(lo, hi+1, k))
    P = [lin(*c) for c in tones]; grain = noise(seed+1, 8, 900, .6, stretch=.035, shape=(N, N)); fleck = noise(seed+2, 20, 500, .6, stretch=.25, shape=(N, N))
    at = (np.arange(stakes)+g.uniform(-.14, .14, stakes)*wild)*N/stakes; gap = N/stakes
    def lay(rows, cy, r, base, tone, shine, split=None):          # one round rod into the picture, where it stands before what is there
        d = (rows[:, None]-cy[None]+N/2) % N-N/2; q = d/np.maximum(r[None], .5); on = np.abs(q) < 1; z = np.where(on, base[None]+np.sqrt(np.clip(1-q*q, 0, 1))*r[None]*1.15, -1e9); R = rows % N; see = z > Z_[R]
        G = grain[R]; c = tone[None]*(1+.17*G-.20*np.clip(fleck[R]-1.1, 0, 2))[..., None]*(.80+.26*np.sqrt(np.clip(1-q*q, 0, 1)))[..., None]
        if split is not None: k = (np.abs(q-split[0]) < split[1][None]*.16) & on; c[k] *= .34; z[k] -= r.mean()*.35
        Zr, Cr, Sr = Z_[R], C_[R], S_[R]; Zr[see], Cr[see], Sr[see] = z[see], c[see], shine; Z_[R], C_[R], S_[R] = Zr, Cr, Sr
    for k in range(stakes):                                    # the stakes stand upright, half hidden: drawn as columns
        r = pit*g.uniform(.62, .84); cx = at[k]+pit*.22*np.sin(tau*x/N+g.uniform(0, tau))*wild; d = (x[None]-cx[:, None]+N/2) % N-N/2; q = d/r; on = np.abs(q) < 1; z = np.where(on, np.sqrt(np.clip(1-q*q, 0, 1))*r+.02*pit, -1e9); see = z > Z_; c = (.35*P[int(g.integers(len(P)))]+.65*np.mean(P, 0))*.62*g.uniform(.88, 1.12)*(1+.2*grain.T)[..., None]; Z_[see], C_[see], S_[see] = z[see], np.broadcast_to(c, (N, N, 3))[see], .14
    own = np.searchsorted(at, x)/1.; phase = np.interp(x, np.r_[at[-1]-N, at, at[0]+N], np.arange(-1, stakes+1))
    for j in range(n):
        y0 = (j+.5+.11*wild*g.normal())*pit; twin = g.random() < .16*wild; slip = g.random() < .07*wild
        for t in ((-.23, .25), (.23, .25)) if twin else ((0., g.uniform(.38, .53)),):
            way = np.cos(math.pi*(phase+j)); way = np.sign(way)*np.abs(way)**.7; base = way*pit*.80+(.10*pit*wave(2, 9) if wild else 0)
            cy = y0+t[0]*pit+pit*.10*wild*wave(1, 7)-(pit*.55*np.exp(-((x-g.uniform(0, N))/(gap*.8))**2) if slip else 0); r = pit*t[1]*(1+.10*wild*wave(1, 5)); rows = np.arange(int(cy.min()-r.max()-2), int(cy.max()+r.max()+3))
            a, b = P[int(g.integers(len(P)))], P[int(g.integers(len(P)))]; run = np.clip(.5+.45*wave(1, 4), 0, 1)[:, None]; tone = (a*(1-run)+b*run)*g.uniform(.84, 1.18)*(.80+.34*np.clip(way, -1, 1))[:, None]; bare = np.clip((wave(1, 6)-1.0)*2, 0, .6)[:, None]*(g.random() < .22); tone = tone*(1-bare)+lin(186, 160, 112)*bare
            end = g.uniform(0, N); d = (x-end) % N; r = r*np.clip(d/(gap*.25)+.55, 0, 1); base = base+.55*pit*np.exp(-d/(gap*.30)); cy = cy-pit*.30*np.exp(-d/(gap*.35))          # its butt lies over the thin end of the last
            tone = np.where((d < pit*.30)[:, None], lin(168, 138, 92), tone); lay(rows, cy, np.maximum(r, .6), base, tone, .20+.10*float(g.random()), (g.uniform(-.4, .4), np.clip((wave(2, 9)-.8)*3, 0, 1)))
    h = Z_/px; low = blur(Z_, pit*.9); lower = blur(Z_, pit*2.6); deep = np.clip((low-Z_)/(pit*.75), 0, 1); hollow = np.clip((lower-low)/(pit*.5), -.4, 1)
    C = C_*1.22*(1-.90*deep**.8)[..., None]*(1-.30*hollow)[..., None]; damp = ease(noise(seed+4, 1, 8, 1.5, shape=(N, N)), .3, 1.7)[..., None]; C = C*(1-.26*damp); C = mix(C, C*lin(120, 150, 88)*3.2, ease(noise(seed+5, 1, 14, 1.4, shape=(N, N)), .6, 2.)*green)
    c, h, s = field.develop(np.clip(C, 0, 1).astype('f4'), (h*.85).astype('f4'), np.clip(S_, .05, 1).astype('f4'), metres, 'wood', .55); return c, h, s, metres


OSIERS = 32


def osiers(N=2048, metres=1.6, seed=11, tones=((126, 106, 82), (100, 84, 65), (148, 129, 103), (112, 100, 84), (88, 70, 54)), rods=(3, 3), green=.2):
    """Loose bunches of thin withies cut out of the gaps between them: thirty-two bands, each five hundredths of a metre high, for a wall seen from a step away (cover.osiers).

    Every rod is round, runs its own way, thickens to its butt and ends; they lie against each other, cross and part, and what is between them is open, so the stakes and the dark show. Two sided and cut out. Runs along u and closes on itself."""
    g = np.random.default_rng(seed); x = np.arange(N, dtype='f4'); tau = 2*math.pi; b = N//OSIERS; P = [lin(*c) for c in tones]
    Z_, C_, S_ = np.full((N, N), -1e3, 'f4'), np.ones((N, N, 3), 'f4')*lin(60, 46, 32), np.zeros((N, N), 'f4')
    wave = lambda lo, hi, k=5: sum(np.sin(tau*int(f)*x/N+g.uniform(0, tau))/math.sqrt(k/2)/2 for f in g.integers(lo, hi+1, k))
    grain = noise(seed+1, 8, 900, .6, stretch=.03, shape=(N, N)); fleck = noise(seed+2, 20, 500, .6, stretch=.3, shape=(N, N))
    for j in range(OSIERS):
        n = int(g.integers(rods[0], rods[1]+1)); mid = (j+.5)*b; lie = np.sort(g.uniform(-.28, .28, n)*.3+np.linspace(-.28, .28, n)*.8)
        for k in g.permutation(n):
            r0 = b*g.choice([g.uniform(.085, .115), g.uniform(.150, .195)]); end = g.uniform(0, N); d = (x-end) % N; thick = 1.18-.55*d/N                          # its butt at one end, its tip under the next one's butt
            r = r0*thick*(1+.07*wave(3, 14)+.16*np.clip(wave(9, 22)-1.3, 0, 1)); cy = mid+b*(lie[k]+.07*wave(1, 3)+.035*wave(4, 11)); cy = np.clip(cy, j*b+r+3, (j+1)*b-r-4)
            lift = g.uniform(0, .9)*r0+.7*r0*wave(1, 5)+r0*1.1*np.exp(-d/(N*.03)); rows = np.arange(j*b, (j+1)*b)
            q = (rows[:, None]-cy[None])/np.maximum(r[None], .6); on = (np.abs(q) < 1) & (d[None] > 3); up = np.sqrt(np.clip(1-q*q, 0, 1)); z = np.where(on, lift[None]+up*r[None]*1.2, -1e9); see = z > Z_[rows]
            a, c = P[int(g.integers(len(P)))], P[int(g.integers(len(P)))]; run = np.clip(.5+.45*wave(1, 4), 0, 1)[:, None]; tone = (a*(1-run)+c*run)*g.uniform(.72, 1.22); bare = np.clip((wave(2, 7)-1.1)*2, 0, .6)[:, None]; tone = tone*(1-bare)+lin(178, 146, 100)*bare
            tone = np.where((d < r0*.9)[:, None], lin(150, 128, 98), tone); knot = np.clip((wave(9, 30)-1.25)*3, 0, .5)
            c_ = tone[None]*(1+.20*grain[rows]-.22*np.clip(fleck[rows]-1, 0, 2))[..., None]*(.30+.80*up)[..., None]*(1-knot[None, :, None])*(.78+.28*np.clip((lift/r0), 0, 1.3))[None, :, None]
            for A, B in ((Z_, z), (C_, c_), (S_, np.full(z.shape, .18+.1*float(g.random()), 'f4'))): R = A[rows]; R[see] = B[see]; A[rows] = R
    A = (Z_ > -1e2); low = np.where(A, Z_, 0); h = low*metres/N; deep = np.clip((blur(low, 5)-low)/(b*.10), 0, 1)*A; C = C_*(1-.6*deep)[..., None]
    C = mix(C, C*lin(120, 150, 88)*3., ease(noise(seed+5, 1, 12, 1.4, shape=(N, N)), .7, 2.)*green); c, h, s = field.develop(np.clip(C, 0, 1).astype('f4'), h.astype('f4'), np.clip(S_, .05, 1).astype('f4'), metres, 'wood', .8); return c, h, s, metres, A.astype('f4')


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


def sap(N=1024, metres=1.2, seed=95, deep_=(30, 11, 3), clear=(112, 54, 9)):
    """Hist sap, thick as honey: deep amber with lighter veils in it, bubbles, and specks of bark that sank."""
    s = (N, N)
    deep, veil = noise(seed, 1, 7, 1.5, shape=s), noise(seed+1, 2, 26, 1.4, stretch=.6, shape=s)
    swirl = np.sin(6*noise(seed+2, 1, 6, 1.8, shape=s)+3*veil)
    k = np.clip(.52+.20*blur(deep, N/40)+.03*swirl+.05*veil, 0, 1)          # clear all through: veils in strong contrast read as a beast's spotted hide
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
    C = mix(lin(*deep_), lin(*clear), k**1.6)
    C = mix(mix(C, lin(190, 116, 26), B*.35), lin(30, 17, 9), D*.8)
    G = mix(lin(70, 32, 2), lin(206, 136, 26), k**1.6)*(.012+.066*k)[..., None]*(1-.85*D)[..., None]*(1+.4*B)[..., None]
    h = (.0010*swirl+.0012*B+.0010*veil).astype("f4")
    return np.clip(C, 0, 1).astype("f4"), h, np.full(s, .93, "f4"), metres, None, np.clip(G, 0, 1).astype("f4")


def cushion(N=1024, metres=.7, seed=141, dark=(20, 27, 9), green=(66, 82, 20), tip=(146, 150, 52), dry=(112, 88, 44), count=7000):
    """Cushion moss from an arm's length: thousands of little stars of leaves, each a shoot seen from above, the young ones pale and high, the old ones dark between them, a few gone brown.
    For real cushions of moss laid on root, trunk, stone or thatch; for moss as a stain use the bark's own."""
    g = np.random.default_rng(seed)
    s = (N, N)
    H, I = np.zeros(s, "f4"), np.zeros(s, "f4")
    T = np.zeros((count, 3), "f4")
    soft = noise(seed+1, 2, 14, 1.4, shape=s)
    for i in range(count):
        r, x, y = g.uniform(7, 19)*N/1024, g.random()*N, g.random()*N
        m = int(r)+2
        yy, xx = np.arange(int(y)-m, int(y)+m), np.arange(int(x)-m, int(x)+m)
        dy, dx = (yy-y)[:, None]/r, (xx-x)[None]/r
        d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        k = int(g.integers(6, 10))
        leaf = np.abs(np.cos(k*a/2+g.uniform(0, 6)+d*g.uniform(-.8, .8)))**.8          # its leaves, which turn a little as they go out
        top = g.uniform(.35, 1.)*(i/count*.5+.5)
        h = np.where(d < .25+.75*leaf, top*(1.05-.75*d**1.4)*(.72+.28*leaf), 0)
        w = np.ix_(yy % N, xx % N)
        on = h > H[w]
        H[w] = np.where(on, h, H[w])
        I[w] = np.where(on, i, I[w])
        u = g.random()
        T[i] = lin(*dry) if u < .045 else mix(lin(*green), lin(*tip), np.float32(np.clip(g.normal(.34, .22), 0, 1)))
    C = T[I.astype(int)]
    k = ease(H, .16, .78)[..., None]
    C = lin(*dark)*(1-k)+C*k*(.82+.14*soft)[..., None]
    return np.clip(C, 0, 1).astype("f4"), (H*.016+.004*soft).astype("f4"), np.full(s, .18, "f4"), metres


def flesh(N=1024, metres=2., seed=101):
    """Pale fungus flesh: threads as thick as a finger that run up the stem (along u), part and join, split where it grew too fast, frayed at the splits, bruised brown where it was touched."""
    s = (N, N)
    net = np.full(s, 9., "f4")
    for k, (lo, hi, st, w) in enumerate(((1.2, 5, .17, .50), (2, 16, .12, .34), (5, 44, .12, .42))):
        net = np.minimum(net, abs(noise(seed+k, lo, hi, 1., stretch=st, shape=s)+.08*noise(seed+20+k, 8, 60, 1.1, stretch=.3, shape=s))/w)
    cord = ease(net, .03, 1.)
    fib = noise(seed+4, 6, 360, .75, stretch=.09, shape=s)
    grain = noise(seed+5, 30, 420, .55, shape=s)
    fray = np.clip(noise(seed+6, 8, 120, .9, stretch=.4, shape=s)-1., 0, 1)*(1-.4*cord)
    bruise = ease(noise(seed+7, 1.5, 22, 1.3, shape=s)-.5*cord, .1, 1.7)
    h = .0125*cord+.0011*fib+.0006*grain+.0030*fray
    C = mix(lin(134, 117, 90), mix(lin(168, 154, 124), lin(208, 197, 170), ease(fib+.5*grain, -1.3, 1.5)), np.clip(.10+.90*cord, 0, 1))
    C = mix(C, lin(222, 213, 190), fray*.5)*(1+.08*grain)[..., None]
    C = mix(C, C*lin(170, 142, 104)*2.1, bruise*.40)
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.18+.05*cord, 0, 1).astype("f4"), metres, "plaster", .9)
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


def membrane(N=1024, metres=1., seed=151, skin=((46, 54, 55), (92, 104, 102)), vein=(188, 200, 192), stems=9, fine=1.):
    """A fungus's gill or the fin of some soft thing, hung up and lit from beside: thin dark flesh and the pale veins that come down it (along v, from its root at 0 to its hem at 1), fork, wander and
    join by finer ones. It repeats across u alone: a leaf wears it whole from root to hem."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(seed)
    K = 2
    im = Image.new("F", (N*K, N*K), 0.)
    d = ImageDraw.Draw(im)
    def line(P, w, c):
        for k in (-1, 0, 1):
            d.line([(float(x+k)*N*K, float(y)*N*K) for x, y in P], fill=float(c), width=max(1, round(w*K*fine)), joint="curve")
    def grow(x, y, a, w, c, left):
        P, y0 = [(x, y)], y
        l = g.uniform(.16, .34)
        while y < 1.05 and (left == 0 or y-y0 < l):
            a = a*.90+g.normal(0, .055)
            x, y = x+math.sin(a)*.018, y+math.cos(a)*.018
            P.append((x, y))
        line(P, w, c)
        if y < 1. and left:
            s_ = g.uniform(.16, .30)
            grow(x, y, a+s_, w*.80, c*.90, left-1), grow(x, y, a-s_*g.uniform(.5, 1.1), w*.80, c*.90, left-1)
    for i in range(stems):
        grow((i+g.uniform(.2, .8))/stems, -.02, g.normal(0, .10), 4.4, 1., 2)
    for i in range(stems*10):          # the finest, that run from one to the next
        x, y, a = g.random(), g.random(), g.choice([-1, 1])*g.uniform(.7, 1.3)
        P = [(x, y)]
        for _ in range(int(g.integers(4, 11))):
            a += g.normal(0, .25)
            x, y = x+math.sin(a)*.012, y+abs(math.cos(a))*.012
            P.append((x, y))
        line(P, 1.6, .5)
    V = np.asarray(im.resize((N, N), Image.BOX), "f4")
    V = np.clip(.8*blur(V, .8)+.5*blur(V, 3.), 0, 1)
    s = (N, N)
    fib, mid = noise(seed+1, 8, 240, .8, stretch=6., shape=s), noise(seed+2, 1, 7, 1.4, shape=s)
    v = np.mgrid[0:N, 0:N][0].astype("f4")/N
    C = mix(lin(*skin[0]), lin(*skin[1]), np.clip(.35+.5*v+.16*mid, 0, 1))*(1+.10*fib)[..., None]
    C = mix(C, lin(*vein), np.clip(V*.85, 0, 1))
    return np.clip(C, 0, 1).astype("f4"), (.0055*V+.0005*fib+.0012*mid).astype("f4"), np.full(s, .34, "f4"), metres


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
    C = mix(lin(92, 46, 33), lin(46, 27, 24), ease(mid, -1, 1.2))
    C = mix(C, lin(122, 68, 44), g.random(n)[who]*.55)*(1+.09*fine)[..., None]
    C = mix(C, lin(120, 78, 54), gap*.45)*(1-.35*np.exp(-((b-a-20)/9)**2))[..., None]
    h = -.0095*gap+.0030*ease(b-a, 15, 60)+.0022*mid+.0004*fine
    C, h, shine = field.develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), np.clip(.42-.3*gap+.08*mid, 0, 1).astype("f4"), metres, "stone", .7)
    return C, h, shine, metres


def glow(N=512, seed=121, light=1.):
    """Flesh with its own light, blue-green at its heart: caps in beds, the fringe of a gill, a lit shelf."""
    s = (N, N)
    ray = noise(seed, 5, 160, .9, stretch=.10, shape=s)
    spot, soft = np.clip(noise(seed+1, 10, 90, 1., shape=s)-1.1, 0, 1), noise(seed+2, 1, 8, 1.5, shape=s)
    k = np.clip(.50+.22*soft+.24*ray, .03, 1)
    C = mix(lin(26, 64, 66), lin(112, 172, 156), k)
    G = mix(lin(10, 66, 60), lin(120, 226, 178), k**1.5)*(light*(.03+.20*k+.5*spot))[..., None]
    return np.clip(C, 0, 1).astype("f4"), (.0012*ray+.002*spot).astype("f4"), np.full(s, .35, "f4"), 1., None, np.clip(G, 0, 1).astype("f4")
