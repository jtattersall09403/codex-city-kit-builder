"""The hole and the way down: stone that water has turned as it ran out, wound like a snail's shell.

    outside()   the shell half sunk in the bank, its mouth 3 m wide, a dark end 5 m in; mouth's floor middle at 0, looking south (-y)
    inside()    one and a half turns down to the cavern's beach; its frame is the cavern's (water at z 0)
"""
import math

import numpy as np

import leaf
from stock import FIBRE, HORN, ROCK, ROPE, mesh, pole, rand, unit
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


def stoneface(M, Q, col, inward, metres=4., crease=.80, keep=None, shift=0., path=None):
    """A grid of points as broken rock: the picture laid flat on every face from the side it looks to, its beds level; a corner shades only with
    faces near its own plane, so a ledge has an edge. `keep(middles)` says which faces stay. With a `path`, a middle for every row, the picture
    runs along the passage instead, so that nothing winds round it."""
    r, c = Q.shape[:2]
    i, j = np.meshgrid(np.arange(r-1), np.arange(c-1), indexing="ij")
    k = (i*c+j).ravel()
    F = np.concatenate([np.stack([k, k+c, k+c+1], -1), np.stack([k, k+c+1, k+1], -1)])
    V = Q.reshape(-1, 3)
    C = np.broadcast_to(np.asarray(col, float) if np.ndim(col) != 2 else np.asarray(col, float)[..., None], (r, c, 3)).reshape(-1, 3)
    if not inward:
        F = F[:, ::-1]
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]])
    ok = np.linalg.norm(n, axis=1) > 1e-7
    F, n = F[ok], n[ok]
    u = unit(n)
    _, same = np.unique(np.round(V, 4), axis=0, return_inverse=True)
    same = same.reshape(-1)
    by = {}
    for a, t in enumerate(F):
        for v in t:
            by.setdefault(same[v], []).append(a)
    N = np.zeros((len(F), 3, 3))
    for a, t in enumerate(F):
        for b, v in enumerate(t):
            q = np.array(by[same[v]])
            N[a, b] = n[q[u[q] @ u[a] > crease]].sum(0)
    axis = np.abs(u*(1, 1, .92)).argmax(1)
    T = V[F]
    uv = np.empty((len(F), 3, 2))
    for a, (x, y) in enumerate(((1, 2), (0, 2), (0, 1))):
        on = axis == a
        uv[on] = np.stack([T[on][..., x], -T[on][..., y]], -1)/metres+a*.37+shift
    if path is not None:
        t = np.gradient(path, axis=0)
        t[:, 2] = 0
        t = unit(t)
        way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1))]
        side = np.stack([-t[:, 1], t[:, 0], 0*t[:, 0]], -1)
        S = np.repeat(way[:, None], c, 1).ravel()
        off = np.einsum("rcx,rx->rc", Q-path[:, None], side).ravel()
        flat = np.abs(u[:, 2]) > .80
        left = off[F].mean(1) > 0
        wall = np.stack([S[F]/metres+np.where(left, .43, 0)[:, None], -V[F][..., 2]/metres+np.where(left, .31, 0)[:, None]], -1)
        uv = np.where(flat[:, None, None], np.stack([S[F]/metres+.2, off[F]/metres+np.where(u[:, 2] > 0, .5, 0)[:, None]], -1), wall)+shift
    if keep is not None:
        on = keep(T.mean(1))
        T, uv, F, N = T[on], uv[on], F[on], N[on]
    M.tris(ROCK, T, uv, np.clip(C[F], 0, 1), unit(N))


def arch(seed, r, floor, tris, thick=1., worn=.22, crown=1.):
    """Blocks of the living rock round a way in, grown together: its way through is `r` in radius about (0, 0, floor+FLAT r), looking along x."""
    from lite import rock
    z = floor+FLAT*r
    L = []
    g = np.random.default_rng(seed)
    for a, w, t in ((-22, 1.1, 1.10), (6, 1.0, .95), (36, .95, .90), (64, 1., .80), (94, 1., 1.05), (124, 1.05, .82), (152, .95, .95), (178, 1., .92), (203, 1.15, 1.12)):
        a = math.radians(a)
        k = .62*t*thick*(1+(crown-1)*max(0, math.sin(a))**.7)
        d = r*1.02+k*.86
        L.append(((g.uniform(-.14, .14), d*math.cos(a), z+d*math.sin(a)), (k*1.25, max(k, .60*w*thick*(abs(math.sin(a))+.6)), max(k, .60*w*thick*(abs(math.cos(a))+.6)))))
    for k in (0, -1):                       # the two feet stand deep in the ground
        (x, y, h), (p, q, t) = L[k]
        L[k] = ((x, y, h-.45), (p, q, t+.55))
    low = min(c[2]-q[2] for c, q in L)
    return rock.carve(seed, L, tris=tris, worn=worn, sides=13, beds=(.42, .10, (.05, .04)), joints=[((.2, 1., .3), .5, .05, .12)], rough=.05, moss=0., depth=max(.2, -low+1.), grid=84, name="arch", mat=ROCK)


def floors(M, path, half, thick=.35):
    """A way's solid: blocks whose tops follow it, a wall each side, and a roof."""
    P = np.asarray(path, float)
    T = unit(np.gradient(P, axis=0)*(1, 1, 0))
    S = np.cross(T, Z)
    for i in range(len(P)-1):
        M.hull([P[j]+S[j]*s*(half[j]+.25)+Z*q for j in (i, i+1) for s in (-1, 1) for q in (0, -thick)])
        for s in (-1, 1):
            M.hull([P[j]+S[j]*s*(half[j]*k)+Z*q for j in (i, i+1) for k, q in ((1.0, -.2), (1.4, -.2), (1.12, 1.3), (1.5, 1.3), (.78, 2.2), (1.3, 2.2))])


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


def outside(stake=0.):
    M, R = mesh.Mesh(), rand("highwater hole")
    way, k = spiral(10)
    r = MOUTH*np.interp(k, [0, .12, 1.], [1., .90, .80])
    C = way+Z*(FLAT*r)[:, None]
    dark = np.clip(1.05-k*1.1, .02, 1)[:, None]**1.3
    Q, S = rings(C, r, 16, .045, seed=3)
    Q = beds(Q, C, r, 8, .09)
    stoneface(M, Q, (np.repeat(dark, 17, 1)*.95)[..., None]*np.ones(3), False, 3.2, path=C)
    # the shell from outside goes on past the dark, up and round to its tip
    way2, k2 = spiral(26, 0., 2.9)
    r2 = MOUTH*np.interp(k2, [0, .12, 1., 2.9], [1.06, .98, .92, .22])
    up = np.interp(k2, [0, 1., 2.9], [0., .35, 1.75])
    C2 = way2+Z*(FLAT*r2+up)[:, None]
    O, S2 = rings(C2, r2, 16, .055, flat=0, off=.20, seed=4, squash=1.)
    low = way2[:, 2]+up-1.9
    O[..., 2] = np.maximum(O[..., 2], low[:, None])
    A = np.linspace(0, math.tau, 17)-math.pi/2
    under = np.sin(A) < -.55                # its foot goes on down into the ground
    O[:, under, 2] = np.minimum(O[:, under, 2], (way2[:, 2]-1.5)[:, None])
    moss = lambda P: 1-np.clip((P[..., 2]-P[..., 2].max(1, keepdims=True)+.9)/.9, 0, 1)[..., None]*np.array([.30, .10, .48])
    stoneface(M, O, np.clip(moss(O)*.98, 0, 1), True, 3.6, .74)
    # the stone between the way in and the shell, behind the rim's blocks
    stoneface(M, np.array([O[0], (O[0]+Q[0])/2+unit(way[0]-way[1])*(1, 1, 0)*.10, Q[0]]), np.array([.9, .8, .6])[:, None, None]*np.ones((3, 17, 3)), False, 3.2)
    # its rim: blocks of the bank's own rock that the water left standing round the hole
    B = arch(31, r[0], 0., 1500, .86, crown=.55)
    M.add(B, (0., -.10, 0.), -math.pi/2, tint=np.array([1., 1., .96]))
    # the dark at the end is a piece of its own: the way down
    D = mesh.Mesh()
    end = Q[-1][:-1]
    c = end.mean(0)
    back = unit(np.gradient(way, axis=0)[-1])*.05
    for i in range(len(end)):
        q = [end[i]-back, end[(i+1) % len(end)]-back, c-back]
        if np.cross(q[1]-q[0], q[2]-q[0]) @ back > 0:
            q = q[::-1]
        D.tris(ROCK, q, [(0, 0), (.1, 0), (.05, .1)], .004)
    y = math.atan2(back[1], back[0])
    D.solid((c+back*3), (.25, 2.6, 2.6), y)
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
    craft.lashing(M, p+(.04, 0, .82), (0, 0, 1.), .112, .112, 5, .014, ROPE)
    c = p+(.85, .25, 0)                   # a little spout-hole of the same stone, the line gone down it
    path = craft.sag(p+(.09, .02, .80), c+(-.08, 0, .24), .05, 5)+[c+(-.03, 0, .12), c+(0, 0, -.1)]
    craft.rope(M, path, .013, ROPE, sides=5)
    M.lathe(ROCK, c-(0, 0, .35), [(.52, 0), (.36, .30), (.27, .50), (.20, .56), (.13, .52), (.10, .38)], 10, np.array([.8, .9, 1., 1., .45, .02]))
    M.solid((*(c+(0, 0, .02))[:2], c[2]), (.5, .5, .4))
    return M, D


# ---------------------------------------------------------------- inside
WIND, HIGH, REACH = 1.5, 7.2, 4.6       # turns, metres down, the winding's radius
FOOT = (-31.0, 0., .55)                 # the throat's foot on the beach


ARCH = 820


def beds(Q, C, r, seed, deep=.13):
    """Level beds cut into a passage's sides by the water: each stands out or back by its own amount, and blocks have gone from some."""
    g = np.random.default_rng(seed)
    at = np.cumsum(g.uniform(.34, .72, 60))
    own = g.uniform(-1, 1, 61)
    lost = np.repeat(g.uniform(0, 1, (len(Q)//3+1, 61)), 3, 0)[:len(Q)]
    z = Q[..., 2]
    b = np.searchsorted(at, z-z.min()+.1)
    k = deep*own[b]+.16*(np.take_along_axis(lost, b, 1) > .80)+g.normal(0, .055, Q.shape[:2])
    side = Q-C[:, None]
    side[..., 2] *= .35
    side = side/np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-6)
    high = np.clip((z-(C[:, 2]-FLAT*r)[:, None]-.10)/.25, 0, 1)
    out = Q+side*(np.maximum(k, -.10)*high)[..., None]
    out[:, -1] = out[:, 0]
    return out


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


def inside():
    M = mesh.Mesh()
    way = winding(36)
    n = len(way)
    t = np.linspace(0, 1, n)
    r = np.interp(t, [0, .82, .95, 1.], [1.34, 1.56, 1.72, 2.05])
    C = way+Z*(FLAT*r)[:, None]
    Q, S = rings(C, r, 16, 0., seed=5)
    Q = beds(Q, C, r, 5)
    wet = np.clip((Q[..., 2]-way[:, None, 2])/.5, 0, 1)
    stoneface(M, Q, (np.clip(.62+.35*t, 0, 1)[:, None]*(.62+.38*wet))[..., None]*np.array([.97, 1., 1.]), False, 3.2, path=C)
    # where it comes out it has broken through the wall's own beds: a rim of blocks
    end = Q[-1]
    back = [end]
    g = np.random.default_rng(8)
    for k, x in ((1.35, .02), (1.9, -.05), (2.6, -.25)):       # the wall's own face behind the blocks
        q = C[-1]+(end-C[-1])*k*(1+.05*g.normal(0, 1, (17, 1)))
        q[:, 0] = end[:, 0]+x
        q[:, 2] = np.maximum(q[:, 2], FOOT[2]-.6)
        q[-1] = q[0]
        back.append(q)
    stoneface(M, np.array(back), np.array([.8, .5, .7, .8])[:, None, None]*np.ones((4, 17, 3)), False, 3.2)
    A = arch(23, r[-1], FOOT[2], ARCH)
    M.add(A, (FOOT[0]+.30, FOOT[1], 0.))
    floors(M, way, r*.86)
    D = mesh.Mesh()       # the way back up: dark
    end, c = Q[0][:-1], C[0]
    for i in range(len(end)):
        q = [end[i], end[(i+1) % len(end)], c]
        if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) @ (way[1]-way[0]) < 0:
            q = q[::-1]
        D.tris(ROCK, q, [(0, 0), (.1, 0), (.05, .1)], .004)
    f = unit((way[1]-way[0])*(1, 1, 0))
    D.solid(c-f*.15, (.25, 2.6, 2.6), math.atan2(f[1], f[0]))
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
