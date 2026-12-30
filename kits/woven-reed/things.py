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
    """One half of a scallop: cupped, ribbed, its lip scalloped and thin, the hinge at `at`, its belly along `out`, its fan along `up`. 72 triangles."""
    g = np.random.default_rng(seed)
    o, u = unit(out), np.asarray(up, float)
    u = unit(u-o*(u @ o))
    s = np.cross(u, o)
    A, c = np.linspace(-1.12, 1.12, 10), int(g.integers(5))
    k = g.uniform(.88, 1.12)
    def ring(q, d):
        return [np.asarray(at, float)+(u*math.cos(a)*1.02+s*math.sin(a)*k)*r*2*q*(1+(.045*(-1)**i if q > .9 else 0))+o*r*(d*math.cos(a*.9)+(.05*(-1)**i if q > .5 else 0)) for i, a in enumerate(A)]
    G = np.array([ring(.04, .02), ring(.52, .60), ring(1., .16)])
    st = P.skin
    UV = np.array([[((c+.5+a/1.12*.44*q)/5, st.v("shell", v)) for a in A] for q, v in ((.12, .05), (.6, .45), (1., .84))])
    C = np.array([[np.asarray(tone)*w*g.uniform(.85, 1.08) for _ in A] for w in (.55, .95, .85)])
    f = np.cross(G[1, 5]-G[1, 4], G[2, 4]-G[1, 4]) @ o > 0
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
            for n in (o, -o):                               # it begins at the lip, and is seen from the water and from the boards
                cover.fringe(m, e-u*w-Z*k*.32, e+u*w-Z*k*.32, -Z, k, n, P.fibre, V(.46, .54, .26)*col*g.uniform(.6, 1.4), g, lift=.004)
    return m
