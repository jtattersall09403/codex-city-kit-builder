"""python kits/wild-deep/paint.py [name...]     Every sheet of the kit into work/wild-deep/maps, one process each; one whose painter did not change is left alone.

A painter gives (colour linear, height in metres, shine, metres across, alpha or None, glow or None). Rock faces are lite's own `cliff.face`; what the library lacks is painted here."""
import hashlib
import inspect
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from stock import OWN, ROOT, TWO_K, ease
from sheets import cliff, fibre, field, leaf, metal, moss, wood
from sheets.cliff import Face, scan
from sheets.field import N, blur, develop, noise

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
    return cliff.face(Face(scans=(("marble_cliff_05", 1.), ("cliff_side", .45)), ramp=((.110, .080, .046), (.40, .335, .235), (.62, .56, .44)), contrast=.8, beds=6, bed=.5, runs=.5, run=(.13, .10, .06), lichen=(((.12, .13, .05), .16, 6), ((.34, .22, .10), .14, 9)), shine=.25, metres=4.5, seed=151, depth=.8))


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
    c = mix(_srgb(150, 122, 86), _srgb(222, 206, 172), q)
    c = mix(c, _srgb(178, 122, 70), .45*ease(noise(198, 2, 14, 1.3, .4), .5, 1.7)[..., None])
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


def glass():
    """Black glass that filled the place of a trunk: ridges of bark run up it, shell-shaped chips, thin places a dark wine red."""
    L, H = scan("pine_bark")
    b = blur(H, 6)
    chips, own = _cells(241, 60, .04)
    r = np.sqrt(np.clip(1-chips, 0, 1))
    h = .020*b+.004*np.sin(r*40)*ease(chips, .02, .3)*(own > .62)
    thin = ease(noise(242, 2, 12, 1.4)-.3*b, .5, 1.7)[..., None]
    c = mix(_srgb(15, 14, 17), _srgb(92, 20, 16), .8*thin)*(1+.35*np.clip(b, -1, 2))[..., None]
    c = c+_srgb(70, 78, 84)*.35*ease(b, .8, 1.9)[..., None]
    g = (_srgb(150, 22, 12)*ease(noise(242, 2, 12, 1.4)+.35*b, .9, 2.6)[..., None]**1.5*.26).clip(0, 1)
    return np.clip(c, 0, 1).astype("f4"), h.astype("f4"), np.clip(.80-.25*ease(-b, .3, 1.5), 0, 1).astype("f4"), 2., None, g.astype("f4")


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
    r, v = row("egg")
    vein_ = np.exp(-(np.abs(noise(255, 3, 26, 1.1)[r])/.09)**1.3)
    c[r] = mix(_srgb(120, 132, 140), _srgb(176, 186, 184), (.5+.3*n1[r])[..., None].clip(0, 1))*(1-.4*vein_[..., None])
    g[r] = (_srgb(90, 150, 255)*.55*ease(n3[r], -.6, 1.6)[..., None]*.6+_srgb(150, 200, 255)*vein_[..., None]*1.2)*.30
    h[r] = .003*n2[r]-.004*vein_
    r, v = row("dead")
    c[r] = mix(_srgb(78, 80, 76), _srgb(128, 128, 116), (.5+.3*n1[r])[..., None].clip(0, 1))*(1-.55*np.exp(-(d[r]/.05)**2)[..., None])
    h[r] = .004*ease(d[r], 0, .1)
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
    c = _srgb(224, 228, 234)*(.62+.16*cloud+.08*lines).clip(.2, 1)[..., None]
    return c.astype("f4"), (.0025*lines).astype("f4"), np.full((N, N), .9, "f4"), 1.5


def pane():
    """Upper half: old glass and scraped shell with a lamp behind it, brighter in the middle. Lower half: high thin cloud."""
    top = Y < .5
    n1, n2 = noise(371, 3, 30, 1.3), noise(372, 2, 10, 1.6)
    a = mix(_srgb(150, 74, 22), _srgb(255, 190, 104), ease(.6+.25*n1-1.5*np.abs(Y*2-.5)**1.6, 0, 1))
    b = mix(_srgb(150, 182, 206), _srgb(236, 242, 244), ease(n2*.5+.5, .1, 1.))
    g = np.where(top[..., None], a*.75, b*.85)
    return np.where(top[..., None], a*.6, b*.6).astype("f4"), (.002*n1).astype("f4"), np.full((N, N), .5, "f4"), 1., None, g.astype("f4")


def fall():
    """Falling water: strands and beads drawn down the sheet, white where they are thick, torn at the sides of each."""
    s1, s2 = noise(381, 10, 160, .9, .06), noise(382, 3, 40, 1.2, .16)
    k = s1+.8*s2
    c = mix(_srgb(150, 178, 184), _srgb(246, 250, 250), ease(k, -.6, 1.3))
    return c.astype("f4"), (.004*k).astype("f4"), np.full((N, N), .6, "f4"), 2., ease(k, -.35, .1).astype("f4")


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
                q = np.array(c)*g.uniform(.72, 1.08)*(1-.35*(t[i] > .72)*(np.sum(c) > 360))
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
                       lambda: cliff.cover(321), lambda: leaf.leaf(LEAVES), lambda: moss.moss(341), bark, mould, pane, fall)))


def mark(name):
    return hashlib.sha256((inspect.getsource(PAINT[name])).encode()).hexdigest()


def one(name):
    from PIL import Image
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
