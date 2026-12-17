"""Publish a compact, path-free Level 1 register from material_review.py.

python src/material_page.py
python src/material_page.py --input Review/material-review/register.json --output atlas/materials.json

No scene build is required. Re-run after refreshing the private register.
"""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

BANDS = (31, 82, 221, 690)
VIEWS = ('grey', 'finished', 'grazing', 'underside')
STATES = ('retained', 'geometry changed', 'finish changed', 'unverified')
METRICS = ('longestRun', 'largestRegionArea', 'facetCandidates', 'degenerateFaces',
           'nonManifoldEdges', 'area', 'straightRuns', 'features', 'longEdges', 'flatDiscs')


def label(value):
    if not isinstance(value, str) or not value.strip() or re.search(r'[/\\:\x00-\x1f]', value):
        raise ValueError('Expected a public piece or material label')
    return value


def compact(metrics):
    # Keep diagnostic precision without copying the raw grain CSV into the
    # viewer. Run and patch witnesses use integer millimetres in local space.
    values = [float(f'{metrics[k]:.6g}') if k in ('longestRun', 'largestRegionArea', 'area')
              else int(metrics[k]) for k in METRICS]
    for b in BANDS:
        n = int(metrics[f'profile{b}'])
        values.extend((n, int(metrics[f'quiet{b}']),
                       float(f"{metrics[f'sumSagMM{b}']/n:.5g}") if n else None))
    for stem in ('run', 'patch'):
        values.extend(round(1000*metrics[stem+end+axis]) for end in 'AB' for axis in 'xyz')
    return values


def project(report, rooms=None):
    if report.get('schema') != 'physical-v1':
        raise ValueError('Expected a material_review.py physical-v1 register')
    # Explicit allowlist. The source contains private paths, notes and hashes
    # of individual images. Only the stable detail ID is needed for lookup.
    names = {v['shell']:label(v.get('name') or v['shell']) for v in (rooms or {}).values()}
    scopes, surfaces, rows = {}, {}, []
    ids = set()
    for d in report['details']:
        key = d['id']
        if not re.fullmatch('[0-9a-f]{64}', key) or key in ids:
            raise ValueError('Invalid or duplicate detail ID')
        ids.add(key)
        material = label(d['material'])
        if material not in surfaces:
            s = report['surfaces'][material]
            maps = {channel: [int(x) for x in s['files'][material+suffix+'.png']['size']]
                    for channel, suffix in (('colour', ''), ('normal', '_n'), ('roughness', '_r'))
                    if material+suffix+'.png' in s['files']}
            surfaces[material] = dict(family=label(d['family']), maps=maps, missing=len(s['missing']))
        metrics, indices, uses = [], {}, []
        for u in d['uses']:
            scope, piece, variant = label(u['scope']), label(u['piece']), u['variant']
            scopes[scope] = names.get(scope, scope)
            if variant in d['measurements'] and variant not in indices:
                indices[variant] = len(metrics)
                metrics.append(compact(d['measurements'][variant]))
            uses.append([scope, piece, int(u['copies']), indices.get(variant)])
        history = []
        for e in d['history']:
            date = e['submitted'][:10]
            history.append([date if re.fullmatch(r'\d{4}-\d{2}-\d{2}', date) else '',
                            VIEWS.index(e['view']), STATES.index(e['status'])])
        if not uses or d['level'] not in ('near', 'far') or set(d['observed'])-set(VIEWS):
            raise ValueError('Invalid physical register row')
        rows.append([key, label(d['role']), material, d['level'], label(d['kind']),
                     [float(v) for v in d['scale']], int(d['triangles']),
                     [i for i, v in enumerate(VIEWS) if v in d['observed']], history, uses, metrics])
    return dict(schema=1, scopes=scopes, surfaces=surfaces, views=VIEWS, statuses=STATES,
                emptyVariants=len(report['emptyVariants']), bands=BANDS, fields=METRICS,
                columns='id role material level kind scale triangles views history uses measurements'.split(),
                useColumns='scope piece copies measurementIndex'.split(),
                historyColumns='date viewIndex statusIndex'.split(),
                profileColumns='samples quiet meanSagMM'.split(),
                witnessColumns='runAmm runBmm patchAmm patchBmm'.split(), rows=rows)


def publish(source, destination, room_index=None):
    rooms = json.loads(room_index.read_bytes()) if room_index and room_index.is_file() else {}
    public = project(json.loads(source.read_bytes()), rooms)
    payload = json.dumps(public, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as f:
        f.write(payload)
    os.replace(f.name, destination)
    print(f"{len(public['rows']):,} physical details in {len(payload):,} bytes")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--input', type=Path, default=Path('Review/material-review/register.json'))
    cli.add_argument('--output', type=Path, default=Path('atlas/materials.json'))
    cli.add_argument('--rooms', type=Path, default=Path('atlas/rooms/index.json'))
    args = cli.parse_args()
    publish(args.input, args.output, args.rooms)
