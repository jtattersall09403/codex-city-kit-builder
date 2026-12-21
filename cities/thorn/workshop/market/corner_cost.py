"""Audit the exact folded street in a temporary clean modular SSE export.

Run from the checkout root with the workshop environment and the Argonia
checkout prepended to PYTHONPATH. Requires the compiled Skyrim writer.
Use --diagnose to retain a failed packing trial for review. By default the
same evidence is printed, then any default packing failure exits nonzero.
"""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from tools.navmesh.nif import SOLID_LAYERS

import budget
import export
import merchant_corner as street
import pack
import packcheck
import roomkit
import site_export


def digest(path):
    with path.open('rb') as stream:
        return sha256(stream.read()).hexdigest()


def packing(root, rules, views, *, fittings=False):
    site = pack.Site(root)
    if fittings:
        # This copy lives only in memory. Preserve the built sockets and
        # meshes on disk. The planner accepts one socket role per trial.
        hosts = {'TilePass': ('light', 4), 'CourtEntry': ('light', 4),
                 'Landing': ('brazier', 2)}
        rules = deepcopy(rules)
        rules['separate'] = sorted(set(rules['separate']) | set(hosts))
        rules['lights'].update(pieces=r'^(TilePass|CourtEntry|Landing)$', socket='courtEmitter')
        for name, (role, expected) in hosts.items():
            matches = [s for s in site.lib[name]['sockets'] if s[0] == role]
            if len(matches) != expected:
                raise ValueError(('Recheck fitted lights', name, matches))
            for socket in matches:
                socket[0] = 'courtEmitter'
    groups, trace = pack.plan(site, rules, views)
    result = pack.measure(site, groups, rules, views, trace)
    lights = result['lights']
    emitters = Counter(p['piece'] for p in lights['proposals'])
    if fittings and emitters != {'TilePass': 4, 'CourtEntry': 4, 'Landing': 4}:
        raise ValueError(('Missing or extra installed emitters', emitters))
    return dict(
        modular=result['modular'], packed=result['packed'],
        planningLampRows=dict(emitters),
        **(dict(fixtureProposals=lights['proposals'], lightLimits=rules['lights'],
                shadowCasters=lights['shadowCasters']) if fittings else {}),
        cuts=lights['cuts'], extraShapesFromCuts=lights['cutShapes'],
        shapesOverLampLimit=lights['packedShapesOver'],
        cameras={name: dict(modular=trace['before'][i].astype(int).tolist(),
                            packed=trace['after'][i].astype(int).tolist())
                 for i, name in enumerate(views)},
        failures=pack.gates(result, rules, site, groups))


def modular(root, model, geo):
    """Decode both cuts and reconcile per-material shapes and collision."""
    _, estimates = budget.stock(model, geo)
    uses = Counter(r[0] for r in model['layout'])
    if any(list(row[6:]) != [1, 1, 1] for row in model['layout']):
        raise ValueError('Re-audit scale variants before exporting')
    bundle = model, geo.__getitem__, root/'meshes', export.writer
    records = {}
    totals = Counter()
    totals['placed'] = sum(uses.values())
    for key, n in sorted(uses.items()):
        info = model['pieces'][key]
        peak = 0.
        unit = {}
        for i, prefix in enumerate(('near', 'mid')):
            row = export.bake(key, np.ones(3), i, bundle=bundle)
            path = bundle[2]/(row[0] + '.nif')
            materials, tris, layers = packcheck.decode(path)
            measured = {m: len(corners)//3 for m, corners in materials.items()}
            expected = Counter()
            for m, _, size in info[str(i)]:
                expected[m] += size//3
            if measured != expected or not set(layers) <= SOLID_LAYERS:
                raise ValueError((key, i, measured, expected, layers))
            triangles = sum(measured.values())
            # export.bake checks the count of actual BSTriShape blocks.
            if [triangles, row[1]] != estimates[key][2*i:2*i+2] or row[5] <= 0:
                raise ValueError((key, i, 'budget or half-UV mismatch'))
            peak = max(peak, site_export.error([] if i else info['hulls'], tris, np.ones(3)))
            if peak > .05:
                raise ValueError((key, 'collision drift', peak))
            if not i:
                unit['collisionTriangles'] = len(tris)
            unit[prefix+'Triangles'] = triangles
            unit[prefix+'Shapes'] = row[1]
            totals['uniqueMeshBytes'] += path.stat().st_size
        records[key] = dict(uses=n, **unit, placedNear=n*unit['nearTriangles'],
                            placedShapes=n*unit['nearShapes'], maxCollisionErrorUnits=round(peak, 7))
        totals.update({k: v*n for k, v in unit.items()})
    return totals, dict(sorted(records.items(), key=lambda item: -item[1]['placedNear']))


def audit(root):
    if not __debug__:
        raise ValueError('Enable exporter assertions')
    os.environ.update(KIT_PROFILE='game', KIT_LEAFCARDS='0')
    receipt = roomkit.read(street.OUT/'return'/'corner.json')
    lib, rows = street.section(folded=True)
    model, counts = roomkit.bake(root, lib, rows, roomkit.read(street.MATS/'index.json'), interior=False)
    atlas = root/'atlas'
    hashes = {p: digest(atlas/p) for p in site_export.FILES}
    if counts != receipt['trianglesNearFar'] or rows != receipt['layout']:
        raise ValueError('Street or layout changed. Re-render --folded first.')
    views = {}
    for key in ('corner.jpg', 'turn.jpg'):
        meta = receipt[key]
        if meta['atlas'] != hashes['city.json'] or meta['mesh'] != hashes['city0.bin']:
            raise ValueError(('Stale rendered mesh', key))
        views[key] = meta['view']
    geo = [pack.stream(atlas/f'city{i}.bin') for i in (0, 1)]
    totals, pieces = modular(root, model, geo)
    if totals['collisionTriangles'] != receipt['tests']['collision']['triangles']:
        raise ValueError('Collision count changed')
    rules = pack.policy(street.HERE/'pack.json')
    standard = packing(root, rules, views)
    # Trial only. A luminous window needs an explicit light decision at integration.
    comparison = deepcopy(rules)
    comparison['lights']['pieces'] = r'^(?!Tm(?:Dres|Palace)Light$).*' + rules['lights']['pieces']
    trial = packing(root, comparison, views)
    return dict(
        scope='Local court, origin zero. Clean modular SSE NIFs decoded, including collision. Mid is the alternate atlas cut. Packing is a plan only. Camera costs are [triangles, shapes] before occlusion. No DDS, object LOD readback, live light records or frame timings.',
        hashes=hashes, writer=digest(export.writer), meshes=len(pieces)*2,
        totals=totals, pieces=pieces, currentPlan=standard,
        diagnostic='Exclude only TmPalaceLight and TmDresLight window stock from point-light discovery. No change to the active policy.',
        diagnosticPlan=trial,
        correctedTrial='Point lights at the eight actual vault lantern wicks and four stair bowl sockets, all on. Keep fixture carriers independent. Positions and radii in game units. Local planning test only.',
        fittingsPlan=packing(root, rules, views, fittings=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--diagnose', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        report = audit(Path(tmp))
    print(json.dumps(report, indent=1, allow_nan=False))
    if not args.diagnose:
        failures = [f'{key} - {error}' for key in ('currentPlan', 'fittingsPlan')
                    for error in report[key]['failures']]
        if failures:
            raise SystemExit(', '.join(failures))
