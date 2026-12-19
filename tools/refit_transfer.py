"""Stream portable Skyrim SE NIFs for registry-backed fit trials. Check each placement
at the authored origin and all four fit-test orientations. Write compressed evidence
to a fresh folder. No reference registration, plugin generation or texture bake.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
import json, sys, os, inspect, gzip, hashlib, tempfile, traceback, time
import argparse, math, functools
if not __debug__:
    raise RuntimeError('Use Python without -O for geometry and identity checks')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('refit', type=Path, help='Output of review/fit_test.py')
parser.add_argument('--root', type=Path, required=True, help='Full kit repository')
parser.add_argument('--writer', type=Path, required=True, help='Built nifwrite helper')
parser.add_argument('--output', type=Path, required=True, help='Fresh evidence folder')
args = parser.parse_args()
root = args.root.resolve()
source = args.refit.resolve(strict=True)
writer = args.writer.resolve(strict=True)
output = args.output.resolve()
if not (root / 'kits/core/compose.py').is_file():
    parser.error('Expected a full repository root')
output.mkdir(parents=True, exist_ok=False)
os.chdir(output)
for name in ('kits/core', 'kits/blackwood', 'kits/materials', 'review', 'targets/skyrim-se', 'tools', 'src'):
    sys.path.append(str(root / name))
os.environ.update(KIT_PROFILE='game', KIT_LEAFCARDS='0', SURFACE_DETAIL='assembly')
import roomkit, compose, settlement, stock_roles, export, site_export, packcheck, reservations, leaf_transfer
from fabric import Fabric, frame
from tools.navmesh.nif import collision, SOLID_LAYERS
from sse_readback import shapes
sha = lambda data: hashlib.sha256(data).hexdigest()

def stable(ob):
    return json.dumps(ob, sort_keys=True, separators=(',', ':'), allow_nan=False)

def compile_trial(t, pose=(0, 0, 0, 0)):
    for mod in ('backing', 'twyllbek', 'returns', 'reedcourt', 'terrace_row', 'processional'):
        getattr(compose, mod).variants.clear()
    rows = compose.compile_plan(dict(site=[dict(id='test', recipe=t['recipe'], parameters=t['args'], pose=pose)]))
    assert len(rows) == t['placements'], t
    return rows

def ctor(fn):
    """Fingerprint constructor arguments and closure bindings. Reject shared names with inconsistent recipes."""
    args = {}
    if isinstance(fn, functools.partial):
        args = dict(args=fn.args, kwargs=fn.keywords)
        fn = fn.func

    def capture(x):
        if callable(x):
            return getattr(x, '__module__', '') + '.' + getattr(x, '__qualname__', type(x).__name__)
        if inspect.ismodule(x):
            return x.__name__
        if isinstance(x, np.ndarray):
            return x.tolist()
        if hasattr(x, '__dict__'):
            return vars(x)
        return str(x)
    extra = dict(binding=getattr(fn, '__self__', None), args=args,
        closure=inspect.getclosurevars(fn).nonlocals, defaults=fn.__defaults__,
        builder=stock_roles.builder(fn))
    return sha(json.dumps(extra, default=capture, sort_keys=True).encode())
scales = root / 'kits/materials/scales.json'
if not scales.exists():
    scales = root / 'materials/index.json'
meta = json.loads(scales.read_bytes())
trials = json.loads(source.read_bytes())['trials']

def inventory():
    """Resolve each trial independently before any NIF reuse."""
    lib = {}
    where = defaultdict(set)
    builders = defaultdict(set)
    items = []
    allrows = []
    for i, t in enumerate(trials):
        rows = compile_trial(t)
        looked = settlement.registry(rows)
        for k in {r[0] for r in rows}:
            where[k].add(i)
            lib.setdefault(k, looked[k])
            builders[k].add(ctor(looked[k]))
        allrows.extend(rows)
        items.append(rows)
    return (lib, where, builders, items, allrows)

def inputs():
    return {str(p.relative_to(root)): sha(p.read_bytes()) for d in ('kits/core', 'kits/blackwood', 'kits/materials', 'review', 'targets/skyrim-se', 'tools')
        for p in sorted((root / d).iterdir()) if p.suffix in ('.py', '.cpp', '.h', '.json') and p.is_file()}

def emit(k, f, materials, variants, stems, by_stem, tmp):
    """Mirror compose_costs.measure for one key and one level. Release each NIF immediately."""
    level = f.lod
    arrays = f.pack(materials)
    info = {'sockets': f.sockets, 'hulls': f.hulls, str(level): []}
    city = {'pieces': {k: info}}
    offset = 0
    for m, v in arrays.items():
        assert v.shape[1] == 8 and len(v) % 3 == 0 and np.isfinite(v).all(), (k, m)
        info[str(level)].append([m, offset, len(v)])
        offset += len(v) * 32
    if not offset:
        assert level and k in ('Ivy', 'Creeper')
        return {'skip': 'no distant foliage'}
    buf = np.concatenate(list(arrays.values())).astype('<f4', copy=False)
    entries = {}
    for stem in stems:
        _, scale, preset = variants[stem]
        path = None
        try:
            row = export.bake(k, scale, level, preset, bundle=(city, lambda _: buf, Path(tmp), writer))
            path = Path(tmp) / (row[0] + '.nif')
            blob = path.read_bytes()
            obj, _, _ = packcheck.decode(path)
            col = collision(blob)
            assert not col.skipped and set(col.layers) <= SOLID_LAYERS, ('collision coverage', k)
            delta = site_export.error([] if level else f.hulls, col.tris, scale)
            refs = by_stem[stem]
            mx = max((q['scale'] for q in refs))
            assert delta * mx <= 0.05, ('drift', k, delta * mx)
            parts = list(shapes(blob))
            assert len(parts) == row[1] and sum((p['tris'] for p in parts)) == row[3] == len(buf) // 3
            assert set(obj) == set(arrays)
            pos = max((float(np.max(np.abs(obj[m]['xyz'] - a[:, :3] * (70 * scale)))) for m, a in arrays.items())) * mx
            assert pos < 0.05, ('render discrepancy', k, pos)
            entries[stem] = dict(hash=sha(blob), bytes=len(blob),
                tri=row[3], vertices=row[2], shapes=len(parts), coll=row[4],
                maxCorner=float(delta * mx), maxVertex=pos, scale=scale.tolist(),
                mats=sorted({p['mat'] for p in parts}), textures=sorted({Path(filepath).name for p in parts for filepath in p['paths']}))
        except Exception as e:
            entries[stem] = dict(error=repr(e))
            traceback.print_exc()
        finally:
            packcheck.decode.cache_clear()
            if path:
                path.unlink(missing_ok=True)
    return dict(entries=entries)

def compile_stream():
    initial = inputs()
    lib, where, builders, items, rows = inventory()
    variants, refs = export.plan(precise_growth=True, model=dict(layout=rows, pieces={k: {} for k in lib}))
    by_stem = defaultdict(list)
    by_key = defaultdict(set)
    for ref in refs:
        by_stem[ref['mesh']].append(ref)
        by_key[variants[ref['mesh']][0]].add(ref['mesh'])

    # Door roles of this layout. Sockets are not baked yet, so a frame-hung leaf outside the
    # piece-name table is only ranked here; verify_placements reads each trial's roles with sockets.
    doors = reservations.door_roles(dict(layout=rows, pieces={}))

    def weight(k):
        risk = k in doors or k in reservations.NO_MESH
        return (not risk, -len(by_key[k]), -len(where[k]), k)
    keys = sorted(lib, key=weight)
    manifest = dict(refit=sha(source.read_bytes()), kit=initial,
        scales=sha(scales.read_bytes()), writer=sha(writer.read_bytes()),
        constructors={k: sorted(v) for k, v in builders.items()}, trials=len(items),
        placements=len(rows), physical=len(refs), variants=len(by_stem),
        keys=len(keys), multiple=[k for k, v in builders.items() if len(v) > 1])
    Path('manifest.json').write_text(stable(manifest))
    if manifest['multiple']:
        raise ValueError(('Multiple recipes for one key', manifest['multiple']))
    print('counts', {k: v for k, v in manifest.items() if k not in ('kit', 'constructors')}, flush=True)
    t = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp, leaf_transfer.construction(meta) as materials, gzip.open('stream.gz', 'wt') as dst:
        for i, k in enumerate(keys):
            result = dict(key=k, trials=sorted(where[k]), lods=[])
            for level in (0, 1):
                try:
                    f = Fabric(k, level, profile='game')
                    lib[k](f)
                    if not level:
                        result.update(sockets=f.sockets, hulls=len(f.hulls))
                    if k in reservations.NO_MESH:
                        result['lods'].append(dict(skip='reserved'))
                        continue
                    result['lods'].append(emit(k, f, materials, variants, sorted(by_key[k]), by_stem, tmp))
                except Exception as err:
                    result['lods'].append(dict(error=repr(err)))
                    print(k, level, repr(err), flush=True)
            dst.write(stable(result) + '\n')
            dst.flush()
            if i < 8 or i % 10 == 0:
                print(i, k, round(time.monotonic() - t, 1), flush=True)
    return (items, lib, rows, manifest)

def verify_placements(items, lib, rows, base):
    """Check independent site transforms, identity, slots, door hosts and reservation frames."""
    records = {v['key']: v for v in map(json.loads, gzip.open('stream.gz', 'rt'))}
    assert set(records) == set(lib)
    items_by_level = [{stem: entry for k, item in records.items() for stem, entry in item['lods'][lod].get('entries', {}).items()} for lod in (0, 1)]
    detail = {}
    stats = Counter()
    types = Counter()
    doors = Counter()
    settled = Counter()
    blocked = defaultdict(list)
    sources = defaultdict(set)
    offset = Counter()
    unrated = Counter()
    hits = Counter()
    door_scales = Counter()
    pixels = []
    failed = []
    for k, d in records.items():
        for lod, row in enumerate(d['lods']):
            if 'error' in row:
                failed.append((k, lod, row['error']))
            for stem, rec in row.get('entries', {}).items():
                if 'error' in rec:
                    failed.append((stem, lod, rec['error']))
    poses = [(0, (0.0, 0.0, 0.0)), (17, (-242503.7, -450.6, 0.0)),
        (90, (4096.0, -4096.0, 1024.0)), (156, (-242503.7, -450.6, 0.0)),
        (274, (4096.0, -4096.0, 1024.0))]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        mini = [r for r in rows if r[0] in reservations.PROXIES]
        fake, _ = roomkit.bake(tmp, lib, mini, meta, interior=False)
        pieces = {k: {'sockets': e['sockets']} for k, e in records.items()}
        pieces.update(fake['pieces'])
        for i, (t, source_rows) in enumerate(zip(trials, items, strict=True)):
            errors = []
            key = t['recipe']
            section = f'Trial{i}'
            initial = None
            row_report = dict(id=i, recipe=key, layoutHash=sha(stable(source_rows).encode()), frames=[])
            for yaw, origin in poses:
                shift = np.array([-231.4, 308.26, 8.614]) if yaw else np.zeros(3)
                angle = math.radians(yaw)
                orient = frame(angle)
                current = compile_trial(t, [*shift, yaw]) if yaw else source_rows
                try:
                    city = {'pieces': pieces, 'layout': current}
                    roles = reservations.door_roles(city)
                    variants, refs, sockets = site_export.placement_data(city, section, np.asarray(origin))
                    props = [reservations.world(m, np.array(origin), 70, 4096)
                        for m in reservations.generate(city, namespace=section, atlas=tmp / 'atlas')]
                    site_export.check_frames(dict(refs=refs, sockets=sockets))
                    ids = [r['id'] for r in refs + sockets + props]
                    assert len(set(ids)) == len(ids), 'duplicate logical address'
                    identity = [(r['id'], r['mesh'], r['scale'], r['ordinal'], r['type'], r['slot'], r.get('frame'))
                        for r in refs] + [r['id'] for r in sockets + props]
                    if initial is None:
                        initial = identity
                    assert initial == identity, 'identity changed after registration'
                    assert len(refs) == sum((r[0] not in reservations.NO_MESH for r in current))
                    assert len(props) == sum((r[0] in {*reservations.BAYS, *reservations.PROXIES} for r in current))
                    near = Counter()
                    far = Counter()
                    cells = Counter()
                    bounds = Counter()
                    labels = defaultdict(list)
                    for s in sockets:
                        labels[s['owner']].append(s)
                    for ref in refs:
                        k, x, y, z, a, section0, *scale = source_rows[ref['ordinal']]
                        assert k == ref['piece'] and section0 == ref['section']
                        p = orient @ np.array([x, y, z]) + shift
                        position = p * 70 + origin
                        assert math.dist(position, ref['position']) < 1e-06 and abs(ref['yaw'] + angle + a) < 1e-08
                        assert ref['cell'] == [math.floor(q / 4096) for q in ref['position'][:2]]
                        cell = tuple(ref['cell'])
                        cells[cell] += 1
                        want = roles.get(k)
                        assert ref['slot'] == want and ref['type'] == ('DOOR' if want else 'STAT')
                        target = ref['mesh']
                        factor = ref['scale']
                        s = variants[target][1]
                        assert np.max(abs(s * factor - scale)) <= 1e-05
                        assert target in items_by_level[0], (k, 'no source NIF')
                        for lod, cost in enumerate((near, far)):
                            nif = items_by_level[lod].get(target)
                            if nif is None:
                                assert lod and k in ('Creeper', 'Ivy')
                                cost['omit'] += 1
                                if not yaw:
                                    unrated[k] += 1
                                continue
                            assert 'error' not in nif, (k, nif.get('error'))
                            assert np.array_equal(s, nif['scale'])
                            for field in ('tri', 'shapes', 'coll'):
                                cost[field] += nif[field]
                        if yaw == 0:
                            hits[target] += 1
                            types[ref['type']] += 1
                            stats['nonUniform'] += int(max(scale) - min(scale) > 1e-05)
                            stats['baked'] += int((s != 1).any())
                            stats['scaledRef'] += int(factor != 1)
                            sources[k].add(tuple(scale))
                            if want:
                                doors[k] += 1
                                door_scales[tuple(scale)] += 1
                            for field in ('maxCorner', 'maxVertex'):
                                offset[field] = max(offset[field], items_by_level[0][target][field])
                        offset['maxScaleDelta'] = max(offset['maxScaleDelta'], float(max(abs(s * factor - scale))))
                        for (label, u, v, w, b), socket in zip(pieces[k]['sockets'], labels[ref['id']], strict=True):
                            assert label == socket['label']
                            basis = orient @ frame(a) @ np.diag(scale)
                            local = basis @ [u, v, w]
                            expected = position + 70 * local
                            delta = math.dist(expected, socket['position'])
                            direction = basis @ [math.sin(b), -math.cos(b), 0]
                            dy = abs(math.remainder(socket['yaw'] + math.atan2(direction[0], -direction[1]), math.tau))
                            offset['socketPositionUnits'] = max(offset['socketPositionUnits'], delta)
                            offset['socketYawRad'] = max(offset['socketYawRad'], dy)
                            assert delta <= 70 * 1e-05 * math.sqrt(u * u + v * v + w * w) + 1e-06
                    if not yaw:
                        for p in props:
                            settled[p['piece']] += 1
                        row_report.update(near=dict(near),
                            far=dict(far), types=dict(Counter((r['type'] for r in refs))),
                            sockets=len(sockets), reserved=len(props),
                            idsSHA256=sha(stable(identity).encode()))
                        for k, _, _, _, _, _, u, v, w in current:
                            if k in ('Creeper', 'Ivy') and u == v and (abs(round(w / u, 2) * u - w) > 1e-05):
                                blocked[key].append(i)
                    row_report['frames'].append(dict(angle=yaw,
                        refs=len(refs), cells=len(cells), maxRefs=max(cells.values(), default=0),
                        frameSHA256=sha(stable([refs, sockets, props]).encode())))
                    stats['registeredRefs'] += len(refs)
                    stats['doorPoses'] += sum((r['type'] == 'DOOR' for r in refs))
                    stats['socketPoses'] += len(sockets)
                    stats['reservedPoses'] += len(props)
                except Exception as e:
                    errors.append(dict(angle=yaw, error=repr(e)))
                    if len(errors) == 1:
                        print(i, key, yaw, repr(e), flush=True)
            if errors:
                row_report['errors'] = errors
            detail[i] = row_report
            if i % 100 == 0:
                print('trial', i, flush=True)
    with gzip.open('frames.gz', 'wt') as f:
        json.dump(detail, f, separators=(',', ':'))
    levels = []
    for index in items_by_level:
        levels.append(dict(models=len(index), shapes=sum((r.get('shapes', 0) for r in index.values())),
            bytes=sum((r.get('bytes', 0) for r in index.values())), tris=sum((r.get('tri', 0) for r in index.values())),
            collision=sum((r.get('coll', 0) for r in index.values())),
            uniqueDDS=len({t for r in index.values() for t in r.get('textures', [])}),
            maxCorner=max((r.get('maxCorner', 0) for r in index.values())),
            maxVertex=max((r.get('maxVertex', 0) for r in index.values())),
            largest=sorted(((r.get('bytes', 0), name) for name, r in index.items()), reverse=True)[:8]))
    finished = inputs()
    changed = sorted((k for k in set(base['kit']) | set(finished) if base['kit'].get(k) != finished.get(k)))
    summary = dict(changedDuringRun=changed, refit=base['refit'],
        writer=base['writer'], trials=len(detail), recipes=len({t['recipe'] for t in trials}),
        errors=[i for i, r in detail.items() if r.get('errors')], failed=failed,
        placements=len(rows), keys=len(records), compiledScaleKeys=sum(map(len, sources.values())),
        distinctNear=len(hits), poses=poses, levels=levels, doors=doors,
        types=types, doorScales={str(k): v for k, v in door_scales.items()},
        legacyTrials={k: dict(Counter(v)) for k, v in blocked.items()},
        legacyGrowthBlocked=sum((len(v) for v in blocked.values())),
        reservedMarkers=settled, missingFar=unrated, metrics=stats, maximums=offset,
        caveats=['Reused local NIF readback by unique variant. Independent trial registries with trial-scoped identities.', 'No world registration, plugin links, actor clearances, game profiling or texture checks.', 'Original furniture and container proxies excluded from NIF and reserved separately.'])
    Path('coverage.json').write_text(json.dumps(summary, indent=2))
    print('done', summary['errors'], summary['failed'])
    if failed or summary['errors']:
        sys.exit(1)
if __name__ == '__main__':
    verify_placements(*compile_stream())
