"""What goods lie on is solid where it is drawn: a niche's shelves, a sill, a plinth's ledge, a tray, a basket, a rack.

    boxes, hulls = shelved(tris, boxes, hulls)      one box over a whole niche becomes its back, sides, foot, head and each board
    fallen(tris, boxes, hulls)                      the tops goods could lie on that nothing solid carries: [(height, plan)]

A game holds a loose thing up by what is solid and draws it on what is drawn. One box over a recess with shelves in it pushes the
goods out of the wall; a tray with nothing solid lets them through. nif.write calls both for each piece `carries` picks by its
name (or q['goods'] = True / False), and stops at one that still drops its goods. Only the solids change, never the drawn faces.

A top is a level drawn patch at least WIDE across with CLEAR over it. Metres; boxes as nif.py takes them.
Skyrim makes its own the same way: each board of CommonShelf04 is solid by itself, 96% of its drawn tops within 3 cm. A solid that is no upright
box is left as it is. A turned box is worked in its own frame.
"""
import re
import numpy as np

CLEAR, WIDE, AREA, HIGH = .15, .12, .02, 2.3   # m over a top, m across it, m2 of it, m: over that nobody lays or takes anything
SKIN = .03                                     # m a solid top may stand off the drawn one
PITCH, BOARD, THIN = .02, .04, .03             # m: the grid, how thick a board is made, the thinnest slab worth a solid
GOODS = re.compile(r'(?i)niche|window|(?<!f)light(?!er|house)|shel(f|ves)|sill|(?<!s)ledge|plinth|tray|basket|hangboard|cupboard|rack(?!et)|dresser|counter|table|desk|bench|stand(?!ard)|crate|stall|pier(?!ce)|banker|offering|altar|bin(?![a-z])|cart(?![a-z])|slab(?![a-z])')
NEVER = re.compile(r'(?i)stair|step|ramp|rock|cliff|roof|floor|terrace|street|road|deck|vault|lod')


def carries(q):
    name = str(q.get('name') or q['path']).replace('\\', '/').rsplit('/', 1)[-1]
    return bool(q['goods']) if 'goods' in q else bool(GOODS.search(name)) and not NEVER.search(name) and not q.get('far')


def _over(T, X):
    """[n points, k triangles] heights where an upright line through each point meets each triangle, nan where it does not."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); k = np.abs(d) > 1e-9; a, b, c, d = a[k], b[k], c[k], d[k]
    x, y = X[:, :1]-a[:, 0], X[:, 1:2]-a[:, 1]; u = (x*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*y)/d; v = ((b[:, 0]-a[:, 0])*y-x*(b[:, 1]-a[:, 1]))/d
    return np.where((u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6), a[:, 2]+u*(b[:, 2]-a[:, 2])+v*(c[:, 2]-a[:, 2]), np.nan)


def _reached(T, P):
    """Points a hand gets to from the side: a level line to the front, back, left or right leaves the piece unhindered."""
    out = np.zeros(len(P), bool)
    for a, b in ((0, 1), (1, 0)):                                         # along axis a, met in the plane of axis b and the height
        Q = T[:, :, [b, 2, a]]; step = max(1, 4000000//max(1, len(T)))
        for i in range(0, len(P), step): H = _over(Q, P[i:i+step][:, [b, 2]]); at = P[i:i+step, a, None]; out[i:i+step] |= ~(H > at).any(1) | ~(H < at).any(1)
    return out


def _rects(M, most=6):
    """A mask as few rectangles of cells: the whole of it where it nearly fills its own, else the largest first."""
    i, j = np.nonzero(M); w = (i.min(), i.max()+1, j.min(), j.max()+1)
    if M.sum() >= .7*(w[1]-w[0])*(w[3]-w[2]): return [w]
    M, out, all_ = M.copy(), [], M.sum()
    while len(out) < most and M.sum() > .08*all_:
        best = (0,); H = np.zeros(M.shape[1], int)
        for r in range(M.shape[0]):
            H = (H+1)*M[r]; st = []
            for c in range(len(H)+1):
                h, s = (H[c] if c < len(H) else 0), c
                while st and st[-1][1] >= h:
                    s, g = st.pop()
                    if g*(c-s) > best[0]: best = (g*(c-s), r-g+1, r+1, s, c)
                st.append((s, h))
        if not best[0]: break
        _, a, b, c, d = best; M[a:b, c:d] = False
        if min(b-a, d-c)*PITCH >= WIDE: out.append((a, b, c, d))
    return out


def tops(tris):
    """[(x0, x1, y0, y1, z, height clear over it)] of the drawn tops goods can lie on."""
    from scipy.ndimage import label
    T = np.asarray(tris, float).reshape(-1, 3, 3); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); s = np.maximum(np.linalg.norm(n, axis=1), 1e-12); up = n[:, 2] > .97*s; L = T[up]
    if not len(L): return []
    lo = L[:, :, :2].min((0, 1)); hi = L[:, :, :2].max((0, 1)); nx, ny = np.maximum(1, np.ceil((hi-lo)/PITCH-1e-6)).astype(int)
    if nx*ny > 250000: raise ValueError(f'{hi[0]-lo[0]:.1f} by {hi[1]-lo[1]:.1f} m is a building, not a piece goods lie on')
    X = np.stack(np.meshgrid(lo[0]+(np.arange(nx)+.5)*PITCH, lo[1]+(np.arange(ny)+.5)*PITCH, indexing='ij'), -1).reshape(-1, 2); step = max(1, 4000000//max(1, len(T)))
    lie, room = [], []                                                    # per point: its level faces' heights, and the clear height over each
    for i in range(0, len(X), step):
        A, B = _over(L, X[i:i+step]), np.sort(_over(T, X[i:i+step]), 1)
        for a, b in zip(A, B): a = np.unique(np.round(a[np.isfinite(a)], 3)); b = b[np.isfinite(b)]; lie.append(a); room.append([min((v for v in b if v > z+.012), default=np.inf)-z for z in a])
    left = sorted({z for a, r in zip(lie, room) for z, h in zip(a, r) if h >= CLEAR and z <= HIGH}); out = []
    while left:
        z = left[0]; band = [v for v in left if v <= z+SKIN]; left = [v for v in left if v > z+SKIN]; Z = np.full(len(X), np.nan); R = np.zeros(len(X))
        for p, (a, r) in enumerate(zip(lie, room)):
            for v, h in zip(a, r):
                if h >= CLEAR and band[0] <= v <= band[-1]: Z[p], R[p] = v, h
        k = np.flatnonzero(np.isfinite(Z) & np.isfinite(R))               # a face shut inside the piece is no top; one open to the sky is
        if len(k): Z[k[~_reached(T, np.column_stack((X[k], Z[k]+.05)))]] = np.nan
        M, k = label(np.isfinite(Z).reshape(nx, ny))
        for c in range(1, k+1):
            if (M == c).sum()*PITCH**2 < AREA: continue
            for i, j, l, m in _rects(M == c):
                if min(j-i, m-l)*PITCH < WIDE: continue
                S = np.zeros((nx, ny), bool); S[i:j, l:m] = True; S &= M == c; q = S.ravel()
                out.append((float(lo[0]+i*PITCH), float(min(hi[0], lo[0]+j*PITCH)), float(lo[1]+l*PITCH), float(min(hi[1], lo[1]+m*PITCH)), float(np.nanmedian(Z[q])), float(np.sort(R[q])[int(S.sum()*.1)])))
    return out


def _upright(h):
    """A convex solid as the upright box it is, or None."""
    P = np.asarray(h, float); z = P[:, 2]
    if len(P) != 8: return None
    b = P[np.abs(z-z.min()) < 1e-3]
    if len(b) != 4 or np.ptp(P[np.abs(z-z.max()) < 1e-3][:, 2]) > 1e-3 or (np.abs(z-z.max()) < 1e-3).sum() != 4: return None
    d = b[1:, :2]-b[0, :2]; n = np.linalg.norm(d, axis=1); o = np.argsort(n)
    if abs(d[o[0]] @ d[o[1]]) > 1e-3*max(n[o[0]]*n[o[1]], 1e-9)*10: return None
    c = P.mean(0); u = d[o[1]]/n[o[1]]; return [*c, n[o[1]], n[o[0]], np.ptp(z), float(np.arctan2(u[1], u[0]))]


def _spans(boxes, hulls, X):
    """Per point, the solid stretches [(foot, top)] of the upright line through it."""
    from scipy.spatial import ConvexHull
    out = [[] for _ in X]
    for x, y, z, w, d, h, a in boxes:
        c, s = np.cos(a), np.sin(a); q = X-[x, y]; k = (np.abs(q @ [c, s]) <= w/2+1e-6) & (np.abs(q @ [-s, c]) <= d/2+1e-6)
        for i in np.flatnonzero(k): out[i].append((z-h/2, z+h/2))
    for P in hulls:
        E = ConvexHull(np.asarray(P, float), qhull_options='QJ').equations; v = E[:, 2]; r = -(X @ E[:, :2].T+E[:, 3])
        with np.errstate(divide='ignore', invalid='ignore'): t = r/v
        a = np.where(v < -1e-9, t, -np.inf).max(1); b = np.where(v > 1e-9, t, np.inf).min(1); k = (a < b) & ~((np.abs(v) <= 1e-9) & (r < 0)).any(1)
        for i in np.flatnonzero(k): out[i].append((a[i], b[i]))
    return out


def held(top, boxes, hulls):
    """(share of a top something solid carries, share of it a solid stands over)."""
    x0, x1, y0, y1, z, h = top; X = np.stack(np.meshgrid(np.linspace(x0+.015, x1-.015, 9), np.linspace(y0+.015, y1-.015, 9), indexing='ij'), -1).reshape(-1, 2); S = _spans(boxes, hulls, X)
    over = [any(a < z+CLEAR-.02 and b > z+SKIN for a, b in s) for s in S]; under = [not o and any(abs(b-z) <= SKIN+1e-6 for _, b in s) for o, s in zip(over, S)]
    return float(np.mean(under)), float(np.mean(over))


def fallen(tris, boxes, hulls, share=.8):
    """The tops goods could lie on that nothing solid carries out to their edge: [(height, (x0, x1, y0, y1), carried, stood over)]."""
    return [(round(t[4], 3), tuple(round(v, 2) for v in t[:4]), round(u, 2), round(o, 2)) for t in tops(tris) for u, o in [held(t, boxes, hulls)] if u < share]


def _box(x0, x1, y0, y1, z0, z1): return [(x0+x1)/2, (y0+y1)/2, (z0+z1)/2, x1-x0, y1-y0, z1-z0, 0.]


def _meets(b, t):
    """The room over a top reaches into this box."""
    return min(min(t[1], b[1])-max(t[0], b[0]), min(t[3], b[3])-max(t[2], b[2])) > .03 and b[4] < t[4]+CLEAR-.02 and b[5] > t[4]+SKIN


def _alike(tops_):
    """Tops one over another or side by side between thin bars, together: shelves of one recess share its sides and its back."""
    out = []
    for t in sorted(tops_, key=lambda t: -(t[1]-t[0])*(t[3]-t[2])):
        for g in out:
            q = g[0]; i, j = min(t[1], q[1])-max(t[0], q[0]), min(t[3], q[3])-max(t[2], q[2])
            if min(i, j) > 0 and i*j > .5*(q[1]-q[0])*(q[3]-q[2]) or any(abs(t[4]-q[4]) <= CLEAR and max(t[0]-q[1], q[0]-t[1], t[2]-q[3], q[2]-t[3]) <= .15 for q in g): g.append(t); break
        else: out.append([t])
    return out


def _shut(T, tops_, parts):
    """A thin panel for each side of a recess that is drawn shut and has nothing solid left behind it."""
    u = [min(t[0] for t in tops_), max(t[1] for t in tops_), min(t[2] for t in tops_), max(t[3] for t in tops_)]; z0 = min(t[4] for t in tops_); z1 = max(t[4]+min(t[5], 1.) for t in tops_); out = []
    P = np.array([(u[0]+(u[1]-u[0])*a, u[2]+(u[3]-u[2])*b, t[4]+min(t[5], 1.)*c) for t in tops_ for a in (.25, .5, .75) for b in (.25, .5, .75) for c in (.35, .65)])
    for side in range(4):
        a, b, sign = side//2, 1-side//2, 1 if side % 2 else -1; H = (_over(T[:, :, [b, 2, a]], P[:, [b, 2]])-P[:, a, None])*sign; met = np.where(H > .01, H, np.inf).min(1, initial=np.inf); near = (u[side]-P[:, a])*sign
        if (met < near+.12).mean() < .6: continue
        q = list(u); q[side], q[side-sign] = u[side]+sign*THIN, u[side]
        if any(min(p[1], q[1])-max(p[0], q[0]) > .5*(q[1]-q[0]) and min(p[3], q[3])-max(p[2], q[2]) > .5*(q[3]-q[2]) and p[5]-p[4] > .9*(z1-z0) for p in parts): continue
        out.append((*q, z0, z1))
    return out


def _cut(b, tops_):
    """A box (x0, x1, y0, y1, z0, z1) less the room over each top in it: its sides, back and front, foot, boards and head."""
    x0, x1, y0, y1, z0, z1 = b; u0, u1 = min(t[0] for t in tops_), max(t[1] for t in tops_); v0, v1 = min(t[2] for t in tops_), max(t[3] for t in tops_)
    a0, a1, c0, c1 = max(x0, u0), min(x1, u1), max(y0, v0), min(y1, v1); at = z0; out = []
    if a0-x0 < THIN: a0 = x0
    if x1-a1 < THIN: a1 = x1
    if c0-y0 < THIN: c0 = y0
    if y1-c1 < THIN: c1 = y1
    out = [q for q in ((x0, a0, y0, y1, z0, z1), (a1, x1, y0, y1, z0, z1), (a0, a1, y0, c0, z0, z1), (a0, a1, c1, y1, z0, z1)) if q[1]-q[0] > 1e-6 and q[3]-q[2] > 1e-6]
    for t in sorted(tops_, key=lambda t: t[4]):
        if .01 <= t[4]-at <= .12: out.append((u0, u1, v0, v1, at, t[4]))   # a board, out to its drawn edge
        elif t[4]-at > .12: out.append((a0, a1, c0, c1, at, t[4]))
        at = max(at, t[4]+t[5])
    return out+[(a0, a1, c0, c1, at, z1)] if z1-at >= .01 else out


def shelved(tris, boxes, hulls=()):
    """The solids of a piece goods lie on, cured: (boxes, hulls)."""
    T = np.asarray(tris, float).reshape(-1, 3, 3); boxes = [list(map(float, b)) for b in boxes]; hulls = list(hulls); tt = tops(T); foot = T[:, :, 2].min()
    if not tt or all(held(t, boxes, hulls)[0] >= .8 for t in tt): return boxes, hulls
    if not boxes and not hulls and len(tt) == 1 and (hi := T.max((0, 1)))[2]-tt[0][4] > .1:   # a basket: its rim stands round what is in it
        lo = T.min((0, 1)); z = tt[0][4]; r = THIN; boxes = [_box(*q, z, hi[2]) for q in ((lo[0], lo[0]+r, lo[1], hi[1]), (hi[0]-r, hi[0], lo[1], hi[1]), (lo[0]+r, hi[0]-r, lo[1], lo[1]+r), (lo[0]+r, hi[0]-r, hi[1]-r, hi[1]))]
    boxes, hulls = boxes+[b for b in map(_upright, hulls) if b], [h for h in hulls if _upright(h) is None]; new = []
    for b in boxes:                                                       # the room over each top taken out of the box that fills it
        x, y, z, w, d, h, a = b; c, s = np.cos(a), np.sin(a); mine = []; R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
        square = min(abs(s), abs(c)) < .1                                    # a few degrees off is cut as it lies
        for t in (tt if square else tops((T-[x, y, 0]) @ R.T)):
            if square:
                q = (np.array([(i, j) for i in t[:2] for j in t[2:4]])-[x, y]) @ R[:2, :2].T; p = (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), t[4], t[5])
            else: p = t
            if _meets((-w/2, w/2, -d/2, d/2, z-h/2, z+h/2), p): mine.append(p)
        parts = [(-w/2, w/2, -d/2, d/2, z-h/2, z+h/2)]
        for g in _alike(mine):
            left = []
            for q in parts: k = [t for t in g if _meets(q, t)]; left += _cut(q, k) if k else [q]
            parts = left+_shut((T-[x, y, 0]) @ R.T, g, left)
        for q in parts: m = R[:2, :2].T @ [(q[0]+q[1])/2, (q[2]+q[3])/2]; new.append([x+m[0], y+m[1], (q[4]+q[5])/2, q[1]-q[0], q[3]-q[2], q[5]-q[4], a])
    for t in tt:                                                          # and a board where a top still has nothing, out to its front edge
        u, o = held(t, new, hulls)
        if u < .8 and o < .5:                                             # under a ramp or another tilted solid a board would do nothing
            new.append(_box(*t[:4], max(t[4]-BOARD, min(foot, t[4]-.015)), t[4]))
    return [[float(v) for v in b] for b in new], hulls
