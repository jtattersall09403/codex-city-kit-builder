"""Check packed hulls against the preview and game water planes in both LODs."""
import argparse
import json
from pathlib import Path
import sys

from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np


# Native dimensions of the packed hull, before placement scale. Only the
# wicker platform counts as the working surface of the open log raft.
SECTIONS = {
    'Canoe': (6.32, 1.31), 'Wherry': (7.144, 1.84),
    'Ferry': (8.067, 2.087), 'Float': (10.25, 1.637),
    'TailRaft': (2.72, 1.46), 'Coaster': (17.6, 4.8), 'Lighter': (12.89, 3.66)
}
TYPES = {**{k: k for k in SECTIONS}, 'coaster': 'Coaster',
         'lighter': 'Lighter', 'visiting twin canoe': 'Float'}
OPEN = {'Canoe', 'Wherry', 'Ferry', 'Float'}


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def triangles(city, stream, key, level):
    rows = city['pieces'][key][str(level)]
    require(rows, f'{key} has no level {level} geometry')
    chunks = []
    for material, offset, count in rows:
        require(offset >= 0 and offset % 32 == 0 and count > 0 and count % 3 == 0,
                f'invalid {key}/{material} block')
        start = offset // 32
        require(start + count <= len(stream), f'truncated {key}/{material} block')
        chunks.append(stream[start:start + count, :3])
    tri = np.vstack(chunks).reshape(-1, 3, 3)
    require(np.isfinite(tri).all(), f'non-finite {key} geometry')
    return tri


def matrix(row):
    _, x, y, z, yaw, _, sx, sy, sz = row
    require(np.isfinite([x, y, z, yaw, sx, sy, sz]).all() and min(sx, sy, sz) > 0,
            f'invalid transform for {row[0]} in {row[5]}')
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([[c*sx, s*sx], [-s*sy, c*sy]])


class Surface:
    """Keep rays local to the mesh to avoid loss of precision in far cells."""
    def __init__(self, tri):
        require(len(tri), 'empty ray surface')
        self.scene = EmbreeScene()
        self.geometry = TriangleMesh(self.scene, np.ascontiguousarray(tri, dtype='f'))
        self.start = np.float32(tri[:, :, 2].max() + 1.)

    def z(self, xy, below=None):
        origin = np.empty((len(xy), 3), dtype='f')
        start = self.start if below is None else np.float32(below)
        origin[:, :2], origin[:, 2] = xy, start
        direction = np.zeros_like(origin)
        direction[:, 2] = -1
        hit = self.scene.run(origin, direction, output=1)
        h = np.where(hit['geomID'] >= 0, start - hit['tfar'], np.nan).astype(float)
        if below is not None:
            # A ray launched inside solid timber exits its underside. Do not
            # turn the buried foot of a through-mast or frame into open water.
            return h, hit['Ng'][:, 2] < 0
        return h


def grid(row, pitch):
    key = row[0]
    length, beam = SECTIONS[key]
    dx, dy = pitch / row[6], pitch / row[7]
    x = np.arange(-length/2 + dx/2, length/2, dx)
    y = np.arange(-beam/2 + dy/2, beam/2, dy)
    require(len(x) and len(y), 'sample pitch too coarse')
    for start in range(0, len(x), 96):
        a, b = np.meshgrid(x[start:start+96], y)
        t = a * 2 / length
        if key in OPEN:
            radial = beam/2 * (1 - .864 * np.abs(t)**2.6)
            half = .77 * radial - .003
        elif key == 'TailRaft':
            half = beam/2 - .003
        else:
            half = beam/2 * np.where(t < 0, 1-.949*np.abs(t)**2.75, 1-.449*t**3) - .033
        inside = np.abs(b) < half
        xy = np.column_stack((a[inside], b[inside]))
        if len(xy):
            # A second projection below the thwarts checks the sole even
            # under a canopy, mast, or raised seat. Stay inside its taper.
            core = None
            if key in OPEN:
                # The end post is solid from below the waterline through
                # the rim. End the low ray grid at its inboard face.
                core = ((np.abs(xy[:, 1]) < .60*radial[inside]) &
                        (np.abs(xy[:, 0]) < .496*length - .047))
            yield xy, core


def inspect(row, tri, water, plane, pitch, game):
    key, x, y, z, _, name, *scale = row
    transform = matrix(row)
    inverse = np.linalg.inv(matrix(plane))
    top = Surface(tri)
    minimum = np.inf
    sampled = missing = flooded = hidden = 0
    mismatch = 0.
    for xy, core in grid(row, pitch):
        world = xy @ transform + (x, y)
        water_xy = (world - plane[1:3]) @ inverse
        preview = water.z(water_xy)*plane[8] + plane[3]
        require(np.isfinite(preview).all(), f'{name} outside preview water mesh')
        mismatch = max(mismatch, float(np.abs(preview - game).max()))
        level = np.maximum(preview, game)
        relief = top.z(xy) * scale[2] + z - level
        sampled += len(relief)
        flooded += int(np.count_nonzero(relief <= 0))
        if core is not None and core.any():
            h, inside = top.z(xy[core], below=.24)
            low = h * scale[2] + z - level[core]
            low[inside] = relief[core][inside]
            hidden += int(np.count_nonzero((low <= 0) & (relief[core] > 0)))
            relief[core] = np.minimum(relief[core], low)
        finite = np.isfinite(relief)
        missing += int(np.count_nonzero(~finite))
        if finite.any():
            minimum = min(minimum, float(relief[finite].min()))
    faults = []
    if not sampled or missing:
        faults.append('incomplete hull surface')
    if mismatch > .001:
        faults.append('preview and game datum disagree')
    if minimum <= 0:
        faults.append('flooded')
    elif (key in OPEN or key == 'TailRaft') and minimum < .100:
        faults.append('less than 100 mm dry reserve')
    if z + float(tri[:, :, 2].min()) * scale[2] >= game:
        faults.append('hull above water')
    return dict(name=name, key=key, pose=row[1:5], scale=scale,
                samples=sampled, misses=missing, waterErrorM=round(mismatch, 6),
                floodedM2=round(flooded*pitch**2, 6), hiddenM2=round(hidden*pitch**2, 6),
                depthM=round(max(0., -minimum), 6),
                clearanceM=round(minimum, 6) if np.isfinite(minimum) else None,
                failures=faults)


def audit(atlas, fleet, pitch=.005, game=0.):
    require(.001 <= pitch <= .02 and np.isfinite(game), 'invalid pitch or water datum')
    city = json.loads((Path(atlas)/'city.json').read_bytes())
    inventory = json.loads(Path(fleet).read_bytes())
    manifest = {item['name']: item for item in inventory}
    require(manifest and len(manifest) == len(inventory), 'missing or duplicate vessel names')
    planes = [row for row in city['layout'] if row[0] == 'Water']
    require(len(planes) == 1, 'expected one regional Water placement')
    plane = planes[0]
    hulls = [r for r in city['layout'] if r[0] in SECTIONS]
    require({r[5] for r in hulls} == set(manifest), 'fleet and hull names differ')
    for name, item in manifest.items():
        rows = [r for r in hulls if r[5] == name]
        key = TYPES.get(item['type'])
        count = 2 if item['type'] == 'visiting twin canoe' else 1
        require(len(rows) == count and all(r[0] == key for r in rows), f'{name} wrong hulls')
        require(np.allclose(np.mean([r[1:4] for r in rows], axis=0), item['centre'],
                            atol=.001, rtol=0), f'{name} off survey')
        for r in rows:
            require(abs(np.sin((r[4]-item.get('yaw', 0.))/2)) < .0001, f'{name} wrong yaw')
        if count == 2:
            sep = np.asarray(rows[0][1:3]) - rows[1][1:3]
            local = sep @ np.linalg.inv(matrix(rows[0]))
            require(abs(local[0]) < .001 and abs(abs(local[1])-3.16) < .001,
                    f'{name} wrong float separation')
    results = []
    for level in (0, 1):
        stream = np.memmap(Path(atlas)/f'city{level}.bin', mode='r', dtype='<f4').reshape(-1, 8)
        water = Surface(triangles(city, stream, 'Water', level))
        for row in hulls:
            tri = triangles(city, stream, row[0], level)
            result = inspect(row, tri, water, plane, pitch, game)
            results.append(dict(lod=level, **result))
    return dict(gameWaterM=game, pitchM=pitch, vessels=len(manifest), hulls=len(hulls),
                failures=sum(bool(r['failures']) for r in results), checks=results)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--atlas', type=Path, default=Path('atlas'))
    parser.add_argument('--fleet', type=Path, default=Path('survey/fleet.json'))
    parser.add_argument('--out', type=Path, default=Path('Review/waterline.json'))
    parser.add_argument('--pitch', type=float, default=.005)
    parser.add_argument('--game-water', type=float, default=0.,
                        help='game water elevation in local metres relative to the export anchor')
    args = parser.parse_args(argv)
    try:
        report = audit(args.atlas, args.fleet, args.pitch, args.game_water)
    except (KeyError, TypeError, ValueError, OSError, IndexError) as exc:
        print(f'waterline check failed: {exc}', file=sys.stderr)
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    for item in report['checks']:
        if item['failures']:
            print(item['name'], item['key'], item['lod'], item['failures'], file=sys.stderr)
    print(report['vessels'], 'vessels,', len(report['checks']), 'hull checks,',
          report['failures'], 'failed')
    return int(report['failures'] != 0)


if __name__ == '__main__':
    sys.exit(main())
