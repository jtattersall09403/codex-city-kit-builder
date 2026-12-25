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
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"kits"/"core"))
from sheets import cliff, fibre, field, glass, masonry, metal, wood  # noqa: E402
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
    white = ease(noise(905, 2, 30, 1.3)+.28*noise(906, 14, 120, 1.1), .5, 2.7)         # salt that has come through the wall
    return mix(c, A(.50, .48, .45), .7*white), h+.002*white, s, m, None, None


def crust(seed=21):
    """Salt that dried here year on year: grown heads like cauliflower, four sizes of them one on the other, and loose grain between."""
    big, mid, fine = noise(seed, 2, 12, 1.4), noise(seed+1, 10, 90, 1.), noise(seed+2, 100, 900, .2)
    lump = ease(big+.8*mid, -.8, 1.3)
    r = np.random.default_rng(seed)
    h, top = np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    for q, (n, up, warp) in enumerate(((13, .030, .010), (34, .014, .005), (85, .0062, .002), (210, .0026, 0.))):
        k, i, m = net(seed+3+6*q, n, warp)
        size = r.uniform(.25, 1., m)[i]*(.30+.70*lump if q else 1.)
        h += up*np.sqrt(np.clip(k, 0, 1))*size
        top += (.18, .26, .30, .26)[q]*k*size
    h = h+.010*big+.0006*fine
    deep = blur(h, 16)-h
    C = mix(A(.60, .585, .56), A(.80, .795, .78), ease(top, .12, .55))
    C = mix(C, A(.42, .395, .36), .55*ease(deep, .001, .011))
    C = mix(C, A(.56, .50, .44), .35*ease(-big+.5*mid, .6, 1.8))
    C = C*(1+.05*fine)[..., None]
    return out(C, h, np.clip(.16+.5*ease(fine, 1.3, 2.4)+.12*top, 0, 1), 3., "plaster", .42)


def floor(seed=51):
    big, mid, fine = noise(seed, 2, 10, 1.5), noise(seed+1, 8, 120, 1.), noise(seed+2, 80, 900, .3)
    p, ip, n = net(seed+4, 9, .004)                                                 # it has shrunk into plates, here and there
    crack = (1-ease(p, 0., .045))*ease(big+.9*mid, .2, 1.5)
    k, i, m = net(seed+9, 150, .002)
    grain = k*np.random.default_rng(seed).uniform(0, 1, m)[i]
    skin = ease(noise(seed+7, 2, 26, 1.7)+.10*noise(seed+8, 60, 500, .4), .3, 1.9)      # where the salt lies thicker
    soft = noise(seed+5, 4, 40, 1.6)                                               # silt settles smooth: fine grain made it look like felt
    h = .004*big+.0016*soft+.0002*fine-.003*crack+.0007*grain*(.35+skin)+.003*skin
    C = A(.52, .50, .48)*np.ones((N, N, 1), "f4")*(1+.035*soft+.012*fine+.07*big)[..., None]
    C = mix(C, A(.34, .32, .30), .35*crack)
    C = mix(C, A(.78, .77, .75), .50*skin*(.88+.12*grain))
    return out(C, h, .26+.2*skin+.3*ease(fine, 1.5, 2.5), 4., "plaster", .3)


def salt(seed=71):
    """4 m. Rock salt as a face that was broken and has wept since: the beds and breaks of real rock, grey and cold, a little clear in its deep places; the square cleavage only as fine steps in them."""
    F = cliff.Face(scans=(("rock_face_03", 1.), ("dark_rock_02", .45)), ramp=((.060, .066, .074), (.215, .225, .232), (.44, .445, .44)), deep=.034, beds=5, bed=.45, runs=.25, run=(.60, .60, .585), shine=.4, seed=seed)
    C, h, s, metres = cliff.face(F, finish=False)
    sq, tone = _salt_square(seed)
    C = C*(1+.045*tone)[..., None]                       # a cleavage step is the same rock: it shows by its edge, never as a patch of another colour
    h = h+.6*sq
    y = np.mgrid[0:N, 0:N][0].astype("f4")/N
    wob = .016*noise(seed+31, 2, 20, 1.5, stretch=2.)
    for at, w, dark in ((.13, .020, .55), (.47, .030, .45), (.78, .012, .6)):       # beds with earth in them
        band = np.exp(-(np.abs((y+wob-at+.5) % 1-.5)/w)**2.)*ease(noise(seed+40+int(at*100), 2, 30, 1.2, stretch=.4), -1.2, .4)
        C = mix(C, C*A(.92, .64, .46), dark*band)
    fine = noise(seed+3, 200, 900, .2)
    C = mix(C, A(.66, .67, .66), .5*ease(fine, 1.9, 2.8))                              # a face of a crystal here and there
    return out(C, h, np.clip(s+.5*ease(fine, 1.7, 2.6)+.06*tone, .05, 1), metres, "stone", .8)


def _salt_square(seed):
    """Small flat steps with square corners, in some places and not in others: height, and how much each is in the light."""
    px = 4./N
    r = np.random.default_rng(seed)
    h, tone = np.zeros((N, N), "f4"), np.zeros((N, N), "f4")
    some = ease(noise(seed+20, 3, 16, 1.2), .0, 1.2)
    for q in range(2600):
        x, y = r.integers(0, N, 2)
        if r.random() > some[y, x]:
            continue
        size = r.uniform(.02, .09)
        w, t, c = size*r.uniform(.6, 1.5)/px, size*r.uniform(.4, 1.)/px, r.normal(0, .10)
        a, b = int(w/2)+2, int(t/2)+2
        Y, X = np.ogrid[-b:b, -a:a]
        u, v = X+Y*c, Y-X*c
        k = np.clip(np.minimum(w/2-np.abs(u), t/2-np.abs(v))/2.5, 0, 1).astype("f4")
        iy, ix = np.ix_((np.arange(-b, b)+y) % N, (np.arange(-a, a)+x) % N)
        h[iy, ix] = h[iy, ix]*(1-k)+k*(r.uniform(-1, 1)*.004+(u*r.normal(0, .03)+v*r.normal(0, .03))*px)
        tone[iy, ix] = tone[iy, ix]*(1-k)+k*r.uniform(-1, 1)
    return h, tone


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
    c, h, s, m, a = fibre.sheet(fibre.Fibre(straw=(150, 134, 104), cane=(146, 124, 88), rope=(140, 122, 92), age=.35, wet=.3, depth=.8, seed=23))
    return c, h, s, m, a, None


def pane():
    c, h, s, m, g = glass.window(glass.Window(pattern="square", panes=(4, 4), tints=(((104, 112, 100), 2.), ((120, 116, 88), 1.)), lead=(58, 50, 42), bar=.016, raised=.010, clear=.6, dirt=.7, seed=3))
    return c, h, s, m, None, g


OWN = dict(CbWall=wall, CbCrust=crust, CbFloor=floor, CbSalt=salt, CbRock=rock, CbTar=tar, CbOld=old, CbIron=iron, CbFibre=reed, CbPane=pane)
