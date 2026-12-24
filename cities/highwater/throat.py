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
    lay(M, Q, np.repeat(dark, 17, 1)*.95, True)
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
    lay(M, O, np.clip(moss(O)*.98, 0, 1), False)
    # the lip: rolled stone between the two
    a, b = Q[0], O[0]
    out = -unit(np.gradient(way, axis=0)[0]*(1, 1, 0))
    mid = (a+b)/2+out*.20
    L = np.array([a, a*.6+mid*.4+out*.06, mid, b*.6+mid*.4+out*.05, b])
    lay(M, L, 1., False)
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
    Q, S = rings(C, r, 16, .05, seed=5)
    lay(M, Q, np.clip(.62+.35*t, 0, 1)[:, None]*np.ones((1, 17)), True)
    # the shell's last lip opens like a trumpet into the cavern, round the hole in its wall
    end = Q[-1]
    c = C[-1]
    rows = [end]
    for g, back in ((1.16, -.10), (1.45, -.05), (1.95, -.9), (2.5, -2.4)):
        q = c+(end-c)*g
        q[:, 0] = end[:, 0]+back
        q[:, 2] = np.maximum(q[:, 2], FOOT[2]-.02-1.2*(g > 1.2))
        rows.append(q)
    lay(M, np.array(rows), .9, True)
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
