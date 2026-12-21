"""Exercise Thorn's actual export colours, without writing NIFs or altering the stage.

From the repository root after the Thorn build:
python cities/thorn/workshop/finishes/soil_check.py --output cities/thorn/research/Physical/restart/soil.json
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def response(soiling, spec):
    """Controlled vertical material coupons isolate the response from light and texture."""
    results = {}
    for section, key, material, preset in spec:
        require(soiling.resolve(section, key) == preset, section)
        x = np.linspace(-1.25, 1.25, 301)
        means = []
        for z in (.03, 1.8):
            xyz = np.column_stack([x, x*0, x*0+z])
            n = np.broadcast_to([0, -1, 0], xyz.shape)
            bounds = [[-2, -.5, 0], [2, .5, 3]]
            rgb = soiling.rgb(material, xyz, n, bounds, preset, key=key)
            require(np.isfinite(rgb).all() and rgb.min() > 0 and rgb.max() <= 1, key)
            means.append([round(float(v), 5) for v in rgb.mean(axis=0)])
        require(all(a < b for a, b in zip(*means)), (key, means))
        results[key] = dict(section=section, preset=preset, material=material,
                            at_3cm=means[0], at_180cm=means[1])
    return results


def street_edges(soiling):
    """Test horizontal coupons on the 8 m street stock with and without a staggered repeat."""
    y = np.linspace(-3, 3, 241)
    n = np.broadcast_to([0, 0, 1], (len(y), 3))
    def edge(i, side, mat):
        key = f'SiltWay{i}'
        require(soiling.resolve('Street surfaces', key) == 'paving', key)
        xyz = np.column_stack([y*0 + 4*side, y, 0*y])
        return soiling.rgb(mat, xyz, n, [[-4, -3, 0], [4, 3, .1]], 'paving', key=key)
    worst = max(float(np.abs(edge(i, 1, mat) - edge(j, -1, mat)).max())
                for i in range(2) for j in range(2)
                for mat in ('earth', 'damp', 'wash', 'setts', 'patina', 'basalt'))
    require(worst == 0, ('SiltWay edge', worst))
    return dict(maxLinearDelta=worst, samplesPerEdge=len(y), pairs=4, materials=6)


def lanes(model, export, soiling, soil_beds, recipe):
    fields = json.loads(recipe.with_name('soil-fields.json').read_text())
    roads = json.loads(Path('survey/roads.json').read_text())
    for label, mark in zip(fields['anchors'], fields['marks'], strict=True):
        require(mark[:2] in roads[label][1], ('Re-anchor to current road', label, mark))
    placements = [row for row in model['layout'] if row[5] == 'Street surfaces']
    keys = {row[0] for row in placements}
    require(len(keys) == len(placements) and len(keys) > 1, 'Expected distinct lane tiles')
    for key, x, y, z, yaw, section, *scale in placements:
        require(soil_beds.origin(key) == (x, y) and z == yaw == 0 and scale == [1]*3,
                ('Recheck lane grid, scale and grade', key))
        require(soiling.resolve(section, key) == 'paving' and soil_beds.bed(key, None) == 0, key)
    results = {}
    for lod in (0, 1):
        shared = defaultdict(dict)
        hits = Counter()
        painted = Counter()
        for key, x, y, *_ in placements:
            for mat, offset, count in model['pieces'][key][str(lod)]:
                if mat not in ('setts', 'wash'):
                    continue
                rows = export.source(lod)[offset//32:offset//32+count]
                rgb = export.vertex_rgb(key, mat, rows, 'paving')
                painted[mat] += int(np.count_nonzero(np.any(rgb < 255, axis=1)))
                world = rows[:, :3] + [x, y, 0.]
                for label, (cx, cy, _, radius, _) in zip(fields['anchors'], fields['marks'], strict=True):
                    hits[label] += int((np.hypot(world[:, 0]-cx, world[:, 1]-cy) < radius).sum())
                # Match within a 0.1 mm grid and keep all incident triangle corners.
                linear = soiling.rgb(mat, rows[:, :3], rows[:, 3:6], export.local_bounds(key),
                                     'paving', key=key)
                for p, colour, source in zip(np.rint(world*1e4).astype(int), rgb, linear):
                    shared[(mat, *p)].setdefault(key, set()).add((*colour, *source))
        counts = Counter()
        worst = changed = 0
        peak = 0.
        for (mat, *_), by_key in shared.items():
            if len(by_key) < 2:
                continue
            counts[mat] += 1
            colours = np.array(list(set.union(*by_key.values())), dtype=float)
            delta = int(np.ptp(colours[:, :3], axis=0).max())
            worst = max(worst, delta)
            changed += int(delta > 0)
            peak = max(peak, float(np.ptp(colours[:, 3:], axis=0).max()))
        for mat in ('setts', 'wash'):
            require(counts[mat] and painted[mat], (lod, mat, 'insufficient coverage'))
        # Adjacent tiles reconstruct positions independently in float32.
        # Require agreement to 0.01% before the exporter's RGB8 rounding.
        require(peak < .0001 and worst <= 1, ('lane colour discontinuity', lod, peak, worst))
        require(all(hits.values()), ('unreached field', lod, hits))
        results[str(lod)] = dict(sharedPositionsByMaterial=counts, maxDeltaRGB8=worst,
                                 maxLinearDelta=peak, roundedMismatches=changed,
                                 darkenedCorners=painted, cornersWithinField=hits)
    return dict(verifiedTileOrigins=len(keys), gradeMetres=0, cuts=results)


def main(stage, recipe):
    os.environ.update(SOIL_PLAN=str(recipe), SOIL_STRENGTH='1')
    os.chdir(stage)
    sys.path.insert(0, str(stage/'src'))
    import export, leaf_transfer, soil_beds, soiling

    model = export.model_data()
    paths = [recipe, recipe.with_name('soil-beds.json'), recipe.with_name('soil-fields.json'),
             Path(__file__), Path('survey/roads.json'), Path('atlas/city.json'),
             Path('atlas/city0.bin'), Path('atlas/city1.bin'),
             *(Path(m.__file__) for m in [export, soil_beds, soiling, leaf_transfer])]
    with leaf_transfer.bindings(leaf_transfer.enabled(model)):
        variants, _ = export.plan(soiled=True)
        sections = Counter(soiling.resolve(row[5], row[0]) for row in model['layout'])
        require(soiling.resolve('Dres', 'DresFactor', 'Dres room') == 'interior', 'Room rules')
        require(soiling.resolve('Tsonac market', 'Leaf') == 'clean', 'Protected door')
        return dict(scope='Flat Thorn atlas. Export vertex colours before NIF writing. '
                          'Vertical coupons sample material responses independently of installed meshes.',
                    sha256={p.name: digest(p) for p in paths},
                    placements=sections, forecast=export.estimate(variants),
                    lanes=lanes(model, export, soiling, soil_beds, recipe),
                    streetEdgeCoupons=street_edges(soiling),
                    meanLinearTransmission=response(soiling, [
                        ('Dres', 'DresFactor', 'ochre', 'dres'),
                        ('Tsonac market', 'TsonacPorch', 'oldstone', 'tsonac'),
                        ('MothBarracks', 'TmImperialEntry', 'plaster', 'fort')]))


if __name__ == '__main__':
    here = Path(__file__).resolve().parents[2]
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--stage', type=Path, default=here.parents[1]/'work/Thorn')
    cli.add_argument('--recipe', type=Path, default=here/'soil.json')
    cli.add_argument('--output', type=Path)
    args = cli.parse_args()
    target = args.output.resolve() if args.output else None
    report = main(args.stage.resolve(), args.recipe.resolve())
    data = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if target:
        target.write_text(data)
    else:
        print(data, end='')
