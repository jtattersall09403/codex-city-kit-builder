"""python kits/wild-deep/paint.py [name...]     Every sheet of the kit into work/wild-deep/maps, one process each; one whose painter did not change is left alone.

A painter gives (colour linear, height in metres, shine, metres across, alpha or None, glow or None). Rock faces are lite's own `cliff.face`; what the library lacks is painted here."""
import hashlib
import inspect
import os
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from stock import MADE, OWN, ROOT, TWO_K, ease
from sheets import cliff, fibre, field, leaf, metal, moss, wood
from sheets.cliff import Face, scan
from sheets.field import N, blur, develop, noise

HERE = Path(__file__).resolve().parent
OUT = ROOT/"work"/"wild-deep"/"maps"
Y, X = np.mgrid[0:N, 0:N].astype("f4")/N


def _srgb(*c):
    c = np.array(c, "f4")/255
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4).astype("f4")


def mix(a, b, t):
    t = np.asarray(t, "f4")
    return a+(b-a)*(t[..., None] if t.ndim == 2 else t)


def jungle():
    return cliff.face(Face(scans=(("rock_wall_02", 1.), ("mossy_rock", .5)), ramp=((.020, .017, .010), (.118, .098, .060), (.235, .205, .140)), contrast=.9, beds=5, bed=.35, runs=.4, run=(.030, .032, .018), lichen=(((.060, .080, .022), .34, 5), ((.150, .165, .070), .12, 14)), shine=.40, metres=4.5, seed=141, depth=.8))


def lime():
    return cliff.face(Face(scans=(("marble_cliff_05", 1.), ("cliff_side", .45)), ramp=((.170, .128, .080), (.56, .485, .365), (.80, .745, .62)), contrast=.8, beds=6, bed=.5, runs=.5, run=(.13, .10, .06), lichen=(((.12, .13, .05), .16, 6), ((.34, .22, .10), .14, 9)), shine=.25, metres=4.5, seed=151, depth=.8))


def sea():
    return cliff.face(Face(scans=(("dark_rock_02", 1.), ("rock_face_03", .5)), ramp=((.018, .020, .018), (.095, .100, .092), (.24, .245, .22)), contrast=.95, beds=4, bed=.4, runs=.45, run=(.16, .155, .13), lichen=(((.20, .17, .06), .14, 9), ((.045, .060, .022), .16, 6)), shine=.5, metres=4.5, seed=161, depth=.75))


def burn():
    """Peat baked hard: black, in thin beds, some striped brown, some red where the clay in it fired."""
    return cliff.face(Face(scans=(("rock_face_04", 1.), ("excavated_soil_wall", .55)), ramp=((.006, .005, .005), (.040, .030, .025), (.115, .085, .066)), contrast=.95, beds=15, bed=.8, bands=(((.120, .058, .026), .22), ((.165, .048, .024), .10)), runs=.1, run=(.02, .015, .012), shine=.28, metres=4., seed=171, depth=.9))


def silt():
    return cliff.face(Face(scans=(("excavated_soil_wall", 1.), ("brown_mud", .5)), ramp=((.040, .026, .016), (.170, .115, .072), (.29, .215, .145)), contrast=.7, beds=7, bed=.28, bands=(((.23, .165, .105), .22), ((.125, .092, .064), .18)), runs=.25, run=(.07, .045, .028), shine=.42, metres=4., seed=181, depth=.8))


def flow():
    """Stone laid down drop by drop: smooth folds side by side that run into one another, wet, cream to rust."""
    f = np.zeros((N, N), "f4")
    for i, (k, a) in enumerate(((7, 1.), (17, .5), (41, .22))):
        ph = X*k*2*np.pi+1.1*noise(191+i, 1, 6, 1.6, .5)
        f += a*np.abs(np.sin(ph/2+i))**.7
    tier = (Y*4+.16*noise(195, 2, 9, 1.4)) % 1
    h = .020*f+.007*np.sin(tier*2*np.pi)+.0012*noise(196, 40, 300, .9)
    q = ease(f+.35*noise(197, 2, 12), .3, 1.6)[..., None]
    c = mix(_srgb(168, 146, 114), _srgb(226, 214, 188), q)
    c = mix(c, _srgb(190, 146, 96), .26*ease(noise(198, 2, 14, 1.3, .4), .5, 1.7)[..., None])
    c = c*(1-.25*np.exp(-(np.minimum(tier, 1-tier)/.07)**2)*ease(noise(199, 2, 10), -.2, 1.))[..., None]
    return (*develop(c.astype("f4"), h.astype("f4"), np.full((N, N), .75, "f4"), 4., "stone", .32), 4.)


def _ground(name, other, ramp, metres, share=.4, contrast=.8, deep=.03, shine=.2, seed=1, depth=.7):
    return cliff.face(Face(scans=((name, 1.), (other, share)), ramp=ramp, contrast=contrast, deep=deep, beds=0, runs=0., shine=shine, metres=metres, seed=seed, depth=depth, fine=.25))


def shingle():
    return _ground("ganges_river_pebbles", "brown_mud_03", ((.030, .026, .020), (.150, .132, .105), (.33, .305, .26)), 3., .42, .85, .05, .5, 201)


def loam():
    c, h, s, m = _ground("forest_ground_04", "mossy_rock", ((.018, .013, .007), (.090, .068, .038), (.20, .165, .10)), 3., .45, .9, .04, .18, 211)
    k = ease(noise(212, 2, 24, 1.3)+.2*noise(213, 30, 120), .1, 1.0)[..., None]
    L = scan("grass_ground")[0]
    return mix(c, _srgb(82, 92, 38)*np.clip(L, .35, 1.7)[..., None], .75*k).astype("f4"), h, s, m


def _cells(seed, n, warp=.02):
    """Plates: distance to the nearest crack in shares of a plate, and each plate's own number."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed)
    P = g.random((n, 2))
    Q = np.concatenate([P+(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    p = np.stack([X+warp*noise(seed+1, 2, 20), Y+warp*noise(seed+2, 2, 20)], -1).reshape(-1, 2)
    d, i = cKDTree(Q).query(p, k=2, workers=-1)
    e = ((Q[i[:, 1]]-Q[i[:, 0]])*(p-(Q[i[:, 0]]+Q[i[:, 1]])/2)).sum(1)/np.maximum(np.linalg.norm(Q[i[:, 1]]-Q[i[:, 0]], axis=1), 1e-6)
    return (-e*np.sqrt(n)).reshape(N, N).astype("f4"), g.random(n)[(i[:, 0] % n)].reshape(N, N).astype("f4")


def ash():
    """Ground the fire has been under: plates of baked clay curling at their edges, ash in the cracks."""
    d, own = _cells(221, 90)
    s, _ = _cells(222, 900)
    L, H = scan("brown_mud_03")
    h = .022*ease(d, 0, .16)+.012*np.exp(-((d-.13)/.07)**2)*(own-.2)+.004*ease(s, 0, .2)+.004*H
    c = mix(_srgb(30, 26, 24), mix(_srgb(64, 52, 45), _srgb(98, 68, 53), own[..., None]), ease(d, .0, .12)[..., None])*np.clip(L, .4, 1.6)[..., None]
    c = mix(c, _srgb(134, 126, 116), .5*ease(noise(223, 3, 30, 1.2), .5, 1.6)[..., None])
    return (*develop(c.astype("f4"), h.astype("f4"), np.full((N, N), .16, "f4"), 3., "stone", .7), 3.)


def vein():
    """Black crust over fire: wide cracks branch and die out, white hot in the widest, dull red at their ends."""
    d, own = _cells(231, 34, .05)
    s, _ = _cells(232, 210, .03)
    L, H = scan("rock_face_04")
    open_ = ease(.55*noise(233, 1, 6, 1.6)+.45, .05, 1.1)
    a = np.exp(-(d/(.022+.075*open_))**1.5)*ease(open_, .06, .4)
    b = np.exp(-(s/.05)**1.4)*ease(open_, .45, .95)*.7
    f = np.clip(np.maximum(a, b), 0, 1)
    h = .05*ease(d, 0, .22)+.014*ease(s, 0, .2)+.010*H-.03*f
    c = mix(_srgb(24, 20, 18), _srgb(84, 66, 56), ease(d, .05, .4)[..., None])*np.clip(L, .35, 1.7)[..., None]
    near = np.exp(-(d/.16)**1.3)*open_
    c = mix(c, _srgb(112, 40, 22), .55*near[..., None])
    c, h, sh = develop(c.astype("f4"), h.astype("f4"), np.full((N, N), .3, "f4"), 3., "stone", .8)
    q = f[..., None]
    g = (_srgb(255, 60, 10)*ease(q, .05, .55)+_srgb(255, 190, 70)*.9*ease(q, .55, 1.))+_srgb(150, 22, 4)*.10*near[..., None]
    return c, h, sh, 3., None, np.clip(g, 0, 1).astype("f4")


def _ridges(seed, n=9, warp=.45):
    """Bark as it prints: deep furrows that run up the sheet, part and meet again."""
    w = warp*noise(seed, 1, 7, 1.6, 3.)+.10*noise(seed+1, 6, 40, 1.2, 3.)
    r = np.abs(np.sin((X*n+w)*np.pi))**.55
    k = np.abs(np.sin((X*n*2.4+1.7*w)*np.pi+1.))**.8
    cross = ease(noise(seed+2, 8, 60, 1.1, .4), .9, 1.9)*(r > .5)
    return r*.8+k*.25-.35*cross


def glass():
    """Black glass that filled the place of a trunk: ridges of bark run up it, shell-shaped chips, a breath of wine red deep in it. It gives no light: a place with the sun behind it is WilThin."""
    q = _ridges(243)
    chips, own = _cells(241, 60, .04)
    r = np.sqrt(np.clip(1-chips, 0, 1))
    chip = (own > .955)*ease(chips, .02, .25)
    h = .040*q*(1-.8*chip)+.004*np.sin(r*46)*chip
    c = mix(_srgb(7, 6, 8), _srgb(36, 33, 36), ease(q, .2, 1.1))
    c = mix(c, _srgb(70, 16, 14), .10*ease(noise(242, 2, 12, 1.4), .7, 2.)[..., None])
    c = mix(c, _srgb(62, 62, 68), .30*(chip*(.5+.5*np.sin(r*46)))[..., None])
    return np.clip(c, 0, 1).astype("f4"), h.astype("f4"), np.clip(.40+.45*chip+.16*ease(q, .7, 1.), 0, .95).astype("f4"), 2.


def thin():
    """A thin place in black glass, the low sun behind it: gold at its heart, wine red, then black, with the glass's own flaws across it."""
    a = np.arctan2(Y-.5, X-.5)
    d = np.hypot(X-.5, Y-.5)*2/(1+.10*np.sin(3*a+1)+.06*np.sin(5*a))+.05*noise(391, 2, 14, 1.5, 2.)
    q = _ridges(393, 6, .3)
    web = np.exp(-(_cells(392, 26, .05)[0]/.035)**1.3)
    k = ease(1-d, .06, .95)*(1-.22*(1-q.clip(0, 1)))
    g = _srgb(120, 34, 48)*ease(k, .0, .45)[..., None]*.10+_srgb(190, 84, 84)*ease(k, .35, .95)[..., None]*.08+_srgb(255, 190, 160)*ease(k, .75, 1.)[..., None]*.05
    own = _cells(392, 26, .05)[1]
    g = g*(.55+.75*own)[..., None]*(1-.75*web)[..., None]+_srgb(255, 60, 30)*(.05*web*ease(k, .1, .6))[..., None]
    c = mix(_srgb(10, 9, 12), _srgb(58, 22, 28), ease(k, 0, .7)[..., None])*(.45+.55*own[..., None])
    return c.astype("f4"), (.012*q).astype("f4"), np.full((N, N), .8, "f4"), 1., None, np.clip(g, 0, 1).astype("f4")


def crack():
    """One crack with fire in it, along U: burnt lips, red walls, a white-gold depth; it swells and pinches, and is cut out along its lips."""
    n1, n2, n3 = noise(395, 3, 60, 1.2), noise(396, 20, 220, .9), noise(397, 1, 9, 1.4)
    mid = .5+.035*noise(398, 1, 5, 1.2)[N//2][None]+.012*noise(399, 6, 24, 1.2)[N//2][None]
    d = np.abs(Y-mid)+.016*n1+.007*n2
    w = .075+.030*noise(400, 2, 12, 1.2)[N//3][None]
    k = 1-d/np.maximum(w, .03)
    fire = ease(k, .0, .85)
    lip = ease(1-d/(w+.17+.05*n1), .0, .35)
    g = _srgb(140, 30, 0)*ease(k, -.60, .1)[..., None]*.06+_srgb(235, 110, 8)*ease(k, .10, .60)[..., None]*.16+_srgb(255, 190, 40)*ease(k, .62, 1.)[..., None]*.18
    c = mix(_srgb(20, 15, 13), _srgb(86, 34, 18), ease(k, -.7, .1)[..., None])*(1+.25*n2)[..., None].clip(.4, 1.6)
    return np.clip(c, 0, 1).astype("f4"), (-.03*fire+.006*n1).astype("f4"), np.full((N, N), .2, "f4"), 2., np.clip(lip*1.6, 0, 1).astype("f4"), np.clip(g, 0, 1).astype("f4")


def ear():
    """An ear-shell cut out in its own shape. Left half, outside: rough, brown and rose, weed in its grooves. Right half, inside: blue-green mother of pearl. A row of holes along one side."""
    u, v = (X*2) % 1, Y
    a, b = (u-.5)/.42, (v-.5)/.47
    sx = a*(1+.18*b)
    r = np.hypot(sx, b)
    al = r < 1.
    px, py = -.45, -.62                                            # where it winds from
    q = np.hypot(a-px, (b-py)*.8)
    t = np.arctan2(b-py, a-px)
    for i in range(7):
        s = i/6
        hx, hy = -.62+.02*i+.22*s*s, -.30+1.02*s
        al &= np.hypot(a-hx, (b-hy)*1.1) > .045+.022*s
    rib = .5+.5*np.sin(q*34+.8*noise(401, 2, 14))
    fan = .5+.5*np.sin(t*26+q*3)
    out = mix(_srgb(92, 62, 48), _srgb(190, 158, 132), (.55*rib+.35*fan+.12*noise(402, 6, 90)).clip(0, 1))
    out = mix(out, _srgb(104, 118, 82), .5*ease(noise(403, 2, 16, 1.2), .5, 1.5)[..., None])
    p = 1.6*noise(404, 2, 16, 1.4)+q*13
    pearl = np.stack([.42+.26*np.sin(p+4.), .60+.18*np.sin(p+1.2), .62+.20*np.sin(p)], -1)*(.70+.30*(1-r[..., None]).clip(0, 1))
    pearl = mix(np.repeat(pearl.mean(-1, keepdims=True), 3, -1), pearl, .5)
    pearl = np.clip(pearl, 0, 1)**2.0
    lip = ease(r, .86, .98)[..., None]
    pearl = mix(pearl, _srgb(214, 190, 170), .6*lip)
    c = np.where((X < .5)[..., None], out, pearl)
    return c.astype("f4"), np.where(X < .5, .003*rib+.002*fan, .0005*np.sin(p)).astype("f4"), np.where(X < .5, .2, .9).astype("f4"), 1., al.astype("f4")


def paintwood():
    """The wreck boards again with what is left of a ship's paint: green, red, ochre and blue-grey, flaked to the wood."""
    c, h, s, m = wood.timber(wood.Wood(base=(120, 108, 92), grey=.7, wear=.5, checks=.9, knots=4., tool="sawn", depth=1., seed=283), n=N)[:4]
    n = c.shape[0]
    P = [_srgb(*v) for v in ((58, 92, 74), (124, 48, 36), (150, 112, 52), (72, 92, 104))]
    f = noise(411, 3, 90, 1.05, .35)[:n, :n]+.5*noise(412, 40, 260, .7)[:n, :n]
    for i, (k, (a, b)) in enumerate((k, v) for k, v in wood.rows().items() if k.startswith("board")):
        r = np.s_[int(a*n):int(b*n)]
        q = ease(f[r]+(.15, -.1, .05, -.25)[i], -.12, .10)[..., None]
        c[r] = mix(c[r], P[i]*(.75+.5*(c[r].mean(-1, keepdims=True)/max(float(c[r].mean()), 1e-3))*.55), .88*q)
        h[r] = h[r]+.0012*q[..., 0]
    return np.clip(c, 0, 1).astype("f4"), h.astype("f4"), s, m


def straw():
    """Trodden litter: straw, reed ends and thin sticks lying every way, darker the deeper they lie."""
    from PIL import Image, ImageDraw
    g = np.random.default_rng(421)
    n = 1024
    im, hi = Image.new("RGB", (n, n), (46, 34, 20)), Image.new("L", (n, n), 0)
    a, b = ImageDraw.Draw(im), ImageDraw.Draw(hi)
    T = [(196, 160, 102), (158, 122, 76), (216, 184, 126), (126, 96, 62), (176, 146, 102), (108, 76, 50)]
    for i in range(7000):
        k = i/7000
        x, y, t, L = g.random()*n, g.random()*n, g.normal(.3, .9), g.uniform(24, 130)
        d = np.array([np.cos(t), np.sin(t)])*L/2
        c = tuple(int(v*(.35+.72*k)*g.uniform(.8, 1.15)) for v in T[g.integers(6)])
        w = int(g.choice([1, 2, 2, 3, 5], p=[.2, .3, .3, .17, .03]))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -140 < x+ox < n+140 and -140 < y+oy < n+140:
                    p = [(x+ox-d[0], y+oy-d[1]), (x+ox+d[0], y+oy+d[1])]
                    a.line(p, fill=tuple(min(255, v) for v in c), width=w)
                    b.line(p, fill=int(40+200*k), width=w)
    c, h = (np.asarray(v.resize((N, N), Image.BICUBIC), "f4")/255 for v in (im, hi))
    c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
    return c.astype("f4"), (.016*h).astype("f4"), np.full((N, N), .15, "f4"), 1.6


def net():
    """Upper half: a net of tarred cord, knotted in diamonds, torn in places. Lower half: blades of kelp hung to dry."""
    k = 11
    u, v = X*k, Y*k
    s = .10*noise(441, 2, 12, 1.4)
    a, b = np.abs(((u+v+s) % 1)-.5), np.abs(((u-v+s) % 1)-.5)
    cord = np.minimum(.5-a, .5-b)
    knot = np.hypot(.5-a, .5-b)
    al = (cord < .050) | (knot < .105)
    al &= noise(442, 1, 6, 1.5) < 2.1
    tw = .5+.5*np.sin((u*3+v*9)*np.pi*2)
    c = mix(_srgb(52, 44, 34), _srgb(142, 122, 90), tw*.6+.2*(knot < .105))
    h = .004*tw+.006*(knot < .105)
    K, A = np.zeros((N, N, 3), "f4"), np.zeros((N, N), bool)
    g = np.random.default_rng(443)
    y = (Y-.5)*2
    for i in range(26):
        x, w, L, ph = (i+.5)/26+g.uniform(-.012, .012), g.uniform(.010, .021), g.uniform(.62, .98), g.random()*6
        cx = x+.014*np.sin(y*9+ph)*y
        half = w*np.clip(np.sin(np.pi*np.clip(y/L*.93+.05, 0, 1)), 0, 1)**.4*(1+.18*np.sin(y*46+ph))
        d = np.abs(X-cx)
        m = (d < half) & (y > .0) & (y < L)
        t = mix(_srgb(30, 26, 14), _srgb(86, 76, 40), (.35+.4*g.random()+.4*(1-d/np.maximum(half, 1e-3))).clip(0, 1))
        K[m], A[m] = t[m], True
    low = Y > .5
    return np.where(low[..., None], K, c).astype("f4"), np.where(low, .003*noise(444, 8, 80), h).astype("f4"), np.full((N, N), .3, "f4"), 1., np.where(low, A, al).astype("f4")


def chart():
    """Mother of pearl scratched and inked by a pilot: a coast, the depths off it line by line, soundings, safe ways as dotted lines and wrecks as crosses. No writing: they read it with a finger."""
    q = noise(451, 1, 7, 1.7)
    n = noise(452, 3, 30, 1.2)
    f = noise(453, 1, 9, 1.75)+.12*noise(454, 8, 60, 1.2)+1.6*(X-.42)
    pearl = _srgb(216, 208, 196)*(.90+.08*n)[..., None]+np.stack([.10*np.sin(q*2.4), .06*np.sin(q*2.4+2.1), .10*np.sin(q*2.4+4.2)], -1)*.5
    gy, gx = np.gradient(f)
    w = np.hypot(gx, gy)+1e-6
    line = lambda lvl, px: np.exp(-((f-lvl)/w/px)**2)
    ink = np.maximum(line(0., 4.2), .0)
    for i, l in enumerate((.32, .62, .95, 1.3)):
        ink = np.maximum(ink, line(l, 1.8)*(.75-.10*i)*(np.sin((X*3+Y*2)*90+i) > -.5+.3*i))
    hatch = (f < 0)*(f > -.22)*(np.sin((X+Y)*np.pi*2*70) > .35)*.55
    ink = np.maximum(ink, hatch)
    g = np.random.default_rng(455)
    for i in range(150):                                            # soundings: a dot, two dots, a bar
        x, y = g.random(2)
        j, k = int(y*N), int(x*N)
        if .12 < f[j, k] < 2.2:
            for s in range(g.integers(1, 4)):
                b, a = np.s_[max(0, j-4):j+5], np.s_[max(0, k+s*15-4):k+s*15+5]
                ink[b, a] = np.maximum(ink[b, a], .8)
    for i in range(9):                                              # wrecks
        x, y = g.uniform(.35, .95), g.uniform(.05, .95)
        d1, d2 = np.abs((X-x)-(Y-y)), np.abs((X-x)+(Y-y))
        ink = np.maximum(ink, ((np.minimum(d1, d2) < .0022) & (np.hypot(X-x, Y-y) < .02))*.95)
    for x0, y0, x1, y1 in ((.95, .10, .52, .46), (.9, .86, .50, .52)):     # ways in
        t = np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2), 0, 1)
        d = np.hypot(X-x0-t*(x1-x0), Y-y0-t*(y1-y0)-.02*np.sin(t*9))
        ink = np.maximum(ink, (d < .0028)*(np.sin(t*150) > 0)*.95)
    red = ((np.sin(X*7)+np.cos(Y*5)) > .8)[..., None]
    c = mix(np.clip(pearl, 0, 1), np.where(red, _srgb(120, 40, 24), _srgb(28, 26, 34)), np.clip(ink, 0, 1)*.92)
    return c.astype("f4"), (.0012*n-.002*ink).astype("f4"), np.clip(.8-.5*ink, 0, 1).astype("f4"), 1.


def crust():
    """Lime laid over things by dripping water: smooth, ivory, faintly rippled, with grains and small basins; ochre only where it pooled."""
    n1, n2, n3 = noise(461, 2, 14, 1.5), noise(462, 20, 160, 1.), noise(463, 80, 420, .7)
    rip = np.sin((Y*34+.9*n1)*np.pi*2)*ease(n1, -1.2, .6)
    pit = ease(noise(464, 14, 60, 1.), 1.1, 1.9)
    c = mix(_srgb(186, 172, 146), _srgb(226, 216, 194), (.55+.20*n1+.10*rip+.08*n2).clip(0, 1))
    c = mix(c, _srgb(178, 142, 98), .32*ease(noise(465, 2, 16, 1.4), .6, 1.7)[..., None])*(1-.22*pit)[..., None]
    return c.astype("f4"), (.0016*rip+.0006*n2-.003*pit).astype("f4"), np.clip(.55+.12*n1, .2, .9).astype("f4"), 2.4


def egg():
    """A storm beast's egg unrolled from its tip (top) to its foot: a hide of plates that shrink towards both ends, dark slate; thin veins under it that fork from the foot upward, the only thing brightly lit,
    and a dull glow low down with something curled in it. Right half: the same egg dead, dull black, dented and cracked."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(471)
    u, v = X*2 % 1, Y
    rad = np.sqrt(np.clip(1-(2*v-1)**2, .02, 1))                    # how wide the egg is here: plates are laid by true size
    P = []
    y = .015
    while y < .99:
        r_ = float(np.sqrt(max(.03, 1-(2*y-1)**2)))
        n = max(4, int(11*r_))
        o = g.random()
        P += [((i+o)/n+g.normal(0, .010), y+g.normal(0, .006), r_) for i in range(n)]
        y += .052*(.55+.45*r_)
    P = np.array(P)
    Q = np.concatenate([np.column_stack((((P[:, 0]+k)-.5)*P[:, 2]*1.5, P[:, 1]*1.6)) for k in (-1, 0, 1)])
    d, i = cKDTree(Q).query(np.stack([(u-.5)*rad*1.5, v*1.6], -1).reshape(-1, 2), k=2, workers=-1)
    e = (d[:, 1]-d[:, 0]).reshape(N, N)
    own = g.random(len(P))[(i[:, 0] % len(P))].reshape(N, N)
    plate = ease(e, .004, .040)
    keel = ease(1-d[:, 0].reshape(N, N)/.05, 0, 1)
    n1, n2 = noise(472, 3, 30, 1.3), noise(473, 30, 260, .9)
    c = mix(_srgb(14, 18, 24), mix(_srgb(44, 52, 64), _srgb(74, 84, 96), own[..., None]), (plate*(.55+.25*keel)+.10*n2+.10*n1).clip(0, 1)[..., None])
    vein_ = np.zeros((N, N), "f4")                                   # they fork like lightning, up from the foot
    def run(x, y, a, w, left):
        for _ in range(left):
            x2, y2 = x+np.sin(a)*.018/max(.25, np.sqrt(max(.03, 1-(2*y-1)**2))), y-np.cos(a)*.018
            if not .03 < y2 < .97:
                return
            k = int(w*9)+4
            for t in np.linspace(0, 1, 8):
                px, py = int(((x+(x2-x)*t) % 1)*N/2), int((y+(y2-y)*t)*N)
                a0, a1, b0, b1 = max(0, py-k), min(N, py+k+1), max(0, px-k), min(N//2, px+k+1)
                q = np.hypot(np.arange(a0, a1)[:, None]-py, np.arange(b0, b1)[None]-px)
                vein_[a0:a1, b0:b1] = np.maximum(vein_[a0:a1, b0:b1], np.exp(-(q/max(w*2.6, 1.1))**1.6))
            x, y = x2, y2
            a = np.clip(a+g.normal(0, .42), -1.5, 1.5)
            if g.random() < .13 and w > .4:
                run(x, y, a+g.choice([-1, 1])*g.uniform(.5, 1.), w*.6, left//2)
            w *= .985
    for i in range(6):
        run((i+.5)/6+g.normal(0, .03), .95, g.normal(0, .5), 1.5, 46)
    vein_[:, N//2:] = 0
    low = np.exp(-((v-.70)/.20)**2)*np.exp(-((u-.5)/.42)**2)
    curl = np.hypot((u-.52)/.20, (v-.70)/.10)
    child = ease(np.abs(curl-.75), .12, .40)*ease(np.hypot((u-.42)/.07, (v-.64)/.045), .8, 1.3)
    gl = _srgb(60, 110, 210)*(.07*low*child*(.35+.65*plate))[..., None]+_srgb(130, 185, 255)*(.34*vein_*(.55+.45*plate))[..., None]
    crack_ = np.exp(-(_cells(474, 18, .06)[0]/.022)**1.4)
    dead = mix(_srgb(38, 40, 44), _srgb(118, 114, 104), (plate*(.45+.3*own)+.12*n1).clip(0, 1)[..., None])*(1-.85*crack_)[..., None]
    left = (X < .5)[..., None]
    return np.where(left, c, dead).astype("f4"), (.010*plate+.004*keel-.004*vein_-.010*np.where(X < .5, 0, crack_)).astype("f4"), np.where(X < .5, .55, .25).astype("f4"), 1., None, np.where(left, gl, 0).clip(0, 1).astype("f4")


def made(name):
    """A sheet baked from sculpts once (kits/core/lite/sculpt.py): their colour and normals, with the wet and the wear of the place added here."""
    from PIL import Image
    d, n = (np.asarray(Image.open(HERE/"made"/f"{MADE[name]}_{k}.jpg").convert("RGB"), "f4") for k in "dn")
    g = d.mean(-1)/255
    wet = np.clip(.18+.55*ease(g, .45, .85)+.12*noise(471, 4, 60, 1.2), .05, .9)
    if name == "WilDead":
        grey = d.mean(-1, keepdims=True)                               # the lime of the gallery, whatever the sculpt was painted
        d = (.45*d+.55*grey*np.array([1.10, .98, .80]))*1.05
    if name == "WilCove":                                              # the shore came out as black as wet coal: its pebbles and bones must be seen by an egg's light
        n_ = len(d)//2
        d[n_:, :n_] = np.clip(d[n_:, :n_]*1.7+8, 0, 235)
    if name in ("WilKiln", "WilRoots", "WilSeam", "WilFig"):
        wet = wet*.6
    OUT.mkdir(parents=True, exist_ok=True)
    SIZE_ = len(d)
    if name == "WilSeam":                                              # what is orange or red in the sculpts' own colour gives light, and nothing else
        q = d/255
        hot = ease(q[..., 0]-1.25*q[..., 1:].max(-1), .05, .24)*ease(q[..., 0], .16, .42)
        red = ease(q[..., 0]/np.maximum(q[..., 1], .02), 1.7, 2.3)*ease(q[..., 0], .14, .34)      # wine red glass with the day behind it
        red[SIZE_//2:] = red[:, :SIZE_//2] = 0
        q = q*(1-red[..., None]*np.array([.12, .62, .52]))
        d = q*255
        hot = np.maximum(hot, .55*red)
        q = q/np.maximum(q.max(-1, keepdims=True), .35)*np.where(red[..., None] > .05, np.array([.80, .16, .20]), np.array([.95, .55, .30]))
        Image.fromarray((q*hot[..., None]*255).clip(0, 255).astype("u1")).save(OUT/f"{name}_g.png", compress_level=1)
    Image.fromarray(d.clip(0, 255).astype("u1")).save(OUT/f"{name}.png", compress_level=1)
    Image.fromarray(np.dstack([n, np.resize(wet, n.shape[:2])*255]).clip(0, 255).astype("u1")).save(OUT/f"{name}_n.png", compress_level=1)


def ink():
    """The lines of `chart` alone, cut out, to lie on a pearl that is already there."""
    c, h, sh, m = chart()[:4]
    a = np.clip(blur((c.mean(-1) < .34).astype("f4"), 2.2)*3.2, 0, 1)                 # drawn with a thumb: broad enough to be seen from across a cave
    return np.broadcast_to(_srgb(34, 28, 30), c.shape).astype("f4"), h*0, np.full((N, N), .2, "f4"), 1., a.astype("f4")


def leaves():
    """leaf.leaf with every hanging picture torn at its top and sides: a creeper has no straight edge."""
    r = list(leaf.leaf(LEAVES))
    a = r[4].copy()
    n, z = a.shape[0], N//a.shape[0]
    n1, n2 = noise(511, 6, 40, 1.2)[::z, ::z], noise(512, 40, 260, .8)[::z, ::z]
    for k, (u0, v0, u1, v1) in leaf.cells(LEAVES).items():
        if k in ("fern", "broad"):
            continue
        b = np.s_[int(v0*n):int(v1*n), int(u0*n):int(u1*n)]
        v, u = np.mgrid[0:1:a[b].shape[0]*1j, 0:1:a[b].shape[1]*1j]
        side = np.minimum(u, 1-u)
        keep = np.minimum(ease(v, .0, .26), ease(side, .0, .17))+.42*n1[b]+.22*n2[b]
        if k in ("mat", "mat2"):
            keep = np.minimum(keep, ease(1-v, .0, .26)+.42*n1[b]+.22*n2[b])
        a[b] = a[b]*(keep > .42)
    r[4] = a
    return tuple(r)


def fired():
    """Clay baked by the fire under it: pale, in thin beds, cracked and crumbling. Its bands of red, ochre and grey are laid at the corners."""
    return cliff.face(Face(scans=(("excavated_soil_wall", 1.), ("cliff_side", .4)), ramp=((.22, .15, .10), (.56, .44, .33), (.80, .70, .57)), contrast=.7, beds=9, bed=.6, runs=.6, run=(.26, .16, .10), dust=.2, shine=.12, metres=4., seed=431, depth=1.1))


# WilGrow, from the top, shares of its height: caps from above (two colours), gills, stems, shelf fungus, egg shell (alive), egg shell (dark), mould
GROWS = dict(cap=(0., .20), gill=(.205, .33), stem=(.335, .43), shelf=(.435, .58), egg=(.585, .76), dead=(.765, .86), mould=(.865, 1.))


def grow():
    c, h, s, g = np.zeros((N, N, 3), "f4"), np.zeros((N, N), "f4"), np.full((N, N), .4, "f4"), np.zeros((N, N, 3), "f4")
    n1, n2, n3 = noise(251, 3, 40, 1.2), noise(252, 20, 200, .9), noise(253, 2, 9, 1.5)
    def row(k):
        a, b = GROWS[k]
        r = np.s_[int(a*N):int(b*N)+1]
        return r, ((Y[r]*N-a*N)/((b-a)*N)).clip(0, 1)          # 0 at the row's top (the middle of a cap), 1 at its foot (the rim)
    r, v = row("cap")
    spot = ease(n1[r]+.4*n2[r], .9, 1.5)
    k = ease(v+.12*n1[r], .1, 1.05)[..., None]
    c[r] = mix(_srgb(178, 214, 210), _srgb(26, 116, 136), k)*(1-.35*spot[..., None])
    g[r] = mix(_srgb(120, 235, 240), _srgb(10, 130, 170), k)*(.35+.65*k)*(1+.8*spot[..., None])*.62
    h[r] = .004*n1[r]+.006*spot
    r, v = row("gill")
    f = np.abs(np.sin(X[r]*np.pi*150+.6*n1[r]))**1.5
    c[r] = mix(_srgb(20, 70, 84), _srgb(150, 226, 220), f[..., None])
    g[r] = _srgb(60, 220, 235)*(.25+.75*f*ease(v, 1.1, .1))[..., None]*.9
    h[r] = .008*f
    r, v = row("stem")
    f = .5+.5*np.sin(Y[r]*np.pi*2*170+3*n1[r])
    c[r] = mix(_srgb(120, 132, 118), _srgb(206, 214, 194), (.6*f+.2*n2[r]+.2)[..., None].clip(0, 1))
    g[r] = _srgb(40, 130, 140)*.25*(1-v)[..., None]
    h[r] = .003*f
    r, v = row("shelf")
    f = .5+.5*np.sin(v*30+2.*n3[r])
    c[r] = mix(mix(_srgb(120, 48, 18), _srgb(226, 122, 44), f[..., None]), _srgb(250, 216, 150), ease(v, .86, .97)[..., None])
    g[r] = mix(_srgb(150, 40, 6), _srgb(255, 150, 50), ease(v, .3, 1.)[..., None])*(.25+.5*ease(v, .5, 1))[..., None]
    h[r] = .004*f
    d, own = _cells(254, 260, .03)
    r, v = row("egg")                                              # a leathery shell in scales, dark; only the veins under it are lit, and a glow low down where the young lies
    n4 = noise(255, 2, 22, 1.25)[r]
    vein_ = np.exp(-(np.abs(n4)/.055)**1.2)*ease(n3[r], -1.1, .3)
    scale_ = ease(d[r], .02, .30)
    c[r] = mix(_srgb(22, 28, 38), _srgb(92, 106, 122), (.55*scale_+.18*n1[r]+.12*n2[r]).clip(0, 1)[..., None])
    curl = np.exp(-(((v-.68)/.24)**2))*(.55+.45*np.sin(X[r]*np.pi*8+2*n3[r]))
    g[r] = _srgb(70, 130, 235)*(.16*curl.clip(0, 1)*(.4+.6*scale_))[..., None]+_srgb(150, 205, 255)*(vein_*.62)[..., None]
    h[r] = .008*scale_-.003*vein_
    r, v = row("dead")
    c[r] = mix(_srgb(16, 17, 18), _srgb(66, 66, 62), (.6*ease(d[r], .02, .3)+.15*n1[r]).clip(0, 1)[..., None])
    h[r] = .008*ease(d[r], .02, .3)
    r, v = row("mould")
    f = ease(n1[r]+.6*n2[r]+.5*n3[r], -.4, 1.4)[..., None]
    c[r] = mix(_srgb(34, 44, 30), _srgb(170, 206, 120), f)
    g[r] = _srgb(150, 240, 90)*f*.75
    h[r] = .010*f[..., 0]
    return c, h, s, 1., None, np.clip(g, 0, 1)


def crystal():
    """Growth lines along the blade, clouds inside, near white: its colour is laid at its corners."""
    lines = noise(261, 20, 220, .8, 14.)
    cloud = noise(262, 2, 12, 1.5)
    c = _srgb(224, 228, 234)*(.62+.30*cloud+.015*lines).clip(.2, 1)[..., None]
    return c.astype("f4"), (.0004*lines).astype("f4"), np.full((N, N), .9, "f4"), 1.5


def pane():
    """Four quarters from the top: old glass with a lamp behind it; the evening over a swamp, its trees dark; the sea at dusk; high thin cloud."""
    n1, n2 = noise(371, 3, 30, 1.3), noise(372, 2, 10, 1.6)
    q = (Y*4) % 1                                                  # each quarter from its head to its foot
    a = mix(_srgb(150, 74, 22), _srgb(255, 190, 104), ease(.6+.25*n1-1.5*np.abs(q-.5)**1.6*2, 0, 1))*.75
    b = mix(_srgb(150, 182, 206), _srgb(236, 242, 244), ease(n2*.5+.5, .1, 1.))*.85
    haze = ease(q, .0, .72)[..., None]
    crown = np.zeros((N, N), "f4")
    g_ = np.random.default_rng(373)
    for i in range(46):                                            # crowns against the light, the far ones paler
        x, r_, z = g_.random(), g_.uniform(.03, .10), g_.uniform(.50, .74)
        d = np.abs((X-x+.5) % 1-.5)
        crown = np.maximum(crown, (1-ease(np.hypot(d/r_, (q-z)/.14)+.16*n1, .8, 1.05))*g_.uniform(.35, .95))
        crown = np.maximum(crown, (d < .004+.003*n1)*(q > z)*.8)
    crown = np.maximum(crown, ease(q+.03*n2, .74, .80))[..., None]
    e = mix(mix(_srgb(120, 82, 74), _srgb(246, 166, 92), haze)*.55, _srgb(44, 28, 22)*.5, crown*.92)
    sea_ = mix(mix(_srgb(86, 104, 132), _srgb(214, 190, 170), ease(q, .1, .60)[..., None])*.62, _srgb(70, 92, 106)*.42*(1+.35*noise(374, 6, 90, 1., .12))[..., None], ease(q, .615, .625)[..., None])
    Q = (Y*4).astype(int).clip(0, 3)[..., None]
    g = np.where(Q == 0, a, np.where(Q == 1, e, np.where(Q == 2, sea_, b))).clip(0, 1)
    return (g*.8).astype("f4"), (.002*n1).astype("f4"), np.full((N, N), .5, "f4"), 1., None, g.astype("f4")


def bark():
    """Root bark, its cracks along V: brown, grey where it is dry, green where it is not."""
    L, H = scan("bark_willow")
    c = mix(_srgb(44, 34, 24), _srgb(142, 118, 88), ease(L*.5+.08*H, .15, .95))
    c = mix(c, _srgb(84, 96, 44), .5*ease(noise(351, 2, 16, 1.3)-.3*H, .5, 1.6))
    return (*develop(c.astype("f4"), (.014*H).astype("f4"), np.full((N, N), .18, "f4"), 1.6, "wood", .8), 1.6)


def mould():
    """Rock furred with mould that gives light: soft pads that run together, brightest at their growing edges."""
    n1, n2, n3 = noise(361, 3, 30, 1.2), noise(362, 30, 260, .8), noise(363, 2, 9, 1.5)
    q = n1+.5*n3
    f, rim = ease(q, -.5, .5), np.exp(-((q-.15)/.45)**2)
    L, H = scan("mossy_rock")
    c = mix(_srgb(40, 36, 24)*np.clip(L, .4, 1.6)[..., None], _srgb(150, 190, 112), f*(.55+.25*n2).clip(.1, 1))
    g = _srgb(110, 225, 110)*(f*(.10+.08*n2).clip(.02, 1)+.24*rim*(.6+.4*n2).clip(0, 1))[..., None]
    return c.astype("f4"), (.012*f+.004*n2*f+.006*H*(1-f)).astype("f4"), np.full((N, N), .15, "f4"), 2., None, np.clip(g, 0, 1).astype("f4")


def char():
    """Mine timber that has been through a fire and does not rot: black, checked in squares, brown where hands and boots go."""
    c, h, s, m = wood.timber(wood.Wood(base=(78, 62, 50), grey=.05, smoke=.55, wear=.3, checks=1., knots=4., tool="adze", depth=1.2, seed=271), n=N)[:4]
    n = c.shape[0]
    across, along = np.abs(np.sin(np.mgrid[0:n, 0:n][0]/n*np.pi*64)), np.abs(np.sin(np.mgrid[0:n, 0:n][1]/n*np.pi*46+2.2*noise(272, 3, 40)[:n, :n]))
    k = (np.exp(-(along/.10)**1.5)*ease(noise(273, 2, 14)[:n, :n], -.5, .8)*.8+.35*np.exp(-(across/.10)**2))
    return np.clip(c*(1-.6*k)[..., None], 0, 1).astype("f4"), (h-.004*k).astype("f4"), s, m


def drift():
    return wood.timber(wood.Wood(base=(142, 130, 112), grey=.75, wear=.5, checks=.9, knots=4., tool="sawn", depth=1., seed=281), n=N)[:4]


def shell():
    """Giant shell. Top half, outside: ridged growth lines, chalk white with weed in the grooves. Lower half, inside: mother of pearl."""
    top = Y < .5
    g1 = np.abs(np.sin(X*np.pi*12+.05*noise(291, 2, 6)))**.6
    lines = .5+.5*np.sin(Y*2*np.pi*70+1.2*noise(292, 1, 5, 1.8))
    out = mix(_srgb(150, 138, 108), _srgb(228, 220, 202), ease(.75*g1+.18*lines+.10*noise(293, 4, 60), .2, .95))
    out = mix(out, _srgb(84, 88, 54), .55*ease(noise(294, 2, 16, 1.2)-1.2*g1, .2, 1.2))
    q = noise(295, 1, 7, 1.6)
    pearl = _srgb(206, 200, 196)*(.86+.10*noise(296, 3, 30))[..., None]+np.stack([.10*np.sin(q*2.4), .06*np.sin(q*2.4+2.1), .10*np.sin(q*2.4+4.2)], -1)*.55
    c = np.where(top[..., None], out, pearl)
    return np.clip(c, 0, 1).astype("f4"), np.where(top, .018*g1+.006*lines, .0012*noise(297, 8, 60)).astype("f4"), np.where(top, .25, .85).astype("f4"), 2.


def hide():
    """Scraped hide sewn in panels: tan to smoke brown, stretch marks, darker along the seams, a stitched edge every half metre."""
    n1, n2 = noise(301, 2, 14, 1.4), noise(302, 40, 260, .8)
    px, py = np.abs((X*4+.02*n1) % 1-.5)*2, np.abs((Y*3+.02*noise(303, 2, 12)) % 1-.5)*2
    seam = np.maximum(ease(px, .955, .985), ease(py, .965, .99))
    stitch = seam*(np.sin((X+Y)*np.pi*2*90) > .2)
    own = np.sin(np.floor(X*4+.02*n1)*7.1+np.floor(Y*3)*3.3)
    c = mix(_srgb(104, 74, 48), _srgb(178, 142, 100), (.5+.22*n1+.16*own+.07*n2)[..., None].clip(0, 1))*(1-.5*seam*(1-.7*stitch))[..., None]
    c = mix(c, _srgb(66, 42, 28), .5*ease(noise(304, 1, 8, 1.6), .6, 1.7)[..., None])
    return c.astype("f4"), (.004*n1+.0015*n2+.006*stitch-.004*seam).astype("f4"), np.full((N, N), .2, "f4"), 2.


# WilFeather: eight feathers side by side, quill up; the lower quarter is a lapped row of small ones
def feather():
    from PIL import Image, ImageDraw
    k, n = 2, 1024
    g = np.random.default_rng(311)
    W = n*k
    im, cut = Image.new("RGB", (W, W), (60, 50, 40)), Image.new("L", (W, W), 0)
    a, b = ImageDraw.Draw(im), ImageDraw.Draw(cut)
    tints = [(226, 216, 196), (60, 54, 50), (150, 54, 36), (206, 190, 158), (38, 62, 74), (120, 92, 64), (236, 230, 216), (92, 34, 30)]
    def one(x, y0, y1, w, c, lean=0.):
        ys = np.linspace(y0, y1, 90)
        t = np.linspace(0, 1, 90)
        half = w*np.clip(np.sin(np.pi*np.clip(t*.93+.05, 0, 1))**.45*(.75+.35*t), .02, 1)
        cx = x+lean*(y1-y0)*t**2
        for s in (-1, 1):
            for i in range(6, 89):
                if g.random() < .03:
                    continue
                q = np.array(c)*g.uniform(.90, 1.03)*(1-.35*(t[i] > .72)*(np.sum(c) > 360))
                p = [(cx[i], ys[i]), (cx[i]+s*half[i], ys[i]+w*.55), (cx[i]+s*half[i]*.97, ys[i]+w*.55+(y1-y0)/70), (cx[i], ys[i]+(y1-y0)/60)]
                a.polygon(p, fill=tuple(int(v) for v in q.clip(0, 255)))
                b.polygon(p, fill=255)
        L = list(zip(cx, ys))
        a.line(L, fill=(212, 200, 172), width=max(2, int(w*.07)))
        b.line(L, fill=255, width=max(2, int(w*.07)))
    for i, c in enumerate(tints):
        one(W*(i+.5)/8, W*.01, W*.70, W/8*.40, c, g.uniform(-.03, .03))
    for r in range(3):
        for i in range(17):
            one(W*(i+.5*(r % 2))/16, W*(.755+.05*r), W*(.755+.05*r+.115), W/16*.52, tints[g.choice([0, 3, 5, 6, 1])])
    im, al = (np.asarray(v.resize((n, n), Image.BOX), "f4")/255 for v in (im, cut))
    c = np.where(im <= .04045, im/12.92, ((im+.055)/1.055)**2.4)
    return c.astype("f4"), (.002*im.mean(-1)).astype("f4"), np.full((n, n), .2, "f4"), 1., al.astype("f4")


LEAVES = leaf.Leaf(low=(34, 52, 20), high=(112, 134, 52), plants=("fern", "broad", "ivy", "curtain", "beard", "mat", "trails", "mat2"), seed=331)


def iron():
    return metal.pair(metal.of(metal.IRON, rust=.75, rub=.25, pits=.8), metal.of(metal.BRONZE, green=.75))


PAINT = dict(zip(OWN, (jungle, lime, sea, burn, silt, flow, shingle, loam, ash, vein, glass, grow, crystal, char, drift, lambda: fibre.sheet(fibre.Fibre(straw=(168, 142, 96), cane=(120, 98, 66), rope=(142, 124, 92), dark=(50, 42, 32), age=.55)), iron, shell, hide, feather,
                       lambda: cliff.cover(321), leaves, lambda: moss.moss(341), bark, mould, pane, crack, thin, ear, paintwood, straw, fired, net, chart, crust, egg, *(None,)*4, ink, *(None,)*6)))


def mark(name):
    pics = b"".join(f.read_bytes() for f in sorted((HERE/"made").glob(f"{MADE[name]}_*.jpg"))) if name in MADE else b""
    return hashlib.sha256(inspect.getsource(PAINT[name] or made).encode()+pics).hexdigest()


def one(name):
    from PIL import Image
    if name in MADE:
        made(name)
        (OUT/f"{name}.key").write_text(mark(name))
        return name
    r = [*PAINT[name](), None, None][:6]
    r[5] = r[5] if len(r) > 5 else None
    field.save(OUT, name, *r[:4], alpha=r[4], glow=r[5])
    if name not in TWO_K:                  # painted at 2048, kept at 1024
        for f in OUT.glob(f"{name}*.png"):
            im = Image.open(f)
            if im.width > 1024:
                im.resize((1024, 1024), Image.LANCZOS).save(f)
    (OUT/f"{name}_d.png").replace(OUT/f"{name}.png")
    (OUT/f"{name}.key").write_text(mark(name))
    return name


def main(names=()):
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [n for n in (names or OWN) if names or not (OUT/f"{n}.key").exists() or (OUT/f"{n}.key").read_text() != mark(n)]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as p:
        for n, f in {n: p.submit(one, n) for n in todo}.items():
            print("painted", n, repr(f.exception())[:200] if f.exception() else "", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
