"""Four faults no city may leave the kit with. Everything here is plain arrays in metres, so any kit's export can ask.

    from lite import walked
    faults = walked.check(placed, seeds)          # run it before the models are written; a line in it stops the export
    placed: rows of dict(name=, drawn=[n,3,3] triangles, solid=[m,3,3] triangles of the piece's own collision, stair=False)
            as they stand in the city, and earth=True for the game's own ground (or earth=[n,3,3], ground that
            is only looked at and carries nobody); seeds: [(x, y, z)] where people come out of doors and gates.

1. What a person walks on is solid. The walk floods from the seeds over the drawn surfaces, up and down steps of .45,
   where 1.85 is clear overhead. Under each walked point some collision has its top within a skin (10 cm) of what is drawn.
2. No bank where people walk. Drawn ground between a stair's pitch and a wall's (40 to 70 degrees), over 2.5 square metres
   a metre high and broader than a knocked edge, that rises from a walked point in plain sight is a wall or a stair that was never made.
3. No solid hangs where the air is drawn clear. Over each walked point, from the knee to the crown of the head, no collision
   stands more than a skin below the lowest thing drawn: a roof's block lower than its stones shuts the way under it.
4. No floor is there that nobody can see. From the walk, over the tops of the solids: something is drawn over every top a person can stand on,
   or no more than .45 under it, or the game's own ground lies there. A doorway whose sill is solid and was never drawn is a black slot across the way in; the walk over what
   is drawn ends there or goes round it, so none of the three above speaks of it. A solid's rim may stand out .4 from its stone,
   and is told of where a foot's breadth more is bare.

    python kits/core/lite/walked.py <city or draft folder>        # faults 1, 3 and 4 on the last export: its game files, where refs.jsonl puts them, walked from every
                                                  # standing point of spots.json and from in front of every door; then each room of it whose models are there
"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

U = 70.                                                # game units to a metre
STEP, UP, HEAD, SKIN, OVER = .5, .45, 1.85, .1, .25      # metres; OVER: how far a solid may stand above what is drawn
KNEE, ROOM, NARROW, DEEP = .5, .25, .4, .45                                             # m over the floor: lower than this a solid is a step or a sill; m over the head the walking mesh asks for; m a solid may stand out; m a foot may sink before it is a fall
FINE, ACROSS, LEAST, SLAT, OPEN = .1, 2., .15, .4, 3.                # m between the looks at a solid's top; m, the widest gap told from a rim by the floor beyond it; m2 worth a word; m, the widest gap between two boards; m under them where what they stand over is drawn
FEW, BANK, HIGH, NEAR, LEVEL, BROAD = 8, 2.5, 1., 1.2, .64, .15                 # points that make a piece walked; m2; m; m from the walk; up-turn of a floor; m: narrower is a stone's or a board's knocked edge


def boxes(hulls):
    """The kit's collision rows (middle, size, 3 x 3 turn) as triangles."""
    h = np.asarray(hulls, float).reshape(-1, 15); s = np.array([(i, j, k) for i in (-.5, .5) for j in (-.5, .5) for k in (-.5, .5)])
    p = np.einsum('nij,nkj->nki', h[:, 6:].reshape(-1, 3, 3), s[None]*h[:, None, 3:6])+h[:, None, :3]
    return p[:, [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]].reshape(-1, 3, 3)


TILES = ('fired', 'smoked')            # single tiles: roof where they slope, a floor where they lie level
ROOFS = ('rooftile', 'thatch')         # painted roof sheets: a slope nobody takes for ground (tiles laid one by one are too narrow to be a bank)


def parts(streams, leaves=('leafcards', 'moss', 'leaf')):
    """(material, triangles) rows as (drawn, how many of the last are roof): what stand() takes."""
    none = np.zeros((0, 3, 3), 'f4'); floor, roof = [none], [none]
    for m, t in streams:
        if m in leaves: continue
        t = plain(t); k = np.full(len(t), m in ROOFS) | (m in TILES) & (_up(t)[0] < .95); floor.append(t[~k]); roof.append(t[k])
    return np.concatenate(floor+roof), sum(map(len, roof))


def _scene(tris):
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    s = EmbreeScene(); TriangleMesh(s, np.ascontiguousarray(tris, 'f4')); return s


def _drop(scene, P, reach):
    """Distance to the first thing below each point (inf where none within reach) and the triangle met."""
    if not len(P): return np.zeros(0), np.zeros(0, int)
    q = scene.run(np.ascontiguousarray(P, 'f4'), np.tile(np.array([0, 0, -1], 'f4'), (len(P), 1)), output=1)
    ok = (q['geomID'] >= 0) & (q['tfar'] <= reach); return np.where(ok, q['tfar'], np.inf), np.where(ok, q['primID'].astype(int), -1)


def _up(T): n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1); return n[:, 2]/np.maximum(a, 1e-12), a/2


def plain(T, least=6e-4):
    """A piece without its crumbs (triangles under 6 square cm): mouldings and joints by the million that no foot can tell.
    A whole city fits in memory once every piece has gone through this; call it on the piece, before it is placed."""
    T = np.asarray(T, 'f4').reshape(-1, 3, 3); return T[_up(T)[1] > least]


def walk(T, seeds, step=STEP, shut=None, stands=None, wall=None, within=1.5):
    """The points of the surfaces T that a person reaches from the seeds: (points, triangle under each). `stands(points)` says
    which of them a body fits on; no step goes through T, nor through the scene `wall`;
    `within` is how far from a seed the walk may begin."""
    scene = _scene(T); up, _ = _up(T); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    gx, gy = [np.arange(np.floor(a/step), np.ceil(b/step)+1) for a, b in zip(lo[:2], hi[:2])]
    I, J = [v.ravel().astype(int) for v in np.meshgrid(gx, gy, indexing='ij')]; z = np.full(len(I), hi[2]+1.); live = np.arange(len(I)); rows = []; tris = []
    for _ in range(60):                                                              # every surface under each grid point, from the top down
        d, t = _drop(scene, np.column_stack((I[live]*step+.0137, J[live]*step+.0091, z[live])), 1e4); k = t >= 0; live, d, t = live[k], d[k], t[k]
        if not len(live): break
        top = z[live]-d; rows.append(np.column_stack((live, top))); tris.append(t); z[live] = top-.02
    at, h, t = np.concatenate([r[:, 0] for r in rows]).astype(int), np.concatenate([r[:, 1] for r in rows]), np.concatenate(tris)
    if shut is not None: k = ~shut[t]; at, h, t = at[k], h[k], t[k]                  # a step over a balustrade onto the tiles is no walk
    o = np.lexsort((h, at)); at, h, t = at[o], h[o], t[o]; clear = np.full(len(at), np.inf); same = at[1:] == at[:-1]; clear[:-1][same] = (h[1:]-h[:-1])[same]
    # a tile's edge or a flag on its bed is one floor: only what hangs well over it takes the headroom
    floor = np.abs(up[t]) > LEVEL
    for _ in range(3): thin = np.flatnonzero((clear < .12) & np.isfinite(clear)); floor[thin] = False
    ok = floor & (clear > HEAD); at, h, t = at[ok], h[ok], t[ok]; P = np.column_stack((I[at]*step+.0137, J[at]*step+.0091, h))
    if stands is not None: k = stands(P); at, h, t, P = at[k], h[k], t[k], P[k]
    order = np.lexsort((h, J[at], I[at])); at, h, t, P = at[order], h[order], t[order], P[order]; key = I[at].astype('i8')*1000003+J[at]; A = []; B = []
    for di, dj in ((1, 0), (0, 1)):
        want = (I[at]+di).astype('i8')*1000003+(J[at]+dj); a, b = np.searchsorted(key, want, 'left'), np.searchsorted(key, want, 'right')
        for k in range(int((b-a).max()) if len(a) else 0):
            i = np.flatnonzero(a+k < b); j = a[i]+k; rise = np.abs(h[j]-h[i]); near = rise <= UP; A.append(i[near]); B.append(j[near])
    # no wall between the two: a line at the knee and one at the chest
    if not A: return P[:0], t[:0]
    A, B = np.concatenate(A), np.concatenate(B); free = np.ones(len(A), bool)
    for up_ in (.65, 1.4):
        O = P[A]+[0, 0, up_]; D = P[B]+[0, 0, up_]-O; L = np.linalg.norm(D, axis=1)
        for w in (scene, wall):
            if w is not None: free &= w.run(O.astype('f4'), (D/L[:, None]).astype('f4'), query='DISTANCE', dists=L.astype('f4')) >= L*.999
    A, B = A[free], B[free]; c = connected_components(coo_matrix((np.ones(len(A)), (A, B)), (len(P),)*2), directed=False)[1]
    d, i = cKDTree(P).query(np.asarray(seeds, float), k=min(6, len(P)), distance_upper_bound=within); i = np.unique(i[np.isfinite(d)]); reached = np.isin(c, np.unique(c[i]))
    return P[reached], t[reached]


def seen(scene, T, P, tree):
    """Which triangles a person on the walk can see from within 5 m. Earth heaped behind a wall is nobody's bank."""
    n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; c = T.mean(1)+.03*n; out = np.zeros(len(T), bool)
    for k in tree.query(c, k=min(24, len(P)), distance_upper_bound=5.)[1].reshape(len(c), -1).T[::3]:
        i = np.flatnonzero(~out & (k < len(P)));
        if not len(i): continue
        D = P[k[i]]+[0, 0, 1.5]-c[i]; L = np.linalg.norm(D, axis=1); hit = scene.run(c[i].astype('f4'), (D/L[:, None]).astype('f4'), query='DISTANCE', dists=L.astype('f4')); out[i] = hit >= L*.999
    return out


def _breadth(v, t):
    """Twice the area over the rim: how broad the faces t (rows of three corner numbers) are, however many strips they lie in."""
    e = np.sort(t[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); e, n = np.unique(e, axis=0, return_counts=True); e = e[n == 1]
    rim = np.linalg.norm(v[e[:, 0]]-v[e[:, 1]], axis=1).sum(); return 2*_up(v[t])[1].sum()/max(rim, 1e-9)


def banks(drawn, P, scene=None):
    """Slopes that are neither stair nor wall, rise from the walk and are seen from it: [(square metres, middle)]."""
    up, a = _up(drawn); k = np.flatnonzero((up > np.cos(np.radians(70))) & (up < np.cos(np.radians(40))) & (a > 1e-4))
    if a[k].sum() < BANK or not len(P): return []
    if scene is not None: k = k[seen(scene, drawn[k], P, cKDTree(P))]
    if a[k].sum() < BANK: return []
    at, g = np.unique(np.round(drawn[k].reshape(-1, 3), 2), axis=0, return_inverse=True); g = g.ravel(); m = len(k); tree = cKDTree(P); out = []
    c = connected_components(coo_matrix((np.ones(3*m), (np.repeat(np.arange(m), 3), m+g)), (m+g.max()+1,)*2), directed=False)[1][:m]; size = np.bincount(c, a[k])
    for i in np.flatnonzero(size > BANK):
        v = drawn[k][c == i].reshape(-1, 3); foot = v[v[:, 2] < v[:, 2].min()+.3]
        if np.ptp(v[:, 2]) > HIGH and tree.query(foot)[0].min() < NEAR and _breadth(at, g.reshape(-1, 3)[c == i]) > BROAD: out.append((float(size[i]), v.mean(0)))
    return sorted(out, key=lambda r: -r[0])


def stand(name, drawn, solid, row, roof=0):
    """One layout row [key, x, y, z, turn, section, sx, sy, sz] as a row for check()."""
    c, s = np.cos(row[4]), np.sin(row[4]); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); at = lambda T: ((T*np.array(row[6:9] if len(row) > 8 else (1, 1, 1), float))@R+np.array(row[1:4], float)).astype('f4')
    return dict(name=name, drawn=at(drawn), solid=at(solid), roof=roof)


def city(folder, skip=('Land', 'Water'), leaves=('leafcards', 'moss', 'leaf')):
    """The rows for check() out of a built atlas (city.json, city0.bin). The near model is read: the far cut has no thin rails,
    and without them the walk goes over a terrace's edge onto the roofs below."""
    import json
    from pathlib import Path
    folder = Path(folder); a = json.loads((folder/'city.json').read_bytes()); near = np.memmap(folder/'city0.bin', mode='r', dtype='<f4').reshape(-1, 8); made = {}; out = []
    for k, x, y, z, turn, _, *size in a['layout']:
        if k == 'Land' and k in a['pieces']:          # what a floor may lie under: seen, and no part of the walk
            t = [near[i//32:i//32+n, :3].reshape(-1, 3, 3) for m, i, n in a['pieces'][k]['0'] if n]
            if t: out.append(dict(name=k, drawn=np.zeros((0, 3, 3), 'f4'), solid=np.zeros((0, 3, 3), 'f4'), earth=stand(k, np.concatenate(t), np.zeros((0, 3, 3)), (k, x, y, z, turn, _, *size))['drawn']))
        if k in skip or k not in a['pieces']: continue
        if k not in made:
            v = a['pieces'][k]; t, roof = parts([(m, near[i//32:i//32+n, :3]) for m, i, n in v['0'] if n], leaves); made[k] = t, boxes(v.get('hulls') or []), roof
        t, s, roof = made[k]; out.append(stand(k, t, s, (k, x, y, z, turn, _, *size), roof))
    return out


def doors(district):
    """Where people come out: a pace and a half in front of each door in survey/district.json, on the sill and a step below it."""
    return [(x+1.6*np.sin(a), y-1.6*np.cos(a), z-d) for h in district['homes'] for x, y, z, a in h['doors'] for d in (0, .36)]


def report(placed, seeds, step=STEP, skin=SKIN):
    """(walked points, [(name, points without a solid, one of them)], [(name, square metres, where)])."""
    drawn = [plain(p['drawn']) for p in placed]; first = np.cumsum([0]+[len(t) for t in drawn]); T = np.concatenate(drawn); shut = np.concatenate([np.arange(len(d)) >= len(d)-p.get('roof', 0) for d, p in zip(drawn, placed)]); P, t = walk(T, seeds, step, shut); scene = _scene(T); who = np.searchsorted(first, t, 'right')-1
    solid = [np.asarray(p.get('solid', ()), 'f4').reshape(-1, 3, 3) for p in placed]; S = np.concatenate(solid); d = np.full(len(P), np.inf)
    if len(S):
        S = _scene(S)                                                                # a foot is wider than the seam between two boxes: any of five points under it will do
        for x, y in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2)): d = np.minimum(d, _drop(S, P+[x, y, OVER], OVER+skin)[0])
    k = np.flatnonzero(~np.isfinite(d))          # a sill or a foot course within a solid wall: nobody can stand there
    if len(k): d[k[inside([q for t, p in zip(solid, placed) if p.get('earth') is not True for q in lumps(t)], P[k]+[0, 0, KNEE])]] = 0
    soft = []; steep = []
    for i in np.unique(who):
        q = P[who == i]; bare = ~np.isfinite(d[who == i])
        if bare.sum() >= FEW: soft.append((placed[i]['name'], int(bare.sum()), q[bare][len(q[bare])//2]))
    for p, T in zip(placed, drawn):
        if not p.get('stair'): steep += [(p['name'], a, at) for a, at in banks(T[:len(T)-p.get('roof', 0)], P, scene)]
    return P, sorted(soft, key=lambda r: -r[1]), sorted(steep, key=lambda r: -r[1])


def low(placed, P):
    """Solids in the way of a walked body where the air is drawn clear: [(name, points, one of them)]. A solid that stands out
    less than NARROW from the stone it is under is that stone's; one further out is a wall nobody can see."""
    if not len(P): return []
    solid = [np.asarray(p.get('solid', ()), 'f4').reshape(-1, 3, 3) for p in placed]; first = np.cumsum([0]+[len(t) for t in solid]); S = np.concatenate(solid)
    if not len(S): return []
    T = _scene(np.concatenate([plain(p['drawn']) for p in placed])); S = _scene(S); O = (P+[0, 0, KNEE]).astype('f4'); up = np.tile(np.array([0, 0, 1], 'f4'), (len(P), 1))
    q = S.run(O, up, output=1); hit = np.where(q['geomID'] >= 0, q['tfar'], np.inf); on = q['primID'].astype(int); d = T.run(O, up, output=1); d = np.where(d['geomID'] >= 0, d['tfar'], np.inf)
    bad = np.flatnonzero((hit < HEAD+ROOM-KNEE) & (d-hit > SKIN))
    for a in np.arange(8)*np.pi/4:
        for z in (.1, .9): bad = bad[T.run(O[bad]+np.array([0, 0, z], 'f4'), np.tile(np.array([np.cos(a), np.sin(a), 0], 'f4'), (len(bad), 1)), query='DISTANCE', dists=np.full(len(bad), NARROW, 'f4')) >= NARROW*.999] if len(bad) else bad
    who = np.searchsorted(first, on[bad], 'right')-1; out = [(placed[i]['name'], int((who == i).sum()), P[bad[who == i]][(who == i).sum()//2]) for i in np.unique(who) if (who == i).sum() >= FEW]
    return sorted(out, key=lambda r: -r[1])


def lumps(T):
    """The convex solids of one piece's collision, apart: [triangles]. Each was written shut, one after another, so one ends where every edge so far has met its fellow.
    A sheet with an open edge, as the ground is, is no solid and is left out."""
    T = np.asarray(T, 'f4').reshape(-1, 3, 3); n = len(T)
    if not n: return []
    v = np.unique(T.reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3); e = np.sort(v[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); i = np.repeat(np.arange(n), 3)
    o = np.lexsort((i, e[:, 1], e[:, 0])); e, i = e[o], i[o]; new = np.r_[True, (e[1:] != e[:-1]).any(1)]; nth = np.arange(len(e))-np.flatnonzero(new)[np.cumsum(new)-1]
    a = np.flatnonzero(nth % 2 == 0); a = a[a+1 < len(e)]; a = a[nth[a+1] == nth[a]+1]; over = np.zeros(n+1, int); np.add.at(over, i[a], 1); np.add.at(over, i[a+1], -1)
    loose = np.ones(len(e), bool); loose[a] = loose[a+1] = False; bad = np.zeros(n, bool); bad[i[loose]] = True; cut = np.flatnonzero(np.cumsum(over)[:n-1] == 0)+1
    return [t for t, b in zip(np.split(T, cut), np.split(bad, cut)) if not b.any()]


def inside(solids, P):
    """Which points lie within one of the convex solids (a list of triangle lists)."""
    out = np.zeros(len(P), bool)
    if not len(P): return out
    tree = cKDTree(P)
    for T in solids:
        v = T.reshape(-1, 3); lo, hi = v.min(0), v.max(0); m = v.mean(0); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n, a = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], T[:, 0]-m
        d = np.einsum('ij,ij->i', n, a); n[d < 0] *= -1; d = abs(d)
        if np.any((v-m)@n.T > d+.02): continue
        k = np.array(tree.query_ball_point((lo+hi)/2, np.linalg.norm(hi-lo)/2), int); k = k[((P[k] > lo) & (P[k] < hi)).all(1)] if len(k) else k
        out[k[((P[k]-m)@n.T < d-.005).all(1)]] = True
    return out


def blind(placed, P, step=STEP, skin=DEEP):
    """Floors nobody can see: [(name, looks FINE apart that met nothing, one of them)]. The walk goes on from its points P over the tops of the solids,
    stopped by what is drawn as by what is solid; then a look every FINE metres at each top it reaches. A look is met by anything drawn from the knee
    down to `skin` under the top, and by the ground. Bare looks count where they are a foot broad: one with the four beside it."""
    solid = [np.asarray(p.get('solid', ()), 'f4').reshape(-1, 3, 3) for p in placed]; first = np.cumsum([0]+[len(t) for t in solid]); S = np.concatenate(solid)
    if not len(S) or not len(P): return []
    earth = [p.get('earth') is True for p in placed]; T = _scene(np.concatenate([plain(p['drawn']) for p in placed]+[t for t, e in zip(solid, earth) if e]+[p['earth'] for p in placed if isinstance(p.get('earth'), np.ndarray)])); C = [q for t, e in zip(solid, earth) if not e for q in lumps(t)]; body = np.array([0, 0, .15])
    P, t = walk(S, P, step, stands=lambda P: ~inside(C, P+body), wall=T, within=UP); made = ~np.array(earth)[np.searchsorted(first, t, 'right')-1]; s = _scene(S)
    if not made.any(): return []
    P = P[np.isfinite(cKDTree(P[made]).query(P, distance_upper_bound=ACROSS)[0])]             # the open country is not looked at
    n = round(step/FINE); g = (np.arange(n)-(n-1)/2)*FINE; at = np.round(P[:, :2]/step-[.0137/step, .0091/step]).astype(int); near = np.stack(np.meshgrid(g, g, indexing='ij'), -1).reshape(-1, 2); far = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing='ij'), -1).reshape(-1, 2)
    Q = np.repeat(P, len(near), axis=0); Q[:, :2] += np.tile(near, (len(P), 1)); key = np.repeat(at*n, len(near), axis=0)+np.tile(far, (len(P), 1)); d, t = _drop(s, Q+[0, 0, UP], 2*UP); k = t >= 0; Q, key, t = Q[k], key[k], t[k]; Q[:, 2] += UP-d[k]
    lift = Q[:, 2]/UP; own = np.unique(np.column_stack((key, np.round(lift))), axis=0, return_index=True)[1]; Q, key, t, lift = Q[own], key[own], t[own], lift[own]
    bare = ~np.isfinite(_drop(T, Q+[0, 0, KNEE], KNEE+skin)[0]); there = np.column_stack((key, lift))
    block = lambda q: cKDTree(q).query_ball_point(q, 1.2, return_length=True) >= 5          # a foot's breadth, whichever way the floor is turned; 1.2: the next look may be a little up or down
    if not bare.any(): return []
    k = np.flatnonzero(bare); q = there[k]; full = block(q)
    if not full.any(): return []
    k = k[np.isfinite(cKDTree(q[full]).query(q, distance_upper_bound=1.5)[0])]
    # a solid's rim has its stone on one side and may stand out NARROW; what has the drawn floor on two opposite sides is a gap in it, whatever its breadth, but for a narrow one with something to be seen under it: joists, slats, a landing short of a board
    flat = np.array([1, 1, .9]); seen_ = cKDTree(there[~bare]*flat); q = there[k]; m = np.array([1, 1, NARROW/FINE]); lost = ~np.isfinite(cKDTree(there[~bare]*m).query(q*m, distance_upper_bound=NARROW/FINE+.01)[0])          # a step down is another floor
    wide = np.full(len(q), np.inf)
    for x, y in ((1, 0), (0, 1), (1, 1), (1, -1)):
        side = np.full((2, len(q)), np.inf); far = np.hypot(x, y)*FINE
        for m in range(1, round(ACROSS/far)+1):
            for i, w in enumerate((m, -m)): side[i, np.isinf(side[i]) & np.isfinite(seen_.query((q+[x*w, y*w, 0])*flat, distance_upper_bound=.95)[0])] = m*far
        wide = np.minimum(wide, side.sum(0))
    lost |= np.isfinite(wide) & ((wide > SLAT+.01) | ~np.isfinite(_drop(T, Q[k]+[0, 0, KNEE], KNEE+OPEN)[0]))
    Q, t, q = Q[k][lost], t[k][lost], q[lost]
    if not len(Q): return []
    full = block(q)
    if not full.any(): return []
    k = np.isfinite(cKDTree(q[full]).query(q, distance_upper_bound=1.5)[0]); Q, t, q = Q[k], t[k], q[k]; pair = cKDTree(q).query_pairs(1.5, output_type='ndarray')
    c = connected_components(coo_matrix((np.ones(len(pair)), pair.T), (len(Q),)*2), directed=False)[1]; who = np.searchsorted(first, t, 'right')-1; out = []
    for i in np.flatnonzero(np.bincount(c)*FINE**2 > LEAST): k = np.flatnonzero(c == i); q = Q[k]; out.append((placed[np.bincount(who[k]).argmax()]['name'], len(k), q[np.argmin(np.linalg.norm(q-q.mean(0), axis=1))]))
    out.sort(key=lambda r: -r[1]); whole = {}
    for n, m, at in out: whole[n] = (n, m+whole[n][1], whole[n][2]) if n in whole else (n, m, at)          # a piece is named once, at its widest
    return sorted(whole.values(), key=lambda r: -r[1])


def check(placed, seeds, step=STEP):
    """The faults in words, worst first. An empty list lets the export go on."""
    P, soft, steep = report(placed, seeds, step); f = lambda v: '({:.1f}, {:.1f}, {:.1f})'.format(*v)
    if not len(P): return ['nobody can walk anywhere: no seed stands on a floor']
    return [f'not solid: {n}, {k} walked points, one at {f(at)}' for n, k, at in soft]+[f'a bank where people walk: {a:.1f} m2 of {n} at {f(at)}: it wants a stair, a wall or level ground' for n, a, at in steep]+hung(low(placed, P))+unseen(blind(placed, P, step))


def hung(rows): return ['a solid hangs in the way: {}, {} walked points, one at ({:.1f}, {:.1f}, {:.1f}): make it no lower and no wider than what is drawn'.format(n, k, *at) for n, k, at in rows]


def unseen(rows): return ['a floor nobody can see: {}, {} points of its solid {:.0f} cm apart with nothing drawn, one at ({:.1f}, {:.1f}, {:.1f}): draw it, or take the solid back to its stone'.format(n, k, 100*FINE, *at) for n, k, at in rows]


def _model(path):
    from lite import readback
    q = readback.model(path); t, roof = parts(q['drawn'].items()); return t, q['solid'], roof


def rooms(draft):
    """(name, rows for report(), seeds, models that are not there) of each room of the last export, in the room's own metres. Placements default to game units and clockwise yaw. The explorer also takes metres and counter-clockwise yaw."""
    import json
    from pathlib import Path
    d = Path(draft); files = {f.stem: f for f in (d/'Data').rglob('*.nif') if '_lod_' not in f.name}; made = {}
    for f in sorted((d/'rooms').glob('*/room.json')):
        r = json.loads(f.read_text()); out = []; gone = set()
        local = r.get("ref_frame") == "metres-ccw"
        for q in r.get('refs') or []:
            k = q.get('mesh') or q['key']; size = q.get('scale', 1)
            if k not in files: gone.add(k); continue
            if k not in made: made[k] = _model(files[k])
            t, s, roof = made[k]; out.append(stand(k, t, s, (k, *(np.array(q.get('position') or q['pos'])/(1 if local else U)), (1 if local else -1)*(q['yaw'] if 'yaw' in q else q['turn']), None, *([size]*3 if np.isscalar(size) else size)), roof))
        yield f.parent.name, out, [p[:3] for p in [r.get('arrival'), *(x.get('arrival') for x in r.get('doors') or []), *(r.get('checks') or {}).values()] if p], gone


def exported(draft):
    """(rows for report(), seeds) of the last export of a light-kit place, from its game files. Metres from the place's anchor; a turn in refs.jsonl runs with the clock."""
    import json
    from pathlib import Path
    from lite import cost
    d = Path(draft); _, R, _, doors_, _ = cost.export(d); files = {f.stem: f for f in (d/'Data').rglob('*.nif') if '_lod_' not in f.name}; made = {}; out = []; gone = set()
    spots = json.loads((d/'spots.json').read_text()) if (d/'spots.json').exists() else []; spots = spots if isinstance(spots, list) else spots.get('spots', [])
    m = next((s for s in spots if 'metres' in s and 'at' in s), None); O = np.array(m['at'], float)-U*np.array(m['metres'], float) if m else np.median([r[1] for r in R], 0)*[1, 1, 0]
    for k, at, turn, size in R:
        if k not in files: gone.add(k); continue
        if k not in made: made[k] = _model(files[k])
        t, s, roof = made[k]; size = [size]*3 if np.isscalar(size) else size; out.append(stand(k, t, s, (k, *((np.array(at)-O)/U), -turn, None, *size), roof))
    f = d/'heights.json'; g = json.loads(f.read_text()) if f.exists() else {}
    land = next((p for p in (d/'land.npz', d/'LAND.npz') if p.exists()), None)
    if land and not g: q = np.load(land); up = np.argsort(q['y']); own = 'z' not in q.files and np.abs(q['x']).max() <= 5000; o, u = (O*0, 1.) if own else (O, U); g = dict(z=(q['z' if 'z' in q.files else 'height'][up]-o[2])/u, x=(q['x']-o[0])/u, y=(q['y'][up]-o[1])/u, under=True)          # the game's own ground, in units: roads lie on it with no solid of their own. It carries a foot and is walked only where something is drawn on it, for it runs on under the houses
    elif {'x0', 'y0', 'step', 'z'} <= set(g): g = dict(z=np.array(g['z'], float), y=g['y0']+np.arange(len(g['z']))*g['step'], x=g['x0']+np.arange(len(g['z'][0]))*g['step'])
    if 'x' in g:
        y, x = np.meshgrid(g['y'], g['x'], indexing='ij'); v = np.stack((x, y, g['z']), -1)
        a, b, c, e = v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]; T = np.concatenate([np.stack(q, 2).reshape(-1, 3, 3) for q in ((a, b, c), (a, c, e))]); out.append(dict(name='the ground', drawn=T[:0] if 'under' in g else T, solid=T, stair=True, earth=True))
    seeds = [(np.array(p)-O)/U for p in [s['at'] for s in spots if s.get('kind') == 'stand' and len(s.get('at') or ()) == 3]+doors_]
    return out, seeds, gone


def _told(where, placed, seeds):
    """Faults 1, 3 and 4 of one walk, printed; how many."""
    P, soft, _ = report(placed, seeds, skin=DEEP) if seeds else (np.zeros((0, 3)), [], [])
    if not len(P): print(where+'nobody can walk anywhere: no standing point stands on a floor'); return 1
    bad = [f'a foot falls through: {n}, {k} walked points, one at ({at[0]:.1f}, {at[1]:.1f}, {at[2]:.1f})' for n, k, at in soft]+hung(low(placed, P))+unseen(blind(placed, P))
    print('\n'.join([*(where+b for b in bad), f'{where}{len(P):,} walked points from {len(seeds)} standing points and doors, {len(bad)} faults'])); return len(bad)


def main(a):
    """The faults of one city's last export, printed; how many. What could not be walked is said, and an export of which nothing could be is a fault."""
    from pathlib import Path
    d = Path(a[0]); d = d if (d/'refs.jsonl').exists() or (d/'refs').is_dir() or (d/'rooms').is_dir() else Path(__file__).resolve().parents[3]/'cities'/a[0]/'draft'; bad = done = 0
    lack = lambda where, gone: gone and print(f'{where}no model of ours for', len(gone), 'kinds of thing placed:', ', '.join(sorted(gone)[:6]))
    if (d/'refs.jsonl').exists() or (d/'refs').is_dir():
        placed, seeds, gone = exported(d); lack('', gone)
        if any(len(p['drawn']) for p in placed if p['name'] != 'the ground'): bad += _told('', placed, seeds); done += 1
        else: print('the outside is not walked: none of its models is in this export')
    for name, placed, seeds, gone in rooms(d):
        lack(f'in {name}: ', gone)
        if placed and seeds: bad += _told(f'in {name}: ', placed, seeds); done += 1
        else: print(f'in {name}: not walked, '+('it says no door and no spot to start from' if placed else 'none of its models is in this export' if gone else 'nothing is placed in it'))
    if not done: print('nothing was walked: this export has no outside with models and no rooms/<name>/room.json with models'); return bad+1
    return bad


if __name__ == '__main__':
    import sys
    from pathlib import Path
    sys.path[0] = str(Path(__file__).resolve().parents[1]); sys.exit(min(main(sys.argv[1:]), 1))
