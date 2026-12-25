"""Independent check of the detached Canal25 room. Run from work/Thorn.

Supply --control and --room paths to baked HomeThorn_Canal25 folders,
--writer path to nifwrite, --out fresh JSON file. Set RECAST and add the
game checkout to PYTHONPATH. Only temporary diagnostic NIFs are written.
Use --source-only instead of --writer for intermediate failures.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np

sys.path.insert(0, str(Path.cwd() / 'src'))
import bearing
import clearance
import door_pairs
import export
import packcheck
import room_occupancy
import roomcheck as nav
from uvpack import area2


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(folder):
    atlas = folder / 'atlas'
    room = nav.read(folder / 'room.json')
    city = nav.read(atlas / 'city.json')
    files = [atlas / f for f in ('city.json', 'city0.bin', 'city1.bin')]
    require(room['revision'] == nav.digest(files), 'stale geometry')
    require(room['shell'] == 'HomeThorn_Canal25', 'wrong shell')
    require([r[0] for r in city['layout']] == [room['shell'], 'Leaf'], 'unexpected references')
    return room, city


def compare_part(raw, decoded):
    require(len(raw) == len(decoded), 'lost corners')
    xyz = decoded['xyz'] / 70
    position = float(abs(raw[:, :3] - xyz).max())
    require(position < 1.e-6, 'altered position')
    normal = raw[:, 3:6] / np.linalg.norm(raw[:, 3:6], axis=1, keepdims=True)
    error = float(abs(normal - (decoded['normal'] / 127.5 - 1)).max())
    require(error < .009, 'altered normal')
    uv = raw[:, 6:].copy()
    uv[:, 1] = 1 - uv[:, 1]
    packed = decoded['uv'].astype('f')
    before = area2(uv.reshape(-1, 3, 2))
    after = area2(packed.reshape(-1, 3, 2))
    require((before * after > 0).all(), 'UV collapse or flip')
    phase = (packed - uv) - np.rint(packed - uv)
    return dict(triangles=len(xyz)//3, positionErrorM=position,
                normalError=error, minUVArea2=float(abs(after).min()),
                maxUVPhaseError=float(abs(phase).max()))


def source_meshes(folder, city):
    atlas = folder/'atlas'
    meshes = {'sourceCollision': nav.geometry(atlas, city, 'collision')}
    for level,name in enumerate(('sourceNear','sourceMid')):
        source = np.memmap(atlas/f'city{level}.bin','<f4','r').reshape(-1,8)
        pieces = []
        for key,x,y,z,a,_,*scale in city['layout']:
            for _,i,n in city['pieces'][key][str(level)]:
                v = source[i//32:i//32+n,:3]
                pieces.append((v @ (np.diag(scale) @ nav.frame(a).T) + [x,y,z]).reshape(-1,3,3))
        meshes[name] = np.concatenate(pieces).astype('f')
    return meshes


def decode(folder, city, temp, writer):
    """Decode indexed corners and physical hulls. Keep order for SAT diagnostics."""
    sources = [np.memmap(folder/'atlas'/f'city{level}.bin', '<f4', 'r').reshape(-1, 8)
               for level in (0, 1)]
    bundle = city, sources.__getitem__, temp, writer
    meshes = {k: [] for k in ('nativeNear', 'nativeMid', 'nativeCollision')}
    results = {}
    for key, x, y, z, yaw, _, *scale in city['layout']:
        require(scale == [1, 1, 1], 'unit room scale required')
        info = city['pieces'][key]
        def place(vertices):
            return (vertices.reshape(-1, 3, 3) @ nav.frame(yaw).T + [x, y, z]).astype('f')
        for level, name in enumerate(('Near', 'Mid')):
            rec = export.bake(key, np.ones(3), level, bundle=bundle)
            path = temp / (rec[0] + '.nif')
            parts, hulls, layers = packcheck.decode(path)
            require(set(parts) == {m for m, *_ in info[str(level)]}, 'material changed')
            materials = {}
            for mat, offset, count in info[str(level)]:
                src = sources[level][offset//32:offset//32+count]
                part = parts[mat]
                materials[mat] = compare_part(src, part)
                meshes['native'+name].append(place(part['xyz']/70))
            err = 0.
            if level:
                require(not len(hulls), 'unexpected mid hulls')
            elif info['hulls']:
                # Compare eight vertices per box independently of triangle diagonal.
                boxes = np.array([room_occupancy.CUBE*h[3:6] @ np.reshape(h[6:], (3,3)).T
                                  + h[:3] for h in info['hulls']])
                native = np.array(hulls).reshape(len(boxes), 36, 3)/70
                dist = np.linalg.norm(native[:, :, None] - boxes[:, None], axis=-1)
                err = float(max(dist.min(1).max(), dist.min(2).max()))
                require(err < .0001, 'collision box mismatch')
                meshes['nativeCollision'].append(place(native))
            results[key+name] = dict(sha256=digest(path), shapes=rec[1], vertices=rec[2],
                triangles=rec[3], collisionTriangles=rec[4], bytes=rec[6], materials=materials,
                collisionErrorM=err, layers=sorted(set(map(int, layers))))
    return results, {k: np.concatenate(v) for k, v in meshes.items()}


def ray_heights(tri, origins, sign):
    if not len(tri):
        return np.full(len(origins), np.nan)
    scene = nav.EmbreeScene()
    mesh = nav.TriangleMesh(scene, np.ascontiguousarray(tri, 'f'))
    hits = scene.run(origins.astype('f'), np.tile([0., 0., sign], (len(origins), 1)).astype('f'), output=1)
    return np.where(hits['geomID'] >= 0, origins[:, 2]+sign*hits['tfar'], np.nan)


def span(values):
    finite = values[np.isfinite(values)]
    return dict(samples=len(values), missed=len(values)-len(finite),
                range=[round(float(x),6) for x in (finite.min(), finite.max())] if len(finite) else [])


def rib_bearing(tri):
    # Opposed faces can be buried. Isolate nearly horizontal faces by height
    # and measure separately before subtracting. A positive value is air.
    result = {}
    low, high = tri[:,:,2].min(1), tri[:,:,2].max(1)
    def faces(z):
        return tri[(low > z-.009) & (high < z+.009)]
    for x in (-1.6, 1.6):
        for y in (-2.96, 2.96):
            origins = np.array([[x+u, y+v, 2.72] for u in np.linspace(-.075,.075,9)
                                for v in np.linspace(-.09,.09,11)])
            rib = ray_heights(faces(2.76), origins, 1)
            cap = ray_heights(faces(2.78), origins, 1)
            result[f'{x},{y}'] = dict(ribSoffitM=span(rib), capTopM=span(cap),
                                      gapMm=span((rib-cap)*1000))
    return result


def ledge_bearing(tri, city, key):
    # Inward centres and yaws come from the nine placed daylight sockets.
    # Probe inset grids clear of the wall face, apron, and the pier ends.
    probes = []
    for role, x, y, _, yaw in city['pieces'][key]['sockets']:
        if role != 'daylight':
            continue
        frame = nav.frame(yaw)
        for dx in (-.457, .457):
            probes.extend([frame @ [dx+u, v-.254, .90] + [x, y, 0]
                           for u in np.linspace(-.067,.067,9)
                           for v in np.linspace(.209,.267,7)])
    require(len(probes) == 9*2*9*7, 'changed window count')
    low, high = tri[:,:,2].min(1), tri[:,:,2].max(1)
    def surface(z):
        faces = tri[(low > z-.009) & (high < z+.009)]
        return ray_heights(faces, np.array(probes), 1)
    sill, corbel = surface(.926), surface(.964)
    return dict(undersideM=span(sill), supportM=span(corbel), gapMm=span((sill-corbel)*1000))


def survey(tri, room, city, data, driver, mode):
    collision = mode.endswith('Collision')
    if mode.endswith('Mid'):
        city = dict(city, pieces={k: {**v, '0': v['1']} for k,v in city['pieces'].items()})
    slots = clearance.reservations(room)
    hits = clearance.contacts(tri, city, 'collision' if collision else 'render', slots, .003)
    blocked = [k for k, v in hits.items() if any(h['intersections'] or h.get('insideSolid') for h in v)]
    floor = {}
    lo, hi = tri.min(1), tri.max(1)
    for slot in slots:
        local = bearing.nearby(tri, lo, hi, slot)
        _, half, _ = clearance.box(slot)
        z, samples = bearing.sample(local, bearing.grid(half))
        floor[slot['role']] = dict(samples, gapMm=span(-1000*z))
    paths = {**data['paths'], **door_pairs.inside(room)}
    scans = {}
    for use, mesh in [('empty', tri), ('occupied', np.concatenate([tri, data['solids']]))]:
        scan = nav.validate(mesh, driver, 4, data['markers'], paths, room['shell'])
        samples = [nav.samples(route['path']) for route in scan.get('routes',{}).values() if route['path']]
        if samples:
            p = np.concatenate(samples) + [0, 0, .7]
            gap = ray_heights(mesh, p, 1) - ray_heights(mesh, p, -1)
            scan['sampledCentreHeadroomM'] = span(gap)
        scans[use] = scan
    out = dict(clearance=hits, blocked=blocked, support=floor, routes=scans,
               triangles=len(tri), sha256=sha256(tri.tobytes()).hexdigest())
    # Report protruding source and exported corners on every side. Separate
    # small surface wear from projections through a party wall.
    corners = tri.reshape(-1,3)
    out['boundary'] = {}
    for side, axis, limit, sign in [('west',0,4.8,-1), ('east',0,4.8,1),
                                    ('south',1,3.2,-1), ('north',1,3.2,1)]:
        exceed = (sign*corners[:,axis]-limit)*1000
        out['boundary'][side] = dict(over10mm=int((exceed>10).sum()),
            maximumMm=round(float(exceed.max()),3),
            worstM=corners[exceed.argmax()].astype(float).round(6).tolist())
    out['bearing'] = rib_bearing(tri)
    out['windowLedges'] = ledge_bearing(tri, city, room['shell'])
    if not collision:
        # Run equal independent crown and spring lines away from end-wall finishes.
        out['vaultM'] = {str(x):span(ray_heights(tri, np.array([[x,y,1.9]
                         for y in np.linspace(-2.6,2.6,53)]), 1))
                         for x in (-3.2, -1.6, 0, 1.6, 3.2)}
    return out


def run(control, folder, writer):
    old, prior = read(control)
    room, city = read(folder)
    key = room['shell']
    data = room_occupancy.claims(room, city)
    checks = {k: old.get(k)==room.get(k) for k in
              ('arrival','slot','transform','exteriorPose','reserves','checks','routes','services')}
    checks['references'] = city['layout']==prior['layout']
    sockets = {k:Counter(map(tuple,c['pieces'][key]['sockets']))
               for k,c in [('before', prior), ('after', city)]}
    result = dict(checker=digest(Path(__file__)), writer=digest(writer) if writer else None, revision=room['revision'],
                  control=old['revision'], room=digest(folder/'room.json'), unchanged=checks,
                  socketsRemoved=list((sockets['before']-sockets['after']).elements()),
                  socketsAdded=list((sockets['after']-sockets['before']).elements()),
                  markers=data['markers'], objects=data['objects'], conflicts=data['conflicts'],
                  actorM=dict(height=nav.HEIGHT, radius=nav.RADIUS, step=nav.STEP, grid=16/280))
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        result['recast'], driver = nav.recast(temp)
        meshes = source_meshes(folder, city)
        if writer:
            initial, _ = decode(control, prior, temp/'before', writer)
            final, native = decode(folder, city, temp/'after', writer)
            for k in ('LeafNear','LeafMid'):
                require(initial[k]==final[k], 'door mesh changed')
            result['controlCost'] = {k:{m:r[m] for m in ('sha256','shapes','triangles','vertices',
                                     'collisionTriangles','bytes')} for k,r in initial.items()}
            result['native'] = final
            meshes.update(native)
        result['scans'] = {k:survey(t, room, city, data, driver, k) for k,t in meshes.items()}
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ('control','room','out'):
        cli.add_argument('--'+flag, type=Path, required=True)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument('--writer',type=Path)
    mode.add_argument('--source-only',action='store_true')
    args = cli.parse_args()
    require(__debug__, 'native readback assertions must be enabled')
    result = run(args.control, args.room, args.writer.resolve() if args.writer else None)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as dest:
        json.dump(result, dest, indent=1, allow_nan=False)
        dest.write('\n')
    for k,r in result['scans'].items():
        print(k, r['blocked'], {m:s['issues'] for m,s in r['routes'].items()},
              [b['gapMm'] for b in r.get('bearing',{}).values()])
