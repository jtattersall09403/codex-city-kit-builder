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
                hung.split(m, P.hung, V(x, y, .02), l*.84, a, .38)
    return f


def _ham(m, P, at, l, seed):
    """A haunch smoked whole: its skin drawn into long creases from the knuckle, fat at one side, the cut end dark. 250 triangles."""
    g, at = np.random.default_rng(seed), np.asarray(at, float)
    q, A = g.uniform(0, TAU, 4), np.linspace(0, TAU, 10)
    prof = [(0, .05), (.07, .075), (.16, .10), (.30, .20), (.46, .31), (.62, .36), (.78, .33), (.90, .22), (.98, .09), (1., .01)]
    crease = lambda a, t: (1-t)**.6*(.10*abs(math.sin(4*a+q[0]+1.3*t))-.06)+.05*math.sin(9*a+q[1]+4*t)*(1-t)
    G = np.array([[at-Z*t*l+V(.10*l*math.sin(t*2.4), 0, 0)+V(math.cos(a), .74*math.sin(a), 0)*w*l*(1+crease(a, t)+.12*math.cos(a-q[2])*t) for a in A] for t, w in prof])
    G[:, -1] = G[:, 0]
    tone = (V(.50, .17, .085), V(.40, .12, .07), V(.56, .24, .11))[seed % 3]
    C = np.array([[tone*(.62+3.2*max(-.06, crease(a, t)))*(1.15-.5*abs(t-.5))+V(.16, .11, .06)*max(0, math.cos(a-q[3]))**4*(t > .3) for a in A] for t, _ in prof])
    v = lambda t: P.skin.v("hide", .1+.8*t)
    m.grid(P.skin.mat, G, np.array([[(.13*seed+a/TAU*.45, v(t)) for a in A] for t, _ in prof]), np.clip(C, .02, 1), True, flip=bool(np.cross(G[4, 1]-G[4, 0], G[5, 0]-G[4, 0]) @ (G[4, 0]-G[4, 4]) < 0))
    craft.bind(m, at-Z*.045*l, Z, .078*l, 2, P.fibre, .006, 6)


def _meat(k):
    def f(m, P):
        import fittings as F
        g = np.random.default_rng(k+5)
        if k == 0:                                           # no two of one shape: a great haunch and a small one behind it
            craft.rope(m, [V(0, 0, .04), V(0, 0, -.10)], .009, P.fibre, sides=3, tail=False)
            _ham(m, P, V(0, 0, -.08), .50, 1), _ham(m, P, V(.11, .07, -.03), .36, 2)
            craft.rope(m, [V(0, .01, .03), V(.11, .07, -.04)], .007, P.fibre, sides=3, tail=False)
        elif k < 2:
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
        w = (0, 3, 0, 1, 3)[k]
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


def valve(m, P, at, out, up, r=.07, seed=0, tone=(1., .93, .84), steps=None, back=True):
    """One half of a scallop: cupped, ribbed, its lip scalloped and thin, the hinge at `at`, its belly along `out`, its fan along `up`. 108 triangles."""
    g = np.random.default_rng(seed)
    o, u = unit(out), np.asarray(up, float)
    u = unit(u-o*(u @ o))
    s = np.cross(u, o)
    A, c = np.linspace(-1.30, 1.30, steps or (6 if r < .050 else 8 if r < .10 else 10)), int(g.integers(5))          # its outline is round and comes back to the hinge: a fan with straight sides reads as folded paper
    k = g.uniform(.88, 1.12)
    def ring(q, d):
        return [np.asarray(at, float)+(u*math.cos(a)*1.02+s*math.sin(a)*k)*r*2*q*(.30+.72*math.cos(a)**.8)*(1+(.026*(-1)**i if q > .9 else 0))+o*r*(d*math.cos(a*.9)+(.040*(-1)**i if q > .5 else 0)) for i, a in enumerate(A)]
    G = np.array([ring(.04, .02), ring(.34, .52), ring(.70, .55), ring(1., .14)])          # full at the shoulder, flat toward the lip: three rings alone fold like paper
    st = P.skin
    UV = np.array([[((c+.5+a/1.30*.44*q)/5, st.v("shell", v)) for a in A] for q, v in ((.12, .05), (.45, .30), (.80, .60), (1., .86))])
    C = np.array([[np.asarray(tone)*w*g.uniform(.85, 1.08) for _ in A] for w in (.34, .66, .86, .70)])
    f = np.cross(G[1, 3]-G[1, 2], G[2, 2]-G[1, 2]) @ o > 0
    m.grid(st.mat, G, UV, C, True, flip=not f)
    if back: m.grid(st.mat, G-o*r*.05, UV, C*V(.62, .60, .60), True, flip=bool(f))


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
    """One lock of weed, wet root or rotten reed that hangs against an edge: five or six strands from one hold, each on its own, tangled at the top and thin at the foot, small leaves on
    some. u: along the edge; o: outward; w: its breadth; k: its length. About 24 triangles. Strand by strand, because a cut-out card fills to a flat block in the distance."""
    u, o, p = unit(np.asarray(u, float)), unit(np.asarray(o, float)), np.asarray(p, float)
    v, tone = float(P.fibre.v("reed", CANE)), np.asarray(tone, float)
    n = unit(o+Z*.55)
    wet = tone[1] > 1.25*tone[0]                            # green weed is finer than straw, and there is more of it
    for _ in range(int(g.integers(6, 10)) if wet else int(g.integers(3, 6))):
        x, l = g.normal(0, .42), k*g.uniform(.45, 1.1)
        a = p+u*w*x+o*g.uniform(.004, .02)
        b = a-Z*l*g.uniform(.35, .55)+u*(w*.35*x+g.normal(0, .12)*l)+o*(.012+.07*l)
        c = a-Z*l+u*(w*.5*x+g.normal(0, .16)*l)+o*g.uniform(.0, .06)*l
        r, C = u*g.uniform(.0035, .0085)*(.62 if wet else 1)+Z*g.uniform(-.002, .002), tone*g.uniform(.55, 1.35)
        q = np.array([a-r, a+r, b+r, a-r, b+r, b-r, b-r, b+r, c])
        if np.cross(q[1]-q[0], q[2]-q[0]) @ o < 0: q = q[[1, 0, 2, 4, 3, 5, 7, 6, 8]]
        m.tris(P.fibre.mat, q, [(0, v), (0, v+.001), (.1, v+.001), (0, v), (.1, v+.001), (.1, v), (.1, v), (.1, v+.001), (.2, v)], np.array([C*.7, C*.7, C, C*.7, C, C, C, C, C*.8]), np.tile(n, (9, 1)))
        if g.random() < .35:                                # a leaf on it
            e, d = b+(c-b)*g.uniform(-.5, .5), unit(u*g.choice((-1, 1))-Z*g.uniform(.2, .9)+o*.3)
            s_ = unit(np.cross(o, d))*g.uniform(.007, .014)
            h = g.uniform(.022, .045)
            q = np.array([e, e+d*h*.5+s_, e+d*h, e, e+d*h, e+d*h*.5-s_])
            if np.cross(q[1]-q[0], q[2]-q[0]) @ o < 0: q = q[[0, 2, 1, 3, 5, 4]]
            m.tris(P.fibre.mat, q, [(0, v)]*6, C*V(1.15, 1.25, .9), np.tile(n, (6, 1)))
    return m


def barnacles(m, P, at, out, n=14, spread=.10, seed=0, r=(.008, .022)):
    """A crust of barnacles on what stands in the water: small cones broken off at the top, a dark mouth in each, packed close in their middle. 20 triangles each."""
    g, at, o = np.random.default_rng(seed), np.asarray(at, float), unit(np.asarray(out, float))
    x = unit(np.cross(Z, o)+1e-9); y = np.cross(o, x)
    v = P.skin.v("bone", .5)
    for _ in range(n):
        q, h = g.uniform(*r), g.normal(0, .5, 2)*spread
        c, k, t = at+x*h[0]+y*h[1]*1.5, q*g.uniform(.7, 1.3), V(.86, .83, .74)*g.uniform(.5, 1.1)
        A = np.linspace(0, TAU, 7)[:-1]+g.uniform(0, 1)
        lo, hi = ([c+(x*math.cos(a)+y*math.sin(a))*e+o*z for a in A] for e, z in ((q, -.004), (q*.48, k)))
        for i in range(6):
            l = (i+1) % 6
            s_ = .78 if i % 2 else 1.
            m.quad(P.skin.mat, lo[i], lo[l], hi[l], hi[i], [(0, v), (.02, v), (.02, v), (0, v)], t*s_)
        m.poly(P.skin.mat, hi, [(0, v)]*6, .12)
    return m


WEED = V(.21, .42, .11)          # over a sheet of gold reed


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


def rod(m, P, line, r=.014, col=1., v=None, sides=4, new=False):
    """One withy along a line, round and lit from above: 2 triangles a side and step. For what is woven of them and seen near."""
    L = np.asarray(line, float)
    T = np.gradient(L, axis=0)
    T = T/np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    X = np.array([unit(np.cross(t, Z) if abs(t[2]) < .9 else np.cross(t, V(1, 0, 0))) for t in T])
    Y = np.cross(X, T)
    A = np.linspace(0, TAU, sides+1)+TAU/8
    G = L[:, None]+(X[:, None]*np.cos(A)[None, :, None]+Y[:, None]*np.sin(A)[None, :, None])*r
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    v_ = float(P.fibre.v("bark", .5 if v is None else v)) if not new else float(P.fibre.v("reed", CANE))-.002          # new: this year's cane, still gold
    C = np.broadcast_to(np.asarray(col, float), 3)*(.72+.28*np.sin(A))[None, :, None]*np.ones((len(L), 1, 1))
    m.grid(P.fibre.mat, G, np.array([[(e/2, v_+(.004 if not new else .001)*j) for j in range(sides+1)] for e in s]), C, True, flip=bool(np.cross(G[0, 1]-G[0, 0], G[1, 0]-G[0, 0]) @ (G[0, 0]-L[0]) < 0))
    return m


def tides(m, P, z=0., seed=0, near=None, rich=1., up=.34, zw=0.):
    """What the water leaves (lite/tideline.py) on every pile that a mesh has standing in it: the piles are found where its wood is cut by a level .6 under the water. near(x, y): False for one
    nobody comes close to, which gets its film alone. About 700 triangles a pile."""
    from lite import tideline
    if not P.tide: return m
    C = []
    for k, rows in list(m.parts.items()):
        if k != P.wood.mat: continue
        for p, *_ in rows:
            T = np.asarray(p, float).reshape(-1, 3, 3)
            T = T[(T[..., 2].min(1) < zw-.6) & (T[..., 2].max(1) > zw-.5)]
            C += list(T[..., :2].mean(1))
    done = []
    for c in C:
        if all(math.hypot(*(c-q)) > .45 for q in done): done.append(c)
    mids = [np.mean([c for c in C if math.hypot(*(c-q)) < .45], 0) for q in done]
    for i, c in enumerate(mids):
        k = rich if near is None or near(*c) else .12
        r = max(.05, float(np.percentile([math.hypot(*(q-c)) for q in C if math.hypot(*(q-c)) < .40], 80)))+.012
        tideline.pile(m, (*c, zw), r, up, crust=P.tide, leaf=P.fibre, seed=seed+i, shells=k, moss=.7*k, weed=.8*k, drift=.5*k)
    return m


def hug(m, P, at, axis, poles, r=.012, turns=3, slack=1., seed=0, col=1.):
    """Turns of rope drawn tight round poles that lie side by side. at: a point; axis: the way they run; poles: [(across, up, radius)] of each, from `at`. 60 triangles a turn."""
    from shapely import Point, union_all
    g, x = np.random.default_rng(seed), unit(axis)
    y = unit(np.cross(Z, x))
    ring = union_all([Point(a, b).buffer(q+r*.8) for a, b, q in poles]).convex_hull.exterior
    n = 14
    for k in range(turns):
        d = (k-(turns-1)/2)*r*2.05
        L = [ring.interpolate(t, normalized=True) for t in np.linspace(0, 1, n+1)]
        craft.rope(m, [np.asarray(at, float)+x*(d+r*1.1*i/n)+y*p.x*slack+Z*p.y*slack for i, p in enumerate(L)], r*g.uniform(.94, 1.06), P.fibre, sides=5, col=col*g.uniform(.85, 1.1), tail=False)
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
    lump = lambda a, k: 1+(.16*math.sin(3*a+q[0])+.11*math.sin(5*a+q[1]+k))*min(1, .4+.2*k)
    d = spin(yaw)
    G, C = [], []
    for k, (w, z, t) in enumerate(((.55, 1., .80), (1.05, .94, 1.), (1.45, .62, .92), (2.0, .26, .84), (2.8, .03, .74), (3.5, -.16, .66))):
        row = []
        for a in A:
            o = spin(a)
            row.append(c+o*r*w*lump(a, k)+d*math.copysign(min(1, abs(o @ d)*3), o @ d)*long/2+Z*(h*.62*z*(1+.14*math.sin(3*a+q[3]+k*.6))))
        G.append(row), C.append([t*(.86+.18*math.sin(6*a+k*2+q[1])) for a in A])
    G = np.array(G)
    m.grid(P.mud or P.earth, G, G[..., :2]/1.5+np.array([G[..., 2]*.4, G[..., 2]*.3]).transpose(1, 2, 0), np.array(C)[..., None]*V(.58, .55, .51), True, flip=bool(np.cross(G[2, 1]-G[2, 0], G[3, 0]-G[2, 0])[2] < 0))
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

