"""Check rectangular room links and spherical light scenarios in local metres."""
from itertools import combinations

import numpy as np
from scipy.spatial import cKDTree


def vector(x, dim):
    p = np.asarray(x, float)
    if p.shape != (dim,) or not np.isfinite(p).all():
        raise ValueError('invalid vector')
    return p


def validate(bounds, portals):
    """Require a connected graph of positive volumes with real common faces."""
    rooms = {}
    for name, lo, hi in bounds:
        a, b = vector(lo, 3), vector(hi, 3)
        if not isinstance(name, str) or not name or name in rooms or (b <= a).any():
            raise ValueError('invalid bound')
        rooms[name] = a, b
    if not rooms:
        raise ValueError('empty bounds')
    for (a, b), (c, d) in combinations(rooms.values(), 2):
        if (np.minimum(b, d) - np.maximum(a, c) > 1e-6).all():
            raise ValueError('room overlap')
    links = {k: set() for k in rooms}
    seen = set()
    for src, dst, axis, plane, lo, hi in portals:
        if src == dst or src not in rooms or dst not in rooms:
            raise ValueError('bad endpoints')
        if type(axis) is not int or axis not in (0, 1, 2) or not np.isfinite(plane):
            raise ValueError('invalid plane')
        a, b = rooms[src]
        c, d = rooms[dst]
        l, h = vector(lo, 2), vector(hi, 2)
        common, edge = np.maximum(a, c), np.minimum(b, d)
        if max(abs(common[axis] - plane), abs(edge[axis] - plane)) > 1e-6:
            raise ValueError('portal is off the common face')
        if ((l >= h).any() or (l < np.delete(common, axis) - 1e-6).any()
                or (h > np.delete(edge, axis) + 1e-6).any()):
            raise ValueError('invalid rectangle')
        key = frozenset((src, dst)), axis, plane, tuple(l), tuple(h)
        if key in seen:
            raise ValueError('duplicate portal')
        seen.add(key)
        links[src].add(dst)
        links[dst].add(src)
    done, todo = set(), {next(iter(rooms))}
    while todo:
        k = todo.pop()
        done.add(k)
        todo.update(links[k] - done)
    if len(done) != len(rooms):
        raise ValueError('unconnected rooms')


def contains(points, portals):
    """Union of rectangles on one common face in the two remaining coordinates."""
    mask = np.zeros(len(points), bool)
    for _, _, _, _, lo, hi in portals:
        mask |= np.all((points >= lo) & (points <= hi), axis=1)
    return mask


def coverage(pts, radii, probes, shapes, shadow=None):
    """Spot counts, plus independent lamp hits anywhere on each placed chunk."""
    lamps = np.asarray(pts, float)
    if not len(lamps):
        lamps = lamps.reshape(0, 3)
    r = np.asarray(radii, float)
    if (lamps.shape != (len(lamps), 3) or r.shape != (len(lamps),)
            or not np.isfinite(lamps).all() or not np.isfinite(r).all() or (r <= 0).any()):
        raise ValueError('invalid lamp')
    probes = np.asarray(probes, float)
    if not len(probes) or probes.shape != (len(probes), 3) or not np.isfinite(probes).all():
        raise ValueError('invalid eye probes')
    if not shapes:
        raise ValueError('no geometry')
    hit = np.linalg.norm(lamps[None] - probes[:, None], axis=-1) <= r
    count = hit.sum(axis=1)
    origins = np.linalg.norm(lamps[None] - lamps[:, None], axis=-1) <= r
    at_lamps = origins.sum(axis=1)
    out = dict(lamps=len(lamps), probes=len(probes), over6=int((count > 6).sum()),
               peak=int(count.max()), at=probes[count.argmax()].round(4).tolist(),
               lampPeak=int(at_lamps.max(initial=0)), lampOver6=int((at_lamps > 6).sum()),
               shadowPeak=None, shadowOver4=None, lampShadowPeak=None, lampShadowOver4=None)
    if shadow is not None:
        flags = np.asarray(shadow)
        if flags.shape != (len(lamps),) or flags.dtype != bool:
            raise ValueError('shadow flags')
        eye, source = hit[:, flags].sum(axis=1), origins[:, flags].sum(axis=1)
        out.update(shadowPeak=int(eye.max()), shadowOver4=int((eye > 4).sum()),
                   lampShadowPeak=int(source.max(initial=0)), lampShadowOver4=int((source > 4).sum()))
    # A lamp touching one end and another touching the other end need not overlap.
    broad, vertex = {}, {}
    for k, v in shapes.items():
        d = np.maximum(0, np.maximum(v.min(0) - lamps, lamps - v.max(0)))
        pick = np.linalg.norm(d, axis=1) <= r
        broad[k] = int(pick.sum())
        vertex[k] = int((cKDTree(v).query(lamps[pick])[0] <= r[pick]).sum()) if pick.any() else 0
    for name, table in [('box', broad), ('vertex', vertex)]:
        k = max(table, key=table.get)
        out[name] = dict(over4=sum(n > 4 for n in table.values()), max=table[k], shape=k)
    return out
