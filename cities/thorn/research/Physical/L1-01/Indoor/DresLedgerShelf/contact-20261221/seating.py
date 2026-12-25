"""Replay contact rays against the original, uncropped, packed and decoded shelf.
Run from workshop root with the prepared site src and Argonia in PYTHONPATH.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import dres_ledger_shelf as current
from fabric import Fabric
import solids


def geometry(stock, key, lod):
    f = Fabric(key, lod)
    stock.makers()[key](f)
    meta = json.loads(Path('kits/materials/scales.json').read_text())
    # Retain the complete geometry. Repeat the site's actual burial operation
    # explicitly so that each omitted triangle is accounted for.
    os.environ['KEEP_BURIED'] = '1'
    full = f.pack(meta)
    receipt = {}
    cut = solids.exterior(full, audit=receipt) if not lod else full
    def triangles(parts):
        return {m: v[:, :3].reshape(-1, 3, 3).astype(float) for m, v in parts.items()}
    return triangles(full), triangles(cut), (f.hulls, f.sockets), receipt


def intersections(tris, points):
    # Orthogonal projection in XZ. Interpolate the actual Y endpoints,
    # retaining all coincident hits on triangle boundaries.
    a, b, c = tris.transpose(1, 0, 2)
    e = b - a
    f = c - a
    det = e[:, 0]*f[:, 2] - e[:, 2]*f[:, 0]
    keep = np.abs(det) > 1e-11
    a, e, f, det = (v[keep] for v in (a, e, f, det))
    x = points[:, None, 0] - a[:, 0]
    z = points[:, None, 1] - a[:, 2]
    u = (x*f[:, 2] - z*f[:, 0]) / det
    v = (z*e[:, 0] - x*e[:, 2]) / det
    ok = (u >= -1e-7) & (v >= -1e-7) & (u+v <= 1.0000001)
    return np.where(ok, a[:, 1] + u*e[:, 1] + v*f[:, 1], np.nan)


def band(span, z, lift):
    # Sample each of the eleven straight sections including the turns, with
    # a narrow transverse spread inside the 8 mm strip.
    nodes = [(-span/2, 0), (-.21, 0), (-.21, .009), (-.10, .009),
             (-.10, .019), (-.038, .019)]
    nodes += [(-x, h) for x, h in reversed(nodes)]
    result = []
    for (x, y), (xx, yy) in zip(nodes, nodes[1:]):
        for t in (.15, .23, .5, .77, .85):
            for spread in (-.0015, 0, .0015):
                result.append((x + t*(xx-x) + (spread if y != yy else 0),
                               z + lift*(y + t*(yy-y)) + (spread if y == yy else 0)))
    return np.array(result)


def probes(w):
    yield 'base', band(w-.39, .109, 2.4), 'patina'
    yield 'crown', band(w-.17, 1.916, 2), 'cedar'
    for z in (.34, .86, 1.40):
        yield str(z), band((w-.51)*.8, z-.054, 1), 'cedar'
        pins = [(s*(w/2-.181) + dx, z-h+dz) for s in (-1, 1)
                for h in (.017, .047) for dx, dz in
                ((0, 0), (-.003, 0), (.003, 0), (0, -.003), (0, .003))]
        yield 'pins '+str(z), np.array(pins), 'cedar'


def rays(mesh, points, receiver):
    metal = intersections(mesh['bronze'], points)
    wood = intersections(mesh[receiver], points)
    def low(a):
        return np.min(a, axis=1, initial=np.inf, where=np.isfinite(a))
    return (low(metal), -low(-metal), low(wood))


def report(key, lod, old, native):
    a, _, old_parts, _ = geometry(old, key, lod)
    b, cut, parts, audit = geometry(current, key, lod)
    assert old_parts == parts
    for m in set(a) | set(b):
        if m != 'bronze':
            assert np.array_equal(a[m], b[m]), (key, lod, m)
    out = dict(burial=audit, sameHullsSocketsAndNonBronzeXYZ=True, contacts={})
    decoded = None
    if native:
        import packcheck
        data = json.loads((native/'native.json').read_text())
        receipt = data['fixtures'][key]['native'][str(lod)]
        path = native/'meshes'/receipt['mesh']
        from hashlib import sha256
        assert sha256(path.read_bytes()).hexdigest() == receipt['sha256']
        nif, _, _ = packcheck.decode(path)
        decoded = {m: v['xyz'].reshape(-1, 3, 3).astype(float)/70 for m, v in nif.items()}
        assert set(decoded) == set(cut)
        error = max(float(np.abs(decoded[m]-cut[m]).max()) for m in cut)
        assert error < 1e-6
        out['nativeXYZErrorMetres'] = error
    for label, points, receiver in probes(current.SIZES[key]):
        old_front, old_back, old_bed = rays(a, points, receiver)
        front, back, bed = rays(b, points, receiver)
        assert np.isfinite([front, back, bed, old_front, old_back, old_bed]).all(), (key, label)
        prior = (old_bed-old_back)*1e3
        depth = (back-bed)*1e3
        record = dict(rays=len(points), oldGapCount=int((prior > 0).sum()),
                      oldLargestSignedGapMM=float(prior.max()),
                      minEmbedMM=float(depth.min()), maxEmbedMM=float(depth.max()),
                      worstPointXZ=points[depth.argmin()].tolist(),
                      frontDeltaMM=float(np.max(np.abs(old_front-front))*1e3))
        for phase, mesh in [('packed', cut), ('native', decoded)]:
            if mesh is None:
                continue
            face, rear, seat = rays(mesh, points, receiver)
            # A clipped back is expected. Do not mistake the remaining front
            # or a plaque behind it for the buried end of the strip.
            hidden = abs(rear-back) > 1e-6
            record[phase] = dict(backsCulled=int(hidden.sum()),
                frontAbsentOrMoved=int((abs(face-front) > 1e-6).sum()),
                receiverAbsentOrMoved=int((abs(seat-bed) > 1e-6).sum()))
            if lod:
                assert not any(record[phase].values())
        out['contacts'][label] = record
        print(key, lod, label, record, flush=True)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('original', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--native', type=Path)
    args = p.parse_args()
    spec = importlib.util.spec_from_file_location('prior', args.original)
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    result = {k: {l: report(k, l, prior, args.native) for l in (0, 1)}
              for k in current.SIZES}
    args.out.write_text(json.dumps(result, indent=1, allow_nan=False)+'\n')
    for key, cuts in result.items():
        for lod, cut in cuts.items():
            for label, row in cut['contacts'].items():
                assert row['minEmbedMM'] > .25, (key, lod, label, row)
                assert row['frontDeltaMM'] < .01, (key, lod, label, row)
                for phase in ('packed', 'native'):
                    if phase in row:
                        r = row[phase]
                        assert not (r['frontAbsentOrMoved'] or r['receiverAbsentOrMoved']), (key, lod, label, r)
