"""What the water leaves where it comes and goes: a dark wet skin of moss that thins upward in tongues, shells crusted in clusters, weed that hangs and floats, the scum and leaves round the foot.

    T = tide.stock('CbTide')                                                         # its sheet: sheets/tide.py, cut out
    on = tideline.girth([(pier, (0, 0, 0))], (x, y))                                # how thick the pile really is, read off its own model
    tideline.pile(m, (0, 0, 0), on, .45, crust=T, leaf=REED, seed=3)              # or a radius in metres in place of `on`
    tideline.wall(m, (0, 0, 0), (1, 0), (0, -1), 4., .30, crust=T, leaf=REED)     # along a wall, a hull or a wattle; out is the way it looks

    crust  the painted growth, which goes to nothing up the wood: it lies on it as a film, and only shells, weed and a few locks of moss stand out. Without it, `skin` is laid on as a relief,
           which has an edge: for a wall of stone far off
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


def _paint(m, on, out, L, up, closed, crust, leaf, leaf_row, g, shells, moss, weed, drift, tint):
    """The film of growth and what floats at its foot, from sheets/tide.py, with the few things that stand out of it. About 1,000 triangles for a pile a hand and a half through."""
    k = max(24 if closed else 3, round(L/(.05 if closed else .2)))
    S = np.linspace(0, 1, k+1)
    R, u0, way = crust.rows, g.random(), g.choice((-1, 1))
    turns = max(1, round(L/crust.metres*4))/4 if closed else L/crust.metres
    a, b = R["band%d" % g.integers(3)]
    U = u0+way*S*(turns if not closed else L/crust.metres)
    at = lambda s, z, e: np.asarray(on(s, z), float)+np.asarray(out(s), float)*e
    lump = g.uniform(0, .005, (5, k+1))
    if closed:
        lump[:, -1] = lump[:, 0]
    Zs = ((-.04, .008, 0.), (.0, .008, 0.), (.22, .007, .22), (.55, .006, .55), (1.10, .004, 1.))
    P = np.array([[at(s, z*up, e+lump[i, j]*(1-z)) for j, s in enumerate(S)] for i, (z, e, _) in enumerate(Zs)])
    V = np.array([a+(b-a)*f for *_, f in Zs])
    C = np.ones((5, k+1, 3))*tint*np.array([.85, .95, 1.18, 1.22, 1.2])[:, None, None]
    if moss > 0:
        N = np.array([out(s) for s in S], float)
        _face(m, crust.mat, P, np.stack([np.broadcast_to(U, P.shape[:2]), np.broadcast_to(V[:, None], P.shape[:2])], -1), C, N)
    if drift > 0:          # it lies on the water
        a, b = R["float"]
        w = np.array([.36+.06*math.sin(math.tau*round(u0*3+1)*s+u0*9) for s in S])          # wider than what is painted, so that no edge cuts it
        Q = np.array([[at(s, 0, .004+f*w[j])+UP*(.006-.003*f) for j, s in enumerate(S)] for f in (0, .45, 1.)])
        v = np.array([b-(b-a)*f*w/.5 for f in (0, .45, 1.)])
        _face(m, crust.mat, Q, np.stack([np.broadcast_to(u0*3+S*L/crust.metres, Q.shape[:2]), v], -1), np.ones((3, k+1, 3))*tint, np.broadcast_to(UP, (k+1, 3)))
    side = lambda s: unit(np.cross(UP, out(s)))
    vm = float(leaf.v(leaf_row, .5))
    for i in range(round(34*L*moss)):          # locks of moss that stand off it, so that its outline is soft
        s, z, e = g.random(), up*g.uniform(.03, .52), np.asarray(out(g.random()), float)
        e, o = np.asarray(out(s), float), side(s)
        l, r_, u = g.uniform(.018, .045), g.uniform(.003, .006), g.random()
        h, t = at(s, z, .005), at(s, max(.004, z-l), g.uniform(.012, .026))+o*g.normal(0, .010)
        m.tris(leaf.mat, [h-o*r_, t, h+o*r_], [(u, vm-.01), (u+.01, vm), (u, vm+.01)], np.array(MOSS[g.integers(3)])*tint*g.uniform(.45, 1.0), [unit(e+UP*.4)]*3)
    beds = [(g.random(), up*g.uniform(.05, .42), g.uniform(.025, .060)) for _ in range(max(2, round(5*L)))]
    for i in range(round(18*L*shells)):          # the biggest shells, in clusters
        s0, z0, wd = beds[int(g.integers(len(beds)))]
        p, q = g.normal(0, wd, 2)
        s, z = s0+p/L, z0+q
        if not closed and not 0 < s < 1 or not -.02 < z < up*.8:
            continue
        s = s % 1
        big = g.uniform(.006, .013)*math.exp(-(math.hypot(p, q)/(2.*wd))**2)+.003
        _shell(m, g, at(s, z, .006), np.asarray(out(s), float)+np.array([*g.normal(0, .18, 2), g.uniform(-.2, .45)]), big, leaf, leaf_row, np.array([1.5, 1.46, 1.34])*g.uniform(.6, 1.1))
    _weed(m, g, at, out, side, L, up*.7, closed, leaf, leaf_row, weed*.6, tint*1.7)


def _face(m, mat, P, uv, C, N):
    """A grid turned the way of N (one for each of its columns)."""
    d = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0]) @ N[0]
    if d < 0:
        P, uv, C, N = P[:, ::-1], uv[:, ::-1], C[:, ::-1], N[::-1]
    m.grid(mat, P, uv, C, True)


def _weed(m, g, at, out, side, L, up, closed, leaf, leaf_row, weed, tint):
    """Long weed: it hangs down the face and lies out on the water."""
    beds = [(g.random(), g.normal(0, 1)) for _ in range(max(1, round(2.2*L)))]          # in a few heads, each strand down the face and then out limp on the water, all drawn the same way
    for i in range(round(13*L*weed)):
        s0, pull = beds[i % len(beds)]
        s, z = s0+g.normal(0, .05)/L, up*g.uniform(.12, .55)
        s = s % 1 if closed else min(max(s, .01), .99)
        o, e = side(s), np.asarray(out(s), float)
        far, bend, p = g.uniform(.03, .14), pull*g.uniform(.5, 1.3), g.uniform(0, 6)
        P = [at(s, z, .008), at(s, z*.55, .018)+o*.004*math.sin(p), at(s, .012, .018)]
        for q in (.25, .5, .75, 1.):
            P.append(at(s, .006-.003*q, .022+far*q*(1-.35*q))+o*far*(bend*q*q+.16*math.sin(5*q+p)))
        craft.rope(m, P, g.uniform(.002, .0042), leaf, leaf_row, sides=3, tail=False, col=np.array([.24, .30, .11])*tint*g.uniform(.6, 1.4))


def _grow(m, on, out, L, up, closed, skin, skin_row, leaf, leaf_row, shell, shell_row, g, shells, moss, weed, drift, tint):
    """on(s, z): the point of the face a share s along it at height z; out(s): the way it looks there. L: how long it is."""
    k = max(28 if closed else 6, round(L/.06))
    S = np.linspace(0, 1, k+1)
    q_ = g.uniform(0, 6.3, 6)
    w = max(1, round(L/.9))
    wave = lambda s, n, j: np.sin(math.tau*n*s+q_[j])
    top = up*np.clip(.55+.20*wave(S, 2*w, 0)+.15*wave(S, 5*w, 1)+g.uniform(-.24, .34, k+1), .14, 1.3)
    wide = .026+.014*wave(S, 2*w, 2)+.009*wave(S, 5*w, 3)+g.uniform(-.005, .005, k+1)
    Zs = [(-.35, 0, .015), (-.03, 0, .018), (.03, 0, .018), (0, .35, .010), (0, .70, .006), (0, 1., -.003)]
    lump = g.uniform(-.005, .007, (6, k+1))*np.array([1, 1, 1, .9, .6, 0])[:, None]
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
    c = np.array([[.05, .07, .035], [.07, .10, .04], [.15, .20, .07], [.21, .26, .10], [.27, .29, .14], [.34, .31, .22]])[:, None]*dim*tint
    v = np.asarray(skin.v(skin_row, np.array([.10, .26, .34, .50, .70, .86])), float)
    m.grid(skin.mat, G, np.stack([np.broadcast_to(S*L/face+g.random(), G.shape[:2]), np.broadcast_to(v[:, None], G.shape[:2])], -1), c, True)
    va, vb = float(leaf.v(leaf_row, .1)), float(leaf.v(leaf_row, .9))
    side = lambda s: unit(np.cross(UP, out(s)))
    for i in range(round(210*L*moss)):          # moss: short locks that lie down the wood, more and more apart above
        s = g.random()
        h = float(np.interp(s, S, top))
        z = h*(g.uniform(0, 1.0) if i % 3 else g.uniform(.85, 1.45))          # every third one about the edge and over it, so that it ends in tufts
        l, r = g.uniform(.016, .044)*(1.5-.7*min(1, z/up)), g.uniform(.0035, .008)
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
    for i in range(round(230*L*shells)):
        s0, z0, wd = groups[int(g.integers(len(groups)))]
        a, b = g.normal(0, wd, 2)
        s, z = s0+a/L, z0+b*1.25
        if not closed and not 0 < s < 1 or z < -.03 or z > up*1.05:
            continue
        s = s % 1
        big = g.uniform(.006, .017)*math.exp(-(math.hypot(a, b)/(2.2*wd))**2)+.002
        _shell(m, g, at(s, z, float(np.interp(z, [.03, max(.06, np.interp(s, S, top)*.7), up*1.1], [.013, .007, .001]))), np.asarray(out(s), float)+np.array([*g.normal(0, .18, 2), g.uniform(-.2, .45)]), big, shell, shell_row, np.array([1., .97, .86])*g.uniform(.75, 1.25))
    _weed(m, g, at, out, side, L, up, closed, leaf, leaf_row, weed, tint)
    G = np.array([[at(s, 0, (e+f_*wide[j])*max(fade[j], .05))+UP*h for j, s in enumerate(S)] for e, f_, h in ((.010, 0, .010), (.016, .45, .006), (.018, 1., .0015))])          # the scum still water holds against it
    v = np.asarray(skin.v(skin_row, np.array([.2, .34, .44])), float)
    m.grid(skin.mat, G, np.stack([np.broadcast_to(S*L/face, G.shape[:2]), np.broadcast_to(v[:, None], G.shape[:2])], -1), np.array([[.14, .17, .07], [.27, .30, .14], [.11, .13, .08]])[:, None]*dim[:3]*tint, True, flip=True)
    rafts = [(g.random(), g.uniform(.05, .20)) for _ in range(max(1, round(1.6*L)))]          # leaves and bits, gathered more on some sides than on others
    for i in range(round(62*L*drift)):
        s0, q0 = rafts[int(g.integers(len(rafts)))]
        s = s0+g.normal(0, .10)/L
        s = s % 1 if closed else min(max(s, .01), .99)
        _leaf(m, g, at(s, 0, .03+abs(g.normal(q0, .09)))+UP*.010, g.uniform(.010, .034), leaf, leaf_row, np.array(DEAD[g.integers(5)])*g.uniform(.6, 1.25))


def pile(m, at, r, up=.40, skin=None, leaf=None, shell=None, seed=0, shells=1., moss=1., weed=1., drift=1., tint=1., skin_row=None, leaf_row=None, shell_row=None, crust=None):
    """Round a pile, a post or a stone that stands in the water at `at`. r: its radius, or a function (way round, height) as `girth` gives it. up: how high the water comes. shells, moss, weed, drift:
    how much of each, 0 for none. About 2,400 triangles for a pile a hand and a half through; 500 with shells=.1 and moss=.4."""
    at = np.asarray(at, float)
    on = r if callable(r) else (lambda a, z: r)
    n = 48 if crust is not None else 20
    A = np.linspace(0, math.tau, n+1)
    Zs = (.02, up*.22, up*.38, up*.55, up*.8, up*1.1) if crust is not None else (.04, up*.5, up)
    R = np.array([[on(a, z) for a in A[:-1]] for z in Zs])
    if crust is not None:          # a film as thin as this goes over the pile's corners, not through them
        R = np.maximum(R, np.maximum(np.roll(R, 1, 1), np.roll(R, -1, 1)))
        R[1:-1] = np.maximum(R[1:-1], (R[:-2]+R[2:])/2)
    R = np.concatenate([R, R[:, :1]], 1)
    way = lambda s: np.array([math.cos(math.tau*s), math.sin(math.tau*s), 0.])
    face = lambda s, z: at+way(s)*float(np.interp(z, Zs, [np.interp(math.tau*(s % 1), A, q) for q in R]))+UP*z
    _rest(m, face, way, math.tau*float(R[0].mean()), up, True, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row, crust)


def wall(m, foot, along, out, long, up=.30, skin=None, leaf=None, shell=None, seed=0, shells=.5, moss=1., weed=1., drift=1., tint=1., skin_row=None, leaf_row=None, shell_row=None, crust=None):
    """Along the foot of a wall, `long` from `foot` the way of `along`; `out` is the way it looks. About 1,500 triangles a metre as it stands; shells and moss are what costs."""
    u, o, p = unit(np.r_[np.asarray(along, float)[:2], 0]), unit(np.r_[np.asarray(out, float)[:2], 0]), np.asarray(foot, float)
    if np.cross(u, UP) @ o < 0:
        p, u = p+u*long, -u
    _rest(m, lambda s, z: p+u*long*s+UP*z, lambda s: o, long, up, False, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row, crust)


def _rest(m, on, out, L, up, closed, skin, leaf, shell, seed, shells, moss, weed, drift, tint, skin_row, leaf_row, shell_row, crust=None):
    first = lambda s, *names: next((n for n in names if n in s.rows), next(iter(s.rows)))
    if crust is not None:
        return _paint(m, on, out, L, up, closed, crust, leaf, leaf_row or first(leaf, "bark"), np.random.default_rng([13, abs(int(seed))]), shells, moss, weed, drift, np.ones(3)*tint)
    shell = shell or skin
    _grow(m, on, out, L, up, closed, skin, skin_row or first(skin, "all"), leaf, leaf_row or first(leaf, "bark"), shell, shell_row or first(shell, "all"), np.random.default_rng([9, abs(int(seed))]), shells, moss, weed, drift, np.ones(3)*tint)
