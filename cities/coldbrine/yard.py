"""The yard under the pans: the pan-house, the headframe over the main shaft, the overseer's hut, the bunk shed and the diggers' cook fire.

Each building is made in its own metres, x along it, its floor at z 0; land.YARD says where it stands. The outsides are shells: their rooms are in rooms.py.
"""
import math

import numpy as np

import stock

import land
import salt
from stock import CRUST, FE, FIBRE, IRON, O, OLD, PANE, ROCK, ROPE, RUST, SALT, T, TAR, WALL, beam, board, craft, curve, mesh, noise1, noise2, rand, tube, unit, wind
from lite import cover, hoist
from pans import stone
from spots import DOORS



def ground(n, x, y):
    X, Y, a, z = land.YARD[n]
    c, s = math.cos(a), math.sin(a)
    return land.ground(X+x*c-y*s, Y+x*s+y*c)-z


def dark(M, a, b, c, d):
    """The blackness of a passage: a face with no light in it."""
    M.quad(TAR, a, b, c, d, [(.05, .92), (.0505, .92), (.0505, .9205), (.05, .9205)], (.010, .010, .011))


# ---- roofs ------------------------------------------------------------------------------------------------------------------------------------------------

HIP = .80                                                   # where a roof's side gives way to its round end, as a share of half its length


def hull_roof(M, R, hx, hy, eave, high, nx=26, blunt=9., mat="reed", patch=(), sag=.0, holes=()):
    """A roof like a boat turned over: rounded along and across, its ends drawn in. The shape is ours, the covering the library's: "reed" thatch, "plate" tarred shingles.
    patch: (s, t, half s, half t, side): where newer reed was put on. holes: (x, y, r) for chimneys, only to darken the reed round them."""
    def at(s, t, side, up=0.):
        e = abs(s)
        crown = high*(max(0., 1-e**3.4))**.62-sag*math.cos(s*math.pi*1.0)*(1-e)
        n = unit((s*1.0*e**3*1.5, side*(.25+1.1*t), .9-.5*t))
        return np.array([s*hx, side*hy*max(0., 1-e**blunt)**.5*(t**.92 if t > 0 else 0), eave+crown*(1-t**1.75)])+n*up

    tall = lambda e: high*(max(0., 1-e**3.4))**.62-sag*math.cos(e*math.pi)*(1-e)
    E = np.linspace(HIP, 1, 200)
    Z = np.minimum.accumulate([tall(e) for e in E])/tall(HIP)
    girth = np.cumsum([0, HIP*hx, 1.1*hy+(1-HIP)*hx, 1.1*hy+(1-HIP)*hx, 2*HIP*hx, 1.1*hy+(1-HIP)*hx, 1.1*hy+(1-HIP)*hx, HIP*hx])
    girth = girth/girth[-1]

    def round_(u, t):
        """The whole roof as one sheet: u goes once round it from the middle of one side, t 0 at the eave to 1 at the ridge, each course level all the way."""
        k = min(6, int(np.searchsorted(girth, u, "right"))-1)
        q = (u-girth[k])/(girth[k+1]-girth[k])
        if k in (0, 3, 6):
            s, side = {0: (HIP*q, 1), 3: (HIP*(1-2*q), -1), 6: (-HIP*(1-q), 1)}[k]
            return at(s, 1-t, side)
        level = 1-(1-t)**1.75                                # how high, of the hip's own height
        end = np.interp(-level, -Z, E)
        f = (1-q) if k in (2, 5) else q                      # 0 at the hip, 1 at the end's middle
        s = HIP+(end-HIP)*math.sin(f*math.pi/2)
        w = max(0., 1-level*tall(HIP)/max(tall(s), 1e-9)) if f < 1 else 0.
        return at(s*(1 if k < 3 else -1), min(1., w)**(1/1.75), 1 if k in (1, 5) else -1) if t > 0 or f < 1 else at((1-1e-9)*(1 if k < 3 else -1), 1., 1)

    def way(u, t):
        p = round_(u, min(t, .97))
        return p[0]/hx*max(0, abs(p[0]/hx)-HIP+.05)*8, p[1]/hy, .7

    def tint(p):
        q = np.array([.94, .93, .91])
        s, t, side = p[0]/hx, min(1., abs(p[1])/hy)**(1/.92), 1 if p[1] > 0 else -1
        for ps, pt, hs, ht, sd in patch:
            if sd == side and abs(s-ps) < hs and abs(t-pt) < ht:
                q = np.array([1.12, 1.10, 1.06])
        for cx, cy, r in holes:
            q = q*(1-.5*math.exp(-((p[0]-cx)**2+(p[1]-cy)**2)/(r*r*4)))
        return q
    seed = R.randrange(9999)
    if mat == "reed":
        cover.thatch(M, round_, ROPE, out=way, seed=seed, tint=tint)
        cover.ridge(M, [at(s, 0, 1, u) for s, u in ((-.90, -.22), (-.85, .02), *((s, .16) for s in np.linspace(-.78, .78, 13)), (.85, .02), (.90, -.22))], ROPE, r=.27, tie=1.1, seed=seed, droop=1.1)
    else:
        cover.shingles(M, round_, T, out=way, seed=seed)
    for s in np.linspace(-.93, .93, max(5, round(hx*2/1.25))):   # rafter tails
        for side in (1, -1):
            beam(M, at(s, .78, side, -.10), at(s, 1.015, side, -.09), .09, .09, R, S=T, col=.6, ends=(False, True))
    return at


def wall_solid(M, x, y, z0, z1, thick=.25):
    """Four walls and no lid: x and y half the house's outer size."""
    h, z = z1-z0, (z0+z1)/2
    for s in (-1, 1):
        M.solid((0, s*(y-thick/2), z), (2*x, thick, h))
        M.solid((s*(x-thick/2), 0, z), (thick, 2*y-2*thick, h))


def roof_solid(M, at, S=(-.95, -.7, -.35, 0, .35, .7, .95), T=(0, .3, .62, .97)):
    """Each slope's own tilted slabs, within the thatch: nothing solid hangs under the roof that is drawn."""
    for side in (1, -1):
        for s0, s1 in zip(S, S[1:]):
            for t0, t1 in zip(T, T[1:]):
                M.hull([at(s, t, side, u) for s in (s0, s1) for t in (t0, t1) for u in (.02, .14)])


# ---- walls ------------------------------------------------------------------------------------------------------------------------------------------------

def footing(M, R, pts, high, wide=.34, n=None, mat=WALL, lean=.05):
    """A low fieldstone wall under a line of timbers: pts a closed ring at its outer face, x and y; n: the ground there."""
    P = np.asarray(pts, float)
    out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        k = max(1, round(np.linalg.norm(b-a)/.8))
        out += [a+(b-a)*t/k for t in range(k)]
    Q = np.array(out+out[:1])
    c = P.mean(0)
    d = unit(np.roll(Q[:-1], -1, 0)-np.roll(Q[:-1], 1, 0))
    nn = np.stack([d[:, 1], -d[:, 0]], -1)
    if (nn*(Q[:-1]-c)).sum(-1).mean() < 0:
        nn = -nn
    nn = np.r_[nn, nn[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    prof = [(lean*1.6, None), (lean*.5, high*.55), (0., high-.05), (-.05, high), (-wide, high+.0)]
    w = lambda i, q: .022*math.sin(s[i]*4.1+q*2.3)*(0 if i in (0, len(Q)-1) else 1)
    G = np.array([[(*(Q[i]+nn[i]*(o+w(i, q))), (min(-.12, n(*Q[i]))-.25 if z is None else z+(w(i, q+5)*.8 if q in (2, 3, 4) else 0))) for q, (o, z) in enumerate(prof)] for i in range(len(Q))])
    G[-1] = G[0]
    run = [0, .5, .85, .92, 1.2]
    UV = np.array([[(s[i]/4., 1-(.1+(1-r)*.25)) for r in run] for i in range(len(Q))])
    up = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ np.r_[nn[1], 0]
    M.grid(mat, G, UV, np.array([.45, .78, .95, 1., .8])[None].repeat(len(Q), 0), True, flip=bool(up < 0))


def feet(M, seed, ring, n, off=.10, each=.55, gaps=()):
    """Stones that lie along a wall's foot, half in the ground: no wall meets the earth in a ruled line. ring: the wall's outer corners; gaps: (x, y, r) kept clear."""
    g = np.random.default_rng(seed)
    P = np.asarray(ring, float)
    spots = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        L = np.linalg.norm(b-a)
        d = (b-a)/L
        o = np.array([d[1], -d[0]])
        o = o if o @ ((a+b)/2-P.mean(0)) > 0 else -o
        for t in np.arange(.1, L, each)+g.uniform(-.2, .2, len(np.arange(.1, L, each))):
            for _ in range(g.integers(1, 3)):
                p = a+d*(t+g.uniform(-.15, .15))+o*(off+abs(g.normal(0, .10)))
                if all(math.hypot(p[0]-x, p[1]-y) > r for x, y, r in gaps):
                    spots.append((*p, n(*p)-.01, g.uniform(.10, .30)))
    salt.cubes(M, spots, g, WALL, (.86, .84, .80))


def boarded(M, R, a, b, z0, z1, out, S=T, gaps=(), wide=(.20, .32), col=(.6, .95), lap=.03, lean=0.):
    """Upright boards from a to b, each its own width and length, with battens of shadow between. gaps: (t0, t1, z0, z1) openings, in metres from a. out: unit vector."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), np.asarray(out, float)
    L = np.linalg.norm(b-a)
    d = (b-a)/L
    x = 0.
    while x < L-.01:
        w = min(R.uniform(*wide), L-x)
        if L-x-w < .10:
            w = L-x
        c = x+w/2
        spans = [(z0(c) if callable(z0) else z0, z1(c) if callable(z1) else z1)]
        for g0, g1, h0, h1 in gaps:
            if c > g0-.02 and c < g1+.02:
                spans = [q for lo, hi in spans for q in ((lo, min(hi, h0)), (max(lo, h1), hi)) if q[1]-q[0] > .06]
        o = R.choice((0, lap*.6))+R.uniform(0, .008)
        for lo, hi in spans:
            p = a+d*c+out*(o+.018)
            t = R.uniform(-.01, .01)
            craft.member(M, (*(p[:2]), lo+R.uniform(-.03, .02)*(lo == spans[0][0])), (*(p[:2]+d*t+out*lean), hi), w-.012, .034, S, f"board{R.randrange(4)}", up=(*out, 0), col=R.uniform(*col), seed=R.randrange(999), arris=.005, ends=(False, False))
        x += w


def backing(M, a, b, z0, z1, out, gaps=(), S=T, col=.10):
    """What lies behind the boards: dark, so that the gaps between them are deep."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), np.asarray(out, float)
    L = np.linalg.norm(b-a)
    d = (b-a)/L
    q = lambda x, z: np.array([*(a+d*x+out*-.012), z])
    ring = [q(0, z0), q(L, z0), q(L, z1), q(0, z1)]
    holes = [[q(g0, h0), q(g1, h0), q(g1, h1), q(g0, h1)] for g0, g1, h0, h1 in gaps if h0 > z0+.02]
    low = [g for g in gaps if g[2] <= z0+.02]
    for g0, g1, h0, h1 in low:
        ring = [q(0, z0), q(g0, z0), q(g0, h1), q(g1, h1), q(g1, z0), q(L, z0), q(L, z1), q(0, z1)]
    n = np.cross(ring[1]-ring[0], ring[-1]-ring[0])
    if n @ np.r_[out, 0] < 0:
        ring = ring[::-1]
    M.poly(S.mat, ring, None, col, holes)


def door_frame(M, R, x, y, out, w, h, S=O, deep=.22, sill=True, head=.24, over=.28):
    """Posts, a lintel longer than the opening, a worn sill; the leaf's own piece stands in it."""
    o = np.array([0, out, 0.])
    for s in (-1, 1):
        craft.member(M, np.array([x+s*(w/2+.09), y, -.12])+o*.04, np.array([x+s*(w/2+.09), y, h+.02])+o*.04, .18, deep, S, "beam0", up=(0, 1, 0), col=R.uniform(.7, .95), arris=.014, seed=3+s)
    craft.member(M, np.array([x-w/2-over, y, h+head/2])+o*.05, np.array([x+w/2+over*1.2, y, h+head/2+.015])+o*.05, deep+.05, head, S, "beam1", col=.85, arris=.016)
    for s in (-1, 1):
        craft.pin(M, np.array([x+s*(w/2+.09), y, h+head*.45])+o*(deep/2+.02), np.array([x+s*(w/2+.09), y, h+head*.45])+o*(deep/2+.075), .018, S, "end", sides=6, heads=(False, True))
    if sill:
        craft.member(M, np.array([x-w/2-.2, y, -.03])+o*.10, np.array([x+w/2+.2, y, -.03])+o*.10, .42, .10, S, "board1", col=.8, arris=.012)


def leaf(w, h, S=T, kind="plank", seed=1):
    """A door's leaf: x from its hinge, y its thickness, outside at +y... the pin side at x 0."""
    M = mesh.Mesh()
    R = rand(f"leaf{seed}{kind}")
    x = 0.
    while x < w-.01:
        q = min(R.uniform(.17, .26), w-x)
        if w-x-q < .09:
            q = w-x
        craft.member(M, (x+q/2, 0, .015+R.uniform(0, .012)), (x+q/2, 0, h-.012-R.uniform(0, .012)), q-.006, .048, S, f"board{R.randrange(4)}", up=(0, 1, 0), col=R.uniform(.65, .95), seed=R.randrange(99), arris=.005)
        x += q
    craft.member(M, (w/2, 0, .02), (w/2, 0, h-.02), w-.03, .012, S, "board0", up=(0, 1, 0), col=.35, arris=0.)      # tongues: no light comes through the joints
    for z in (.32, h-.34):
        craft.member(M, (.03, -.045, z), (w-.03, -.045, z+R.uniform(-.01, .01)), .04, .15, S, "board2", col=.8, arris=.006)
        from lite import ironwork
        ironwork.strap(M, (.0, .026, z), (w*.78, .026, z), (0, 1, 0), .062, .034, FE, rivets=(FE, "worn", .009, .17))
    if kind == "plank":
        hoist.plate(M, (w-.12, .026, 1.02), (0, 1, 0), hoist.oval(.11, .17, 10), .008, FE, "plate")
        from lite import ironwork
        ironwork.ring(M, (w-.12, .045, 1.05), (0, 1, 0), .055, .010, FE)
    M.solid((w/2, 0, h/2), (w, .10, h))
    return M


# ---- the pan-house ----------------------------------------------------------------------------------------------------------------------------------------

PH = dict(x=9., y=3.5, wall=2.35, eave=2.22, high=3.35)
CHIMNEYS = ((-4.1, 1.75, 6.95), (4.3, 1.75, 7.5))
DW, DH = 1.25, 2.25


def pan_house():
    M = mesh.Mesh()
    R = rand("pan-house")
    X, Y, W = PH["x"], PH["y"], PH["wall"]
    dx = DOORS["PanHouse"][0]
    g = lambda x, y: ground("PanHouse", x, y)
    ring = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    footing(M, R, [(x*(1+.10/X), y*(1+.10/Y)) for x, y in ring], .42, n=g)
    vents = [(-7.4, -6.2), (-3.9, -2.5), (-.6, .8), (2.4, 3.6)]
    front = [(dx-DW/2+X-.18, dx+DW/2+X+.18, .3, DH+.1), *[(a+X, b+X, 1.45, 2.02) for a, b in vents]]
    back = [(X-b, X-a, 1.35, 1.95) for a, b in ((-6.8, -5.4), (.2, 1.6), (6.4, 7.6))]
    ends = [(2.0, 3.0, 1.35, 1.95)]
    for a, b, out, gp in (((-X, -Y), (X, -Y), (0, -1), front), ((X, Y), (-X, Y), (0, 1), back), ((X, -Y), (X, Y), (1, 0), ends), ((-X, Y), (-X, -Y), (-1, 0), [(2.4, 4.6, .38, 2.0)])):
        backing(M, a, b, .38, W+.25, out, gp)
        boarded(M, R, a, b, .36, lambda c: W+.18+.05*math.sin(c*3), out, gaps=gp)
        L = np.hypot(b[0]-a[0], b[1]-a[1])
        d = (np.array(b)-a)/L
        for t in np.linspace(.0, L, round(L/2.3)+1):         # raking posts that hold the wall up, the feet out on stones
            p = np.array(a)+d*t
            if any(g0-.2 < t < g1+.2 for g0, g1, h0, h1 in gp if h0 < .5):
                continue
            f = p+np.array(out)*.62
            z = g(*f)
            beam(M, (*f, z-.15), (*(p+np.array(out)*.10), W+.02), .17, .17, R, S=T, col=.75, arris=.012)
            stone(M, (*f, z-.06), (.26, .22, .16), R, .8)
        for z in (.98, W-.12):                                # rails across the boards, cut at the openings
            cuts = sorted([(g0, g1) for g0, g1, h0, h1 in gp if h0 < z < h1])
            t = -.08
            for g0, g1 in [*cuts, (L+.08, L+.08)]:
                if g0-t > .3:
                    beam(M, (*(np.array(a)+d*t+np.array(out)*.075), z), (*(np.array(a)+d*g0+np.array(out)*.075), z+R.uniform(-.015, .015)), .06, .13, R, S=T, col=.8)
                t = g1
        for g0, g1, h0, h1 in gp:                             # vents: a frame, slats, and a board propped open over them
            if h0 < .5:
                continue
            q = lambda t, z, o=0.: np.array([*(np.array(a)+d*t+np.array(out)*o), z])
            for z in (h0, h1):
                craft.member(M, q(g0-.1, z, .03), q(g1+.1, z, .03), .12, .08, O, "edge", col=.8)
            for t in (g0, g1):
                craft.member(M, q(t, h0, .03), q(t, h1, .03), .08, .12, O, "edge", up=(*d, 0), col=.8)
            n = 4
            for i in range(n):
                z = h0+(i+.5)*(h1-h0)/n
                craft.member(M, q(g0, z, -.02), q(g1, z, -.02), .13, .016, O, "board0", up=(*(np.array(out)*.7), .7), col=.55, arris=0.)
            top, foot = q(g0-.05, h1+.07, .10), q(g0-.05, h1-.10, .50)
            e = q(g1+.05, h1+.07, .10)-top
            craft.member(M, (top+foot)/2, (top+foot)/2+e, .46, .032, O, f"board{R.randrange(4)}", up=np.cross(e, foot-top)/np.linalg.norm(np.cross(e, foot-top))*(1 if np.cross(e, foot-top)[2] > 0 else -1), col=R.uniform(.6, .9))
            m = (g0+g1)/2
            craft.member(M, q(m, h0+.03, .06), q(m, h1-.09, .46), .035, .035, O, "edge", col=.7, arris=0.)
    # the great opening at the west end, where fuel goes in: a hurdle leans across half of it
    q = lambda y, z, o=0.: np.array([-X-o, y, z])
    for y in (1.12, -1.12):
        beam(M, q(y, -.1, .03), q(y, 2.12, .03), .18, .18, R, S=T, col=.8)
    beam(M, q(-1.4, 2.1, .04), q(1.4, 2.1, .04), .2, .2, R, S=T, col=.8)
    dark(M, *[np.array(p) for p in ((-X+.35, 1.1, .05), (-X+.35, -1.1, .05), (-X+.35, -1.1, 2.05), (-X+.35, 1.1, 2.05))])
    for i in range(9):                                       # its shut boards, long nailed up
        boarded(M, R, (-X-.0, 1.03-i*.23), (-X-.0, .82-i*.23), .05, 2.0, (-1, 0), wide=(.2, .21)) if i not in (3,) else None
    beam(M, q(-1.2, .7, .08), q(1.2, 1.45, .08), .05, .16, R, S=O)
    door_frame(M, R, dx, -Y-.02, -1, DW, DH, S=T)
    dark(M, *[np.array(p) for p in ((dx-DW/2-.02, -Y+.12, 0), (dx+DW/2+.02, -Y+.12, 0), (dx+DW/2+.02, -Y+.12, DH+.02), (dx-DW/2-.02, -Y+.12, DH+.02))])
    at = hull_roof(M, R, X+1.25, Y+1.05, PH["eave"], PH["high"], nx=30, patch=((-.45, .35, .10, .12, -1), (.18, .72, .09, .13, -1), (.62, .40, .07, .20, -1), (-.2, .5, .12, .1, 1), (-.72, .8, .05, .1, -1), (.45, .6, .08, .14, 1)), sag=.16, holes=[(x, y, .9) for x, y, _ in CHIMNEYS])
    # mats white with salt laid over the worst places, under poles
    for s, t, side, w, h in ((-.38, .30, -1, 2.0, 1.5), (.30, .55, -1, 1.5, 1.3), (.05, .32, 1, 1.8, 1.4)):
        P = np.array([[at(s+(i/4-.5)*w/(X+1.25), t+j*h/3/4.6, side, .235) for i in range(5)] for j in range(4)])
        cover.mat_over(M, P, ROPE, col=np.array((1.15, 1.17, 1.2)), out=(0, side*.5, .8), seed=int(w*10))
        for j in (0, 3):
            tube(M, OLD, [p+[0, 0, .03] for p in P[j, ::2]], .035, 5, .8, metres=2., around=.1)
        craft.rope(M, [P[0, 1]+[0, 0, .05], P[1, 1]+[0, 0, .03], P[2, 1]+[0, 0, .03], P[3, 1]+[0, 0, .05]], .014, ROPE, sides=4)
        craft.rope(M, [P[0, 3]+[0, 0, .05], P[1, 3]+[0, 0, .03], P[2, 3]+[0, 0, .03], P[3, 3]+[0, 0, .05]], .014, ROPE, sides=4)
    for x, y, top in CHIMNEYS:
        chimney(M, R, x, y, 3.2, top)
    feet(M, 3, [(x*(1+.16/X), y*(1+.16/Y)) for x, y in ring], g, gaps=[(dx, -Y, 1.0)])
    wall_solid(M, X, Y, -.2, W+.2)
    roof_solid(M, at)
    # the drip off the eaves has built salt along the back wall's foot
    for x in (-7.5, -4.6, -1.9, 2.3, 5.4, 8.):
        lump(M, R, (x, Y+.85+R.uniform(-.2, .2), g(x, Y+.85)-.03), R.uniform(.35, .7), R.uniform(.10, .24))
    return M


def lump(M, R, c, r, h, col=.95, mat=CRUST):
    c = np.asarray(c, float)
    A = np.linspace(0, math.tau, 10)
    p = R.uniform(0, 6)
    G = np.array([[c+[r*k*(1+.16*math.sin(2*a+p)+.1*math.sin(3*a-p))*math.cos(a)*1.25, r*k*(1+.16*math.sin(2*a+p))*math.sin(a), h*z] for a in A] for k, z in ((1, 0), (.8, .55), (.45, .92), (.02, 1.))])
    G[:, -1] = G[:, 0]
    M.grid(mat, G, G[..., :2]/3., np.array([.7, .9, 1., 1.])[:, None].repeat(10, 1)*col, True)


def chimney(M, R, x, y, z0, z1):
    """A stack of fieldstone in clay, drawn in as it rises and leaning a little, its top black, its shoulders white where the steam dries."""
    k = 9
    A = np.linspace(0, math.tau, k)
    zs = [z0, z0+(z1-z0)*.35, z0+(z1-z0)*.7, z1-.42, z1-.34, z1-.05, z1, z1, z1-.7]
    rs = [.62, .52, .46, .43, .54, .52, .46, .33, .30]
    dx = lambda z: .05*math.sin((z-z0)*1.1+x)
    G = np.array([[(x+dx(z)+r*(1+.05*math.sin(3*a+z*2))*math.cos(a), y+r*(1+.05*math.cos(2*a+z*3))*math.sin(a), z+(.025*math.sin(3*a) if 0 < i < 7 else 0)) for a in A] for i, (z, r) in enumerate(zip(zs, rs))])
    G[:, -1] = G[:, 0]
    run = np.r_[0, np.cumsum(np.hypot(np.diff(zs), np.diff(rs)))]
    M.grid(WALL, G, np.array([[(j*.35/4+x, r/4.) for j in range(k)] for r in run]), np.array([.7, .85, .9, .75, .6, .45, .32, .15, .05])[:, None].repeat(k, 1), True)
    for a in A[:-1]:
        if R.random() < .6:
            stone(M, (x+dx(z1)+.42*math.cos(a), y+.42*math.sin(a), z1-.06), (.15, .11, .12), R, .4)
    lump(M, R, (x+.35, y-.35, z0+(z1-z0)*.28), .30, .10)


# ---- the headframe ----------------------------------------------------------------------------------------------------------------------------------------

HF = dict(top=8.7, wheel=.92, foot=3.05, head=.62)
SHAFT = (1.25, 0.)                                          # where the rope goes down


def headframe():
    """Four splayed legs over the shaft, a wheel at their head, the rope and its bucket. Under them the ground is cut away and walled, and a broad stair goes down into the dark."""
    M = mesh.Mesh()
    R = rand("headframe")
    g = lambda x, y: ground("Headframe", x, y)
    sx = SHAFT[0]
    top = HF["top"]
    foot = [(sx-3.9, -3.0), (sx+3.2, -3.0), (sx+3.2, 3.0), (sx-3.9, 3.0)]
    head = [(sx-.62, -.50), (sx+.62, -.50), (sx+.62, .50), (sx-.62, .50)]
    legs = []
    for i, (f, h) in enumerate(zip(foot, head)):
        z = g(*f)
        a, b = np.array([*f, z-.1]), np.array([*h, top])
        w = b-a
        mid = a+w*.5+np.array([R.uniform(-.07, .07), R.uniform(-.07, .07), 0])
        P = curve([a, mid, b+w*.055], 6)
        craft.bent(M, P, .30, .30, T, "beam0", arris=.022, taper=.72, col=.85, seed=i)
        legs.append((a, b, np.array(P)))
        for k in range(3):
            q = R.uniform(0, 6.28)
            stone(M, (f[0]+.34*math.cos(q), f[1]+.34*math.sin(q), z-.05), (.26, .2, .2), R, .8)
        M.hull([p+[dx, dy, 0] for p in (a, b) for dx in (-.15, .15) for dy in (-.15, .15)])
    def at(i, t):                                             # on the leg as it grew, which is not quite the straight line from foot to head
        a, b, P = legs[i]
        z = a[2]+(b[2]-a[2])*t
        return np.array([np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1]), z])

    for n, t in enumerate((.30, .60, .84)):                  # girts, each lashed over the legs
        for i in range(4):
            j = (i+1) % 4
            if n == 0 and i == 3:                             # the stair comes in on this side
                continue
            a, b = at(i, t), at(j, t+R.uniform(-.008, .008))
            d = unit(b-a)
            o = unit(np.r_[(a+b)[:2]/2-[sx, 0], 0])*.16
            craft.member(M, a-d*.34+o, b+d*.34+o, .16, .18, T, "beam1", col=.85, seed=n*4+i, arris=.014)
            for p, j in ((a, i), (b, j)):                    # rope drawn crosswise over the two, and round itself between them
                up = unit(at(j, t+.03)-at(j, t-.03))
                u = unit(o)
                h = .15*(1-.28*t)
                s = unit(np.cross(up, (0, 0, 1)))
                _, gs, gu = craft.frame(a, b)
                two = [(p, up, s*h, np.cross(s, up)*h), (p+o, d, gs*.08, gu*.09)]
                for k in (-1, 1):
                    side = unit(up*k+d)
                    for e in (-.027, .027):
                        n_ = unit(np.cross(u, side))
                        _lash(M, p+o*.5+n_*e, n_, two, .021)
    for i, t0, t1 in ((0, .31, .59), (2, .31, .59), (1, .61, .83), (2, .61, .83), (3, .61, .83)):  # braces
        j = (i+1) % 4
        o = unit(np.r_[(at(i, .5)+at(j, .5))[:2]/2-[sx, 0], 0])*.10
        beam(M, at(i, t0)+o, at(j, t1)+o, .11, .13, R, S=T, col=.8)
    # the head: two bearers, the wheel between them, a peaked cap of boards against the rain
    for y in (-.36, .36):
        craft.member(M, (sx-1.15, y, top+.02), (sx+1.15, y, top+.02), .22, .26, T, "beam0", col=.85, arris=.016)
    wy, wz, wr = 0., top+.42, HF["wheel"]
    cx = sx-wr
    for y in (-.36, .36):
        craft.member(M, (cx, y, top+.12), (cx, y, wz+.16), .24, .16, T, "beam1", up=(0, 1, 0), col=.8)
    craft.member(M, (cx, 0, top+.02), (sx-.9, 0, top+.02), .1, .1, T, "edge")
    hoist.wheel(M, (cx, 0, wz), (0, 1, 0), wr, O, deep=.12, wide=.16, spokes=6, spoke=.08, hub=(.13, .42), n=20, iron=(RUST, "strap") if False else None)
    craft.pin(M, (cx, -.50, wz), (cx, .50, wz), .045, RUST, "worn", sides=8)
    # the rope: up from the winch at the back leg, over the wheel, down the shaft
    winch = np.array([sx-3.5, 0, 0])
    wx, wzz = sx+2.55, g(sx+2.55, 0)+.95
    A = np.linspace(math.radians(168), 0, 11)
    over = [np.array([cx+(wr+.03)*math.cos(a), 0, wz+(wr+.03)*math.sin(a)]) for a in A]
    down = [np.array([cx+wr+.03, 0, z]) for z in np.linspace(wz-.5, 3.2, 10)]
    low = np.array([sx-2.72, 0, .98])
    craft.rope(M, [*craft.smooth_path([low, over[0]], .7), *over[1:], *down], .030, ROPE, sides=6)
    # the winch it comes from, on the far side of the stair, two cheeks and a barrel
    for y in (-.62, .62):
        craft.member(M, (low[0]-.02, y, .36), (low[0]-.02, y, 1.18), .22, .16, O, "beam0", up=(0, 1, 0), col=.8)
        for e in (-1, 1):                                    # each cheek braced on the timber that carries it
            craft.member(M, (low[0]-.02, y+e*.30, .37), (low[0]-.02, y+e*.07, .72), .10, .07, O, "edge", up=(1, 0, 0), col=.75)
    craft.member(M, (low[0]-.02, -2.55, .25), (low[0]-.02, 2.55, .25), .30, .26, T, "beam0", col=.85, arris=.018)     # over the cut from kerb to kerb, as high as the lintel beside it
    for y in (-2.3, 2.3):
        stone(M, (low[0]-.02, y, .03), (.30, .24, .10), R, .85)
    M.solid((low[0]-.02, 0, .25), (.30, 5.1, .26))
    stock.drum(M, (low[0]-.02, -.66, .86), (low[0]-.02, .66, .86), .12, O, "beam1", (ROPE, "rope"), 12, .028)
    # the bucket at rest over the hole
    b = np.array([cx+wr+.03, 0, 2.0])
    bucket(M, R, b)
    craft.rope(M, [np.array([b[0], 0, z]) for z in (3.25, 2.7, 2.12)], .030, ROPE)
    wind(M, (b[0], 0, 2.22), (0, 0, 1), .085, .085, 5, .012, ROPE)
    hoist.hook(M, (b[0], 0, 2.16), .075, .016, RUST, "bar")
    # the walls of the cut and what lies round it
    x0, x1, d = land.PIT["w"][0], land.PIT["w"][1], land.PIT["d"]-.55
    zf = land.PIT["z"]-land.YARD["Headframe"][3]
    ring = [(x1, -d), (x1, d)]
    wall = lambda a, b: _lining(M, R, a, b, zf-.2, .0)
    wall((x0, d), (x1, d)), wall((x1, d), (x1, -d)), wall((x1, -d), (x0, -d))
    corner = (x1+.1, x1+1.45)
    for (ax, ay), (bx, by), o, h in (((x0-.2, d), (corner[1], d), (0, 1), .040), ((x1, d+.2), (x1, -d-.2), (1, 0), .052), ((corner[1], -d), (x0-.2, -d), (0, -1), .040)):
        L = math.hypot(bx-ax, by-ay)                         # paving round the cut: one skin, its inner edge a kerb, its outer edge let into the earth
        n = round(L/.55)
        u, o = np.array([(bx-ax)/L, (by-ay)/L]), np.array(o)
        G, C = [], []
        for t in np.linspace(0, L, n+1):
            row = []
            sag = .016*math.sin(t*2.3+ax)+.012*math.sin(t*5.1)
            e = [-.12, -.12, -.07, .55, 1.12, 1.38, 1.62]
            for k, r in enumerate(e):
                p = np.array([ax, ay])+u*t+o*(r+(.05*math.sin(t*3.1+k*2)+.05*math.sin(t*1.3+k) if 2 < k else 0))
                e_ = g(*p)
                z = -.30 if k == 0 else h-.03 if k == 1 else h+sag*.5 if k == 2 else max(h-.02+sag+.010*math.sin(t*4+k*3), e_+.045) if k < 5 else max(h-.05, e_+.035) if k == 5 else min(h, e_)-.60
                row.append((*p, z))
            G.append(row)
            C.append([.55, .85, 1., .92, .95, .82, .5])
        G = np.array(G)
        up = np.cross(G[1, 3]-G[0, 3], G[0, 4]-G[0, 3])[2]
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[n//2], axis=0), axis=1))]
        M.grid(WALL, G, np.array([[((t+ax)/4., (r+ay)/4.) for r in run] for t in np.linspace(0, L, n+1)]), np.array(C), True, flip=bool(up > 0))
        if o[0] == 0:                                        # its end at the stair's head is a wall down into the earth, which falls away there toward the cut
            E = G[0 if ax < bx else -1, 1:]
            F = np.array([E, E*(1, 1, 0)+(0, 0, -.45), E*(1, 1, 0)+(0, 0, -.90)])
            F[1:, :, 0] -= .03
            M.grid(WALL, F, np.array([[(q[1]/4., k*.45/4.) for q in E] for k in range(3)]), np.array([.9, .7, .45])[:, None]*np.ones(len(E)), False, flip=bool(np.cross(F[1, 0]-F[0, 0], F[0, 1]-F[0, 0])[0] < 0))
        for i in range(0, n, 3):                             # it spans the gap between the wall and the earth behind it: it carries whoever walks there
            for lo_, hi_ in ((1, 4), (4, 6)):
                q = G[[i, i, min(i+3, n), min(i+3, n)], [lo_, hi_, hi_, lo_]]
                M.hull([p-[0, 0, dz] for p in q for dz in (0., .22)])
    # the stair: broad cut steps, worn in the middle, and boards on the last of them
    n = 9
    zs = np.linspace(0, zf, n+1)
    run = (-2.15-x0)/n
    for i in range(n):
        xa, xb, z = x0+i*run, x0+(i+1)*run, zs[i+1]
        Y = np.linspace(-d-.02, d+.02, 7)
        dip = lambda y: -.035*math.exp(-(y/.55)**2)
        tread = np.array([[(x, y, z+dip(y)+(.012 if k == 0 else 0)) for y in Y] for k, x in enumerate((xa, xb))])
        M.grid(WALL, tread, tread[..., :2]/4., .95, False, flip=True)
        rise = np.array([[(xa, y, zs[i]+dip(y) if k else z+dip(y)) for y in Y] for k in (0, 1)])
        M.grid(WALL, rise, np.stack([rise[..., 1]/4., rise[..., 2]/4.], -1), .55, False, flip=False if np.cross(rise[0, 1]-rise[0, 0], rise[1, 0]-rise[0, 0])[0] > 0 else True)
    M.hull([(x0-.05, y, z) for y in (-d, d) for z in (0, -.4)]+[(-2.15, y, z) for y in (-d, d) for z in (zf, zf-.4)])
    # floor, then the portal under the deck: posts, a lintel, and the dark
    M.poly(WALL, [(-2.2, -d, zf), (x1, -d, zf), (x1, d, zf), (-2.2, d, zf)], None, .5)
    px = -.95
    for y in (-.98, .98):
        craft.member(M, (px, y, zf-.1), (px, y, .12), .26, .26, T, "beam0", col=.8, arris=.018)
    craft.member(M, (px, -1.62, .25), (px, 1.62, .25), .30, .28, T, "beam1", col=.85, arris=.018)       # it stands over the deck as a kerb: 2.2 metres clear under it
    dark(M, *[np.array(p) for p in ((px+.35, d, zf), (px+.35, -d, zf), (px+.35, -d, .05), (px+.35, d, .05))])
    # the deck over the shaft, with its square hole and the coaming round it
    for x in np.arange(px+.10, x1+.1, .245):
        for a, b in (((-d-.3, -.72), (.72, d+.3)) if sx-.72 < x < sx+.72 else ((-d-.3, d+.3),)):
            board(M, (x, a+R.uniform(-.05, .05), .075), (x, b+R.uniform(-.05, .05), .075), .235, .055, R, arris=.007)
    for a, b in (((sx-.78, -.8), (sx+.78, -.8)), ((sx-.78, .8), (sx+.78, .8)), ((sx-.8, -.72), (sx-.8, .72)), ((sx+.8, -.72), (sx+.8, .72))):
        craft.member(M, (*a, .22), (*b, .22), .13, .24, T, "beam0", col=.85, arris=.012)
    dark(M, *[np.array(p) for p in ((sx-.75, -.75, -.25), (sx+.75, -.75, -.25), (sx+.75, .75, -.25), (sx-.75, .75, -.25))])
    M.solid(((px+.40+x1)/2, 0, .065), (x1-px-.40, 2*d+.6, .075))
    M.solid(((x1-2.2)/2, 0, zf-.15), (x1+2.2, 2*d, .30))          # the floor of the cut
    M.solid((px, 0, .25), (.30, 3.2, .28))
    for u, v, w, d_ in ((0, -.8, 1.7, .14), (0, .8, 1.7, .14), (-.8, 0, .14, 1.46), (.8, 0, .14, 1.46)):       # the coaming, as high as it is drawn; in it the deck's own solid lies a hand over the dark
        M.solid((sx+u, v, .17), (w, d_, .34))
    M.solid((low[0], 0, .66), (.3, 1.4, 1.05))
    # a rail along the cut, on the side people pass
    for s in (-1, 1):
        L = []
        for x in (x0+.1, x0+1.7, -2.3, -.9):
            p = np.array([x, s*(d+.28), 0.])
            beam(M, p-[0, 0, .2], p+[R.uniform(-.03, .03), 0, 1.05], .10, .10, R, S=O)
            L.append(p+[0, 0, .92])
        craft.rope(M, craft.smooth_path([q-[0, 0, .06*(k % 2)] for k, q in enumerate(L)], .5), .024, ROPE)
        M.hull([q+[0, o, z] for q in (L[0], L[-1]) for o in (-.04, .04) for z in (-.9, .05)])
    for x, y in ((x1+1.6, 2.2), (x1+1.2, -2.5), (-6.3, 2.4)):  # what falls from the bucket
        lump(M, R, (x, y, g(x, y)-.02), R.uniform(.35, .6), .16, mat=SALT)
        for _ in range(5):
            q = R.uniform(.06, .15)
            stone(M, (x+R.uniform(-.8, .8), y+R.uniform(-.6, .6), g(x, y)), (q, q*.8, q), R, 1., SALT)
    return M


def _lash(M, p, n, timbers, r):
    """One turn of rope drawn tight round two timbers, in the plane through p square to n. A timber: (a point of it, its way, across, up), the last two as half widths."""
    from shapely.geometry import MultiPoint
    n = unit(n)
    a = unit(np.cross(n, (0, 0, 1)))
    b = np.cross(n, a)
    Q = []
    for c, d, s, u in timbers:
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = np.asarray(c)+s*i+u*j
            q = q+d*((p-q) @ n)/(d @ n)-p
            Q.append((q @ a, q @ b))
    ring = np.array(MultiPoint(Q).convex_hull.buffer(r*.75, quad_segs=1).exterior.coords)
    craft.rope(M, [p+a*x+b*y for x, y in ring], r, ROPE, sides=4, tail=False)


def _lining(M, R, a, b, z0, z1):
    """Dry fieldstone facing the cut, its top uneven."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b-a)
    n = max(2, round(L/.7))
    d = (b-a)/L
    m = np.array([d[1], -d[0]])                              # into the cut
    G = np.array([[(*(a+d*L*t/n+m*(.03*math.sin(t*2.1+q*1.7))), z0+(z1-z0)*q/3) for q in range(4)] for t in range(n+1)])
    UV = np.array([[(L*t/n/4.+a[0], (z1-z0)*q/12.) for q in range(4)] for t in range(n+1)])
    up = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ np.r_[m, 0]
    M.grid(WALL, G, UV, np.array([.35, .5, .68, .85])[None].repeat(n+1, 0), True, flip=bool(up < 0))


def bucket(M, R, top):
    """A great staved bucket, two iron hoops, its bail on a hook."""
    x, y, z = top
    n = 12
    A = np.linspace(0, math.tau, n+1)
    r0, r1, h = .40, .50, .80
    for a in (A[:-1]+A[1:])/2:                              # staves, each a board that leans out
        o = np.array([math.cos(a), math.sin(a), 0])
        board(M, (x, y, z-1.15)+o*(r0-.02), (x, y, z-1.15+h+R.uniform(-.015, .015))+o*(r1-.02), .235, .04, R, up=o)
    M.poly(OLD, [(x+r0*math.cos(t), y+r0*math.sin(t), z-1.15) for t in A[:-1]][::-1], None, .4)
    M.poly(SALT, [(x+.44*math.cos(t), y+.44*math.sin(t), z-1.15+.58+.05*math.sin(3*t)) for t in A[:-1]], None, .9)
    for q in range(5):
        stone(M, (x+R.uniform(-.24, .24), y+R.uniform(-.24, .24), z-1.15+.58), (.13, .1, .13), R, 1., SALT)
    for zz, r in ((.12, r0+.018), (.62, r1-.012)):
        hoist.ring(M, (x, y, z-1.15+zz), (0, 0, 1), r+.006, .012, .05, RUST, "strap", n=14)
    bail = [np.array([x, y+s*.50, z-1.15+.66+.0]) for s in (-1,)]+[np.array([x, y+.5*math.sin(t), z-1.15+.70+.42*math.cos(t)]) for t in np.linspace(-1.4, 1.4, 9)]+[np.array([x, y+.50, z-1.15+.66])]
    craft.rope(M, bail, .016, RUST, "bar", sides=5)


# ---- the overseer's hut -----------------------------------------------------------------------------------------------------------------------------------

HT = dict(x=3.0, y=2.3, wall=2.55)
HW, HH = 1.15, 2.25
WINDOW = (-3.0, -.35, 1.0)                                   # in the wall that looks west, on the shed: its middle


def hut():
    """One room. A battered stone foot as high as a man's belt, tarred boards over it, and a roof of shingles that closes like a wing-case. The door is on the pans' side."""
    M = mesh.Mesh()
    R = rand("hut")
    X, Y, W = HT["x"], HT["y"], HT["wall"]
    g = lambda x, y: ground("Hut", x, y)
    dx = DOORS["Hut"][0]
    w = .95
    gap = [(X-(dx+HW/2)-.18, X-(dx-HW/2)+.18, w-.05, HH+.1)]
    # the stone foot, cut for the door
    e = .18
    o = 1+0*e
    ring = [(dx-HW/2-.18, Y+e), (-X-e, Y+e), (-X-e, -Y-e), (X+e, -Y-e), (X+e, Y+e), (dx+HW/2+.18, Y+e)]
    P = []
    for a, b in zip(ring, ring[1:]):
        a, b = np.array(a), np.array(b)
        k = max(1, round(np.linalg.norm(b-a)/.7))
        P += [a+(b-a)*t/k for t in range(k)]
    P = np.array(P+[ring[-1]])
    D = unit(np.gradient(P, axis=0))
    N = np.stack([D[:, 1], -D[:, 0]], -1)
    if (N*P).sum(-1).mean() < 0:
        N = -N
    prof = [(.20, None), (.11, .35), (.04, w-.07), (-.02, w), (-.30, w+.02)]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    G = np.array([[(*(P[i]+N[i]*(q+.02*math.sin(s[i]*3.7+k*2))), (min(-.1, g(*P[i]))-.3 if z is None else z+.02*math.sin(s[i]*2.9+k))) for k, (q, z) in enumerate(prof)] for i in range(len(P))])
    up = np.cross(G[1, 1]-G[1, 0], G[2, 0]-G[1, 0]) @ np.r_[N[1], 0]
    M.grid(WALL, G, np.array([[(s[i]/4.+.3, v) for v in (.1, .24, .38, .41, .48)] for i in range(len(P))]), np.array([.45, .75, .95, 1., .8])[None].repeat(len(P), 0), True, flip=bool(up < 0))
    for i in (0, -1):
        r = [*G[i], np.array([G[i][-1][0], G[i][-1][1], -.3])]
        q = np.array([1 if i else -1, 0, 0])*-1
        if np.cross(r[1]-r[0], r[2]-r[0]) @ q < 0:
            r = r[::-1]
        M.poly(WALL, r, None, .8)
    win = [(Y-WINDOW[1]-.45, Y-WINDOW[1]+.45, 1.02, 1.98)]
    for a, b, out, gp in (((X, Y), (-X, Y), (0, 1), gap), ((-X, Y), (-X, -Y), (-1, 0), win), ((-X, -Y), (X, -Y), (0, -1), []), ((X, -Y), (X, Y), (1, 0), [])):
        backing(M, a, b, w-.05, W+.35, out, gp)
        boarded(M, R, a, b, w-.03, W+.3, out, gaps=gp, col=(.7, 1.))
    for x in (-X, X):                                        # corner posts carved in three swellings, as the House cuts them
        for y in (-Y, Y):
            p = np.array([x+math.copysign(.05, x), y+math.copysign(.05, y), 0])
            craft.member(M, p+[0, 0, w], p+[0, 0, W+.1], .21, .21, T, "beam0", col=.9, arris=.02)
            for z in (w+.35, (w+W)/2+.1, W-.18):
                craft.turned(M, p+[0, 0, z-.07], (0, 0, 1), [(0, .13), (.04, .165), (.10, .165), (.14, .13)], T, "beam1", 8)
    door_frame(M, R, dx, Y+.10, 1, HW, HH, S=T, deep=.34)
    dark(M, *[np.array(p) for p in ((dx+HW/2+.02, Y-.10, 0), (dx-HW/2-.02, Y-.10, 0), (dx-HW/2-.02, Y-.10, HH+.02), (dx+HW/2+.02, Y-.10, HH+.02))])
    for k in range(2):                                       # two steps up from the yard
        q = [(dx-.85-k*.1, Y+.42+k*.34), (dx+.8+k*.12, Y+.40+k*.34), (dx+.86+k*.1, Y+.78+k*.34), (dx-.8-k*.14, Y+.80+k*.34)]
        z = -.05-k*.12
        p = [np.array([*v, z]) for v in q]
        M.poly(WALL, p, None, 1.)
        for i in range(4):
            j = (i+1) % 4
            M.quad(WALL, p[i]-[0, 0, .4], p[j]-[0, 0, .4], p[j], p[i], None, .7)
    # the window on the shed: a deep frame, leaded panes that carry the lamp's light, two leaves folded back
    wx, wy, wz = -X-.02, WINDOW[1], 1.5
    q = lambda y, z, o: np.array([wx-o, wy+y, z])
    M.quad(PANE, q(.42, 1.06, -.03), q(-.42, 1.06, -.03), q(-.42, 1.94, -.03), q(.42, 1.94, -.03), [(0, 0), (1, 0), (1, 1), (0, 1)], 1.)
    for z in (1.0, 2.0):
        craft.member(M, q(-.60, z, .05), q(.60, z, .05), .24, .12, T, "beam0", col=.9, arris=.012)
    for y in (-.48, .48):
        craft.member(M, q(y, 1.0, .05), q(y, 2.0, .05), .11, .20, T, "beam1", up=(1, 0, 0), col=.9, arris=.012)
        sgn = math.copysign(1, y)
        craft.member(M, q(y+sgn*.33, 1.03, .10), q(y+sgn*.33, 1.97, .10), .46, .035, T, "board1", up=(1, 0, 0), col=.8)
        for z in (1.2, 1.8):
            craft.member(M, q(y+sgn*.10, z, .13), q(y+sgn*.56, z, .13), .05, .012, FE, "strap", up=(1, 0, 0), arris=0.)
    at = hull_roof(M, R, X+.95, Y+.95, W-.18, 1.95, nx=16, blunt=5., mat="plate")
    # its spine: a carved timber that rises at both ends like the tail of an insect
    P = [at(s, 0, 1, .10)+[0, 0, .10*abs(s)] for s in np.linspace(-.90, .90, 9)]
    P = [P[0]+[-.45, 0, .42], P[0]+[-.22, 0, .12], *P, P[-1]+[.22, 0, .12], P[-1]+[.45, 0, .42]]
    craft.bent(M, craft.smooth_path(P, .5), .15, .22, T, "beam0", arris=.03, col=.95)
    # a pipe of clay through the roof, for his brazier
    c = np.array([1.5, .55, 0])
    craft.turned(M, c+[0, 0, 3.4], (0, 0, 1), [(0, .17), (1.05, .13), (1.10, .19), (1.22, .19), (1.26, .13)], craft.Stock(WALL, {"all": (.1, .5)}, 4., "stone"), "all", 10, col=(.75, .52, .40))
    feet(M, 4, [(-X-.30, -Y-.30), (X+.30, -Y-.30), (X+.30, Y+.30), (-X-.30, Y+.30)], g, gaps=[(dx, Y+.3, 1.1)])
    wall_solid(M, X+.2, Y+.2, -.15, W+.15)
    roof_solid(M, at)
    return M


# ---- the bunk shed ----------------------------------------------------------------------------------------------------------------------------------------

SH = dict(x=4.3, y=2.6)
SW, SHH = 1.15, 2.2


def shed():
    """Reed walls lashed to poles, a slack reed roof, no window. The bar and the lock are outside."""
    M = mesh.Mesh()
    R = rand("shed")
    X, Y = SH["x"], SH["y"]
    g = lambda x, y: ground("Shed", x, y)
    dx = DOORS["Shed"][0]
    for p, q, out, gap in (((-X, -Y), (X, -Y), (0, -1), (dx+X-SW/2-.12, dx+X+SW/2+.12)), ((X, Y), (-X, Y), (0, 1), None), ((X, -Y), (X, Y), (1, 0), None), ((-X, Y), (-X, -Y), (-1, 0), None)):
        p, q, o = np.array(p), np.array(q), np.array(out)
        L = np.linalg.norm(q-p)
        d = (q-p)/L
        spans = [(0, L)] if gap is None else [(0, gap[0]), (gap[1], L)]
        for i, (s0, s1) in enumerate(spans):                 # upright reed, sewn in bundles
            u0, u1 = p+d*s0+o*.045, p+d*s1+o*.045
            foot = min(g(*(p+d*s)) for s in np.linspace(s0, s1, 7))-.08
            u0, u1 = u0-d*(.045 if s0 == 0 else 0), u1+d*(.045 if s1 == L else 0)          # to the corner, where the next wall meets it
            z = min(foot, -.05)
            cover.reed_wall(M, *((u1, u0) if np.cross(u1-u0, o) > 0 else (u0, u1)), z, 2.24-z, ROPE, both=False, ragged=.05, seed=10+i, ties=())
            for z in (.45, 1.05, 1.68):
                P = [np.array([*(p+d*s+o*(.105+.01*math.sin(s*3))), z+.02*math.sin(s*2.3+z)]) for s in np.linspace(s0+.02, s1-.02, max(2, round((s1-s0)/1.1)+1))]
                tube(M, OLD, P, .030, 5, .8, metres=2., around=.08)
                for s in np.linspace(s0+.35, s1-.35, max(2, round((s1-s0)/.85))):
                    wind(M, (*(p+d*s+o*.085), z), (*d, 0), .10, .12, 2, .010, ROPE)
        for s in np.linspace(0, L, round(L/1.75)+1)[:-1]:    # the poles, outside, bark on
            if gap and gap[0]-.1 < s < gap[1]+.1:
                continue
            f = p+d*s+o*(.10 if s == 0 else .19)-d*(.10 if s == 0 else 0)
            t = np.array([*(f-o*.03+d*R.uniform(-.06, .06)*(s > 0)), 2.42 if s else 2.16])    # a corner's stops under the eave, which is low there
            tube(M, OLD, [np.array([*f, g(*f)-.2]), (np.array([*f, 0])+t)/2+[.02, .02, 0], t], [.085, .075, .065], 7, R.uniform(.6, .85), metres=2., around=.14)
            for z in (.45, 1.68):
                wind(M, (*(f-o*.05), z), (0, 0, 1), .20, .22, 3, .013, ROPE)
    door_frame(M, R, dx, -Y-.06, -1, SW, SHH, S=O, deep=.26)
    dark(M, *[np.array(p) for p in ((dx-SW/2-.02, -Y+.12, 0), (dx+SW/2+.02, -Y+.12, 0), (dx+SW/2+.02, -Y+.12, SHH+.02), (dx-SW/2-.02, -Y+.12, SHH+.02))])
    for s in (-1, 1):                                        # the iron hooks that hold the bar
        x = dx+s*(SW/2+.09)
        y = -Y-.06-.19
        craft.member(M, (x, y+.02, .93), (x, y+.02, 1.27), .09, .014, RUST, "strap", up=(0, 1, 0), arris=0.)
        craft.member(M, (x, y+.03, 1.0), (x, y-.11, 1.0), .07, .016, RUST, "strap", arris=0.)
        craft.member(M, (x, y-.105, .99), (x, y-.105, 1.17), .07, .014, RUST, "strap", up=(0, 1, 0), arris=0.)
    at = hull_roof(M, R, X+.75, Y+.75, 2.12, 1.45, nx=14, blunt=7., patch=((.4, .55, .10, .2, -1), (-.35, .3, .12, .15, 1)), sag=.22)
    wall_solid(M, X+.05, Y+.05, -.2, 2.4)
    roof_solid(M, at)
    return M


def shed_bar():
    """The bar across the shed's door, in its hooks, and the lock on it. x along the door, from its middle."""
    M = mesh.Mesh()
    craft.member(M, (-SW/2-.34, 0, 0), (SW/2+.30, 0, .012), .11, .13, O, "beam0", col=.95, arris=.012)
    for x in (-SW/2-.16, SW/2+.14):
        craft.hoop(M, (x, 0, .005), (1, 0, 0), .11, .13, .05, RUST, "strap")
    hoist.plate(M, (.36, -.062, -.13), (0, -1, 0), [(-.06, -.09), (.06, -.09), (.075, .02), (.05, .085), (-.05, .085), (-.075, .02)], .05, RUST, "plate")
    craft.rope(M, [np.array([.36+.05*math.cos(t), -.085, -.05+.075*math.sin(t)]) for t in np.linspace(0, math.pi, 8)], .010, FE, "bar", sides=5)
    M.solid((0, 0, 0), (SW+.6, .12, .14))
    return M


# ---- the diggers' fire ------------------------------------------------------------------------------------------------------------------------------------

def cook_fire():
    """A ring of blackened stones in a trodden hollow, a pole over it on two forks, and what six can sit on: two logs, two blocks of salt, a stone."""
    M = mesh.Mesh()
    R = rand("cookfire")
    g = lambda x, y: ground("CookFire", x, y)
    for a in np.linspace(0, math.tau, 12)[:-1]:
        q = R.uniform(.12, .19)
        stone(M, (.60*math.cos(a), .55*math.sin(a), g(.6*math.cos(a), .55*math.sin(a))-.03), (q*1.2, q, .20+R.uniform(-.03, .05)), R, R.uniform(.35, .7))
    A = np.linspace(0, math.tau, 13)[:-1]
    G = [(.5*math.cos(a)*(1+.1*math.sin(3*a)), .47*math.sin(a), g(0, 0)+.03) for a in A]
    M.poly(WALL, G, None, (.12, .11, .10))
    for i in range(6):                                       # charred ends of the last logs
        a = i*1.05+R.uniform(-.2, .2)
        tube(M, OLD, [np.array([.50*math.cos(a), .48*math.sin(a), g(0, 0)+.09]), np.array([.08*math.cos(a), .08*math.sin(a), g(0, 0)+.16])], [.055, .045], 6, .22, metres=2., around=.1, cap=True)
    for s in (-1, 1):
        x = s*1.02
        tube(M, OLD, [np.array([x, .05*s, g(x, 0)-.3]), np.array([x*.98, .03*s, .7]), np.array([x*1.0, 0, 1.42])], [.05, .045, .04], 6, .7, metres=2., around=.1)
        tube(M, OLD, [np.array([x*.99, 0, 1.15]), np.array([x*1.0, .10, 1.34]), np.array([x*1.0, .16, 1.50])], [.035, .03, .02], 5, .7, metres=2., around=.08)
    tube(M, OLD, [np.array([-1.3, .06, 1.33]), np.array([0, .05, 1.28]), np.array([1.32, .06, 1.33])], .036, 6, .55, metres=2., around=.1)
    chain = [np.array([.02, .05, 1.26]), np.array([.02, .05, .98])]
    craft.chain(M, chain, RUST, "bar", link=.07, bar=.007)
    hoist.hook(M, (.02, .05, .93), .035, .008, RUST, "bar")
    for x, y, a, L in ((.1, -1.75, .05, 2.1), (-1.95, .35, 1.45, 1.8)):      # logs squared on top by sitting
        d = np.array([math.cos(a), math.sin(a), 0])
        c = np.array([x, y, 0])
        z = max(g(*(c+d*t)[:2]) for t in (-L/2, 0, L/2))
        P = [c+d*t+[0, 0, z+.17] for t in np.linspace(-L/2, L/2, 5)]
        tube(M, OLD, P, [.20, .21, .205, .195, .185], 14, .8, metres=2., around=.35, flat=((0, 0, 1), .86), cap=True)
        M.solid((x, y, z+.16), (L, .4, .36), a)
        for t in (-L*.3, L*.33):
            stone(M, (*(c+d*t+np.array([-d[1], d[0], 0])*.2)[:2], z-.05), (.14, .12, .14), R, .7)
    q = np.random.default_rng(12)
    for x, y, a, wx, wy, tall, slope in ((1.75, -.75, .4, .37, .25, .84, .05), (1.9, .55, 1.1, .27, .25, 1.08, -.03), (.35, 1.85, 2.2, .33, .28, .93, .07)):     # one long and low, one upright, one worn aslant: lumps of rock salt, rubbed round and hollowed by those who sit on them
        z = g(x, y)
        A = np.linspace(0, math.tau, 13)
        lob = 1+.10*np.sin(2*A+a)+.07*np.sin(3*A+a*3)
        rows = []
        for h, r in ((-.12, .96), (.03, 1.04), (.17, 1.05), (.31, .99), (.40, .84), (.415, .55), (.385, .05)):
            e = r*lob*(1+q.uniform(-.035, .035, 13))
            u, v = wx*e*np.cos(A), wy*e*np.sin(A)
            rows.append(np.stack([x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a), z+h*(tall if h > 0 else 1)+(slope*u/wx if h > .2 else 0)+q.uniform(-.012, .012, 13)*(h < .4)], -1))
        G = np.array(rows)
        G[:, -1] = G[:, 0]
        n_ = np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0]) @ (G[2, 0]-[x, y, z+.17])
        M.grid(SALT, G, np.array([[(t*.30/2.6+a, h/2.6) for t in A] for h in (0, .12, .26, .40, .52, .62, .74)]), np.array([.45, .66, .84, .95, 1., 1., .95])[:, None].repeat(13, 1), True, flip=bool(n_ < 0))
        M.solid((x, y, z+.2*tall), (wx*1.75, wy*1.75, .41*tall), a)
    M.solid((0, 0, g(0, 0)+.05), (1.1, 1.0, .2))
    return M


def way_dark():
    """The black of a passage, by itself: the door that a player goes through where there is no leaf. It stands on its foot and looks along +y."""
    M = mesh.Mesh()
    dark(M, *[np.array(p) for p in ((.95, 0, 0), (-.95, 0, 0), (-.95, 0, 2.2), (.95, 0, 2.2))])
    M.solid((0, -.10, 1.1), (1.9, .16, 2.2))
    return M


# where a passage begins, in its own piece's metres: (piece, x, y, z, turn, scale)
DARKS = dict([("coldbrine/headframe", ("Headframe", -.62, 0., None, math.pi/2, 1.)), ("coldbrine/hollow", ("Hollow", -4.95, .75, .06, -math.pi/2, 1.25)), ("coldbrine/older-shaft", ("Adit", -2.62, 0., -.02, -math.pi/2, 1.2))])


def dark_site():
    out = []
    for slot, (n, x, y, z, a, s) in DARKS.items():
        q = land.YARD[n] if n in land.YARD else (*(land.HOLLOW if n == "Hollow" else land.ADIT)["at"], (land.HOLLOW if n == "Hollow" else land.ADIT)["turn"], (land.HOLLOW if n == "Hollow" else land.ADIT)["floor"])
        z = land.PIT["z"]-q[3]+.004 if z is None else z
        c, t = math.cos(q[2]), math.sin(q[2])
        out.append((slot, ("Dark", q[0]+x*c-y*t, q[1]+x*t+y*c, q[2]+a, q[3]+z, s)))
    return out


def pieces():
    return dict(PanHouse=pan_house(), Headframe=headframe(), Hut=hut(), Shed=shed(), CookFire=cook_fire(), PanHouseDoor=leaf(DW, DH, T, seed=1), HutDoor=leaf(HW, HH, T, seed=2), ShedDoor=leaf(SW, SHH, O, "shed", seed=3), ShedBar=shed_bar(), Dark=way_dark())


def pieces_leaf(k):
    return dict(PanHouseDoor=lambda: leaf(DW, DH, T, seed=1), HutDoor=lambda: leaf(HW, HH, T, seed=2), ShedDoor=lambda: leaf(SW, SHH, O, "shed", seed=3))[k]()


def leaves():
    """Each leaf in its frame: (piece, building, x, y, turn, z) in the building's metres. A leaf's x runs from its hinge and its +y looks out."""
    a, b, c = DOORS["PanHouse"], DOORS["Hut"], DOORS["Shed"]
    return [("PanHouseDoor", "PanHouse", a[0]+DW/2, a[1]+.0, math.pi, 0.), ("HutDoor", "Hut", b[0]-HW/2, b[1]+.04, 0., 0.), ("ShedDoor", "Shed", c[0]+SW/2, c[1]+.02, math.pi, 0.), ("ShedBar", "Shed", c[0], c[1]-.06-.27, 0., 1.085)]


def on(n, x, y, z=0.):
    X, Y, a, z0 = land.YARD[n]
    c, s = math.cos(a), math.sin(a)
    return X+x*c-y*s, Y+x*s+y*c, z0+z


def site():
    out = [(n, *land.YARD[n][:3], land.YARD[n][3], 1.) for n in ("PanHouse", "Headframe", "Hut", "Shed", "CookFire")]
    for k, n, x, y, t, z in leaves():
        p = on(n, x, y, z)
        out.append((k, p[0], p[1], land.YARD[n][2]+t, p[2], 1.))
    return out+[r for _, r in dark_site()]


if __name__ == "__main__":
    for k, m in pieces().items():
        lo, hi = m.bounds()
        print(k, m.count, lo.round(2), hi.round(2))
