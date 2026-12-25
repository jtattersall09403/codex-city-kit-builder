"""Object LOD candidates: coarse massing of every large static, staged for the downstream LOD generator.

Skyrim draws loaded cells with full models and everything beyond from object LOD blocks that a generator
(DynDOLOD, LODGen) merges from each base's <model>_lod_0.nif (LOD4) and _lod_1.nif (LOD8). Our distant tier
stays the explorer's and renderer's far cut. For the game each large static gets a k-DOP: the intersection of
the half-spaces that bound its distant geometry along the six axes and its own largest face directions. That
keeps the bounds, wall planes and roof pitches, fills openings and drops joinery and dressing. A reviewed
stock-specific silhouette projection can be opted into explicitly with lod.profiles; moving or native stock
can be excluded explicitly with lod.exclude. Pieces under
smallUnits get no object LOD, as in Skyrim. A piece whose convex massing would cover less than FILL of it in an axis
view (a curved lane, a stair, an L plan) is split in half along its longest extent, up to a depth, and each half
is massed alone. Each block takes the finest face directions and depth that keep it within its budget; a kind shared by
several blocks takes the coarsest of theirs. Each face has one material and UVs inside 0..1 so the generator can atlas it.

python src/objectlod.py OUT [--level 4|8]   writes a render atlas of the massing for a far view pair
"""
from collections import Counter, defaultdict
from functools import lru_cache
from math import cos, sin
from pathlib import Path
import argparse, json, struct, subprocess
import numpy as np

UNIT, CELL = 70, 4096
# massing lists, per level and best first, [extra face directions, split depth] options. Each block takes the first
# that keeps it within budget. Depth 3 lets a curved lane, stair or L plan become up to eight convex clusters.
DEFAULT = dict(levels=[4, 8], blockTriangles=[9327, 14263], smallUnits=512,
               massing=[[[16, 4], [12, 3], [8, 3], [6, 3], [4, 3], [4, 2], [2, 2], [0, 2], [0, 1], [0, 0]],
                        [[12, 3], [6, 3], [4, 3], [2, 3], [4, 2], [2, 2], [0, 2], [0, 1], [0, 0]]])


def directions(n=162):
    i = np.arange(n) + .5
    z = 1 - 2*i/n; r = np.sqrt(1 - z*z); t = np.pi*(1 + 5**.5)*i
    return np.column_stack((r*np.cos(t), r*np.sin(t), z))


SPHERE = directions()
AXES = np.vstack([np.eye(3), -np.eye(3)])


def triangles(parts):
    """Corners, normals, areas, centroids and materials of the triangles of {material: (N,8) corners}."""
    out = []
    for m, rows in parts.items():
        if m in ('leafcards','ricecards') or not len(rows): continue
        t = np.asarray(rows, float)[:, :3].reshape(-1, 3, 3)
        c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(c, axis=1)
        keep = a > 1e-12
        out.append((t[keep], c[keep]/a[keep, None], a[keep]/2, t[keep].mean(1), [m]*int(keep.sum())))
    if not out: return None
    return [np.concatenate([o[k] for o in out]) for k in range(4)] + [sum((o[4] for o in out), [])]


def planes(normal, area, extra):
    """The six axes and up to extra further directions of most surface area, at least 20 degrees apart."""
    chosen = list(AXES)
    if extra:
        bins = np.bincount(np.argmax(normal @ SPHERE.T, 1), weights=area, minlength=len(SPHERE))
        for b in np.argsort(-bins, kind='stable'):
            if len(chosen) == 6 + extra or bins[b] <= 0: break
            d = SPHERE[b]
            if d[2] < -.5 or max(np.dot(d, c) for c in chosen) > cos(np.radians(20)): continue
            chosen.append(d)
    return np.array(chosen)


FILL = .6


def subset(tri, keep):
    return [t[keep] for t in tri[:4]] + [[m for m, k in zip(tri[4], keep) if k]]


def footprint(corners, axis, lo, size, grid):
    """Grid cells the triangles cover when seen along axis."""
    u, v = [a for a in range(3) if a != axis]
    # In grid cells, sampled at under half a cell along both edges.
    p = (corners[:, :, [u, v]] - lo[[u, v]])/size*grid
    e1, e2 = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]
    n = np.clip(np.ceil(2*np.maximum(np.abs(e1).max(1), np.abs(e2).max(1))), 1, grid*2).astype(int)
    out = np.zeros((grid, grid), bool)
    for k in np.unique(n):
        sel = n == k
        a, b = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); good = a + b <= k
        w = np.column_stack((a[good], b[good]))/k
        q = p[sel, 0][:, None] + w[:, :1]*e1[sel][:, None] + w[:, 1:]*e2[sel][:, None]
        q = np.clip(q.astype(int), 0, grid - 1).reshape(-1, 2)
        out[q[:, 0], q[:, 1]] = True
    return out


def filled(points, axis, lo, size, grid):
    """Grid cells inside the convex outline of points seen along axis."""
    from scipy.spatial import ConvexHull, QhullError
    u, v = [a for a in range(3) if a != axis]
    q = (points[:, [u, v]] - lo[[u, v]])/size*grid
    c = (np.indices((grid, grid)).reshape(2, -1).T + .5)
    try: hull = ConvexHull(q)
    except (QhullError, ValueError): return np.zeros((grid, grid), bool)
    return ((c @ hull.equations[:, :2].T + hull.equations[:, 2]) <= .5).all(1).reshape(grid, grid)


def fill(tri, grid=32):
    """Least share, over the three axis views, of the convex outline that the triangles cover."""
    pts = tri[0].reshape(-1, 3); lo = pts.min(0); size = max(float(np.ptp(pts, 0).max()), 1e-6)
    worst = 1.
    for axis in range(3):
        if np.ptp(pts, 0)[[a for a in range(3) if a != axis]].min() < .02*size: continue
        hull = filled(pts, axis, lo, size, grid)
        if hull.sum() < 4: continue
        worst = min(worst, (footprint(tri[0], axis, lo, size, grid) & hull).sum()/hull.sum())
    return worst


def clusters(tri, depth, least=2.):
    """Split the triangles in half along their longest extent while the convex massing would overfill a view."""
    pts = tri[0].reshape(-1, 3); extent = np.ptp(pts, 0)
    if depth <= 0 or len(tri[1]) < 8 or extent.max() < least or fill(tri) >= FILL: return [tri]
    axis = int(np.argmax(extent)); cut = pts[:, axis].min() + extent[axis]/2
    left = tri[3][:, axis] < cut
    if left.all() or not left.any(): return [tri]
    return clusters(subset(tri, left), depth - 1, least) + clusters(subset(tri, ~left), depth - 1, least)


def hull(tri, extra, bottom=False):
    """The k-DOP of one cluster as {material: corners}."""
    from scipy.spatial import HalfspaceIntersection
    corners, normal, area, centre, mats = tri
    points = corners.reshape(-1, 3)
    dirs = planes(normal, area, extra)
    # Support planes keep the source bounds exactly. A piece flat along a direction gets 5 mm there to close.
    proj = points @ dirs.T
    h = proj.max(0) + .005*(np.ptp(proj, 0) < 1e-4)
    inside = points.mean(0)
    hs = HalfspaceIntersection(np.column_stack((dirs, -h)), inside)
    verts = np.unique(np.round(hs.intersections, 7), axis=0)
    extent = points.max(0) - points.min(0)
    result = defaultdict(list)
    for n, d in zip(dirs, h):
        if not bottom and n[2] < -.7: continue
        on = verts[np.abs(verts @ n - d) < 1e-4]
        if len(on) < 3: continue
        t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < .9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        uv = np.column_stack((on @ t1, on @ t2))
        order = np.argsort(np.arctan2(*(uv - uv.mean(0)).T[::-1]))
        on, uv = on[order], uv[order]
        span = max(np.ptp(uv[:, 0]), np.ptp(uv[:, 1]), 1e-9)
        # One texture square per face, at the face's own aspect: the generator atlases UVs inside 0..1 only.
        uv = (uv - uv.min(0))/span
        # The face takes the material with most area facing the same way near its plane.
        reach = max(.3, .15*float(np.abs(extent) @ np.abs(n)))
        near = (normal @ n > .8) & (np.abs(centre @ n - d) < reach)
        pool = near if near.any() else (normal @ n >= (normal @ n).max() - 1e-6)
        weight = Counter()
        for m, a in zip(np.array(mats)[pool], area[pool]): weight[m] += a
        m = min(weight, key=lambda k: (-weight[k], k))
        for k in range(1, len(on) - 1):
            for v in (0, k, k + 1):
                result[m].append([*on[v], *n, *uv[v]])
    return result


def massing(parts, extra, depth=0, *, bottom=False):
    """{material: (M,8) triangle corners} of the massing in the parts' own frame, metres: one k-DOP per cluster.
    A cluster is split while its convex massing would cover less than FILL of it in a view (curved walls, stairs, L plans)."""
    tri = triangles(parts)
    if tri is None: return {}
    result = defaultdict(list)
    for part in clusters(tri, depth):
        if len(part[1]) < 4 and np.ptp(part[0].reshape(-1, 3), 0).min() < 1e-3: continue
        for m, v in hull(part, extra, bottom).items(): result[m] += v
    return {m: np.array(v, float) for m, v in sorted(result.items())}


def count(parts):
    return sum(len(v) for v in parts.values())//3


class Stock:
    """Massing of each kind at each scale and plane count, from a built atlas."""
    def __init__(self, city, geo):
        self.lib = city['pieces']; self.geo = geo; self.profiles = {}; self.excluded = set(); self.profileCaps = {}

    @lru_cache(None)
    def parts(self, key, scale):
        out = defaultdict(list)
        for m, i, n in self.lib[key].get('1', ()):
            if n: out[m].append(self.geo[1][i//32:i//32 + n] * [*scale, 1, 1, 1, 1, 1])
        return {m: np.concatenate(v) for m, v in out.items()}

    @lru_cache(None)
    def size(self, key, scale):
        p = [v[:, :3] for v in self.parts(key, scale).values()]
        if not p: return 0.
        p = np.concatenate(p)
        return float(np.linalg.norm(p.max(0) - p.min(0)))*UNIT

    def configure(self, pol):
        # Explicit policy only. The absent case keeps the existing k-DOP path.
        profiles=pol.get('profiles',{});excluded=pol.get('exclude',[])
        if not isinstance(profiles,dict) or not isinstance(excluded,list):raise ValueError('Expected LOD profiles object and exclude list')
        if any(not isinstance(k,str) or not k for k in [*profiles,*excluded]):raise ValueError('Expected explicit LOD stock names')
        if profiles:
            import profilelod
            for spec in profiles.values():profilelod.validate(spec)
        self.profiles={k:json.dumps(v,sort_keys=True,separators=(',',':')) for k,v in profiles.items()}
        self.excluded=set(excluded)
        caps=pol.get('profileCaps',{})
        if not isinstance(caps,dict) or any(
            level not in {str(n) for n in pol.get('levels',DEFAULT['levels'])}
            or not isinstance(keys,dict)
            or any(key not in profiles or type(depth) is not int or not 0<=depth<=4 for key,depth in keys.items())
            for level,keys in caps.items()
        ):raise ValueError('LOD profileCaps requires explicit configured stock names, declared level and a depth 0–4')
        self.profileCaps=caps

    def option(self,key,level,option):
        # A reviewed lower-detail profile may be pinned on one cut only.
        # All ordinary massing and other levels keep their exact budget option.
        maximum=self.profileCaps.get(str(level),{}).get(key)
        return list(option) if maximum is None else [option[0],min(maximum,option[1])]

    def mass(self, key, scale, extra, turn=0.):
        """extra is a plane count, or [planes, split depth]. turn is the piece's yaw in the model frame: the massing
        is made in that frame, so its bounds stay inside the model's."""
        return self._mass(key, scale, *((int(extra), 0) if np.isscalar(extra) else map(int, extra)), round(float(turn) % (2*np.pi), 9), self.profiles.get(key,''))

    @lru_cache(None)
    def _mass(self, key, scale, planes, depth, turn, profile=''):
        parts = self.parts(key, scale)
        if profile:
            import profilelod
            config=json.loads(profile);config['crown']*=scale[2]
            if 'parapet' in config:config['parapet']*=scale[2]
            # Finer global block budget option maps to smaller contour tolerance.
            geometry=profilelod.profile_massing(parts,max(.04,.16-.03*depth),config)
            if turn:
                R=rotation(turn);geometry={m:np.column_stack((v[:,:3]@R.T,v[:,3:6]@R.T,v[:,6:])) for m,v in geometry.items()}
            return geometry
        if turn:
            R = rotation(turn); parts = {m: np.column_stack((v[:, :3] @ R.T, v[:, 3:6] @ R.T, v[:, 6:])) for m, v in parts.items()}
        return massing(parts, planes, depth)


def scale_of(row):
    u, v, w = row[6:9]
    return (1., 1., 1.) if u == v == w else tuple(np.round([u, v, w], 5).tolist())


def factor(row):
    u, v, w = row[6:9]
    return u if u == v == w else 1.


def members(stock, rows, group, small, scale=None):
    """The pieces of one exported model that get object LOD, as (row, key, scale, turn, offset) in the model frame:
    a single row is its own frame, a merged group's frame is the mean position and the first row's yaw."""
    if len(group) == 1:
        i = group[0]
        return [(i, rows[i][0], scale or scale_of(rows[i]), 0., np.zeros(3))] if qualifies(stock, rows[i], small) else []
    centre = np.mean([rows[i][1:4] for i in group], axis=0); yaw = rows[group[0]][4]
    return [(i, rows[i][0], tuple(np.round(rows[i][6:9], 5).tolist()), rows[i][4] - yaw, rotation(-yaw) @ (np.array(rows[i][1:4]) - centre))
            for i in group if qualifies(stock, rows[i], small)]


def blocks(stock, rows, anchor, pol, groups=None):
    """Per level: the massing option of every kind, the worst block and the per-block tally.
    Each block takes the finest option that fits its own budget. A kind placed in several blocks takes the
    coarsest of their options, since one model serves every reference. A block still over coarsens its heaviest kind."""
    stock.configure(pol)
    groups = [[i] for i in range(len(rows))] if groups is None else groups
    parts = {m[0]: m for g in groups for m in members(stock, rows, g, pol['smallUnits'])}
    use = sorted(parts)
    cells = {i: np.floor((np.array(rows[i][1:3])*UNIT + anchor)/CELL).astype(int) for i in use}
    result = []
    for level, budget, options in zip(pol['levels'], pol['blockTriangles'], pol['massing']):
        last = len(options) - 1
        def cost(i, o): return count(stock.mass(rows[i][0], parts[i][2], stock.option(rows[i][0],level,options[o]), parts[i][3]))
        block = {i: tuple((cells[i]//level).tolist()) for i in use}
        where = defaultdict(list)
        for i in use: where[block[i]].append(i)
        start = {b: next((o for o in range(last + 1) if sum(cost(i, o) for i in members) <= budget), last)
                 for b, members in where.items()}
        pick = {}
        for i in use: pick[rows[i][0]] = max(pick.get(rows[i][0], 0), start[block[i]])
        while True:
            tally = Counter()
            for i in use: tally[block[i]] += cost(i, pick[rows[i][0]])
            changed = False
            for b in [b for b, n in tally.items() if n > budget]:
                load = Counter()
                for i in where[b]:
                    if pick[rows[i][0]] < last: load[rows[i][0]] += cost(i, pick[rows[i][0]])
                if load: pick[min(load, key=lambda k: (-load[k], k))] += 1; changed = True
            if not changed: break
        worst = max(tally.values(), default=0)
        used = Counter(tuple(stock.option(k,level,options[o])) for k,o in pick.items())
        result.append(dict(level=level, budget=budget, fits=worst <= budget, worst=worst,
                           massing=[[*o, n] for o, n in sorted(used.items(), key=lambda x: -x[0][0]*10 - x[0][1])],
                           choice={k: stock.option(k,level,options[o]) for k, o in sorted(pick.items())},
                           blocks={','.join(map(str, b)): n for b, n in sorted(tally.items())}))
    return result, use


def model(stock, pieces, choice):
    """Massing of one exported model from members(), each piece at its kind's chosen option, metres."""
    out = defaultdict(list)
    for _, key, scale, turn, t in pieces:
        for m, v in stock.mass(key, scale, choice[key], turn).items():
            w = v.copy(); w[:, :3] = v[:, :3] + t
            out[m].append(w)
    return {m: np.concatenate(v) for m, v in sorted(out.items())}


def rotation(a):
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


def write(path, parts, writer):
    """Stream the massing in game units to the writer's LOD mode. No collision, one shape a material."""
    import export, finish
    data = bytearray()
    def num(v): data.extend(struct.pack('<I', v))
    num(len(parts))
    for m, v in parts.items():
        key = finish.substrate(m)
        label = key.encode('ascii'); num(len(label)); data.extend(label); data.extend(struct.pack('<ff', *finish.game(key)))
        num(len(v)); num(len(v)//3)
        for a in (v[:, :3]*UNIT, v[:, 6:8], v[:, 3:6]): data.extend(np.asarray(a, '<f4').tobytes())
        data.extend(np.arange(len(v), dtype='<u2').tobytes())
    num(0)
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(writer), str(path), '--lod'], check=True, input=bytes(data))


def read(path):
    """Triangles, UV range, bounds and block layout of a written LOD model."""
    from tools.navmesh.nif import Nif, collision
    import packcheck
    raw = path.read_bytes(); n = Nif(raw)
    assert n.bsver == 100 and n.types[0] == 'BSFadeNode'
    assert set(n.types) <= {'BSFadeNode', 'BSTriShape', 'BSLightingShaderProperty', 'BSShaderTextureSet'}, set(n.types)
    assert not len(collision(raw).tris)
    tris = 0; lo = np.full(3, np.inf); hi = -lo; uv = [np.inf, -np.inf]
    for i, kind in enumerate(n.types):
        if kind != 'BSTriShape': continue
        o = n.offsets[i]; desc, nt, nv, size = struct.unpack_from('<QHHI', raw, o + 100)
        shader = n.i32(o + 92)
        assert struct.unpack_from('<II', raw, n.offsets[shader] + 16) == (0x80400300, 0x8001)
        v = np.frombuffer(raw, packcheck.VERTEX, nv, o + 116)
        tris += nt; lo = np.minimum(lo, v['xyz'].min(0)); hi = np.maximum(hi, v['xyz'].max(0))
        u = v['uv'].astype(float); uv = [min(uv[0], u.min()), max(uv[1], u.max())]
    return dict(triangles=int(tris), lo=lo.tolist(), hi=hi.tolist(), uv=uv)


def qualifies(stock, row, small):
    return (row[0] not in ('Land', 'Water') and row[0] not in stock.excluded and row[0] in stock.lib
            and stock.size(row[0], scale_of(row))*factor(row) >= small)


def stage(stock, rows, groups, packed, levels, small, folder, writer, prefix=''):
    """Write <mesh>_lod_N.nif for every exported model that holds a static over small, read each back and
    return the manifest. groups are the packed groups of the modular rows, in packed layout order.
    prefix is the site's own mesh prefix, so each LOD file carries its full model name."""
    import export, reservations
    variants, refs = export.plan(model=packed)
    placed = [n for n, r in enumerate(packed['layout']) if r[0] not in reservations.NO_MESH]
    folder = Path(folder); made = {}; uses = Counter(r['mesh'] for r in refs)
    for n, ref in zip(placed, refs):
        name = ref['mesh']; group = groups[n]; record = packed['layout'][n]
        if name in made: continue
        # A single row's mesh bakes the export's own variant scale. A merged group's frame is the packed record's.
        pieces = members(stock, rows, group, small, tuple(np.round(variants[name][1], 5).tolist()) if len(group) == 1 else None)
        if not pieces: continue
        if len(group) > 1: assert np.allclose(np.mean([rows[i][1:4] for i in group], 0), record[1:4]) and rows[group[0]][4] == record[4]
        # The source's distant geometry in the model frame bounds every LOD model.
        pts = np.concatenate([v[:, :3] @ rotation(turn).T + t for _, k, s, turn, t in pieces for v in stock.parts(k, s).values()])*UNIT
        entry = dict(mesh=prefix + name, references=uses[name], members=len(group), kept=len(pieces), levels=[])
        for index, level in enumerate(levels):
            parts = model(stock, pieces, level['choice'])
            if not parts: continue
            path = folder/f'{prefix}{name}_lod_{index}.nif'
            write(path, parts, writer)
            back = read(path)
            if back['triangles'] != count(parts): raise ValueError(f'{path.name}: {back["triangles"]} triangles read back, {count(parts)} written')
            if back['uv'][0] < -1e-3 or back['uv'][1] > 1 + 1e-3: raise ValueError(f'{path.name}: UV {back["uv"]} leaves 0..1')
            if (np.array(back['lo']) < pts.min(0) - .5).any() or (np.array(back['hi']) > pts.max(0) + .5).any():
                raise ValueError(f'{path.name}: LOD bounds leave the source bounds')
            entry['levels'].append(dict(level=level['level'], file=path.name, triangles=back['triangles']))
        made[name] = entry
    return dict(note='Object LOD candidates. Lay LOD/meshes over Data/meshes for the LOD generator run only.',
                levels=[{k: v for k, v in l.items() if k not in ('blocks', 'choice')} for l in levels], smallUnits=small,
                models=len(made), files=sum(len(e['levels']) for e in made.values()),
                triangles={str(l['level']): sum(x['triangles'] for e in made.values() for x in e['levels'] if x['level'] == l['level']) for l in levels},
                meshes=sorted(made.values(), key=lambda e: e['mesh']))


def atlas(root, out, level=0, pol=DEFAULT, anchor=(0, 0)):
    """A render atlas whose far geometry is the chosen massing, for a same-camera comparison."""
    root, out = Path(root), Path(out)
    city = json.loads((root/'atlas/city.json').read_text())
    geo = [np.memmap(root/f'atlas/city{i}.bin', mode='r', dtype='<f4').reshape(-1, 8) for i in (0, 1)]
    stock = Stock(city, geo)
    chosen, use = blocks(stock, city['layout'], np.asarray(anchor, float), pol)
    choice = chosen[level]['choice']
    keep = {city['layout'][i][0] for i in use}
    (out/'atlas').mkdir(parents=True); (out/'survey').symlink_to((root/'survey').resolve())
    pieces = {}
    with (out/'atlas/city0.bin').open('wb') as f:
        for k, info in city['pieces'].items():
            entries = []
            if k in ('Land', 'Water'):
                # Terrain and water have their own LOD. Keep them as they are.
                for lod in '01':
                    entries = []
                    for m, i, n in info[lod]:
                        entries.append([m, f.tell(), n]); f.write(np.asarray(geo[int(lod)][i//32:i//32 + n]).tobytes())
                    info = {**info, lod: entries}
                pieces[k] = info
                continue
            if k in keep:
                for m, v in stock.mass(k, (1., 1., 1.), choice[k]).items():
                    entries.append([m, f.tell(), len(v)]); f.write(np.asarray(v, '<f4').tobytes())
            pieces[k] = {**info, '0': entries, '1': entries}
            pieces[k].pop('seams', None)
    (out/'atlas/city1.bin').symlink_to((out/'atlas/city0.bin').resolve())
    (out/'atlas/city.json').write_text(json.dumps({**city, 'pieces': pieces}))
    return chosen


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('output', type=Path)
    cli.add_argument('--level', type=int, default=4, choices=(4, 8))
    cli.add_argument('--anchor', type=float, nargs=2, default=[0, 0])
    args = cli.parse_args()
    print(json.dumps([{k: v for k, v in r.items() if k not in ('blocks', 'choice')} for r in
                      atlas('.', args.output, DEFAULT['levels'].index(args.level), anchor=args.anchor)]))
