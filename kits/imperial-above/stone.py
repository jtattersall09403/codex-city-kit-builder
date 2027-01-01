"""Square-built stone: walls by the metre with whatever is open in them, towers, curtains, a gatehouse, ranges, stairs.

A wall is drawn from a mask: squares of it are there or not, and every edge between the two gets its own thickness. So an opening, a torn crown and a stump are one piece at
other settings, and nothing is ever open at the back.

    m = wall(8.4, 6.3, holes=[hole(4.2, 'door'), hole(2., 'slit', 3.)])        # from x = 0 to 8.4; its face is y = 0 and looks to -y; it is `thick` deep
    m = tower(6.3, 6.3, 12.6, state='torn', low='e')                          # four walls, quoins, floors, crown
`finish`: stone, brick, rose or lime. Everything is metres; a wall's foot goes to z = -1.6, under any ground or water."""
import math
import numpy as np
import tower as T
from looks import BAY, B, F, I, W, WH                                             # noqa: F401
from lite import craft, joinery
from lite.mesh import Mesh
from vault import block, rnd
from drift import stone
FOOT = -1.6; COURSE = .35
FINISH = dict(stone='iwstone', brick='iwbrick', rose='iwrose', lime='iwlime'); KINDS = dict(iwstone='stone', iwbrick='stone', iwrose='plaster', iwlime='plaster', iwdress='stone', iwwood='timber', iwslate='stone', iwtile='stone', iwflag='stone')
WARM = np.array([1., .985, .95])


WET = [None]                                                                 # the height of the water a scene stands in: its walls are green and dark to a hand over it


def weathered(m, foot=0., sills=(), **k):
    from lite import weather
    m = weather.apply(m, T.CLIMATE, KINDS, foot=foot, sills=sills, **k) or m
    if WET[0] is not None:
        for n in ('iwstone', 'iwdress', 'iwbrick', 'iwearth'):
            if n not in m.parts: continue
            out = []
            for P, U, C, N in m.parts[n]:
                P = np.asarray(P, float); C = np.array(C, float); z = P[..., 2]-WET[0]; t = np.clip(1-(z-.06-.14*np.sin(P[..., 0]*1.7+P[..., 1]*1.3)-.07*np.sin(P[..., 0]*5.1))/.62, 0, 1)[..., None]; C = C[..., :3]*(1-t)+C[..., :3]*np.array([.44, .58, .34])*t if C.ndim == P.ndim else C; out.append((P, U, C, N))
            m.parts[n] = out
    return m


_T = []
def flagged(m, region, z=0., tint=None, col=.95, mat='iwflag', height=None, metres=BAY):
    """A paved floor at height z over a flat outline (shapely, or a list of corners): flags that stand out of their joints, each worn its own way. Its solid is yours: a level block."""
    import shapely as sh
    from lite import relief
    if not _T: import looks; _T.append(looks.flags())
    region = region if hasattr(region, 'bounds') else sh.Polygon(region)
    for q in relief.lay(_T[0], region, (lambda s, t: np.column_stack((s, t, np.full(len(s), z)))) if height is None else (lambda s, t: np.column_stack((s, t, [float(height(x_, y_))+z for x_, y_ in zip(s, t)]))), metres=metres, tint=tint, col=col, joint=.34, sink=.016): m.tris(mat, *q)


SPREAD = np.array([(-1., -1.), (1., -1.), (1., 1.), (-1., 1.)])
TONES = (((.80, .79, .74), .44), ((.66, .67, .65), .20), ((.90, .76, .56), .11), ((.74, .64, .51), .15), ((.96, .94, .88), .10))


CLAY = (((.72, .36, .26), .42), ((.58, .28, .21), .28), ((.80, .44, .31), .14), ((.46, .24, .20), .10), ((.66, .40, .30), .06))


def faced(m, to, back, seed=0, high=(.24, .42), long=(.36, .98), proud=(.016, .046), tol=.05, skip=(), mat='iwstone', dark=.46, col=1., brick=False):
    """Real stones over every painted one: each course its own height, each stone its own length, shade and lean, its edges rubbed off, standing out of a deep joint. 10 triangles a stone, 40 a square metre.
    to(P) -> (s, z, d): along the wall, up, and out from its face; back(s, z, d) -> points. Only what is painted on that face is covered, so an opening, a torn crown and a band of brick stay as they are. skip: [(z0, z1)] left bare."""
    import shapely as sh
    if ('iwbrick' if brick else mat) not in m.parts: return m
    g = rnd(seed, 161); shp, keep = [], []; tones = CLAY if brick else TONES
    if brick: high, long, proud, mat, dark = (.100, .108), (.26, .33), (.006, .014), 'iwbrick', .34          # bricks: even courses of whole ones, dark mortar round each, their heads left to the joint; 170 triangles a square metre
    for P, U, C_, N in m.parts[mat]:
        P = np.asarray(P, float); q = P.reshape(-1, 3, 3); s, z, d = to(q.reshape(-1, 3)); Q = np.stack((s, z, d), -1).reshape(-1, 3, 3); n = np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]); ok = (np.abs(Q[..., 2]) < tol).all(1) & (np.abs(n[:, 2]) > .9*np.linalg.norm(n, axis=1)) & (np.ptp(Q[..., 0], axis=1) < 4.3); out = back(Q[:, :, 0].mean(1), Q[:, :, 1].mean(1), np.full(len(Q), .1))-back(Q[:, :, 0].mean(1), Q[:, :, 1].mean(1), np.zeros(len(Q))); w = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); ok &= (w*out).sum(1) > 0; shp += [sh.Polygon(t[:, :2]) for t in Q[ok] if abs(np.cross(t[1, :2]-t[0, :2], t[2, :2]-t[0, :2])) > 1e-5]
        C_ = np.array(C_, float); c = C_.reshape(-1, 3, C_.shape[-1]) if C_.size == len(q)*3*C_.shape[-1] else None
        if c is None or U is None or np.size(U) != len(q)*6: keep.append((P, U, C_, N)); continue
        ok = ok.astype(bool); m.tris('iwearth', q[ok], np.asarray(U, float).reshape(-1, 3, 2)[ok], c[ok]*dark) if ok.any() else None; rest = ~ok          # what shows in the joints is mortar, not more stone
        if rest.any(): keep.append((q[rest].reshape(-1, *P.shape[1:]), np.asarray(U, float).reshape(-1, 3, 2)[rest].reshape(-1, *np.shape(U)[1:]), c[rest].reshape(-1, *C_.shape[1:]), None if N is None else np.asarray(N).reshape(-1, 3, 3)[rest].reshape(-1, *np.shape(N)[1:])))
    m.parts[mat] = keep
    if not keep: del m.parts[mat]
    if not shp: return m
    R_ = sh.unary_union([p.buffer(.004, join_style='bevel') for p in shp]).buffer(-.003, join_style='mitre'); sh.prepare(R_); x0, z0, x1, z1 = R_.bounds; cuts = sorted({z for a, b in skip for z in (a, b) if z0 < z < z1}); z = z0; faces, cols, uvs = [], [], []; cw = np.cumsum([w for _, w in tones]); st, least, j, k0, wob = (.022, .10, .0055, .010, .0024) if brick else (.05, .22, .007, .030, .009)
    while z < z1-.05:
        nx = next((c for c in cuts if c > z+1e-6), z1); h = g.uniform(*high); h = nx-z if nx-z-h < (.05 if brick else .17) else h; zz = z; z += h
        if any(a-1e-6 <= zz+h/2 <= b for a, b in skip): continue
        X = np.arange(x0+.012, x1, st); lines = sh.linestrings(np.stack((np.column_stack((X, np.full(len(X), zz+.012))), np.column_stack((X, np.full(len(X), zz+h-.012)))), 1)); ok = np.r_[False, sh.covers(R_, lines), False]; a_ = np.flatnonzero(ok[1:] & ~ok[:-1]); b_ = np.flatnonzero(~ok[1:] & ok[:-1])-1
        for a, b in zip(a_, b_):
            s, e = X[a]-.012, X[b]+.012
            if e-s < .06: continue
            while s < e-1e-6:
                w = g.uniform(*long); w = e-s if e-s-w < least else w; p = g.uniform(*proud)+(.014 if brick and g.random() < .05 else 0); k = min(k0, .28*min(w, h)); q = np.array([[s+j, zz+j], [s+w-j, zz+j], [s+w-j, zz+h-j], [s+j, zz+h-j]]); i_ = q+np.array([[k, k], [-k, k], [-k, -k], [k, -k]])+g.uniform(-wob, wob, (4, 2)); dd = p+g.uniform(-wob, wob, 4)*.9
                o = np.column_stack((q, np.full(4, -.004))); f = np.column_stack((i_, dd)); t = np.array(tones[int(np.searchsorted(cw, g.random()*cw[-1]))][0])*(g.uniform(.86, 1.08) if brick else g.uniform(.80, 1.12))*col; u = g.uniform(0, 1, 2); fine = .42 if brick else 1.; uf, uo = i_/BAY*fine+u, (q+SPREAD*(dd+.004)[:, None])/BAY*fine+u          # the sheet runs on over each edge, as if it were folded
                for V, c, uv_ in (lambda q_: [q_[0], q_[1], q_[3]] if brick else q_)(((f, 1., uf), *(((o[a_], o[b_], f[b_], f[a_]), c, (uo[a_], uo[b_], uf[b_], uf[a_])) for a_, b_, c in ((0, 1, .66), (1, 2, .84), (2, 3, 1.10), (3, 0, .84))))): faces.append(np.array(V)); cols.append(t*c); uvs.append(np.array(uv_))
                s += w
    if not faces: return m
    V = np.array(faces); P = back(V[..., 0].ravel(), V[..., 1].ravel(), V[..., 2].ravel()).reshape(-1, 4, 3); tri = np.array([[0, 1, 2], [0, 2, 3]]); T_ = P[:, tri].reshape(-1, 3, 3); mid = V[:, :, :].mean(1); out = back(mid[:, 0], mid[:, 1], mid[:, 2]+.1)-back(mid[:, 0], mid[:, 1], mid[:, 2]); n = np.cross(T_[::2, 1]-T_[::2, 0], T_[::2, 2]-T_[::2, 0]); flip = (n*out).sum(1) < 0; UV = np.array(uvs)[:, tri].reshape(-1, 3, 2); fl = np.repeat(flip, 2); T_[fl] = T_[fl][:, ::-1]; UV[fl] = UV[fl][:, ::-1]; CC = np.repeat(np.repeat(np.array(cols)[:, None], 3, 1), 2, 0)
    m.tris('iwdress', T_, UV, CC); return m


def faced_round(m, r, out=1, seed=0, taper=None, top=None, **k):
    """`faced` on a round wall about the origin: r its radius at z = 0 (taper: the share of it left at the height `top`), out: 1 seen from outside, -1 from within."""
    rz = (lambda z: np.full(np.shape(z), float(r))) if taper is None else (lambda z: r*(1+(taper-1)*np.asarray(z)/top)); turn = .731
    def to(P): a = (np.arctan2(P[:, 1], P[:, 0])-turn) % math.tau; return a*r, P[:, 2], (np.hypot(P[:, 0], P[:, 1])-rz(P[:, 2]))*out
    def back(s, z, d): a = np.asarray(s)/r+turn; q = rz(z)+np.asarray(d)*out; return np.column_stack((np.cos(a)*q, np.sin(a)*q, z))
    return faced(m, to, back, seed, **k)


def hole(x, kind='slit', foot=None, wide=None, high=None, **k):
    """An opening: x its middle along the wall. kinds: slit, window (framed and barred), casement (tall, for a house), door, arch (round, of brick), gate (round, of stone), niche."""
    w, h, z, rnd_ = dict(slit=(.20, 1.25, 1.4, False), window=(.92, 1.25, 1.3, True), casement=(1.05, 1.75, 1.0, False), door=(1.24, 2.16, 0., False), doorway=(1.30, 2.45, 0., True), arch=(2.6, 2.2, -1.6, True), gate=(2.8, 3.7, 0., True), niche=(.9, 1.5, 1.0, True))[kind]
    return dict(x=x, kind=kind, w=wide or w, z0=z if foot is None else foot, h=high or h, round=k.pop('round', rnd_), **k)


def wall(long, high, thick=1.1, holes=(), finish='stone', inside='brick', top=None, seed=0, band=None, proud=.55, ends=(False, False), foot=FOOT, clip=True, cell=.66, dress=True, cracks=.35, solid=True, inner=True, dado=None, real=True):
    """band: the height of a string of brick. proud: stones to a square metre that have crept out of the face. top(x): the crown where it is broken. ends: drawn or not (a corner hides them). clip: leave out what two side walls hide."""
    m = Mesh(); g = rnd(seed, 51); A, N_ = FINISH[finish], FINISH[inside]; H_ = [dict(h, z1=h['z0']+h['h']) for h in holes]; cut = lambda lo, hi, step, must: np.array(sorted({round(float(v), 3) for v in (*np.linspace(lo, hi, max(1, round((hi-lo)/step))+1), *must) if lo-1e-6 <= v <= hi+1e-6}))
    def thin(v, must): return np.array([q for i, q in enumerate(v) if any(abs(q-u) < 1e-3 for u in must) or all(abs(q-u) > .14 for u in must)])
    mx = [0, long, *[q for h in H_ for q in (h['x']-h['w']/2, h['x']+h['w']/2)]]; mz = [foot, high, *([dado] if dado else []), *[q for h in H_ for q in (h['z0'], h['z1']) if foot < q < high]]
    X = thin(cut(0, long, cell if top is None else .42, mx), mx); Z = thin(cut(foot, high, .70 if top is None else COURSE, mz), mz); nx, nz = len(X)-1, len(Z)-1
    xm, zm = (X[1:]+X[:-1])/2, (Z[1:]+Z[:-1])/2; K = np.ones((nx, nz), bool)
    if top is not None: K &= zm[None] < np.array([top(x) for x in xm])[:, None]
    for h in H_: K[(np.abs(xm-h['x']) < h['w']/2)[:, None] & ((zm > h['z0']) & (zm < h['z1']))[None]] = False
    at = lambda i, j: 0 <= i < nx and 0 <= j < nz and K[i, j]; t = thick; uv = lambda P: [(p[0]/BAY, p[2]/BAY) for p in P] if A != 'iwrose' and A != 'iwlime' else [(p[0]/4., p[2]/4.) for p in P]; c0 = 1.
    for i in range(nx):
        a, b = X[i], X[i+1]
        for j in range(nz):
            if not K[i, j]: continue
            p, q = Z[j], Z[j+1]; P = [(a, 0, p), (b, 0, p), (b, 0, q), (a, 0, q)]; dd = dado and zm[j] < dado; m.quad('iwstone' if dd else A, *P, [(v[0]/BAY, v[2]/BAY) for v in P] if dd else uv(P), c0)
            if inner and (not clip or b > t+.01 and a < long-t-.01): Q = [(b, t, p), (a, t, p), (a, t, q), (b, t, q)]; m.quad(N_, *Q, [(v[0]/(4. if 'rose' in N_ or 'lime' in N_ else BAY), v[2]/(4. if 'rose' in N_ or 'lime' in N_ else BAY)) for v in Q], .92)
            edge = lambda i2, j2, Q, c, mat='iwstone': at(i2, j2) or m.quad(mat, *Q, None, c)
            side = not (top is None or Z[j] < 0)
            if j+1 < nz or top is not None or True: edge(i, j+1, [(a, 0, q), (b, 0, q), (b, t, q), (a, t, q)], 1.02)
            if j > 0: edge(i, j-1, [(a, t, p), (b, t, p), (b, 0, p), (a, 0, p)], .60)
            if i > 0 or ends[0]: edge(i-1, j, [(a, t, p), (a, 0, p), (a, 0, q), (a, t, q)], .78)
            if i < nx-1 or ends[1]: edge(i+1, j, [(b, 0, p), (b, t, p), (b, t, q), (b, 0, q)], .78)
    if solid: _solid(m, X, Z, K, t)
    if real and finish == 'brick': faced(m, lambda P: (P[:, 0], P[:, 2], -P[:, 1]), lambda s, z, d: np.column_stack((s, -np.asarray(d), z)), seed*7+5, tol=.004, brick=True)
    if real and inner and inside == 'brick' and finish == 'brick': faced(m, lambda P: (-P[:, 0], P[:, 2], P[:, 1]-t), lambda s, z, d: np.column_stack((-np.asarray(s), t+np.asarray(d), z)), seed*7+6, tol=.004, brick=True)
    if real and (finish == 'stone' or dado):
        faced(m, lambda P: (P[:, 0], P[:, 2], -P[:, 1]), lambda s, z, d: np.column_stack((s, -np.asarray(d), z)), seed*7+3, tol=.004, skip=((band-.07, band+.41),) if band is not None else ())
        if inner and (inside == 'stone' or dado): faced(m, lambda P: (-P[:, 0], P[:, 2], P[:, 1]-t), lambda s, z, d: np.column_stack((-np.asarray(s), t+np.asarray(d), z)), seed*7+4, tol=.004)
    if dado:                                                                # stone to the height of a man's belt, and a course that parts it from the coat above
        for x0, x1 in _runs(lambda x: all(abs(x-h['x']) > h['w']/2+.30 or not h['z0']-.2 < dado < h['z1']+.2 for h in H_), long):
            n = max(1, round((x1-x0)/.95)); [block(m, (x0+(x1-x0)*(i+.5)/n, .03, dado-.07), ((x1-x0)/n-.008, .22, .15), arris=.03, jag=.008, skip='', seed=i+seed, col=g.uniform(.84, 1.08)*WARM) for i in range(n)]
    full = lambda x, z, w=0, h=0: all(at(int(np.searchsorted(X, u)-1), int(np.searchsorted(Z, v)-1)) for u in (x-w, x, x+w) for v in (z, z+h)); free = lambda x, z, w, h: all(abs(x-q['x']) > q['w']/2+w/2+.34 or z > q['z1']+.45 or z+h < q['z0']-.3 for q in H_)
    for h in H_: opening(m, h, t, seed=seed, mat=A, inn=N_, dress=dress and not h.get('bare'), both=inner, plain=top is not None and top(h['x']) < h['z1']+.3)
    if finish == 'brick' and not real:
        for _ in range(int(long*(high+.3)*proud*2.2)):                      # bricks that have crept out of line, in twos and threes
            x, z = g.uniform(.4, max(.5, long-.4)), g.uniform(-.1, high-.5)
            for i in range(int(g.integers(1, 4))):
                bx, bz = x+g.uniform(-.16, .16), z+i*.085
                if free(bx, bz, .26, .1) and full(bx, bz, .13, .1): block(m, (bx, .05-g.uniform(0, .035), bz), (.25, .14, .075), 'iwbrick', seed=int(g.integers(999)), skip='b' if i else '', jag=.006, arris=.012, col=g.uniform(.66, 1.08))
    if finish == 'stone' and not real:
        for _ in range(int(long*(high+.3)*proud*.6)):                          # stones that have crept out of line
            w, h, x = g.uniform(.34, .92), g.uniform(.20, .40), g.uniform(.5, max(.6, long-.5)); z = g.uniform(-.2, high-.5)
            if free(x, z, w, h) and full(x, z, w/2, h+.05): block(m, (x, .11-g.uniform(.0, .065), z), (w, .30, h), seed=int(g.integers(999)), skip='b' if z < .1 else '', jag=.018, arris=.045, col=g.uniform(.52, .80)*np.array([1., .94, .84]))
    else:                                                                    # where the coat has come off, its broken lip stands out from the brick
        pass
    for _ in range(0 if real else int(long*high*.016/.35*cracks*3)):                       # it opens along its joints
        x, z = g.uniform(.4, long-.4), high*g.uniform(.70, .97); w = g.uniform(.016, .034)
        while z > high*.10 and free(x, z-.5, .3, .6) and full(x, z-.5, .15, .5):
            h = g.uniform(.25, .42); b = float(np.clip(x+g.uniform(-.42, .42), .2, long-.2)); e = lambda q, v: (q, -.006, v); m.quad('iwearth', e(x-w/2, z-h), e(x+w/2, z-h), e(x+w*.3, z), e(x-w*.3, z), None, .26); lo, hi = sorted((x, b)); m.quad('iwearth', e(lo-w/2, z-h-w*.6), e(hi+w/2, z-h-w*.6), e(hi+w/2, z-h+w*.3), e(lo-w/2, z-h+w*.3), None, .26); x, z, w = b, z-h, w*.9
    if band is not None:
        for x0, x1 in _runs(lambda x: full(x, band-.1, 0, .5) and free(x, band, .0, .36), long):
            if x1-x0 > .3: block(m, ((x0+x1)/2, .02, band), (x1-x0, .16, .34), 'iwbrick', arris=.012, skip='', seed=seed); [block(m, ((x0+x1)/2, -.01, band+z), (x1-x0, .18, .07), arris=.02, skip='', seed=seed+1, col=.9) for z in (-.07, .34)]
    if top is not None:                                                     # what still lies on the broken crown
        for i in range(nx):
            z = max([Z[j+1] for j in range(nz) if K[i, j]] or [foot])
            if z < high-.05 and z > -.2 and g.random() < .8: stone(m, (xm[i], g.uniform(.15, t-.15), z+.04), (g.uniform(.30, .62), .34, .26), seed*50+i, flat=True, jag=.07)
            if z < high-.05 and z > -.2:
                for _ in range(int(g.integers(1, 4))): w_ = g.uniform(.20, .56); block(m, (xm[i]+g.uniform(-.07, .07), g.uniform(.2, max(.25, t-.2)), z-.03), (w_, g.uniform(.3, .5), g.uniform(.16, .42)), yaw=g.uniform(-.5, .5), seed=int(g.integers(999)), skip='b', jag=.05, arris=.06, col=g.uniform(.62, 1.0)*WARM)
            if z < high-.05 and z > .2 and g.random() < .5: block(m, (xm[i]+g.uniform(-.1, .1), .18-g.uniform(0, .08), z-.02), (g.uniform(.34, .7), .42, g.uniform(.18, .34)), yaw=g.uniform(-.12, .12), seed=i, skip='b', jag=.04, arris=.05, col=g.uniform(.8, 1.08)*WARM)
    return m


def skirting(m, long, t, holes=(), seed=0):
    """Foot stones along both faces of a wall made by `wall`, `t` thick, left out where it is open to the floor."""
    g = rnd(seed, 57)
    for y in (.02, t-.02):
        for x0, x1 in _runs(lambda x: all(abs(x-h['x']) > h['w']/2+.32 or h['z0'] > .5 for h in holes), long):
            n = max(1, round((x1-x0)/1.1)); [block(m, (x0+(x1-x0)*(i+.5)/n, y, -.05), ((x1-x0)/n-.008, .20, .27), arris=.035, jag=.006, skip='b', seed=i+seed, col=g.uniform(.74, .98)*WARM) for i in range(n)]
    return m


def _runs(f, long, step=.14):
    out, a = [], None
    for x in np.arange(step/2, long, step):
        if f(x): a = x-step/2 if a is None else a; b = x+step/2
        elif a is not None: out.append((a, b)); a = None
    return out+([(a, b)] if a is not None else [])


def _solid(m, X, Z, K, t):
    """Boxes for what stands: columns that are alike are one."""
    def spans(c): out = []; [out.append([j, j]) if not out or out[-1][1] != j-1 else out[-1].__setitem__(1, j) for j in range(len(c)) if c[j]]; return tuple(map(tuple, out))
    i = 0
    while i < len(K):
        s = spans(K[i]); k = i
        while k+1 < len(K) and spans(K[k+1]) == s: k += 1
        for a, b in s: m.solid(((X[i]+X[k+1])/2, t/2, (Z[a]+Z[b+1])/2), (X[k+1]-X[i], t, Z[b+1]-Z[a]))
        i = k+1


def rod(m, a, b, r, stock=I, row='bar', sides=6, heads=None, col=1.):
    """A bar or a rung from a to b, its whole length drawn (craft.pin draws a pin's two heads and nothing between them)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b-a)); craft.turned(m, a, (b-a)/L, [(0, r), (L, r)], stock, row, sides, col)


def hoodmould(m, at, half, over, y, f, g, n=17, stops=True):
    """The outer order of an arch: a rolled moulding that stands out over its ring, ending on two carved stops. over: how wide the ring inside it is."""
    (x, s), (a, r) = at, half; VV = np.linspace(-.02, math.pi+.02, n+1)
    for v0, v1 in zip(VV, VV[1:]): voussoir(m, at, (a+over+.018, r+over+.018), v0+.003, v1-.003, .085, y, f, .135+g.uniform(0, .006), g.uniform(.86, 1.04)*WARM, g.uniform(0, 1), soft=.026, back=.03)
    for v0, v1 in zip(VV, VV[1:]): voussoir(m, at, (a+over+.095, r+over+.095), v0+.003, v1-.003, .050, y, f, .085, g.uniform(.80, .98)*WARM, g.uniform(0, 1), soft=.018, back=.03)
    for q in (-1, 1) if stops else ():
        cx = x+q*(a+over+.07); [block(m, (cx, y-f*(.055+.012*j), s-.075*(j+1)), (w_, .13+.024*j, .078), arris=.018, seed=j, skip='', col=(.98-.05*j)*WARM) for j, w_ in enumerate((.17, .20, .15))]; craft.turned(m, (cx, y-f*.10, s-.335), (0, 0, 1), [(0, .010), (.03, .045), (.07, .060), (.10, .052), (.115, .03)], craft.Stock('iwdress', {'a': (0., .5)}, BAY, 'stone'), 'a', 9, .95)


def knotwork(m, at, half, over, y, f, seed=0, turns=9, col=1.):
    """Carving on the face of an arch's ring: two cords that pass over and under one another between two fillets, cut from the same stone. over: how wide the ring is."""
    (x, s), (a, r) = at, half; S_ = craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone'); n = turns*6; V = np.linspace(.03, math.pi-.03, n+1); mid, amp = over*.50, over*.20; Q = lambda v, q, d: np.array([x+(a+q)*math.cos(v), y-f*(.088+d), s+(r+q)*math.sin(v)])
    for ph in (0., math.pi):
        P = [Q(v, mid+amp*math.sin(turns*v*2*math.pi/math.pi+ph), .010+.010*math.cos(turns*v*2+ph*.5+.6)) for v in V]; craft.bent(m, P, over*.11, .030, S_, 'beam0', up=(0, -f, 0), arris=.008, col=1.06*col*WARM, seed=seed)
    for q in (over*.14, over*.86): craft.bent(m, [Q(v, q, .002) for v in V[::3]], over*.075, .026, S_, 'beam1', up=(0, -f, 0), arris=.007, col=1.02*col*WARM, seed=seed+2)


def dentils(m, long, z, holes=(), seed=0):
    """A string course on a wall at y = 0: bricks set end on with gaps between, a stone moulding over them. Left out over what reaches so high."""
    g = rnd(seed, 59)
    for x0, x1 in _runs(lambda x: all(abs(x-h['x']) > h['w']/2+.42 or h['z0']+h['h']+.45 < z for h in holes), long):
        n = max(1, round((x1-x0)/.235)); [block(m, (x0+(i+.5)*(x1-x0)/n, -.03, z), (.112, .16, .085), 'iwbrick', arris=.010, seed=i % 9, skip='', col=np.array(CLAY[int(g.integers(5))][0])*1.25*g.uniform(.8, 1.1)) for i in range(n)]; k = max(1, round((x1-x0)/.95)); [block(m, (x0+(i+.5)*(x1-x0)/k, -.03, z+.087), ((x1-x0)/k-.006, .24, .085), arris=.030, jag=.006, seed=i, skip='', col=g.uniform(.82, 1.04)*WARM) for i in range(k)]
    return m


def seat(long=1.5, deep=.46, high=.45, seed=0, cushions=((.34, .12, .10), (.16, .28, .27)), back=True):
    """A stone seat built against a wall at y = 0: a moulded slab on a panelled front, cushions on it, a boarded back."""
    from lite import drape
    from looks import WV
    m = Mesh(); g = rnd(seed, 62); n = max(2, round(long/.55))
    for i in range(n): block(m, (-long/2+(i+.5)*long/n, -deep/2+.03, 0), (long/n-.008, deep-.06, high-.10), arris=.03, jag=.006, seed=i+seed, skip='b', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.84, 1.05))
    k = max(1, round(long/.9)); [block(m, (-long/2-.03+(i+.5)*(long+.06)/k, -deep/2, high-.10), ((long+.06)/k-.006, deep+.05, .10), arris=.036, jag=.006, seed=i+seed+4, skip='', col=g.uniform(.9, 1.06)*WARM) for i in range(k)]; m.solid((0, -deep/2, high/2), (long, deep, high))
    if back: craft.member(m, (-long/2, -.03, high+.30), (long/2, -.03, high+.30), .05, .46, WH, 'board1', seed=seed, col=.74); craft.member(m, (-long/2-.03, -.045, high+.55), (long/2+.03, -.045, high+.55), .08, .06, WH, 'beam0', seed=seed+1, col=.70)
    for i, c in enumerate(cushions): x = -long/2+(i+.5)*long/len(cushions); drape.cushion(m, np.array([x+g.normal(0, .03), -deep/2, high+.005]), min(.52, long/len(cushions)*.86), deep*.84, .13, WV, g.normal(0, .06), np.array(c), seed+i*3)
    return m


def roundel(m, at, out, r, g):
    """A carved disc let into a hood or a wall: a beaded rim, a ring of leaves, a boss. It stands a hand out of its stones."""
    S_ = craft.Stock('iwdress', {'a': (0., .5)}, BAY, 'stone'); at, o = np.asarray(at, float), craft.unit(np.asarray(out, float)); t = craft.unit(np.cross((0, 0, 1.), o)); u = np.cross(o, t); craft.turned(m, at-o*.10, o, [(0, r*1.04), (.10, r*1.04), (.125, r*.98), (.115, r*.84), (.085, r*.80), (.090, r*.36), (.13, r*.30), (.155, r*.16), (.16, .004)], S_, 'a', 24, 1.02*WARM)
    for i in range(18): v = math.tau*i/18; craft.turned(m, at+(t*math.cos(v)+u*math.sin(v))*r*.91+o*.010, o, [(0, .018), (.012, .016), (.020, .004)], S_, 'a', 6, .96*WARM)
    for i in range(10):
        v = math.tau*i/10; d = t*math.cos(v)+u*math.sin(v); e = np.cross(o, d); a_, b_, c_ = at+d*r*.34-o*.012, at+d*r*.78-o*.010, at+d*r*.58+o*.026
        for s in (-1, 1): T.facing(m, 'iwdress', [a_, at+d*r*.58+e*s*r*.15-o*.012, b_, c_], o+e*s*.5, None, (1.05 if s > 0 else .88)*WARM)


def seghead(m, x, z1, a, y=0., f=1, g=None, rise=.22, over=.36, n=7, mat='iwdress'):
    """A low arch of nine wedges over a door whose leaf is cut to it: its crown is at z1, and it covers the square corners of the hole behind."""
    g = g or rnd(3, 77); VV = np.linspace(0, math.pi, n+1); VV[1:-1] += g.uniform(-.035, .035, n-1); s = z1-rise
    for i, (v0, v1) in enumerate(zip(VV, VV[1:])): key = i == n//2; voussoir(m, (x, s), (a, rise), v0+.008, v1-.008, over+g.uniform(-.015, .02)+.07*key, y, f, .07+g.uniform(0, .02)+.025*key, np.array(TONES[int(g.integers(5))][0])*g.uniform(.80, 1.08)*1, g.uniform(0, 1), mat, soft=.034, rough=.014) if True else voussoir(m, (x, s), (a, rise), v0+.008, v1-.008, over, y, f, .07, 1, g.uniform(0, 1), mat)


def corbel(w=.40, d=.40, h=.46, seed=0, col=1.):
    """What bears a beam or a brace: an abacus with its edge taken off, a roll under it, two courses that draw in, a cut drop. Each course is one stone that sits right under the next, no gap between. Its top is z = 0, its back is on
    the wall at y = 0, it stands out to -y."""
    m = Mesh(); g = rnd(seed, 361); c = np.array(TONES[int(g.integers(5))][0])*g.uniform(.94, 1.06)*col; S_ = craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone'); z = 0.
    for k_, wk, dk, a_ in ((.17, 1., 1., .16), (.05, .84, .86, .2), (.24, .80, .80, .30), (.22, .62, .60, .34), (.18, .42, .40, .42)):          # share of the height, width and depth of each, and how much of its foot is cut away
        hh = h*k_; W_, D_ = w*wk/2, d*dk; e = min(.014, hh*.3); cut_ = a_*.55; lo = [(-W_*(1-cut_*.8), .04), (-W_*(1-cut_*.8), -D_*(1-cut_)), (W_*(1-cut_*.8), -D_*(1-cut_)), (W_*(1-cut_*.8), .04)]; hi = [(-W_, .04), (-W_, -D_), (W_, -D_), (W_, .04)]; u = g.uniform(0, 1, 2); cc = c*g.uniform(.93, 1.07)
        R_ = [[(x, y, z-zz) for x, y in q] for q, zz in (([(x*(1-e/W_), y+e*(y < 0)) for x, y in hi], 0), (hi, e), (hi, hh*.45), (lo, hh))]
        for (p, q, t0, t1) in ((R_[0], R_[1], 0, e), (R_[1], R_[2], e, hh*.45), (R_[2], R_[3], hh*.45, hh*1.15)):
            for n in range(3): L_ = math.dist(hi[n], hi[n+1]); T.facing(m, 'iwdress', [p[n], p[n+1], q[n+1], q[n]], ((-1, 0, -.3), (0, -1, -.3), (1, 0, -.3))[n], [((n*.31)+u[0], u[1]-t0/BAY), ((n*.31)+u[0]+L_/BAY, u[1]-t0/BAY), ((n*.31)+u[0]+L_/BAY, u[1]-t1/BAY), ((n*.31)+u[0], u[1]-t1/BAY)], cc*(1.14 if t0 == 0 else 1. if t0 == e else .86)*(1. if n == 1 else .9))
        T.facing(m, 'iwdress', R_[0], (0, 0, 1), None, cc*1.04); T.facing(m, 'iwdress', R_[3], (0, 0, -1), None, cc*.6); z -= hh
    craft.turned(m, (0, -d*.15, -h+.004), (0, 0, -1), [(0, .030), (.02, .046), (.05, .044), (.08, .020), (.09, .004)], S_, 'a' if 'a' in S_.rows else 'beam0', 10, c*.9); return m


def brace(m, foot, out, reach=.85, drop=.95, w=.15, seed=0, col=.66, strap=True):
    """A knee of grown oak: it stands on a stone in the wall, leaves the wall in a curve and comes up under the beam, an iron strap at its head. foot: on the wall's face."""
    f = np.asarray(foot, float); o = craft.unit(np.array([*np.asarray(out, float)[:2], 0.])); T_ = np.linspace(0, math.pi/2*.94, 7); Q = [f+o*(w*.55+reach*(1-math.cos(v)))+[0, 0, drop*math.sin(v)] for v in T_]; craft.bent(m, Q, w, w*1.1, W, 'beam1', seed=seed, col=col, arris=.018)
    y = math.atan2(o[1], o[0])+math.pi/2          # its stone: an abacus, a roll, a bell that draws in, a pointed drop
    m.add(corbel(w+.24, .40, .46, seed), f, y)
    if strap: craft.hoop(m, Q[1], (0, 0, 1), w*1.12, w*1.2, .05, I, 'strap', col=.9); craft.hoop(m, Q[5], o, w*1.12, w*1.2, .05, I, 'strap', col=.9)


def voussoir(m, at, half, v0, v1, over, y, f, proud, col, du=0., mat='iwdress', soft=.022, back=.16, rough=.007):
    """One wedge of a round head: its face bent with the arch, every edge rubbed off, its under side running back into the wall. at: the middle of the head's foot. half: the head's half width and its rise."""
    (x, s), (a, r) = at, half; a, r, over = a-.018, r-.018, over+.018; yy, yc, yb = y-f*proud, y-f*(proud-soft), y+f*back; R = lambda v, q, yv: (x+(a+q)*math.cos(v), yv, s+(r+q)*math.sin(v)); dv = soft/max(a+over*.5, .3); mid = (v0+v1)/2
    uv = lambda v, q: ((v*(a+over*.5))/BAY+du, (a+q)/BAY+du*.7); up = np.array([math.cos(mid), 0, math.sin(mid)]); side = np.array([-math.sin(mid), 0, math.cos(mid)]); fr = np.array([0, -f, 0]); gj = np.random.default_rng(int(abs(v0*7919+a*997+du*65537)*16) % (2**31)); off = {}
    def at_(v, q, w):                                                      # no stone is a wedge off a saw: every corner of its face has its own depth and place
        if w != yy: return R(v, q, w)
        k = (round(v, 5), round(q, 5))
        if k not in off: off[k] = gj.uniform(-rough, rough, 3)
        d = off[k]; p = R(v, q, w); return (p[0]+d[0]*.7, p[1]+d[1], p[2]+d[2]*.7)
    def q4(P, n, c, side_=False): T.facing(m, mat, [at_(*p) for p in P], n, [((w-yy)/BAY+du, (a+q)/BAY+du*.7) if side_ else uv(v, q+(w-yy)*f*(1 if q > over*.5 else -1)) for v, q, w in P], col*c)
    V = [v0, mid, v1]; I_ = [v0+dv, mid, v1-dv]
    for j in range(2):
        q4([(I_[j], soft, yy), (I_[j], over-soft, yy), (I_[j+1], over-soft, yy), (I_[j+1], soft, yy)], fr, 1.); q4([(I_[j], over-soft, yy), (V[j], over, yc), (V[j+1], over, yc), (I_[j+1], over-soft, yy)], fr+up, 1.06); q4([(I_[j], soft, yy), (V[j], 0, yc), (V[j+1], 0, yc), (I_[j+1], soft, yy)], fr-up, .80)
        q4([(V[j], over, yc), (V[j+1], over, yc), (V[j+1], over, y+f*.03), (V[j], over, y+f*.03)], up, .9); q4([(V[j], 0, yc), (V[j+1], 0, yc), (V[j+1], 0, yb), (V[j], 0, yb)], -up, .68)
    for v, i, sg in ((v0, I_[0], -1), (v1, I_[2], 1)): q4([(i, soft, yy), (i, over-soft, yy), (v, over, yc), (v, 0, yc)], fr+side*sg, .84); q4([(v, 0, yc), (v, over, yc), (v, over, y+f*.03), (v, 0, y+f*.03)], side*sg, .55, True)


def opening(m, h, t, seed=0, mat='iwstone', inn='iwbrick', dress=True, plain=False, both=True):
    """What dresses an opening on both faces of a wall, its round head filled and its bars or its glass set."""
    x, w, z0, z1, k = h['x'], h['w'], h['z0'], h['z1'], h['kind']; g = rnd(seed, int(x*37)); a = w/2; house = mat in ('iwrose', 'iwlime'); S_ = 'iwdress'
    if plain: return
    faces = ((0, 1, mat), (t, -1, inn))[:2 if both else 1]; V = lambda px, y, z: (px, y, z); big = k in ('gate', 'arch')
    if h['round']:
        r = min(a, h['h']*.55); s = z1-r; n = 14 if big else 9; TT = np.linspace(0, math.pi, n+1); C = [(x+a*math.cos(v), s+r*math.sin(v)) for v in TT]
        for y, f, mt in faces:                                              # the two corners the round head leaves
            for q in (1, -1):
                arc = [(x+q*a*math.cos(v), s+r*math.sin(v)) for v in np.linspace(0, math.pi/2, 7)]; T.facing(m, mt, [V(x+q*a, y, z1), *[V(px, y, z) for px, z in arc]], (0, -f, 0), None, .95)
        for (p, pz), (q, qz) in zip(C, C[1:]): T.facing(m, S_, [V(p, 0, pz), V(q, 0, qz), V(q, t, qz), V(p, t, pz)], (x-(p+q)/2, 0, s-(pz+qz)/2+.01), None, .62)
        ring = 'iwbrick' if k == 'arch' else S_; o = .40 if big else .24; e = .007
        for y, f, _ in faces:
            if k != 'arch':
                AA = np.linspace(0, math.pi, 21); q0, q1 = -.016, o+.01; yr = y-f*.034
                for v0, v1 in zip(AA, AA[1:]): T.facing(m, 'iwearth', [(x+(a+q)*math.cos(v), yr, s+(r+q)*math.sin(v)) for v, q in ((v0, q0), (v0, q1), (v1, q1), (v1, q0))], (0, -f, 0), None, .26); T.facing(m, 'iwearth', [(x+(a+q0)*math.cos(v), yy_, s+(r+q0)*math.sin(v)) for v, yy_ in ((v0, yr), (v1, yr), (v1, y+f*.06), (v0, y+f*.06))], (x-(x+a*math.cos((v0+v1)/2)), 0, -math.sin((v0+v1)/2)), None, .6)
            for two in range(2 if k == 'arch' else 1):
                oo = o if k != 'arch' else .24; base = two*.25
                if k != 'arch':
                    N_v = 15 if big else 11; VV = np.linspace(0, math.pi, N_v+1)
                    for i, (v0, v1) in enumerate(zip(VV, VV[1:])): voussoir(m, (x, s), (a, r), v0+e/a, v1-e/a, oo+g.uniform(-.02, .04)+(.09 if i == N_v//2 else 0), y, f, .05+g.uniform(0, .025)+(.02 if i == N_v//2 else 0), g.uniform(.78, 1.10)*WARM, g.uniform(0, 1), back=min(.62, t/2) if both else t-.05)
                    (k == 'gate' or ((not both or t <= .45) and k in ('doorway', 'window'))) and (hoodmould(m, (x, s), (a, r), o, y, f, g), h.get('carved') and knotwork(m, (x, s), (a, r), o, y, f, seed))
                    continue
                for i, (v0, v1) in enumerate(zip(TT, TT[1:])):
                    parts = 1 if k != 'arch' else 3
                    for d in range(parts):
                        u0, u1 = v0+(v1-v0)*d/parts, v0+(v1-v0)*(d+1)/parts; c = g.uniform(.74, 1.12); yy = y-f*(.055+g.uniform(0, .035)+.02*two); R = lambda v, q, yv: V(x+(a+q)*math.cos(v), yv, s+(r+q)*math.sin(v)); ee = e/max(a, .3); over = oo+(g.uniform(-.02, .05) if parts == 1 else 0)+(.10 if big and parts == 1 and i == n//2 else 0)
                        Q = [R(u0+ee, base, yy), R(u0+ee, base+over, yy), R(u1-ee, base+over, yy), R(u1-ee, base, yy)]; mid = (u0+u1)/2; up = np.array([math.cos(mid), 0, math.sin(mid)]); col = c*(np.array([1., .52, .40]) if k == 'arch' else WARM); mt = S_
                        T.facing(m, mt, Q, (0, -f, 0), None, col); T.facing(m, mt, [Q[1], Q[2], R(u1-ee, base+over, y+f*.03), R(u0+ee, base+over, y+f*.03)], up, None, col*.9); T.facing(m, mt, [Q[0], Q[3], R(u1-ee, base, y+f*.10), R(u0+ee, base, y+f*.10)], -up, None, col*.7)
                        for v, sg in ((u0+ee, -1), (u1-ee, 1)): T.facing(m, mt, [R(v, base, yy), R(v, base+over, yy), R(v, base+over, y+f*.02), R(v, base, y+f*.02)], np.array([-math.sin(mid), 0, math.cos(mid)])*sg, None, col*.6)
        top_ = s
    else: top_ = z1
    thin = both and t <= 1.3 and k != 'slit'; deep = t+.13 if thin else .22 if both or k == 'slit' else t+.02          # its jambs are stones that go right through the wall
    if dress:                                                               # both=False: nobody gets behind this wall, so its back is left plain
        for y, f, _ in faces if k != 'slit' and not thin else faces[:1]:
            yb = y-f*.05 if f > 0 else y+.05; d = deep; yy = t/2 if thin else y+(.05 if f > 0 else -.05) if d < .3 else d/2-.06; z = max(z0, FOOT); j = 0
            [m.box('iwearth', (x+q*(a+.06), yy, z), (.10, d-.05, top_-z), 0, .40, skip='tb') for q in (-1, 1)]
            while z < top_-.05:                                             # jambs, long and short
                hh = min(g.uniform(.26, .42), top_-z); hh = top_-z if top_-z-hh < .16 else hh; b = (.30 if j % 2 else .19)*(1.25 if big else 1.); two = d > .8 and j % 2; [block(m, (x+q*(a+b/2-.022), yy+e_*d/4, z), (b, (d/2 if two else d)-.006, hh-.006), arris=.022, jag=.005, seed=int(g.integers(99)), skip='' if k in ('window', 'casement', 'slit', 'niche') else 'b', col=g.uniform(.82, 1.10)*WARM) for q in (-1, 1) for e_ in ((-1, 1) if two else (0,))]; z += hh; j += 1
            if not h['round']:
                if k == 'door':
                    for y_, f_ in ((0, 1), (t, -1)) if thin else ((y, f),): seghead(m, x, z1, a, y_, f_, g)
                elif house: block(m, (x, yy, z1), (w+.62, d+.02, .30), arris=.03, seed=3, skip='', jag=.008); house and k == 'casement' and f > 0 and joinery_cap(m, x, y, z1+.30, w+.80)
                else: block(m, (x, yy, z1), (w+.48, d+.01, .24), arris=.024, seed=4, skip='', jag=.008)
            if z0 > .2: block(m, (x, yy if thin else yy-f*.03, z0-.13), (w+.50, d+.08, .15), arris=.03, seed=5, skip='', jag=.008)
    if k in ('door', 'doorway') and z0 >= 0: block(m, (x, t/2, z0-.14), (w+.1, t+.24, .15), arris=.035, seed=6, jag=.01, col=.92)
    if k == 'niche':
        yb = t*.72; top = [(x+a*math.cos(v), s+r*math.sin(v)) for v in np.linspace(0, math.pi, 12)] if h['round'] else [(x+a, z1), (x-a, z1)]; T.facing(m, 'iwstone', [(x-a, yb, z0), (x+a, yb, z0), *[(px, yb, pz) for px, pz in top]], (0, -1, 0), [(px/BAY, pz/BAY) for px, pz in ((x-a, z0), (x+a, z0), *top)], .62)
    if k == 'slit': m.quad('iwearth', (x-a-.02, t*.62, z0), (x+a+.02, t*.62, z0), (x+a+.02, t*.62, z1), (x-a-.02, t*.62, z1), None, .05)
    if k == 'window' and h.get('bars', True):
        for i in range(1, 4): q = -a+w*i/4; rod(m, (x+q, .16, z0-.02), (x+q, .16, top_+(math.sqrt(max(a*a-q*q, 0))*(z1-top_)/a if h['round'] else 0)+.02), .019, I, 'bar', sides=5, heads=(False, False))
        for z in (z0+.36, z0+.80): m.beam('iwmetal', (x-a-.10, .16, z), (x+a+.10, .16, z), .045, .022, uvrow=(I.v('strap', 0), I.v('strap', 1)))
    if k == 'window' and h.get('bars', True):
        for i in range(1, 4):
            for z in (z0+.36, z0+.80): q = -a+w*i/4; craft.turned(m, (x+q, .16, z-.035), (0, 0, 1), [(0, .022), (.012, .034), (.035, .040), (.058, .034), (.07, .022)], I, 'bar', 7, .62)
            craft.turned(m, (x-a+w*i/4, .16, z0-.005), (0, 0, 1), [(0, .040), (.03, .036), (.05, .022)], I, 'bar', 7, .62)
    if h.get('glass', k in ('window', 'casement')):
        y = .34; P = [(x-a, y, z0), (x+a, y, z0), (x+a, y, z1), (x-a, y, z1)]; m.quad('iwglass', *P, [(0, 0), (1, 0), (1, 1), (0, 1)], h.get('lit', .55))
        if k == 'casement': [m.beam('iwwood', p_, q_, .065, .07, uvrow=(WH.v('beam1', .1), WH.v('beam1', .9)), col=.72) for p_, q_ in (*[((x+q, y-.02, z0), (x+q, y-.02, z1)) for q in (-a+.03, 0, a-.03)], *[((x-a, y-.02, z), (x+a, y-.02, z)) for z in (z0+.03, z0+h['h']*.62, z1-.03)])]
    elif h.get('dark'): m.quad('iwearth', (x-a, t-.05, z0), (x+a, t-.05, z0), (x+a, t-.05, z1), (x-a, t-.05, z1), None, .05)


def joinery_cap(m, x, y, z, w):
    """A moulded hood of stone over a window, on two scrolls."""
    block(m, (x, y+.01, z), (w, .26, .07), arris=.02, seed=7, skip=''); block(m, (x, y-.01, z+.07), (w+.10, .32, .08), arris=.03, seed=8, skip='')


def quoin(m, x, y, z0, z1, ax, ay, seed=0, big=1., out=.035):
    """A corner of long and short stones. (ax, ay): the way the corner points, each -1 or 1."""
    g = rnd(seed, 61); z = z0; j = 0
    while z < z1-.1:
        h = min(g.uniform(.30, .44), z1-z); h = z1-z if z1-z-h < .2 else h; a, b = ((.72, .40) if j % 2 else (.40, .70)); a *= big*g.uniform(.9, 1.1); b *= big*g.uniform(.9, 1.1); o = out+g.uniform(-.012, .018); block(m, (x+ax*(o-a/2), y+ay*(o-b/2), z), (a, b, h-.009), arris=.045, jag=.012, seed=int(g.integers(999)), skip='b' if z > z0 else '', col=g.uniform(.78, 1.12)*WARM); z += h; j += 1


def crown(m, a, b, z, out, seed=0, kind='battled', gone=.18, walk=0., thick=.48, corbels=True):
    """What ends a wall from a to b (2D) at height z: corbels, a parapet that stands out by .30 and merlons. `out`: the way it looks. walk: how deep the flags behind it are laid."""
    g = rnd(seed, 71); a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b-a)); u = (b-a)/L; o = np.array(out, float); y = math.atan2(u[1], u[0]); P = lambda s, d, h: (*(a+u*s+o*d), z+h); e = .30
    if corbels:
        for i in range(max(2, round(L/.66))): s = (i+.5)*L/max(2, round(L/.66)); block(m, P(s, .10, -.44), (.25, .58, .20), yaw=y, seed=i, arris=.05, skip='', col=.9); block(m, P(s, .17, -.24), (.27, .72, .25), yaw=y, seed=i+3, arris=.05, skip='')
    n = max(1, round(L/1.9)); step = L/n
    for i in range(n):                                                      # parapet in lengths of two or three stones, then a merlon on each
        for k, (s0, s1) in enumerate(((0, .52), (.52, 1.))): s = (i+(s0+s1)/2)*step; block(m, P(s, e-thick/2, 0), ((s1-s0)*step-.008, thick+g.uniform(-.02, .03), .64+g.uniform(0, .03)), yaw=y, mat='iwstone', seed=int(g.integers(99)), arris=.035, jag=.01, skip='', col=g.uniform(.88, 1.06))
        s = (i+.5)*step; r = g.random()
        if r < gone*.5: continue
        if r < gone: block(m, P(s+g.uniform(-.1, .1), e-thick/2, .62), (step*.45, thick-.04, .26), yaw=y+g.uniform(-.06, .06), seed=i, arris=.06, jag=.07, skip='b'); continue
        w = step*.60; z_ = .62
        for hh in (.34, .36): q = g.uniform(.38, .62); [block(m, P(s+(c-.5)*w, e-thick/2, z_), (ww*w-.008, thick-.02, hh+.012), yaw=y, seed=int(g.integers(99)), arris=.032, jag=.01, skip='', col=g.uniform(.82, 1.08)*WARM) for c, ww in ((q/2, q), ((1+q)/2, 1-q))]; z_ += hh
        block(m, P(s, e-thick/2, z_), (w+.10, thick+.12, .11), yaw=y, seed=i+9, arris=.035, jag=.01, skip='')
    m.solid(P(L/2, e-thick/2, .6), (L, thick, 1.2), y)
    if walk: c = P(L/2, e-thick-walk/2, 0); Q = [P(0, e-thick, .01), P(L, e-thick, .01), P(L, e-thick-walk, .01), P(0, e-thick-walk, .01)]; T.facing(m, 'iwflag', Q, (0, 0, 1)); m.solid((c[0], c[1], z-.1), (L, walk, .22), y)


def tower(w=6.3, d=6.3, high=12.6, holes=None, state='whole', low='se', finish='stone', thick=1.2, seed=0, band=(4.1, 8.3), floors=(0., 4.2, 8.4), battled=True, batter=True, quoins=True, door=None, tears=None, proud=.5, foot=FOOT, top_floor=True):
    """A square tower, its south side first: the middle of its plan is the origin. state: whole, torn (walls fall away to the sides named in `low`, floors hang out), stump (one broken height all round, `high`).
    holes: {'s': [...], ...}; none: slits at each storey. tears: {'s': f(x)} for a crown of your own. Inside, each floor in `floors` is boarded on beams."""
    m = Mesh(); g = rnd(seed, 81); S = dict(s=((-w/2, -d/2), 0., w), e=((w/2, -d/2), math.pi/2, d), n=((w/2, d/2), math.pi, w), w=((-w/2, d/2), -math.pi/2, d)); ph = g.uniform(0, 6.3, 6)
    if holes is None: holes = {k: [hole(L*(.5 if (i+j) % 2 else .5), 'slit', z+1.4) for i, z in enumerate(floors) if z+2.9 < high] for j, (k, (_, _, L)) in enumerate(S.items())}
    if door: holes = {**holes, door: [h for h in holes.get(door, ()) if h['z0'] > 2.5]+[hole(S[door][2]/2, 'door')]}
    C = dict(s=('sw', 'se'), e=('se', 'ne'), n=('ne', 'nw'), w=('nw', 'sw')); hc = {c: high for c in ('sw', 'se', 'ne', 'nw')}
    if state == 'torn': hc = {c: high*(.36 if c == low or (len(low) == 1 and low in c) else 1.02 if c == {'se': 'nw', 'nw': 'se', 'ne': 'sw', 'sw': 'ne'}.get(low, '') or (len(low) == 1 and low not in c) else .70)+g.uniform(-.5, .5) for c in hc}
    tops = {}
    for k, (at, yaw, L) in S.items():
        f = (tears or {}).get(k)
        if f is None and state == 'torn': a, b = (hc[c] for c in C[k]); f = lambda x, a=a, b=b, L=L, q=ph[ord(k) % 6]: min(high+.01, a+(b-a)*(.5-.5*math.cos(math.pi*np.clip(x/L*1.15-.07, 0, 1)))+.42*math.sin(2.2*x+q)*math.sin(math.pi*x/L)+.22*math.sin(6.1*x+q)*math.sin(math.pi*x/L))
        if f is None and state == 'stump': f = lambda x, L=L, q=ph[ord(k) % 6]: high-.25+(.30*math.sin(1.7*x+q)+.22*math.sin(5.3*x+2*q))*math.sin(math.pi*x/L)
        tops[k] = f; q = wall(L, high, thick, holes.get(k, ()), finish, top=f, seed=seed*7+ord(k), proud=proud, band=band[0] if band and band[0] < high-1. else None, foot=foot, inner=state != 'whole')
        for z in (band[1:] if band else ()):
            if z < high-.8:
                for x0, x1 in _runs(lambda x: (f is None or f(x) > z+.5) and all(abs(x-h['x']) > h['w']/2+.34 or not h['z0']-.4 < z < h['z0']+h['h']+.4 for h in holes.get(k, ())), L): x1-x0 > .3 and block(q, ((x0+x1)/2, .02, z), (x1-x0, .16, .34), 'iwbrick', arris=.012, skip='', seed=seed)
        m.add(q, (*at, 0), yaw)
    if quoins:
        for c, (ax, ay) in dict(sw=(-1, -1), se=(1, -1), ne=(1, 1), nw=(-1, 1)).items():
            t = min((tops[k](0. if C[k][0] == c else S[k][2]) if tops[k] else high) for k in S if c in C[k]); quoin(m, ax*w/2, ay*d/2, max(foot, -.9), t-(.46 if state == 'whole' and battled else .05), ax, ay, seed+ord(c[0])+ord(c[1]))
    if batter:                                                              # a foot that leans out, in two courses of great stones
        for k, (at, yaw, L) in S.items():
            u = np.array([math.cos(yaw), math.sin(yaw)]); o = np.array([u[1], -u[0]]); gaps = [h for h in holes.get(k, ()) if h['z0'] < .6]
            for z, out, hh in ((-.75, .30, .62), (-.13, .17, .50)):
                s = -out
                while s < L+out-.05:
                    ln = min(g.uniform(.7, 1.3), L+out-s); ln = L+out-s if L+out-s-ln < .4 else ln; c = s+ln/2
                    if all(abs(c-h['x']) > h['w']/2+ln/2+.25 for h in gaps): p = np.array(at)+u*c+o*(out-.25); block(m, (*p, z), (ln-.01, .5, hh), yaw=yaw, seed=int(g.integers(999)), arris=.07, jag=.015, skip='b', col=g.uniform(.78, 1.06)*WARM)
                    s += ln
    iw, id_ = w-2*thick, d-2*thick
    for i, z in enumerate(floors[1:] if state != 'stump' else ()):            # floors, with a torn edge where the wall has gone
        if z > high-1: continue
        reach = lambda x, y: state != 'torn' or min((tops[k](np.clip(v, 0, S[k][2])) for k, v in (('s', x+w/2), ('e', y+d/2), ('n', w/2-x), ('w', d/2-y)) if {'s': y+d/2, 'e': w/2-x, 'n': d/2-y, 'w': x+w/2}[k] < 2.4), default=99) > z-.3
        for k, x in enumerate(np.arange(-iw/2+.3, iw/2, .85)):
            if state == 'torn' and min(tops['n'](w/2-x), high) < z+.2: continue          # a joist needs a wall to lie in
            craft.member(m, (x, -id_/2-.25, z-.18), (x, id_/2+.25 if state != 'torn' or g.random() < .6 else g.uniform(-.3, 1.)*id_/2, z-.18), .20, .24, W, f'beam{k % 2}', seed=k+i, col=.62)
        for k, y in enumerate(np.arange(-id_/2+.14, id_/2, .27)):
            xs = [x for x in np.arange(-iw/2+.05, iw/2, .3) if reach(x, y)]
            if xs and g.random() < (.97 if state == 'whole' else .82): craft.member(m, (xs[0]-.1, y, z-.03), (xs[-1]+.25+g.uniform(-.2, .15)*(state == 'torn'), y, z-.03), .255, .05, W, f'board{k % 4}', seed=k*3+i, col=g.uniform(.66, .9))
        m.solid((0, 0, z-.05), (iw, id_, .12)) if state == 'whole' else None
    if state == 'whole' and top_floor: P = [(-w/2+.2, -d/2+.2, high), (w/2-.2, -d/2+.2, high), (w/2-.2, d/2-.2, high), (-w/2+.2, d/2-.2, high)]; m.quad('iwflag', *P); m.solid((0, 0, high-.15), (w-.3, d-.3, .3))
    if state == 'whole' and battled:
        for k, (at, yaw, L) in S.items(): u = np.array([math.cos(yaw), math.sin(yaw)]); o = np.array([u[1], -u[0]]); crown(m, np.array(at)-u*.0, np.array(at)+u*L, high, o, seed+ord(k))
        for ax in (-1, 1):
            for ay in (-1, 1): block(m, (ax*(w/2+.06), ay*(d/2+.06), high), (.62, .62, 1.42), mat='iwstone', seed=seed+ax+3*ay+4, arris=.05, skip='b', jag=.01); block(m, (ax*(w/2+.06), ay*(d/2+.06), high+1.42), (.76, .76, .14), seed=3, arris=.05, skip='')
    if state == 'torn':                                                     # its own stones at the foot of the broken side
        from drift import heap
        for c, (ax, ay) in dict(sw=(-1, -1), se=(1, -1), ne=(1, 1), nw=(-1, 1)).items():
            if hc[c] < high*.6: heap(m, (ax*(w/2+.25), ay*(d/2+.25), -.15), (1.35, 1.3, 1.5), 48, seed+5, mats=('iwstone', 'iwdress', 'iwstone', 'iwbrick'), big=.55)
    return weathered(m)


def stepped(high=4.1, wide=.95, seed=0):
    """A stepped buttress of cut stones against a wall at y = 0: three stages, each with its weathered cap."""
    m = Mesh(); g = rnd(seed, 171); z = -1.6; top = (1.35, 2.85, high)
    for i, d in enumerate((1.16, .84, .54)):
        w = wide-.05*i; j = 0; m.box('iwstone', (0, -d/2+.05, z), (w-.07, d+.04, top[i]-z), 0, .6, skip='b')
        while z < top[i]-.05:
            h = min(g.uniform(.28, .42), top[i]-z); h = top[i]-z if top[i]-z-h < .18 else h; q = g.uniform(.34, .66) if j % 2 else None
            for x0, x1 in ([(-.5, .5)] if q is None else [(-.5, q-.5), (q-.5, .5)]): t = np.array(TONES[int(g.integers(5))][0]); block(m, ((x0+x1)/2*w, -d/2+.06+g.uniform(-.008, .008), z), ((x1-x0)*w-.007, d+.12, h-.006), arris=.032, jag=.006, seed=int(g.integers(999)), skip='b', col=t*g.uniform(.8, 1.08))
            m.solid((0, -d/2, z+h/2), (w, d, h)); z += h; j += 1
        e = (.84, .54, .06)[i]; V = lambda x, y, zz: (x, y, zz); a, b = -w/2-.04, w/2+.04; c = .96*WARM; rise = (d-e)*1.05; f0, f1 = -d-.05, -e+.02          # the cap sheds its rain
        T.facing(m, 'iwdress', [V(a, f0, z), V(b, f0, z), V(b, f0, z+.09), V(a, f0, z+.09)], (0, -1, 0), None, c); T.facing(m, 'iwdress', [V(a, f0, z+.09), V(b, f0, z+.09), V(b, f1, z+.09+rise), V(a, f1, z+.09+rise)], (0, -1, 1), None, c*1.06); [T.facing(m, 'iwdress', [V(x, f0, z), V(x, f0, z+.09), V(x, f1, z+.09+rise), V(x, f1, z)], (s, 0, 0), None, c*.86) for x, s in ((a, -1), (b, 1))]; T.facing(m, 'iwdress', [V(a, f0, z), V(b, f0, z), V(b, -d+.1, z), V(a, -d+.1, z)], (0, 0, -1), None, c*.5)
    return m


def curtain(long=8.4, high=5.2, state='whole', seed=0, holes=(), thick=1.7, tear=None, walk=True, band=3.0, buttress=True, gone=.18, rail=False):
    """A run of fort wall from x = 0 to `long`, its face at y = 0 to the south, its walk on top behind the merlons. state: whole, broken (falls toward its right-hand end), stump. tear(x): a crown of your own."""
    g = rnd(seed, 91); q = g.uniform(0, 6.3, 2); f = tear
    if f is None and state == 'broken': f = lambda x: min(high+.01, high+.5-(high-2.1)*np.clip((x-long*.22)/(long*.62), 0, 1)**1.3+.34*math.sin(1.9*x+q[0])+.2*math.sin(5.1*x+q[1]))
    if f is None and state == 'stump': f = lambda x: 1.1+.45*math.sin(1.3*x+q[0])+.25*math.sin(4.3*x+q[1])
    m = wall(long, high, thick, holes, top=f, seed=seed, band=band if state != 'stump' else None, clip=False, ends=(True, True), inside='stone')
    if state == 'whole' and f is None: crown(m, (0, 0), (long, 0), high, (0, -1), seed, walk=thick-.18 if walk else 0, gone=gone); block(m, (long/2, thick-.06, high-.16), (long, .30, .17), arris=.03, skip='', seed=2)
    if buttress:
        for i, x in enumerate(np.arange(0, long+.1, BAY)):
            t = f(x) if f else high
            if t > 2.6 and all(abs(x-h['x']) > h['w']/2+.75 for h in holes): m.add(stepped(min(4.1, t-.6), .95, i % 2), (x, 0, 0))
    return weathered(m)


def steps(high, wide=1.3, run=.30, seed=0, side='l', wall_=True, rail=False, foot=0., both=False):
    """A flight of stone up along a wall behind it: climbs to +x from the origin at its foot, its back (y = 0) on the wall, `wide` toward -y. Treads are single worn stones on a solid block."""
    m = Mesh(); g = rnd(seed, 101); n = max(1, round((high-foot)/.20)); r = (high-foot)/n
    for i in range(n):
        x, z = i*run, foot+(i+1)*r; c = g.uniform(.84, 1.10)*WARM; block(m, (x+run/2+.02, -wide/2-g.uniform(0, .02), z-r-.02), (run+.06, wide+g.uniform(0, .05), r+.02), arris=.03, jag=.010, seed=int(g.integers(999)), skip='', col=c); m.solid((x+run/2, -wide/2, (z+foot-.4)/2), (run, wide, z-foot+.4))
        if wall_ and z-r > foot+.02: P = [(x, -wide+.03, foot-.4), (x+run, -wide+.03, foot-.4), (x+run, -wide+.03, z-r), (x, -wide+.03, z-r)]; m.quad('iwstone', *P); both and m.quad('iwstone', (x+run, -.03, foot-.4), (x, -.03, foot-.4), (x, -.03, z-r), (x+run, -.03, z-r))
    for on, y_, f_, sd in ((wall_, -wide+.03, -1, 1), (both, -.03, 1, 2)):          # its flanks are of single stones too
        if on: faced(m, lambda P, y_=y_, f_=f_: (P[:, 0]*-f_, P[:, 2], (P[:, 1]-y_)*f_), lambda s, z, d, y_=y_, f_=f_: np.column_stack((np.asarray(s)*-f_, y_+np.asarray(d)*f_, z)), seed*5+sd, tol=.004, high=(.17, .23), long=(.28, .70), proud=(.010, .030))
    L = n*run; m.quad('iwstone', (L, -wide+.03, foot-.4), (L, 0, foot-.4), (L, 0, high-.02), (L, -wide+.03, high-.02))
    if rail: [rod(m, (i*run+.1, -wide+.10, foot+(i+1)*r), (i*run+.1, -wide+.10, foot+(i+1)*r+.95), .016, I, 'bar', sides=5, heads=(False, False)) for i in range(0, n, 3)]; m.beam('iwmetal', (.1, -wide+.10, foot+r+.95), (((n-1)//3*3)*run+.1, -wide+.10, foot+((n-1)//3*3+1)*r+.95), .04, .03, uvrow=(I.v('bar', 0), I.v('bar', 1)))
    return m


def gatehouse(w=8.4, d=7.4, high=10.2, seed=0, gate=(2.9, 3.9), lift=1.9, back=True, windows=True, niche=None, side_door=None):
    """A square gatehouse: a round passage from front (south) to back, a portcullis hung in it `lift` metres off the ground, two storeys of rooms over it, its door inside the passage. `niche`: 'e' or 'w' of the gate, a shrine."""
    gw, gh = gate; c = w/2; side = [hole(c-2.9, 'slit', 1.5), hole(c+2.9, 'slit', 1.5)] if niche is None else [hole(c+(2.9 if niche == 'w' else -2.9), 'slit', 1.5)]
    front = [hole(c, 'gate', 0., gw, gh), *side, hole(c-2.0, 'window', 5.9), hole(c+2.0, 'window', 5.9), hole(c, 'slit', 6.0)]; rear = [hole(c, 'gate', 0., gw, gh), hole(c-2.1, 'window', 5.7), hole(c+2.1, 'window', 5.7)]
    E_ = {k: [hole(d*.5, 'door', 5.22, glass=False, dark=True) if k == side_door else hole(d*.5, 'window', 5.9), hole(d*.5, 'slit', 1.5)] for k in 'ew'}
    m = tower(w, d, high, dict(s=front, n=rear, **E_), seed=seed, band=(4.55, 8.6), floors=(0., 5.), thick=1.15)
    a = gw/2; r = a; s = gh-min(a, gh*.55); r = min(a, gh*.55); y0, y1 = -d/2+1.15, d/2-1.15; n = 10; V = np.linspace(0, math.pi, n+1); g = rnd(seed, 111)          # the passage's sides and its vault of brick, with two ribs
    for q in (-1, 1): T.facing(m, 'iwstone', [(q*a, y0, FOOT), (q*a, y1, FOOT), (q*a, y1, s), (q*a, y0, s)], (-q, 0, 0), None, .80); m.solid((q*(a+.3), 0, s/2), (.6, d-2.3, s+1.))
    for v0, v1 in zip(V, V[1:]): p = [(a*math.cos(v), s+r*math.sin(v)) for v in (v0, v1)]; m_ = (v0+v1)/2; m.quad('iwbrick', *[(x, y, z) for (x, z), y in ((p[1], y0), (p[1], y1), (p[0], y1), (p[0], y0))], [(u/BAY, v*1.4/BAY) for v, u in ((v1, y0), (v1, y1), (v0, y1), (v0, y0))], .66, [(-math.cos(m_), 0, -math.sin(m_))]*4) if False else T.facing(m, 'iwbrick', [(p[0][0], y0, p[0][1]), (p[1][0], y0, p[1][1]), (p[1][0], y1, p[1][1]), (p[0][0], y1, p[0][1])], (-math.cos(m_), 0, -math.sin(m_)), [(y0/BAY, v0*1.4/BAY), (y0/BAY, v1*1.4/BAY), (y1/BAY, v1*1.4/BAY), (y1/BAY, v0*1.4/BAY)], .62)
    m.add(T.portcullis(gw-.05, gh+.3-lift), (0, -d/2+.62, lift)); m.solid((0, 0, gh+.25), (gw, d-.2, .4))
    if niche: m.add(shrine(seed), ((-1 if niche == 'w' else 1)*(c-1.05), -d/2-.02, .95))
    return m


def shrine(seed=0, image=False):
    """A standard-shrine of the Divines let into a wall: two turned posts, a hood, a sill with room for a bowl. Its zero is the middle of its sill, on the wall's face; it looks to -y."""
    m = Mesh(); block(m, (0, -.14, -.16), (1.16, .42, .16), arris=.035, skip='', seed=seed, jag=.01); block(m, (0, -.05, -.34), (.80, .26, .18), arris=.05, skip='', seed=seed+1)
    for q in (-1, 1): craft.turned(m, (q*.44, -.16, 0), (0, 0, 1), [(0, .075), (.05, .085), (.08, .055), (.16, .05), (.55, .058), (.88, .048), (.92, .075), (.98, .085)], craft.Stock('iwdress', {'a': (0., .5)}, BAY, 'stone'), 'a', 10, .95); block(m, (q*.44, -.14, .98), (.24, .34, .14), arris=.03, skip='', seed=seed+2)
    block(m, (0, -.12, 1.12), (1.22, .40, .13), arris=.03, skip='', seed=seed+3)
    for i, (w, h) in enumerate(((1.02, .13), (.70, .13), (.36, .14))): block(m, (0, -.10, 1.25+.13*i), (w, .32, h), arris=.045, skip='', seed=seed+4+i)
    A = np.linspace(0, math.pi, 9); bk = [(-.30, 0), (.30, 0), *[(.30*math.cos(a), .70+.30*math.sin(a)) for a in A]]; m.poly('iwdress', [(x, -.012, z) for x, z in bk], None, .42)
    for (a, b) in zip(bk[1:], [*bk[2:], bk[0]]): T.facing(m, 'iwdress', [(a[0], -.012, a[1]), (b[0], -.012, b[1]), (b[0]*1.18, -.10, b[1]*1.10+.0), (a[0]*1.18, -.10, a[1]*1.10)], (-(a[0]+b[0])/2, -.4, .5-(a[1]+b[1])/2), None, .75)
    m.solid((0, -.1, .5), (1.1, .34, 1.7)); return m


def range_(w=12.6, d=5.6, high=3.5, seed=0, doors=(3.2, 9.4), windows=(1.2, 5.2, 7.4, 11.4), fallen=0., finish='stone', roof=True, ends=(True, True), chimney=None, cover='iwslate', rise=2.3, back=(), upper=False, side=()):
    """A low range with its front to the south: barracks, stores, a road-house. fallen: the share of its roof that is gone. chimney: x of a stack on its ridge."""
    m = Mesh(); t = .72; F_ = [*[hole(x, 'door') for x in doors], *[hole(x, 'window', 1.15) for x in windows]]; S = dict(s=((-w/2, -d/2), 0., w, F_), e=((w/2, -d/2), math.pi/2, d, list(side)), n=((w/2, d/2), math.pi, w, list(back)), w=((-w/2, d/2), -math.pi/2, d, list(side)))
    for k, (at, yaw, L, H_) in S.items(): m.add(wall(L, high, t, H_, finish, seed=seed*5+ord(k), proud=.45, band=high-.62 if finish == 'stone' else None, inside='brick'), (*at, 0), yaw)
    for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1)): quoin(m, ax*w/2, ay*d/2, -.8, high, ax, ay, seed+ax+2*ay+5, big=.8)
    for k, x in enumerate(np.linspace(-w/2+.5, w/2-.5, max(3, round(w/1.5)))): [craft.member(m, (x, s*(d/2-.3), high-.10), (x, s*(d/2+.55), high-.10), .16, .20, W, 'beam0', seed=k, col=.66) for s in (-1, 1)]
    if roof: m.add(covered(w+.2, d+.2, rise, fallen, seed, cover), (0, 0, high+.38))
    if chimney is not None: m.add(stack(rise+high+1.3, seed), (chimney-w/2, d*.22, 0))
    if finish == 'brick':                                                   # a brick range stands on a plinth of stone, with a buttress between its windows
        for k, (at, yaw, L, H_) in S.items():
            q = Mesh(); free = lambda x, r_: all(abs(x-v['x']) > v['w']/2+r_ for v in H_ if v['z0'] < .6); n = max(2, round(L/.95)); [block(q, ((i+.5)*L/n, -.03, -.35), (L/n-.010, .30, .82), arris=.05, jag=.012, seed=i+seed, skip='b', col=np.array(TONES[i*7 % 5][0])*.96) for i in range(n) if free((i+.5)*L/n, L/n/2)]
            wide_ = [x for x in np.arange(1., L-.9, .1) if all(abs(x-v['x']) > v['w']/2+.62 for v in H_)]; use = []
            for x in sorted(wide_, key=lambda x: -min([abs(x-v['x']) for v in H_] or [9])):
                if all(abs(x-u) > 1.7 for u in use) and len(use) < 2: use.append(x)
            [q.add(stepped(high-.75, .46, i), (x, .02, 0), 0) for i, x in enumerate(use)]; m.add(q, (*at, 0), yaw)
    m.solid((0, 0, high+.9), (w*.8, d*.5, 1.2)); return weathered(m)


def slated(m, seed=0, size=(.36, .30), lost=.03, tone=(.60, .63, .68)):
    """Lays every sheet of painted slate in m again in slates of their own: courses that lap, each stone its own shade and a little askew, a few slipped, more gone toward a broken edge. What lay there is left as the boards under them."""
    import shapely as sh
    from scipy.spatial import cKDTree
    rows = m.parts.pop('iwslate', []); g = rnd(seed, 141)
    if not rows: return m
    V = np.concatenate([np.asarray(r[0], float).reshape(-1, 3, 3) for r in rows]); N = np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]); A = np.linalg.norm(N, axis=1); V, N = V[A > .06], (N/np.maximum(A, 1e-9)[:, None])[A > .06]; key = np.round(np.arctan2(N[:, 1], N[:, 0])/(math.pi/2)).astype(int) % 4
    for k in np.unique(key):
        T_ = V[key == k]; n = craft.unit(N[key == k].mean(0)); dn = craft.unit(np.array([0, 0, -1.])+n*n[2]); ax = np.cross(dn, n); ax = craft.unit(ax); o = T_.reshape(-1, 3).mean(0); S = np.stack(((T_-o)@ax, (T_-o)@dn), -1); W_ = sh.unary_union([sh.Polygon(t).buffer(.012) for t in S]); tree = cKDTree(S.mean(1)); off = ((T_.mean(1)-o)@n); x0, y0, x1, y1 = W_.bounds; w, h = size; edge = W_.buffer(-.34)
        m.tris('iwwood', T_, [[(p[0]/2., W.v('board1', .1+.8*((p[1]/.5) % 1))) for p in t] for t in S], .36)
        P = lambda u, v, up: o+ax*u+dn*v+n*(up+float(off[tree.query((u, v))[1]]))
        for j in range(int(math.ceil((y1-y0)/h))+1):
            v1 = y1-j*h+.03; v0 = v1-h*1.55                              # from the eave up: the foot of each lies on the two below
            for i in range(int(math.ceil((x1-x0)/w))+1):
                u0 = x0+(i-.5*(j % 2))*w; u1 = u0+w; c = sh.Point((u0+u1)/2, v1-h*.5)
                if not W_.contains(c): continue
                near = not edge.contains(c)
                if g.random() < (lost*5 if near else lost): continue
                e, sk, dr = .006, g.uniform(-.014, .014), g.uniform(-.008, .014)+(.10 if g.random() < (.14 if near else .03) else 0); lift = .060+g.uniform(0, .022); q = [P(u0+e, max(v0, y0)+dr, .012), P(u1-e, max(v0, y0)+dr, .012), P(u1-e+sk, v1+dr, lift), P(u0+e+sk, v1+dr, lift)]; c_ = g.uniform(.58, 1.10)*np.array(tone)*(np.array([.86, 1.0, .78]) if g.random() < .12 else 1); a, b = g.uniform(0, 1, 2)
                T.facing(m, 'iwdress', q, n, [(a, b), (a+w/BAY, b), (a+w/BAY, b+.1), (a, b+.1)], c_); T.facing(m, 'iwdress', [q[3], q[2], q[2]-n*.040, q[3]-n*.040], dn, None, c_*.34)
    return m


def arcade(long, spring=1.55, bays=2, seed=0, rise=None, pier=.34, deep=.16, foot=0., keep=lambda x0, x1: True):
    """Blind arches on a wall at y = 0, along x: piers on a moulded plinth, a capital on each, a ring of single wedges from pier to pier. It gives any plain wall, in or out, its depth.
    spring: where the arches begin; rise: how high they climb, half a bay when not given. keep(x0, x1): False for a bay that a door or a window needs."""
    m = Mesh(); g = rnd(seed, 191); w = (long-pier)/bays; a = (w-pier)/2; rise = rise or a; done = set()
    for i in range(bays):
        x0 = i*w; x1 = x0+w
        if not keep(x0, x1+pier): continue
        for x in (x0+pier/2, x1+pier/2):
            if round(x, 2) in done: continue
            done.add(round(x, 2)); block(m, (x, -deep*.5, foot), (pier+.16, deep+.16, .30), arris=.05, jag=.008, seed=seed+i, skip='b', col=.94*WARM); block(m, (x, -deep*.5, foot+.30), (pier+.08, deep+.09, .09), arris=.035, seed=seed+i+3, skip='', col=WARM); z = foot+.39
            while z < spring-.24: h = min(g.uniform(.26, .40), spring-.20-z); h = spring-.20-z if spring-.20-z-h < .14 else h; block(m, (x, -deep*.5+.02, z), (pier, deep+.04, h-.006), arris=.030, jag=.006, seed=int(g.integers(999)), skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.84, 1.08)); z += h
            for d_, h_, z_ in ((.07, .08, .20), (.13, .12, .12)): block(m, (x, -deep*.5, spring-z_), (pier+2*d_*.8, deep+d_, h_-.004), arris=.03, seed=seed+i+7, skip='', jag=.005, col=WARM)
            m.solid((x, -deep/2, spring/2), (pier, deep, spring))
        c = (x0+x1)/2+pier/2; n = 2*round(a*3.3)+5; V = np.linspace(0, math.pi, n+1)
        for j, (v0, v1) in enumerate(zip(V, V[1:])): voussoir(m, (c, spring), (a+.02, rise), v0+.006, v1-.006, .26+.08*(j == n//2)+g.uniform(-.008, .012), 0., 1, deep-.02+g.uniform(0, .018)+.03*(j == n//2), np.array(TONES[int(g.integers(5))][0])*g.uniform(.86, 1.08), g.uniform(0, 1), back=.02)
    return m


def drain(w=1.9, high=1.05, seed=0, deep=.55):
    """The mouth of a drain in a fort's wall, blocked when the garrison left: two rings of brick on stone jambs, the dark behind, and the stones and silt that were thrown in. On a wall at y = 0; its zero is the water."""
    m = Mesh(); g = rnd(seed, 181); a = w/2; rise = min(a, high*.8); s = high-rise; V = np.linspace(0, math.pi, 27)
    T.facing(m, 'iwearth', [(-a, -.012, -1.), (a, -.012, -1.), *[(a*math.cos(v), -.012, s+rise*math.sin(v)) for v in V]], (0, -1, 0), None, .07)
    for k_ in range(2):
        b = k_*.25; n = 25+k_*6; A_ = np.linspace(0, math.pi, n+1)
        for v0, v1 in zip(A_, A_[1:]): voussoir(m, (0, s), (a+b, rise+b), v0+.006, v1-.006, .235, 0., 1, .17-.06*k_+g.uniform(0, .016), np.array(CLAY[int(g.integers(5))][0])*g.uniform(.85, 1.15), g.uniform(0, 1), soft=.010, back=.05)
    for q in (-1, 1):
        z = -1.; j = 0
        while z < s-.04: h = min(g.uniform(.26, .40), s-z); h = s-z if s-z-h < .14 else h; block(m, (q*(a+.25), -.10, z), (.50+.06*(j % 2), .34, h-.006), arris=.035, jag=.008, seed=int(g.integers(999)), skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.8, 1.)); z += h; j += 1
    for i in range(26): x = g.uniform(-a*.86, a*.86); z = g.uniform(-.5, max(.05, (s+rise*math.sqrt(max(0, 1-(x/a)**2)))*.62)); stone(m, (x, -.06-.30*max(0, .5-z)*g.uniform(.2, 1), z), (g.uniform(.24, .52), .34, g.uniform(.18, .32)), seed*40+i, 'iwstone' if i % 3 else 'iwdress', .74)
    return weathered(m)


def hoarding(long=4.2, high=1.35, seed=0, out=.62):
    """A timber walk hung on the face of a broken wall with hurdles before it: struts, joists, planks, posts of unlike height, wattle between them. Its zero is the walk's top on the wall's face; it stands out to -y."""
    from lite import cover
    m = Mesh(); g = rnd(seed, 151); n = max(2, round(long/1.45)); X = np.linspace(.1, long-.1, n+1)
    for i, x in enumerate(X):
        craft.member(m, (x, .22, -.13), (x, -out-.16, -.12), .13, .15, W, 'beam0', seed=i, col=.62); craft.member(m, (x, .06, -1.12), (x, -out+.02, -.20), .11, .12, W, 'beam1', seed=i+4, col=.60); block(m, (x, .05, -1.32), (.28, .26, .20), arris=.05, seed=i, skip='', col=.8); t = high+g.uniform(-.05, .32); craft.member(m, (x, -out-.02, -.22), (x+g.uniform(-.03, .03), -out-.05, t), .095, .095, W, 'beam1', seed=i+9, col=.70); craft.bind(m, (x, -out-.03, .36), (0, 0, 1), .075, 4, F, .014); craft.bind(m, (x, -out-.04, high*.86), (0, 0, 1), .075, 4, F, .014)
    cover.boards(m, (-.12, -out-.02), (1, 0), (0, 1), long+.24, out+.02, .0, W, wide=.21, thick=.045, seed=seed, over=.05)
    for i, (a, b) in enumerate(zip(X, X[1:])):
        if i == n-1 and n > 2: [craft.member(m, (a-.1, -out-.10, z), (b+.12, -out-.10, z+g.uniform(-.06, .1)), .035, .19, W, f'board{k}', seed=k, col=.74) for k, z in enumerate((.18, .46, .78))]; continue
        hz = high*g.uniform(.84, 1.0); O_ = craft.Stock('iwosier', {'osier': (0, 1)}, 1.6, 'wood'); ns = 2*max(2, round((b-a-.1)/.46)); cover.osiers(m, lambda x, z, o: np.stack(np.broadcast_arrays(x, -out-.045-np.asarray(o), z), -1), np.linspace(a+.05, b-.05, ns+1), .05, hz, O_, lambda x: np.tile([0., -1., 0.], (len(x), 1)), high=.060, pitch=.040, col=g.uniform(.84, 1.), seed=seed+i, stakes=(F, (.60, .50, .38)), r=.017)
        m.quad('iwearth', (a+.05, -out-.010, .05), (b-.05, -out-.010, .05), (b-.05, -out-.010, hz-.06), (a+.05, -out-.010, hz-.06), None, .10)          # the dark behind the withies
    m.solid((long/2, -out/2, -.05), (long, out, .1)); m.solid((long/2, -out-.04, high/2), (long, .1, high)); return m


def covered(w, d, rise, fallen=0., seed=0, cover='iwslate'):
    """The workings' hipped roof in slate or round tile, with a ridge of half-round tiles and, in tile, a row of them along each eave."""
    m = T.roof(w, d, rise, fallen, seed)
    if cover != 'iwslate' and 'iwslate' in m.parts: m.parts[cover] = [(P, U*.5, C, N) for P, U, C, N in m.parts.pop('iwslate')]
    if not fallen and 'iwwood' in m.parts:                                  # nobody sees a whole roof's frame but for the tails of its rafters
        m.parts['iwwood'] = [tuple(a[k] for a in q) for q in m.parts['iwwood'] for k in (((np.abs(q[0][..., 0]) > w/2-.35) | (np.abs(q[0][..., 1]) > d/2-.35)).any(1),) if k.any()]
    g = rnd(seed, 121); h, e = w/2, d/2; rl = max(.4, h-e*.8); ov = .45; clay = np.array([.95, .58, .46]) if cover == 'iwtile' else np.array([.62, .64, .68])
    def half(a, b, r=.115, n=5, c=1.):                                      # one round tile from a down to b, its hollow under it
        a, b = np.array(a, float), np.array(b, float); u = craft.unit(b-a); s = craft.unit(np.cross(u, (0, 0, 1))); v = np.cross(s, u); v = v if v[2] > 0 else -v; A = np.linspace(-.1, math.pi+.1, n+1); R = [[p+s*q*r*math.cos(x)+v*r*q*math.sin(x) for x in A] for p, q in ((a, .88), (b, 1.06))]
        for i in range(n): T.facing(m, 'iwdress', [R[0][i], R[0][i+1], R[1][i+1], R[1][i]], s*math.cos((A[i]+A[i+1])/2)+v*math.sin((A[i]+A[i+1])/2), None, clay*c)
        c_ = b+v*.0; [T.facing(m, 'iwdress', [c_, R[1][i], R[1][i+1]], u, None, clay*c*.35) for i in range(n)]
    if cover == 'iwslate': slated(m, seed)
    if fallen:                                                               # rafters that have gone: snapped short, slid inside, hanging by a nail
        gr = rnd(seed, 143); xg = h-2*h*fallen
        for i in range(7):
            x = gr.uniform(xg-.5, h-.3); sy = gr.choice([-1, 1]); t0 = gr.uniform(.25, .75); top_ = np.array([min(x, rl)+gr.uniform(-.2, .2), sy*(e+ov)*(1-t0), -.35+(rise+.35)*t0+.05]); end = top_+np.array([gr.uniform(-.9, .9), -sy*gr.uniform(.3, 1.4), -gr.uniform(1.0, 2.4)]); craft.member(m, top_, end, .11, .14, W, 'beam1', seed=i, col=gr.uniform(.48, .70)); d_ = craft.unit(end-top_)
            for j in range(3): craft.member(m, end-d_*.05+gr.normal(0, .025, 3), end+d_*gr.uniform(.10, .34)+gr.normal(0, .03, 3), .035, .03, W, 'edge', seed=j, col=.95)
        for i in range(5): x = gr.uniform(xg-.4, h); sy = gr.choice([-1, 1]); t0 = gr.uniform(.1, .6); p_ = np.array([x, sy*(e+ov)*(1-t0), -.35+(rise+.35)*t0+.06]); craft.member(m, p_, p_+[gr.uniform(.8, 2.0)*gr.choice([-1, 1]), gr.uniform(-.3, .3), gr.uniform(-.5, .15)], .16, .03, W, f'board{i % 4}', seed=i, col=gr.uniform(.6, .9))
    gone = lambda x: (x/h*.5+.5) > 1-fallen-.12 if fallen else False
    run = [(-rl, 0, rise-.03), (rl, 0, rise-.03)]; hips = [[(sx*rl, 0, rise-.03), (sx*(h+ov), sy*(e+ov), -.38)] for sx in (-1, 1) for sy in (-1, 1)]
    for a, b in (run, *hips):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = max(2, round(L/.36))
        for i in range(n):
            p, q = a+(b-a)*i/n, a+(b-a)*(i+1.16)/n
            if gone((p[0]+q[0])/2) or g.random() < .06: continue
            half(p+[0, 0, .0], q+[0, 0, .018], .15, c=g.uniform(.7, 1.15))
    if cover == 'iwtile':
        for sy in (-1, 1):
            sl = (rise+.35)/(e+ov)
            for x in np.arange(-h-ov+.12, h+ov, .222):
                if not gone(x) and g.random() > .07: y = e+ov; half((x, sy*(y-.42), -.35+.42*sl+.045), (x+g.uniform(-.01, .01), sy*(y+.07), -.35-.07*sl+.05), .10, 4, g.uniform(.7, 1.15))
        for sx in (-1, 1):
            sl = (rise+.35)/(h+ov-rl)
            for y in np.arange(-e-ov+.12, e+ov, .222):
                if not gone(sx*h) and g.random() > .07: half((sx*(h+ov-.42), y, -.35+.42*sl+.045), (sx*(h+ov+.07), y, -.35-.07*sl+.05), .10, 4, g.uniform(.7, 1.15))
    return m


def stack(high, seed=0, w=.86):
    """A chimney of stone with a brick head and pots."""
    m = Mesh(); z = 0.; g = rnd(seed, 131); m.box('iwstone', (0, 0, -.3), (w-.05, w-.05, high-.9), 0); [quoin(m, ax*w/2, ay*w/2, .0, high-1.25, ax, ay, seed+ax+ay+3, big=.55) for ax in (-1, 1) for ay in (-1, 1)]
    for i, (q, h) in enumerate(((.10, .13), (-.02, .50), (.08, .10), (.17, .12))): block(m, (0, 0, high-1.25+z), (w+q, w+q, h), 'iwbrick' if i == 1 else 'iwdress', arris=.03, skip='', seed=i, jag=.01); z += h
    for x in (-.2, .2): craft.turned(m, (x, 0, high-.40), (0, 0, 1), [(0, .13), (.05, .14), (.40, .105), (.44, .13), (.48, .12)], craft.Stock('iwdress', {'a': (0., .5)}, BAY, 'stone'), 'a', 9, np.array([.95, .55, .42]))
    m.solid((0, 0, high/2), (w, w, high)); return m


def leanto(w=4.2, d=2.9, high=2.7, seed=0, cover='iwslate', posts=3, rise=1.3):
    """A roof on posts against a wall at y = 0, open to the south: a forge, a store, a stable."""
    m = Mesh(); g = rnd(seed, 141); z1 = high+rise; X = np.linspace(-w/2+.16, w/2-.16, posts)
    for i, x in enumerate(X): block(m, (x, -d+.18, -.3), (.46, .46, .46), arris=.05, seed=i, jag=.01); craft.member(m, (x, -d+.18, .14), (x, -d+.18, high), .20, .20, W, 'beam0', seed=i, col=.74); m.solid((x, -d+.18, high/2), (.24, .24, high)); [craft.member(m, (x+q*.06, -d+.18, high-.72), (x+q*.66, -d+.18, high-.06), .11, .12, W, 'beam1', seed=i+4, col=.72) for q in (-1, 1) if -w/2 < x+q*.66 < w/2]; block(m, (x, -.15, -.3), (.34, .34, .42), arris=.05, seed=i+7, jag=.01); craft.member(m, (x, -.15, .1), (x, -.15, z1-.30), .18, .18, W, 'beam1', seed=i+9, col=.68)
    craft.member(m, (-w/2-.25, -d+.18, high+.09), (w/2+.25, -d+.18, high+.09), .20, .22, W, 'beam0', col=.72); craft.member(m, (-w/2-.1, -.13, z1-.20), (w/2+.1, -.13, z1-.20), .20, .22, W, 'beam1', col=.68); S_ = lambda x, t: np.array([x, -.02-(d+.35)*t, z1+.05-(rise+.0)*(d+.35)/d*t]); nn = craft.unit((0, -rise, d))
    for i, x in enumerate(np.linspace(-w/2, w/2, max(3, round(w/.75)))): craft.member(m, S_(x, 0)-nn*.07, S_(x, 1)-nn*.07, .11, .13, W, 'beam0', seed=i, col=.66, up=nn)
    n, q = max(3, round(w/.6)), 5; k = 2. if cover == 'iwslate' else 4.
    if cover == 'iwslate':                                                   # each slate by itself, in courses, a few slipped and a few gone
        rows = max(4, round((d+.4)*1.1/.46)); cols = max(6, round((w+.4)/.50)); sl = np.linalg.norm(S_(0, 1)-S_(0, 0)); ax = np.array([1., 0, 0]); dn = craft.unit(S_(0, 1)-S_(0, 0)); m.quad('iwwood', *[S_(x_, t_)+nn*.005 for x_, t_ in ((-w/2-.2, 0), (-w/2-.2, 1), (w/2+.2, 1), (w/2+.2, 0))], None, .40); m.quad('iwwood', *[S_(x_, t_)+nn*.03 for x_, t_ in ((-w/2-.2, 1), (w/2+.2, 1), (w/2+.2, 0), (-w/2-.2, 0))], None, .34)
        for j in range(rows):
            for i in range(cols+1):
                ww = (w+.4)/cols; x = -w/2-.2+(i+.5*(j % 2)-.0)*ww; x0_, x1_ = max(x, -w/2-.2), min(x+ww, w/2+.2)
                if x1_-x0_ < .08 or g.random() < .035: continue
                t0, t1 = j/rows, min(1.02, (j+1.55)/rows); sk = g.uniform(-.012, .012); dr = g.uniform(-.01, .02)+(.08 if g.random() < .05 else 0); l0, l1 = .035, .130+g.uniform(0, .055); e = .006; A_ = [S_(0, t0)+ax*(x0_+e)+nn*l0+dn*dr, S_(0, t0)+ax*(x1_-e)+nn*l0+dn*dr, S_(0, t1)+ax*(x1_-e+sk)+nn*l1+dn*dr, S_(0, t1)+ax*(x0_+e+sk)+nn*l1+dn*dr]; c = g.uniform(.62, 1.08); u0, v0 = g.uniform(0, 1, 2); T.facing(m, 'iwdress', A_, nn, [(u0, v0), (u0+ww/BAY, v0), (u0+ww/BAY, v0+.1), (u0, v0+.1)], c*np.array([.60, .63, .68])); T.facing(m, 'iwdress', [A_[3], A_[2], A_[2]-nn*.045, A_[3]-nn*.045], dn, None, c*np.array([.60, .63, .68])*.85)
        n = 0
    for i in range(n):
        for j in range(q):
            V = [S_(-w/2-.2+(w+.4)*a/n, b/q)+nn*.06 for a, b in ((i, j+1), (i+1, j+1), (i+1, j), (i, j))]; U = [((w+.4)*a/n/k, (d*1.1)*(1-b/q)/k) for a, b in ((i, j+1), (i+1, j+1), (i+1, j), (i, j))]; m.quad(cover, *V, U, g.uniform(.86, 1.05)); m.quad('iwwood', *[v-nn*.055 for v in V[::-1]], None, .42)
            if j == q-1: m.quad(cover, V[0]-nn*.07, V[1]-nn*.07, V[1], V[0], [(0, 0), (.3, 0), (.3, .03), (0, .03)], .55)
    for s in (-1, 1): a, b = S_(s*(w/2+.2), 0), S_(s*(w/2+.2), 1); craft.member(m, a+nn*.02, b+nn*.02, .05, .17, W, 'board1', col=.7, up=nn)
    return m


def milestone(seed=0):
    """A round-headed milestone, its number worn away, leaning a little."""
    m = Mesh(); block(m, (0, 0, -.3), (.62, .46, .42), arris=.05, jag=.02); A = np.linspace(0, math.pi, 9); P = [(.22, 0), *[(.22*math.cos(a), .82+.22*math.sin(a)) for a in A], (-.22, 0)]
    for y, f in ((-.11, 1), (.11, -1)): T.facing(m, 'iwdress', [(x, y, z+.12) for x, z in P], (0, -f, 0))
    for a, b in zip(P, P[1:]): T.facing(m, 'iwdress', [(a[0], -.11, a[1]+.12), (b[0], -.11, b[1]+.12), (b[0], .11, b[1]+.12), (a[0], .11, a[1]+.12)], ((a[0]+b[0])/2, 0, (a[1]+b[1])/2-.6), None, .9)
    for i, (x, z, h) in enumerate(((-.07, .62, .2), (0, .62, .2), (.07, .62, .2), (0, .5, .03))): m.quad('iwearth', (x-.012-.05*(i == 3), -.114, z), (x+.012+.05*(i == 3), -.114, z), (x+.012+.05*(i == 3), -.114, z+h), (x-.012-.05*(i == 3), -.114, z+h), None, .4)
    m.solid((0, 0, .5), (.46, .26, 1.1)); return T.tilt(m, 4, -5)


def room(w, d, h, holes=None, finish='rose', seed=0, floor='iwflag', ceiling='beams', dado=1.0, skirt=True, step=.68, open_=(), well=None, proud=.25, col=.94, lay='x', avoid=()):
    """A room from inside: four walls that look inward, a floor at z = 0, a ceiling of beams and boards at h. Its south-west corner is (0, 0). holes: {'n': [hole(x), ...]}, x from the left of somebody who looks at that wall.
    open_: sides left out (another room goes on there). well: (x0, y0, x1, y1) of floor that is not there. Doors and windows are as in `wall`; a window's glass lights it."""
    m = Mesh(); g = rnd(seed, 301); H_ = holes or {}; S = dict(n=((0, d), 0., w), e=((w, d), -math.pi/2, d), s=((w, 0), math.pi, w), w=((0, 0), math.pi/2, d))
    for k, (at, yaw, L) in S.items():
        if k in open_: continue
        q = wall(L, h+.3, .6, H_.get(k, ()), finish, seed=seed*9+ord(k), proud=proud if finish in ('stone', 'brick') else 0, inner=False, foot=-.3, dado=dado, cracks=.5)
        if skirt:
            for x0, x1 in _runs(lambda x: all(abs(x-v['x']) > v['w']/2+.32 or v['z0'] > .5 for v in H_.get(k, ())), L):
                n = max(1, round((x1-x0)/1.1)); [block(q, (x0+(x1-x0)*(i+.5)/n, .02, -.05), ((x1-x0)/n-.006, .30, .29), arris=.055, jag=.006, skip='b', seed=i+seed, col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.80, 1.0)) for i in range(n)]
        m.add(q, (*at, 0), yaw)
    X = np.array(sorted({0., w, *np.arange(.7, w-.3, .7), *([well[0], well[2]] if well else [])})); Y = np.array(sorted({0., d, *np.arange(.7, d-.3, .7), *([well[1], well[3]] if well else [])})); inwell = lambda x, y: well and well[0] < x < well[2] and well[1] < y < well[3]
    if floor == 'boards': boarded(m, w, d, well, seed, lay)
    if floor != 'boards':
        import shapely as sh
        region = sh.box(0, 0, w, d).difference(sh.box(*well)) if well else sh.box(0, 0, w, d); flagged(m, region, 0., lambda P, a, b: .66+.34*np.minimum(1, np.minimum(np.minimum(a, w-a), np.minimum(b, d-b))/.7)+.05*np.sin(a*2.1+b*1.7), 1., floor)
    for a, b, c, e in ([(0, 0, w, d)] if not well else [(0, 0, w, well[1]), (0, well[3], w, d), (0, well[1], well[0], well[3]), (well[2], well[1], w, well[3])]):
        if c-a > .05 and e-b > .05: m.solid(((a+c)/2, (b+e)/2, -.15), (c-a, e-b, .3))
    if finish == 'brick' and ceiling:
        for k, (at, yaw, L) in S.items():
            if k not in open_: m.add(dentils(Mesh(), L, h-.60, H_.get(k, ()), seed+ord(k)), (*at, 0), yaw)
    if ceiling: beams(m, w, d, h, step, seed, clear=[(v['x'] if (k in 'n') else (w-v['x']), v['w']/2) for k in 'ns' for v in H_.get(k, ())]+list(avoid) if w >= d else avoid)
    from lite import weather
    import dataclasses
    return weather.apply(m, dataclasses.replace(T.CLIMATE, damp=.9, foot=.5, runs=.35), KINDS, foot=0., indoors=True)


def frame(d, h, w=.22, seed=0, col=.56, reach=1.05, drop=1.15):
    """An oak frame across a room, wall to wall along y at x = 0: a post on a stone at each wall, the tie on them, a straight brace in each angle, pegged."""
    m = Mesh(); g = rnd(seed, 341)
    for k, (y, s) in enumerate(((w/2+.05, 1), (d-w/2-.05, -1))):
        block(m, (0, y, 0), (w+.14, w+.16, .40), arris=.045, seed=seed+k, skip='b', jag=.008, col=.96*WARM); block(m, (0, y, .40), (w+.07, w+.08, .07), arris=.025, seed=seed+k+4, skip='', col=WARM); craft.member(m, (0, y, .46), (0, y, h-.50), w, w, W, f'beam{k}', seed=seed+k, col=col*1.1, up=(0, 1, 0)); m.solid((0, y, h/2), (w+.1, w+.12, h))
        p, q = np.array([0, y+s*w*.42, h-.50-drop]), np.array([0, y+s*(w*.42+reach), h-.47]); mid_ = (p+q)/2+np.array([0, -s*.13, .13]); craft.bent(m, [p*(1-t)**2+2*mid_*t*(1-t)+q*t*t for t in np.linspace(0, 1, 7)], w*.62, w*.74, W, 'beam1', up=(1, 0, 0), arris=.022, seed=seed+k+2, col=col)
        for e in (p+(q-p)*.07, p+(q-p)*.92): [craft.turned(m, e+[sx*w*.30, 0, 0], (sx, 0, 0), [(0, .016), (.018, .014), (.022, .002)], W, 'beam0', 6, .9) for sx in (-1, 1)]
    craft.member(m, (0, -.08, h-.35), (0, d+.08, h-.35), w*1.15, .30, W, 'beam0', seed=seed+7, col=col); return m


def passage(long=4.5, w=1.9, spring=1.75, seed=0, ribs=1.5, end='window'):
    """A vaulted way in the thickness of a fort: walls of stone to the spring, a barrel of brick over it, a rib on piers at every `ribs` metres, flags underfoot. It runs along x from 0, its middle is y = 0; its near end
    is open, for an arch in any wall; end: 'window' (barred, lit), 'niche', or None when it goes on."""
    m = Mesh(); g = rnd(seed, 351); r = w/2; top = spring+r; n = 12
    for s in (-1, 1): q = wall(long, spring+.02, .3, (), 'stone', seed=seed+s+2, foot=-.1, inner=False, clip=False); m.add(q, (0, r, 0) if s > 0 else (long, -r, 0), 0 if s > 0 else math.pi)
    v = Mesh(); A = np.linspace(0, math.pi, n+1); X = np.linspace(0, long, max(2, round(long/1.4))+1)
    for a, b in zip(A, A[1:]):
        for x0, x1 in zip(X, X[1:]): T.facing(v, 'iwbrick', [(x0, r*math.cos(a), spring+r*math.sin(a)), (x1, r*math.cos(a), spring+r*math.sin(a)), (x1, r*math.cos(b), spring+r*math.sin(b)), (x0, r*math.cos(b), spring+r*math.sin(b))], (0, -math.cos((a+b)/2), -math.sin((a+b)/2)), [(x0/BAY, a*r/BAY), (x1/BAY, a*r/BAY), (x1/BAY, b*r/BAY), (x0/BAY, b*r/BAY)], .9)
    faced(v, lambda P: (P[:, 0], np.arctan2(P[:, 2]-spring, P[:, 1])*r, r-np.hypot(P[:, 1], P[:, 2]-spring)), lambda s_, z_, d_: np.column_stack((s_, np.cos(np.asarray(z_)/r)*(r-np.asarray(d_)), spring+np.sin(np.asarray(z_)/r)*(r-np.asarray(d_)))), seed+5, tol=.03, brick=True); m.add(v)
    for k, x in enumerate(np.arange(.35, long-.1, ribs)):
        for s in (-1, 1):
            z = 0.
            while z < spring-.16: h = min(g.uniform(.26, .40), spring-.14-z); h = spring-.14-z if spring-.14-z-h < .14 else h; block(m, (x, s*(r-.07), z), (.34, .26, h-.006), arris=.035, jag=.006, seed=int(g.integers(999)), skip='', col=np.array(TONES[int(g.integers(5))][0])*g.uniform(.82, 1.06)); z += h
            block(m, (x, s*(r-.10), spring-.14), (.44, .36, .14), arris=.035, seed=k, skip='', col=WARM); m.solid((x, s*(r-.08), spring/2), (.34, .24, spring))
        for f in (-1, 1):
            q = Mesh(); N_ = 15; V = np.linspace(0, math.pi, N_+1); [voussoir(q, (0, spring), (r-.16, r-.16), v0+.006, v1-.006, .17, 0., 1, .165, np.array(TONES[int(g.integers(5))][0])*g.uniform(.84, 1.08), g.uniform(0, 1), back=.0) for v0, v1 in zip(V, V[1:])]; m.add(q, (x, 0, 0), f*math.pi/2)
    flagged(m, [(-.05, -r), (long, -r), (long, r), (-.05, r)], 0., None, .86); m.solid((long/2, 0, -.15), (long+.1, w, .3))
    if end:
        q = wall(w+.1, top+.1, .3, [hole(w/2+.05, 'window', 1.15, .8, 1.2, lit=.9) if end == 'window' else hole(w/2+.05, 'niche', .95, .8, 1.15, glass=False)], 'stone', seed=seed+9, foot=-.1, inner=False, clip=False); m.add(q, (long, r+.05, 0), -math.pi/2)
    return m


def boarded(m, w, d, well, seed, lay='x'):
    """Old oak boards laid along x, rubbed pale where people walk, each its own width."""
    g = rnd(seed, 311); y = 0.
    while y < d-.02:
        b = min(g.uniform(.17, .36), d-y); b = d-y if d-y-b < .12 else b; cuts = [0., w]
        if well and well[1]-b*.5 < y+b/2 < well[3]+b*.5: cuts = [0., well[0], None, well[2], w]
        x = [c for c in cuts if c is not None]; runs = [(x[0], x[1])]+([(x[2], x[3])] if len(x) == 4 else [])
        for a, c in runs:
            if c-a < .1: continue
            n = max(1, round((c-a)/g.uniform(2.4, 4.2))); E_ = np.linspace(a, c, n+1)+np.r_[0, g.uniform(-.4, .4, n-1), 0] if n > 1 else np.array([a, c])
            for p, q in zip(E_, E_[1:]):
                lift = g.uniform(-.005, .004)+(.007 if g.random() < .07 else 0); k_ = g.uniform(.52, 1.0)*np.array([1., g.uniform(.94, 1.), g.uniform(.84, .98)]); tip = g.uniform(-.004, .004); craft.member(m, (p+.004, y+b/2, -.03+lift-tip), (q-.004, y+b/2, -.03+lift+tip), b-.012, .06, W, f'board{int(g.integers(4))}', seed=int(g.integers(999)), col=k_, up=(0, 0, 1), arris=.007)
                for xe in (p+.07, q-.07):                                  # nailed to the joist at each end, and worn round the nails
                    for ye in (.26, .74): craft.turned(m, (xe, y+b*ye, lift-.001), (0, 0, 1), [(0, .012), (.003, .010), (.005, .003)], I, 'worn', 6, .55)
        y += b
    m.quad('iwearth', (0, 0, -.07), (w, 0, -.07), (w, d, -.07), (0, d, -.07), None, .08) if not well else None


def beams(m, w, d, h, step=1.05, seed=0, tie=True, clear=()):
    """A ceiling: boards on joists across the short way, two great ties under them on stone corbels."""
    g = rnd(seed, 321); long_x = w >= d; L, D = (w, d) if long_x else (d, w); V = lambda a, b, z: (a, b, z) if long_x else (b, a, z); n = max(2, round(L/step))
    for i in range(n): a = (i+.5)*L/n; craft.member(m, V(a, -.1, h-.11), V(a, D+.1, h-.11), .15, .20, W, f'beam{i % 2}', seed=i, col=g.uniform(.52, .68))
    for k in range(max(1, round(L/4.2))+1):
        a = L*k/max(1, round(L/4.2)); a = next((a+s for s in sorted(np.arange(-1.5, 1.51, .1), key=abs) if .5 < a+s < L-.5 and all(abs(a+s-x) > hw+.52 for x, hw in clear)), a) if .5 < a < L-.5 else a          # its knees come down clear of every window and door
        if .5 < a < L-.5: craft.member(m, V(a, -.1, h-.36), V(a, D+.1, h-.36), .28, .32, W, 'beam0', seed=k+9, col=.60, arris=.034); [craft.turned(m, V(a+s_*.14, t_, h-.36), V(s_, 0, 0), [(0, .020), (.014, .018), (.020, .006)], W, 'beam1', 7, .8) for s_ in (-1, 1) for t_ in (.95, 1.08, D-.95, D-1.08)]; [brace(m, V(a, b, h-1.42), V(0, o_, 0), .92, .96, .17, seed=k*2+(b > 1), col=.60) for b, o_ in ((.0, 1), (D, -1))]
    y = 0.
    while y < D-.02:
        b = min(g.uniform(.24, .34), D-y); v0, v1 = W.v(f'board{int(g.integers(4))}', 0), 0; r = f'board{int(g.integers(4))}'; u = g.uniform(0, 1); Q = [V(0, y, h), V(L, y, h), V(L, y+b-.012, h), V(0, y+b-.012, h)]; T.facing(m, 'iwwood', Q, (0, 0, -1), [(u, W.v(r, 0)), (u+L/2, W.v(r, 0)), (u+L/2, W.v(r, 1)), (u, W.v(r, 1))], g.uniform(.66, .98)); T.facing(m, 'iwearth', [V(0, y+b-.014, h-.001), V(L, y+b-.014, h-.001), V(L, y+b+.002, h-.001), V(0, y+b+.002, h-.001)], (0, 0, -1), None, .04); y += b          # boards one sees, and the dark line between two
    T.facing(m, 'iwearth', [(0, 0, h+.02), (w, 0, h+.02), (w, d, h+.02), (0, d, h+.02)], (0, 0, -1), None, .05); m.solid((w/2, d/2, h+.1), (w, d, .2))


def fireplace(w=1.5, high=3.4, seed=0, hood='stone', kettle=True, id='hearth', grand=False):
    """A hearth built out from a wall behind it (y = 0), to -y: jambs of stone, a lintel with a shelf, a hood that draws in to the ceiling at `high`, its back black, a fire kept in it. Returns (mesh, the fire's row)."""
    from lite import hearth
    from looks import E
    m = Mesh(); g = rnd(seed, 331); o = .62; a = w/2; lin = 1.28
    for q in (-1, 1):
        z = 0.; j = 0
        while z < lin-.05: hh = min(g.uniform(.28, .40), lin-z); hh = lin-z if lin-z-hh < .16 else hh; block(m, (q*(a+.17), -o/2, z), (.36+.05*(j % 2), o+.06*(j % 2), hh-.008), arris=.035, jag=.01, seed=int(g.integers(99)), skip='', col=g.uniform(.78, 1.06)*WARM); z += hh; j += 1
        m.solid((q*(a+.17), -o/2, .7), (.38, o, 1.4)); joinery.bracket(m, (q*(a+.17), -o+.02, lin+.02), (0, -1, 0), craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone'), .26, .46, thick=.20, kind='scroll')
    rise = min(.40, a*.55); sp = lin-.02-rise; nv = 11; VV = np.linspace(0, math.pi, nv+1)          # its mouth is arched: wedges, and a flat field of stone to the shelf
    for i, (v0, v1) in enumerate(zip(VV, VV[1:])): voussoir(m, (0, sp), (a, rise), v0+.007, v1-.007, .27+g.uniform(-.01, .02)+.07*(i == nv//2), -o, 1, .05+g.uniform(0, .02)+.03*(i == nv//2), g.uniform(.80, 1.06)*WARM, g.uniform(0, 1), back=o-.05)
    for q in (-1, 1):
        arc = [(q*(a+.20)*math.cos(v), sp+(rise+.20)*math.sin(v)) for v in np.linspace(0, math.pi/2, 7)]; T.facing(m, 'iwdress', [(q*(a+.34), -o+.02, sp), *[(px, -o+.02, pz) for px, pz in arc], (0, -o+.02, lin+.40), (q*(a+.34), -o+.02, lin+.40)], (0, -1, 0), None, .84)
        T.facing(m, 'iwdress', [(q*(a+.34), -o+.02, lin-.1), (q*(a+.34), 0, lin-.1), (q*(a+.34), 0, lin+.40), (q*(a+.34), -o+.02, lin+.40)], (q, 0, 0), None, .8)
    block(m, (0, -o/2-.10, lin+.38), (w+1.06, o+.30, .10), arris=.035, seed=7, skip=''); block(m, (0, -.62, -.06), (w+1.3, 1.2, .12), arris=.04, seed=8, skip='b', jag=.01, col=.9)
    soot = lambda z: np.array([.42, .38, .34])*(.75+.25*min(1, z)); m.quad('iwbrick', (-a, -.02, .0), (a, -.02, .0), (a, -.02, lin), (-a, -.02, lin), None, np.array([.34, .30, .28])); [T.facing(m, 'iwbrick', [(q*a, -o, 0), (q*a, 0, 0), (q*a, 0, lin), (q*a, -o, lin)], (-q, 0, 0), None, np.array([.44, .38, .34])) for q in (-1, 1)]
    hoodmould(m, (0, sp), (a, rise), .30, -o, 1, g, n=19); knotwork(m, (0, sp), (a, rise), .28, -o, 1, seed)
    for i in range(max(7, round((w+1.0)/.20))): n_ = max(7, round((w+1.0)/.20)); block(m, ((i-(n_-1)/2)*(w+.96)/n_, -o-.115, lin+.285), (.095, .13, .095), arris=.014, seed=i % 5, skip='', col=.98*WARM)          # teeth under the shelf
    roundel(m, (0, -o*.80-.03, lin+.48+(high-lin-.48)*.30), (0, -1, .12), min(.34, a*.46), g)
    zm = lin+.48+(high-lin-.48)*.62; km = (zm-(lin+.48))/(high-lin-.48); wm, dm = (a+.38)*(1-.50*km**.75), (o+.02)*(1-.50*km**.8); block(m, (0, -dm/2-.03, zm), (2*wm+.20, dm+.14, .085), arris=.030, seed=31, skip='', jag=.006, col=1.02*WARM); nt = max(4, round((2*wm+.1)/.19)); [block(m, ((i-(nt-1)/2)*(2*wm+.08)/nt, -dm-.045, zm-.09), (.085, .10, .088), arris=.014, seed=i % 5, skip='', col=.96*WARM) for i in range(nt)]
    for i, (k_, L_) in enumerate((('poker', .92), ('shovel', .86), ('tongs', .88))):          # the irons, stood against the jamb
        x = a+.42+.07*i; p0, p1 = np.array([x, -.34+.03*i, .012]), np.array([x+.02, -.05, L_]); rod(m, p0+(p1-p0)*(.16 if k_ == 'shovel' else 0), p1, .009); craft.turned(m, p1, p1-p0, [(0, .010), (.02, .022), (.05, .014), (.07, .004)], B, 'worn', 7)
        if k_ == 'shovel': craft.member(m, p0, p0+(p1-p0)*.20, .12, .010, I, 'plate', arris=.002)
        if k_ == 'tongs': rod(m, p0+[.035, 0, 0], p0+(p1-p0)*.72, .007)
    if kettle: q_ = np.array([-.02, -.30, .58]); craft.turned(m, q_, (0, 0, 1), [(0, .05), (.012, .11), (.07, .165), (.15, .18), (.23, .158), (.25, .172), (.262, .168), (.25, .145), (.10, .15)], I, 'plate', 16, .62); craft.bent(m, [q_+[.170*math.cos(v), 0, .235+.20*math.sin(v)] for v in np.linspace(0, math.pi, 9)], .020, .014, I, 'bar', up=(0, 1, 0), arris=.003); craft.chain(m, [q_+[0, 0, z_] for z_ in np.linspace(.43, .78, 5)], I, 'bar', .09, .011)
    z0, z1 = lin+.48, high; mt = FINISH[hood]; K = np.linspace(0, 1, 6); wd = (a+.38)*(1-.50*K**.75); dp = (o+.02)*(1-.50*K**.8); zz = z0+(z1-z0)*K; k_ = 4. if mt in ('iwrose', 'iwlime') else BAY
    if mt in ('iwstone', 'iwbrick'):                                        # courses of stone drawing in to the ceiling
        k9 = np.linspace(0, 1, 11); wq = (a+.38)*(1-.50*k9**.75); dq = (o+.02)*(1-.50*k9**.8); zq = z0+(z1-z0)*k9; fi = lambda z: np.interp(z, zq, dq); fw = lambda z: np.interp(z, zq, wq); hd = Mesh()          # one sweep from the shelf to the ceiling, every stone cut to it, a moulded rib up each corner
        for i in range(10): hd.quad('iwstone', (-wq[i], -dq[i], zq[i]), (wq[i], -dq[i], zq[i]), (wq[i+1], -dq[i+1], zq[i+1]), (-wq[i+1], -dq[i+1], zq[i+1]), None, .9)
        faced(hd, lambda P: (P[:, 0], P[:, 2], -P[:, 1]-fi(P[:, 2])), lambda s, z, d: np.column_stack((s, -fi(z)-np.asarray(d), z)), seed+41, high=(.24, .32), long=(.34, .66), proud=(.008, .022)); m.add(hd)
        for q in (-1, 1):
            hs = Mesh(); [T.facing(hs, 'iwstone', [(q*wq[i], -dq[i], zq[i]), (q*wq[i], 0, zq[i]), (q*wq[i+1], 0, zq[i+1]), (q*wq[i+1], -dq[i+1], zq[i+1])], (q, 0, .1), None, .85) for i in range(10)]
            faced(hs, lambda P: (-P[:, 1], P[:, 2], q*P[:, 0]-fw(P[:, 2])), lambda s, z, d: np.column_stack((q*(fw(z)+np.asarray(d)), -np.asarray(s), z)), seed+43+q, high=(.24, .32), long=(.26, .5), proud=(.008, .022)); m.add(hs)
            craft.bent(m, [(q*(wq[i]-.045), -dq[i]+.045, zq[i]) for i in range(11)], .17, .17, craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone'), 'beam0', up=(q, -1, 0), arris=.045, seed=seed+q, col=1.0*WARM)
    for i in range(5):
        c = .70+.06*i; m.solid((0, -dp[i]/2, (zz[i]+zz[i+1])/2), (2*wd[i], dp[i], zz[i+1]-zz[i]))
        if mt in ('iwstone', 'iwbrick'): continue
        T.facing(m, mt, [(-wd[i], -dp[i], zz[i]), (wd[i], -dp[i], zz[i]), (wd[i+1], -dp[i+1], zz[i+1]), (-wd[i+1], -dp[i+1], zz[i+1])], (0, -1, .2), [(-wd[i]/k_, zz[i]/k_), (wd[i]/k_, zz[i]/k_), (wd[i+1]/k_, zz[i+1]/k_), (-wd[i+1]/k_, zz[i+1]/k_)], c)
        for q in (-1, 1): T.facing(m, mt, [(q*wd[i], -dp[i], zz[i]), (q*wd[i], 0, zz[i]), (q*wd[i+1], 0, zz[i+1]), (q*wd[i+1], -dp[i+1], zz[i+1])], (q, 0, .2), [(0, zz[i]/k_), (dp[i]/k_, zz[i]/k_), (dp[i+1]/k_, zz[i+1]/k_), (0, zz[i+1]/k_)], c*.9)
    for q in (-1, 1):                                                       # the hood's corners in stone, so that it has an edge
        z = z0
        for j in range(5 if mt not in ('iwstone', 'iwbrick') else 0):
            (xa, ya), (xb, yb) = (wd[j], dp[j]), (wd[j+1], dp[j+1]); craft.member(m, (q*(xa-.07), -ya+.07, zz[j]+.004), (q*(xb-.07), -yb+.07, zz[j+1]-.004), .19, .19, craft.Stock('iwdress', {k: (0., .5) for k in W.rows}, BAY, 'stone'), 'beam0', arris=.03, seed=j+3*q, col=g.uniform(.82, .98))
    for k_i, (zq, ww) in enumerate(((z0, .07), (z0+(z1-z0)*.46, .035), (z1-.16, .09))[::1 if mt not in ('iwstone', 'iwbrick') else 2]): tt = (zq-z0)/(z1-z0); xw, yw = np.interp(tt, K, wd), np.interp(tt, K, dp); block(m, (0, -yw/2-ww/2+.01, zq), (2*xw+2*ww, yw+ww, .13 if k_i != 1 else .10), arris=.03, seed=k_i+20, skip='', jag=.006, col=.96)        # a moulding at its foot, its waist and its head ties the hood together
    row = hearth.fire(m, (0, -.34, .06), min(.52, a*.62), E, W, id=id, logs=4, seed=seed); [(craft.turned(m, (x, -.60, .05), (0, 0, 1), [(0, .030), (.03, .034), (.05, .018), (.13, .016), (.16, .030), (.18, .032), (.20, .018), (.30, .016), (.33, .028), (.36, .042), (.40, .046), (.44, .036), (.47, .012)], I, 'worn', 10, .9), craft.bent(m, [(x-.13, -.60, .0), (x-.09, -.60, .055), (x, -.60, .075), (x+.09, -.60, .055), (x+.13, -.60, .0)], .034, .030, I, 'bar', up=(0, 1, 0), arris=.006), craft.member(m, (x, -.60, .10), (x, -.12, .10), .034, .040, I, 'bar', arris=.005)) for x in (-a*.62, a*.62)]; m.beam('iwmetal', (-.55, -.62, .20), (.55, -.62, .20), .035, .035, uvrow=(I.v('bar', 0), I.v('bar', 1)))
    if kettle: hearth.crane(m, (-a+.17, -.10, .05), I, high=1.05, reach=min(.62, a*.8)); m.solid((0, -.3, .1), (w, .6, .2))
    return m, row


def paving(line, wide=2.6, seed=0, height=lambda x, y: 0., lost=.16, kerb=True, sunk=.05, bed=False):
    """An old paved road along a line of points: set stones of unlike size in rough rows with a kerb, some tipped, some gone to mud. height(x, y): the ground."""
    m = Mesh(); g = rnd(seed, 341); L_ = [np.array(p, float) for p in line]
    for a, b in zip(L_, L_[1:]):
        L = float(np.linalg.norm(b-a)); u = (b-a)/L; o = np.array([-u[1], u[0]]); y0 = math.atan2(u[1], u[0]); s = 0.
        for e in (np.arange(0, L, .6) if bed else ()): R_ = [a+u*t_+o*q_*(wide/2+.42) for t_, q_ in ((e, -1), (min(e+.6, L), -1), (min(e+.6, L), 1), (e, 1))]; T.facing(m, 'iwearth', [(*p, height(*p)+.012) for p in R_], (0, 0, 1), [tuple(p/BAY) for p in R_], .62)          # the trodden bed it lies in
        while s < L:
            r = g.uniform(.46, .78); q = -wide/2
            while q < wide/2-.1:
                w = min(g.uniform(.45, .95), wide/2-q); w = wide/2-q if wide/2-q-w < .2 else w; p = a+u*(s+r/2)+o*(q+w/2); z = height(*p); edge = abs(q+w/2)/(wide/2)
                if g.random() > lost*(1+edge): h = g.uniform(.02, .07); block(m, (*p, z-.16-sunk+h), (r-.03-g.uniform(0, .03), w-.03-g.uniform(0, .03), .20), yaw=y0+g.uniform(-.05, .05), arris=.05, jag=.03, seed=int(g.integers(999)), skip='b', col=g.uniform(.66, 1.02)*WARM)
                q += w
            if kerb:
                for f in (-1, 1): p = a+u*(s+r/2)+o*f*(wide/2+.13); g.random() > .14 and block(m, (*p, height(*p)-.18), (r-.02, .22, .30+g.uniform(-.02, .03)), yaw=y0+g.uniform(-.03, .03), arris=.045, jag=.02, seed=int(g.integers(999)), skip='b', col=g.uniform(.72, 1.0)*WARM)
            s += r
    return m


def rail(pts, high=.98, seed=0, every=1.0):
    """An iron rail round an edge: bars with knobs, a flat rail and a middle bar."""
    m = Mesh(); v = (I.v('bar', 0), I.v('bar', 1))
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = max(1, round(L/every))
        for i in range(n+1): p = a+(b-a)*i/n; m.beam('iwmetal', p, p+[0, 0, high], .036, .036, uvrow=v); craft.turned(m, p+[0, 0, high], (0, 0, 1), [(0, .024), (.03, .042), (.07, .030), (.10, .008)], I, 'worn', 6)
        m.beam('iwmetal', a+[0, 0, high-.02], b+[0, 0, high-.02], .05, .025, uvrow=v); m.beam('iwmetal', a+[0, 0, high*.5], b+[0, 0, high*.5], .024, .024, uvrow=v); m.solid((a+b)/2+[0, 0, high/2], (L, .08, high), math.atan2(b[1]-a[1], b[0]-a[0]))
    return m
