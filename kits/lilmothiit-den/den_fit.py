"""What the fox-folk put in and before their dens: carved mouths, doors, ribs and props, charms, kites, paintings, hearths, beds, shelves, false walls, jars. Metres; each call adds to a Mesh.

A thing that stands takes `at` (its foot) and `a` (the turn it looks out by). A thing on a chamber's wall takes the chamber, a turn and a height. Loose things are never made here: they are the
game's own, by furnish.json.
"""
import math

import numpy as np
from shapely.geometry import Polygon

import den_form as F
from den_paint import MURALS, PAPERS
from den_stock import CLOTH, EARTH, FE, FIBRE, GOODS, LEAF, LIME, MURAL, PAPER, PANE, S, SHELL, W, craft, mesh
from lite import cliff, cover, wares
from sheets import goods as goodsheet

TAU = math.tau
RUST, PALE = (1.35, .62, .30), (1.2, 1.12, .95)            # the orange dye rubbed into wood or cord; peeled wood
POTS = None


def pots():
    """The fox-folk's two clays, for wares.jar and wares.basket."""
    global POTS
    if POTS is None:
        from den_paint import goods
        W1 = goods.Ware(pattern="comb")
        POTS = wares.shelf(goods.Goods(wares=(W1, goods.Ware(pattern="coil")), heaps=("roots", "rice", "shell")), GOODS)
    return POTS


def out(a):
    return np.array([math.cos(a), math.sin(a), 0.])


def side(a):
    return np.array([-math.sin(a), math.cos(a), 0.])


def upright(flat, at, a):
    """A Mesh drawn flat (x across, y up, z out) stood up at `at`, looking out by the turn a."""
    m = mesh.Mesh()
    R = np.stack([side(a), [0, 0, 1.], out(a)], 0)          # rows: where x, y, z go
    for mat, rows in flat.parts.items():
        for P, UV, C, N in rows:
            m._put(mat, P @ R+np.asarray(at, float), UV, C, N @ R)
    return m


def put(m, o, at=(0, 0, 0), a=0., **k):
    m.add(o, at, a, **k)


# ---------------------------------------------------------------- wood
def ring_of_tails(m, at, axis, r, n=7, seed=0, long=.30, col=RUST):
    """The fox-folk's mark: tails carved in a ring round a post, each lying over the next."""
    at = np.asarray(at, float)
    f, x, y = craft.frame(at, at+np.asarray(axis, float))
    for i in range(n):
        a = i*TAU/n
        P = []
        for t in np.linspace(0, 1, 6):
            q = a+1.15*t
            P.append(at+f*(long*(t-.5)*1.1+.05*math.sin(t*math.pi))+(x*math.cos(q)+y*math.sin(q))*(r+.012+.016*math.sin(t*math.pi)))
        F.limb(m, P, np.array([.012, .030, .042, .040, .026, .004])*(long/.30)**.5, W, "beam1", 5, col=np.r_[np.tile(np.array(col)*.9, (4, 1)), [PALE], [PALE]], tip=False)


def post(m, at, h, r=.13, lean=(0, 0), seed=0, rings=(.62,), worn=None, foot=True):
    """A carved doorpost: a peeled trunk, swelling at its foot, with rings of tails. worn: the height where shoulders have rubbed it pale and thin."""
    at = np.asarray(at, float)
    g = np.random.default_rng(seed)
    top = at+[lean[0], lean[1], h]
    t = np.linspace(0, 1, 8)
    bow = np.sin(t*math.pi)[:, None]*np.array([g.normal(0, .025), g.normal(0, .025), 0])
    P = at+(top-at)*t[:, None]+bow
    R = r*(1.25-.32*t+.06*np.sin(t*9+seed))
    C = np.tile([.92, .88, .82], (8, 1))
    if worn:
        k = np.exp(-((t*h-worn)/.22)**2)
        R, C = R*(1-.22*k), C+k[:, None]*np.array([.42, .36, .28])
    F.limb(m, P, R, W, "beam0", 9, C)
    for q in rings:
        i = q*7
        p = np.array([np.interp(i, range(8), P[:, k]) for k in range(3)])
        ring_of_tails(m, p, top-at, float(np.interp(q, t, R)), seed=seed)
        f_, rr = F.unit(top-at), float(np.interp(q, t, R))
        for e, k_, c_ in ((.20, 1.26, RUST), (.255, 1.16, PALE), (.31, 1.24, RUST), (-.20, 1.20, RUST), (-.26, 1.14, PALE)):      # turned bands over and under the tails, painted
            craft.turned(m, p+f_*(e-.022), f_, [(0, rr*1.02), (.010, rr*k_), (.034, rr*k_), (.044, rr*1.02)], W, "beam1", 10, np.array(c_)*.95)
    if foot:
        cliff_stone(m, at-[0, 0, .10], r*2.3, seed)
    m.solid((at+top)/2, (2*r, 2*r, h))
    return top


def cliff_stone(m, at, size, seed, mat=None, col=(.86, .84, .78)):
    """A flat stone set under a post: a low turned lump of the floor's own stone."""
    from den_stock import ROCK as STONE
    g = np.random.default_rng(seed+5)
    A = np.linspace(0, TAU, 9)
    rr = np.append(g.uniform(.82, 1.1, 8), 0)
    rr[-1] = rr[0]
    G = np.array([[(at[0]+size*k*q*math.cos(a), at[1]+size*k*q*math.sin(a), at[2]+z) for a, q in zip(A, rr)] for k, z in ((1., 0.), (1.02, .11), (.80, .17), (0., .18))])
    m.grid(mat or STONE, G, np.stack(np.broadcast_arrays(A[None]*size*.42+seed*.137 % 1, np.array([0., .11, .26, .26+size*.8])[:, None]*.5+seed*.31 % 1), -1), col, True)


def mouth(m, at, a, w, h, seed=0, charms_=True, cloth=True):
    """A den's mouth: two carved posts that lean together, a bowed lintel whose ends curl in like tails, a sill log, a short orange cloth, charms.
    at: the middle of the threshold, a: the turn it looks out by, w and h: the arch behind it (den_form.WIDTHS)."""
    at, s, o = np.asarray(at, float), side(a), out(a)
    tops = []
    for k in (-1, 1):
        q = at+s*k*(w/2+.17)
        tops.append(post(m, q-[0, 0, .55], h*.93+.50, .125, (-s*k*.09)[:2], seed+k+2, rings=((.40*h+.5)/(h*.93+.5), (.76*h+.5)/(h*.93+.5))))
    P, r = [], []
    for t in np.linspace(-1, 1, 13):                        # the lintel: bowed up, its ends turned down and in
        x = t*(w/2+.46)
        z = h*.93+.34*(1-t*t)-.34*(1-((w/2+.10)/(w/2+.46))**2)+.05      # it lies in the posts' forked heads
        P.append(at+s*x+[0, 0, z]+o*.02)
        r.append(.135-.03*abs(t))
    for k, i in ((-1, 0), (1, -1)):
        c = [P[i]+s*k*(.13*math.sin(q))+[0, 0, .13*math.cos(q)-.13] for q in np.linspace(.5, 4.9, 12)]
        rr = np.linspace(.10, .020, 12)
        P, r = (c[::-1]+P, [*rr[::-1], *r]) if k < 0 else (P+c, [*r, *rr])
    C = np.tile([.95, .90, .84], (len(P), 1))
    C[:11], C[-11:] = np.array(RUST)*.95, np.array(RUST)*.95
    F.limb(m, P, r, W, "beam1", 12, C)
    for q in tops:
        craft.bind(m, q-[0, 0, .16], (0, 0, 1.), .125, 5, S, rope=.013, sides=8, col=(1.1, .8, .55))
        craft.bind(m, q+s*0+[0, 0, .10], s, .150, 6, S, rope=.014, sides=8, col=(1.0, .72, .48))
    ring_of_tails(m, at+[0, 0, h*.93+.05+.34*((w/2+.10)/(w/2+.46))**2], s, .132, 7, seed, .34)
    F.limb(m, [at-s*(w/2+.1)+[0, 0, -.07], at+[0, 0, -.055], at+s*(w/2+.1)+[0, 0, -.07]], .095, W, "beam0", 7, (1.15, 1.08, .95))
    if cloth:
        z = h*.93+.12
        m.add(wares.cloth([at-s*w*.46-o*.10+[0, 0, z], at+s*w*.46-o*.10+[0, 0, z], at+s*w*.45-o*.05+[0, 0, z-.03], at-s*w*.45-o*.05+[0, 0, z-.03]], dyes(), "orange", sag=.03, hem="swag", drop=.26, seed=seed))
    if charms_:
        charms(m, tops[0]+[0, 0, -.05]+o*.12, tops[1]+[0, 0, -.05]+o*.12, .20, 5, seed)


_DYES = None


def dyes():
    global _DYES
    if _DYES is None:
        from den_paint import CLOTHS
        _DYES = wares.dyes(CLOTHS, CLOTH)
    return _DYES


def door(w, h, seed=0):
    """The leaf that shuts a mouth: split boards in an arch, a bent hoop for a rim, two ledges tied through, a ring of tails to pull it by. Drawn at the origin, standing on z 0 and looking along +x."""
    a = F.arch(w-.03, h-.03, 17)
    f = mesh.Mesh()
    cover.boards_over(f, Polygon(a).buffer(-.015), (0, 1.), .03, W, w=.21, thick=.05, over=(0, 0), seed=seed, col=.9)
    m = upright(f, (0, 0, 0), 0.)
    P = [(0.03, x, max(z, .03)) for x, z in F.arch(w-.09, h-.06, 15)]
    F.limb(m, P, .042, W, "beam1", 6, (1.1, .95, .78))
    for z in (h*.24, h*.64):
        half = abs(np.interp(z, a[:8, 1], a[:8, 0]))-.07
        craft.member(m, (.055, -half, z), (.055, half, z), .06, .10, W, "beam0", up=(0, 0, 1), col=.95, seed=seed)
        for y in np.linspace(-half*.8, half*.8, 4):
            craft.turns(m, (.05, y, z), (0, 1, 0), .075, .115, 2, .010, S, up=(0, 0, 1), col=RUST)
    r = [(.075, .16*math.cos(q), h*.44+.16*math.sin(q)) for q in np.linspace(0, TAU, 13)]
    F.limb(m, r, .017, W, "beam1", 5, RUST, tip=False)
    m.solid((0, 0, h/2), (.12, w-.1, h-.05))
    return m


def rib(m, at, a, w, h, seed=0, t=.12, col=.9, ties=True, broken=False, grow=.0):
    """A bent rib under a dug roof: two poles pulled together and bound at the crown. at: the floor under its middle; it stands across the turn a."""
    at, s = np.asarray(at, float), side(a)
    A = F.arch(w-.06+grow, h-.05+grow, 25)
    import den_rich as R_
    P = [at+s*x+[0, 0, max(z-.06, -.1)] for x, z in A]
    if broken:
        P = P[:16]
    for q, k in ((P[:15], 1), (P[:9:-1], 2)):
        if len(q) > 2:
            R_.log(m, q, np.linspace(t*.72, t*.50, len(q)), W, "beam0" if k == 1 else "beam1", seed*5+k, col, 8, 2)
    if ties and not broken:
        for x in (-.16, .16):                               # where the two poles lie side by side they are bound twice
            R_.lashing(m, at+s*x+[0, 0, h-.125], s, t*.86, 6, .015, col=(.9, .66, .44))
    for k in (-1, 1):
        cliff_stone(m, at+s*k*(w/2-.03)-[0, 0, .06], t*1.25, seed+k+5)


def prop(m, a, b, seed=0, r=.075):
    """A pole wedged under a cracked roof, on a pad and with a head board."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    F.limb(m, [a, (a+b)/2+[.02, .01, 0], b], [r*1.1, r, r*.9], W, "beam1", 7, .9)
    craft.member(m, b-[.28, 0, 0], b+[.28, 0, 0], .16, .06, W, "board1", seed=seed)
    m.solid((a+b)/2, (.16, .16, float(b[2]-a[2])))


def boards_floor(m, poly, z, seed=0, along=(1, 0)):
    cover.boards_over(m, Polygon(poly), along, z, W, seed=seed)


# ---------------------------------------------------------------- paper
def card(m, G, box, mat=PAPER, col=1.):
    """A bent sheet of paper: G[r, c, 3] from its top row down, box = (u0, v0, u1, v1) of its picture."""
    G = np.asarray(G, float)
    r, c = G.shape[:2]
    u, v = np.meshgrid(np.linspace(box[0], box[2], c), np.linspace(box[3], box[1], r))
    m.grid(mat, G, np.stack([u, v], -1), col, True)


def charms(m, a, b, sag=.3, n=7, seed=0, size=.17):
    """A cord of orange paper charms between two points, each turned and lifted by its own breath of wind."""
    g = np.random.default_rng(seed+31)
    P = np.array(craft.sag(a, b, sag, 10))
    craft.rope(m, P, .007, S, sides=4, tail=False)
    d = F.unit((np.asarray(b, float)-a)*[1, 1, 0])
    for i in range(n):
        t = (i+.6+g.uniform(-.2, .2))/(n+.2)*10
        p = np.array([np.interp(t, range(len(P)), P[:, k]) for k in range(3)])
        k = size*g.uniform(.8, 1.2)
        q = g.normal(0, .5)
        e = d*math.cos(q)+np.cross([0, 0, 1.], d)*math.sin(q)
        w = np.cross(e, [0, 0, 1.])*g.normal(.02, .10)
        G = [[p+e*x*k*.52-np.array([0, 0, y*k])+w*y*y+np.cross(e, [0, 0, 1.])*.02*(x*x*4-.5) for x in (-.5, 0, .5)] for y in (0, .5, 1.)]
        card(m, G, PAPERS[f"charm{int(g.integers(4))}"], col=g.uniform(.85, 1.1))


KITES = dict(kit=.7, fox=1.2, great=2.3)                  # length of its body, metres


def kite(m, at, size="fox", yaw=0., tilt=.35, line=None, seed=0, tail=True):
    """A fox-kite: paper on crossed canes, a ribbon and a real tail's worth of dyed reed behind it. line: the point its cord goes to."""
    L = KITES.get(size, size)
    g = np.random.default_rng(seed)
    at = np.asarray(at, float)
    f = np.array([math.cos(yaw)*math.cos(tilt), math.sin(yaw)*math.cos(tilt), math.sin(tilt)])      # the way its nose points
    s = np.array([-math.sin(yaw), math.cos(yaw), 0])
    n = np.cross(f, s)
    G = []
    for y in np.linspace(.5, -.5, 5):
        G.append([at+f*y*L+s*x*L*.73+n*(.10*L*(1-(2*x)**2)*(1-.5*(y+.5))-.03*L) for x in np.linspace(-.5, .5, 5)])
    card(m, G, PAPERS["kite"], col=g.uniform(.9, 1.08))
    G = np.array(G)
    for q in ([G[0, 2], G[2, 2], G[4, 2]], [G[1, 0]+f*.1*L, G[1, 2]+f*.10*L, G[1, 4]+f*.1*L]):
        F.limb(m, np.array(q)+n*(-.012), .008*max(1, L), W, "beam1", 4, PALE, tip=False)
    if tail:
        p = G[4, 2]
        P = [p-f*.0*L+(-f*t+np.array([0, 0, -.55*t*t])+s*(.16*math.sin(t*6+seed)*t+.10*math.sin(t*11+2*seed)*t*t))*L*.62 for t in np.linspace(0, 1, 9)]
        R = np.interp(np.linspace(0, 1, 9), [0, .25, .72, 1.], [.012, .040, .068, .006])*L**.7      # a brush of dyed reed, fat below its middle, its tip left pale
        for k in range(9):                                  # its hairs stand off it
            i = 2+k % 6
            e = F.unit(np.asarray(P[min(i+1, 8)])-P[i-1]+g.normal(0, .35, 3)*.22*L)
            F.limb(m, [P[i], P[i]+e*.10*L+g.normal(0, .02, 3)*L], [R[i]*.7, .002], S, "reed", 4, (1.4, 1.3, 1.1) if i > 5 else (1.5, .66, .28), tip=False)
        F.limb(m, P, R, S, "reed", 6, np.r_[np.tile([1.45, .62, .26], (6, 1)), np.tile([1.4, 1.3, 1.1], (3, 1))], tip=False)
    if line is not None:
        craft.rope(m, craft.sag(at+n*.1*L, line, .10*L, 5), .005, S, sides=3, tail=False)


def mask(m, at, a, which=0, size=.27):
    """A fox mask of stiff paper on a wall, which a player can take: a piece of its own."""
    import den_room
    den_room.hang(m, f"FoxMask{which % 2}", at, a)


def mask_of(m, at, a, which=0, size=.27):
    """The mask itself."""
    s, o = side(a), out(a)
    at = np.asarray(at, float)
    G = [[at+s*x*size*.9+[0, 0, -y*size*1.18]+o*(.09*(1-(1.7*x)**2)*(1-abs(y-.65))+.02) for x in np.linspace(-.5, .5, 5)] for y in np.linspace(0, 1, 5)]
    card(m, G, PAPERS[f"mask{which % 2}"])


def lantern(m, at, h=.42, r=.15):
    """A paper lamp on bent canes, hung by a cord from `at`, its flame hidden. Returns where the light is."""
    at = np.asarray(at, float)
    T_ = np.linspace(.10, .92, 9)
    prof = [(r*(.52+.48*math.sin(math.pi*t)**.6)*(1.03 if i % 2 else .985), -h*(1-t)-.08) for i, t in enumerate(T_)]
    A = np.linspace(0, TAU, 17)
    G = np.array([[(at[0]+q*math.cos(a), at[1]+q*math.sin(a), at[2]+z) for a in A] for q, z in prof])
    m.grid(PANE, G, np.stack(np.meshgrid(np.linspace(0, 2, 17), np.linspace(0, .6, 9)), -1), np.array([.8 if i % 2 == 0 else 1. for i in range(9)])[:, None, None]*np.ones((9, 17, 3)), True)
    for z, q in ((prof[0][1], prof[0][0]), (prof[-1][1], prof[-1][0])):      # two turned rings of wood hold the paper, a bail over them, a tassel under
        F.limb(m, [at+[0, 0, z-.022], at+[0, 0, z-.012], at+[0, 0, z+.012], at+[0, 0, z+.022]], [q*.90, q*1.10, q*1.10, q*.90], W, "beam1", 12, (.62, .50, .42))
    for k in (-1, 1):
        F.limb(m, [at+[k*prof[-1][0]*.95, 0, prof[-1][1]], at+[k*prof[-1][0]*.8, 0, -.01], at+[k*.012, 0, .05]], .006, W, "beam1", 4, .6, tip=False)
    for i in range(7):
        a = i*TAU/7
        F.limb(m, [at+[0, 0, prof[0][1]-.02], at+out(a)*.012+[0, 0, prof[0][1]-.07], at+out(a)*.020+[0, 0, prof[0][1]-.15]], [.006, .005, .002], S, "reed", 3, (1.4, .62, .28), tip=False)
    craft.rope(m, [at+[0, 0, .30], at-[0, 0, .1]], .009, S, sides=4, tail=False)
    return at-[0, 0, h*.5+.08]


# ---------------------------------------------------------------- on a chamber's or a run's wall
def painting(m, c, a, z, w, h, which="frieze", flip=False, off=.018, shift=0., climb=0.):
    """climb: how far it rises for each metre round the wall, for a band beside a ramp. A painting laid on a chamber's wall, following it: the middle of its foot at the turn a and height z. Where a gate cuts it, it stops. which: a word of MURALS or a box of the sheet."""
    b = MURALS[which] if isinstance(which, str) else which
    a = a % TAU
    if which not in ("run",) and isinstance(which, str) and not which.startswith("hand"):
        c.__dict__.setdefault("kept", []).append((a, z, w, h))
    nu, nv = max(3, round(w/.35)), max(3, round(h/.35))
    v0 = float(np.interp(z, c.z_, c.v_))
    u = c.R*a+np.linspace(-w/2, w/2, nu+1)*c.R/max(c.rz(z+h/2), .5)
    v = v0+np.linspace(0, h, nv+1)
    U, V = np.meshgrid(u, v)
    g = np.random.default_rng(int(abs(a)*100)+7)              # its edge is where the plaster has let go, never a ruled line
    e = [(x, v[0]+g.uniform(0, .10)*h) for x in np.linspace(u[0], u[-1], 11)]+[(u[-1]-g.uniform(0, .09)*w, y) for y in np.linspace(v[0], v[-1], 6)[1:-1]]
    e += [(x, v[-1]-g.uniform(0, .13)*h) for x in np.linspace(u[-1], u[0], 11)]+[(u[0]+g.uniform(0, .09)*w, y) for y in np.linspace(v[-1], v[0], 6)[1:-1]]
    if climb:                                              # laid level in its own measure, and leant over by the way a point on it is found
        flat, mid_ = c.f, c.R*a
        lean = lambda uu, vv: flat(uu, np.asarray(vv)+(np.asarray(uu)-mid_)*climb)
        e = [(x, v[0]+(y-v[0])*.5 if y < v[0]+.3*h else v[-1]+(y-v[-1])*.5) for x, y in [(u[0], v[0]), (u[-1], v[0]), (u[-1], v[-1]), (u[0], v[-1])]]
    else:
        lean = c.f
    region = Polygon(e).buffer(0)
    for q in c.cuts:
        import shapely.affinity as af
        for k in (-1, 0, 1):
            region = region.difference(af.translate(q[0], k*TAU*c.R))
    T = F.tiles(region, u, v)
    if not len(T):
        return
    axis = lambda P: F.unit(np.stack([c.at[0]-P[..., 0], c.at[1]-P[..., 1], .25*(c.at[2]+c.H*.3-P[..., 2])], -1))
    fn = lambda uu, vv: (lambda P: P+axis(P)*off)(lean(uu, vv))
    def uv(P, uu, vv):
        x, y = (uu-u[0])/(u[-1]-u[0]), (vv-v[0])/(v[-1]-v[0])
        x = x if flip else 1-x                              # seen from inside, the wall runs the other way
        return np.stack([b[0]+(b[2]-b[0])*x+shift, b[1]+(b[3]-b[1])*y], -1)
    F.skin(m, MURAL, T, fn, uv, axis, lambda P, n: np.full(P.shape, .95))


def painting_run(m, r, t0, t1, z, h, which="frieze", sides=(-1, 1), off=.02):
    """The same along a passage's walls, from t0 to t1 of its length."""
    b = MURALS[which]
    i0, i1 = round(t0*r.n), round(t1*r.n)
    for k in sides:
        rows = []
        for i in range(i0, i1+1):
            ring = r.ring(i)
            half = ring[:8] if (ring[0]-r.P[i]) @ r.S[i]*k > 0 else ring[7:][::-1]
            zz = half[:, 2]-r.P[i, 2]
            q = np.linspace(z, z+h, 5)
            p = np.stack([np.interp(q, zz, half[:, j]) for j in range(3)], -1)
            rows.append(p+F.unit(r.P[i]+[0, 0, 1.2]-p)*off)
        G = np.array(rows)
        L = r.s[i0:i1+1]-r.s[i0]
        n = max(1, round(L[-1]/(h*(b[2]-b[0])/(b[3]-b[1]))))
        x = L/L[-1]*n
        UV = np.stack(np.broadcast_arrays((b[0]+(b[2]-b[0])*(x if k < 0 else n-x))[:, None], np.linspace(b[1]+.004, b[3]-.004, 5)[None]), -1)
        j = len(G)//2
        nn = np.cross(G[j, 1]-G[j, 0], G[min(j+1, len(G)-1), 0]-G[j, 0]) @ (r.P[i0+j]-G[j, 0])
        m.grid(MURAL, G, UV, .95, True, back=nn < 0)


def shelf(c, a, z=.95, w=1.5, h=.50, deep=.42):
    """A clay shelf cut in a chamber's wall, in the three lengths SHELVES. Returns its top's middle and turn: goods lie there."""
    s = F.hole(w, h, 14, .32)
    p, a = c.niche(a, z, shape=s, deep=deep, back=.93, tint=1.25)
    return c.at+c.dir(a)*(c.rz(z+h/2)+deep*.45)+[0, 0, z+.012], a, (w-.12, deep*.8, h*.8)


SHELVES = (.9, 1.5, 2.3)


def awning(m, a, b, c, d, row="brown", seed=0):
    """A cloth pitched for shade: a, b its high edge, c, d its low one (c under b). It sags between its ties, laps its ridge pole, and every corner is roped to a peg or a pole."""
    a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d))
    X, Y = np.linspace(0, 1, 13), np.linspace(-.10, 1, 9)
    over = lambda y: max(0., -y)
    G = np.array([[(a*(1-x)+b*x)*(1-max(y, 0))+(d*(1-x)+c*x)*max(y, 0)+F.unit(a-d)*over(y)*1.1-np.array([0, 0, 1.])*(over(y)*2.6+(.13*math.sin(math.pi*x)*math.sin(math.pi*max(y, 0))+.05*abs(math.sin(2*math.pi*x))*max(y, 0)+.018*math.sin(x*23+y*5+seed)*max(y, 0))) for x in X] for y in Y])
    D = dyes()
    m.grid("LmCloth", G, np.stack(np.broadcast_arrays(X[None]*.8+.1, D.v(row, np.linspace(.97, .04, 9))[:, None]), -1), np.interp(Y, [-.1, 0, .1, 1.], [.7, .8, 1., .92])[:, None, None]*np.ones(G.shape), True)
    m.grid("LmCloth", G-[0, 0, .012], np.stack(np.broadcast_arrays(X[None]*.8+.1, D.v(row, np.linspace(.97, .04, 9))[:, None]), -1), .55, True)
    F.limb(m, [a-(b-a)*.08, (a+b)/2+[0, 0, .02], b+(b-a)*.08], .038, W, "beam1", 6, .95)
    for p, k in ((a, 1), (b, -1)):
        craft.bind(m, p+(b-a)*.02*k, b-a, .05, 4, S, rope=.010, sides=7)


def cloth_panel(m, c, a, z, w, h, row="orange", seed=0):
    """A hanging on a chamber's wall, from a pole."""
    s, o = c.side(a), -c.dir(a)
    p = c.at+c.dir(a)*(c.rz(z)-.12)+[0, 0, z]
    F.limb(m, [p-s*(w/2+.1), p, p+s*(w/2+.1)], .022, W, "beam1", 6, PALE)
    q = c.at+c.dir(a)*(c.rz(z-h)-.10)+[0, 0, z-h]
    m.add(wares.cloth([p-s*w/2, p+s*w/2, q+s*w/2*.97, q-s*w/2*.97], dyes(), row, sag=.03, hem="raw", seed=seed))


def run_roots(m, r, n=20, seed=0):
    """Roots down the walls of a passage: out of the roof's shoulder, over the earth between what holds it up."""
    g = np.random.default_rng(seed+5)
    import den_rich as R_
    R_.run_masses(R_.more(m), r, max(2, n//4), seed, .62)
    for i in range(n):
        p, a, w, h = r.at(g.uniform(.05, .95))
        k, o, s = (1 if i % 2 else -1), out(a), side(a)
        A = F.arch(2*w, h, 25)
        A = A[12:] if k > 0 else A[:13][::-1]
        P, d = [], 0.
        for j in range(1, int(g.integers(5, 11))):
            d += g.normal(0, .07)
            x, z = A[j]
            P.append(p+s*-x*.985+o*d+[0, 0, z-.02])
        if len(P) > 2:
            F.limb(m, P, np.linspace(g.uniform(.022, .05), .007, len(P)), W, "beam0", 5, np.array([.95, .82, .66])*g.uniform(.75, 1.05), tip=False)


def clay_case(m, at, a, w=.78, d=.34, h=.82, seed=0):
    """A small case of clay and lath against a wall: two shelves and a top, its corners rubbed round. Returns its shelves for Room.top: (middle, turn it backs to, (wide, deep, high))."""
    at, o, s = np.asarray(at, float), out(a), side(a)
    g = np.random.default_rng(seed+61)
    t = .085                                                # it was built up by hand as one lump: two holes in a block, every edge as round as a loaf's
    def sheet(rows, col, flip=False):
        G = np.array(rows)
        G = G+F.noise3(G, seed+5, .35, 2)[..., None]*o*.010
        w_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, G.shape[1]//2], axis=0), axis=1))]
        l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[G.shape[0]//2], axis=0), axis=1))]
        k = np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0])
        m.grid(EARTH, G, np.stack(np.broadcast_arrays(l_[None]/2.2+seed*.31, w_[:, None]/2.2+seed*.17), -1), np.asarray(col, float).reshape(-1, 1, 1)*np.array([1.06, .94, .84])*np.ones(G.shape), True, back=bool((k @ way > 0) == flip))
    X = np.linspace(-1, 1, 7)
    bow = lambda x, z: 1+.03*math.sin(z*7+seed)+.10*max(0, 1-z/.16)      # it spreads where it meets the floor
    way = UP_ = np.array([0, 0, 1.])
    sheet([[at+s*x*w/2+o*y*d/2+[0, 0, z+.012*math.cos(x*5+seed)] for x in X] for y, z in ((-1.02, h-.04), (-.85, h), (.7, h), (.98, h-.022), (1.06, h-.06))], [.8, .98, 1.12, 1.2, .9])
    for k in (-1, 1):
        way = s*k
        sheet([[at+s*k*(w/2*bow(k, z)-q)+o*y*d/2+[0, 0, z] for z, q in ((-.04, 0), (.12, 0), (h*.5, .004), (h*.85, 0), (h-.02, .022))] for y in (-1, 0, .82, 1.0)], [.7, .85, .98, 1.1])
    way = o
    zs = ((.10, h*.5-t*.5), (h*.5+t*.5, h-t))
    got = []
    for i, (z0, z1) in enumerate(zs):                       # each hole: a mouth with a round rim, its floor, roof, cheeks and back
        A = np.linspace(0, TAU, 21)
        e = lambda q: np.stack([np.sign(np.cos(A))*np.abs(np.cos(A))**.42*(w/2-t)*q, (z0+z1)/2+np.sign(np.sin(A))*np.abs(np.sin(A))**.42*(z1-z0)/2*q], -1)
        rows = [[at+s*x+o*y+[0, 0, z] for x, z in e(q)] for q, y in ((1.10, d/2*1.00), (1.03, d/2*1.03), (1.0, d/2*.93), (.99, 0), (.96, -d/2*.85), (.02, -d/2*.90))]
        G = np.array(rows)
        k = np.cross(G[2, 6]-G[2, 5], G[3, 5]-G[2, 5]) @ (at+[0, 0, (z0+z1)/2]-G[2, 5]) < 0
        m.grid(EARTH, G, np.stack(np.broadcast_arrays(A[None]*.14+seed*.3, np.array([0, .03, .07, .2, .34, .5])[:, None]*.6), -1), np.array([1., 1.22, .95, .62, .42, .34])[:, None, None]*np.array([1.06, .94, .84])*np.ones(G.shape), True, back=bool(k))
        got.append((at+[0, 0, z0+.004], a+math.pi, (w-.26, d-.08, z1-z0-.03)))
    got.append((at+[0, 0, h+.008], a+math.pi, (w-.12, d-.06, .4)))
    Z = [(-.05, .10), (h*.5-t*.5, h*.5+t*.5), (h-t, h-.03)]
    for z0, z1 in Z:                                        # the face between the holes
        sheet([[at+s*x*w/2*.98+o*(d/2+.022*math.sin(math.pi*y)+(.03 if z0 < 0 else 0)*(1-y))+[0, 0, z0+(z1-z0)*y] for x in X] for y in (0, .33, .67, 1.)], [.72 if z0 < 0 else .95, 1.04, 1.1, 1.])
    for k in (-1, 1):
        sheet([[at+s*k*(w/2-t+t*y)+o*(d/2+.020*math.sin(math.pi*y))+[0, 0, z] for y in (0., .4, .8, 1.02)] for z in np.linspace(-.04, h-.03, 6)], [.7, .95, 1.03, 1., 1.05, 1.1])
    m.solid(at+[0, 0, h/2], (d, w, h), a)
    return got


def roots(m, c, n=7, seed=0, long=(.6, 1.6), spread=.75):
    """Roots come through a dug roof and feel their way down its wall: thick where they enter, lying on the earth all the way, forked, each end pressed into it."""
    g = np.random.default_rng(seed+9)
    col = np.array([.95, .85, .72])
    L, busy = c.v_[-1], [(q[0], q[1]) for q in c.niches]
    def crawl(u, v, length, r, k, away):
        P, d = [], g.normal(0, .5)
        while length > 0 and v > 1.0:
            a = u/c.R
            z = float(np.interp(v, c.v_, c.z_))
            if any(abs(math.remainder(a-b, TAU))*c.rz(z) < .55 and -.2 < z-h < .75 for b, h in busy) or z < 2.7 and any(abs(math.remainder(a-q[0], TAU))*c.R < q[5]/2+.3 for q in c.gates):
                break
            p = c.f(np.array(u), np.array(v))
            P.append(p-np.array([*(p-c.at)[:2], 0])/max(.3, np.hypot(*(p-c.at)[:2]))*r*(.55-.75*len(P)/9))
            t = .22
            d = .7*d+g.normal(0, .32)
            q = max(.35, float(np.interp(v, c.v_, c.r_)))
            u, v, length = u+t*math.sin(d)*c.R/q, v-t*math.cos(d*.8), length-t
        if len(P) > 4:
            P[0] = P[0]-F.unit(P[0]-(c.at+[0, 0, c.H*.4]))*-.10     # and it comes out of the earth
            P[-1] = P[-1]+F.unit(P[-1]-(c.at+[0, 0, c.H*.4]))*(r+.03)      # its end goes back into the earth
            F.limb(m, P, np.linspace(r, r*.22, len(P)), W, "beam0", 6 if r > .03 else 5, col*k, tip=False)
        return P
    import den_rich as R_
    R_.roots_of(R_.more(m), c, max(4, round(n*.62)), seed, .80+.07*min(c.R, 5))
    for _ in range(max(3, n//2)):
        a, v = g.uniform(0, TAU), L*(1-g.uniform(.12, .42))
        if any(abs(math.remainder(a-k, TAU))*c.R < w_/2+.5 for k, _, w_, _ in getattr(c, "kept", ())):
            continue
        r, k, ln = g.uniform(.030, .062), g.uniform(.75, 1.05), g.uniform(*long)*1.25
        P = crawl(a*c.R, v, ln, r, k, 0)
        for q in range(2):                                  # and forks off it
            len(P) > 4 and crawl(a*c.R+g.normal(0, .12)*c.R/max(.4, c.rz(float(np.interp(v, c.v_, c.z_)))), v-g.uniform(.15, .5), ln*g.uniform(.4, .7), r*.55, k, 1)


# ---------------------------------------------------------------- furniture the fox-folk alone have
def hearth(m, at, r=.62, hood=None, seed=0):
    """A round clay hearth dug in the middle of a floor, a kerb of stones pressed in its rim. hood: the height of the crown above, for a cone of clay on withies that takes the smoke out. Fire goes at the returned point."""
    at = np.asarray(at, float)
    prof = [(r*.02, .03), (r*.62, .025), (r*.70, .10), (r*.74, .24), (r*.88, .27), (r*1.02, .22), (r*1.10, .0)]
    m.lathe(EARTH, at, prof, 18, np.array([.16, .22, .3, .75, .95, .9, .6]), wraps=1)
    g = np.random.default_rng(seed)
    from den_green import boulder
    import den_rich as R_
    for ring, (q, z, k) in enumerate(((1.0, .10, .125), (.90, .245, .080))):      # river stones as they came, bedded in the clay and sooted on the side of the fire
        a = g.uniform(0, 1)
        end = a+TAU
        while a < end-.12:
            b = k*g.uniform(.75, 1.35)
            if ring == 0 or g.random() < .72:
                boulder(m, at+out(a)*r*(q+g.normal(0, .02))+[0, 0, z], b, seed*50+int(a*30)+ring*400, .74, np.array([.80, .78, .74])*g.uniform(.55, 1.05), .12)
            a += b*1.75/(r*q)
    for i in range(6):                                      # what is left of the last logs, their ends in the ring's middle
        a = i*TAU/6+.4+g.normal(0, .15)
        l = g.uniform(.45, .70)
        R_.log(m, [at+out(a)*r*l+[0, 0, .07], at+out(a+.1)*r*l*.5+[0, 0, .13], at+out(a+.3)*.05+[0, 0, .19+.02*i]], [.052, .046, .034], W, "beam0", seed+i, np.array([.55, .24, .12]), 7, 1)
    for i in range(26):                                     # charcoal, and ash round it
        a, q = g.uniform(0, TAU), r*.62*math.sqrt(g.random())
        boulder(m, at+out(a)*q+[0, 0, .055], g.uniform(.016, .040), seed+i, .8, (.16, .14, .13) if i % 3 else (.62, .58, .54), 0.)
    if hood:
        z = 2.12
        P = [(r*1.22, z), (r*1.26, z+.07), (r*1.02, z+.30), (r*.62, z+.62), (.24, z+1.0), (.20, max(z+1.05, hood+.1))]
        m.lathe(LIME, at, P, 14, np.array([.9, .95, .9, .85, .78, .7]), wraps=1)
        m.lathe(EARTH, at, [(q-.045, zz+.01) for q, zz in P[::-1]], 14, .34, wraps=1)
        cover_ring(m, at+[0, 0, z+.03], r*1.25, .035)
        for i in range(4):
            a = i*TAU/4+.5
            craft.rope(m, [at+out(a)*r*1.24+[0, 0, z+.05], at+out(a)*(r*1.24+.25)+[0, 0, hood-.15]], .011, S, sides=4, tail=False)
    m.solid(at+[0, 0, .12], (2*r, 2*r, .27))
    return at+[0, 0, .10]


def cover_ring(m, at, r, t, stock=None, col=RUST, row=None):
    """A withy bent round into a ring."""
    P = [np.asarray(at, float)+out(a)*r for a in np.linspace(0, TAU, 17)]
    F.limb(m, P, t, stock or W, row or "beam1", 6, col, tip=False)


def nest(m, at, a=0., long=1.15, wide=.95, seed=0, pillow=True):
    """A fox-kin's bed: a low clay kerb in an egg shape, reed laid in it, a dyed mat and a rolled head-rest. For a grown player give long=2.1, wide=1.05 and lay the game's pallet in it instead (fill=False by pillow)."""
    at, d, s = np.asarray(at, float), out(a), side(a)
    A = np.linspace(0, TAU, 19)
    g = np.random.default_rng(seed)
    e = lambda k, kk: [d*long/2*k*math.cos(q)*(1+.05*math.cos(q))+s*wide/2*kk*math.sin(q) for q in A]
    rows = [(1.0, 1.0, .10, .85), (1.03, 1.04, .22, 1.), (1.16, 1.20, .235, 1.05), (1.24, 1.30, .14, .95), (1.27, 1.34, -.02, .6)]
    G = np.array([[at+p+[0, 0, z] for p in e(k, kk)] for k, kk, z, _ in rows])
    G = G+F.noise3(G, seed+9, .45, 2)[..., None]*[.016, .016, .010]
    m.grid(EARTH, G, np.stack(np.broadcast_arrays(np.linspace(0, 1, 19)[None], np.arange(5)[:, None]*.05), -1), np.array([r[3] for r in rows])[:, None, None]*np.ones(G.shape)*(.86, .80, .72)*(1+.10*F.noise3(G, seed+3, .5, 2))[..., None], True, back=True)
    if not pillow:                                          # reed strewn under the pallet
        cover.mat_over(m, [at+d*x*long*.40+s*y*wide*.36+[0, 0, .015] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], S, fringe=.2, hem=False, thick=.012, seed=seed)
    if pillow and long < 1.6:                               # withies woven round stakes on the kerb, so that no child rolls out
        import den_rich as R_
        R_.scatter(m, at+[0, 0, .185], min(long, wide)*.40, 34, seed, "straw")
        for j, z in enumerate((.25, .285, .32, .355, .39)):
            F.limb(m, [at+p*(1+.012*math.sin(i*math.pi+j*math.pi))+[0, 0, z+.012*math.sin(i*2.1+j+seed)] for i, p in enumerate(e(1.10, 1.13))], .021, W, "beam1", 5, np.array([.95, .80, .60])*(1.02-.10*(j*3 % 5)), tip=False)
        for i in range(0, 18, 2):
            p = at+e(1.10, 1.13)[i]
            F.limb(m, [p+[0, 0, .18], p+[0, 0, .455+.03*math.sin(i*2.)]], [.017, .012], W, "beam1", 5, (1., .86, .66))
    if pillow:
        K = np.linspace(-1, 1, 5)
        G = np.array([[at+d*x*long*.46+s*y*wide*.46*math.sqrt(max(0, 1.03-x*x*.75))+[0, 0, .13+.05*(1-x*x)*(1-y*y)+.012*g.normal()] for y in K] for x in np.linspace(-1, 1, 6)])
        cover.mat_over(m, G, S, fringe=.05, hem=True, seed=seed)
        P = [at-d*long*.33+s*y*wide*.33+[0, 0, .24] for y in np.linspace(-1, 1, 5)]
        F.limb(m, P, [.055, .085, .09, .085, .055], S, "reed", 8, (1.4, .72, .36))
        for q in (1, 3):
            craft.bind(m, P[q], s, .087, 2, S, rope=.009, sides=8, col=(1.1, .9, .7))
        m.solid(at+[0, 0, .11], (long*1.22, wide*1.25, .22), a)


def low_table(m, at, r=.52, h=.36, seed=0):
    """A slice of a great trunk on three stub feet, worn hollow by dishes."""
    at = np.asarray(at, float)
    craft.turned(m, at, (0, 0, 1), [(h-.085, r*.90), (h-.07, r*.985), (h-.02, r), (h, r*.975)], W, "end", 14, .95, cap=False)
    A = np.linspace(0, TAU, 15)
    n = W.rows["end"]
    G = np.array([[at+out(a)*r*.975*k+[0, 0, h-.012*(1-k*k)] for a in A] for k in (1., .55, .01)])
    c = (n[1]-n[0])
    UV = np.array([[(c*.5+c*.46*k*math.cos(a), float(W.v("end", .5+.46*k*math.sin(a)))) for a in A] for k in (1., .55, .01)])
    m.grid(W.mat, G, UV, (1.12, 1.05, .95), True)
    for i in range(3):
        a = i*TAU/3+seed
        F.limb(m, [at+out(a)*r*.62+[0, 0, h-.06], at+out(a)*r*.80], [.065, .05], W, "beam0", 7, .85)
    m.solid(at+[0, 0, h/2], (1.7*r, 1.7*r, h))


def seat(m, at, r=.24, h=.20, seed=0):
    """A round of coiled reed to sit on."""
    at, n = np.asarray(at, float), 4
    c = (1.2, 1., .8) if seed % 2 else (1.4, .75, .42)
    t = h/n
    for i in range(n):                                      # coil on coil, then the last one wound in to its middle
        cover_ring(m, at+[0, 0, t*(i+.5)], r*(.97 if i % 2 else 1.)-t*.4, t*.56, S, np.array(c)*(.72+.09*i), "rope")
    for q in (.70, .38, .10):
        cover_ring(m, at+[0, 0, h-t*.42], r*q, r*.17, S, c, "rope")
    m.solid(at+[0, 0, h/2], (1.7*r, 1.7*r, h))


def peg_rail(m, c, a, z, w=1.6, n=5, seed=0, toys=True):
    """A bent rail on a chamber's wall, pegs in it, and on some pegs what children left: a carved fox, a ring of tails, a clay bell, tied on."""
    g = np.random.default_rng(seed)
    A = np.linspace(a-w/2/c.R, a+w/2/c.R, 7)
    r = c.rz(z)
    F.limb(m, [c.at+c.dir(q)*(r-.02)+[0, 0, z] for q in A], .04, W, "beam1", 6, .95)
    for i in range(n):
        q = a+(i-(n-1)/2)*w/n/c.R
        p = c.at+c.dir(q)*(r-.04)+[0, 0, z]
        e = p-c.dir(q)*.14+[0, 0, .05]
        F.limb(m, [p, e], [.016, .012], W, "beam1", 5, PALE)
        if toys and i % 2 == seed % 2:
            toy(m, e-[0, 0, .05]+c.dir(q)*.03, q+math.pi/2, int(g.integers(3)))
    return A


def toy(m, at, a, kind=0, size=.20):
    """A carved thing hung by its cord: 0 a fox, 1 a clay bell, 2 a ring of tails. Tied where it hangs."""
    at, d = np.asarray(at, float), out(a)
    craft.rope(m, [at+[0, 0, .06], at], .005, S, sides=3, tail=False)
    if kind == 0:
        z = np.array([0, 0, 1.])
        F.limb(m, [at+d*x*size-z*(.03+y*size) for x, y in ((-.55, .02), (-.36, -.03), (-.1, .02), (.18, .03), (.42, -.02), (.72, -.24))], np.array([.008, .032, .036, .034, .036, .004])*size/.2, W, "beam1", 6, np.r_[np.tile(RUST, (5, 1)), [PALE]], tip=False)
        for x in (-.28, .24):
            for y in (-.018, .018):
                F.limb(m, [at+d*x*size-z*.05+side(a)*y, at+d*(x+.03)*size-z*(.05+.42*size)+side(a)*y*1.4], [.013, .008], W, "beam1", 4, RUST)
        for y in (-.02, .02):
            F.limb(m, [at-d*.36*size+side(a)*y-z*.01, at-d*.34*size+side(a)*y*1.3+z*.035], [.014, .002], W, "beam1", 4, RUST, tip=False)
    elif kind == 1:
        m.lathe(GOODS, at-[0, 0, size*.8], [(size*.42, 0), (size*.40, size*.12), (size*.30, size*.45), (size*.20, size*.70), (.01, size*.80)], 10, .95)
    else:
        P = [at-[0, 0, size*.5]+(d*math.cos(q)+np.array([0, 0, 1.])*math.sin(q))*size*.42 for q in np.linspace(0, TAU, 13)]
        F.limb(m, P, np.tile([.012, .024, .020], 5)[:13], S, "reed", 5, (1.45, .65, .28), tip=False)


def false_wall(m, at, a, w, h, seed=0, open_=0.):
    """A wall of woven roots and withies that shuts an arch and turns on a post at its side: from before it is only the den's own root-grown wall. open_: how far it has been turned."""
    at = np.asarray(at, float)
    f = mesh.Mesh()
    cover.wattle(f, (-w/2+.06, 0), (w/2-.06, 0), .02, h*.74, S, W, gap=.30, seed=seed, col=.85)
    g = np.random.default_rng(seed)
    for i in range(11):
        x = g.uniform(-w*.45, w*.45)
        P, z = [], h*.96-abs(x)/w*h*.5
        q = np.array([x, -.06, z])
        while q[2] > .03 and len(P) < 12:
            P.append(q.copy())
            q = q+[g.normal(0, .09), g.normal(0, .02), -h*.11]
            q[0] = np.clip(q[0], -w*.48, w*.48)
            q[1] = np.clip(q[1], -.12, -.04)
        if len(P) > 2:
            F.limb(f, P, np.linspace(g.uniform(.03, .055), .012, len(P)), W, "beam0", 5, np.array([.98, .84, .68])*g.uniform(.75, 1.05))
    A = F.arch(w-.10, h-.05, 13)
    F.limb(f, [(x, 0, max(z, 0.)) for x, z in A], .04, W, "beam1", 6, .85)
    f.solid((0, 0, h/2), (w-.1, .14, h))
    c, s = math.cos(open_), math.sin(open_)
    hinge = at+side(a)*w/2*0
    m.add(f, hinge, a+math.pi/2+open_)


# ---------------------------------------------------------------- jars
def jar(m, at, h=.8, r=.26, ware=0, seed=0, lid=False, state="whole", sunk=0., lean=0.):
    """The fox-folk's store jar. state: whole, or smashed: the lower half with its broken lip, and sherds. sunk: how much is in the earth."""
    at = np.asarray(at, float)-[0, 0, sunk]
    if state == "whole":
        m.add(wares.jar(pots(), f"ware{ware}", h, r, lid=W if lid else None, handles=False, seed=seed), at, seed*.7)
        return
    g = np.random.default_rng(seed)
    n = 13
    A = np.linspace(0, TAU, n)
    e = g.uniform(.38, .72, n)
    e[-1] = e[0]
    v = lambda t: 1-(.01+.24*t)
    G = np.array([[(at[0]+r*q*math.cos(a), at[1]+r*q*math.sin(a), at[2]+h*min(z, k)) for a, k in zip(A, e)] for q, z in ((.55, 0.), (.82, .18), (1., .40), (1., .72))])
    UV = np.stack(np.broadcast_arrays(np.linspace(0, 1, n)[None], np.array([v(.95), v(.7), v(.45), v(.2)])[:, None]), -1)
    m.grid(GOODS, G, UV, .9, True)
    I = np.array([[(at[0]+(r*q-.02)*math.cos(a), at[1]+(r*q-.02)*math.sin(a), at[2]+h*min(z, k)-.002) for a, k in zip(A, e)] for q, z in ((1., .72), (1., .40), (.82, .18), (.0, .10))])
    m.grid(GOODS, I, UV[::-1], .45, True)
    for i in range(6):
        a, d = g.uniform(0, TAU), r*g.uniform(1.15, 2.)
        p = at+out(a)*d+[0, 0, sunk+.012]
        b = g.uniform(0, TAU)
        q = [p+out(b+k*TAU/4+g.normal(0, .25))*g.uniform(.05, .11)+[0, 0, g.uniform(0, .04)] for k in range(4)]
        m.poly(GOODS, q, [(.1, v(.5)), (.16, v(.5)), (.16, v(.62)), (.1, v(.62))], .85)
        m.poly(GOODS, q[::-1], [(.1, v(.5)), (.16, v(.5)), (.16, v(.62)), (.1, v(.62))], .5)


CLAY_ = craft.Stock(EARTH, dict(all=(0., 1.)), 4., "all")
CLAY_L = craft.Stock(LIME, dict(all=(0., 1.), end=(0., 1.)), 2., "all")


def neck_jars(m, c, turns, z=.5, seed=0, deep=.34):
    """Jars bedded in a chamber's wall up to their necks, mouths out: whole, open and smashed by turns."""
    for i, a in enumerate(turns):
        r = c.rz(z)
        f = mesh.Mesh()
        jar(f, (0, 0, 0), .62, .22, i % 2, seed+i, lid=i % 3 == 0)
        # laid on its side, its mouth to the room
        t = -(math.pi/2-.22)
        R = np.array([[math.cos(t), 0, -math.sin(t)], [0, 1, 0], [math.sin(t), 0, math.cos(t)]])
        q = mesh.Mesh()
        for mat, rows in f.parts.items():
            for P, UV, C, N in rows:
                q._put(mat, P @ R, UV, C, N @ R)
        m.add(q, c.at+c.dir(a)*(r+deep)+[0, 0, z], a)
        o, y = -c.dir(a), c.side(a)                         # pressed into a collar of clay, thickest under it
        e = c.at+c.dir(a)*(r-.01)+[0, 0, z+.03]
        A = np.linspace(0, TAU, 15)
        F.limb(m, [e+y*math.cos(b)*.24+np.array([0, 0, 1.])*math.sin(b)*.235+o*.02*math.sin(b*3+i) for b in A], .06+.035*np.clip(-np.sin(A), 0, 1), CLAY_, "all", 6, .95, tip=False, up=(0, 0, 1))


def vent(m, at, h=.7, r=.19, seed=0, lean=(.05, 0)):
    """A clay chimney pot out of the turf, its rim nicked. Returns where smoke comes out."""
    at = np.asarray(at, float)
    m.lathe(EARTH, at-[0, 0, .3], [(r*1.9, .1), (r*1.5, .32), (r*1.1, .45)], 12, (.8, .85, .9), wraps=1)
    for q, prof, c in ((1, [(r, 0), (r*.92, h*.4), (r*.86, h*.75), (r*1.12, h*.88), (r*1.2, h*.93), (r*1.08, h)], 1.), (0, [(r*.95, h), (r*.72, h*.8), (r*.72, h*.3)], .28)):
        m.lathe(GOODS, at, prof, 12, c, wraps=1)
    m.solid(at+[0, 0, h/2], (2*r, 2*r, h))
    return at+[0, 0, h+.03]


def line_pole(m, at, bend, h=3.2, pipe=None, seed=0):
    """A thin pole bent by the wind over a clay pipe in the turf; its line runs down the pipe to a kite below."""
    at, bend = np.asarray(at, float), np.asarray(bend, float)
    P = [at+[0, 0, h*t]+np.array([*bend, 0])*t**2.2-[0, 0, .18*h*t**3*np.hypot(*bend)/2] for t in np.linspace(0, 1, 9)]
    F.limb(m, P, np.linspace(.045, .012, 9), W, "beam1", 6, PALE)
    if pipe is not None:
        e = vent(m, pipe, .34, .10, seed)
        craft.rope(m, craft.sag(P[-1], e, .12, 6), .006, S, sides=3, tail=False)
        if seed % 3 != 1:                                   # a streamer of oiled paper that has torn in the wind
            d = np.array([*(bend/max(.01, np.hypot(*bend))), 0.])
            t = np.linspace(0, 1, 6)
            top = P[-3]-d*.07+np.array([0, 0, .11])
            craft.bind(m, P[-3], P[-2]-P[-3], .030, 5, S, rope=.008, sides=6, col=(1.1, .8, .55))
            card(m, [[top+d*1.5*x+np.array([0, 0, -.22*y*(1-.5*x)-.30*x*x+.10*math.sin(x*8+seed)]) for x in t] for y in (0., 1.)], PAPERS["ribbon"], col=1.05)
        craft.bind(m, P[-2], P[-1]-P[-2], .022, 3, S, rope=.007, sides=6)
        kite_scrap = [[P[-2]+[x*.12, .02*x, .04-y*.3] for x in (-.5, .5)] for y in (0, .5, 1.)]
        card(m, kite_scrap, PAPERS["charm2"])


def pebble(m, at, r, col=.9):
    cliff_stone(m, at, r, int(abs(at[0]*31+at[1]*17)) % 97)


__all__ = [k for k in dir() if not k.startswith("_")]
