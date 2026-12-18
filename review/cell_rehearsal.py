"""Rehearse stacked room bounds, openings and light overlap on seated room atlases.

Run with ROOM_ROOT PLAN.json --out REPORT.json. See docs/cell-planning.md.
This is a geometric planning aid. It does not generate game records.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np
from scipy import ndimage

from cell_plan import contains, coverage, validate, vector
from headroom import frame
from roomcheck import digest, programme

EYE = np.array([0., 0., 100 / 70])


def geometry(atlas, city):
    """Read only the placed near stream, retaining reference and chunk boundaries."""
    data = np.memmap(atlas / 'city0.bin', mode='r', dtype='<f4').reshape(-1, 8)
    refs, shapes = {}, {}
    for i, (k, x, y, z, a, _, *scale) in enumerate(city['layout']):
        key, extent = f'{i}/{k}', []
        for material, offset, count in city['pieces'][k]['0']:
            start = offset // 32
            if offset < 0 or offset % 32 or count <= 0 or count % 3 or start + count > len(data):
                raise ValueError(f'{key} invalid stream')
            for j in range(0, count, 60000):
                v = data[start + j:start + min(j + 60000, count), :3]
                pts = ((v * scale) @ frame(a).T + [x, y, z]).astype('f')
                if not np.isfinite(pts).all():
                    raise ValueError(f'{key} invalid geometry')
                label = f'{key}/{material}/{j // 60000}'
                if label in shapes:
                    raise ValueError(f'duplicate chunk {label}')
                shapes[label] = pts
                extent.extend([pts.min(0), pts.max(0)])
        refs[key] = np.min(extent, axis=0), np.max(extent, axis=0)
    return refs, shapes


def samples(targets, lines):
    probes = {k: vector(p, 3) + EYE for k, p in targets.items()}
    for k, line in lines.items():
        for i, (a, b) in enumerate(zip(line, line[1:])):
            n = max(1, int(np.ceil(np.linalg.norm(vector(a, 3) - vector(b, 3)) / .25)))
            for j, p in enumerate(np.linspace(a, b, n + 1)):
                probes[f'{k}/{i}/{j}'] = p + EYE
    unique = {tuple(p): k for k, p in probes.items()}
    return list(unique.values()), np.array(list(unique))


def scenarios(lights, spec, eyes, shapes):
    radius = float(spec.get('radiusUnits', 256)) / 70
    if not np.isfinite(radius) or radius <= 0:
        raise ValueError('invalid preview radius')
    states = {'point': [], 'area': [], 'all': [], 'pointPlusDownward': []}
    for lamp in lights:
        p = vector(lamp['position'], 3)
        states['all'].append(p)
        states['area' if 'direction' in lamp else 'point'].append(p)
        if 'direction' not in lamp or vector(lamp['direction'], 3)[2] < 0:
            states['pointPlusDownward'].append(p)
    result = {name: coverage(pts, [radius] * len(pts), eyes, shapes) for name, pts in states.items()}
    for name, lamps in spec.get('states', {}).items():
        if name in states or not name:
            raise ValueError('expected a unique light state name')
        pts = [vector(lamp['position'], 3) for lamp in lamps]
        radii = [lamp['radiusUnits'] / 70 for lamp in lamps]
        flags = np.array([lamp['shadow'] for lamp in lamps]) if lamps else np.array([], bool)
        result[name] = coverage(pts, radii, eyes, shapes, flags)
    return result


def stacked(refs, cuts):
    extent = np.array(list(refs.values())).reshape(-1, 3)
    lo, hi = extent.min(0) - .03, extent.max(0) + .03
    levels = [float(lo[2]), *[float(c['z']) for c in cuts], float(hi[2])]
    bounds = [[f'L{i}', [*lo[:2].tolist(), a], [*hi[:2].tolist(), b]]
              for i, (a, b) in enumerate(zip(levels, levels[1:]))]
    portals = []
    for i, cut in enumerate(cuts):
        if set(cut) != {'z', 'openings'}:
            raise ValueError('each cut requires z and openings')
        for low, high in cut['openings']:
            portals.append([f'L{i}', f'L{i+1}', 2, levels[i+1], low, high])
    validate(bounds, portals)
    return bounds, portals


def trace(shapes):
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, np.concatenate(list(shapes.values())).reshape(-1, 3, 3))

    def distance(src, d):
        # Keep the mesh alive for all queries.
        _ = mesh
        hit = scene.run(src.astype('f'), np.broadcast_to(d, src.shape).astype('f').copy(), output=1)
        return np.where(hit['geomID'] >= 0, hit['tfar'], np.inf)
    return distance


def clear_segments(distance, a, b):
    d = b - a
    lengths = np.linalg.norm(d, axis=1)
    unit = d / np.maximum(lengths, 1e-10)[:, None]
    unit[lengths == 0] = [0., 0., 1.]
    return ((distance(a, unit) >= lengths - .0005) & (distance(b, -unit) >= lengths - .0005))


def batches(m, n):
    # Bound temporary memory for long paths and large open chambers.
    for i in range(0, m, 256):
        for j in range(0, n, 256):
            yield slice(i, i + 256), slice(j, j + 256)


def aperture(distance, lo, hi, z, portals, eyes):
    x, y = np.meshgrid(*[np.arange(a + .05, b, .1) for a, b in zip(lo[:2], hi[:2])])
    p = np.stack([x.ravel(), y.ravel(), np.full(x.size, z)], axis=1)
    d = np.array([0, 0, 1.])
    up, down = distance(p - .25 * d, d), distance(p + .25 * d, -d)
    opened = np.isfinite(up) & np.isfinite(down) & (up > .50) & (down > .50)
    missed = opened & ~contains(p[:, :2], portals)
    cc, _ = ndimage.label(missed.reshape(x.shape))
    counts = np.bincount(cc.ravel())
    comp = []
    for i in (np.argsort(-counts[1:])[:8] + 1):
        if counts[i] < 4:
            break
        uv = p[cc.ravel() == i, :2]
        comp.append([int(counts[i]), uv.min(0).round(3).tolist(), uv.max(0).round(3).tolist()])
    q = p[missed]
    visible = np.zeros(len(q), bool)
    for s, t in batches(len(eyes), len(q)):
        a = np.repeat(eyes[s], len(q[t]), axis=0)
        b = np.tile(q[t], (len(eyes[s]), 1))
        visible[t] |= clear_segments(distance, a, b).reshape(len(eyes[s]), -1).any(axis=0)
    return dict(clear=int(opened.sum()), outside=len(q), largestMisses=comp,
                visibleFromEyes=int(visible.sum()), examples=q[visible][:4].round(4).tolist(),
                openPerPortal=[int(contains(p[opened, :2], [r]).sum()) for r in portals])


def sightlines(distance, names, eyes, z, portals):
    low, high = np.flatnonzero(eyes[:, 2] < z), np.flatnonzero(eyes[:, 2] >= z)
    seen, missing, witnesses = 0, 0, []
    used = np.zeros(len(portals), int)
    for s, t in batches(len(low), len(high)):
        a = np.repeat(low[s], len(high[t]))
        b = np.tile(high[t], len(low[s]))
        clear = clear_segments(distance, eyes[a], eyes[b])
        a, b = a[clear], b[clear]
        v = eyes[b] - eyes[a]
        xy = (eyes[a] + v * ((z - eyes[a, 2]) / v[:, 2])[:, None])[:, :2]
        miss = ~contains(xy, portals)
        seen += len(xy)
        missing += int(miss.sum())
        used += [int(contains(xy, [r]).sum()) for r in portals]
        for i in np.flatnonzero(miss)[:4 - len(witnesses)]:
            witnesses.append([names[a[i]], names[b[i]], eyes[a[i]].round(4).tolist(),
                              eyes[b[i]].round(4).tolist(), xy[i].round(4).tolist()])
    return dict(pairs=len(low) * len(high), clear=seen, missing=missing,
                usedByRays=used.tolist(), witnesses=witnesses)


def seam(distance, bounds, portals, i, refs, shapes, lines, names, eyes):
    name, lo, hi = bounds[i]
    z = hi[2]
    links = [r for r in portals if r[0] == name]
    crossings, shares = [], {}
    for key, (a, b) in refs.items():
        if a[2] < z < b[2]:
            t = np.concatenate([v[:, 2] for k, v in shapes.items() if k.startswith(key + '/')]).reshape(-1, 3)
            lower = int((t.max(axis=1) < z).sum())
            upper = int((t.min(axis=1) > z).sum())
            shares[key] = [lower, upper, len(t) - lower - upper]
    for k, line in lines.items():
        for a, b in zip(line, line[1:]):
            a, b = np.array([a, b]) + EYE
            if (a[2] < z) == (b[2] < z):
                continue
            uv = (a + (b - a) * (z - a[2]) / (b[2] - a[2]))[:2]
            crossings.append([k, uv.round(3).tolist(), bool(contains(uv[None], links)[0])])
    return dict(z=z, levelShares=shares, crossings=crossings,
                vertical=aperture(distance, lo, hi, z, links, eyes),
                interlevelLOS=sightlines(distance, names, eyes, z, links))


def observe(root, shell, spec):
    if not re.fullmatch('[A-Za-z0-9_-]+', shell):
        raise ValueError('invalid shell id')
    if not isinstance(spec, dict) or set(spec) - {'cuts', 'radiusUnits', 'states'}:
        raise ValueError('invalid room options')
    room = root / shell / 'room.json'
    record = json.loads(room.read_bytes())
    atlas = room.parent / 'atlas'
    revision = digest([atlas / k for k in ('city.json', 'city0.bin', 'city1.bin')])
    if record['shell'] != shell or revision != record['revision']:
        raise ValueError(f'{shell} room and atlas disagree')
    city = json.loads((atlas / 'city.json').read_bytes())
    targets, lines = programme(record, city)
    refs, shapes = geometry(atlas, city)
    bounds, portals = stacked(refs, spec.get('cuts', []))
    names, eyes = samples(targets, lines)
    lo, hi = bounds[0][1], bounds[-1][2]
    out = dict(shell=shell, revision=revision, recordSHA256=digest([room]),
               references=len(refs), chunks=len(shapes), triangles=sum(len(p)//3 for p in shapes.values()),
               bounds=bounds, portals=portals, radiusUnits=spec.get('radiusUnits', 256),
               light=scenarios(record['lights'], spec, eyes, shapes),
               loadDoors=[k for k in refs if k.split('/')[1] in ('Hatch', 'Leaf', 'Casement')],
               eyesOutside=[k for k, p in zip(names, eyes) if not np.all((p >= lo) & (p <= hi))])
    distance = trace(shapes) if portals else None
    out['seams'] = [seam(distance, bounds, portals, i, refs, shapes, lines, names, eyes)
                    for i in range(len(bounds) - 1)]
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path, help='roomset output or settlement rooms directory')
    cli.add_argument('plan', type=Path, help='JSON mapping shell IDs to room options')
    cli.add_argument('--out', required=True, type=Path, help='fresh JSON report')
    args = cli.parse_args()
    raw = args.plan.read_bytes()
    plan = json.loads(raw)
    if not isinstance(plan, dict) or not plan:
        cli.error('provide at least one shell')
    if args.out.exists():
        cli.error('use a fresh report path')
    results = {}
    for shell, spec in plan.items():
        results[shell] = observe(args.root, shell, spec)
        print(shell, len(results[shell]['seams']), 'seams', flush=True)
    report = dict(planSHA256=hashlib.sha256(raw).hexdigest(), rooms=results)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main()
