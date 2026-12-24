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


# blocks that have come down from the walls and the roof: x, y, foot, half sizes, turn
SHORE = [(-24.4, -6.3, -.45, (1.7, 1.0, .75), .5), (-23.9, 7.6, -.5, (1.4, 1.1, .8), 2.3), (-30.6, 6.9, .0, (1.5, 1.1, 1.05), 1.2), (-29.6, -7.0, .05, (1.2, .95, .8), .2), (-27.0, -8.9, -.2, (1.8, 1.2, 1.3), 2.6),
         (-26.4, 9.9, -.3, (1.5, 1.4, 1.1), .9), (-13.5, 17.6, -1.4, (2.3, 1.6, 1.9), .3), (-15.8, -16.4, -1.5, (2.0, 1.5, 1.9), 2.0), (3.5, 19.6, -1.5, (2.4, 1.5, 2.0), 2.9), (13.5, -17.2, -1.5, (2.2, 1.8, 2.1), 1.1), (29.4, 9.4, -1.4, (1.7, 2.2, 1.8), .4),
         (30.3, -8.2, -1.5, (1.6, 2.0, 2.1), 2.2)]
WALLS, WAY = 27500, 8500                  # triangles: the cavern, the throat
SPLIT = throat.FOOT[0]-.9                 # where the one model ends and the other begins, in the mouth between them
_rock = None


def carved():
    """The cavern and the throat, one hollow cut from one bedded rock: corners, faces, tone."""
    global _rock
    if _rock is not None:
        return _rock
    import sculpt
    P, ax = sculpt.grid((-46.6, -26., -5.2), (38.4, 26., 13.6), .2)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a = np.arctan2(y, x)
    R = edge(a).astype("f4")
    zs, f = np.array([-6, 0, 2.4, 4.6, 6.8, 8.8, 10.3, 11.2, 11.9, 12.4, 13.2]), np.array([1.0, 1.0, .985, .965, .915, .82, .67, .48, .26, .05, -.25])
    big = sculpt.noise(P, 5, 14., 2)
    q = z+1.1*big
    far = np.hypot(x, y)-R*np.interp(q, zs, f).astype("f4")*(1+.05*big)
    slope = R*np.interp(q, (zs[1:]+zs[:-1])/2, np.diff(f)/np.diff(zs)).astype("f4")
    far = far/np.sqrt(1+slope**2)
    own, join, under = sculpt.beds(P, 21, thick=(.45, 1.5), block=(1.8, 5.2), rounded=.22)
    ease = lambda v: np.clip(v, 0, 1)**2*(3-2*np.clip(v, 0, 1))
    high = np.interp(z, [.0, 2.5, 7.], [.75, 1.15, 1.7]).astype("f4")
    F = far-high*own-.42*join*np.clip(.3+own, 0, 1)-.16*sculpt.noise(P, 9, 1.6, 3)+.35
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
    F = gaussian_filter(F, .55)
    for i in range(3):
        E = np.moveaxis(F, i, 0)
        E[0], E[-1] = .2, .2
    c = way[1]
    keep = lambda m: ~(((m-c) @ e < 0) & (np.linalg.norm(m-c-(0, 0, 1.2), axis=1) < 3.2) & (m[:, 2] > c[2]-1.2))
    V, T, deep, N = sculpt.skin(F, ax, WALLS+WAY, keep)
    tone = np.interp(deep, [0, .10, .30, .55, .85], [1.12, 1., .72, .42, .18])*np.interp(N[:, 2], [-1, -.3, .3, .9], [.66, .82, 1., 1.16])
    tone = tone*(1+.10*sculpt.noise(V[None], 31, 2.4, 2)[0])
    zz = V[:, 2]
    inner = V[:, 0] < SPLIT
    k = np.interp(zz, [-4.5, -.5, .02, .22, .50, .95, 1.5, 9., 12.], [.30, .30, .26, .34, .66, 1.08, 1., .92, .72])        # black where it is under water, dark and wet over it, then the pale line of the old level
    k = np.where((V[:, 0] < -24.5) & (np.abs(V[:, 1]) < 9) & (zz > .3), np.maximum(k, .92), k)
    foot = np.interp(cKDTree(way[:, :2]).query(V[:, :2])[0], [0, 1.], [.80, 1.])
    col = (tone*np.where(inner, .92*foot, k))[:, None]*np.array([.98, 1., 1.0])
    ochre = np.clip(sculpt.noise(V[None], 33, 5., 2)[0]*1.6-.35, 0, 1)[:, None]*np.clip(N[:, 2:]*-1+.9, 0, 1)
    col = col*(1-ochre*np.array([.0, .16, .34]))
    _rock = V, T, col
    return _rock


def hollow():
    import sculpt
    M = mesh.Mesh()
    V, T, col = carved()
    on = V[T].mean(1)[:, 0] >= SPLIT
    sculpt.lay(M, V, T[on], col, 4.)
    return solid(M)


def stones():
    """What has come down: great blocks, and broken stone thick at the walls' foot."""
    import sculpt
    from lite import rock
    M, R = mesh.Mesh(), rand("highwater cavern")
    for i, (x, y, z, r, t) in enumerate(SHORE):
        big = max(r) > 1.45
        S = rock.carve(60+i, [((0, 0, r[2]*.15), r), ((r[0]*.95, r[1]*.45, -.1), (r[0]*.62, r[1]*.66, r[2]*.62)), ((-r[0]*.8, -r[1]*.75, -.15), (r[0]*.45, r[1]*.5, r[2]*.45))], tris=430 if big else 330, worn=.13, sides=11, beds=(.42, .16, (.05, .09)), joints=[((1., .3, .1), .1, .05, .16)], rough=.05, moss=0., depth=.6, grid=64, name="fallen", mat=ROCK)
        M.add(S, (x, y, z), t, tint=.80 if z > -.6 else .72)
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
    V, T, _ = carved()                       # each lies on the rock as it was cut
    from scipy.spatial import cKDTree
    V = V[(V[:, 2] < 1.9) & (V[:, 0] < -12)]
    near = cKDTree(V[:, :2])
    spots = [(x, y, float(np.median(V[near.query((x, y), k=4)[1], 2])), s) for x, y, _, s in spots]
    sculpt.shards(M, spots, R, .82)
    for x, y, z, r, t in SHORE[:6]:
        M.solid((x, y, z+r[2]*.2), (r[0]*1.5, r[1]*1.5, r[2]*1.6), t)
    return M


def solid(M):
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
        c = leaf.curve(P, 19)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        q = r*(1+np.array([.055*R.uniform(-1, 1)*(1 if i % 2 else -1) for i in range(19)]))*(1+.55*np.exp(-d/.7)+1.0*np.exp(-(d[-1]-d)/.6))
        col = np.interp(c[:, 2], [-4, -.2, .02, .35, .6, 2., 12.], [.34, .40, .44, .60, 1., .95, .66])[:, None]*np.array([1., .97, .90])
        leaf.stem(M, c, q, R, 14, col, foot=.3, crown=.2)
        if abs(x) < 34:
            A = np.arange(6)*math.pi/3
            for i, j in ((4, 10), (10, 18)):
                M.hull([c[k]+np.array([math.cos(t), math.sin(t), 0])*q[k] for k in (i, j) for t in A])
    return M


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
    walk = how == "bears"
    n = 44 if walk else 34
    up = dict(bears=.17, flat=.07, half=.11)[how]*R.uniform(.85, 1.2)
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
    if how == "half" or R.random() < .3:                             # one lobe has turned over on itself, or only lifts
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
    if fold:
        lo = move(low)
        M.grid(UNDER, lo, np.stack([f*r*np.cos(A)/3, f*r*np.sin(A)/3], -1)+slip, .9, True)
    for b in (0, -1):                                                # the cut edges of the notch, a finger thick
        E = np.stack([move(P)[2:, b], move(np.concatenate([P[2:-1, b]-Z3*.10, (P[-1, b]-Z3*.13)[None]]))])
        M.grid(HORN, E, np.stack(np.broadcast_arrays(np.linspace(0, r/3, E.shape[1])[None], np.array([.21, .28])[:, None]), -1), .8, True, flip=b == 0)
    if walk:
        k = np.linspace(0, math.tau, 13)[:-1]
        M.hull([(x+r*1.04*math.cos(a), y+r*1.04*math.sin(a), h) for a in k for h in (-.30, .05)])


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
    T, D, _ = throat.inside(carved(), SPLIT)
    import plan
    H, HD = throat.outside(plan.ground(plan.HOLE[0]+throat.STAKE[0]+.4, plan.HOLE[1]+throat.STAKE[1]+.35)-plan.HOLE[2])
    return dict(Hole=H, HoleDark=HD, CaveThroat=T, CaveDark=D, Cavern=hollow(), CaveStones=stones(), CaveStalks=stalks(), CavePads=pads(), CaveLine=line(), Cradle=cradle(), Floats=floats(), **afloat.pieces())


def placed():
    """The cavern's own pieces where they stand: name, place, turn."""
    import afloat
    return [("CaveThroat", (0., 0., 0.), 0.), ("CaveDark", (0., 0., 0.), 0.), ("Cavern", (0., 0., 0.), 0.), ("CaveStones", (0., 0., 0.), 0.), ("CaveStalks", (0., 0., 0.), 0.), ("CavePads", (0., 0., 0.), 0.), ("CaveLine", (0., 0., 0.), 0.),
            ("FloatHouse", afloat.RAFT, 0.), ("Cradle", (4.6, -4.4, float(bed(4.6, -4.4))-.10), 2.1), ("Floats", (-2.2, -3.2, float(bed(-2.2, -3.2))), .4)]
