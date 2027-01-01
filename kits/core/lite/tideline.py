"""What the water leaves where it comes and goes: a dark wet skin of moss that thins upward in tongues, shells crusted in clusters, weed that hangs and floats, the scum and leaves round the foot.

    on = tideline.girth([(pier, (0, 0, 0))], (x, y))                                # how thick the pile really is, read off its own model
    tideline.pile(m, (0, 0, 0), on, .45, skin=STONE, leaf=REED, seed=3)              # or a radius in metres in place of `on`
    tideline.wall(m, (0, 0, 0), (1, 0), (0, -1), 4., .30, skin=STONE, leaf=REED)     # along a wall, a hull or a wattle; out is the way it looks

    skin   a sheet of anything rough with no edge in it (field stone, mud, bark): the moss and the scum are its relief under a green tint
    leaf   a sheet drawn from both its sides (reed, bark, leaf): the locks of moss, the weed, the leaves. leaf_row: which row
    shell  the same as `skin` unless given

z = 0 of `at` or `foot` is the water as it stands. A skin lies on the wood, 1 to 3 cm thick: growth made as a cone about a pile stands off it, and every pile is thicker at its foot than the plan
says. Shells read from ten paces only in clusters, pale against the wet dark; spread evenly they are a few white dots. Give the near piles all of it and the far ones shells=.3. Metres."""
import math

import numpy as np

from . import craft

unit = craft.unit
UP = np.array([0, 0, 1.])
MOSS = ((.34, .46, .13), (.24, .36, .10), (.46, .50, .18))
DEAD = ((.52, .46, .18), (.40, .28, .14), (.34, .46, .15), (.62, .50, .20), (.28, .40, .12))


def girth(meshes, c, reach=.34):
    """How thick what stands at c (x, y) is, as it was built: a function of the way round and the height that gives its radius, read off the models themselves. meshes: (Mesh, (x, y, z) it stands at)."""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    T = []
    for m, at in meshes:
        for L in m.parts.values():
            T += [np.asarray(P, float).reshape(-1, 3, 3)+np.asarray(at, float)-np.array([*c, 0.]) for P, *_ in L if len(P)]
    T = np.concatenate(T)
    T = T[(np.abs(T[..., :2]).min(1).max(1) < 1.) & (T[..., 2].min(1) < 2.)]
    sc = EmbreeScene()
    TriangleMesh(sc, T.astype("f4"))

    def read(a, z):
        """From outside inward past what is thinner than a pile (a rope, a rail's end): of the faces met from the axis out, the farthest that still joins on to the last."""
        d, o, r = np.array([[math.cos(a), math.sin(a), 0]], "f4"), np.array([[0, 0, z]], "f4"), 0.
        for _ in range(8):
            h = sc.run(o+d*(r+1e-4), d, query="INTERSECT", output=1)
            if h["primID"][0] < 0 or r+h["tfar"][0] > reach:
                break
            if r > .09 and h["tfar"][0] > .10:
                break
            r += float(h["tfar"][0])+1e-4
        return r if r > .05 else .12
    return read


def _leaf(m, g, p, l, leaf, row, col):
    """A leaf flat on the water."""
    a = g.uniform(0, 6.3)
    e, o = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
    v = float(leaf.v(row, g.uniform(.2, .8)))
    m.quad(leaf.mat, p-e*l, p-o*l*.42, p+e*l+UP*g.uniform(0, .010), p+o*l*.42, [(0, v), (.02, v-.008), (.04, v), (.02, v+.008)], col, np.array([UP]*4))


def _shell(m, g, p, e, s, stock, row, col):
    """One barnacle: five plates that lean to a dark mouth. 13 triangles."""
    e = unit(e)
    x = unit(np.cross(e, UP if abs(e[2]) < .9 else [1., 0, 0]))
    y = np.cross(e, x)
    A = np.arange(6)*math.tau/5+g.uniform(0, 6)
    k = np.r_[g.uniform(.82, 1.2, 5), 0]
    k[5] = k[0]
    d = x*np.cos(A)[:, None]+y*np.sin(A)[:, None]
    lo, hi = p+d*(s*1.1*k)[:, None]-e*s*.25, p+d*(s*.52*k)[:, None]+e*(s*g.uniform(.75, 1.1))
    u, v = g.random(), float(stock.v(row, g.uniform(.1, .9)))
    for i in range(5):
        n0, n1 = unit(d[i]+e*.5), unit(d[i+1]+e*.5)
        c = col*g.uniform(.86, 1.1)
        m.quad(stock.mat, lo[i], lo[i+1], hi[i+1], hi[i], [(u, v), (u+.01, v), (u+.01, v+.005), (u, v+.005)], np.array([c*.55, c*.55, c*1.1, c*1.1]), np.array([n0, n1, n1, n0]))
    q = hi[:5]-e*s*.12
    m.tris(stock.mat, [q[0], q[1], q[2], q[0], q[2], q[3], q[0], q[3], q[4]], [(u, v)]*9, col*.10, [e]*9)


def _grow(m, on, out, L, up, closed, skin, skin_row, leaf, leaf_row, shell, shell_row, g, shells, moss, weed, drift, tint):
    """on(s, z): the point of the face a share s along it at height z; out(s): the way it looks there. L: how long it is."""
    k = max(20 if closed else 6, round(L/.11))
    S = np.linspace(0, 1, k+1)
    q_ = g.uniform(0, 6.3, 6)
    w = max(1, round(L/.9))
    wave = lambda s, n, j: np.sin(math.tau*n*s+q_[j])
    top = up*np.clip(.60+.20*wave(S, 2*w, 0)+.16*wave(S, 5*w, 1)+g.uniform(-.18, .26, k+1), .18, 1.3)
    wide = .045+.018*wave(S, 2*w, 2)+.012*wave(S, 5*w, 3)+g.uniform(-.006, .006, k+1)
    Zs = [(-.35, 0, .020), (-.03, 0, .024), (.03, 0, .026), (0, .35, .018), (0, .70, .010), (0, 1., -.006)]
    lump = g.uniform(-.007, .008, (6, k+1))
    dim = g.uniform(.7, 1.25, (6, k+1, 1))
    if closed:
        top[-1], wide[-1], lump[:, -1], dim[:, -1] = top[0], wide[0], lump[:, 0], dim[:, 0]
    lump[-1] = 0
    fade = np.ones(k+1)
    if not closed:
        fade[[0, -1]] = 0
    at = lambda s, z, e: np.asarray(on(s, z), float)+np.asarray(out(s), float)*e
    face = skin.metres
    G = np.array([[at(s, z0+f*top[j], (e+lump[i, j])*fade[j]-.006*(1-fade[j])) for j, s in enumerate(S)] for i, (z0, f, e) in enumerate(Zs)])
    for i, (z0, f, _) in enumerate(Zs):
        G[i, :, 2] += 0
    tint = np.asarray(tint, float)
    c = np.array([[.05, .07, .035], [.07, .10, .04], [.15, .20, .07], [.24, .31, .10], [.33, .38, .14], [.36, .35, .20]])[:, None]*dim*tint
    v = np.asarray(skin.v(skin_row, np.array([.10, .26, .34, .50, .70, .86])), float)
    m.grid(skin.mat, G, np.stack([np.broadcast_to(S*L/face+g.random(), G.shape[:2]), np.broadcast_to(v[:, None], G.shape[:2])], -1), c, True)
    va, vb = float(leaf.v(leaf_row, .1)), float(leaf.v(leaf_row, .9))
    side = lambda s: unit(np.cross(UP, out(s)))
    for i in range(round(150*L*moss)):          # moss: short locks that lie down the wood, more and more apart above
        s = g.random()
        h = float(np.interp(s, S, top))
        z = h*min(1.25, g.random()**.8*1.18)
        l, r = g.uniform(.022, .060)*(1.5-.6*z/up), g.uniform(.004, .009)
        o, e = side(s), np.asarray(out(s), float)
        b, t = at(s, z, .006), at(s, max(.004, z-l), g.uniform(.012, .032))+o*g.normal(0, .010)
        col = np.array(MOSS[g.integers(3)])*tint*g.uniform(.5, 1.2)*(.75+.45*min(1, z/up))
        u = g.random()
        n = [unit(e+UP*.4)]*3
        m.tris(leaf.mat, [b-o*r, t, b+o*r], [(u, va), (u+.01, (va+vb)/2), (u, vb)], col, n)
        if i % 2:
            b2 = b+o*r*1.6
            m.tris(leaf.mat, [b2-o*r, t+o*.012-UP*.006, b2+o*r], [(u, va), (u+.01, (va+vb)/2), (u, vb)], col*.8, n)
    n_ = max(3, round(9*L))
    groups = [((i+g.uniform(.1, .9))/n_, up*g.uniform(.04, .62), g.uniform(.035, .080)) for i in range(n_)]          # shells sit in clusters, big ones in the middle of each
    for i in range(round(190*L*shells)):
        s0, z0, wd = groups[int(g.integers(len(groups)))]
        a, b = g.normal(0, wd, 2)
        s, z = s0+a/L, z0+b*1.25
        if not closed and not 0 < s < 1 or z < -.03 or z > up*1.05:
            continue
        s = s % 1
        big = g.uniform(.009, .023)*math.exp(-(math.hypot(a, b)/(2.2*wd))**2)+.002
        _shell(m, g, at(s, z, float(np.interp(z, [.03, max(.06, np.interp(s, S, top)*.7), up*1.1], [.026, .012, .002]))), np.asarray(out(s), float)+np.array([*g.normal(0, .18, 2), g.uniform(-.2, .45)]), big, shell, shell_row, np.array([1., .97, .86])*g.uniform(.75, 1.25))
    for i in range(round(11*L*weed)):          # weed: it hangs down the face and lies out on the water
        s, z, o = g.random(), up*g.uniform(.2, .7), None
        o, e = side(s), np.asarray(out(s), float)
        far, turn = g.uniform(.06, .22), g.normal(0, .10)
        P = [at(s, z, .014), at(s, z*.5, .030), at(s, .008, .034), at(s, .006, .034+far*.5)+o*turn*.4, at(s, .005, .034+far)+o*turn]
        craft.rope(m, P, g.uniform(.0035, .0065), leaf, leaf_row, sides=3, tail=False, col=np.array([.22, .33, .10])*tint*g.uniform(.6, 1.4))
    G = np.array([[at(s, 0, (e+f_*wide[j])*max(fade[j], .05))+UP*h for j, s in enumerate(S)] for e, f_, h in ((.018, 0, .012), (.024, .45, .007), (.026, 1., .002))])          # the scum still water holds against it
    v = np.asarray(skin.v(skin_row, np.array([.2, .34, .44])), float)
    m.grid(skin.mat, G, np.stack([np.broadcast_to(S*L/face, G.shape[:2]), np.broadcast_to(v[:, None], G.shape[:2])], -1), np.array([[.14, .17, .07], [.27, .30, .14], [.11, .13, .08]])[:, None]*dim[:3]*tint, True, flip=True)
    rafts = [(g.random(), g.uniform(.05, .20)) for _ in range(max(1, round(1.6*L)))]          # leaves and bits, gathered more on some sides than on others
    for i in range(round(62*L*drift)):
        s0, q0 = rafts[int(g.integers(len(rafts)))]
        s = s0+g.normal(0, .10)/L
        s = s % 1 if closed else min(max(s, .01), .99)
        _leaf(m, g, at(s, 0, .03+abs(g.normal(q0, .09)))+UP*.010, g.uniform(.010, .034), leaf, leaf_row, np.array(DEAD[g.integers(5)])*g.uniform(.6, 1.25))


def pile(m, at, r, up=.40, skin=None, leaf=None, shell=None, seed=0, shells=1., moss=1., weed=1., drift=1., tint=1., skin_row=None, leaf_row=None, shell_row=None):
    """Round a pile, a post or a stone that stands in the water at `at`. r: its radius, or a function (way round, height) as `girth` gives it. up: how high the water comes. shells, moss, weed, drift:
    how much of each, 0 for none. About 2,400 triangles for a pile a hand and a half through; 500 with shells=.1 and moss=.4."""
    at = np.asarray(at, float)
    on = r if callable(r) else (lambda a, z: r)
    A = np.linspace(0, math.tau, 21)
    Zs = (.04, up*.5, up)
    R = np.array([[on(a, z) for a in A[:-1]] for z in Zs])
    R = np.concatenate([R, R[:, :1]], 1)
    way = lambda s: np.array([math.cos(math.tau*s), math.sin(math.tau*s), 0.])
    face = lambda s, z: at+way(s)*float(np.interp(z, Zs, [np.interp(math.tau*(s % 1), A, q) for q in R]))+UP*z
    _rest(m, face, way, math.tau*float(R[0].mean()), up, True, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row)


def wall(m, foot, along, out, long, up=.30, skin=None, leaf=None, shell=None, seed=0, shells=.5, moss=1., weed=1., drift=1., tint=1., skin_row=None, leaf_row=None, shell_row=None):
    """Along the foot of a wall, `long` from `foot` the way of `along`; `out` is the way it looks. About 1,500 triangles a metre as it stands; shells and moss are what costs."""
    u, o, p = unit(np.r_[np.asarray(along, float)[:2], 0]), unit(np.r_[np.asarray(out, float)[:2], 0]), np.asarray(foot, float)
    if np.cross(u, UP) @ o < 0:
        p, u = p+u*long, -u
    _rest(m, lambda s, z: p+u*long*s+UP*z, lambda s: o, long, up, False, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row)


def _rest(m, on, out, L, up, closed, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row):
    first = lambda s, *names: next((n for n in names if n in s.rows), next(iter(s.rows)))
    shell = shell or skin
    _grow(m, on, out, L, up, closed, skin, skin_row or first(skin, "all"), leaf, leaf_row or first(leaf, "bark"), shell, shell_row or first(shell, "all"), np.random.default_rng([9, abs(int(seed))]), shells, moss, weed, drift, np.ones(3)*tint)
