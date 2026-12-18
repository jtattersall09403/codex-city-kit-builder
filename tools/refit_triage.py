"""Rank independent refit_transfer samples and compare with optional review limits.

python -B tools/refit_triage.py Results --top 5
python -B tools/refit_triage.py Results --limit stock.near.tri=12000 --limit trial.far.shapes=300

Each recipe and each stock key gets one place per ranking. The witness is
the highest-cost individual trial or NIF for that metric. Limits are strictly
greater-than review flags. The example numbers only illustrate the syntax.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

import refit_delta


LEVELS = ('near', 'far')
FIELDS = {'stock': ('tri', 'shapes', 'coll', 'bytes'), 'trial': ('tri', 'shapes', 'coll')}


def limit(text):
    """Parse one unambiguous scope.level.metric=N limit."""
    name, sep, value = text.partition('=')
    keys = name.split('.')
    if (not sep or len(keys) != 3 or keys[0] not in FIELDS or keys[1] not in LEVELS
            or keys[2] not in FIELDS[keys[0]] or not value.isascii() or not value.isdecimal()):
        raise ValueError('Expected stock|trial.near|far.tri|shapes|coll=N or stock.near|far.bytes=N')
    return name, int(value)


def rank(groups, field, ceiling, top):
    """Check every alternate. Never combine measurements from different witnesses."""
    rows = []
    flags = []
    for name, options in groups.items():
        pairs = []
        for witness, entry in options:
            cost = entry[field]
            if type(cost) is not int or cost < 0:
                raise ValueError(f'Invalid {field} for {witness}')
            pairs.append((cost, witness))
            if ceiling is not None and cost > ceiling:
                flags.append(witness)
        peak, witness = min(pairs, key=lambda p: (-p[0], p[1]))
        rows.append(dict(group=name, alternatives=len(pairs), min=min(pairs)[0],
                         peak=peak, witness=witness))
    rows.sort(key=lambda r: (-r['peak'], r['group']))
    result = dict(top=rows[:top])
    if ceiling is not None:
        result.update(limit=ceiling, exceeding=sorted(flags),
                      groupsOver=sum(r['peak'] > ceiling for r in rows))
    return result


def report(evidence, *, limits=(), top=5):
    summary, trials, models = evidence
    if type(top) is not int or top < 1:
        raise ValueError('Expected a positive ranking length')
    thresholds = {}
    for item in limits:
        name, value = limit(item)
        if name in thresholds:
            raise ValueError('Repeated limit '+name)
        thresholds[name] = value
    if not trials or not models:
        raise ValueError('Empty transfer')
    if set(trials) != {str(i) for i in range(len(trials))}:
        raise ValueError('Unexpected trial indices')
    stock = {lod: defaultdict(list) for lod in LEVELS}
    near_only = set()
    for address, item in models.items():
        lod, sep, stem = address.partition('/')
        if lod not in LEVELS or not sep or not stem:
            raise ValueError('Invalid model identifier')
        if lod == 'far':
            close = models.get('near/'+stem)
            if not close or close['key'] != item['key'] or close['scale'] != item['scale']:
                raise ValueError('Missing or mismatched near model '+stem)
        elif 'far/'+stem not in models:
            near_only.add(stem)
        stock[lod][item['key']].append((stem, item))
    groups = {'stock': stock, 'trial': {lod: defaultdict(list) for lod in LEVELS}}
    omitted = {}
    for index, trial in trials.items():
        if trial.get('errors') or trial['id'] != int(index):
            raise ValueError('Bad placement evidence in trial '+index)
        for lod in LEVELS:
            cost = trial[lod]
            missing = cost.get('omit', 0)
            placements = sum(trial['types'].values())
            if (type(missing) is not int or not 0 <= missing <= placements
                    or (missing and lod == 'near')):
                raise ValueError('Invalid omission count')
            if missing:
                omitted[index] = missing
            if placements == missing:
                # Reserved-only assemblies or entirely absent distant geometry.
                if any(cost.get(f, 0) for f in FIELDS['trial']):
                    raise ValueError('Geometry on a level without physical references')
                cost = dict(tri=0, shapes=0, coll=0)
            groups['trial'][lod][trial['recipe']].append((trial['id'], cost))
    if (sum(omitted.values()) != sum(summary['missingFar'].values())
            or {models['near/'+k]['key'] for k in near_only} != set(summary['missingFar'])):
        raise ValueError('Distant omission totals disagree')
    result = dict(refit=summary['refit'], writer=summary['writer'], top=top,
                  scope='Independent trial placements and distinct scale variants. Shapes are NIF batches. No estimate of runtime draw calls, culling, lighting or frame time.',
                  basis='Stock groups use the original key and trial groups use the recipe. Each peak has its own witness. Limits flag every sample above the stated value, including unranked alternates.',
                  units=dict(tri='render triangles', shapes='BSTriShape count', coll='collision triangles', bytes='NIF bytes'),
                  missingFar=dict(models=sorted(near_only), placementsByTrial=omitted,
                                  placementsByKey=summary['missingFar']),
                  limits=thresholds, exceededLimits=[])
    for scope, levels in groups.items():
        result[scope] = {}
        for lod, cases in levels.items():
            ranking = dict(samples=sum(map(len, cases.values())), groups=len(cases))
            for field in FIELDS[scope]:
                path = '.'.join((scope, lod, field))
                ranked = rank(cases, field, thresholds.get(path), top)
                ranking[field] = ranked
                if ranked.get('exceeding'):
                    result['exceededLimits'].append(path)
            result[scope][lod] = ranking
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path)
    p.add_argument('--top', type=int, default=5)
    p.add_argument('--limit', action='append', default=[], metavar='SCOPE.LOD.METRIC=N')
    p.add_argument('--fail-on-limit', action='store_true', help='Exit 1 after printing flags when a limit is exceeded')
    args = p.parse_args()
    if args.fail_on_limit and not args.limit:
        p.error('--fail-on-limit requires a limit')
    try:
        result = report(refit_delta.load(args.results), limits=args.limit, top=args.top)
    except (ValueError, OSError, KeyError, EOFError, TypeError) as error:
        p.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))
    return int(args.fail_on_limit and bool(result['exceededLimits']))


if __name__ == '__main__':
    sys.exit(main())
