"""Where the lake went. The cavern's own metres: the lake's surface at z 0, x east from the throat's foot, y north.

A long hollow 70 by 45 metres and 16 high from its floor to its roof. The nine stalks come down through the roof and go on into the water; young leaves float,
some old enough to bear a person; a house on a raft lies moored to a stalk.
"""
import math

import numpy as np

import leaf
import throat
from stock import HORN, LEAF, ROCK, ROPE, UNDER, mesh, rand, unit
from lite import collide, craft
from lite.mesh import TILE

HALF = (35., 22.5)
ROOF, BED = 12., -4.
# the stalks, the same nine: where they meet the water, thickness
STALKS = {4: (-23., 10.5, .46), 3: (-11., 14.5, .44), 2: (2.2, 11.6, .45), 1: (16., 13.6, .47), 5: (-20.5, -11., .40), 6: (-7.5, -14.2, .39), 7: (7.2, -11.2, .46), 8: (19.5, -8., .41), 9: (27.5, 3., .43)}
# young leaves: x, y, across, how: "bears" (a rim turned up, holds a person), "flat", "rolled", "half"
PADS = [(-25.2, 2.3, 2.0, "bears"), (-22.7, 3.25, 3.2, "bears"), (-19.55, 4.45, 3.4, "bears"), (-16.5, 5.6, 3.0, "bears"), (-13.2, 5.45, 3.5, "bears"), (-9.8, 4.7, 3.4, "bears"), (-6.7, 3.9, 2.9, "bears"),
        (-18.6, 1.0, 2.2, "flat"), (-22.6, -3.6, 1.7, "half"), (-15.0, -3.4, 2.6, "flat"), (-10.6, -5.8, 1.5, "rolled"), (-15.6, 10.6, 1.9, "flat"), (-7.4, 9.6, 1.3, "rolled"), (-3.6, -7.6, 2.4, "flat"), (3.4, -6.4, 1.2, "rolled"),
        (6.6, 6.4, 2.7, "flat"), (11.6, 1.6, 1.8, "half"), (10.8, -4.0, 3.6, "flat"), (13.2, 8.4, 1.4, "rolled"), (19.0, 3.4, 3.0, "flat"), (22.8, -3.0, 1.3, "rolled"), (-1.6, 9.2, 1.6, "flat")]


def edge(a):
    """How far the wall stands from the middle at an angle, and its bays."""
    a = np.asarray(a, float)
    e = 1/np.sqrt((np.cos(a)/HALF[0])**2+(np.sin(a)/HALF[1])**2)
    return e*(1+.055*np.sin(3*a+.6)+.04*np.sin(5*a+2.)+.022*np.sin(9*a+1.))


def bed(x, y):
    """The floor: the beach at the west end, the lake's bottom, rising to the walls."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    f = np.hypot(x, y)/edge(np.arctan2(y, x))
    lake = BED+.35*np.sin(x*.31+1)*np.sin(y*.37)+1.7*np.clip((f-.72)/.28, 0, 1)**2
    k = np.clip((x+28.6+.05*y*y*.35)/13.5, 0, 1)
    k = k*k*(3-2*k)
    side = np.clip((np.abs(y)-7.5)/4.5, 0, 1)
    top = throat.FOOT[2]-1.6*side*side
    z = top*(1-k)+lake*k
    return z+.03*np.sin(x*2.1)*np.sin(y*1.7)


WIDE = 6.5        # metres of wall to one sheet
INWARD = True
# slabs that lie along the beach's edge and at the foot of its walls: x, y, foot, half sizes, turn
SHORE = [(-24.6, -5.6, -.25, (1.5, .8, .55), .5), (-24.4, 6.9, -.35, (1.2, .9, .6), 2.3), (-30.2, 6.4, .1, (1.4, 1.0, .9), 1.2)]


def hollow():
    M = mesh.Mesh()
    g = np.random.default_rng(17)
    from scipy.ndimage import gaussian_filter, gaussian_filter1d
    n = 64
    A = np.linspace(-math.pi, math.pi, n+1)
    R = edge(A)
    roll = lambda v: np.concatenate([v, v[..., :1]], -1)
    # the walls: beds one on another. Each bed stands out by its own amount and that changes by blocks along the wall; between two beds is a ledge
    rise = [(-.95, .0), (-.12, -.55), (.22, -.30), (1.15, .0), (2.5, .55), (3.5, .15), (5.0, .85), (6.6, .40), (8.3, 1.2)]
    prof = lambda z: np.interp(z, [-5, 0, 2.4, 4.6, 6.8, 8.8, 10.3], [1.0, 1.0, .985, .97, .92, .83, .69])
    P, dark = [], []

    def ring(z, back, tone, wob=.0):
        q = R*prof(z)-back
        x, y = q*np.cos(A), q*np.sin(A)
        P.append(np.stack([x, y, (z+wob) if np.ndim(z+wob) else np.full(n+1, float(z))], -1))
        dark.append(np.broadcast_to(tone, (n+1,)))
    slow = roll(gaussian_filter1d(g.normal(0, 1, n), 3., mode="wrap"))*2.2
    foot = R*1.0
    P.append(np.stack([foot*np.cos(A), foot*np.sin(A), bed(foot*np.cos(A)*.985, foot*np.sin(A)*.985)-.5], -1))
    dark.append(np.full(n+1, .40))
    for k, ((z0, out), (z1, _)) in enumerate(zip(rise, rise[1:]+[(9.5, 0)])):
        size = []                               # blocks of two to six columns
        while sum(size) < n:
            size.append(int(g.integers(2, 7)))
        block = np.repeat(np.arange(len(size)), size)[:n]
        own = g.normal(0, .34, len(size))[block]
        gone = (g.random(len(size)) < .16)[block]*.55
        stand = roll(own-gone)+.55*slow+out*.55+.10*roll(g.normal(0, 1, n))
        if z0 < .3:
            stand = stand*.35+out
        sag = roll(gaussian_filter1d(g.normal(0, 1, n), 2., mode="wrap"))*(.28 if z0 > .3 else .05)
        tone = (.78+.22*roll(g.uniform(-1, 1, len(size))[block]))*np.interp(z0, [-1, 0, .5, 1.5, 9], [.36, .40, .62, 1., .80])
        ring(z0+.05, stand, tone*.72, sag)                 # its lower edge, in the shade of the join
        ring(z0+(z1-z0)*.90, stand-.07+.10*roll(g.normal(0, 1, n)), np.clip(tone*1.12, 0, 1.), sag*.8)
    for f, z in ((.52, 10.9), (.34, 11.6), (.16, 12.0), (0., 12.1)):       # the roof: broken plates
        w = roll(gaussian_filter1d(g.normal(0, 1, n), 1.2, mode="wrap"))
        q = R*f*(1+.05*w)
        P.append(np.stack([q*np.cos(A), q*np.sin(A), z+(.75*roll(np.repeat(g.normal(0, 1, n//4), 4)) if f else 0)*np.ones(n+1)], -1))
        dark.append(np.clip(.55+.10*w, .3, .8))
    P, c = np.array(P), np.array(dark)
    P[:, -1] = P[:, 0]
    a = lambda m: np.abs(np.arctan2(m[:, 1], m[:, 0]))
    throat.stoneface(M, P, np.clip(c, 0, 1)[..., None]*np.array([.97, 1., 1.02]), INWARD, WIDE, keep=lambda m: ~((a(m) > math.pi-.112) & (m[:, 2] < 5.0) & (m[:, 2] > -2)))
    # the floor: fine where it is walked, broad under the black water; at the lake's edge the beach breaks off in low steps
    X = np.r_[np.arange(-37.5, -14, 1.5), np.arange(-14, 39, 5.2)]
    Y = np.arange(-25.2, 25.3, 2.4)
    X, Y = np.meshgrid(X, Y)
    Zf = bed(X, Y)
    c = np.interp(Zf, [-4, -.6, .0, .12, .35, .6], [.40, .42, .45, .62, .92, 1.])*(1+.10*g.uniform(-1, 1, Zf.shape))
    throat.stoneface(M, np.stack([X, Y, Zf], -1), np.clip(c, 0, 1)[..., None]*np.ones(3), False, 4., .9, keep=lambda m: np.hypot(m[:, 0], m[:, 1]) < edge(np.arctan2(m[:, 1], m[:, 0]))+1.8)
    from lite import rock
    for i, (x, y, z, r, t) in enumerate(SHORE):
        S = rock.carve(40+i, [((0, 0, r[2]*.15), r), ((r[0]*.9, r[1]*.45, 0.), (r[0]*.7, r[1]*.7, r[2]*.7))], tris=150, worn=.30, sides=12, beds=(.26, .09, (.03, .05)), rough=.04, moss=0., depth=.5, grid=44, name="shore", mat=ROCK)
        M.add(S, (x, y, z), t, tint=.72)
    # solids: the beach follows its shape, the lake's floor is broad, the walls are leaned blocks
    for x0, x1 in ((-36, -28.5), (-28.5, -25.5), (-25.5, -22.5), (-22.5, -19), (-19, -15)):
        for y0 in range(-20, 20, 5):
            q = [(x, y) for x in (x0, x1) for y in (y0, y0+5)]
            M.hull([(x, y, float(bed(x, y))+k) for x, y in q for k in (0, -.5)])
    M.solid((10., 0, BED-.5), (52., 46., 1.))
    k = np.linspace(-math.pi, math.pi, 25)
    for i in range(24):
        if abs((k[i]+k[i+1])/2) > math.pi-.14:
            continue
        q = [(edge(b)*f*math.cos(b), edge(b)*f*math.sin(b), z) for b in k[i:i+2] for f, z in ((1.0, -4.5), (1.12, -4.5), (.94, 6.), (1.1, 6.))]
        M.hull(q)
    for s in (-1, 1):       # beside the throat's mouth
        M.hull([(x, s*y, z) for x in (-32.3, -31.5) for y in (1.8, 5.2) for z in (-1., 6.)])
    M.hull([(x, y, z) for x in (-32.3, -31.5) for y in (-2.5, 2.5) for z in (4.2, 6.)])
    return M


def stalks():
    M = mesh.Mesh()
    for n, (x, y, r) in STALKS.items():
        R = rand(f"highwater stalk below {n}")
        a, b = R.uniform(0, 6.28), R.uniform(0, 6.28)
        top = ROOF+.8 if math.hypot(x/HALF[0], y/HALF[1]) < .55 else 9.8
        P = [(x+1.5*math.cos(a), y+1.5*math.sin(a), top+1.2), (x+.9*math.cos(b), y+.9*math.sin(b), top*.62), (x, y, 0.), (x-1.1*math.cos(b), y-1.1*math.sin(b), BED*.55), (x-1.4*math.cos(a), y-1.4*math.sin(a), float(bed(x, y))-.4)]
        c = leaf.curve(P, 15)[[0, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14]]
        q = r*(1+.05*np.cos(np.arange(12)*math.pi))*np.interp(np.arange(12), [0, 1, 10, 11], [1.35, 1., 1.15, 1.7])
        col = np.interp(c[:, 2], [-4, -.2, .3, 2., 12.], [.36, .42, .62, .92, .70])[:, None]*np.array([1., .97, .90])
        leaf.tube(M, c, q, 8, col, R.random()*9)
        if abs(x) < 34:
            A = np.arange(6)*math.pi/3
            for i, j in ((3, 7), (7, 11)):
                M.hull([c[k]+np.array([math.cos(t), math.sin(t), 0])*q[k] for k in (i, j) for t in A])
    return M


def pad(M, x, y, d, how, R):
    """A young leaf on the water. A curled one shows its red under side."""
    r, n = d/2, 15 if how == "bears" else 10
    a0 = R.uniform(0, 6.28)
    c = np.array([x, y, 0.])
    if how == "rolled":       # two scrolls side by side, a bud's spear
        f = np.array([math.cos(a0), math.sin(a0), 0])
        s = np.array([-f[1], f[0], 0])
        for e in (-1, 1):
            t = np.linspace(0, 1.4*math.tau, 11)
            q = .30*d*np.linspace(1, .35, 11)*.42
            rows = []
            for k, w in ((-1., .35), (-.35, .95), (.4, .85), (1., .25)):
                rows.append([c+f*k*d*.72+s*e*(.02+q0*w*1.05-math.cos(v)*q0*w)+np.array([0, 0, .03+q0*w*.9*(1-.0)+math.sin(v-1.2)*q0*w*.9]) for v, q0 in zip(t, q)])
            P = np.array(rows)
            UV = np.stack(np.broadcast_arrays(np.linspace(0, d*.35, 4)[:, None], np.linspace(0, .5, 11)[None]), -1)
            for fl in (False, True):
                M.grid(UNDER, P, UV, .85 if fl else .7, True, flip=fl)
        return
    up = dict(bears=.17, flat=.05, half=.10)[how]
    A = a0+math.radians(9)+np.linspace(0, math.tau-math.radians(18), n+1)
    w = 1+.04*np.sin(3*A+a0)+.03*np.sin(5*A)
    F = [0., .80, 1.]
    z = [.035, .05, .06]
    P = np.array([[c+(f*r*q*math.cos(a), f*r*q*math.sin(a), h+(.012*math.sin(4*a+x) if f > .4 else 0)) for a, q in zip(A, w)] for f, h in zip(F, z)])
    tint = np.array([.92, 1., .85])*R.uniform(.75, 1.) if how != "half" else np.array([.95, .72, .60])
    M.grid(LEAF, P, np.stack(np.broadcast_arrays(np.linspace(0, max(1, round(d*1.5))*4/4., n+1)[None], np.array(F)[:, None]*r/2.2), -1), np.clip(np.array([.95, .92, 1.1])[:, None, None]*tint*np.ones((3, n+1, 1)), 0, 1), True, flip=True)
    e = P[-1]
    o = unit((e-c)*(1, 1, 0))
    curl = np.zeros(n+1) if how != "half" else np.clip(1-np.abs(np.linspace(-1, 1, n+1)-.1)/.35, 0, 1)*r*.75
    lip = e+o*(.05-curl[:, None]*.55)+Z3*(up+curl*.55)[:, None]
    foot = e+o*.02-Z3*.10
    L = np.linspace(0, math.tau*r/4, n+1)
    M.grid(LEAF, np.array([e, lip]), np.stack(np.broadcast_arrays(L[None], np.array([0, up/4+.05])[:, None]), -1), .95, True, flip=True)
    M.grid(UNDER, np.array([foot, lip+o*.03]), np.stack(np.broadcast_arrays(L[None], np.array([0, up/4+.05])[:, None]), -1), 1., True)
    M.grid(HORN, np.array([lip, lip+o*.03]), np.stack(np.broadcast_arrays(L[None], np.array([.21, .20])[:, None]), -1), .9, True, flip=True)
    if how == "bears":
        k = np.linspace(0, math.tau, 13)[:-1]
        M.hull([(x+r*1.06*math.cos(a), y+r*1.06*math.sin(a), h) for a in k for h in (-.30, .05)])


Z3 = np.array([0, 0, 1.])


def pads():
    M, R = mesh.Mesh(), rand("highwater young leaves")
    for q in PADS:
        pad(M, *q, R)
    return M


BASKET = (-28.4, -3.6, 2.35)          # the basket's rim, over the beach


def line():
    """The basket's line, down out of the dark."""
    M = mesh.Mesh()
    x, y, z = BASKET
    craft.rope(M, [(x+.02*math.sin(k), y+.015*math.cos(k*1.3), z+k) for k in np.linspace(0, 9.6, 9)], .013, ROPE, sides=4)
    return M


def cradle():
    """A child's cradle, reed and round poles, on its side in the silt. Tried first: a held one; none of the tables or packs has a cradle."""
    import home
    from sheets import fibre
    M, R = mesh.Mesh(), rand("highwater cradle")
    v0, v1 = fibre.rows()["mat"]
    A = np.linspace(-math.pi*.5, math.pi*.5, 7)
    P = np.array([[(x, .30*w*math.sin(a), .34-.30*w*math.cos(a)) for a in A] for x, w in ((-.46, .82), (0., 1.), (.46, .9))])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, .46, 3)[:, None], 1-np.linspace(v0+.01, v1-.01, 7)[None]), -1)
    for f in (False, True):
        M.grid("YsaFibre", P, UV, .62, True, flip=f)
    from stock import pole
    for x, w in ((-.47, .82), (.47, .9)):
        path = [(x, .31*w*math.sin(a), .34-.31*w*math.cos(a)) for a in np.linspace(-math.pi*.5, math.pi*.5, 7)]
        for a, b in zip(path, path[1:]):
            pole(M, a, b, .018, R, 5, .7, 1., False)
        r = [(x, .36*math.sin(a), .40-.40*math.cos(a)) for a in np.linspace(-.8, .8, 5)]
        for a, b in zip(r, r[1:]):
            pole(M, a, b, .022, R, 5, .7, 1., False)
    for s in (-1, 1):
        pole(M, (-.50, s*.30, .35), (.50, s*.30, .35), .02, R, 5, .7)
    return M


def floats():
    """Clay net floats that sank with their net, on a cord. Dressing, not a thing to take."""
    M, R = mesh.Mesh(), rand("highwater floats")
    pts = [np.array([math.cos(i*.7)*(.5+.17*i), math.sin(i*.9)*(.6+.10*i), .07]) for i in range(9)]
    for p in pts:
        r = R.uniform(.060, .082)
        M.lathe(ROCK, p-(0, 0, .07), [(.012, 0), (r, r*.7), (r*.85, r*1.6), (.02, r*2)], 5, np.array([.95, .9, 1., .8])*.9)
    craft.rope(M, craft.smooth_path([p+(0, 0, .0) for p in pts], .5), .010, ROPE, sides=4)
    for k in M.parts[ROCK]:
        k[2][:] = np.clip(k[2]*np.array([1., .62, .42]), 0, 1)
    return M


def pieces():
    import afloat
    T, D, _ = throat.inside()
    import plan
    H, HD = throat.outside(plan.ground(plan.HOLE[0]+throat.STAKE[0]+.4, plan.HOLE[1]+throat.STAKE[1]+.35)-plan.HOLE[2])
    return dict(Hole=H, HoleDark=HD, CaveThroat=T, CaveDark=D, Cavern=hollow(), CaveStalks=stalks(), CavePads=pads(), CaveLine=line(), Cradle=cradle(), Floats=floats(), **afloat.pieces())


def placed():
    """The cavern's own pieces where they stand: name, place, turn."""
    import afloat
    return [("CaveThroat", (0., 0., 0.), 0.), ("CaveDark", (0., 0., 0.), 0.), ("Cavern", (0., 0., 0.), 0.), ("CaveStalks", (0., 0., 0.), 0.), ("CavePads", (0., 0., 0.), 0.), ("CaveLine", (0., 0., 0.), 0.),
            ("FloatHouse", afloat.RAFT, 0.), ("Cradle", (4.6, -4.4, float(bed(4.6, -4.4))-.10), 2.1), ("Floats", (-2.2, -3.2, float(bed(-2.2, -3.2))), .4)]
