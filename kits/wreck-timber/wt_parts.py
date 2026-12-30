"""The outside of the wreck-timber kit: hulls dressed as houses, stern fronts, rig, walks and gear. Every call returns a Mesh in metres.

One snap rule: hulls are sawn at frames, every 1.2 m, so any cut meets any other and takes the same face, floor and lining. Doors are 1.15
by 2.05. Walks are 1.8 or 2.4 wide with their boards at any height. A hull stands on its foot at z = 0 after `pose`.
"""
import math
import numpy as np
from shapely.geometry import Point, Polygon, box
from wt_stock import *  # noqa: F401,F403
from wt_stock import BR, D, F, G, GD, GL, FE, N, O, WEED, NET, S as SALTW, T as TARW
from lite import cover, craft, hull, wares, works
from lite.hull import Hole, Lines, pose
from lite.mesh import Mesh
Z = np.array([0, 0, 1.]); arr = lambda *v: np.array(v, float); DOOR = (1.15, 2.05)
SKIFF, SMACK, LUGGER, SHIP, BARGE = (lambda: Lines(7., 2.7, 1.25, .12, 'boat', (.25, .35))), (lambda: Lines(11.5, 4.6, 2.55, .25, 'boat', (.25, .45))), (lambda: Lines(17., 6.6, 3.7, .45, 'ship', (.3, .5))), (lambda: Lines(31., 9.2, 6.0, 1.0, 'ship', (.6, .9))), (lambda: Lines(15., 4.6, 1.7, .25, 'flat', (0, 0)))


def timber(m, a, b, w, h, st, seed=0, col=.92, **k): craft.member(m, a, b, w, h, st, f'beam{seed % 2}', arris=k.pop('arris', .012), col=col, seed=seed, **k)
def plank(m, a, b, w, t, st, seed=0, col=.92, **k): craft.member(m, a, b, w, t, st, f'board{seed % 4}', arris=k.pop('arris', .004), col=col, seed=seed, **k)


# ------------------------------------------------------------------------------------------------ hulls
def shell(L, P, holes=(), lost=None, x0=None, x1=None, inner=False, strake=.30, step=hull.STEP, lap=.014, bands=True, rails=True, wales=(.52, .74), keel=True, rudder=False, helm=.86, seed=0, stem=True, q1=1., patches=0, iron=True):
    """A hull's outside in a people's set: skin, wales, cap rail, keel, stem, and canvas or plank patches nailed over old damage."""
    m = Mesh(); a, b = -L.H if x0 is None else x0, L.H if x1 is None else x1; hull.planking(m, L, P.hull, a, b, holes=holes, lost=lost, strake=strake, step=step, inner=inner, lap=lap, q1=q1, col=P.tone, seed=seed, tints=P.skin)
    hull.spine(m, L, P.trim, w=.10+L.B*.02, keel=keel, stem=stem and b > L.H-.1, stern=a < -L.H+.1, rudder=rudder, helm=helm, col=.85*P.tone, iron=P.metal if iron else None, x0=max(a, -L.H*.94), x1=min(b, L.H*.88)); big = L.B > 5; g = np.random.default_rng(seed+8)
    def run(q, s, w, t, col):
        X = L.stations(a, b, 1.2); keep = []
        for x in X:
            z = float(L.z(x, q)); cut = any(h.side == s and h.x0-.05 < x < h.x1+.05 and h.z0-.1 < z < h.z1+.1 for h in holes) or lost is not None and lost(x, z, .5)
            if cut:
                if len(keep) > 1: craft.bent(m, keep, t, w, P.trim, 'beam0', up=Z, arris=.012, col=col)
                keep = []
            else: keep.append(L.skin(x, z, s, t*.35))
        if len(keep) > 1: craft.bent(m, keep, t, w, P.trim, 'beam0', up=Z, arris=.012, col=col)
    for s in (-1, 1):
        for q in wales if big else wales[1:]: run(q, s, .16 if big else .11, .10 if big else .07, .80*P.tone)
        if rails and q1 == 1.: run(.995, s, .09, .24 if big else .15, .95*P.tone)
        for _ in range(patches):
            x, q = g.uniform(a+1.2, b-2.4), g.uniform(.25, .7); w = g.uniform(.8, 1.5); z = float(L.z(x, q))
            if any(h.side == s and h.x0-1.6 < x < h.x1+.4 for h in holes) or lost is not None and lost(x, z, .3): continue
            if g.random() < .9: from wt_dress import patch; patch(m, L, P, x+w/2, q, s, w+.2, 2+int(g.random() < .5), int(g.integers(99)))
            else: quilt(m, L, P.patch, x, x+w, q, q+.16, s, .035, sag=0, seed=int(g.integers(99))); [craft.pin(m, L.skin(u, L.z(u, v), s, .02), L.skin(u, L.z(u, v), s, .052), .016, P.metal, 'worn', 5, (False, True)) for u in np.linspace(x+.05, x+w-.05, 5) for v in (q+.006, q+.154)]; [craft.bent(m, [L.skin(u, L.z(u, v), s, .042) for u in np.linspace(x, x+w, 5)], .012, .045, P.deck, 'edge', up=Z, arris=0, col=.7) for v in (q+.004, q+.156)]
    return painted(m, L, P, wales) if bands else m


def painted(m, L, P, wales=(.52, .74)):
    """A hull's paint, worn: pitch below the lower wale, her people's colour between the wales, bare above."""
    for rows in m.parts.get(P.hull.mat, []), :
        for i, (V, U, C, N_) in enumerate(rows):
            x, y, z = V[..., 0], np.abs(V[..., 1]), V[..., 2]; a, b = (L.z(np.clip(x, -L.H, L.H), q) for q in wales); worn = .55+.45*np.sin(x*2.1+z*7)*np.sin(x*.7-z*3.1); k = ((z > a) & (z < b))[..., None]*np.clip(worn, .45, .97)[..., None]; C = C*np.where((z < a)[..., None], P.pitch, 1.); rows[i] = (V, U, np.clip(C*(1-k)+C*k*np.array(P.paint), 0, 1), N_)
    return m


def castle(L, P, x0, x1, high, holes=(), stern_too=True, seed=0, strake=.36, step=2.4, inner=True):
    """A raised end over the rail: (the Lines with the raised rail, Mesh). The deck on it goes at L.D plus what you raise it by."""
    U = Lines(L.L, L.B, L.D, L.rail+high, L.kind, tuple(L.sheer)); m = Mesh(); c = (x0+x1)/2; q = U.q(c, float(L.top(c))-.10); hull.planking(m, U, P.hull, x0, x1, holes=holes, strake=strake, step=step, q0=q, off=.05, col=.95*P.tone, seed=seed+4, inner=inner, lap=.014, tints=P.skin)
    for s in (-1, 1):
        for v, w, t in ((q+.01, .20, .13), (.995, .26, .12)): craft.bent(m, [U.skin(x, float(U.z(x, v)), s, .07) for x in U.stations(x0, x1, 1.2)], t, w, P.trim, 'beam0', up=Z, arris=.012, col=.85*P.tone)
        for x in np.arange(math.ceil((x0+.15)/1.2), math.floor((x1-.15)/1.2)+1)*1.2:          # a stanchion inside every frame, standing on the deck and carrying the cap
            if not any(h.side == s and h.x0-.12 < x < h.x1+.12 for h in holes): z0_, z1_ = float(L.deck(x))-.15, float(U.top(x)); craft.bent(m, [U.skin(x, z, s, -.09) for z in np.linspace(z0_, z1_, 3)], .16, .15, P.trim, 'beam1', up=(1, 0, 0), arris=.012, col=.9*P.tone)
        m.hull([U.skin(x, z, s, d) for x in (x0, x1) for z in (float(L.deck(x)), float(U.top(x))) for d in (0, -.15)]) if x1-x0 < 4 else [m.hull([U.skin(x, z, s, d) for x in (a, b) for z in (float(L.deck(a)), float(U.top(a))) for d in (0, -.15)]) for a, b in zip(np.linspace(x0, x1, 5), np.linspace(x0, x1, 5)[1:])]
    return U, m


def quilt(m, L, row, x0, x1, q0, q1, side, off=.05, sag=.05, seed=0, rope=None):
    """Canvas laid over the ribs of a hull and tacked down: it hollows between them."""
    X = np.linspace(x0, x1, max(3, round((x1-x0)/.3)+1)); Q = np.linspace(q0, q1, 7); g = np.random.default_rng(seed); XX, QQ = np.meshgrid(X, Q); d = off-sag*np.sin(np.pi*((XX/hull.STEP) % 1))**2+g.normal(0, .006, XX.shape); zz = L.z(XX, QQ); W = L.skin(XX, zz, side, d); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[:, 1], axis=0), axis=1))]
    u = g.random(); high = D.tall(row); uv = np.stack(np.broadcast_arrays((u+(X-x0)/D.metres)[None], D.v(row, .04+.90*np.clip(run/max(high, run[-1]), 0, 1))[:, None]), -1); tone = (1.02-.22*np.sin(np.pi*((XX/hull.STEP) % 1))**2)*g.uniform(.85, 1.02); m.grid(D.mat, W, uv, tone, True, flip=side > 0)
    if rope is not None: craft.rope(m, [p+L.normal(x, z, side)*.01 for p, x, z in zip(W[0], XX[0], zz[0])], .018, rope, sides=4)


def plinth(L, P, z, x0=None, x1=None, gaps=(), sand=.35, seed=0):
    """What a turned hull rests on: short posts under her rail and two boards between, sunk in the sand. z: how high her rail stands. gaps: (side in the world, x0, x1)."""
    m = Mesh(); X = np.arange(math.ceil((-L.H+1.6)/1.8), math.floor((L.H-1.6)/1.8)+1)*1.8; g = np.random.default_rng(seed)
    y = lambda x: float(L.half(x, float(L.top(x))))-.12
    for s in (-1, 1):
        P0 = [arr(x, s*y(x), 0) for x in X]
        for i, p in enumerate(P0):
            if any(q == s and a < p[0] < b for q, a, b in gaps): continue
            works.pole(m, p-Z*.5, p+Z*(z+.10), .11, P.trim, seed=i+seed, col=.8*P.tone); m.solid(p+Z*z/2, (.24, .24, z))
        E = [arr(x, s*(y(x)-.02), 0) for x in L.stations(-L.H+.5, L.H-.5, 1.8, False)]
        for p, q in zip(E, E[1:]):
            if any(k == s and a < (p[0]+q[0])/2+.9 and (p[0]+q[0])/2-.9 < b for k, a, b in gaps):
                for k, a, b in gaps:
                    if k == s and p[0] < a < q[0]: q2 = p+(q-p)*(a-p[0])/(q[0]-p[0]); _skirt(m, P, p, q2, z, g)
                    if k == s and p[0] < b < q[0]: p2 = p+(q-p)*(b-p[0])/(q[0]-p[0]); _skirt(m, P, p2, q, z, g)
                continue
            _skirt(m, P, p, q, z, g)
    return m


def _skirt(m, P, p, q, z, g):
    n = max(1, round((z+.3)/.28))
    for i in range(n): h = -.3+(i+.5)*(z+.34)/n; plank(m, p+Z*(h+g.uniform(-.02, .02))-(q-p)*.03, q+Z*(h+g.uniform(-.02, .02))+(q-p)*.03, .05, .29, P.hull, seed=int(g.integers(99)), col=g.uniform(.65, .95)*P.tone)
    c = (p+q)/2; m.solid((*c[:2], z/2-.1), (np.linalg.norm(q-p), .14, z+.3), math.atan2(*(q-p)[:2][::-1]))


def leaf(P, w=DOOR[0]-.05, h=DOOR[1]-.04, lift=False):
    """A door of ship's plank, hung at x = 0 and shut along +x, its outside to -y. Battens, a ring and a name."""
    m = Mesh(); g = np.random.default_rng(4); n = 4
    for i in range(n): plank(m, (w*(i+.5)/n, 0, 0), (w*(i+.5)/n, 0, h), w/n-.006, .055, P.trim, seed=i, col=g.uniform(.8, 1.05), up=(0, 1, 0))
    for z in (.32, h-.34):
        plank(m, (.03, -.04, z), (w-.05, -.04, z), .025, .11, P.trim, seed=11, col=.7); craft.turned(m, (.0, -.045, z-.06), Z, [(0, .022), (.12, .022)], P.metal, 'worn', 7); plank(m, (.04, .042, z), (w-.04, .042, z), .035, .15, P.trim, seed=7)
        for x in (.18, .5, .8): craft.pin(m, (x, -.04, z), (x, -.057, z), .012, P.metal, 'worn', 5, (False, True))
    A = np.linspace(0, math.tau, 11); craft.rope(m, [(w-.15+.055*math.cos(a), -.052-.012*math.cos(a), h*.47+.055*math.sin(a)) for a in A], .008, P.metal, 'worn', 5, tail=False); craft.member(m, (w-.15, -.034, h*.47+.0), (w-.15, -.034, h*.47+.12), .05, .012, P.metal, 'plate', up=(0, 1, 0), arris=.002)
    m.solid((w/2, 0, h/2), (w, .08, h)); return m


def frame(m, P, at, turn=0., w=DOOR[0], h=DOOR[1], deep=.24, sill=True, st=None):
    """Jambs, head and sill round an opening whose foot is at `at` and whose outside looks along -y turned."""
    f = Mesh(); st = st or P.trim
    for s in (-1, 1): timber(f, (s*(w/2+.07), 0, -.12), (s*(w/2+.07), 0, h+.02), .15, deep, st, seed=s+3, up=(0, 1, 0)); f.solid((s*(w/2+.08), 0, h/2), (.16, deep, h))
    timber(f, (-w/2-.24, 0, h+.09), (w/2+.24, 0, h+.09), deep+.04, .18, st, seed=6)
    if sill: timber(f, (-w/2-.14, 0, -.05), (w/2+.14, 0, -.05), deep+.02, .10, st, seed=8); f.solid((0, 0, -.06), (w+.3, deep, .12))
    m.add(f, at, turn)


def porch(L, P, x, z, side=-1, w=DOOR[0], h=DOOR[1], out=.30, hood=1.1, sail=True, floor=0.):
    """A doorway in the round flank of a turned hull whose rail stands at z. In the turned hull's own metres: y to the side, z up from the sand.
    Returns (Mesh, (x, y) of the door's plane). Cut her with Hole(side of the ship, ...) from `porch_hole`."""
    m = Mesh(); H = floor+h; yy = lambda x, q: side*float(L.half(x, max(float(L.top(0))+z-q, .02))); ring = np.linspace(floor, H+.20, 7); Y = max(abs(yy(x, q)) for q in ring)+out; top = abs(yy(x, H+.2)); a, b = x-w/2-.14, x+w/2+.14; st = P.hull
    for e, s in ((a, -1), (b, 1)):          # the cheeks close the gap between the upright door and the round side
        for i in range(6):
            q0, q1 = floor-.1+(H+.25-floor)*i/6, floor-.1+(H+.25-floor)*(i+1)/6; d = abs(yy(e, (q0+q1)/2))-.12
            if Y-d > .05: plank(m, (e, side*d, (q0+q1)/2), (e, side*(Y+.02), (q0+q1)/2), .05, q1-q0-.006, st, seed=i, col=.85*P.tone)
        d = abs(yy(e, H))-.1; m.solid((e, side*(Y+d)/2, (floor+H)/2), (.08, max(Y-d, .1), h))
    frame(m, P, (x, side*Y, floor), 0. if side < 0 else math.pi, w, h); r0, r1 = top-.25, Y+hood
    for i in range(6):          # the hood: lapped boards falling outward
        y0 = r0+(r1-r0)*i/6; q = lambda y: H+.62-.40*(y-r0)/(r1-r0); plank(m, (a-.32, side*(y0+.12), q(y0)+.01), (b+.32, side*(y0+.12), q(y0)+.01), (r1-r0)/6+.07, .035, st, seed=i+3, col=(.8+.04*i)*P.tone, up=(0, side*.36, 1))
    for e in (a+.03, b-.03): timber(m, (e, side*(Y-.05), H-.35), (e, side*(r1-.12), q(r1)-.03), .09, .10, P.trim, seed=2); timber(m, (e, side*(r0), H+.55), (e, side*(r1-.05), q(r1)-.045), .08, .09, P.trim, seed=4)
    if sail: m.add(wares.cloth([(a-.36, side*r0, H+.70), (b+.36, side*r0, H+.70), (b+.40, side*(r1+.06), q(r1)+.07), (a-.40, side*(r1+.06), q(r1)+.07)][::1 if side < 0 else -1] if side < 0 else [(b+.36, side*r0, H+.70), (a-.36, side*r0, H+.70), (a-.40, side*(r1+.06), q(r1)+.07), (b+.40, side*(r1+.06), q(r1)+.07)], D, P.sail, sag=.02, hem='swag', drop=.26, swag=.05, tie=P.fibre, held=True))
    return m, (x, side*Y)


def porch_hole(L, x, z, side=-1, w=DOOR[0], h=DOOR[1], floor=0.):
    """The hole to cut in the ship's own frame. Turned keel up, the world's right side is her left."""
    t = float(L.top(0))+z; return Hole(-side, x-w/2-.13, x+w/2+.13, t-floor-h-.2, t+9)


def skylight(L, P, x, q, side, w=.8, high=.55, z=None):
    """A square light let into a hull's skin, its frame following her side: (Mesh, Hole, where the day or the lamp behind it is)."""
    m = Mesh(); z0 = float(L.z(x, q)); a = L.skin(x, z0, side, .03); n = L.normal(x, z0, side); u = arr(1, 0, 0); v = craft.unit(np.cross(n, u)*side); v = v if v[2] > 0 else -v; pane(m, P, a, u, v, n, w, high); return m, Hole(side, x-w/2, x+w/2, z0-high/2*v[2], z0+high/2*v[2]), a


def pane(m, P, c, u, v, n, w, h, bar=.09, sill=True):
    """A glazed light: c its middle, u along, v up, n out."""
    c, u, v, n = (np.asarray(q, float) for q in (c, u, v, n)); k = lambda a, b, o=0.: c+u*a*w/2+v*b*h/2+n*o; q = [k(-1, -1), k(1, -1), k(1, 1), k(-1, 1)]; t = np.random.default_rng(int(abs(c @ [3, 5, 7])*50)).integers(4, size=2)/4; U = arr(0, w, w, 0)+t[0]; V = arr(0, 0, h, h)+t[1]; right = np.cross(q[1]-q[0], q[2]-q[1]) @ n > 0
    m.quad(P.glass.mat, *(q if right else q[::-1]), np.column_stack((U, V))[::1 if right else -1]); o = n*.03
    for a, b, up in ((k(-1, -1), k(-1, 1), u), (k(1, -1), k(1, 1), u), (k(-1.12, 1), k(1.12, 1), v), (k(-1.12, -1), k(1.12, -1), v)): craft.member(m, a+o, b+o, bar if up is u else .10, .10 if up is u else bar, P.trim, 'beam1', arris=.008, up=n if up is u else v, col=.8)
    if sill: craft.member(m, k(-1.2, -1.14, .09), k(1.2, -1.14, .09), .20, .055, P.trim, 'beam0', arris=.008, up=v, col=.9)


def stern(L, P, lights=((-1, .42), (0, .42), (1, .42)), rows=((.62, .95),), lamp=1, name=0, crown=True, gallery=False, door=False, seed=0, z0=.05):
    """A flat stern as a front: rows of lights between carved posts, her name, a crown and stern lanterns. rows: (height of the middle as a share of her
    deck, height of the light). Returns (Mesh, fires, [(y, z, w, h)] of each light, for the room behind to match)."""
    m = Mesh(); x = -L.H; H, out, fires = [], [], []; big = L.B > 5; face = lambda y, z, o=0.: arr(float(L.rake(x, z))-o, y, z); n = arr(-1, 0, 0); cols = len(lights); W = float(L.half(x, L.D*rows[0][0]))
    for f, h in rows:
        zc = L.D*f; half = float(L.half(x, zc-h/2))-.35; w = min(1.0, 2*half/cols*.68)
        for i in range(cols): y = -half+2*half*(i+.5)/cols; H.append((y-w/2, y+w/2, zc-h/2, zc+h/2)); out.append((y, zc, w, h))
    if door: H.append((-DOOR[0]/2, DOOR[0]/2, door, door+DOOR[1]))
    hull.face(m, L, P.hull, x, z0, float(L.top(x)), -1, H, both=False, upright=False, rim=.20, col=P.tone, seed=seed, solid=False)
    for y, z, w, h in out: pane(m, P, face(y, z, .04), (0, 1, 0), craft.unit(face(0, z+1)-face(0, z)), n, w, h)
    for f, h in rows:
        zc = L.D*f; half = float(L.half(x, zc))-.10
        for dz, t, r in ((-h/2-.22, .17, .16), (h/2+.20, .13, .13)): craft.member(m, face(-half, zc+dz, .06), face(half, zc+dz, .06), r, t, P.trim, 'beam0', arris=.014, col=.85*P.tone)
        for i in range(cols+1): y = (-half+.22)+(2*half-.44)*i/cols; s = min(1, (half-.12)/max(abs(y), .01)); y *= s; craft.turned(m, face(y, zc-h/2-.14, .09), Z, [(0, .07), (.05, .09), (.09, .055), (h*.45, .065), (h*.5, .085), (h*.55, .065), (h+.10, .055), (h+.15, .09), (h+.22, .07)], P.trim, 'beam1', 8, col=.95)
    if gallery:          # a narrow walk under the lights, on brackets
        zc = L.D*rows[-1][0]-rows[-1][1]/2-.34; half = float(L.half(x, zc))+.10; a = face(0, zc)[0]; cover.boards_over(m, box(a-.85, -half, a+.05, half), (0, 1), zc, P.deck, .2, .05); m.solid((a-.42, 0, zc-.05), (.85, 2*half, .1))
        for y in np.linspace(-half+.15, half-.15, 6): craft.bent(m, [(a+.05, y, zc-.75), (a-.25, y, zc-.55), (a-.74, y, zc-.08)], .12, .14, P.trim, 'beam1', up=(0, 1, 0), arris=.012)
        for y in np.linspace(-half+.06, half-.06, round(half*2/.42)): craft.turned(m, (a-.80, y, zc), Z, [(0, .035), (.10, .05), (.34, .028), (.62, .045), (.80, .03)], P.trim, 'beam1', 6)
        for h, t in ((.84, .10), (.04, .07)): craft.member(m, (a-.80, -half, zc+h), (a-.80, half, zc+h), .11, t, P.trim, 'beam0', arris=.012)
        for s in (-1, 1): craft.member(m, (a-.80, s*half, zc+.84), (a+.05, s*half, zc+.84), .10, .10, P.trim, 'beam0', arris=.012)
        m.solid((a-.82, 0, zc+.45), (.1, 2*half, .9))
    t = float(L.top(x))
    if crown:          # the carved head of her stern: a bent bow of board, shells down each side
        W = float(L.half(x, t)); y = np.linspace(-1, 1, 15); up = lambda q: t+(.20+.11*L.B)*(1-np.abs(q)**2.2)+.10*np.cos(q*3*math.pi)*(1-np.abs(q)); head = Polygon([(-W, t-.05), (W, t-.05), *[(q*W, float(up(q))) for q in y[::-1]]]); [hull.boarded(m, head, lambda s_, h_, o_, w=w: np.array([face(a, h, .05+o_ if w > 0 else -.05-o_) for a, h in zip(s_, h_)]), P.trim, .3, False, .8*P.tone, 5, lift=0.) for w in (1, -1)]
        craft.bent(m, [face(q*W, float(up(q))+.02, 0.) for q in y], .20, .13, P.trim, 'beam0', up=(1, 0, 0), arris=.02, col=1.02*P.tone)
        for s in (-1, 0, 1): c = face(s*W*.52, t+(.42 if s == 0 else .26)*L.B/9+.10, .07); fan(m, P, c, n, .10+.030*L.B*(1.25 if s == 0 else .8))
    if name is not None: w = min(2.2, W*1.1); zc = L.D*rows[-1][0]+rows[-1][1]/2+.42 if L.D*rows[-1][0]+rows[-1][1]/2+.7 < t else t-.12; nameboard(m, name, face(0, zc, .14), (0, -1, 0), Z, n, w)
    for i in range(lamp):
        y = 0 if lamp == 1 else (i/(lamp-1)*2-1)*float(L.half(x, t))*.8; h = float(up(y/W)) if crown else t; a = face(y, h, -.02); l, f = sternlamp(P, .7+.05*L.B); m.add(l, a); fires += [dict(q, at=(np.array(q['at'])+a).tolist()) for q in f]
    return m, fires, out


def sternlamp(P, s=1.):
    """A great lantern on a forged stalk: (Mesh, fires), its foot at 0."""
    m = Mesh(); craft.turned(m, (0, 0, -.15), Z, [(0, .05), (.15, .05), (.20, .08), (.24, .035), (.15+.52*s, .028), (.15+.56*s, .05*s), (.15+.62*s+.01, .10*s)], P.metal, 'bar', 8); l, f = wares.lantern('cage', 'rope', P.metal, GL, None, s=1.5*s, drop=0.); lo, hi = l.bounds(); m.add(l, (0, 0, .62*s-lo[2])); return m, [dict(q, at=[q['at'][0], q['at'][1], q['at'][2]+.62*s-lo[2]]) for q in f]


def fan(m, P, c, n, r):
    """A carved shell, seven ribs."""
    n = craft.unit(n); u = craft.unit(np.cross(Z, n)); A = np.linspace(-.1, math.pi+.1, 15); R = [r*(1. if i % 2 else .84) for i in range(15)]; d = [.05 if i % 2 else .015 for i in range(15)]; ring = [c+u*math.cos(a)*q+Z*math.sin(a)*q+n*e for a, q, e in zip(A, R, d)]; o = c+n*.06
    for a, b, i in zip(ring, ring[1:], range(14)): m.tris(P.trim.mat, [o, a, b] if np.cross(a-o, b-o) @ n > 0 else [o, b, a], [(.2, float(P.trim.v('beam1', .5))), (.2+r/2, float(P.trim.v('beam1', .2))), (.2+r/2, float(P.trim.v('beam1', .8)))], 1.12 if i % 2 else .8)
    craft.turned(m, c+n*.02-Z*.02, n, [(0, r*.24), (.05, r*.22), (.08, r*.10)], P.trim, 'beam0', 8)


def nameboard(m, i, c, u, v, n, w=1.8):
    """A name off a lost ship, w long. u the way it reads as you look at it."""
    c, u, v, n = (np.asarray(q, float) for q in (c, u, v, n)); h = w*.125; a, b = N.rows[f'name{i % 8}']; q = [c-u*w/2-v*h/2, c+u*w/2-v*h/2, c+u*w/2+v*h/2, c-u*w/2+v*h/2]; f = n*.035; m.quad(N.mat, *[p+f for p in q], [(0, 1-b), (1, 1-b), (1, 1-a), (0, 1-a)])
    for p, r in zip(q, q[1:]+q[:1]): m.quad(N.mat, p, r, r+f, p+f, [(0, 1-a-.004), (w/2, 1-a-.004), (w/2, 1-a), (0, 1-a)], .5)
    m.quad(N.mat, q[1], q[0], q[3], q[2], [(0, 1-a-.004), (.1, 1-a-.004), (.1, 1-a), (0, 1-a)], .4)


# ------------------------------------------------------------------------------------------------ rig
def mast(P, high, r=.20, foot=-.6, bands=True, top=True, stump=False, seed=0):
    """A made mast from its foot up, square at the heel and round above, banded; a stump ends in splinters."""
    m = Mesh(); n = 5; prof = [(foot+(high-foot)*i/n, r*(1-.38*i/n)) for i in range(n+1)]; craft.turned(m, (0, 0, 0), Z, prof, P.trim, 'beam0', 9, col=.9*P.tone); step = 1.9
    if bands:
        for i, z in enumerate(np.arange(1.2, high-.6, step)): q = r*(1-.38*(z-foot)/(high-foot)); (craft.bind(m, (0, 0, z), Z, q, 5, P.fibre, .014, 9) if i % 2 else craft.turned(m, (0, 0, z-.05), Z, [(0, q+.004), (.012, q+.014), (.088, q+.014), (.10, q+.004)], P.metal, 'strap', 9))
    if stump:
        g = np.random.default_rng(seed)
        for a in np.arange(6): d = arr(math.cos(a), math.sin(a), 0)*r*.35; craft.member(m, (*(d[:2]), high-.25), (*(d[:2]*1.5), high+g.uniform(.15, .7)), .10, .06, P.trim, 'edge', arris=0, col=1.2, taper=.25)
    elif top: craft.turned(m, (0, 0, high), Z, [(0, r*.62), (.05, r*.85), (.12, r*.85), (.2, r*.3)], P.trim, 'beam1', 8)
    m.hull([(q*math.cos(a), q*math.sin(a), z) for z, q in ((foot, r), (high, r*.62)) for a in np.arange(6)*math.pi/3]); return m


def yard(P, w, z, mr=.18, sail='furled', drop=3., seed=0, tilt=0.):
    """A yard across a mast at height z, lying along y, with a sail furled on it or hanging torn."""
    m = Mesh(); c = arr(mr+.12, 0, z); u = arr(0, math.cos(tilt), math.sin(tilt)); g = np.random.default_rng(seed); A = np.linspace(0, math.tau, 9)
    for s in (-1, 1): works.pole(m, c, c+u*s*w/2, .11, P.trim, taper=.55, seed=seed+s, caps=(False, True))
    craft.turns(m, (mr*.5+.02, 0, z), Z, mr+.36, .30, 5, .018, P.fibre)
    if sail == 'furled':
        S = np.linspace(-.92, .92, 23)*w/2; R = np.array([.29*(1-.35*abs(s/w*2)**3)*(1 if i % 3 else .66)*g.uniform(.92, 1.08) for i, s in enumerate(S)]); W = np.array([[c+u*s+arr(-.02+q*math.cos(a), 0, -.17+q*.8*math.sin(a)) for a in A] for s, q in zip(S, R)]); uv = np.stack(np.broadcast_arrays((S/D.metres)[:, None], D.v(P.sail, np.linspace(.06, .9, 9))[None]), -1); m.grid(D.mat, W, uv, np.where(np.arange(23) % 3 == 0, .72, 1.)[:, None]*np.ones(9), True, flip=True)
        for i in range(0, 23, 3): craft.turns(m, c+u*S[i]+arr(-.01, 0, -.08), u, .28, .42, 1, .012, P.fibre)
    elif sail:
        S = np.linspace(-.9, .9, 29)*w/2; rag = np.clip(np.where(g.random(29) < .45, g.uniform(.22, .7, 29), g.uniform(.7, 1.05, 29)), .2, 1.05); Tt = np.linspace(0, 1, 8); W = np.array([[c+u*s*(1-.06*t)+arr(-.05+.45*math.sin(math.pi*t*.8)*(1-(s/w*2)**2), 0, -.10-t*drop*rag[i]*(1-.16*(s/w*2)**2)) for i, s in enumerate(S)] for t in Tt]); uv = np.stack(np.broadcast_arrays((S/D.metres)[None], D.v(P.sail, .05+.88*np.abs((Tt*drop/.95) % 2-1))[:, None]), -1); m.grid(D.mat, W, uv, (1-.15*np.abs(np.sin(S*2.4)))[None]*np.ones((8, 1)), True)
    return m


def shrouds(P, top, feet, rungs=True):
    """The ropes that stay a mast to a side, with rungs that can be climbed: top a point, feet two or more points along her rail."""
    m = Mesh(); top = np.asarray(top, float); feet = [np.asarray(f, float) for f in feet]
    for f in feet: craft.rope(m, [f, f+(top-f)*.5, top], .021, P.fibre, sides=4, tail=False); craft.turned(m, f-Z*.02, craft.unit(top-f), [(0, .05), (.05, .075), (.11, .05)], P.trim, 'beam1', 6)
    if rungs:
        n = int(np.linalg.norm(top-feet[0])*.86/.42)
        for i in range(1, n): t = i/n*.86; craft.rope(m, [f+(top-f)*t for f in feet], .012, P.fibre, sides=3, tail=False)
    return m


def nest(P, r=.85, h=.95):
    """A look-out's nest round a mast, its floor at 0."""
    m = Mesh(); A = np.arange(12)*math.tau/12; cover.boards_over(m, Point(0, 0).buffer(r*.92, 6).difference(Point(0, 0).buffer(.17, 4)), (1, 0), 0, P.deck, .22, .05)
    for i, a in enumerate(A): d = arr(math.cos(a), math.sin(a), 0); plank(m, d*r*.88-Z*.08, d*r*1.06+Z*h, r*.50, .03, P.hull, seed=i, up=d, col=(.8+.03*(i % 5))*P.tone); m.solid(d*r+Z*h/2, (.08, r*.55, h), a) if i else None
    for z, q in ((.12, .93), (h-.12, 1.065)): craft.turned(m, (0, 0, z), Z, [(-.035, r*q+.012), (-.03, r*q+.03), (.03, r*q+.034), (.035, r*q+.016)], P.metal, 'strap', 12, cap=False)
    for a in np.arange(4)*math.pi/2: d = arr(math.cos(a), math.sin(a), 0); craft.bent(m, [d*.13-Z*.75, d*.42-Z*.40, d*r*.85-Z*.06], .09, .11, P.trim, 'beam1', up=np.cross(d, Z), arris=.01)
    m.solid((0, 0, -.04), (r*1.6, r*1.6, .08)); return m


def loft(m, st, C, W, H, up=(0, 0, 1), sides=10, row='beam0', col=1., pinch=None):
    """A carved round thing: ellipses W by H along the line C."""
    C = np.asarray(C, float); d = np.gradient(C, axis=0); A = np.linspace(0, math.tau, sides+1); u = np.asarray(up, float); R = []
    for i, (c, t) in enumerate(zip(C, d)):
        t = craft.unit(t); u = craft.unit(u-t*(u @ t)); s = np.cross(t, u); k = np.ones(sides+1) if pinch is None else pinch(i/(len(C)-1), A); R.append(c+(np.cos(A)*W[i]*k)[:, None]*s+(np.sin(A)*H[i]*k)[:, None]*u)
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; tri = np.abs(np.linspace(-1, 1, sides+1)); m.grid(st.mat, R, np.stack(np.broadcast_arrays((run/st.metres)[:, None], st.v(row, .05+.9*tri)[None]), -1), np.asarray(col)*np.ones((len(C), sides+1)) if np.ndim(col) == 0 else np.asarray(col)[:, None]*np.ones(sides+1), True, flip=True)


def figurehead(P, kind=None, s=1.):
    """A carved head for her bow, looking along +x, its foot at 0: 'heron' or 'veil', a veiled woman leaning out. About 2.2 m."""
    m = Mesh(); kind = kind or P.figure; st = P.trim
    if kind == 'heron':
        C = np.array(craft.smooth_path([(-.25, 0, -.5), (.05, 0, 0), (.40, 0, .42), (.42, 0, .85), (.16, 0, 1.22), (.12, 0, 1.55), (.34, 0, 1.80), (.62, 0, 1.80)], .16)); 
        for _ in range(3): C[1:-1] = (C[:-2]+2*C[1:-1]+C[2:])/4
        t = np.linspace(0, 1, len(C)); W = np.interp(t, [0, .3, .6, .8, .9, 1], [.22, .19, .11, .10, .16, .09]); loft(m, st, C, W, W*1.25, (0, 1, 0), 10); e = C[-1]; loft(m, BR, [e-arr(.05, 0, 0), e+arr(.35, 0, -.03), e+arr(.80, 0, -.10), e+arr(1.05, 0, -.15)], [.085, .055, .028, .006], [.075, .05, .024, .006], (0, 1, 0), 8, 'plate')
        for q in (-1, 1):
            craft.turned(m, C[-3]+arr(.04, q*.105, .03), (0, q, 0), [(0, .035), (.025, .034), (.04, .015)], BR, 'worn', 8)
            for i in range(5): a = C[int(len(C)*(.10+.07*i))]+arr(-.05, q*.15, 0); craft.member(m, a, a+arr(-.42-.08*i, q*.13, -.34+.07*i), .20, .035, st, f'board{i % 4}', arris=.006, up=(0, 1, 0), taper=.45, col=.85+.05*i)
        for i in range(3): a = C[-3]+arr(-.08, 0, .09); craft.member(m, a, a+arr(-.55-.12*i, (i-1)*.10, .22-.10*i), .05, .025, st, 'edge', arris=.004, taper=.3)
    else:
        z = np.linspace(0, 1, 15); lean = lambda v: arr(-.35+.62*v+.35*v*v, 0, -.55+2.35*v); C = [lean(v) for v in z]; W = np.interp(z, [0, .22, .42, .55, .66, .72, .78, .86, .94, 1.], [.17, .30, .25, .22, .34, .30, .14, .175, .15, .02]); Hh = np.interp(z, [0, .22, .42, .55, .64, .72, .78, .86, .94, 1.], [.20, .32, .24, .21, .27, .20, .15, .20, .17, .02])
        fold = lambda t, A: 1+(.20*np.cos(A*8+t*4+.6*np.sin(A*3))*np.clip(1-t/.60, 0, 1)+.05*np.cos(A*7-t*9)*np.clip((t-.62)/.1, 0, 1)*(np.sin(A) > -.35)); loft(m, st, C, W, Hh, (-1, 0, .3), 34 if s > .7 else 22, 'beam0', 1.0*P.tone, fold); f = lean(.862); n = craft.unit(arr(1, 0, -.12)); up_ = craft.unit(np.cross(n, (0, 1, 0))*-1); up_ = up_ if up_[2] > 0 else -up_; at_ = lambda y, h, o: f+n*o+arr(0, y, 0)+up_*h
        loft(m, st, [at_(0, -.150, .08), at_(0, -.105, .150), at_(0, -.03, .172), at_(0, .06, .170), at_(0, .13, .11)], [.030, .068, .092, .090, .055], [.03, .045, .050, .048, .03], n, 12, 'edge', 1.22)          # the face: brow, nose, sunk eyes, a mouth
        loft(m, st, [at_(0, .055, .212), at_(0, .01, .232), at_(0, -.035, .252), at_(0, -.048, .222)], [.012, .013, .020, .012], [.010, .012, .016, .008], n, 7, 'edge', 1.32)
        for q in (-1, 1):
            craft.bent(m, [at_(q*.012, .052, .218), at_(q*.045, .066, .214), at_(q*.082, .048, .188)], .022, .020, st, 'edge', up=n, arris=.006, col=1.25); loft(m, st, [at_(q*.020, .026, .206), at_(q*.043, .028, .210), at_(q*.068, .024, .194)], [.004, .013, .004], [.006, .010, .006], n, 6, 'edge', .35)
            craft.bent(m, [at_(q*.002, -.083, .212), at_(q*.030, -.080, .200)], .018, .016, st, 'edge', up=n, arris=.004, col=.8)
            for i in range(5 if s > .7 else 2):          # her hair, in carved locks from the crown over the shoulders
                a_ = .30+.36*i; H_ = [at_(q*.05, .165-.02*i, .13-.05*i), at_(q*(.125+.012*i), .08, .12-.05*i), at_(q*(.140+.018*i), -.06, .10-.055*i), lean(.66)+arr(.17-.09*i, q*(.17+.035*i), .04), lean(.54)+arr(.16-.10*i, q*(.20+.03*i), .02*i)]; H_ = craft.smooth_path(H_, .12); craft.bent(m, H_, .055, .045, st, 'edge', up=n, arris=.014, taper=.5, col=.72+.09*(i % 3))
        for k in range(3): craft.turned(m, lean(.565-.012*k)+arr(.0, 0, 0), lean(.7)-lean(.5), [(0, .225+.012*(k % 2)), (.02, .245), (.04, .225)], BR if k == 1 else st, 'worn' if k == 1 else 'edge', 14, cap=False)          # her girdle
        for q in (-1, 1): A_ = np.linspace(0, 4.6*math.pi/2, 13); craft.bent(m, [lean(.06)+arr(.02+(.10+.045*(t/7)*3)*math.cos(t+2.4), q*(.16+.02*t), -.02+(.10+.045*(t/7)*3)*math.sin(t+2.4)) for t in A_], .09, .06, st, 'edge', up=(0, 1, 0), arris=.012, col=1.1)          # the scroll she stands on
        for q in (-1, 1): a, b, c = lean(.655)+arr(.05, q*.32, 0), lean(.50)+arr(.20, q*.30, 0), lean(.555)+arr(.36, q*.05, .02); loft(m, st, craft.smooth_path([a, b, c], .14), np.linspace(.085, .045, len(craft.smooth_path([a, b, c], .14))), np.linspace(.085, .045, len(craft.smooth_path([a, b, c], .14))), sides=8, row='beam1'); [craft.bent(m, [c+arr(-.03, q*.02, .02*k-.03), c+arr(.045, -q*.04, .022*k-.025), c+arr(.03, -q*.12, .020*k-.02)], .020, .020, st, 'edge', arris=.005, taper=.6, col=1.15) for k in range(4)]
        craft.turned(m, lean(.955)-Z*.02, (.25, 0, 1), [(0, .155), (.03, .175), (.07, .172), (.09, .15)], BR, 'worn', 12, cap=False)
    r = Mesh(); r.add(m, scale=s); return r


# ------------------------------------------------------------------------------------------------ ribs, boats and shelters
def ribhouse(P, l=9.6, b=5.4, h=3.3, open_ends=True, reed=.34, foot=.0, seed=0, bare=()):
    """A stripped hull stood keel up on a deck: ribs, stringers and a roof of canvas and reed panels. A doorway at either end. bare: frame bays left open."""
    m = Mesh(); L = Lines(l*1.5, b, h, .02, 'boat', (0, 0)); n = round(l/hull.STEP/2); X = np.arange(-n, n+1)*hull.STEP; g = np.random.default_rng(seed); hull.ribs(m, L, P.trim, X, .02, h+.0, .15, .17, off=.0, seed=seed, n=8, col=.95*P.tone)
    for q in (0.03, .34, .62, .97):
        for s in (-1, 1) if q > .1 else (1,): craft.bent(m, [L.skin(x, float(L.z(x, q)), s, .07)*[1, 1 if q > .1 else 0, 1] for x in np.r_[X[0]-.35, X, X[-1]+.35]], .10, .11, P.trim, 'beam1', up=Z if q > .5 else (0, 1, 0), arris=.01, col=.9*P.tone)
    for i, x in enumerate(X[:-1]):
        for s in (-1, 1):
            if (s, i) in bare: continue
            for a, c in ((.02, .50), (.48, .80)):
                if g.random() < reed: cover.thatch(m, lambda u, t, x=x, s=s, a=a, c=c: pose_free(L.skin(x-.05+u*1.3, L.z(x+u*1.2, a+(c-a)*(1-t)), s, .12)), P.fibre, out=(0, s*.6, -1), course=.6, seed=int(g.integers(99)), thick=.10)
                else: quilt(m, L, P.sail if g.random() < .45 else P.patch if g.random() < .5 else 'canvas', x-.08, x+1.28, a, c, s, .13 if a < .1 else .11, .09, int(g.integers(99)))
    for i, x in enumerate(X[:-1]):          # lashings over the roof between her ribs, down to the lower stringer each side
        for dx in (.42, .80):
            half = lambda s_: [L.skin(x+dx, float(L.z(x+dx, q)), s_, .165) for q in (.10, .24, .40, .56, .70, .80)]; sides_ = [s_ for s_ in (-1, 1) if (s_, i) not in bare]
            for s_ in sides_: craft.rope(m, [arr(x+dx, 0, -.13), *half(s_)], .011, P.fibre, sides=4, tail=False)
    for a, c in zip(X, X[1:]):
        for s in (-1, 1):
            if (s, list(X).index(a)) not in bare: m.hull([L.skin(x, z, s, d) for x in (a, c) for z in (h*.45, h) for d in (0, .15)])
            m.hull([L.skin(x, z, s, d) for x in (a, c) for z in (.02, h*.45) for d in (0, .15)])
    return pose(m, math.pi, at=(0, 0, h+foot))


def pose_free(p): return p


def hung(P, L=None, z=2.6, posts=True, ties=(-.62, .62), wide=None, sail=True, seed=0, high=.9, walls=()):
    """A boat hung keel up from posts and ropes, her rail at z, for a roof. walls: sides that take a sail down to the ground, -1 or 1."""
    L = L or SMACK(); m = shell(L, P, inner=True, strake=.27, lap=.022, seed=seed, patches=2, wales=(.5, .8)); hull.ribs(m, L, P.trim, np.arange(-6, 7)*.9 if L.L > 9 else np.arange(-3, 4)*.9, .05, None, .07, .08, seed=seed, n=6); top = float(L.top(0)); hull.solids(m, L, whole=True, rail=False); pose(m, math.pi, at=(0, 0, z+top)); W = wide or L.B/2+.75; g = np.random.default_rng(seed+1); t = z+top+high
    if posts:
        for e in ties:
            x = e*L.H; P0 = []
            for s in (-1, 1): a, b = arr(x+g.uniform(-.2, .2), s*(W+.35), -.9), arr(x, s*W*.82, t); works.pole(m, a, b, .15, P.trim, seed=int(g.integers(99)), col=.85*P.tone, taper=.75); m.hull([p+arr(i, j, 0) for p in (a, b) for i in (-.12, .12) for j in (-.12, .12)]); P0.append(b)
            c = arr(x, 0, t-.25); works.pole(m, arr(x, -W-.35, t-.25), arr(x, W+.35, t-.25), .12, P.trim, seed=3, col=.9*P.tone, taper=.9)
            for s, b in zip((-1, 1), P0): craft.lashing(m, (x, s*W*.83, t-.24), Z, .30, .36, 5, .020, P.fibre) if s*0 == 0 else None
            for dx in (-.10, .10):          # a sling right round her, over the keel and under both rails, made fast to the beam
                Qs = np.linspace(.99, .06, 7); over = [arr(x+dx, -k*(abs(L.skin(x+dx, float(L.z(x, q)), 1, .03)[1])), z+top-float(L.z(x, q))) for k, R_ in ((1, Qs), (-1, Qs[::-1])) for q in R_]; mid = arr(x+dx, 0, z+top+.10); over = over[:7]+[mid]+over[7:]; craft.rope(m, over+[arr(x+dx, over[-1][1]*.94, z-.05), arr(x+dx, 0, z-.09), arr(x+dx, over[0][1]*.94, z-.05), over[0]], .022, P.fibre, sides=5, tail=False); craft.rope(m, [mid, arr(x+dx*.6, .03, t-.14)], .024, P.fibre, sides=5, tail=False)
            craft.turns(m, arr(x, 0, t-.25), (0, 1, 0), .13, .13, 4, .02, P.fibre)
            for s in (-1, 1):          # a prop under her rail, stepped in the ground, so that the ropes are not all that carries her
                x_ = x*.52; y_ = s*(float(L.half(x_, L.deck(x_)))-.02); works.pole(m, (x_+.05*s, y_+s*.22, -.9), (x_, y_, z-.03), .085, P.trim, seed=int(x*7+s+30), col=.9*P.tone, taper=.9); timber(m, (x_-.22, y_, z-.02), (x_+.22, y_, z-.02), .20, .11, P.trim, seed=3); craft.turns(m, arr(x_, y_, z-.14), Z, .19, .19, 4, .018, P.fibre); m.solid((x_, y_+s*.1, z/2-.4), (.18, .3, z+.8))
            for s in (-1, 1):          # and a doubled hanger each side, from the beam straight down to an iron on her rail
                y_ = s*(float(L.half(x, L.deck(x)))+.13); a_ = arr(x, y_, z+.12); [craft.rope(m, [a_+arr(d_, 0, 0), arr(x+d_, y_, t-.20)], .034, P.fibre, sides=6, tail=False) for d_ in (-.045, .045)]; craft.turns(m, arr(x, y_, t-.25), (0, 1, 0), .15, .15, 4, .03, P.fibre); craft.member(m, a_+arr(0, .02*s, .10), a_+arr(0, -.07*s, -.16), .14, .03, P.metal, 'strap', arris=.004); craft.turns(m, a_+arr(0, 0, .16), Z, .11, .06, 3, .022, P.fibre)
    for s in walls: x = L.H*.60; y = s*(L.B/2-.02); from wt_dress import curtain; m.add(curtain(P, (-x, y, z+.10), (x, y, z+.10), z-.10, P.sail if s < 0 else P.patch, 0, seed+s, folds=.40, deep=.085, lean=.30*s if False else -.30*s, solid=True))
    return m


def drop(P, a, b, high, row, seed=0, tied=True, lean=.35):
    """A sail hung from a line for a wall, pegged out at its foot. a, b: the ends of its head."""
    a, b = np.asarray(a, float), np.asarray(b, float); m = Mesh(); L = np.linalg.norm(b-a); u = (b-a)/L; n = np.cross(u, Z); n = craft.unit(n); g = np.random.default_rng(seed); k = max(6, round(L/.3)); S, Tt = np.linspace(0, 1, k+1), np.linspace(0, 1, 6); fold = .06*np.sin(S*L*4.2+seed)+.03*np.sin(S*L*9+1)
    W = np.array([[a+u*s*L-Z*(t*high+.05*math.sin(math.pi*((s*L/1.2) % 1))*(1-t))+n*(lean*t**1.4+f*(.25+t)) for s, f in zip(S, fold)] for t in Tt]); uv = np.stack(np.broadcast_arrays((g.random()+S*L/D.metres)[None], D.v(row, .04+.9*np.abs((Tt*high/.98) % 2-1))[:, None]), -1); m.grid(D.mat, W, uv, (.95+1.8*fold)[None]*np.where(np.abs(Tt*high-.98) < .2, .85, 1.)[:, None], True, flip=True)
    if tied: craft.rope(m, craft.sag(a+Z*.02, b+Z*.02, .03, max(4, k//2)), .016, P.fibre, sides=4)
    for s in np.arange(.02, 1, 1.5/L) if tied else (): p = W[-1][min(k, int(s*k))]; craft.member(m, p+Z*.16, p-Z*.2, .045, .045, P.trim, 'edge', arris=0)
    m.hull([a, b, a-Z*high, b-Z*high, a+n*.1, b+n*.1, a-Z*high+n*lean, b-Z*high+n*lean]); return m


def netting(P, quad, sag=.5, floats=True, nx=10, ny=6, seed=0, hem=True):
    """A net slung between four points (as `wares.cloth`: back left, back right, front right, front left), corks along its head rope."""
    m = Mesh(); q = np.asarray(quad, float); s, t = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); g = np.random.default_rng(seed); W = ((1-t)*(1-s))[..., None]*q[0]+((1-t)*s)[..., None]*q[1]+(t*s)[..., None]*q[2]+(t*(1-s))[..., None]*q[3]; W[..., 2] -= sag*(4*s*(1-s)*.55+4*t*(1-t)*.45)+.05*np.sin(s*9+seed)*np.sin(t*7); lu, lv = np.linalg.norm(q[1]-q[0]), np.linalg.norm(q[3]-q[0])
    m.grid(NET, W, np.stack([s*max(1, round(lu*.45)), t*max(1, round(lv*.45))], -1), g.uniform(.8, 1.05), True)
    if hem:
        for line in (W[0], W[-1], W[:, 0], W[:, -1]): craft.rope(m, list(line), .014, P.fibre, sides=4, tail=False)
    if floats:
        for e in range(1, nx): p = W[-1][e]; craft.turned(m, p-arr(.0, 0, .07), Z, [(0, .03), (.03, .065), (.09, .07), (.13, .04)], SALTW, 'edge', 6, col=1.45)
    return m


def heap_net(P, r=.9, seed=0):
    """A net thrown down in a heap, corks showing."""
    m = Mesh(); g = np.random.default_rng(seed); A = np.linspace(0, math.tau, 15); R = np.linspace(0, 1, 6); H = .42*r*(1-R**1.6)
    top = lambda q, a, k=0: h_(q)*(1-.18*k)*(1+.22*math.sin(5*a+k*2)*min(1, q*2)); h_ = lambda q: .42*r*(1-q**1.6); rad = lambda a, k=0: r*(1+.16*math.sin(3*a+k+seed))
    for k in range(2): W = np.array([[(q*rad(a, k)*math.cos(a), q*rad(a, k)*math.sin(a), top(q, a, k)-(.10 if q == 1 else 0)+.012) for a in A] for q in R]); m.grid(NET, W, W[..., :2]*1.7+[.3*k, W[..., 2:3].mean()], .75-.15*k, True, flip=False)
    W = np.array([[(q*.97*rad(a, 1)*math.cos(a), q*.97*rad(a, 1)*math.sin(a), top(q, a, 1)*.9-(.12 if q == 1 else .012)) for a in A] for q in R]); m.grid(D.mat, W, np.stack((W[..., 0]/D.metres, np.broadcast_to(D.v('tarred', .1+.8*np.linspace(0, 1, 6))[:, None], W.shape[:2])), -1), np.array([.42, .38, .30]), True)          # the wet mass of it under the mesh: a heap, never two sheets in the air
    for a in g.uniform(0, 6.28, 9): q = g.uniform(.3, .85); z = top(q, a, 0); craft.turned(m, (q*rad(a)*math.cos(a), q*rad(a)*math.sin(a), z-.035), (math.cos(a), math.sin(a), .3), [(0, .03), (.03, .06), (.09, .065), (.12, .04)], SALTW, 'edge', 6, col=1.45)
    return m


# ------------------------------------------------------------------------------------------------ walks and gear
def walk(P, line, w=1.8, z=1., foot=-1.5, rope=True, sides=(-1, 1), every=2.4, seed=0, water=None, gaps=()):
    """A plank walk along a line of points, each (x, y) or (x, y, z): boards on two bearers and paired posts, a slack rope from post to post. gaps: (side, from, to) in metres along the line where no rope hangs."""
    m = Mesh(); Q = [arr(*p, z) if len(p) == 2 else arr(*p) for p in line]; g = np.random.default_rng(seed); done = 0.
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        L = np.linalg.norm((b-a)[:2]); u = craft.unit((b-a)*[1, 1, 0]); v = arr(-u[1], u[0], 0); up = (b-a)[2]/L; n = max(1, round(L/.27)); yaw = math.atan2(u[1], u[0])
        for k in range(n):
            s = (k+.5)*L/n; c = a+u*s+Z*(up*s-.03+g.uniform(-.006, .006)); e = w/2+g.uniform(0, .10)
            plank(m, c-v*e, c+v*(w/2+g.uniform(0, .10)), L/n-g.uniform(.006, .03), .055, P.deck, arris=0, seed=int(g.integers(99)), col=(g.uniform(.72, 1.) if g.random() > .07 else 1.25)*P.tone, up=(-u[0]*up, -u[1]*up, 1))
        for s in (-1, 1): timber(m, a+v*s*w*.34-Z*.15, b+v*s*w*.34-Z*.15, .13, .18, P.trim, seed=s+1, col=.75*P.tone)
        m.hull([p+v*s*(w/2+.03)-Z*d for p in (a, b) for s in (-1, 1) for d in (0, .14)]); k = max(1, round(L/every)); S = np.linspace(.18, L-.18, k+1)
        for s in (-1, 1):
            tops = []
            for j, d in enumerate(S):
                p = a+u*d+v*s*(w/2+.10)+Z*up*d; h = .98 if rope and s in sides and not any(q == s and x0 < done+d < x1 for q, x0, x1 in gaps) else .04; f = foot if np.isscalar(foot) else foot(*p[:2]); works.pole(m, (*(p+v*s*.04)[:2], f), p+Z*h, .085, P.trim, seed=int(g.integers(99)), col=.9*P.tone, tide=water); m.solid((*p[:2], (f+p[2]+h)/2), (.16, .16, p[2]+h-f))
                if h > .5: tops.append((d, p+Z*(h-.13))); craft.bind(m, p+Z*(h-.13), Z, .074, 3, P.fibre, .013, 7)
                else: tops.append(None)
            for x, y in zip(tops, tops[1:]):
                if x and y: craft.rope(m, craft.sag(x[1], y[1], .16, 6), .020, P.fibre, sides=5, tail=False)
        for d in S:          # where the posts stand tall, a pair is braced across, lashed at the crossing and footed on a stone
            p = a+u*d+Z*(up*d-.45); f = foot if np.isscalar(foot) else foot(*p[:2]); lo = f+.75
            if p[2]-lo > 1.5:
                n_ = max(1, round((p[2]-lo)/2.6)); hs_ = np.linspace(lo, p[2], n_+1)
                for q0, q1 in zip(hs_, hs_[1:]):
                    for e in (-1, 1): works.pole(m, (*(p+v*e*(w/2+.10)+u*.07*e)[:2], q0), (*(p-v*e*(w/2+.10)+u*.07*e)[:2], q1), .045, P.trim, seed=int(g.integers(99)), col=.85*P.tone, sides=6)
                    craft.turns(m, arr(*p[:2], (q0+q1)/2), v, .12, .12, 3, .015, P.fibre)
                for e in (-1, 1): craft.turned(m, (*(p+v*e*(w/2+.14))[:2], f+.42), Z, [(0, .20), (.10, .19), (.16, .12)], P.trim, 'end', 9, col=.8)
        for d in S: p = a+u*d+Z*(up*d-.31); timber(m, p-v*(w/2+.24), p+v*(w/2+.24), .12, .13, P.trim, seed=5, col=.7*P.tone)
        done += L
    return m


def steps(P, rise, w=1.4, going=.30, seed=0):
    """Open steps: they climb along +x from the ground at 0 to `rise`, two strings and plank treads."""
    m = Mesh(); n = max(1, math.ceil(rise/.20)); r = rise/n; L = n*going; g = np.random.default_rng(seed)
    for s in (-1, 1): timber(m, (-.12, s*(w/2-.08), -.22), (L, s*(w/2-.08), rise-.20), .09, .24, P.trim, seed=s+2)
    for i in range(n): plank(m, ((i+.5)*going, -w/2-g.uniform(0, .06), (i+1)*r-.025), ((i+.5)*going, w/2+g.uniform(0, .06), (i+1)*r-.025), going+.02, .05, P.deck, seed=i, col=g.uniform(.75, 1.02)*P.tone)
    m.hull([(x, y, z) for y in (-w/2, w/2) for x, z in ((-going*.2, -.1), (-going*.2, r*.6), (L-going, rise), (L, rise), (L, -.1))]); return m


def bollard(P, h=1.0, r=.17, rope=True, chain=False):
    m = Mesh(); works.pole(m, (0, 0, -1.2), (0, 0, h), r, P.trim, col=.9*P.tone, sides=9, taper=.92); craft.turned(m, (0, 0, h-.30), Z, [(0, r*.96), (.03, r*1.12), (.09, r*1.12), (.12, r*.96)], P.metal, 'strap', 9, cap=False); m.solid((0, 0, h/2-.3), (2*r, 2*r, h+.6))
    if rope: craft.bind(m, (0, 0, h*.42), Z, r*.97, 5, P.fibre, .024, 9)
    return m


def capstan(P, r=.34, h=1.25, bars=6, rope=None):
    """A capstan that wound a house up a beach: whelps, a square-holed head and its bars. rope: a point the line runs off to."""
    m = Mesh(); 
    for a in (0, math.pi/2): d = arr(math.cos(a), math.sin(a), 0); timber(m, -d*1.15+Z*.10, d*1.15+Z*.10, .28, .24, P.trim, seed=3); m.solid((0, 0, .1), (2.3, .3, .3), a)
    craft.turned(m, (0, 0, .2), Z, [(0, r*1.25), (.10, r*1.3), (.14, r*.8), (h-.55, r*.7), (h-.48, r*1.05), (h-.18, r*1.15), (h-.12, r*.95)], P.trim, 'beam0', 12)
    for a in np.arange(6)*math.pi/3: d = arr(math.cos(a), math.sin(a), 0); timber(m, d*r*.86+Z*.32, d*r*.74+Z*(h-.34), .10, .13, P.trim, seed=1, up=d)
    for z in (h-.24, h+.0): craft.turned(m, (0, 0, z), Z, [(0, r*1.13), (.01, r*1.18), (.05, r*1.18), (.06, r*1.13)], P.metal, 'strap', 12, cap=False)
    for i in range(bars): a = i*math.tau/bars+.2; d = arr(math.cos(a), math.sin(a), 0); works.pole(m, d*.12+Z*(h-.09), d*1.75+Z*(h-.06), .042, P.trim, seed=i, taper=.8) if i != 2 else None
    craft.bind(m, (0, 0, .62), Z, r*.80, 6, P.fibre, .030, 12)
    if rope is not None: e = np.asarray(rope, float); craft.rope(m, craft.sag((0, r*.84, .60), e, .10*np.linalg.norm(e)/4, 10), .028, P.fibre)
    m.solid((0, 0, h/2+.1), (r*2.2, r*2.2, h)); return m


def slip(P, l=8., w=3., every=.75, seed=0):
    """Worn logs laid across a beach, a grooved runner down each side: along x, tops at .12."""
    m = Mesh(); g = np.random.default_rng(seed)
    for i, x in enumerate(np.arange(every/2, l, every)): works.pole(m, (x+g.uniform(-.1, .1), -w/2-g.uniform(0, .4), .0), (x+g.uniform(-.1, .1), w/2+g.uniform(0, .4), .02), .12, P.trim, seed=i, col=g.uniform(.75, 1.05)*P.tone, taper=.92)
    m.hull([(x, y, z) for x in (0, l) for y in (-w/2, w/2) for z in (.12, -.2)]); return m


def cradle(L, P, xs, z, lean=.55, blocks=True, sides=(-1, 1), foot=-.6):
    """Props that hold a hull upright, her keel at z: raking shores against each side and blocks under the keel."""
    m = Mesh()
    for i, x in enumerate(xs):
        for s in sides:
            for f in (.42, .72):
                q = float(L.z(x, f)); p = L.skin(x, q, s, .12)+Z*z; y = abs(p[1])+lean*(p[2])+.3; a = arr(x+(.35 if f < .6 else -.25), s*y, foot); works.pole(m, a, p, .15, P.trim, seed=i*3+s, col=.88*P.tone, taper=.8, sides=8); m.hull([c+arr(u, v, 0) for c in (a, p) for u in (-.12, .12) for v in (-.12, .12)]); craft.member(m, p-arr(.45, 0, 0), p+arr(.45, 0, 0), .26, .12, P.trim, 'beam1', up=L.normal(x, q, s), arris=.012)
        if blocks:
            for k in range(max(1, round((z-foot-.25)/.32))): d = (1, 0) if k % 2 else (0, 1); c = arr(x, 0, z-.40-k*.32); timber(m, c-arr(*d, 0)*.8, c+arr(*d, 0)*.8, .36, .32, P.trim, seed=k+i, col=.8*P.tone)
            m.solid((x, 0, (z+foot)/2), (.9, 1.2, z-foot-.2))
    return m


def anchor(P, s=1., stock=True):
    """An iron anchor lying aslant, one fluke in the ground: ring up along +x."""
    m = Mesh(); a, b = arr(0, 0, .15), arr(2.3*s, 0, .75*s); f = craft.unit(b-a); craft.member(m, a, b, .11*s, .13*s, P.metal, 'bar', arris=.012, taper=.75); A = np.linspace(-1.15, 1.15, 9); up = craft.unit(np.cross(f, (0, 1, 0)))*-1; up = up if up[2] > 0 else -up; r = .85*s; arc = [a+f*(r-r*math.cos(t))+up*r*math.sin(t) for t in A]; craft.bent(m, arc, .12*s, .13*s, P.metal, 'bar', up=(0, 1, 0), arris=.012)
    for e, d in ((arc[0], arc[1]-arc[0]), (arc[-1], arc[-2]-arc[-1])): d = craft.unit(d); craft.member(m, e-d*.14*s, e+d*.32*s, .38*s, .04*s, P.metal, 'plate', up=np.cross(d, (0, 1, 0)), arris=.006, taper=.35)
    if stock: c = a+(b-a)*.88; timber(m, c-arr(0, .95*s, 0), c+arr(0, .95*s, 0), .15*s, .18*s, P.trim, seed=4, taper=.8); craft.hoop(m, c, (0, 1, 0), .16*s, .19*s, .08, P.metal, 'strap')
    T0 = np.linspace(0, math.tau, 11); craft.rope(m, [b+f*(.13*s+.13*s*math.cos(t))+arr(0, .13*s*math.sin(t), 0) for t in T0], .022*s, P.metal, 'bar', 6, tail=False); m.hull([p+arr(0, q*.1, 0) for p in (*arc, b) for q in (-1, 1)]); return m


def cable_coil(P, r=.7, turns=4, layers=3, th=.055):
    """Heavy cable faked down in a coil."""
    m = Mesh()
    g = np.random.default_rng(int(r*100)+turns); lp = None          # faked down by hand: every ring a little off the last, the end left loose on the ground
    for k in range(layers):
        n = 18*turns; t = np.linspace(0, turns, n); q = r-(r*.62)*t/turns if k % 2 == 0 else r*.38+(r*.62)*t/turns; ph = g.uniform(0, 6.28, 3); off = g.normal(0, r*.045, 2); lp = [(off[0]+a*(1+.05*math.sin(2*b*math.tau+ph[0])+.035*math.sin(b*2.3+ph[1]))*math.cos(b*math.tau+ph[2]), off[1]+a*(1+.05*math.sin(3*b*math.tau+ph[1])+.035*math.sin(b*2.9))*math.sin(b*math.tau+ph[2]), th*.95+k*th*1.75+th*.35*(1+math.sin(b*4.1+ph[0]))*min(1, k)) for a, b in zip(q, t)]
        craft.rope(m, lp, th, P.fibre, sides=8 if layers < 4 else 6, col=.95-.06*(layers-k-1))
    A_ = np.array(lp); A_ = A_ if np.linalg.norm(A_[-1][:2]) > np.linalg.norm(A_[0][:2]) else A_[::-1]; e, d = A_[-1], craft.unit((A_[-1]-A_[-3])*[1, 1, 0]); o = craft.unit(e*[1, 1, 0]); q = lambda f, s_, z: e*[1, 1, 0]+d*r*f+o*r*s_+Z*z; craft.rope(m, craft.smooth_path([e, q(.30, .03, e[2]*.8), q(.70, .16, th*.9), q(1.05, .42, th*.8), q(1.25, .80, th*.8)], .10), th, P.fibre, sides=8)
    m.solid((0, 0, layers*th*.9), (1.5*r, 1.5*r, layers*th*1.8)); return m


def hatch(P, w=1.3, l=1.5, lid='open', h=.24):
    """A deck hatch: coaming, and a lid thrown back, shut ('shut') or a grating ('grate'). Its hole is w by l."""
    m = Mesh()
    for s in (-1, 1): timber(m, (-l/2-.10, s*(w/2+.06), h/2), (l/2+.10, s*(w/2+.06), h/2), .13, h, P.trim, seed=s+1); timber(m, (s*(l/2+.06), -w/2, h/2), (s*(l/2+.06), w/2, h/2), .13, h-.01, P.trim, seed=s+4)
    if lid == 'grate':
        for x in np.linspace(-l/2+.1, l/2-.1, 6): timber(m, (x, -w/2, h-.05), (x, w/2, h-.05), .06, .06, P.trim, seed=1, arris=.004)
        for y in np.linspace(-w/2+.1, w/2-.1, 5): timber(m, (-l/2, y, h-.03), (l/2, y, h-.03), .06, .05, P.trim, seed=2, arris=.004)
        m.solid((0, 0, h/2), (l+.2, w+.2, h))
    else:
        b = Mesh(); [plank(b, (-l/2-.1, -w/2+(i+.5)*w/4, .03), (l/2+.1, -w/2+(i+.5)*w/4, .03), w/4-.008, .045, P.deck, seed=i) for i in range(4)]; [timber(b, (x, -w/2-.05, .075), (x, w/2+.05, .075), .08, .05, P.trim, seed=3, arris=.006) for x in (-l*.32, l*.32)]
        m.add(pose(b, 0 if lid == 'shut' else math.radians(102), at=(0, 0, h) if lid == 'shut' else (0, w/2+.16, h+w/2*.98)))
        if lid == 'shut': m.solid((0, 0, h/2), (l+.2, w+.2, h+.1))
    return m


def flue(P, h=1.2, r=.10, hat=True):
    """A stovepipe with a coned hat, its smoke at the head."""
    m = Mesh(); craft.turned(m, (0, 0, -.35), Z, [(0, r), (.33, r), (.35, r*1.5), (.38, r*1.5), (.40, r), (h*.62, r), (h*.63, r*1.12), (h*.67, r*1.12), (h*.68, r), (h+.35, r)], P.metal, 'plate', 9)
    if hat: craft.turned(m, (0, 0, h+.10), Z, [(0, r*2.), (.02, r*2.05), (.16, r*.5), (.18, .02)], P.metal, 'plate', 9); [craft.member(m, (r*math.cos(a), r*math.sin(a), h-.05), (1.5*r*math.cos(a), 1.5*r*math.sin(a), h+.12), .02, .008, P.metal, 'strap', arris=0) for a in (0, 2.1, 4.2)]
    return m


def cask(P, l=5.4, r=2.0, staves=24, door=True, only_in=False):
    """A cask as a house, lying along x with its bilge on the ground at z = 0 (sunk by .25), a door in the +x head. only_in: the room within. Returns the Mesh; the floor is at .30."""
    m = Mesh(); X = np.linspace(-l/2, l/2, 9); R = lambda x: r*(1-.13*(2*x/l)**2); W = P.hull; g = np.random.default_rng(3); c = r-.25; k = W.metres
    for i in range(staves):
        a0, a1 = i*math.tau/staves-.0005, (i+1)*math.tau/staves+.0005; row, u0, t = f'board{i % 4}', g.random(), g.uniform(.72, 1.06)*P.tone; am = (a0+a1)/2
        for off, inn in ((0, False), (-.09, True)):
            if inn != only_in: continue
            w_ = (a1-a0)*.16; A4 = ((a0, .016), (a0+w_, 0.), (a1-w_, 0.), (a1, .016)); Pp = np.array([[(x, (R(x)+off-(d_ if not inn else -d_))*math.cos(a), c+(R(x)+off-(d_ if not inn else -d_))*math.sin(a)) for x in X] for a, d_ in A4]); uv = np.stack(np.broadcast_arrays((u0+X/k)[None], W.v(row, arr(.04, .18, .82, .96))[:, None]), -1); m.grid(W.mat, Pp, uv, t*np.array([.30, .86, 1., .34])[:, None]*np.ones((4, 9)), True, back=not inn)
    if not only_in:
        for x in (-l/2+.10, -l/2+.75, -l*.17, l*.17, l/2-.75, l/2-.10): q = R(x); craft.turned(m, (x-.07, 0, c), (1, 0, 0), [(0, q+.004), (.01, q+.022), (.13, q+.022), (.14, q+.004)], P.metal, 'strap', staves, cap=False)
        for s in (-1, 1):
            q = R(l/2)-.10; x = s*(l/2-.16); H = (box(-DOOR[0]/2, .30, DOOR[0]/2, .30+DOOR[1]) if s > 0 and door else None); disc = Point(0, c).buffer(q, 12); disc = disc.difference(H) if H is not None else disc; ys = np.linspace(-q, q, 13); L_ = []
            hull.boarded(m, disc, lambda s_, h_, o_, x=x, s=s: np.column_stack((np.full(len(s_), x+s*o_), s_, h_)), W, 2*q/12, seed=5+s, col=P.tone, lift=0.)
            B_ = [(x-s*.13, (q+.05)*math.cos(t), c+(q+.05)*math.sin(t)) for t in np.arange(24)*math.tau/24]; m.poly(TARW.mat, B_ if s > 0 else B_[::-1], [(.2+.1*math.cos(t), float(TARW.v('edge', .5))) for t in np.arange(24)*math.tau/24], .06)          # dark behind the head: no seam lets the sky through
            A = np.linspace(0, math.tau, staves+1); ring = lambda x_, q_: [(x_, q_*math.cos(a), c+q_*math.sin(a)) for a in A]; e0, e1 = (float(W.v('edge', v)) for v in (.2, .8)); U = lambda v: [(a*r/k, v) for a in A]; rim = [ring(x, q+.02), ring(s*l/2, q+.02), ring(s*l/2, R(l/2))]; m.grid(W.mat, rim, [U(e0), U(e1), U(e0)], .7*P.tone, False, back=s > 0)
            if H is not None: frame(m, P, (x+.05, 0, .30), math.pi/2)
            for z in (c-r*.55, c+r*.62): w = math.sqrt(max(q*q-(z-c)**2, .1)); timber(m, (x+s*.05, -w, z), (x+s*.05, w, z), .22, .09, P.trim, seed=2, up=(1, 0, 0)) if s < 0 or z > c+.8 else None
        for a, b in zip(X[::2], X[2::2]): m.hull([(x, R(x)*math.cos(t), c+R(x)*math.sin(t)) for x in (a, b) for t in np.arange(12)*math.pi/6])
    return m


def weedy(m, pts, seed=0, long=(.3, .9)):
    """Weed hung from each point: a lock of narrow straps, no two of a length, matted at its root and run out to points."""
    from wt_dress import ribbon
    g = np.random.default_rng(seed+77)
    for p in pts:
        if g.random() < .12: continue
        c = np.asarray(p, float); big = g.choice((.4, .7, 1., 1.5))*g.uniform(.8, 1.1); tone = np.array(((.055, .085, .035), (.07, .075, .035), (.09, .085, .04))[int(g.integers(3))]); side = arr(0, 1. if c[1] > 0 else -1., .25)
        for _ in range(int(g.integers(9, 17)*big)+3):
            q = c+arr(g.normal(0, .085*big), g.normal(0, .010), g.normal(0, .035)); ln = g.uniform(*long)*big*g.uniform(.35, 1.); dx, ph = g.normal(0, .05), g.uniform(0, 6.28)
            ribbon(m, [q+arr(dx*t+.018*math.sin(ph+t*5), .008*math.sin(ph+t*4), -ln*t) for t in (0, .33, .68, 1.)], g.uniform(.018, .046), side, tone*g.uniform(.6, 1.3), g.random())
    return m


def crust(m, line, soft=.5, pale=(1.25, 1.2, 1.08), green=(.55, .66, .45), n=None):
    """What water has done to a hull after it is posed: pale salt and mussel above `line`, dark and green below it. line: a height."""
    def f(P, N):
        z = P[:, 2]-line+.22*np.sin(P[:, 0]*1.7)+.12*np.sin(P[:, 0]*4.1+P[:, 1]*3); a = np.clip(1-z/soft, 0, 1)[:, None]; band = np.exp(-((z-.15)/.22)**2)[:, None]; return (1-a)+a*np.array(green)+band*.35*(np.array(pale)-.6)
    m.shade(f); return m
