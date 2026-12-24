"""The painted sheets of both places. Every painter gives colour (linear), height in metres, shine, metres a repeat, alpha or None, glow or None.

CbSalt    rock salt: level beds, broken to square corners; each block is grey and faintly clear, so its middle is deep and its edges are light.
CbCrust   dried salt: knobs run together, plates between low ridges, grey where it is wet under.
CbFloor   a pan's floor: smooth silt with a skin of salt, nearly white; the pan's tint comes from the model.
MgBark    mangrove, wet: long ridges parting and meeting along v, pores, green on the ridges.
MgMass    the crown's inside: leaf on leaf, dark between.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets import cliff, fibre, field, glass, leaf, masonry, metal, wood  # noqa: E402
from sheets.field import N, blur, courses, develop, ease, mix, noise  # noqa: E402

A = lambda *c: np.array(c, "f4")


def net(seed, n, warp=0.):
    """n meshes across, no seam: how far from the mesh's edge (0..1), the mesh's number, how many."""
    g = np.random.default_rng(seed)
    m = int(n*n)
    P = g.random((m, 2))
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    if warp:
        x = x+warp*noise(seed+1, 3, 40)
        y = y+warp*noise(seed+2, 3, 40)
    d, i = cKDTree(P, boxsize=1).query(np.stack([x.ravel() % 1, y.ravel() % 1], -1) % 1, k=2, workers=2)
    return np.clip((d[:, 1]-d[:, 0])*n*1.25, 0, 1).reshape(N, N).astype("f4"), i[:, 0].reshape(N, N), m


def out(C, h, s, metres, kind, depth=1., a=None, g=None):
    s = np.broadcast_to(np.asarray(s, "f4"), (N, N)).copy()
    return (*develop(np.clip(C, 0, 1).astype("f4"), h.astype("f4"), s, metres, kind, depth), metres, a, g)


def wall():
    c, h, s, m = masonry.stone(masonry.Stone(base=(84, 79, 74), pale=(98, 93, 86), joint=(52, 48, 45), others=(((70, 67, 66), .35), ((92, 83, 72), .25)), grain="quarry_wall", lay="slabs", slabs=210, gap=.018, deep=.030,
                                              proud=.018, tilt=.010, corner=.05, chips=.25, vary=.5, stain=.6, runs=.3, belly=.012, seed=4))
    white = ease(noise(905, 2, 30, 1.3)+.6*noise(906, 20, 300, .8), .9, 2.1)         # salt that has come through the wall
    return mix(c, A(.50, .48, .45), .7*white), h+.002*white, s, m, None, None


def crust(seed=21):
    big, mid, fine = noise(seed, 2, 12, 1.4), noise(seed+1, 10, 90, 1.), noise(seed+2, 100, 800, .3)
    p, ip, _ = net(seed+3, 5, .03)                                                  # plates between low ridges
    k1, i1, n1 = net(seed+9, 44, .008)                                              # knobs
    k2, i2, n2 = net(seed+15, 120, .003)
    ridge = 1-ease(p, 0., .22)
    lump = ease(big+.8*mid, -.6, 1.2)
    r = np.random.default_rng(seed)
    up1, up2 = r.uniform(.3, 1., n1)[i1], r.uniform(.3, 1., n2)[i2]
    h = .010*ridge+.010*np.sqrt(k1)*up1*(.35+.65*lump)+.0032*np.sqrt(k2)*up2+.006*big+.0004*fine
    deep = blur(h, 14)-h
    C = mix(A(.62, .60, .57), A(.74, .73, .70), ease(k1*up1+.4*mid, .1, 1.1))
    C = mix(C, A(.40, .37, .33), .60*ease(deep, .0008, .0055))
    C = mix(C, A(.50, .44, .38), .45*ease(-big+.5*mid, .6, 1.8))
    C = mix(C, A(.80, .80, .79), .5*ease(k2*up2, .5, .95)*lump)
    s = np.clip(.22+.35*ease(fine, .8, 2.2)+.12*k2*up2, 0, 1)
    return out(C, h, s, 3., "plaster", .5)


def floor(seed=51):
    big, mid, fine = noise(seed, 2, 10, 1.5), noise(seed+1, 8, 80, 1.1), noise(seed+2, 80, 700, .4)
    p, ip, n = net(seed+4, 7, .035)
    crack = (1-ease(p, 0., .10))*ease(big+.7*mid, -.4, .9)
    skin = ease(noise(seed+7, 4, 90, 1.)+.35*noise(seed+8, 90, 400, .5), .55, 1.5)     # rafts of salt lying on the silt
    h = .004*big+.0025*mid+.0003*fine-.004*crack+.0035*skin
    C = A(.52, .50, .48)*np.ones((N, N, 1), "f4")*(1+.07*mid+.03*fine+.09*big)[..., None]
    C = mix(C, A(.30, .28, .26), .5*crack)
    C = mix(C, A(.78, .77, .75), .55*skin)
    return out(C, h, .30+.2*skin, 4., "plaster", .3)


def salt(seed=71):
    """4 m. Salt cleaves square: the face is a crowd of flat steps, big ones first and small ones in their corners, each leaning its own way. Level beds of dirtier salt run through."""
    px = 4./N
    r = np.random.default_rng(seed)
    big, mid, fine, cloud = noise(seed+1, 2, 9, 1.5), noise(seed+2, 8, 90, 1.), noise(seed+3, 90, 900, .3), noise(seed+4, 3, 40, 1.5)
    h, tone, turn = .012*big, np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    n = 1500
    some = ease(noise(seed+20, 2, 12, 1.3), -1.1, .6)
    for q in range(n):
        size = .75*(1-q/n)**2.2+.05
        w, t = size*r.uniform(.5, 1.5)/px, size*r.uniform(.35, 1.)/px
        x, y = r.integers(0, N, 2)
        if q > 120 and r.random() > some[y, x]:
            continue
        a, b = int(w/2)+2, int(t/2)+2
        Y, X = np.ogrid[-b:b, -a:a]
        c = r.normal(0, .16)
        u, v = X+Y*c, Y-X*c
        k = np.clip(np.minimum(w/2-np.abs(u), t/2-np.abs(v))/2.2, 0, 1).astype("f4")
        iy, ix = np.ix_((np.arange(-b, b)+y) % N, (np.arange(-a, a)+x) % N)
        lift, lx, ly, to = r.uniform(-1, 1)*.020*size**.5, r.normal(0, .035), r.normal(0, .035), r.uniform(-1, 1)
        base = float(h[y, x])*.55
        h[iy, ix] = h[iy, ix]*(1-k)+k*(base+lift+(u*lx+v*ly)*px)
        tone[iy, ix] = tone[iy, ix]*(1-.75*k)+.75*k*to
    g = np.hypot(np.roll(h, -2, 0)-np.roll(h, 2, 0), np.roll(h, -2, 1)-np.roll(h, 2, 1))/(4*px)
    edge = ease(g, .18, .75)
    near = ease(blur(edge, 5), .02, .30)
    high = ease(h-blur(h, 9), .0002, .004)
    wide = blur(edge, 24)
    inner = 1-ease(wide, .03, .22)                                                      # clear, so a wide face is deep
    y = np.mgrid[0:N, 0:N][0].astype("f4")/N
    veil = noise(seed+5, 5, 160, 1., stretch=.16)
    C = mix(A(.150, .158, .166), A(.36, .365, .365), ease(.55*tone+.55*cloud+.25*mid, -1.3, 1.5))
    C = C*(1-.42*inner)[..., None]
    L, H = cliff.scan('rock_face_03', 260)
    C = C*(np.clip(L, .35, 2.2)**.75)[..., None]
    C = mix(C, A(.60, .61, .60), .42*near*high*ease(cloud+.8*mid, -.5, 1.3))
    h = h+.0045*np.clip(H, -3, 3)
    C = mix(C, A(.50, .50, .485), .28*ease(veil, .5, 2.))
    wob = .016*noise(seed+31, 2, 20, 1.5, stretch=2.)
    for at, w, dark in ((.13, .018, .7), (.21, .006, .6), (.47, .026, .55), (.52, .005, .7), (.78, .010, .7), (.90, .004, .5)):
        band = np.exp(-(np.abs((y+wob-at+.5) % 1-.5)/w)**2.5)*ease(noise(seed+40+int(at*100), 2, 30, 1.2, stretch=.4), -1.2, .4)
        C = mix(C, C*A(.80, .56, .40), dark*band)
        h = h-.004*band*dark
    s = np.clip(.45+.35*inner+.25*(fine > 1.6)-.2*edge, .05, 1)
    return out(C, h+.0004*fine+.0010*mid, s, 4., "stone", .75)


def rock():
    F = cliff.Face(scans=(("rock_face_03", 1.), ("dark_rock_02", .3)), ramp=((.05, .045, .042), (.19, .175, .155), (.36, .34, .31)), deep=.030, beds=4, bed=.45, runs=.35, run=(.55, .53, .50), lichen=(((.42, .40, .36), .14, 6),), shine=.12, seed=9)
    return (*cliff.face(F), None, None)


def tar():
    c, h, s, m = wood.timber(wood.Wood(base=(92, 70, 52), grey=.25, smoke=.62, wear=.55, checks=.9, knots=4., rings=110., tool="adze", depth=1.1, seed=31), n=2048)
    return c, h, s, m, None, None


def old():
    c, h, s, m = wood.timber(wood.Wood(base=(128, 108, 88), grey=.62, smoke=.06, wear=.55, checks=1., knots=5., rings=95., tool="sawn", depth=1.15, seed=32), n=2048)
    return c, h, s, m, None, None


def iron():
    c, h, s, m = metal.pair(metal.Metal(rust=.45, seed=7), metal.Metal(base=(74, 52, 40), bright=(120, 88, 66), skin=(52, 34, 26), rust=1., pits=1., rub=.10, skinned=.35, gloss=.35, seed=8))
    return c, h, s, m, None, None


def reed():
    c, h, s, m = fibre.fibre(fibre.Fibre(straw=(150, 134, 104), cane=(146, 124, 88), rope=(140, 122, 92), age=.35, wet=.3, depth=.8, seed=23))
    return c, h, s, m, None, None


def pane():
    c, h, s, m, g = glass.window(glass.Window(pattern="square", panes=(4, 4), tints=(((104, 112, 100), 2.), ((120, 116, 88), 1.)), lead=(58, 50, 42), bar=.016, raised=.010, clear=.6, dirt=.7, seed=3))
    return c, h, s, m, None, g


def bark(seed=81):
    """2 m each way, the grain along v."""
    warp = noise(seed, 2, 14, 1.4, 2.5)
    y, x = np.mgrid[0:N, 0:N].astype("f4")/N
    X = x+.022*warp
    h = np.zeros((N, N), "f4")
    g = np.random.default_rng(seed)
    for f, amp in ((7, 1.), (15, .62), (33, .34)):                                       # ridges that part and meet: a comb whose phase wanders along the grain
        ph = .55*noise(seed+f, 1, 9, 1.2, 3.)+.14*noise(seed+f+1, 6, 60, 1.1, 3.)
        h += amp*(1-np.abs(np.sin(math.pi*(f*X+ph))))**1.4*(.6+.4*ease(noise(seed+f+2, 2, 16, 1.2), -1, 1))
    rings = noise(seed+60, 20, 220, .7, .3)                                           # the cross cracks that every old root has
    crack = ease(rings+.4*noise(seed+61, 8, 60), 1.4, 2.3)
    fine = noise(seed+3, 60, 900, .5, 4.)
    L, H = cliff.scan('bark_willow', 200)
    h = h+.22*np.clip(H, -2.5, 2.5)
    ridge = ease(h, .25, 1.5)
    pore = ease(noise(seed+5, 60, 220, .2), 2.6, 3.0)
    H = .030*h-.008*crack+.0009*fine+.0025*pore
    C = mix(A(.012, .009, .008), A(.150, .112, .084), ridge**1.5)
    C = C*np.clip(L, .3, 2.2)[..., None]**.7
    C = C*(1+.18*fine+.22*noise(seed+8, 2, 12, 1.4))[..., None]
    C = mix(C, A(.21, .165, .125), .18*ease(h, 1.2, 2.2))
    green = ease(noise(seed+9, 3, 50, 1.2)+.5*ridge, 1.1, 2.3)
    C = mix(C, A(.060, .078, .028), .35*green)
    C = mix(C, A(.20, .20, .165), .5*ease(noise(seed+11, 8, 130, .9)+.3*ridge, 2.1, 2.7))
    C = mix(C, A(.012, .010, .008), .7*crack)
    return out(C, H, np.clip(.35+.35*(1-ridge)+.1*fine-.2*green, .05, 1), 2., "wood", .5)


def cut():
    from stock import CELLS
    c, h, s, m, a = leaf.leaf(leaf.Leaf(low=(26, 42, 22), high=(96, 118, 56), stem=(52, 40, 30), tip=(132, 120, 58), broad=1.25, full=1.25, dry=.10, flowers=0., plants=CELLS, size=1.55, form="lance", seed=12), n=1024)
    return c, h, s, m, a, None


def mass(seed=61, k=2048, metres=3.):
    """Leaf on leaf, sixteen thousand of them, from the dark in to the light out; no seam."""
    g = np.random.default_rng(seed)
    I, D = Image.new("RGB", (k, k), (8, 11, 7)), Image.new("L", (k, k), 0)
    di, dd = ImageDraw.Draw(I), ImageDraw.Draw(D)
    lo, hi = np.array((16, 26, 15.)), np.array((90, 110, 54.))
    n = 11000
    clump = noise(seed, 3, 26, 1.1)
    t = np.array((0, .15, .4, .7, 1.))
    w = np.array((.1, .75, 1., .62, 0))
    for q in range(n):
        z = q/n
        x, y = g.random(2)*k
        z = np.clip(z+.16*clump[int(y*N/k) % N, int(x*N/k) % N], 0, 1)
        L = g.uniform(.09, .15)/metres*k
        W = L*g.uniform(.17, .24)
        a = g.normal(math.pi/2, .95)
        bend = g.uniform(-.5, .5)
        an = a+bend*t
        cx, cy = np.cumsum(np.r_[0, np.diff(t)*np.cos(an[1:])])*L, np.cumsum(np.r_[0, np.diff(t)*np.sin(an[1:])])*L
        nx, ny = -np.sin(an)*w*W, np.cos(an)*w*W
        c = (lo+(hi-lo)*z**1.7)*g.uniform(.82, 1.15)
        if g.random() < .05:
            c = np.array((118, 104, 44))*(.35+.6*z)
        for ox in ((0, k, -k) if x < L or x > k-L else (0,)):
            for oy in ((0, k, -k) if y < L or y > k-L else (0,)):
                for sgn, f in ((1, 1.13), (-1, .86)):                                    # a lit half and a dark one
                    P = [*zip(x+ox+cx, y+oy+cy), *zip((x+ox+cx+sgn*nx)[::-1], (y+oy+cy+sgn*ny)[::-1])]
                    di.polygon(P, fill=tuple(int(v) for v in np.clip(c*f, 0, 255)))
                    dd.polygon(P, fill=int(30+215*z+sgn*7))
                di.line([*zip(x+ox+cx, y+oy+cy)], fill=tuple(int(v) for v in np.clip(c*1.4, 0, 255)), width=1)
    c = (np.asarray(I, "f4")/255)**2.2
    z = np.asarray(D, "f4")/255
    return out(c, .035*z, .12+.25*z, metres, "wood", .5)


OWN = dict(CbWall=wall, CbCrust=crust, CbFloor=floor, CbSalt=salt, CbRock=rock, CbTar=tar, CbOld=old, CbIron=iron, CbFibre=reed, CbPane=pane, MgBark=bark, MgLeaf=cut, MgMass=mass)
