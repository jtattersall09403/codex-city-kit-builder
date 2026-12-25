"""Export a game-profile new-site build and optional independent rooms into a fresh folder.

The exterior is packed by pack.py's policy and read back against the modular
meshes before anything is kept. --modular keeps one mesh per piece for editing.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import numpy as np

HERE = Path(__file__).resolve().parent
if HERE.name == 'skyrim-se':
    for folder in ('kits/materials', 'kits/core', 'kits/blackwood', 'review'):
        sys.path.insert(0, str(HERE.parents[1]/folder))
import export
import finish
import leaf_transfer
import reservations

FILES = ('city.json', 'city0.bin', 'city1.bin')
CORNERS = np.array(list(product((-.5, .5), repeat=3)))
UNIT = 70
CELL = 4096


def check(condition, *message):
    if not condition:
        raise ValueError(message)


def key(name):
    check(re.fullmatch('[a-zA-Z0-9_-]+', name), 'Unsafe stock or cell name', name)
    return name


def load(path):
    def unique(pairs):
        result = dict(pairs)
        check(len(result) == len(pairs), 'Duplicate key in', path)
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def atlas_data(directory, expected):
    paths = [directory/'atlas'/name for name in FILES]
    digest = sha256()
    hashes = {}
    for path in paths:
        local = sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b''):
                local.update(chunk)
                digest.update(chunk)
        hashes[path.name] = local.hexdigest()
    revision = digest.hexdigest()
    # A packed copy is written and read in one call, so it has no recorded digest.
    check(expected is None or (hashes if isinstance(expected, dict) else revision) == expected, 'Stale atlas', directory)
    city = load(paths[0])
    for name in city['pieces']:
        key(name)
    for name, _, _, _, _, _, *scale in city['layout']:
        check(name in city['pieces'] and len(scale) == 3 and min(scale) > 0, 'Invalid placement', name)
    buffers = [np.memmap(path, mode='r', dtype='<f4').reshape(-1, 8)
               if path.stat().st_size else np.empty((0, 8), '<f4') for path in paths[1:]]
    return city, buffers, revision


def error(hulls, triangles, scale):
    """Symmetric corner check per decoded box, before rigid placement."""
    check(len(triangles) == 12*len(hulls), 'Wrong collision count')
    peak = 0.
    for h, t in zip(hulls, np.asarray(triangles).reshape(len(hulls), 36, 3)):
        local = (CORNERS*h[3:6]) @ np.reshape(h[6:], (3, 3)).T + h[:3]
        distances = np.linalg.norm((UNIT*local*scale)[:, None, :] - t[None, :, :], axis=2)
        check(np.isfinite(distances).all(), 'Non-finite collision')
        peak = max(peak, distances.min(0).max(), distances.min(1).max())
    return float(peak)


def pose(position, angle, origin):
    return dict(position=(origin + UNIT*np.asarray(position)).tolist(), yaw=-angle)


def placement_data(city, namespace, origin, shell=None):
    """Logical addresses depend on section and sibling order, never on world coordinates."""
    variants, refs = export.plan(model=city, precise_growth=True)
    rows = ((i, row) for i, row in enumerate(city['layout']) if row[0] not in reservations.NO_MESH)
    counts = Counter()
    sockets = []
    for ref, (i, row) in zip(refs, rows, strict=True):
        name, x, y, z, a, section, *scale = row
        stem = section + '/' + (ref['slot'] or 'static/' + name)
        counts[stem] += 1
        address = stem + '.' + str(counts[stem])
        if shell:
            address = 'room/' + shell + '/' + address
        identifier = reservations.identity(address, namespace)
        ref.update(id=identifier, address=address, ordinal=i, piece=name, project_ref_id=None,
                   **pose([x, y, z], a, origin))
        ref['cell'] = shell or [math.floor(q/CELL) for q in ref['position'][:2]]
        actual = variants[ref['mesh']][1]*ref['scale']
        check(np.allclose(scale, actual, rtol=0, atol=1e-5), 'Lossy scale', name)
        c, s = math.cos(a), math.sin(a)
        basis = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])*actual
        for label, u, v, w, b in city['pieces'][name]['sockets']:
            stub = address + '/socket/' + label
            counts[stub] += 1
            slot = stub + '.' + str(counts[stub])
            X, Y, _ = basis @ [math.sin(b), -math.cos(b), 0]
            anchor = pose(basis @ [u, v, w] + [x, y, z], math.atan2(X, -Y), origin)
            sockets.append(dict(id=reservations.identity(slot, namespace), owner=identifier,
                                address=slot, label=label, **anchor))
    return variants, refs, sockets


def door_routes(site):
    """Bind each street approach to the actual front, including builds without interiors."""
    paths = {}
    for host, house in site['houses'].items():
        edge = house['leaf']
        direction = np.array([math.sin(edge[3]), -math.cos(edge[3])])
        approach = house['approach']
        line = site['paths'][host]
        check(len(line) >= 2 and line[-1] == site['stations'][host] == approach and
              np.allclose(house['outward'], direction, atol=.0001) and
              np.dot(np.subtract(approach[:2], edge[:2]), direction) > reservations.RADIUS,
              'Detached street approach', host)
        paths[host] = line
    return paths


def arrival_route(record):
    """Local path to the closed leaf. Keep the inspection end clear of the handle."""
    x, y, z, a = record['transform']
    start = record['arrival'][:3]
    axis = np.array([math.sin(a), -math.cos(a)])
    end = [*(np.array([x, y])+.632*axis), z]
    check(np.dot(np.subtract(start[:2], [x, y]), axis) > reservations.RADIUS,
          'Arrival behind leaf', record['exterior'])
    return {'arrival': [start], 'approach': [start, end]}


def entry_clearance(directory, city, paths):
    import roomcheck
    result = {}
    for mode in ('collision', 'render'):
        tri = roomcheck.geometry(directory/'atlas', city, mode)
        rows = roomcheck.direct(tri, paths)
        check(rows.keys() == paths.keys(), 'Missing door geometry', mode)
        for host, row in rows.items():
            check(row['clear'] and row['supported'], 'Blocked or unsupported door', mode, host, row)
        result[mode] = rows
    return result


def same_pose(anchor, reference):
    return (np.allclose(anchor['position'], reference['position'], rtol=0, atol=.007) and
            abs(math.remainder(anchor['yaw']-reference['yaw'], math.tau)) < .0001)


def check_frames(group, record=None):
    """Bind separate leaves to their own assembly, preserving repeated socket labels."""
    refs = {r['id']: r for r in group['refs']}
    anchors = group['sockets']
    if record:
        host = record['exterior']
        shell = group['shell']
        roots = [r for r in refs.values() if r['piece'] == shell]
        check(len(roots) == 1 and all(r['section'] == host for r in refs.values()),
              'Wrong interior owner', host)
        anchors = [s for s in anchors if s['owner'] == roots[0]['id']]
        arrival = pose(record['arrival'][:3], record['arrival'][3], group['origin'])
        check(sum(s['label'] == 'arrival' and same_pose(s, arrival) for s in anchors) == 1,
              'Missing arrival on shell', host)
        # A repeated role must consume a separate socket for each reservation.
        markers = [s for s in anchors if s['label'].startswith('reserve-')]
        for reserve in record['reserves']:
            tag = 'reserve-' + reserve['role'].replace(' ', '-')
            p = reserve['position']
            expected = pose(p[:3], p[3], group['origin'])
            match = next((s for s in markers if s['label'] == tag and same_pose(s, expected)), None)
            check(match is not None, 'Unbound reserve', host, tag)
            markers.remove(match)
        check(not markers, 'Missing room reservations', host)
    used = set()
    for ref in refs.values():
        if ref['type'] != 'DOOR':
            continue
        tag = 'gallery' if record and ref['piece'] == 'Casement' else 'load'
        # A same-cell swinging leaf hangs on its frame's 'swing' socket, never on a load frame.
        if any(s['label'] == 'swing' and same_pose(s, ref) for s in anchors):
            tag = 'swing'
        # Hatches can use a trap sill or an ordinary load frame. Hold interiors
        # also mark their return as exit. A handle on the leaf cannot host a door.
        tags = {tag}
        if ref['piece'] == 'Hatch':
            tags.add('trap')
            if record:
                tags.add('exit')
        matches = [s['id'] for s in anchors if s['label'] in tags and
                   refs[s['owner']]['type'] == 'STAT' and
                   refs[s['owner']]['section'] == ref['section'] and same_pose(s, ref)]
        check(len(matches) == 1 and matches[0] not in used, 'Ambiguous or missing frame', ref['address'])
        ref['frame'] = matches[0]
        used.add(matches[0])


def check_fabrication(city, fabrication):
    import roofing
    keys = sorted(roofing.fired_roof_keys(city['layout']))
    fired = 'firedRoofKeys' in fabrication
    if fired:
        check(fabrication['firedRoofKeys'] == keys, 'Distant roof selection changed')
    for name in keys:
        spans = {m for m, _, n in city['pieces'][name]['1'] if n}
        check(('fired' if fired else 'clay') in spans and (not fired or 'clay' not in spans),
              'Distant roof material changed', name)
    check(leaf_transfer.enabled(city) == fabrication['exteriorLeafcards'], 'Leaf card selection changed')
    if 'ricecards' in leaf_transfer.active(city) or 'cutoutMaterials' in fabrication:
        check(sorted(leaf_transfer.active(city))==fabrication.get('cutoutMaterials'), 'Cutout material selection changed')


def mesh_prefix(namespace, shell=None):
    # Prefix with the site as well as cell to isolate identically named local road cuts.
    return 'Site' + sha256((namespace + '/' + (shell or 'exterior')).encode()).hexdigest()[:12] + '_'


def emit(directory, expected, output, writer, namespace, origin, shell=None, *, paths, fabrication=None):
    from tools.navmesh.nif import collision, SOLID_LAYERS
    city, buffers, revision = atlas_data(directory, expected)
    if fabrication is not None:
        check_fabrication(city, fabrication)
    variants, refs, sockets = placement_data(city, namespace, origin, shell)
    clearance = entry_clearance(directory, city, paths)
    used = {ref['mesh'] for ref in refs}
    models = {}
    textures = set()
    prefix = mesh_prefix(namespace, shell)
    with leaf_transfer.bindings(leaf_transfer.active(city)):
        for stem in sorted(used):
            name, scale, preset = variants[stem]
            piece = city['pieces'][name]
            for lod in (0, 1):
                row = export.bake(name, scale, lod, preset, bundle=(city, buffers.__getitem__, output, writer))
                if row is None:
                    check(lod, 'Missing near geometry', name)
                    continue
                raw_path = output/(row[0] + '.nif')
                final = prefix + row[0]
                path = output/(final + '.nif')
                check(not path.exists(), 'Output mesh collision', final)
                raw_path.rename(path)
                raw = path.read_bytes()
                decoded = collision(raw)
                check(not decoded.skipped and set(decoded.layers) <= SOLID_LAYERS, 'Skipped or non-solid', name)
                delta = error([] if lod else piece['hulls'], decoded.tris, scale)
                for m, _, _ in piece[str(lod)]:
                    for ext in ('.dds', '_n.dds'):
                        textures.add('textures/Argonia/Gideon/' + finish.substrate(m) + ext)
                models[final] = dict(sha256=sha256(raw).hexdigest(), piece=name, lod=lod,
                    shapes=row[1], vertices=row[2], triangles=row[3], collisionTriangles=row[4],
                    minHalfUVArea2=row[5], bytes=row[6], maxCornerError=delta)
    for ref in refs:
        ref['mesh'] = prefix + ref['mesh']
        check(models[ref['mesh']]['maxCornerError']*ref['scale'] <= .05, 'Collision drift', ref['address'])
    props = []
    for row in reservations.generate(city, namespace=namespace, atlas=directory/'atlas'):
        item = reservations.world(row, origin, UNIT, CELL)
        if shell:
            item.update(cell=shell, actorCell=shell,
                        id=reservations.identity('room/' + shell + '/' + row['slot'], namespace))
        props.append(item)
    return dict(shell=shell, revision=revision, models=models, refs=refs, sockets=sockets,
                reservations=props, textures=sorted(textures), entryClearance=clearance)


class Emitted:
    """One emitted cell in the shape packcheck.verify compares."""
    def __init__(self, city, group, root):
        self.lib, self.rows, self.root, self.csv = city['pieces'], city['layout'], root, {}
        self.refs = {r['ordinal']: {k: r[k] for k in ('mesh', 'type', 'slot', 'position', 'yaw', 'scale', 'section')}
                     for r in group['refs']}

    def sockets(self, i):
        import packcheck
        return packcheck.Site.sockets(self, i)


def object_lod(site, groups, city, rules, levels, lod, writer, namespace):
    """Write and read back <model>_lod_0.nif (LOD4) and _lod_1.nif (LOD8) for every exported model of the packed city."""
    import objectlod
    staged = objectlod.stage(site.stock, site.rows, groups, city, levels, rules['lod']['smallUnits'],
                             lod/'meshes/Argonia/Gideon', writer, mesh_prefix(namespace))
    lod.mkdir(parents=True, exist_ok=True)
    (lod/'lod.json').write_text(json.dumps(staged, indent=1) + '\n')
    return {k: v for k, v in staged.items() if k != 'meshes'}


def pack_exterior(source, exterior, output, writer, namespace, origin, paths, policy=None, lod=None):
    """Replace the modular exterior with verified groups. Addresses of independent stock and sockets stay.
    With lod, the object LOD tier of the packed models is written there and read back."""
    import consolidate, pack
    rules = pack.policy(source/'plans/pack.json' if policy is None else policy)
    site, groups, views, trace, result = pack.survey(source, origin[:2], rules)
    check(not result['fails'], 'Packing gate', result['fails'])
    summary = {k: result[k] for k in ('policy', 'modular', 'packed', 'groups', 'cameras', 'lights', 'metrics')}
    levels = result['objectLod']['levels']
    if not any(len(g) > 1 for g in groups) and not site.cuts and not site.mid_cuts:
        staged = lod and object_lod(site, groups, dict(pieces=site.lib, layout=site.rows), rules, levels, lod, writer, namespace)
        return dict(exterior, packing=dict(summary, readback=None), objectLod=staged)
    with TemporaryDirectory(dir=output.parent) as work:
        trial = Path(work)/'site'
        consolidate.run(trial, origin[:2], rules['limit'], rules['span'], separate=rules['separate'],
                        motifs=trace['motifs'], groups=groups, source=source,
                        cuts=site.cuts, mid_cuts=site.mid_cuts)
        meshes = Path(work)/'meshes'
        packed = emit(trial, None, meshes, writer, namespace, origin, paths=paths)
        # The NIF reader comes from the downstream tools, so it is loaded only when a group exists.
        import packcheck
        before = Emitted(dict(pieces=site.lib, layout=site.rows), exterior, output)
        after = Emitted(load(trial/'atlas/city.json'), packed, meshes)
        try:
            verified = packcheck.verify(before, after, groups, list(origin[:2]))
        except AssertionError as error:
            raise ValueError('Packed exterior differs from the modular meshes', *error.args) from error
        old = {r['ordinal']: r for r in exterior['refs']}
        refs = []
        owner = {}
        for ref in packed['refs']:
            group = groups[ref['ordinal']]
            if len(group) == 1:
                kept = old[group[0]]
                # A piece cut along lamp reach is rewritten in place. verify() has compared its triangles.
                check(site.rows[group[0]][0] in site.cuts or
                      site.rows[group[0]][0] in site.mid_cuts or
                      packed['models'][ref['mesh']]['sha256'] == exterior['models'][kept['mesh']]['sha256'],
                      'Independent mesh changed', kept['address'])
                refs.append(kept)
                continue
            members = [old[i] for i in group]
            ref.update(members=[m['address'] for m in members], ordinal=group[0])
            for m in members:
                owner[m['id']] = ref['id']
            refs.append(ref)
        # verify() has compared every merged socket pose. Unmerged rows are identical.
        check(Counter(s['label'] for s in exterior['sockets']) == Counter(s['label'] for s in packed['sockets']),
              'Socket lost')
        check([{**r, 'placement': 0} for r in exterior['reservations']] ==
              [{**r, 'placement': 0} for r in packed['reservations']], 'Reservation changed')
        sockets = [dict(s, owner=owner.get(s['owner'], s['owner'])) for s in exterior['sockets']]
        spans = load(trial/'atlas/city.json')['pieces']
        for model in packed['models'].values():
            info = spans[model['piece']]
            if info.get('mergedStatic') or info.get('cut'):
                # One span per written shape, since a merged part breaks between members.
                seams = info['seams'][str(model['lod'])]
                model['spans'] = [[m, 0, b - a] for m, _, n in info[str(model['lod'])]
                                  for a, b in consolidate.chunks(n, seams.get(m), info.get('cut', False))]
        staged = lod and object_lod(site, groups, load(trial/'atlas/city.json'), rules, levels, lod, writer, namespace)
        for name in exterior['models']:
            (output/(name + '.nif')).unlink()
        for name in packed['models']:
            (meshes/(name + '.nif')).rename(output/(name + '.nif'))
    return dict(packed, refs=refs, sockets=sockets, reservations=exterior['reservations'],
                revision=exterior['revision'], packing=dict(summary, readback=verified), objectLod=staged)


def links_for(exterior, interior, record, house):
    outside = {ref['ordinal']: ref for ref in exterior['refs']}
    inside = {ref['ordinal']: ref for ref in interior['refs']}
    links = []
    host = record['exterior']
    check(house['loadSlot'] == record['slot'] and house['leaf'] == record['exteriorPose'],
          'Changed entry', host)
    for entry in [record, *record['galleries']]:
        slot = entry['slot']
        edge = outside[entry['exteriorOrdinal']]
        leaf = inside[entry.get('ordinal', 1)]
        kind = record['door'] if entry is record else 'Casement'
        check(edge['piece'] == leaf['piece'] == kind and edge['address'] == slot and
              edge['type'] == leaf['type'] == 'DOOR', 'Wrong door pair', slot)
        for ref, expected, offset in ((edge, entry['exteriorPose'], exterior['origin']),
                                      (leaf, entry['transform'], interior['origin'])):
            target = pose(expected[:3], expected[3], offset)
            check(np.allclose(ref['position'], target['position'], atol=.001, rtol=0) and
                  abs(ref['yaw'] - target['yaw']) < .00001, 'Changed door pose', slot)
        link = dict(address=slot, exterior=edge['id'], interior=leaf['id'], shell=interior['shell'])
        if entry is record:
            arrival = pose(record['arrival'][:3], record['arrival'][3], interior['origin'])
            check(any(s['label'] == 'arrival' and np.allclose(s['position'], arrival['position'],
                      rtol=0, atol=.007) and abs(s['yaw']-arrival['yaw']) < .0001
                      for s in interior['sockets']), 'Missing arrival socket', host)
            link.update(arrival=arrival, approach=pose(house['approach'], entry['exteriorPose'][3],
                                                      exterior['origin'])['position'])
        links.append(link)
    return links


def build(source, root, writer, namespace, origin, *, modular=False, policy=None):
    check(__debug__, 'Python optimization disables NIF checks')
    reservations.identity('', namespace)
    check(len(origin) == 3 and np.isfinite(origin).all(), 'Invalid origin')
    site = load(source/'survey/site.json')
    check(site['fabrication']['profile'] == 'game', 'Build the site with KIT_PROFILE=game')
    rooms = source/'rooms'
    declared = {host: h['interior'] for host, h in site['houses'].items() if 'interior' in h}
    index = load(rooms/'index.json') if rooms.exists() else {}
    check(set(index) == set(declared), 'Missing or stale room index')
    check(not site['signs']['reviewRequired'], 'Sign bearing unresolved')
    checks = load(source/'Review/clearance.json') if index else {}
    for binding in declared.values():
        row = checks[binding['shell']]
        check(row['revision'] == binding['revision'] and row['status'] in ('clear', 'review', 'untested'),
              'Blocked or stale room', binding['shell'])
    if index:
        check(index.keys() == site['houses'].keys(), 'Incomplete room assignments')
        shells = [key(r['shell']).casefold() for r in index.values()]
        check(len(set(shells)) == len(shells), 'Repeated room name')
    output = root/'Data/meshes/Argonia/Gideon'
    exterior = emit(source, site['geometrySHA256'], output, writer, namespace, origin,
                    paths=door_routes(site), fabrication=site['fabrication'])
    check_frames(exterior)
    if not modular:
        exterior = pack_exterior(source, exterior, output, writer, namespace, origin, door_routes(site), policy, root/'LOD')
        check_frames(exterior)
    entries = {r['address']: r for r in exterior['refs'] if r['slot'] == 'entry'}
    check(len(entries) == len(site['houses']), 'Wrong exterior loading door count')
    for host, house in site['houses'].items():
        edge = entries.get(house['loadSlot'])
        expected = pose(house['leaf'][:3], house['leaf'][3], origin)
        check(edge and edge['section'] == host and same_pose(edge, expected), 'Wrong street door', host)
    exterior['origin'] = list(origin)
    cells = [exterior]
    links = []
    for host, record in index.items():
        shell = key(record['shell'])
        directory = rooms/shell
        check(record == load(directory/'room.json') and host == record['exterior'] and
              all(record[k] == declared[host][k] for k in ('shell', 'slot', 'revision')),
              'Room binding mismatch', host)
        from clearance import reservations as measured_slots
        check(record['name'] == checks[shell]['name'] == host and
              measured_slots(record) == checks[shell]['slots'], 'Stale reservation clearance', host)
        room = emit(directory, record['revision'], output, writer, namespace, [0, 0, 0], shell,
                    paths=arrival_route(record))
        room.update(origin=[0, 0, 0], services=record.get('services', []), clearance=checks[shell]['status'])
        check_frames(room, record)
        slots = Counter()
        for marker in record['reserves']:
            role = marker['role']
            slots[role] += 1
            address = f'room/{shell}/reserve/{role}.{slots[role]}'
            p = marker['position']
            room['reservations'].append(dict(id=reservations.identity(address, namespace),
                address=address, role=role, project_ref_id=None, status='reserved', cell=shell,
                extent=(UNIT*np.array(marker['extent'])).tolist(), **pose(p[:3], p[3], room['origin'])))
        cells.append(room)
        links.extend(links_for(exterior, room, record, site['houses'][host]))
    ids = [r['id'] for cell in cells for group in ('refs', 'sockets', 'reservations') for r in cell[group]]
    check(len(ids) == len(set(ids)), 'Repeated anchor')
    if index:
        paired = [pair[side] for pair in links for side in ('exterior', 'interior')]
        doors = [ref['id'] for cell in cells for ref in cell['refs'] if ref['type'] == 'DOOR']
        check(sorted(paired) == sorted(doors), 'Unpaired door')
    return dict(schema=1, writerSHA256=sha256(writer.read_bytes()).hexdigest(),
                meshRoot='meshes/Argonia/Gideon', name=site['name'], namespace=namespace, unitsPerMetre=UNIT, cellUnits=CELL,
                yaw='Skyrim Z radians', cells=cells, links=links, sourceSHA256=site['sourceSHA256'],
                fabrication=site['fabrication'], finishes=site.get('finishes', {}),
                status='Geometry trial. DDS, game records, teleport, navmesh and animation checks pending.')


def transfer(source, destination, writer, namespace, origin, *, modular=False, policy=None):
    source = Path(source).resolve()
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    check(not destination.resolve().is_relative_to(source), 'Keep output outside the source site')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as work:
        root = Path(work)/'bundle'
        report = build(source, root, Path(writer).resolve(), namespace, origin, modular=modular, policy=policy)
        (root/'transfer.json').write_text(json.dumps(report, indent=1, allow_nan=False) + '\n')
        root.rename(destination)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--namespace', required=True)
    parser.add_argument('--writer', type=Path, default=os.getenv('NIF_WRITER'))
    parser.add_argument('--origin', nargs=3, type=float, default=[0, 0, 0], help='Exterior XYZ in game units')
    parser.add_argument('--modular', action='store_true', help='Keep one mesh per piece for editing. Skip packing')
    parser.add_argument('--policy', type=Path, help='Packing policy file. Defaults to plans/pack.json in the site, then the kit')
    args = parser.parse_args()
    if not args.writer:
        parser.error('Set --writer or NIF_WRITER')
    result = transfer(args.source, args.output, args.writer, args.namespace, args.origin,
                      modular=args.modular, policy=args.policy)
    print(len(result['cells']), 'cell groups,', len(result['links']), 'door pairs,',
          sum(len(c['models']) for c in result['cells']), 'NIFs')
