"""What a player takes from where it hangs, each a small model of its own with its zero at the hook; and the few heavy things of a hearth and a wet edge.

    import things as H
    H.hang(m, "HungFish0", at, yaw)                 # the mesh remembers the hook, through every Mesh.add; nothing is cast into it
    for key, at, yaw in H.hooks(m): ...             # taken out when the scene is whole: stand H.TAKEN[key](P) there, a model of its own
    m.add(H.cauldron(P), (0, 0, .50))               # hangs from the crane of fittings.hearth
    H.moss_on(m, P, line, 40, seed)                 # what grows along the wet edge of a jetty or a raft

items.json beside this file says what each gives. Whatever lies loose on a table, a shelf or a floor is a held thing laid by a goods row, never part of a mesh."""
import math

import numpy as np

from lite import cover, craft
from lite.mesh import Mesh
from sheets import hung

TAU, Z = math.tau, np.array([0, 0, 1.])
HOOK = "hook:"


def V(*q): return np.array(q, float)


def spin(a): return V(math.cos(a), math.sin(a), 0)


def hang(m, key, at, yaw=0.):
    """Remember that the piece `key` hangs at `at`: one marker triangle under the name of no sheet, so that it turns and moves with the mesh."""
    at = np.asarray(at, float)
    p = np.array([[at, at+spin(yaw)*.1, at+Z*.1]])
    m.parts.setdefault(HOOK+key, []).append((p, np.zeros((1, 3, 2)), np.ones((1, 3, 3)), np.tile(V(0, 0, 1), (1, 3, 1))))


def hooks(m):
    """Take every hook out of a finished mesh: [(key, at, yaw)]."""
    out = []
    for k in [k for k in m.parts if k.startswith(HOOK)]:
        for p, *_ in m.parts.pop(k):
            for t in np.reshape(p, (-1, 3, 3)):
                d = t[1]-t[0]
                out.append((k[len(HOOK):], t[0], math.atan2(d[1], d[0])))
    return out


def _made(f):
    def go(P):
        m = Mesh()
        f(m, P)
        lo, hi = (np.asarray(q, float) for q in m.bounds())
        m.solid((lo+hi)/2, np.maximum(hi-lo, .04))
        return m
    return go


def _fish(k):
    def f(m, P):
        craft.rope(m, [(0, 0, .015), (0, 0, -.05)], .006, P.fibre, sides=3, tail=False)
        if k in (0, 3):
            craft.bind(m, V(0, 0, -.075), Z, .016, 2, P.fibre, .006, sides=5)
            hung.fish(m, P.hung, V(0, 0, .015), (.43, 0, 0, .37)[k], 0., k//3)
        else:
            for x, y, l, a in ((0, 0, .39, 0.),) if k == 1 else ((-.085, 0, .36, .2), (.085, .02, .42, -.15)):
                hung.split(m, P.hung, V(x, y, .02), l, a)
    return f


def _meat(k):
    def f(m, P):
        import fittings as F
        g = np.random.default_rng(k+5)
        if k < 2:
            l = (.62, 1.0)[k]
            craft.rope(m, [V(0, 0, .04), V(0, 0, -.12)], .010, P.fibre, sides=3, tail=False)
            for s in range(4):                                  # the net drawn together over it
                craft.rope(m, [V(0, 0, -.09), spin(s*TAU/4)*.045*l/.62+Z*(-.10-l*.13)], .006, P.fibre, sides=3, tail=False)
            hung.joint(m, P.hung, V(0, 0, -.12), l*.86, k)
        else:
            for x in (-.11, .0, .11):
                F.strip(m, P, V(x, 0, .012), float(g.uniform(.34, .62)), float(g.uniform(-.2, .2)), g, .026)
    return f


def _herb(k):
    def f(m, P):
        w = (0, 3, 2, 1, 3)[k]
        hung.bunch(m, P.hung, V(0, 0, .012), .92 if k == 4 else .56, k, w, cards=3+(k == 4))
        if k == 4:
            hung.bunch(m, P.hung, V(.07, .03, -.02), .72, 1, 0), hung.bunch(m, P.hung, V(-.06, .05, .0), .66, 2, 1)
        craft.bind(m, V(0, 0, -.075*(1.6 if k == 4 else 1)), Z, .020+.012*(k == 4), 3, P.fibre, .006, sides=6)
    return f


def _rice(m, P):
    craft.rope(m, [(0, 0, .02), (0, 0, -.10)], .009, P.fibre, sides=4, tail=False)
    cover.bundle(m, [V(0, 0, -.06), V(0, 0, -.16), V(0, 0, -.48), V(0, 0, -.82)], [.03, .05, .10, .15], P.fibre, tie=9, sides=8, col=P.age(0)*1.05, rope=0, brush=(False, True), seed=3)
    craft.bind(m, V(0, 0, -.17), Z, .056, 4, P.fibre, .012)


def _face(k):
    def f(m, P):
        import lived as L
        m.add(L.mask(P, k, (.54, .60, .50, .62, .56, .52)[k]))
    return f


TAKEN = {**{f"HungFish{k}": _made(_fish(k)) for k in range(4)}, **{f"HungMeat{k}": _made(_meat(k)) for k in range(3)}, **{f"HungHerb{k}": _made(_herb(k)) for k in range(5)},
         "HungRice": _made(_rice), **{f"Face{k}": _made(_face(k)) for k in range(6)}}


def valve(m, P, at, out, up, r=.07, seed=0, tone=(1., .93, .84)):
    """One half of a scallop: cupped, ribbed, its lip scalloped and thin, the hinge at `at`, its belly along `out`, its fan along `up`. 108 triangles."""
    g = np.random.default_rng(seed)
    o, u = unit(out), np.asarray(up, float)
    u = unit(u-o*(u @ o))
    s = np.cross(u, o)
    A, c = np.linspace(-1.30, 1.30, 8 if r < .10 else 10), int(g.integers(5))          # its outline is round and comes back to the hinge: a fan with straight sides reads as folded paper
    k = g.uniform(.88, 1.12)
    def ring(q, d):
        return [np.asarray(at, float)+(u*math.cos(a)*1.02+s*math.sin(a)*k)*r*2*q*(.30+.72*math.cos(a)**.8)*(1+(.026*(-1)**i if q > .9 else 0))+o*r*(d*math.cos(a*.9)+(.040*(-1)**i if q > .5 else 0)) for i, a in enumerate(A)]
    G = np.array([ring(.04, .02), ring(.34, .52), ring(.70, .55), ring(1., .14)])          # full at the shoulder, flat toward the lip: three rings alone fold like paper
    st = P.skin
    UV = np.array([[((c+.5+a/1.30*.44*q)/5, st.v("shell", v)) for a in A] for q, v in ((.12, .05), (.45, .30), (.80, .60), (1., .86))])
    C = np.array([[np.asarray(tone)*w*g.uniform(.85, 1.08) for _ in A] for w in (.34, .66, .86, .70)])
    f = np.cross(G[1, 4]-G[1, 3], G[2, 3]-G[1, 3]) @ o > 0
    m.grid(st.mat, G, UV, C, True, flip=not f)
    m.grid(st.mat, G-o*r*.05, UV, C*V(.62, .60, .60), True, flip=bool(f))


def unit(v): return np.asarray(v, float)/(np.linalg.norm(v)+1e-9)


def cauldron(P, r=.20, seed=0):
    """A round pot black with soot, its lip chipped, hung by a bail: the bail's top at z = .40, the pot's foot at 0. 330 triangles."""
    m = Mesh()
    m.lathe(P.earth, (0, 0, 0), [(.01, 0), (r*.62, .018), (r*.95, .085), (r, .15), (r*.86, .215), (r*.78, .235), (r*.90, .255), (r*.86, .262), (r*.72, .235), (r*.70, .19)], n=14, col=(.17, .14, .13))
    q = [spin(a)*r*.76+Z*.20 for a in np.linspace(0, TAU, 14, endpoint=False)]
    m.poly(P.earth, q, [(p[0]*2, p[1]*2) for p in q], (.34, .20, .10))
    craft.rope(m, [V(r*.88*math.cos(a), 0, .235+.165*math.sin(a)) for a in np.linspace(0, math.pi, 9)], .009, P.metal, "strap" if "strap" in P.metal.rows else next(iter(P.metal.rows)), sides=5, tail=False)
    craft.rope(m, [V(.02, .03, .20), V(.10, .06, .34), V(.15, .08, .44)], .009, P.wood, "beam1", sides=5, tail=False)          # its ladle
    return m


def lock(m, P, p, u, o, w, k, tone, g):
    """One lock of weed, wet root or rotten reed that hangs against an edge: a strand card of sheets/moss.py, narrow where it holds and bent with what it hangs on. u: along the edge; o: outward. 8 triangles, seen from both sides."""
    c = int(g.integers(8)); x0, y0 = c % 4*.25+.006, 1-c//4*.5-.004
    u, o = unit(np.asarray(u, float)), unit(np.asarray(o, float))
    s, b = g.uniform(-.18, .18), g.uniform(.02, .10)
    R = [np.asarray(p, float)+u*(s*k*t)+o*(.006+b*k*t*(1-.6*t))-Z*k*t for t in (0., .38, 1.)]
    G = np.array([[q-u*w*f, q+u*w*f] for q, f in zip(R, (.42, .36, .05))])          # it ends in a point by its own shape: from afar the sheet's gaps fill, and a square card would show
    UV = np.array([[(x0+.005+.118*(1-f), y0-.482*t), (x0+.233-.118*(1-f), y0-.482*t)] for t, f in ((.46, .84), (.66, .72), (1., .12))])          # the loose half of the card, where one strand is seen from the next
    C = np.array([.55, 1., .85])[:, None, None]*np.asarray(tone, float)*np.ones((3, 2, 1))
    f = bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ o < 0)
    m.grid(P.roots, G, UV, C, True, flip=f)
    m.grid(P.roots, G-o*.003, UV, C*.6, True, flip=not f)


WEED = V(.50, .80, .26)


def moss_on(m, P, line, n=30, seed=0, long=(.10, .34), wide=(.16, .34), col=.95):
    """Weed and moss that hang along a wet edge: line is the edge, n the locks on it, in drifts."""
    g = np.random.default_rng(seed)
    L = np.asarray(line, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    t = np.concatenate([np.clip(c+g.normal(0, .35, max(1, n//6)), 0, s[-1]) for c in g.uniform(0, s[-1], 6)])
    for q in t:                                               # locks of a few strands each: a wide card seen near reads as a plank
        p = np.array([np.interp(q, s, L[:, k]) for k in range(3)])
        u = np.array([np.interp(min(q+.05, s[-1]), s, L[:, k])-np.interp(max(q-.05, 0), s, L[:, k]) for k in range(3)])
        u = unit(u+1e-6)
        o = np.cross(u, Z)
        for _ in range(2):
            e, w = p+u*g.normal(0, .06)+g.normal(0, .015, 3), g.uniform(*wide)*.28
            k = g.uniform(*long)
            lock(m, P, e-Z*k*.10, u, o if g.random() < .5 else -o, w*3.2, k*1.25, WEED*col*g.uniform(.55, 1.25), g)
    return m


def weed_post(m, P, at, r=.15, z=.22, seed=0, rope=None, n=11):
    """What a season in the water leaves on a pile: a skirt of weed from its tide line down, a second thinner one over it, and where it stands above a deck, a few turns of old rope. rope: the height of those."""
    g = np.random.default_rng(seed)
    x, y = at[:2]
    for k, (up, f) in enumerate(((0., 1.), (.16, .55))):
        for i in range(round(n*f)):
            a = TAU*(i+g.uniform(-.35, .35))/round(n*f)
            o, t, w = spin(a), spin(a+TAU/4), g.uniform(.05, .09)
            p = V(x, y, z+up+g.uniform(-.05, .06))+o*(r+.006)
            lock(m, P, p, t, o, w*3., g.uniform(.24, .62)*(1-.35*k), WEED*g.uniform(.45, 1.15), g)
    if rope is not None:
        craft.bind(m, V(x, y, rope), Z, r*.99, int(g.integers(5, 9)), P.fibre, .018, sides=9, col=.8)
    return m


def weed_piles(m, P, built, seed=0, deck=.6):
    """weed_post on every pile of a works.jetty (they are its solids of .28 by .28), and rope on those that stand over its deck."""
    for i, b in enumerate(built.boxes):
        if abs(b[3]-.28) < 1e-3 and abs(b[4]-.28) < 1e-3:
            top = b[2]+b[5]/2
            weed_post(m, P, b[:2], .152, .20, seed+i, top-.22 if top > deck+.3 else None)
    return m


CANE = .0565          # the middle of one pale cane in the reed row, for what is a single stem: a thing a finger thick laid anywhere in the row falls into the dark between two


def bank(m, P, at, r=.22, h=.20, seed=0, long=0., yaw=0.):
    """Mud heaped and trodden against the foot of a post, a rib or a wall: lumpy, its skirt running out into the ground, with reed ends and a clod or two in it. r: the radius of what stands in it; long: metres it runs along yaw. 190 triangles."""
    g, c = np.random.default_rng(seed+41), np.asarray(at, float)
    n, A = 18, np.linspace(0, TAU, 19)
    q = g.uniform(0, TAU, 4)
    lump = lambda a, k: 1+.20*math.sin(3*a+q[0])+.13*math.sin(5*a+q[1]+k)+.07*math.sin(9*a+q[2])
    d = spin(yaw)
    G, C = [], []
    for k, (w, z, t) in enumerate(((.55, 1., .80), (1.05, .94, 1.), (1.45, .62, .92), (2.0, .26, .84), (2.8, .03, .74), (3.5, -.16, .66))):
        row = []
        for a in A:
            o = spin(a)
            row.append(c+o*r*w*lump(a, k)+d*math.copysign(min(1, abs(o @ d)*3), o @ d)*long/2+Z*(h*z*(1+.22*math.sin(4*a+q[3]+k))))
        G.append(row), C.append([t*(.86+.18*math.sin(6*a+k*2+q[1])) for a in A])
    G = np.array(G)
    m.grid(P.mud or P.earth, G, G[..., :2]/1.5+np.array([G[..., 2]*.4, G[..., 2]*.3]).transpose(1, 2, 0), np.array(C)[..., None]*V(.82, .80, .76), True, flip=bool(np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0])[2] < 0))
    v = float(P.fibre.v("reed", CANE))
    for _ in range(round(9+long*6)):                          # reed trodden into it
        a = g.uniform(0, TAU)
        p = c+spin(a)*r*g.uniform(1.2, 2.6)+d*g.uniform(-.5, .5)*long+Z*h*g.uniform(.15, .6)
        e, w = unit(spin(a+g.uniform(-1.3, 1.3))+Z*g.uniform(-.2, .5))*g.uniform(.10, .30), spin(a+TAU/4)*.005
        for t in ([p-w, p+w, p+e], [p+e, p+w, p-w]):
            m.tris(P.fibre.mat, t, [(0, v), (.05, v), (.10, v+.0006)], V(.80, .66, .44)*g.uniform(.5, 1.1))
    return m


def grime(m, ground, high=.8, tone=(.42, .33, .24), mats=None):
    """Dirt drawn up from the ground over what a mesh has in it: darkest at the foot, in tongues, gone at `high` metres. ground(x, y): its height."""
    for k, rows in m.parts.items():
        if mats and k not in mats:
            continue
        for i, (p, uv, c, n) in enumerate(rows):
            z = p[..., 2]-np.vectorize(lambda x, y: float(ground(x, y)))(p[..., 0], p[..., 1])
            w = np.clip(1-z/(high*(1+.35*np.sin(p[..., 0]*9+p[..., 1]*7)+.2*np.sin(p[..., 0]*23-p[..., 1]*19))), 0, 1)**1.3*.86
            m.parts[k][i] = (p, uv, np.asarray(c)*(1-w[..., None]*(1-np.asarray(tone))), n)
    return m


def grass(m, P, surface, out, n, seed=0, long=(.22, .60), keep=None):
    """Tufts of marsh grass standing on turf, in drifts, older ones straw: surface(u, t), out(u, t) as in lite/cover.py. 48 triangles a tuft."""
    g = np.random.default_rng(seed)
    C = g.uniform(0, 1, (max(3, n//9), 2))
    for i in range(n):
        u, t = np.clip(C[int(g.integers(len(C)))]+g.normal(0, (.022, .12)), .005, .97)
        if keep is not None and not keep(u, t):
            continue
        p, o = np.asarray(surface(u, t), float), unit(np.asarray(out(u, t), float))
        h = g.uniform(*long)
        tone = V(.26, .33, .10)*g.uniform(.55, 1.25) if g.random() < .75 else V(.52, .44, .24)*g.uniform(.5, .95)
        up = unit(Z+o*.35+V(*g.normal(0, .15, 2), 0))
        for k in range(8):                                   # single blades that arch, seen from both sides
            a = g.uniform(0, TAU)
            d, w, l = spin(a), spin(a+TAU/4)*g.uniform(.006, .013), h*g.uniform(.55, 1.15)
            q = p+d*g.uniform(0, .05)
            e, f = q+up*l*.6+d*l*.16, q+up*l*.88+d*l*.46
            c = tone*g.uniform(.75, 1.3)
            b = P.fibre.v("reed", .5)
            for x in (w, -w):
                m.quad(P.fibre.mat, q-x, q+x, e+x*.8, e-x*.8, [(0, b), (.01, b), (.01, b), (0, b)], c*.8)
                m.tris(P.fibre.mat, [e-x*.8, e+x*.8, f], [(0, b), (.01, b), (.005, b)], c)
    return m

