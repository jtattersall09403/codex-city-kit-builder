"""The hole and the way down: stone that water has turned as it ran out, wound like a snail's shell.

    outside()   the shell half sunk in the bank, its mouth 3 m wide, a dark end 5 m in; mouth's floor middle at 0, looking south (-y)
    inside()    one and a half turns down to the cavern's beach; its frame is the cavern's (water at z 0)
"""
import math

import numpy as np

import leaf
from stock import BEACH, FIBRE, HORN, ROCK, ROPE, mesh, pole, rand, unit
from lite import craft
from lite.mesh import TILE

Z = np.array([0, 0, 1.])
FLAT = .80                     # the floor lies this share of the radius under the middle


def rings(path, rad, cols=16, wave=.05, flat=FLAT, off=0., seed=0, squash=1.):
    """Sections across a path, upright; the lower side cut flat. Returns points [r, c+1, 3], each ring's across."""
    P = np.asarray(path, float)
    T = unit(np.gradient(P, axis=0)*(1, 1, 0))
    S = np.cross(T, Z)
    g = np.random.default_rng(seed)
    A = np.linspace(0, math.tau, cols+1)-math.pi/2
    r = np.asarray(rad, float)
    k = 1+wave*np.where(np.arange(len(P)) % 2 == 1, 1., -.6)
    wob = 1+.03*np.stack([np.interp(np.linspace(0, 1, cols+1), np.linspace(0, 1, 9), np.r_[v[:-1], v[0]]) for v in g.normal(0, 1, (len(P), 9))])
    x = np.cos(A)[None]*(r*k)[:, None]*wob+np.sign(np.round(np.cos(A), 6))[None]*off
    z = np.sin(A)[None]*(r*k)[:, None]*wob*squash+np.where(np.sin(A) > -.5, off, 0)[None]
    if flat:
        z = np.maximum(z, -flat*r[:, None])
    return P[:, None]+S[:, None]*x[..., None]+Z*z[..., None], S


def lay(M, Q, col, inward, mat=ROCK, close=False):
    """Sheet on sections: metres along and round."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q.mean(1), axis=0), axis=1))]
    w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[len(Q)//2], axis=0), axis=1))]
    w *= max(1, round(w[-1]/TILE[mat]))*TILE[mat]/w[-1]
    UV = np.stack(np.broadcast_arrays(L[:, None], w[None]), -1)/TILE[mat]
    M.grid(mat, Q, UV, col, True, flip=not inward)


def floors(M, path, half, thick=.35):
    """A way's solid: blocks whose tops follow it, a wall each side, and a roof."""
    P = np.asarray(path, float)
    T = unit(np.gradient(P, axis=0)*(1, 1, 0))
    S = np.cross(T, Z)
    for i in range(len(P)-1):
        M.hull([P[j]+S[j]*s*(half[j]+.25)+Z*q for j in (i, i+1) for s in (-1, 1) for q in (0, -thick)])
        for s in (-1, 1):
            M.hull([P[j]+S[j]*s*(half[j]*k)+Z*q for j in (i, i+1) for k, q in ((1.0, -.2), (1.4, -.2), (1.12, 1.3), (1.5, 1.3), (.88, 2.2), (1.3, 2.2))])


def dark(wide):
    """A way that goes on into the dark: black, about the middle of its opening, its foot at 0, looking out along +y."""
    D = mesh.Mesh()
    D.quad(ROCK, (wide, 0, -.35), (-wide, 0, -.35), (-wide, 0, wide*1.6), (wide, 0, wide*1.6), [(0, 0), (.1, 0), (.1, .1), (0, .1)], .004)
    D.solid((0, -.15, 1.1), (2.6, .25, 2.6))
    return D


def way_down():
    """The hole's dark: where it stands, its turn, and where one stands before it. The shell's own metres."""
    P, _ = spiral(120)
    f = unit((P[-1]-P[-3])*(1, 1, 0))
    k = int(np.abs(np.linalg.norm(P-P[-1], axis=1)-1.5).argmin())
    return P[-1]-f*.02, math.atan2(-f[1], -f[0])-math.pi/2, P[k]


def way_up():
    """The cavern's dark at the throat's top, the same three."""
    P = winding(160)
    f = unit((P[3]-P[0])*(1, 1, 0))
    k = int(np.abs(np.linalg.norm(P[:90]-P[0], axis=1)-1.6).argmin())
    return P[0]+f*.02, math.atan2(f[1], f[0])-math.pi/2, P[k]


# ---------------------------------------------------------------- outside
TURN, SPAN, DROP = math.radians(118), 6.2, .75
MOUTH = 1.62                   # the mouth's radius: 3.2 m wide


def spiral(n, start=0., stop=1.):
    """The middle of the way in, on its floor: north from the mouth, turning west and down, ever tighter. 1 is where the dark begins; past it the shell goes on."""
    t = np.linspace(0, stop, 200)
    head = math.pi/2+TURN*t**1.35
    ds = SPAN*np.gradient(t)*np.clip(1-.42*np.clip(t-1, 0, 9), .35, 1)
    xy = np.cumsum(np.stack([np.cos(head), np.sin(head)], -1)*ds[:, None], 0)
    z = -DROP*np.clip(t, 0, 1)
    k = np.linspace(start, stop, n)
    P = np.stack([np.interp(k, t, xy[:, 0]), np.interp(k, t, xy[:, 1]), np.interp(k, t, z)], -1)
    return P-np.array([0, xy[0, 1], 0]), k


STAKE = (-3.1, -1.75)            # where the basket's line is tied, from the mouth's middle


HOLE = 12000                    # triangles


def outside(stake=0., land=None):
    """One rock: the whorl that stands out of the bank, great blocks left round its mouth, and the way in cut through them, all of the same beds."""
    import sculpt
    from scipy.ndimage import gaussian_filter
    from scipy.spatial import cKDTree
    M, R = mesh.Mesh(), rand("highwater hole")
    way, k = spiral(40)
    r = MOUTH*np.interp(k, [0, .14, 1.], [1.06, .92, .82])
    way2, k2 = spiral(90, 0., 2.9)
    r2 = MOUTH*np.interp(k2, [0, .12, 1., 2.9], [1.16, 1.10, .98, .26])
    up = np.interp(k2, [0, 1., 2.9], [0., .35, 1.75])
    P, ax = sculpt.grid((-8.2, -2.4, -2.4), (4.4, 7.4, 4.9), .085)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    C2 = way2+Z*(FLAT*r2+up)[:, None]
    far = np.full(x.shape, 99., "f4")
    for c, q in zip(C2[::2], r2[::2]):             # round above, and standing down into the bank below
        d = np.sqrt((x-c[0])**2+(y-c[1])**2+np.maximum(z-c[2], 0)**2)-q-.22
        far = np.minimum(far, d.astype("f4"))
    for (a, b, c), (p, q, t) in (((-2.35, .15, .5), (1.05, 1.05, 1.35)), ((-3.55, .75, .2), (.95, .85, .85)), ((2.25, .35, .4), (.95, 1.25, 1.55)), ((3.0, 1.35, .2), (.75, .9, .85)), ((-.75, .35, 3.05), (1.75, .95, .62)), ((1.15, .50, 2.75), (1.05, .8, .72)), ((-2.0, 1.9, 1.9), (1.0, 1.5, 1.0))):
        e = np.sqrt(((x-a)/p)**2+((y-b)/q)**2+((z-c)/t)**2)
        d = ((e-1)*min(p, q, t)).astype("f4")
        far = np.minimum(far, d)-.10*np.exp(-np.abs(far-d)/.18)
    own, join, _ = sculpt.beds(P, 44, thick=(.24, .62), block=(.7, 2.1), turn=.35, dip=(.10, .05), sag=.10, lost=.07, rounded=.10)
    rock = -far-.30*own-.15*join-.07*sculpt.noise(P, 46, .8, 3)+.05-np.maximum(0, -y-.50)*1.6*np.clip((z-.4)/.5, 0, 1)
    lead = np.array([(0., -q, -.05) for q in np.arange(3., .1, -.2)])       # it opens to the front, wider as it comes out
    path, wide = np.concatenate([lead, way]), np.r_[r[0]*np.linspace(1.35, 1.02, len(lead)), r]
    near, i = cKDTree(path+Z*(FLAT*wide)[:, None]).query(P, workers=-1)
    hollow = near-wide[i]-(.16*own+.07*join)+.06
    hollow = np.maximum(hollow, path[i, 2]-z-.03*own-.02*sculpt.noise(P, 47, .6, 2))
    F = gaussian_filter(sculpt.firm(np.minimum(rock, hollow).astype("f4"), .085, .34, .34), .6)
    for a in range(3):
        E = np.moveaxis(F, a, 0)
        E[0], E[-1] = -.1, -.1
    end, e = way[-1], unit((way[-1]-way[-2])*(1, 1, 0))
    keep = lambda m: m[:, 2] > -1.35             # the rock goes on behind the dark end: from the bank above one would look in
    V, T, deep, N = sculpt.skin(F, ax, HOLE, keep, agg=4)
    d, i = cKDTree(way+Z*(FLAT*r)[:, None]).query(V)
    into = np.clip((d < r[i]+.45)*k[i], 0, 1)
    tone = np.interp(deep, [0, .10, .30, .55, .85], [1.05, .98, .76, .46, .22])
    tone = tone*np.interp(into, [0, .25, .6, .85, 1.], [1., .96, .72, .40, .10])
    green = np.clip(N[:, 2]*1.3-.35+.6*sculpt.noise(V[None], 48, 1.3, 3)[0], 0, 1)*np.clip(1-into*4, 0, 1)
    damp = np.interp(V[:, 2], [-.2, .5], [.72, 1.])
    col = (tone*damp)[:, None]*(1-green[:, None]*np.array([.36, .12, .60]))
    sculpt.lay(M, V, T, col, 3.2, flat=.62)
    spots = []
    for _ in range(46):          # broken stone about its feet, none on the way in
        a, b = R.uniform(-4.4, 3.8), R.uniform(-1.7, .9)
        if abs(a) > 1.5:
            spots.append((a, b, stake*np.clip(-a/3, 0, 1)-.03, .10+abs(R.gauss(0, .14))))
    for (a, b), n_ in (((-4.7, .3), 16), ((-3.6, -.9), 10), ((4.2, .6), 14), ((2.5, -1.1), 9), ((-3.6, 3.6), 8), ((3.6, 3.2), 8), ((2.3, -1.7), 9), ((-2.4, -1.6), 9)):      # and a heap where the most has come down: large below, small above and further out
        for k_ in range(n_):
            u, v = a+R.gauss(0, .55), b+R.gauss(0, .5)
            if abs(u) > 1.75 or v > 2.5:
                spots.append((u, v, 0., R.uniform(.9, 1.5) if k_ < 3 else R.uniform(.22, .62)))
    spots += [(1.72, -1.30, 0., .95), (1.62, -1.78, 0., .80), (1.20, -2.06, 0., .62), (.62, -2.16, 0., .46), (1.98, -2.02, 0., .50), (-1.70, -1.60, 0., .85), (-1.24, -2.02, 0., .60), (-.55, -2.18, 0., .42)]       # bedded against the sill's edge, which would end in a thin lip over the grass
    if land:                     # every one lies on the bank as it is, sunk by a quarter of itself
        spots = [(a, b, min(land(a+s*.45*i, b+s*.45*j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))-.08*s, s) for a, b, _, s in spots]       # by the lowest ground under it: on a slope its lower side would stand clear
    sculpt.shards(M, spots, R, .9)
    D = dark(1.7)       # the way down: a piece of its own
    # what the solids are measured from
    way, k = spiral(10)
    r = MOUTH*np.interp(k, [0, .12, 1.], [1., .90, .80])
    Q, _ = rings(way+Z*(FLAT*r)[:, None], r, 16, .045, seed=3)
    way2, k2 = spiral(26, 0., 2.9)
    r2 = MOUTH*np.interp(k2, [0, .12, 1., 2.9], [1.06, .98, .92, .22])
    up = np.interp(k2, [0, 1., 2.9], [0., .35, 1.75])
    O, _ = rings(way2+Z*(FLAT*r2+up)[:, None], r2, 16, .055, flat=0, off=.20, seed=4)
    O[..., 2] = np.maximum(O[..., 2], (way2[:, 2]+up-1.9)[:, None])
    # the solids: the floor, the sides, a roof, and the shell behind
    floors(M, way, r*.86)
    for i in range(0, 25, 3):
        j = min(i+3, 25)
        if k2[j] <= 1.05:
            for a_, b_ in ((4, 8), (8, 12)):       # over the way in: its crown only
                M.hull(np.concatenate([Q[min(round(k2[i]*9), 9)][[a_, b_]]+Z*.05, O[i][[a_, b_]], O[j][[a_, b_]], Q[min(round(k2[j]*9), 9)][[a_, b_]]+Z*.05]))
        elif k2[i] > .8:
            M.hull(np.concatenate([O[i][::2], O[j][::2]]))
    # the crack the basket's line goes down: a stake, the line, its spare turns
    p = np.array([STAKE[0], STAKE[1], stake])
    pole(M, p+(0, 0, -.5), p+(.05, .0, 1.05), .07, R, 7)
    craft.lashing(M, p+(.04, 0, .82), (0, 0, 1.), .112, .112, 5, .014, ROPE, sides=8)
    c = p+(.85, .25, 0)                   # a little spout-hole of the same stone, the line gone down it
    path = craft.sag(p+(.09, .02, .80), c+(-.08, 0, .24), .05, 5)+[c+(-.03, 0, .12), c+(0, 0, -.1)]
    craft.rope(M, path, .013, ROPE, sides=5)
    M.lathe(ROCK, c-(0, 0, .35), [(.52, 0), (.36, .30), (.27, .50), (.20, .56), (.13, .52), (.10, .38)], 10, np.array([.8, .9, 1., 1., .45, .02]))
    M.solid((*(c+(0, 0, .02))[:2], c[2]), (.5, .5, .4))
    return M, D


# ---------------------------------------------------------------- inside
WIND, HIGH, REACH = 1.5, 7.2, 4.6       # turns, metres down, the winding's radius
FOOT = (-31.0, 0., .55)                 # the throat's foot on the beach


def winding(n):
    """The way down, on its floor, from the top to the foot: it comes out eastward."""
    a = np.linspace(0, math.tau*WIND, n)
    e = -math.pi/2-math.tau*WIND+a        # ends at the south of the winding heading east
    q = REACH*np.interp(a, [0, a[-1]], [.62, 1.])
    c = np.array([FOOT[0]-7.6, FOOT[1]+REACH])
    P = np.stack([c[0]+q*np.cos(e), c[1]+q*np.sin(e), FOOT[2]+HIGH*(1-(a/a[-1]))**1.0], -1)
    n2 = 7
    tail = np.stack([np.linspace(P[-1, 0]+1.1, FOOT[0]+.4, n2), np.full(n2, FOOT[1]), np.full(n2, FOOT[2])], -1)
    return np.concatenate([P, tail])


AT, WIDE = (0, .82, .95, 1.), (1.40, 1.60, 1.75, 1.95)       # along the way down, its half width


def inside(rock, split):
    """The part of the cavern's one hollow that is the throat, its solids and the dark at its top."""
    import cave
    import sculpt
    M = mesh.Mesh()
    way = winding(36)
    r = np.interp(np.linspace(0, 1, len(way)), AT, WIDE)
    V, T, col, drip = rock
    on = V[T].mean(1)[:, 0] < split
    low = cave.lying(V, T)
    sculpt.lay(M, V, T[on & ~low], col, 4.)
    sculpt.lay(M, V, T[on & low], col, 3., mat=BEACH)
    g, R = np.random.default_rng(12), rand("highwater throat")
    S = np.cross(unit(np.gradient(way, axis=0)*(1, 1, 0)), Z)
    spots = []
    for _ in range(120):          # what has come off the sides lies along them, the middle is trodden clear
        i = g.integers(1, len(way)-3)
        p = way[i]+S[i]*g.choice((-1, 1))*r[i]*g.uniform(.62, .98)+(way[i+1]-way[i])*g.random()
        spots.append((*p, .07+abs(g.normal(0, .11))))
    sculpt.shards(M, spots, R, .72)
    on = (way[:, 0] < FOOT[0]-1.4) | (np.arange(len(way)) < len(way)-7)          # its floor stops where it is drawn to: from there the beach carries, a step lower
    floors(M, np.concatenate([way[on], [(FOOT[0]-.95, FOOT[1], FOOT[2]-.10)]]), np.append(r[on], r[-1])*.86)
    D = dark(2.75)      # the way back up
    return M, D, way


def far():
    """The mouth and the shell for the far model: the same winding, eight sides."""
    M = mesh.Mesh()
    way, k = spiral(3)
    r = MOUTH*np.interp(k, [0, .12, 1.], [1., .90, .80])
    Q, _ = rings(way+Z*(FLAT*r)[:, None], r, 8, .045, seed=3)
    lay(M, Q, 1., True)
    way2, k2 = spiral(10, 0., 2.9)
    r2 = MOUTH*np.interp(k2, [0, .12, 1., 2.9], [1.06, .98, .92, .22])
    up = np.interp(k2, [0, 1., 2.9], [0., .35, 1.75])
    O, _ = rings(way2+Z*(FLAT*r2+up)[:, None], r2, 8, .055, flat=0, off=.20, seed=4, squash=1.)
    O[..., 2] = np.maximum(O[..., 2], (way2[:, 2]+up-1.9)[:, None])
    lay(M, O, 1., False)
    return M
