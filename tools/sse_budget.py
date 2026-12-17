"""Measure packed source geometry for the Skyrim SE exporter with NumPy alone.

    python tools/sse_budget.py work/Gideon --anchor -242503.7 -450.6 --out outside
    python tools/sse_budget.py work/Gideon/atlas/rooms/Home29 --out home
    python tools/sse_budget.py trial --cameras work/Gideon/survey/views.json

Supply one city or one local room. Use a new output directory for the full
views, cells, pieces and materials CSVs. Without --out only JSON goes to stdout.
Use the same cameras, anchor, radius and aspect ratio to compare builds.

One batch means one source BSTriShape per material chunk per placed reference.
Draw calls need in-game measurement. The near area is a planning scenario.
Cells use pivots for ownership, bounds for overlap and neighbourhood membership.
Whole-reference and individual batch frusta are separate estimates. A large
shell can dominate the first even from a small room. Geometry touching a plane
is included. No occlusion, visibility portals, fade, clip distances, generated
world LOD, shadows, actors, extra passes or frame timing are simulated.

When submission dominates, compare repeated fixed groups in the same cell with
consolidate.py and packcheck.py. Check the worst views and bytes as well as
medians. Preserve independent doors and lamps. Keep buried-face removal limited
to proven closed opaque stock. Neither grouping nor culling changes the need
for in-game tests across cell boundaries with representative light and traffic.
The vertex count is an upper bound before attribute welding. Check tiny trim
and long spans in actual NIF readback for UV winding, precision and tangents.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
import os
from pathlib import Path

if __name__ == '__main__':
    os.environ['OPENBLAS_NUM_THREADS'] = '1'
    os.environ['MKL_NUM_THREADS'] = '1'

import numpy as np

# targets/skyrim-se/export.py splits each group before deduplicating its
# corners. writer.cpp checks both counts. nifly Geometry.hpp BSTriShape uses
# uint16 vertices and uint32 triangles. The writer's triangle cap is stricter.
CORNERS = 60_000
WRITER_LIMIT = 65_535
UNITS, CELL = 70, 4096
NO_MESH = {'StoneSeat', 'Strongbox', 'Land', 'Water'}
COST = ('nearTris', 'nearBatches', 'farTris', 'farBatches', 'collisionBoxes')


def costs(values):
    return dict(zip(COST, map(int, values)))


def cell(xy, anchor):
    return np.floor((np.asarray(xy) * UNITS + anchor) / CELL).astype(np.int64)


def read_atlas(folder):
    raw = (folder/'city.json').read_bytes()
    digest = hashlib.sha256(raw)
    city = json.loads(raw)
    blocks = defaultdict(list)
    copies = Counter(r[0] for r in city['layout'])
    materials = []
    for level in (0, 1):
        spans = []
        for key, piece in city['pieces'].items():
            for mat, offset, count in piece[str(level)]:
                if (type(offset) is not int or type(count) is not int or offset < 0
                        or offset % 32 or count <= 0 or count % 3):
                    raise ValueError(f'{key}/{mat} invalid packed span')
                spans.append((offset, count, key, mat))
        # Read each byte once, including skipped terrain, to reproduce roomset's
        # digest. Keep at most one writer chunk in memory during the scan.
        with (folder/f'city{level}.bin').open('rb') as stream:
            for offset, count, key, mat in sorted(spans):
                if stream.tell() != offset:
                    raise ValueError(f'{key}/{mat} gap or overlap in stream {level}')
                for start in range(0, count, CORNERS):
                    n = min(CORNERS, count-start)
                    data = stream.read(32*n)
                    if len(data) != 32*n:
                        raise ValueError(f'{key}/{mat} truncated stream {level}')
                    digest.update(data)
                    if key in NO_MESH:
                        continue
                    vertices = np.frombuffer(data, '<f4').reshape(-1, 8)
                    if not np.isfinite(vertices).all():
                        raise ValueError(f'{key}/{mat} non-finite geometry')
                    if n > WRITER_LIMIT or n//3 > WRITER_LIMIT:
                        raise ValueError(f'{key}/{mat} exceeds writer limits')
                    # Reduce contiguous coordinate runs instead of striding
                    # over UVs and normals six times on each large chunk.
                    xyz = np.ascontiguousarray(vertices[:, :3].T)
                    blocks[key].append((level, n//3, xyz.min(1), xyz.max(1)))
                if key not in NO_MESH:
                    parts = (count+CORNERS-1)//CORNERS
                    materials.append(dict(piece=key, material=mat, level=level, copies=copies[key],
                                          triangles=count//3, batches=parts,
                                          peakBatchVerticesUpperBound=min(count, CORNERS),
                                          lastBatchTris=((count-1) % CORNERS + 1)//3,
                                          placedTris=copies[key]*count//3,
                                          placedBatches=copies[key]*parts))
            if stream.read(1):
                raise ValueError(f'unclaimed bytes in stream {level}')
    return city, digest.hexdigest(), blocks, materials


def placement_scale(key, x, y, z):
    if min(x, y, z) <= 0:
        raise ValueError(f'{key} non-positive scale')
    if x == y == z:
        return np.full(3, x)
    if key in ('Creeper', 'Ivy') and x == y:
        return x*np.array([1., 1., round(z/x, 2)])
    return np.round([x, y, z], 5)


def assemble(city, blocks):
    templates = {}
    for key, parts in blocks.items():
        level, tri, low, high = map(np.asarray, zip(*parts))
        low, high = low.astype(float), high.astype(float)
        totals = [v for i in (0, 1) for v in (tri[level == i].sum(), (level == i).sum())]
        totals.append(len(city['pieces'][key].get('hulls', [])))
        templates[key] = (level, tri, (low+high)/2, (high-low)/2, totals)

    refs, packets, parents, pivots, charges = [], [], [], [], []
    names = []
    for key, x, y, z, angle, _, sx, sy, sz in city['layout']:
        if key in NO_MESH:
            continue
        if key not in templates or not templates[key][-1][0]:
            raise ValueError(f'{key} missing placed near geometry')
        if not np.isfinite([x, y, z, angle, sx, sy, sz]).all():
            raise ValueError(f'{key} non-finite transform')
        level, tri, ctr, half, totals = templates[key]
        c, s = math.cos(angle), math.sin(angle)
        matrix = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) * placement_scale(key, sx, sy, sz)
        mid = ctr @ matrix.T + [x, y, z]
        ext = half @ abs(matrix.T)
        low, high = (mid-ext).min(0), (mid+ext).max(0)
        parents.extend([len(refs)]*len(tri))
        refs.append([*(low+high)*.5, *(high-low)*.5])
        packets.append(np.column_stack((mid, ext, level, tri)))
        pivots.append([x, y])
        names.append(key)
        charges.append(totals)
    if not refs:
        raise ValueError('no physical references')
    return names, np.array(refs), np.array(charges), np.array(pivots), np.vstack(packets), np.array(parents)


def camera(pose, aspect):
    eye, aim, lens = pose
    eye = np.asarray(eye, dtype=float)
    aim = np.asarray(aim, dtype=float)
    if (eye.shape != (3,) or aim.shape != (3,) or not np.isfinite([*eye, *aim, lens]).all()
            or not lens or np.array_equal(eye, aim)):
        raise ValueError('invalid camera')
    direction = aim-eye
    f = direction/np.linalg.norm(direction)
    right = np.cross(f, [0, 0, 1] if f[0] or f[1] else [0, 1, 0])
    right /= np.linalg.norm(right)
    up = np.cross(right, f)
    planes = np.array([f, right, -right, up, -up])
    span = np.array([0, 1, 1, 1/aspect, 1/aspect])
    if lens > 0:
        planes += (18/lens)*span[:, None]*f
    offset = -planes @ eye
    if lens < 0:
        offset += (-lens/2)*span
    return np.vstack((planes.T, abs(planes.T))), offset


def visible(boxes, planes, offset):
    return np.all(boxes @ planes >= -offset, axis=1)


def cameras(root, files, room):
    if not files and room is not None:
        return room['views']
    if not files:
        files = [root/'survey'/f for f in ('views.json', 'checks.json')]
        files = [p for p in files if p.is_file()]
    result = {}
    for path in files:
        for label, pose in json.loads(path.read_text()).items():
            if label in result and result[label] != pose:
                raise ValueError(f'conflicting poses for {label}')
            result[label] = pose
    return result


def quantiles(values):
    return dict(zip(('median', 'p95', 'maximum'), np.percentile(values, [50, 95, 100]).tolist()))


def measure(root, anchor=(0., 0.), radius=2, aspect=4/3, files=()):
    root = Path(root)
    if (len(anchor) != 2 or not np.isfinite(anchor).all() or radius < 0
            or not math.isfinite(aspect) or aspect <= 0):
        raise ValueError('invalid anchor, radius or aspect ratio')
    roomfile = root/'room.json'
    room = json.loads(roomfile.read_text()) if roomfile.is_file() else None
    city, revision, blocks, materials = read_atlas(root/'atlas')
    if room is not None and room.get('revision') != revision:
        raise ValueError('room geometry revision mismatch')
    poses = cameras(root, files, room)
    names, refs, charge, pivot, packets, owner = assemble(city, blocks)
    copies = Counter(names)
    pieces = []
    for key, i in {k: j for j, k in enumerate(names)}.items():
        pieces.append(dict(piece=key, copies=copies[key], **costs(charge[i]),
                           placedNearTris=int(charge[i, 0])*copies[key],
                           placedNearBatches=int(charge[i, 1])*copies[key]))

    # A room is one interior CELL independent of its position in metres.
    if room:
        low = high = home = np.zeros_like(pivot, dtype=int)
        cells = {(0, 0)}
    else:
        low = cell(refs[:, :2]-refs[:, 3:5], anchor)
        high = cell(refs[:, :2]+refs[:, 3:5], anchor)
        # stage.py rounds the placement to four decimals in world units
        # before selecting the owning cell. Keep full precision for bounds.
        home = np.floor(np.round(pivot*UNITS+anchor, 4)/CELL).astype(np.int64)
        cells = set(map(tuple, home))
        for (x0, y0), (x1, y1) in zip(low, high):
            cells.update((x, y) for x in range(x0, x1+1) for y in range(y0, y1+1))
        cells.update(tuple(cell(pose[0][:2], anchor)) for pose in poses.values())

    def intersects(where, r):
        return ((high >= np.asarray(where)-r) & (low <= np.asarray(where)+r)).all(axis=1)

    results = []
    for x, y in sorted(cells):
        for basis, mask in [('pivot', (home == [x, y]).all(1)),
                            ('touching', intersects((x, y), 0)),
                            ('neighbourhood', intersects((x, y), radius))]:
            if room and basis != 'pivot':
                continue
            results.append(dict(x=int(x), y=int(y), basis='interior' if room else basis,
                                refs=int(mask.sum()), **costs(charge[mask].sum(0))))

    batches = np.ascontiguousarray(packets[:, :6])
    far_block = packets[:, 6].astype(bool)
    triangles = packets[:, 7].astype(np.int64)
    views = []
    for label, pose in poses.items():
        planes, offset = camera(pose, aspect)
        where = (0, 0) if room else tuple(cell(pose[0][:2], anchor))
        detailed = intersects(where, radius)
        kept = visible(refs, planes, offset)
        near = kept & detailed
        far = kept & ~detailed
        totals = charge[near].sum(0)[:2].tolist() + charge[far].sum(0)[2:4].tolist()
        # Keep the same LOD decision for every shape in its parent reference.
        use = kept[owner] & (far_block != detailed[owner])
        indices = np.flatnonzero(use)
        ix = indices[visible(batches[indices], planes, offset)]
        far_ix = far_block[ix]
        n, b, f, d = totals
        views.append(dict(view=label, lens=pose[2], x=int(where[0]), y=int(where[1]),
                          nearRefs=int(near.sum()), farRefs=int((far & (charge[:, 2] > 0)).sum()),
                          missingFarRefs=int((far & (charge[:, 2] == 0)).sum()),
                          nearTris=n, nearBatches=b, farTris=f, farBatches=d,
                          combinedTris=n+f, combinedBatches=b+d,
                          blockNearTris=int(triangles[ix[~far_ix]].sum()),
                          blockNearBatches=int((~far_ix).sum()),
                          blockFarTris=int(triangles[ix[far_ix]].sum()),
                          blockFarBatches=int(far_ix.sum()),
                          blockTris=int(triangles[ix].sum()), blockBatches=len(ix)))
    metrics = {}
    if views:
        for field in ('nearTris', 'nearBatches', 'farTris', 'farBatches',
                      'combinedTris', 'combinedBatches', 'blockTris', 'blockBatches'):
            metrics[field] = dict(**quantiles([v[field] for v in views]),
                                  peakView=max(views, key=lambda v: v[field])['view'])
    summary = dict(revision=revision, shell=room['shell'] if room else None,
                   camerasSHA256=hashlib.sha256(json.dumps(poses, sort_keys=True).encode()).hexdigest(),
                   anchor=None if room else list(anchor), cellRadius=None if room else radius,
                   horizontalSensorMM=36, aspect=aspect, views=len(views), physicalRefs=len(refs),
                   excluded=dict(Counter(r[0] for r in city['layout'] if r[0] in NO_MESH)),
                   whole=costs(charge.sum(0)), viewCosts=metrics,
                   referencesWithoutFar=int((charge[:, 2] == 0).sum()),
                   writer=dict(inputCornersPerBlock=CORNERS, vertexLimit=WRITER_LIMIT,
                               triangleLimit=WRITER_LIMIT, vertexUpperBound=int(triangles.max())*3,
                               nearTrisPerPlacedBlock=quantiles(triangles[~far_block]),
                               farTrisPerPlacedBlock=quantiles(triangles[far_block]) if far_block.any() else None,
                               splitMaterialGroups=sum(v['batches'] > 1 for v in materials if v['copies'])),
                   scope='Packed source AABBs. Near if bounds touch the camera cell neighbourhood. '
                         'Rooms use near only. Far is potential LOD source. Batches are shapes before engine '
                         'culling or passes. No terrain, water, proxies, occlusion or timing.')
    return summary, dict(views=views, cells=results, pieces=pieces, materials=materials)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('root', type=Path, help='build or room containing atlas/city.json and both binary streams')
    cli.add_argument('--anchor', type=float, nargs=2, default=(0., 0.), help='world XY of the survey origin, game units')
    cli.add_argument('--radius', type=int, default=2, help='near neighbourhood in exterior cells each way')
    cli.add_argument('--aspect', type=float, default=4/3, help='camera width divided by height')
    cli.add_argument('--cameras', action='append', type=Path, help='pose dictionary replacing built-in views, repeatable')
    cli.add_argument('--out', type=Path, help='new folder for summary.json and CSV tables')
    args = cli.parse_args()
    summary, tables = measure(args.root, args.anchor, args.radius, args.aspect, args.cameras)
    report = json.dumps(summary, indent=2)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, rows in tables.items():
            if rows:
                with (args.out/(name+'.csv')).open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
        (args.out/'summary.json').write_text(report+'\n')
    print(report)


if __name__ == '__main__':
    main()
