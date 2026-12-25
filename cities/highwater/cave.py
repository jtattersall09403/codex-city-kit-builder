"""The water under the hollow. The cavern's own metres: the lake's surface at z 0, x east from the throat's foot, y north.

A long hollow 70 by 45 metres and 16 high from its floor to its roof. The nine stalks come down through the roof and go on into the water; young leaves float,
some old enough to bear a person; a house on a raft lies moored to a stalk.
"""
import math

import numpy as np
from shapely.geometry import Polygon

import leaf
import throat
from stock import BEACH, FLOW, HORN, LEAF, ROCK, ROPE, UNDER, mesh, rand, spin, unit
from lite import collide, craft
from lite.mesh import TILE

HALF = (35., 22.5)
ROOF, BED = 12., -4.
# the stalks, the same nine: where they meet the water, thickness
STALKS = {4: (-23., 10.5, .46), 3: (-11., 14.5, .44), 2: (2.2, 11.6, .45), 1: (16., 13.6, .47), 5: (-20.5, -11., .40), 6: (-7.5, -14.2, .39), 7: (7.2, -11.2, .46), 8: (19.5, -8., .41), 9: (27.5, 3., .43)}
# young leaves: x, y, across, how: "bears" (a rim turned up, holds a person), "flat", "rolled", "half"
PADS = [(-25.2, 2.3, 2.0, "bears"), (-22.7, 3.25, 3.2, "bears"), (-19.55, 4.45, 3.4, "bears"), (-16.5, 5.6, 3.0, "bears"), (-13.2, 5.45, 3.5, "bears"), (-9.8, 4.7, 3.4, "bears"), (-6.7, 3.9, 2.9, "bears"),
        (-18.6, 1.0, 2.2, "flat"), (-22.6, -3.6, 1.7, "flat"), (-15.0, -3.4, 2.6, "flat"), (-10.6, -5.8, 1.5, "rolled"), (-15.6, 10.6, 1.9, "flat"), (-7.4, 9.6, 1.3, "rolled"), (-3.6, -7.6, 2.4, "flat"), (3.4, -6.4, 1.2, "rolled"),
        (6.6, 6.4, 2.7, "flat"), (11.6, 1.6, 1.8, "flat"), (10.8, -4.0, 3.6, "flat"), (13.2, 8.4, 1.4, "rolled"), (19.0, 3.4, 3.0, "flat"), (22.8, -3.0, 1.3, "rolled"),
        (-3.3, 8.6, 3.0, "bears"), (2.2, 12.9, 8.0, "broad")]                 # from the porch round to the broad old leaf that has grown about the stalk behind the house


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


# blocks that have come down from the walls and the roof: x, y, foot, half sizes, turn
SHORE = [(-24.4, -6.3, -.45, (1.7, 1.0, .75), .5), (-23.9, 7.6, -.5, (1.4, 1.1, .8), 2.3), (-30.6, 6.9, .0, (1.5, 1.1, 1.05), 1.2), (-29.6, -7.0, .05, (1.2, .95, .8), .2), (-27.0, -8.9, -.2, (1.8, 1.2, 1.3), 2.6),
         (-26.4, 9.9, -.3, (1.5, 1.4, 1.1), .9), (-13.5, 17.6, -1.4, (2.3, 1.6, 1.9), .3), (-15.8, -16.4, -1.5, (2.0, 1.5, 1.9), 2.0), (3.5, 19.6, -1.5, (2.4, 1.5, 2.0), 2.9), (13.5, -17.2, -1.5, (2.2, 1.8, 2.1), 1.1), (29.4, 9.4, -1.4, (1.7, 2.2, 1.8), .4),
         (30.3, -8.2, -1.5, (1.6, 2.0, 2.1), 2.2)]
WALLS, WAY = 32500, 8500                  # triangles: the cavern, the throat
SPLIT = throat.FOOT[0]-.9                 # where the one model ends and the other begins, in the mouth between them
_rock = None


# stone that drops have laid down against the walls: angle, how high it starts, how broad; and pillars that have met the roof
DRAPES = [(2.62, 6.4, 1.5), (2.42, 4.6, 1.1), (-2.60, 5.6, 1.4), (2.02, 7.6, 1.7), (-2.05, 7.0, 1.5), (1.45, 6.4, 1.6), (-1.40, 5.2, 1.7), (.95, 7.4, 1.5), (-.90, 6.6, 1.5), (.45, 5.8, 1.7), (-.40, 7.2, 1.7), (.02, 6.6, 1.6), (3.02, 7.8, .8)]
PILLARS = [(-17.2, 16.0, .62), (-18.3, 16.9, .42), (9.2, 17.2, .72), (24.2, -12.4, .66), (-13.4, -16.6, .60), (-12.3, -17.2, .38), (28.4, 8.6, .6)]


def axis(n):
    """The middle of a stalk from the roof to the lake's bottom, and its own chances after that."""
    x, y, _ = STALKS[n]
    R = rand(f"highwater stalk below {n}")
    a, b = R.uniform(0, 6.28), R.uniform(0, 6.28)
    top = ROOF+3.6
    P = [(x+1.5*math.cos(a), y+1.5*math.sin(a), top+1.2), (x+.9*math.cos(b), y+.9*math.sin(b), top*.62), (x, y, 0.), (x-1.1*math.cos(b), y-1.1*math.sin(b), BED*.55), (x-1.4*math.cos(a), y-1.4*math.sin(a), float(bed(x, y))-.4)]
    return leaf.curve(P, 23), R


def day(n, z=13.4):
    """Where the day stands beside a stalk, up in the opening round it: on the side that looks to the middle of the lake."""
    c = axis(n)[0]
    p = c[np.abs(c[:, 2]-z).argmin(), :2]
    return p-unit(np.array([*p, 0.]))[:2]*(-.80 if n == MOSSY else .80)       # behind the house on the far side: the near side, where the basket stands, is dim


def shaft(z):
    """How wide the rock stands open round a stalk: a bell at the roof, narrower as it goes up to the day."""
    return np.interp(z, [7.2, 8.6, 10., 12., 14., 15.6], [2.75, 2.25, 1.85, 1.5, 1.35, 1.25])


def carved():
    """The cavern and the throat, one hollow cut from one bedded rock: corners, faces, tone."""
    global _rock
    if _rock is not None:
        return _rock
    import sculpt
    P, ax = sculpt.grid((-46.6, -26., -5.2), (38.4, 26., 16.0), .2)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a = np.arctan2(y, x)
    R = edge(a).astype("f4")
    zs, f = np.array([-6, 0, 2.4, 4.6, 6.8, 8.8, 10.3, 11.2, 11.9, 12.4, 13.2]), np.array([1.0, 1.0, .985, .965, .915, .82, .67, .48, .26, .05, -.25])
    big = sculpt.noise(P, 5, 14., 2)
    q = z+1.1*big
    far = np.hypot(x, y)-R*np.interp(q, zs, f).astype("f4")*(1+.05*big)
    slope = R*np.interp(q, (zs[1:]+zs[:-1])/2, np.diff(f)/np.diff(zs)).astype("f4")
    far = far/np.sqrt(1+slope**2)
    own, join, under = sculpt.beds(P, 21, thick=(.45, 1.7), block=(3.2, 9.5), rounded=.22, whole=.62)
    ease = lambda v: np.clip(v, 0, 1)**2*(3-2*np.clip(v, 0, 1))
    high = np.interp(z, [.0, 2.5, 7.], [.75, 1.15, 1.7]).astype("f4")
    F = far-high*own-.42*join*np.clip(.3+own, 0, 1)-.16*sculpt.noise(P, 9, 1.6, 3)+.35
    # what the drops have laid down, over the beds: smooth, fluted, in tiers
    laid = np.full(x.shape, -9., "f4")
    for i, (w, top, r0) in enumerate(DRAPES):
        q0 = float(edge(w))*.985
        cx, cy = q0*math.cos(w), q0*math.sin(w)
        b = np.s_[tuple(slice(max(0, int((c-3.6-l[0])/.2)), int((c+3.6-l[0])/.2)) for c, l in zip((cx, cy), ax[:2]))]
        X, Y, H = x[b], y[b], z[b]
        s = np.clip((top-H)/(top+1.5), 0, 1)
        tier = 1-((H*(.42+.08*(i % 3))+.16*np.sin(X*1.7+Y*1.3)+i*.37) % 1)          # each tier swells as it comes down and is cut under
        t = np.arctan2(Y-cy, X-cx)
        n = 4+i % 3
        rr = r0*(.28+.56*s**.7+.26*tier*(.35+s))*(1+.10*np.abs(np.sin(n*t+i+.12*np.sin(H*.7))))
        laid[b] = np.maximum(laid[b], (rr-np.sqrt((X-cx)**2+(Y-cy)**2+np.maximum(H-top, 0)**2*2.2)).astype("f4"))
    for i, (cx, cy, r0) in enumerate(PILLARS):
        b = np.s_[tuple(slice(max(0, int((c-3.-l[0])/.2)), int((c+3.-l[0])/.2)) for c, l in zip((cx, cy), ax[:2]))]
        X, Y, H = x[b]-cx-.12*np.sin(z[b]*.9+i), y[b]-cy-.12*np.cos(z[b]*.7), z[b]
        k = np.abs(H-4.6)/5.4
        rr = r0*(.62+1.0*np.clip(k, 0, 1.2)**2.2+.16*np.abs(np.sin(H*1.9+i))**.6)*(1+.10*np.abs(np.sin(3*np.arctan2(Y, X)+i)))
        laid[b] = np.maximum(laid[b], (rr-np.hypot(X, Y)).astype("f4"))
    m = np.clip(.5+.5*(laid-F)/.25, 0, 1)
    F = F*(1-m)+laid*m+.25*m*(1-m)
    # the day comes in round every stalk
    for n in STALKS:
        c = axis(n)[0]
        o = np.argsort(c[:, 2])
        hi = z > 7.0
        zz = z[hi]
        u = x[hi]-np.interp(zz, c[o, 2], c[o, 0]).astype("f4"), y[hi]-np.interp(zz, c[o, 2], c[o, 1]).astype("f4")
        t = np.arctan2(u[1], u[0])
        rr = shaft(zz)*(1+.10*np.sin(2*t+n)+.07*np.sin(5*t+2*n))
        F[hi] = np.minimum(F[hi], np.maximum(np.hypot(*u)-rr-.42*own[hi]-.12*join[hi]+.2, zz-15.4).astype("f4"))
    land = bed(x, y).astype("f4")
    crag = np.interp(np.hypot(x, y)/R, [.80, .97], [0., 1.]).astype("f4")
    step = (.10*own+.05*join)*(1-.5*ease((land-.2)/.3))                 # the floor's own low steps; the beach is shingle over them
    F = np.maximum(F, land-step-z-.05*sculpt.noise(P, 12, 1.1, 2)-.25*crag*own)
    # the throat, cut by the same water through the same beds
    way = throat.winding(90)
    t = np.linspace(0, 1, len(way))
    rad = np.interp(t, throat.AT, throat.WIDE)
    e = unit((way[1]-way[0])*(1, 1, 0))
    way, rad = np.concatenate([[way[0]-e*1.0], way, [way[-1]+(1.4, 0, 0)]]), np.r_[rad[0], rad, rad[-1]+.25]
    from scipy.spatial import cKDTree
    box = (x < -27.) & (y > -5.) & (y < 14.)
    Q = P[box]
    d, i = cKDTree((way+Z3*(throat.FLAT*rad)[:, None])*(1, 1, 1.0)).query(Q, workers=-1)
    floor = way[i, 2]
    hollow_ = d-rad[i]-(.34*own+.16*join)[box]-.10*sculpt.noise(Q, 15, .9, 2)+.10
    hollow_ = np.maximum(hollow_, floor-Q[:, 2]-.05*own[box]-.03*sculpt.noise(Q, 16, .8, 2))
    G = F[box]
    F[box] = np.minimum(G, hollow_)
    from scipy.ndimage import gaussian_filter
    F = gaussian_filter(sculpt.firm(F, .2, .55), .55)
    for i in range(3):
        E = np.moveaxis(F, i, 0)
        E[0], E[-1] = .2, .2
    c = way[1]
    keep = lambda m: ~(((m-c) @ e < 0) & (np.linalg.norm(m-c-(0, 0, 1.2), axis=1) < 3.2) & (m[:, 2] > c[2]-1.2))
    V, T, deep, N = sculpt.skin(F, ax, WALLS+WAY, keep)
    tone = np.interp(deep, [0, .10, .30, .55, .85], [1.14, 1., .74, .46, .20])*np.interp(N[:, 2], [-1, -.3, .3, .9], [.66, .82, 1., 1.16])
    tone = tone*(1+.10*sculpt.noise(V[None], 31, 2.4, 2)[0])
    zz = V[:, 2]
    inner = V[:, 0] < SPLIT
    k = np.interp(zz, [-4.5, -.5, .02, .22, .50, .95, 1.5, 2.6, 3.0, 3.5, 9., 12., 15.], [.80, .72, .30, .36, .66, 1.18, .92, .90, 1.12, .92, .90, .78, 1.])        # dark and wet over the water, then the pale lines of the old levels
    k = np.where((V[:, 0] < -24.5) & (np.abs(V[:, 1]) < 9) & (zz > .3), np.maximum(k, .92), k)
    foot = np.interp(cKDTree(way[:, :2]).query(V[:, :2])[0], [0, 1.], [.80, 1.])
    col = (tone*np.where(inner, .92*foot, k))[:, None]*np.array([.98, 1., 1.0])
    ochre = np.clip(sculpt.noise(V[None], 33, 5., 2)[0]*1.6-.35, 0, 1)[:, None]*np.clip(N[:, 2:]*-1+.9, 0, 1)
    col = col*(1-ochre*np.array([.0, .16, .34]))
    from scipy.ndimage import map_coordinates
    dripped = map_coordinates(laid, ((V[T].mean(1)-[a[0] for a in ax])/.2).T, order=1, mode="nearest") > -.10
    for n in STALKS:                                                # green where the day falls in
        c = axis(n)[0]
        d = np.linalg.norm(V[:, None, :2]-c[None, ::3, :2], axis=2).min(1)
        g = np.interp(d, [2.4, 4.4], [1, 0])*np.interp(V[:, 2], [7.5, 9.5], [0, 1])
        col = col*(1+g[:, None]*np.array([.10, .22, -.16]))
    _rock = V, T, col, dripped
    return _rock


def lying(V, T):
    """Which faces are floor: what has settled out of the water lies on them."""
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    m = V[T].mean(1)
    return (n[:, 2] > .80*np.linalg.norm(n, axis=1)) & ((m[:, 2] < 1.05) | (m[:, 0] < SPLIT-.5))


def hollow():
    import sculpt
    M = mesh.Mesh()
    V, T, col, drip = carved()
    on = V[T].mean(1)[:, 0] >= SPLIT
    low = lying(V, T)
    sculpt.lay(M, V, T[on & ~drip & ~low], col, 4.)
    sculpt.lay(M, V, T[on & ~drip & low], col, 3., mat=BEACH)
    sculpt.lay(M, V, T[on & drip], np.clip(col*1.12, 0, 1), 2.5, mat=FLOW)
    return solid(M)


def stones():
    """What has come down: great blocks, and broken stone thick at the walls' foot."""
    import sculpt
    from lite import rock
    M, R = mesh.Mesh(), rand("highwater cavern")
    for i, (x, y, z, r, t) in enumerate(SHORE):
        big = max(r) > 1.45
        k = np.linspace(0, math.tau, 13)[:-1]              # a block stands on the floor, wherever that lies under it: a swimmer sees its foot
        foot = max(.6, z-min(float(bed(x+max(r)*f*math.cos(a), y+max(r)*f*math.sin(a))) for a in k for f in (.5, 1.1))+.3)
        under = [((0, 0, -foot*.60), (r[0]*1.10, r[1]*1.12, foot*.64))] if foot > .9 else []
        S = rock.carve(60+i, [((0, 0, r[2]*.15), r), ((r[0]*.95, r[1]*.45, -.1), (r[0]*.62, r[1]*.66, r[2]*.62)), ((-r[0]*.8, -r[1]*.75, -.15), (r[0]*.45, r[1]*.5, r[2]*.45)), *under], tris=600 if foot > 1.8 else 430 if big else 330, worn=.13, sides=11, beds=(.42, .16, (.05, .09)), joints=[((1., .3, .1), .1, .05, .16)], rough=.05, moss=0., depth=foot if under else .6, grid=64, name="fallen", mat=ROCK)
        M.add(S, (x, y, z), t, tint=.80 if z > -.6 else .72)
        q = np.concatenate([r_[0] for rows in S.parts.values() for r_ in rows]).reshape(-1, 3)
        w = np.array([(a*math.cos(t), a*math.sin(t), b) for a, b in ((1, 0), (.8, .6), (.35, .94), (.8, -.6)) for t in np.arange(10)*math.pi/5])
        q = q[np.unique((q @ w.T).argmax(0))]
        M.hull((q.mean(0)+(q-q.mean(0))*(.94, .94, 1)) @ spin(t).T+(x, y, z))          # solid as it was cut
    # broken stone at the walls' foot, thick by the wall and thin away from it, none on the way
    spots = []
    while len(spots) < 230:
        a = R.uniform(-math.pi, math.pi)
        q = float(edge(a))
        x, y = [(q-abs(R.gauss(0, 1.5))-.2)*f(a) for f in (math.cos, math.sin)]
        if x > -21 or abs(y) < 2.6 or float(bed(x, y)) < -.35:
            continue
        spots.append((x, y, float(bed(x, y)), min(1.0, .18+abs(R.gauss(0, .26)))))
    for x, y, z, r, t in SHORE[:6]:
        for _ in range(9):
            a, d = R.uniform(0, 6.28), R.uniform(1.0, 1.7)
            u, v = x+r[0]*d*math.cos(a), y+r[1]*d*math.sin(a)
            if abs(v) > 2.6:
                spots.append((u, v, float(bed(u, v)), R.uniform(.18, .62)))
    V, T, *_ = carved()                      # each lies on the rock as it was cut
    from scipy.spatial import cKDTree
    V = V[(V[:, 2] < 1.9) & (V[:, 0] < -12)]
    near = cKDTree(V[:, :2])
    spots = [(x, y, float(np.median(V[near.query((x, y), k=4)[1], 2])), s) for x, y, _, s in spots]
    sculpt.shards(M, spots, R, .82)
    return M


def icicles():
    """What hangs from the roof, in families, each a long drop of stone; and what has grown up to meet it on the beach."""
    M, R = mesh.Mesh(), rand("highwater dripstone")
    V, T, *_ = carved()
    from scipy.spatial import cKDTree
    n = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]])
    m = V[T].mean(1)
    n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    roof = m[(n[:, 2] < -.45) & (m[:, 2] > 5.2) & (m[:, 2] < 13.) & (m[:, 0] > SPLIT+2)]
    near = cKDTree(roof[:, :2])
    seeds = []
    for k in STALKS:                         # about the mouths the day comes in by, where the water comes in too
        c = axis(k)[0]
        p = c[np.abs(c[:, 2]-10.).argmin()]
        for _ in range(2):
            a = R.uniform(0, 6.28)
            seeds.append((p[0]+3.1*math.cos(a), p[1]+3.1*math.sin(a), 1.))
    for w, top, r0 in DRAPES:
        seeds.append((float(edge(w))*.84*math.cos(w), float(edge(w))*.84*math.sin(w), .8))
    for _ in range(9):
        a, f = R.uniform(0, 6.28), R.uniform(.2, .8)
        seeds.append((float(edge(a))*f*math.cos(a), float(edge(a))*f*math.sin(a), 1.1))

    def drop(p, L, r, up=1, sides=6):
        t = np.array([0, .10, .28, .55, .82, 1.])
        q = np.array([1.7, 1.0, .74, .50, .27, .05])*r*(1+np.array([R.uniform(-.14, .14) for _ in t]))
        A = np.linspace(0, math.tau, sides+1)
        bend = np.array([R.uniform(-.05, .05), R.uniform(-.05, .05), 0])*L
        P = np.array([[p+bend*k*k+np.array([math.cos(a)*w*(1+.16*(i % 2)), math.sin(a)*w*(1+.16*(i % 2)), -up*k*L]) for i, a in enumerate(A)] for k, w in zip(t, q)])
        P[:, -1] = P[:, 0]
        u = R.random()
        UV = np.stack(np.broadcast_arrays(u+np.linspace(0, .22 if r < .2 else .45, sides+1)[None], u+up*t[:, None]*L/2.5), -1)
        M.grid(FLOW, P, UV, np.array([.45, .66, .82, .92, 1., 1.05])[:, None, None]*np.ones((6, sides+1, 3))*R.uniform(.8, 1.), True, flip=up > 0)
    for x, y, k in seeds:
        for i in range(R.randrange(3, 6)):
            u, v = x+R.gauss(0, .55), y+R.gauss(0, .55)
            d, j = near.query((u, v), k=3)
            if d[0] > 1. or min(math.hypot(u-c[0], v-c[1]) for c in (axis(n)[0][6] for n in STALKS)) < .9:
                continue
            z = float(roof[j, 2].max())
            L = k*min(3.4, R.uniform(.5, 1.5)*(1.7 if i == 0 else .8))
            drop(np.array([u, v, z+.25]), L+.25, .055+.075*L)
    for x, y, h in ((-27.9, 6.1, 1.5), (-27.2, 6.6, .8), (-28.6, 6.7, .55), (-26.7, -7.0, 1.2), (-27.4, -7.5, .6), (-29.7, 4.9, .7)):
        drop(np.array([x, y, float(bed(x, y))-.15]), h, .10+.13*h, -1, 9)
    return M


# weed that lights itself, on the bottom: x, y, how many stems. The light is the game's; its spots go with the room
WEED = [(-23.2, -3.4, 9), (-13.6, 1.4, 8), (-3.4, -4.6, 8), (5.4, -3.6, 10), (8.8, .6, 7), (14.6, 5.2, 7), (-12.2, -8.4, 6), (-18.6, 7.6, 7), (20.4, -1.2, 6)]


def weed():
    """Ribbon weed in clumps, each blade drawn up through the water and turned on itself."""
    M, R = mesh.Mesh(), rand("highwater weed")
    for x, y, n in WEED:
        for _ in range(n):
            a, d = R.uniform(0, 6.28), abs(R.gauss(0, .55))
            u, v = x+d*math.cos(a), y+d*math.sin(a)
            z = float(bed(u, v))-.05
            L = min(R.uniform(.7, 2.1), -.35-z)
            if L < .3:
                continue
            w, t0, tw = R.uniform(.05, .10), R.uniform(0, 6.28), R.uniform(-2.2, 2.2)
            s = np.linspace(0, 1, 7)
            c = np.stack([u+.16*L*np.sin(s*4+t0)*s, v+.16*L*np.cos(s*3.4+t0)*s, z+s*L], -1)
            k = np.sin(np.clip(s*.92+.08, 0, 1)*math.pi)**.55*w
            o = np.stack([np.cos(t0+tw*s), np.sin(t0+tw*s), 0*s], -1)
            P = np.stack([c-o*k[:, None], c+o*k[:, None]], 1)
            UV = np.stack(np.broadcast_arrays(np.array([.02, .10])[None]+R.random(), (s*L/1.3)[:, None]), -1)
            C = np.interp(s, [0, .4, 1], [.30, .75, 1.])[:, None, None]*np.array([.42, 1., .92])
            for f in (False, True):
                M.grid(LEAF, P, UV, np.broadcast_to(C, (7, 2, 3)), True, flip=f)
    return M


def drawn(M):
    """Every triangle of a mesh."""
    return np.concatenate([r[0] for rows in M.parts.values() for r in rows])


def solid(M):
    # solids: the beach and the lake's floor are carried as they are drawn, the walls are leaned blocks
    T = drawn(M)
    c = T.mean(1)
    f = np.hypot(c[:, 0], c[:, 1])/edge(np.arctan2(c[:, 1], c[:, 0]))
    dry = c[:, 0] < -23
    collide.underfoot(M, T[(f < 1.03) & dry], below=1., skin=.12, thick=.5, least=1.5)
    for near in (False, True):          # nobody walks here but on the bottom, under the water; the walls' foot is steep and takes smaller blocks
        collide.underfoot(M, T[(f < 1.) & ((f > .86) == near) & ~dry], below=1., skin=.25, thick=.5, least=1.25 if near else 3., pitch=.25)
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
        c, R = axis(n)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        q = r*(1+np.array([.055*R.uniform(-1, 1)*(1 if i % 2 else -1) for i in range(23)]))*(1+.55*np.exp(-d/.7)+1.0*np.exp(-(d[-1]-d)/.6))
        col = np.interp(c[:, 2], [-4, -.2, .02, .35, .6, 2., 9., 12.], [.75, .70, .44, .60, 1., .95, .95, 1.05])[:, None]*np.array([1., .97, .90])
        leaf.stem(M, c, q, R, 14, col, foot=.3, crown=.2)
        roots(M, n, c, q, R)
        if abs(x) < 34:
            A = np.arange(6)*math.pi/3
            for i, j in ((9, 14), (14, 16), (16, 19), (19, 22)):
                M.hull([c[k]+np.array([math.cos(t), math.sin(t), 0])*q[k] for k in (i, j) for t in A])
    return M


def roots(M, n, c, q, R):
    """What a stalk has put out below: props that leave it over the water and go down into it, and under the roof cords that have felt along the stone and hang."""
    at = lambda z: (np.array([np.interp(-z, -c[::1, 2], c[:, k]) for k in range(2)]+[z]), float(np.interp(-z, -c[:, 2], q)))
    a0 = R.uniform(0, 6.28)
    for i in range(0 if n == MOSSY else R.randrange(3, 6)):          # none through the leaf that has grown about it
        a, z, far = a0+i*2.4+R.uniform(-.4, .4), R.uniform(.7, 2.3), R.uniform(.9, 2.0)
        o = np.array([math.cos(a), math.sin(a), 0])
        p, r = at(z)
        r_ = R.uniform(.07, .13)
        P = leaf.curve([p+o*r*.55+Z3*.25, p+o*(r+.18)+Z3*.10, p+o*(r+far*.62)-Z3*z*.45, p+o*(r+far)-Z3*(z+.1), p+o*(r+far*1.12)-Z3*(z+1.3)], 9)
        k = np.linspace(0, 1, 9)
        leaf.stem(M, P, r_*np.interp(k, [0, .15, .6, 1.], [1.7, 1.05, .85, .6]), R, 6, np.interp(P[:, 2], [-1., -.05, .05, .45, 1.2], [.6, .5, .42, .7, .95])[:, None]*np.array([1., .95, .84]), flutes=3)
    for i in range(R.randrange(4, 7)):
        a = R.uniform(0, 6.28)
        o = np.array([math.cos(a), math.sin(a), 0])
        p, r = at(10.6)
        L, d = R.uniform(1.6, 4.6), R.uniform(.25, .9)
        P = leaf.curve([p+o*r*.6+Z3*.6, p+o*(r+d)+Z3*.1, p+o*(r+d*1.2)-Z3*L*.5, p+o*(r+d*R.uniform(.9, 1.5))-Z3*L], 8)
        leaf.stem(M, P, .055*np.r_[np.linspace(1.5, .40, 7), .03], R, 4, np.linspace(.75, 1., 8)[:, None]*np.array([.86, .80, .62]), flutes=2)


Z3 = np.array([0, 0, 1.])


def pad(M, x, y, d, how, R):
    """A young leaf on the water, each grown its own way: its notch bent, its rim rolled, uneven and thick, one lobe lifted or turned over. A curled one shows its red under side."""
    r = d/2
    a0 = R.uniform(0, 6.28)
    c = np.array([x, y, 0.])
    if how == "rolled":       # two scrolls side by side, a bud's spear
        f = np.array([math.cos(a0), math.sin(a0), 0])
        s = np.array([-f[1], f[0], 0])
        bow = R.uniform(-.12, .12)
        for e in (-1, 1):
            t = np.linspace(0, 1.55*math.tau, 21)
            q = .126*d*np.linspace(1, .30, 21)*R.uniform(.88, 1.12)
            rows = []
            for k in np.linspace(-1, 1, 9):
                w = (1-abs(k)**2.6)**.6*(1-.18*k)+.10
                lift = .05*d*max(0, k)**2
                rows.append([c+f*k*d*.74+s*(bow*d*k*k+e*(.012+q0*w*1.05-math.cos(v)*q0*w))+Z3*(.02+lift+q0*w*.9+math.sin(v-1.2)*q0*w*.92+.012*math.sin(k*9+v)) for v, q0 in zip(t, q)])
            P = np.array(rows)
            UV = np.stack(np.broadcast_arrays(np.linspace(0, d*.35, 9)[:, None], np.linspace(0, .5, 21)[None]), -1)
            C = np.broadcast_to(np.linspace(1., .45, 21)[None, :, None], (9, 21, 3))
            for fl in (False, True):
                M.grid(UNDER, P, UV, C*(.95 if fl else .8), True, flip=fl)
        return
    broad = how == "broad"
    walk = broad or how == "bears"
    n = 72 if broad else 44 if walk else 34
    up = dict(bears=.17, broad=.10, flat=.07, half=.11)[how]*R.uniform(.85, 1.2)
    F = np.array([0., .16, .34, .52, .70, .84, .95, 1.])
    gap = math.radians(R.uniform(7, 15))
    bend, deep = R.uniform(-.34, .34), R.uniform(.22, .40)           # the notch swings to one side as it goes in, and stops short of the middle
    g = lambda q: gap*np.clip((q-deep)/(1-deep), 0, 1)**R.choice((.7, 1.1))+.004
    wob = [(k, R.uniform(-1, 1)*.055/k**.45, R.uniform(0, 6.28)) for k in (2, 3, 4, 6, 9)]
    s = np.linspace(0, 1, n+1)
    f, t = np.meshgrid(F, s, indexing="ij")
    A = a0+bend*(1-f)**1.5+g(f)+(math.tau-2*g(f))*t
    lobe = 1-.16*np.exp(-(np.minimum(t, 1-t)/.035)**2)               # the two corners beside the notch are round
    q = f*r*(1+sum(m*np.cos(k*(A-a0)+p) for k, m, p in wob)*np.clip(f*1.4, 0, 1))*np.where(f > .3, 1-(1-lobe)*np.clip((f-.3)/.5, 0, 1), 1)
    ribs = np.abs(((t*(12 if walk else 10)) % 1)-.5)*2               # the skin sinks at each rib
    z = .030+.028*f*f+(.016*ribs-.008)*np.clip(f*3, 0, 1)*(1.-.4*f)+.010*np.sin(3*A+x)*f
    P = np.stack([x+q*np.cos(A), y+q*np.sin(A), z], -1)
    o = np.stack([np.cos(A[-1]), np.sin(A[-1]), 0*A[-1]], -1)
    side = np.roll(P[-1], -1, 0)-np.roll(P[-1], 1, 0)
    side[0], side[-1] = P[-1][1]-P[-1][0], P[-1][-1]-P[-1][-2]
    o = unit(.4*o+.6*unit(np.cross(side, Z3)))
    h = up*(1+.28*np.sin(5*A[-1]+a0)+.16*np.sin(11*A[-1]))*np.clip(np.minimum(t[-1], 1-t[-1])/.05, .12, 1)
    h, e = h[:, None], P[-1]
    lip = .018+.012*r
    rim = [e, e+o*.030+Z3*h*.35, e+o*(.030+.10*h)+Z3*h*.80, e+o*(.034+.35*h)+Z3*h, e+o*(.034+.35*h+lip)+Z3*(h*.99), e+o*(.040+.35*h+lip*1.5)+Z3*h*.78, e+o*.050+Z3*h*.25, e-o*.05-Z3*.14]
    low = np.concatenate([P[:-1]-Z3*.06, (P[-1]-o*.05-Z3*.14)[None]])
    fold = None
    if how == "half" or (R.random() < .3 and not broad):                             # one lobe has turned over on itself, or only lifts
        w = a0+R.uniform(1.6, 4.6)
        v, s0, rho = np.array([math.cos(w), math.sin(w), 0]), r*R.uniform(.30, .42) if how == "half" else r*.62, r*(.17 if how == "half" else .95)
        most = 3.0 if how == "half" else .42

        def fold(Q):
            u = (Q-c) @ v-s0
            a = np.clip(u/rho, 0, most)
            on = (u > 0)[..., None]
            base = Q-v*u[..., None]-Z3*Q[..., 2:]
            far = np.clip(u-rho*most, 0, None)
            m = v*(rho*np.sin(a)+far*np.cos(a))[..., None]+Z3*(rho*(1-np.cos(a))+far*np.sin(a))[..., None]
            nrm = -v*np.sin(a)[..., None]+Z3*np.cos(a)[..., None]
            return np.where(on, base+m+nrm*Q[..., 2:], Q)
    move = fold or (lambda Q: Q)
    youth = R.uniform(0, 1) if how != "half" else 1.2                 # the youngest are still red
    tint = np.array([.92, 1., .84])*(1-youth*np.array([-.10, .30, .16]))*R.uniform(.80, 1.)
    if how == "flat" and R.random() < .4:                            # an old one, gone brown, the water already over part of it
        tint = np.array([1., .62, .36])*R.uniform(.5, .8)
        P[..., 2] -= .05*(1+np.cos(A-a0-2.))*f
        low[:-1, :, 2] = np.minimum(low[:-1, :, 2], P[:-1, :, 2]-.04)
    K = 12 if walk else 10
    sheet, slip = R.randrange(4)/4, R.random()
    UV = np.stack([sheet+t*K/4, slip+f*r/4*1.5], -1)
    C = tint*(.80+.20*ribs[..., None])*np.interp(f, [0, .12, .8, 1.], [1.15, .98, .95, 1.10])[..., None]
    M.grid(LEAF, move(P), UV, np.clip(C, 0, 1), True, flip=True)
    rim = move(np.array(rim))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
    v1 = slip+(r*1.5+np.array([0, .35, .8, 1.])[:, None]*h[None, :, 0])/4
    M.grid(LEAF, rim[:4], np.stack(np.broadcast_arrays((sheet+t[-1]*K/4)[None], v1), -1), np.clip(tint*np.array([.82, .95, 1.1, 1.2])[:, None, None]*np.ones((4, n+1, 1)), 0, 1), True, flip=True)
    a, b = .20, .27
    M.grid(HORN, rim[3:5], np.stack(np.broadcast_arrays(L[None]/3, np.array([a, b])[:, None]), -1), .95, True, flip=True)
    wet = np.array([1.05, .95, .80, .45])[:, None, None]*np.ones((4, n+1, 3))
    M.grid(UNDER, rim[4:], np.stack(np.broadcast_arrays(L[None]/3+slip, np.array([0, .03, .09, .17])[:, None]), -1), np.clip(wet, 0, 1), True, flip=True)
    # the under side: every leaf has one, for he swims beneath them. The broad one's ribs stand out, thick by the stalk
    rows = slice(None) if fold or broad else [0, 4, 7]
    if not fold:
        low[:-1, :, 2] = np.minimum(low[:-1, :, 2], -.05)               # under the water all over, or the surface would show through it in patches like a mirror
    tone = .9
    if broad:
        thick = np.clip(1-1.6*ribs, 0, 1)*np.clip(f*6, 0, 1)*np.interp(f, [.16, .95, 1.], [1., .35, 0.])
        low = low-Z3*(.24*thick)[..., None]
        tone = (.92-.42*thick)[..., None]*np.ones(3)
    M.grid(UNDER, move(low)[rows], (np.stack([f*r*np.cos(A)/3, f*r*np.sin(A)/3], -1)+slip)[rows], tone, True)
    for b in (0, -1):                                                # the cut edges of the notch, a finger thick
        E = np.stack([move(P)[1:, b], move(np.concatenate([P[1:-1, b]-Z3*.10, (P[-1, b]-Z3*.13)[None]]))])
        M.grid(HORN, E, np.stack(np.broadcast_arrays(np.linspace(0, r/3, E.shape[1])[None], np.array([.21, .28])[:, None]), -1), .8, True, flip=b == 0)
    if walk:
        out = P[-1]+(P[-1]-(x, y, 0))*.04
        way = Polygon(np.concatenate([out[::4], P[::-1, -1], P[:, 0]])[:, :2]).buffer(0)          # the notch is open water: no foot is carried there
        collide.slab(M, way, lambda u, v: np.full(len(u), .05), .18, slack=.95)


def pads():
    M, R = mesh.Mesh(), rand("highwater young leaves")
    for q in PADS:
        pad(M, *q, rand("highwater broad leaf 3") if q[3] == "broad" else R)
    x, y, r = *by_stalk(0, 0, .05)[:2], STALKS[MOSSY][2]          # the broad leaf's skin has healed about the stalk in a thick collar
    x -= r
    A = np.linspace(0, math.tau, 41)
    climb = .10+.05*np.sin(3*A+1.)+.035*np.sin(7*A)+.02*np.sin(13*A+2.)            # the leaf's own skin, drawn up the stalk in uneven tongues, its lip dried brown
    out = np.array([.52, .30, .13, .035, -.03])[:, None]+np.array([.05, .04, .02, .0, .0])[:, None]*np.sin(5*A)
    z = np.array([.030, .055, .10, 0., 0.])[:, None]+np.array([0., 0., 0., 1., .82])[:, None]*(.10+climb)
    Q = np.stack([x+(r+out)*np.cos(A), y+(r+out)*np.sin(A), z], -1)
    M.grid(LEAF, Q, np.stack([np.broadcast_to(A*r/4, z.shape), np.broadcast_to(np.array([.0, .06, .11, .19, .21])[:, None], z.shape)], -1), np.array([[.72, .50, .50], [.70, .48, .46], [.62, .42, .36], [.56, .36, .24], [.30, .20, .14]])[:, None]*np.ones((5, 41, 3)), True)
    for i, (x, y) in enumerate(((-24.6, .7), (-21.2, 6.0), (-17.4, 3.0), (-14.6, 8.3), (-11.7, 2.7), (-8.0, 1.5), (4.8, 8.6), (12.6, -.4), (-19.6, -2.2), (-12.9, -1.4))):       # buds on their stems, one or two at a place, the largest about to open
        for _ in range(R.randrange(1, 4)):
            u, v, h, a = x+R.gauss(0, .45), y+R.gauss(0, .45), R.uniform(.25, .95), R.uniform(0, 6.28)
            o = np.array([math.cos(a), math.sin(a), 0])
            P = leaf.curve([(u, v, -1.4), np.array([u, v, -.1])+o*.05, np.array([u, v, h*.7])+o*.14, np.array([u, v, h])+o*.30], 7)
            leaf.stem(M, P, np.linspace(.030, .020, 7), R, 4, np.array([.62, .78, .50])*np.ones((7, 1)), flutes=2)
            e, big = unit(P[-1]-P[-2]), R.uniform(.12, .24)
            t = np.array([0, .12, .35, .62, .85, 1.])
            leaf.stem(M, P[-1]+e*big*2.3*t[:, None], big*np.array([.16, .34, .46, .36, .17, .02]), R, 10, np.array([[.5, .7, .42], [.6, .66, .42], [.95, .56, .46], [1., .52, .48], [1., .58, .52], [.8, .5, .4]]), flutes=5)
    return M


MOSSY = 2                             # the stalk the living moss hangs from: the house is moored to it
CUTTER, SATCHEL = (50., 1.55), (230., 1.05)          # on the broad leaf, degrees round the stalk and metres from its skin: where the moss-cutter sits looking out, and his satchel with the stalk between


def by_stalk(deg, off, z, n=MOSSY):
    """A point beside the mossy stalk: off metres from its skin."""
    c, _ = axis(n)
    o = np.argsort(c[:, 2])
    p = [float(np.interp(z, c[o, 2], c[o, k])) for k in range(2)]
    a, r = math.radians(deg), STALKS[n][2]+off
    return p[0]+r*math.cos(a), p[1]+r*math.sin(a), z


def beard():
    """Living moss on the stalks, over a man's head: short young tufts. On the stalk behind the house it has been cut: under them the pale ends of what was taken, and the cuts in the skin."""
    import moss
    M, R = mesh.Mesh(), rand("highwater living moss")
    for s, (_, _, r) in STALKS.items():
        mine = s == MOSSY
        for top, n in ((2.70, 26), (2.95, 26), (3.25, 24), (3.6, 18), (4.0, 10)) if mine else ((3.0, 12), (3.35, 10), (3.8, 7)):
            for i in range(n):
                d = 360*(i+R.uniform(0, 1))/n
                z = top+R.uniform(-.20, .26)
                out = np.array([math.cos(math.radians(d)), math.sin(math.radians(d)), 0.])
                side = unit(np.array([-out[1], out[0], 0.])+out*R.uniform(-.3, .3))
                a, b = np.array(by_stalk(d, -.02, z, s)), np.array(by_stalk(d, R.uniform(.05, .13), z-.04, s))
                L = min(R.choice((.22, .34, .48, .62))*R.uniform(.8, 1.2), b[2]-2.12)
                moss.card(M, [a, b, b+out*.03-Z3*L*.5, b+out*R.uniform(-.04, .03)+side*R.uniform(-.09, .09)-Z3*L], side, R.uniform(.10, .19), R.randrange(8), out, R.uniform(.56, .80), (.98, 1., .80))
        if not mine:
            continue
        for i in range(26):                     # what the knife left: a stub a finger long, its end cut square, and here and there a long pale nick beside it
            d, z = R.uniform(0, 360), R.uniform(1.15, 2.25)
            o = np.array([math.cos(math.radians(d)), math.sin(math.radians(d)), 0.])
            side = np.array([-o[1], o[0], 0.])
            a = np.array(by_stalk(d, .0, z, s))
            w, L = R.uniform(.05, .11), R.uniform(.05, .10)
            moss.card(M, [a-o*.02, a+o*.055, a+o*.065-Z3*L*.6, a+o*.06-Z3*L], side, w*2, R.randrange(8), o, .62, (1., 1., .8))
            if i % 2:
                n0, h = a+o*.045+side*R.uniform(-.08, .08), R.uniform(.010, .018)
                l = side*R.uniform(.05, .10)+Z3*R.uniform(-.04, .04)
                q = [n0-l, n0-Z3*h, n0+l, n0+Z3*h]
                M.poly(HORN, [np.array(v) for v in q], None, np.array([1., .94, .74]))
    return M


def boards():
    """Two split boards over each joint of the way, from the beach to the porch and on to the broad leaf: they lie on the rims, tied to one another."""
    import afloat
    from stock import beam
    M, R = mesh.Mesh(), rand("highwater boards below")
    way = [q for q in PADS if q[3] in ("bears", "broad")]
    x, y, _ = afloat.RAFT
    pairs = [(a, b) for a, b in zip(way, way[1:]) if (a, b) != (way[6], way[7])]
    lines = []
    for a, b in pairs:
        p, q = np.array(a[:2]), np.array(b[:2])
        d = unit(q-p)
        lines.append((np.r_[p+d*(a[2]/2-.55), .235], np.r_[q-d*(b[2]/2-.55), .235]))
    d = unit(np.array(way[7][:2])-(x-2.95, y+afloat.HY))
    lines.append((np.array([x-2.95, y+afloat.HY-.30, afloat.DECK+.03]), np.r_[np.array(way[7][:2])-d*.55, .16]))
    for a, b in lines:
        f = unit((b-a)*(1, 1, 0))
        s = np.array([-f[1], f[0], 0])
        for k in (-1, 1):
            u, v = R.uniform(-.12, .10), R.uniform(-.10, .12)
            beam(M, a+s*k*.19+f*u, b+s*k*.19+f*v, .355, .05, R, col=R.uniform(.55, .85))
        for t in (.16, .84):
            c = a+(b-a)*t
            craft.turns(M, c-Z3*.0, s, .06, .085, 2, .011, ROPE, up=(0, 0, 1.)) if False else craft.rope(M, [c-s*.40-Z3*.02, c-s*.38+Z3*.036, c+Z3*.040, c+s*.38+Z3*.036, c+s*.40-Z3*.02], .012, ROPE, sides=4)
        M.hull([p+s*k*.37+Z3*z for p in (a, b) for k in (-1, 1) for z in (-.03, .025)])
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
    T, D, _ = throat.inside(carved(), SPLIT)
    import plan
    H, HD = throat.outside(plan.ground(plan.HOLE[0]+throat.STAKE[0]+.4, plan.HOLE[1]+throat.STAKE[1]+.35)-plan.HOLE[2], lambda a, b: float(plan.ground(plan.HOLE[0]+a, plan.HOLE[1]+b))-plan.HOLE[2])
    return dict(Hole=H, HoleDark=HD, CaveThroat=T, CaveDark=D, Cavern=hollow(), CaveStones=stones(), CaveDrops=icicles(), CaveWeed=weed(), CaveStalks=stalks(), CavePads=pads(), CaveLine=line(), CaveMoss=beard(), CaveBoards=boards(), Cradle=cradle(), Floats=floats(), **afloat.pieces())


def placed():
    """The cavern's own pieces where they stand: name, place, turn."""
    import afloat
    return [("CaveThroat", (0., 0., 0.), 0.), ("CaveDark", *throat.way_up()[:2]), ("Cavern", (0., 0., 0.), 0.), ("CaveStones", (0., 0., 0.), 0.), ("CaveDrops", (0., 0., 0.), 0.), ("CaveWeed", (0., 0., 0.), 0.), ("CaveStalks", (0., 0., 0.), 0.), ("CavePads", (0., 0., 0.), 0.), ("CaveLine", (0., 0., 0.), 0.), ("CaveMoss", (0., 0., 0.), 0.), ("CaveBoards", (0., 0., 0.), 0.),
            ("FloatHouse", afloat.RAFT, 0.), ("Cradle", (4.6, -4.4, float(bed(4.6, -4.4))-.10), 2.1), ("Floats", (-2.2, -3.2, float(bed(-2.2, -3.2))), .4)]
