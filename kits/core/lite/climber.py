"""Climbers on a wall and green that hangs over one: built in depth, shaped to that wall, never a card laid against it.

    from lite import climber
    look = climber.Look(cells=leaf.cells(LEAF))                       # LEAF: a leaf.Leaf whose plants hold mat, trails, posy
    climber.climb(m, face, 1.2, look, high=3.4, wide=2.6, holes=[(s0, h0, s1, h1)], seed=4)     # rooted at 1.2 m along the face
    climber.spill(m, face, .5, 3.1, look, drop=1.8, back=.35, seed=5)                           # over the top of the face, from .5 to 3.1 m

    face, holes, over = climber.wall(triangles, foot, out, 3., 4.)                               # both read from the wall as built
`face` is lite/mesh.Face: metres along, up and out from a wall. Both add to the wall's own model, so a street gains no placed
thing, and one draw for every plant on it. Rows for what grows from earth: lite/plants.py.

Skyrim's own wall ivy, and the best of the held mods' (measured, docs/plant-kit.md), is what the numbers here follow:
patches of 5 to 8 triangles, each dished; two leaves deep over most of it; half of them leaning 14 to 24 degrees off the wall
and one in ten 40 to 78; .2 to .4 m from the wall to the outermost leaf; about 60 triangles a square metre of wall."""
import math
from dataclasses import dataclass, field

import numpy as np

from .mesh import Face

UP = np.array([0, 0, 1.])


@dataclass(frozen=True)
class Look:
    cells: dict = field(default_factory=dict)       # leaf.cells(look): (u0, v0, u1, v1), v from the sheet's top
    leaf: str = 'leaf'                              # the material the cells are on: cut-out, two sided
    stem: str = 'wood'                              # the material of the stems: one the wall's model has already
    stem_col: tuple = (.62, .56, .46)
    flower: float = .5                              # 0 none, 1 covered
    deep: float = 1.                                # how far it stands off the wall: 1 is Skyrim's
    full: float = 1.                                # how thick with leaf
    size: float = 1.                                # a patch's size, with the leaf's (Leaf.size)
    shade: float = .66                              # vertex colour of the leaf nearest the wall
    fine: bool = True                               # a patch in eight triangles; False: four about its middle, for a city with many


def _cell(look, name, part=None):
    u0, v0, u1, v1 = look.cells[name]
    if part is not None and name == 'trails': u0, u1 = u0+(u1-u0)*part/2, u0+(u1-u0)*(part+1)/2
    if part is not None and name == 'posy': v0, v1 = v0+(v1-v0)*part/2, v0+(v1-v0)*(part+1)/2
    e = .003; return u0+e, 1-v0-e, u1-e, 1-v1+e         # v up, as every mesh of ours has it


def _patch(m, look, cell, c, a, u, n, w, h, dish, col, flip=False, hang=0., wall=None):
    """A dished piece of leaf, two by two: c its middle, a along, u up, n out of it. The rim falls back by `dish`, the foot by `hang` more. None of it goes into the wall."""
    x, y = np.meshgrid((-.5, 0, .5), (.5, 0, -.5)); r2 = (x**2+y**2)*4/2
    P = c+x[..., None]*w*a+y[..., None]*h*u-(r2*dish+np.clip(-y, 0, 1)*2*hang)[..., None]*n
    if wall is not None: o, z = wall; P = P+np.maximum(0, .018-(P-o)@z)[..., None]*z
    u0, v0, u1, v1 = cell; s = x+.5 if not flip else .5-x; UV = np.stack([u0+(u1-u0)*s, v0+(v1-v0)*(.5-y)], -1)
    N = n+.55*UP+(x[..., None]*a+y[..., None]*u)*.8; N /= np.linalg.norm(N, axis=-1)[..., None]; C = np.clip(col*(1+.22*y), 0, 1)[..., None]*np.ones(3)
    i = np.arange(9).reshape(3, 3); t = np.array([(6, 8, 4), (8, 2, 4), (2, 0, 4), (0, 6, 4)]) if not look.fine else np.array([(q[1, 0], q[1, 1], q[0, 1], q[1, 0], q[0, 1], q[0, 0]) if (j+k) % 2 else (q[1, 0], q[1, 1], q[0, 0], q[1, 1], q[0, 1], q[0, 0]) for j in (0, 1) for k in (0, 1) for q in (i[j:j+2, k:k+2],)]).reshape(-1, 3)
    m.tris(look.leaf, P.reshape(-1, 3)[t], UV.reshape(-1, 2)[t], C.reshape(-1, 3)[t], N.reshape(-1, 3)[t])


def _lean(a, u, n, tip, roll, yaw):
    """The frame of a patch turned off the wall: tip lifts its foot (or, below 0, its head), roll turns it in the wall, yaw swings it like a door."""
    ca, sa = math.cos(roll), math.sin(roll); a, u = a*ca+u*sa, u*ca-a*sa
    a, n = a*math.cos(yaw)+n*math.sin(yaw), n*math.cos(yaw)-a*math.sin(yaw)
    return a, u*math.cos(tip)-n*math.sin(tip), n*math.cos(tip)+u*math.sin(tip)


def _stem(m, look, P, r0, r1):
    """A stem of three sides through points, thinning."""
    P = np.asarray(P, float); keep = [0]
    for i in range(1, len(P)):              # two points nearer than the stem is thick would fold it over itself
        if np.linalg.norm(P[i]-P[keep[-1]]) > 3*r0: keep.append(i)
    P = P[keep]
    if len(P) < 3: return
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; k = np.eye(3)[int(np.argmin(np.abs(T).mean(0)))]; X = np.cross(T, k); X /= np.linalg.norm(X, axis=1)[:, None]; Y = np.cross(T, X)
    A = np.arange(4)*math.tau/3; R = np.linspace(r0, r1, len(P))[:, None, None]; run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    m.grid(look.stem, P[:, None]+R*(np.cos(A)[None, :, None]*X[:, None]+np.sin(A)[None, :, None]*Y[:, None]), np.stack(np.broadcast_arrays(run[:, None]/2, np.linspace(0, .12, 4)[None]), -1), np.broadcast_to(np.array(look.stem_col), (len(P), 4, 3)), True)


def _trail(m, look, P, w, side, col, part, flip=False):
    """One hanging shoot along points, creased down its middle so that it has a breadth from every side. side: along the wall."""
    P = np.asarray(P, float); u0, v0, u1, v1 = _cell(look, 'trails', part); n = np.cross(side, UP); n = n/np.linalg.norm(n); t = np.linspace(0, 1, len(P)); w = w*(1-.25*t); L, M, R = P-side*(w/2)[:, None]-n*(w*.22)[:, None], P, P+side*(w/2)[:, None]-n*(w*.22)[:, None]
    u = (u0, (u0+u1)/2, u1)[::-1 if flip else 1]; v = v0+(v1-v0)*t; C = np.clip(col*(.80+.30*t), 0, 1)
    m.grid(look.leaf, np.stack([L, M, R], 1), np.stack([np.broadcast_to(np.array(u), (len(P), 3)), np.repeat(v[:, None], 3, 1)], -1), np.repeat(C[:, None], 3, 1), True, flip=True)


def _clear(holes, s, h, w, t):
    """Whether a patch of w by t about (s, h) keeps off the doors and windows."""
    return not any(a-w*.46 < s < c+w*.46 and b-t*.38 < h < d+t*.30 for a, b, c, d in holes)


def wall(T, foot, out, wide, high, opening=None, step=.22):
    """The wall as it was built, for a plant to be shaped to: (face, holes, over). T: its triangles (n, 3, 3), with whatever stands
    on it. foot: a point near the wall's foot, or near its top with `high` below 0. out: the way it looks. The face is `wide` across, about
    that point, and follows the wall's lean. holes: what a plant goes round, which is every opening (opening: which of T are doors
    and windows), recess and thing that stands out, as boxes in the face. over: how far the coping stands out at its top."""
    T = np.asarray(T, float); foot = np.asarray(foot, float); out = np.array([out[0], out[1], 0.])/math.hypot(out[0], out[1]); along = np.array([-out[1], out[0], 0.])
    if high < 0: foot = foot+[0, 0, high]; high = -high
    S = np.arange(-wide/2+step/2, wide/2, step); Z = np.arange(.12, high, step); near = (np.abs((T.mean(1)-foot)@along) < wide/2+12) & (np.ptp(T[..., 2], 1)+high > 0) & (T[..., 2].max(1) > foot[2]) & (T[..., 2].min(1) < foot[2]+high); T = T[near]; dark = np.zeros(len(T), bool) if opening is None else np.asarray(opening)[near]
    A, E, F = T[:, 0], T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; h = np.cross(-out, F); det = (E*h).sum(1); ok = np.abs(det) > 1e-9; D = np.full((len(Z), len(S)), np.nan); O = np.zeros(D.shape, bool)
    for j, z in enumerate(Z):
        for i, s in enumerate(S):
            o = foot+along*s+out*1.5+[0, 0, z]; v = o-A
            with np.errstate(all='ignore'):
                u = (v*h).sum(1)/det; q = np.cross(v, E); w = (q@-out)/det; t = (F*q).sum(1)/det
                hit = ok & (u >= 0) & (w >= 0) & (u+w <= 1) & (t > 0) & (t < 3.5)
            if hit.any(): k = np.flatnonzero(hit)[np.argmin(t[hit])]; D[j, i] = 1.5-t[k]; O[j, i] = dark[k]
    good = np.isfinite(D) & ~O; zz = np.broadcast_to(Z[:, None], D.shape)
    if good.sum() < 6: raise ValueError(f'no wall to climb at {foot.round(2)}')
    lean, d0 = 0., np.median(D[good])
    for _ in range(6): e = D-(d0+lean*zz); keep = good & (np.abs(e) < .14); lean, d0 = np.polyfit(zz[keep], D[keep], 1) if keep.sum() > 5 and np.ptp(zz[keep]) > .6 else (0., np.median(D[good]))
    e = D-(d0+lean*zz); top = Z > high-.45; over = float(np.clip(np.nan_to_num(np.nanmax(np.where(top[:, None] & (e < .5), e, np.nan))) if np.isfinite(e[top]).any() else 0, 0, .5)); bad = ~np.isfinite(D) | O | (np.abs(e) > .20); bad[top] &= ~(e[top] < .5); seen = np.zeros(D.shape, bool); holes = []
    for j, i in zip(*np.nonzero(bad)):                      # each patch of cells that is no wall becomes one box
        if seen[j, i]: continue
        todo, got = [(j, i)], []; seen[j, i] = True
        while todo:
            a, b = todo.pop(); got.append((a, b))
            for c, d in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                if 0 <= c < len(Z) and 0 <= d < len(S) and bad[c, d] and not seen[c, d]: seen[c, d] = True; todo.append((c, d))
        if len(got) < 4: continue               # a chip or a peg: leaf grows over it
        J, I = zip(*got); holes.append((S[min(I)]+wide/2-step/2, Z[min(J)]-step/2, S[max(I)]+wide/2+step/2, Z[max(J)]+step/2))
    p = lambda s, z: foot+along*s+out*(d0+lean*z)+[0, 0, z]
    return Face(p(-wide/2, 0), p(wide/2, 0), p(-wide/2, high), p(wide/2, high)), holes, over


def climb(m, face, root, look, high=3., wide=2.4, holes=(), seed=1, foot=.0):
    """A climber rooted at `root` metres along the face. Shoots climb and part, and leaf gathers on them, thickest near its head."""
    r = np.random.default_rng(seed); g = lambda s, h, d: face.at(np.clip(s, .06, face.L-.06), np.clip(h, 0, None), d); a = (face.at(1., 0)-face.at(0., 0)); a /= np.linalg.norm(a); n = face.out; wall = (face.at(0, 0), n); high = min(high, face.H); shoots = []
    ends = np.linspace(-.5, .5, max(3, round(wide/.55)))*wide*.92
    for i, e in enumerate(ends):
        top = high*(1-.42*(abs(e)/max(wide, .1)*2)**2)*r.uniform(.84, 1.); t = np.linspace(0, 1, 9); s = root+e*np.clip((t-.12)/.88, 0, 1)**1.3+.10*np.sin(t*7+i)*t; h = foot+(top-foot)*t
        way = [(s[0], h[0])]                  # a shoot goes up beside a door or window and turns over its head, never across it
        for k in range(1, len(t)):
            q, z = s[k], h[k]
            for A, B, C_, D in holes:
                if min(q, way[-1][0]) < C_+.14 and max(q, way[-1][0]) > A-.14 and B-.1 < z and way[-1][1] < D+.14:
                    side = A-.16 if way[-1][0] <= (A+C_)/2 and A > .2 else C_+.16
                    if z < D+.2: q = side
                    elif abs(q-side) > .1: way += [(side, max(way[-1][1]+.01, D+.18))]
            way.append((float(q), max(z, way[-1][1]+.01)))
        way = np.array(way); u = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]; t = np.linspace(0, 1, 11); s, h = (np.interp(t*u[-1], u, way[:, c]) for c in (0, 1))
        shoots.append((s, h))
    drift = [(root+r.uniform(-.5, .5)*wide, high*r.uniform(.45, 1.), r.uniform(.4, .8)) for _ in range(3+int(wide*1.4))]; bloom = lambda s, h: max(math.exp(-((s-x)**2+(h-y)**2)/q**2) for x, y, q in drift)
    seat = []; k = look.size
    leafed = []
    for s, h in shoots:
        leafed.append([])
        for t in np.linspace(.24, 1., max(3, int(h[-1]/.30/k))): seat.append((np.interp(t, np.linspace(0, 1, 11), s)+r.normal(0, .09), np.interp(t, np.linspace(0, 1, 11), h)+r.normal(0, .07), t, len(leafed)-1))
    grown = []
    for s, h, t, own in seat:
        w, tall = r.uniform(.46, .66)*k, r.uniform(.72, 1.0)*k; h = min(h-tall*.18, high-tall*.25)
        if _clear(holes, s, h, w, tall) and .1 < s < face.L-.1 and r.random() < .30+1.3*t: grown.append((s, h, t, own, w, tall))          # bare stems at the foot
    P_ = np.array([q[:2] for q in grown]).reshape(-1, 2); alone = (np.hypot(*(P_[:, None]-P_[None]).transpose(2, 0, 1)) < .62*k).sum(1) < 4 if len(P_) else []
    for (s, h, t, own, w, tall), lone in zip(grown, alone):
        if lone: continue          # a tuft with nothing round it reads as a cushion pinned to the wall
        leafed[own].append(t)
        for lay in range(3):              # against the wall, over it, and the few that stand clear of both
            if r.random() > (1., .72, .30)[lay]*look.full: continue
            d = (.045, .115, .20)[lay]*look.deep*r.uniform(.8, 1.25); tip = math.radians((8, 20, 46)[lay]*r.uniform(.6, 1.5)); q = (1., .82, .62)[lay]
            A, U_, N = _lean(a, UP, n, tip, r.normal(0, .28), r.normal(0, (.12, .42, .85)[lay])); c = g(s+r.normal(0, .10)*lay, h+r.normal(0, .08)*lay+.02, d+tall*q*.5*math.sin(tip)*.6)
            _patch(m, look, _cell(look, ('mat', 'mat2')[int(r.integers(2))] if 'mat2' in look.cells else 'mat'), c, A, U_, N, w*q, tall*q, .09*w+.04*lay, look.shade+(1-look.shade)*(.10, .60, 1.)[lay]*r.uniform(.8, 1.1), r.random() < .5, wall=wall)
        if look.flower and r.random() < look.flower*2.2*bloom(s, h):
            for _ in range(1+int(look.flower*2)): _posy(m, look, g(s+r.normal(0, .19), h+r.normal(.05, .22), look.deep*r.uniform(.15, .31)), a, n, r.uniform(.22, .34), r)
    for i, (s, h) in enumerate(shoots):
        if len(leafed[i]) < 4: continue          # a shoot that found no room for leaf is not there at all
        t = np.linspace(0, min(1, max(leafed[i])-.03), 11); x, y = (np.interp(t, np.linspace(0, 1, 11), q) for q in (s, h)); _stem(m, look, g(x, y, .035+.02*np.sin(t*5+i)), .034 if i == len(shoots)//2 else .022, .006)
        for t in (1., .8, .6):              # and lets go here and there at its head and sides
            if r.random() < (.8 if t == 1. else .35): _hang(m, look, g, np.interp(t, np.linspace(0, 1, 11), s)+r.normal(0, .15), np.interp(t, np.linspace(0, 1, 11), h)+.02, r.uniform(.45, 1.1), a, r, .18*look.deep, holes)
    return m


def _posy(m, look, c, a, n, w, r):
    """A head of flower: three small dished patches turned about one middle, so it is round from the street and from along the wall."""
    turn = r.uniform(-.5, .5)
    for q in range(3):
        A, U_, N = _lean(a, UP, n, math.radians((-34, 4, 40)[q]+r.normal(0, 7)), r.normal(0, .6), turn+(-1., .1, 1.05)[q]+r.normal(0, .15)); _patch(m, look, _cell(look, 'posy', int(r.integers(2))), c+N*w*.10, A, U_, N, w*r.uniform(.8, 1.05), w*r.uniform(.8, 1.05), w*.13, r.uniform(.80, 1.08), r.random() < .5)


def _hang(m, look, g, s, h, L, a, r, d, holes=(), n=4):
    """A shoot that has let go of the wall: out, over, and down under its own weight."""
    if not _clear(holes, s, h-L/2, .24, L*.8): return
    t = np.linspace(0, 1, n+1); sway = r.normal(0, .10); _trail(m, look, g(s+sway*t**1.5, np.maximum(h-L*t, .12), d*(.35+1.5*t*(1-t)*1.6+.25*t)), r.uniform(.22, .30)*look.size**.5, a, r.uniform(.62, 1.), int(r.integers(2)), r.random() < .5)


def spill(m, face, s0, s1, look, drop=1.6, back=.3, seed=1, rise=.16, holes=(), over=0., cushion=True):
    """Green that grows behind a wall's top and falls over it: a cushion along the coping, then shoots of uneven length. `over` is how
    far the coping stands out from the face and `back` how far behind it the plants root. The face's top is the coping's.
    cushion=False: shoots alone, for an edge people walk along or one seen from above."""
    r = np.random.default_rng(seed); W = s1-s0; g = lambda s, h, d: face.at(np.clip(s, .03, face.L-.03), h, d); a = (face.at(1., 0)-face.at(0., 0)); a /= np.linalg.norm(a); n = face.out; H = face.H; k = look.size
    env = lambda s: .35+.65*math.sin(math.pi*np.clip((s-s0)/W, 0, 1))**.6; wave = [(r.uniform(s0, s1), r.uniform(.25, .6), r.uniform(.5, 1.)) for _ in range(2+int(W))]; long = lambda s: max(math.exp(-((s-x)/q)**2)*z for x, q, z in wave)*env(s)
    for s in np.arange(s0+.1, s1, .30*k):              # the cushion: one patch lying back over the coping, one standing, one falling
        if not cushion: break
        s = s+r.normal(0, .06); e = env(s); w, t = r.uniform(.5, .7)*k, r.uniform(.6, .8)*k
        for d, h, tip, q, col in ((-back*.55, H+rise*.35*e, -72, 1., .75), (.02, H+rise*e, -28, .85, 1.), (over+.07, H-.18, 14, .95, .72), (over+.16*look.deep, H-.10, 40, .7, 1.)):
            if r.random() > .92*look.full: continue
            A, U_, N = _lean(a, UP, n, math.radians(tip+r.normal(0, 9)), r.normal(0, .35), r.normal(0, .3)); _patch(m, look, _cell(look, ('mat', 'mat2')[int(r.integers(2))] if 'mat2' in look.cells else 'mat'), g(s, h, d), A, U_, N, w*q, t*q, .12*w, col*r.uniform(.85, 1.1), r.random() < .5)
    for lay, step in ((0, .13), (1, .21)):              # shoots in two ranks
        for s in np.arange(s0+.04, s1, step*k**.5/look.full):
            s = s+r.normal(0, .04); L = drop*long(s)*r.uniform(.55, 1.1)*(1. if lay == 0 else .72)
            for A, B, C_, D in holes:              # it stops over the head of a window, and never starts where the coping itself is broken
                if A-.09 < s < C_+.09: L = min(L, H-D-.05)
            if L < .22: continue
            L = min(L, H-.15); j = 3 if L < .8 else 5; t = np.linspace(0, 1, j+1); out = over+(.05+.05*r.random() if lay == 0 else .15+.08*r.random())*look.deep; d = np.r_[over*.6-.02, out+(.05*np.sin(t[1:]*3)-.03*t[1:])*look.deep]; h = H+.05-L*t
            _trail(m, look, g(s+r.normal(0, .07)*t, h, d), r.uniform(.22, .31)*k**.5, a, (look.shade+.18 if lay == 0 else .95)*r.uniform(.85, 1.1), int(r.integers(2)), r.random() < .5)
    if look.flower:
        for s in np.arange(s0+.1, s1, .17*k/max(look.flower, .15)):
            z = long(s)
            for _ in range(1+int(r.random() < z)): y = r.random()**1.4*.62*drop*z; _posy(m, look, g(s+r.normal(0, .08), H+.10-y, over+look.deep*r.uniform(.12, .27)+.03), a, n, r.uniform(.22, .35), r)
    return m
