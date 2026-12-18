"""Replace complete pieces of an isolated game sweep without changing its format.

    python src/stock_resume.py old.db new.db old-orbit.gz partial-orbit.gz orbit.gz \
        --maps native --piece Coaster --piece Lighter

Repeat for focus with the same options. Run with the scanner used for both inputs.
Generate the partial with stock_sight or stock_focus on new.db using just the
listed --piece filters. Every LOD, zone and scale for those pieces is required.
Recomposition never grants placement, material or visual review credit.
"""
import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import zlib

import stock_delta as delta
import stock_focus as focus
import stock_sight as sight
from stock_sight import require, sha, encoded


# Match the existing scanner CLIs and schema. The version hashes also bind
# legacy sweeps to those exact source files, so keep these checks local.
FOCUS_WIDTHS = (16, 20, 24, 25, 32, 33, 48, 49, 64, 97)
MASKED_FRONT = focus.FIELDS.index('maskedFront')
ORBIT_SCOPE = ('Isolated geometry only. No rendered observations or approval. '
               'Camera IDs are [variantIndex, zero-based cameraIndex]. '
               'Masked counts are included in front and reverse. '
               'Front64 and front256 require that many pixels in one frame.')


def validate(path, database):
    with gzip.open(path, 'rb') as src:
        head = json.loads(src.readline())
    if head['schema'] == 'local-1':
        require(head['script'] == sha(Path(focus.__file__)) and
                type(head['width']) is int and head['width'] in FOCUS_WIDTHS and
                head['height'] == focus.frame_height(head['width']) and
                head.get('scope') == focus.DESCRIPTION and type(head['cap']) is int and
                head['cap'] in (8, 16, 32, 64, 128), 'focus scanner or options')
        focus.verify(path, database)
    else:
        head, _ = sight.read(path, database)
        require(type(head['width']) is int and 32 <= head['width'] <= 1024
                and head['height'] == head['width'] * 3 // 4
                and type(head['poses']) is int and 8 <= head['poses'] <= 14
                and head.get('scope') == ORBIT_SCOPE
                and head.get('camera') == ['eye', 'aim', 'lensMM']
                and head.get('family') == ['family', 'hits']
                and head['hit'] == ['cameraIndex', *sight.CHANNELS], 'orbit options')
    require(type(head['height']) is int and type(head['packReceipt']['leafcards']) is bool,
            'invalid dimensions or foliage profile')
    require(head['type'] == 'manifest' and head['versions'] == sight.versions(),
            'use the same scanner sources and libraries as the sweep')
    return head


def check_selection(report, full, patch, pieces):
    require(pieces and full['completeSelection'] is True, 'a full prior sweep is required')
    for h, key in ((full, 'before'), (patch, 'after')):
        source = report[key]
        require(h['packSHA256'] == source['sha256'] and h['packReceipt'] == source['stamp'],
                'pack receipt mismatch')
    require(full['packReceipt']['leafcards'] == patch['packReceipt']['leafcards'],
            'changed foliage profile')
    varying = {'jobs', 'variants', 'completeSelection', 'packReceipt', 'packSHA256'}
    options = lambda h: {k:v for k,v in h.items() if k not in varying}
    require(options(full) == options(patch), 'different survey options or cutout hash')
    groups = report['variants']
    require(not any(groups[k] for k in ('new', 'removed', 'scaled')), 'variant set changed')
    selected = set()
    count = 0
    for state in ('reusable', 'changed'):
        for zone, key, lod, scale, i, j in groups[state]:
            require(i == j, ('variant index moved', key, i, j))
            if key in pieces:
                selected.add((zone, key, lod))
                count += 1
            else:
                require(state == 'reusable', ('missing fresh sweep for changed piece', key, lod))
    require(pieces == {k[1] for k in selected}, 'unknown piece')
    require(full['jobs'] == report['before']['stamp']['jobs'] and
            full['variants'] == report['counts']['before'], 'incomplete prior selection')
    require(patch['jobs'] == len(selected) and patch['variants'] == count and
            patch['completeSelection'] is (count == full['variants']), 'incomplete partial selection')
    return dict(patch, jobs=full['jobs'], variants=full['variants'], completeSelection=True)


def bind(row, key, job, index, variant, header):
    """Bind every reported variant and its active family order to the actual DB."""
    require(row['type'] == 'variant' and row['variantIndex'] == index and
            (row['zone'], row['piece'], row['lod']) == key, ('misplaced variant', index))
    require(row['scale'] == variant['scale'] and row['scopes'] == variant['scope'] and
            row['copies'] == sum(variant['scope'].values()) and
            row['geometry'] == variant['sha'] and row['mesh'] == job['mesh'] and
            row['owners'] == job['owners'], ('variant identity mismatch', index))
    active = [(f[0], s[0]) for f,s in zip(job['families'], variant['stats']) if s[0]]
    if header['schema'] == 'local-1':
        require([(p[0],p[1]) for p in row['probes']] == active and
                all(type(p[4]) is int and 0 <= p[4] < job['faces'] for p in row['probes']),
                ('wrong probe families or triangle', index))
        require(header['alphaSHA256'] or not any(p[MASKED_FRONT] for p in row['probes']),
                ('masked probe without cutout coverage', index))
    else:
        require([p[0] for p in row['families']] == [uid for uid,_ in active],
                ('wrong orbit families', index))


def records(paths, databases, report, headers, pieces, result):
    local = result['schema'] == 'local-1'
    totals = Counter()
    yield result
    with ExitStack() as stack:
        packs = [stack.enter_context(delta.snapshot(p)) for p in databases]
        rows = []
        for path, header, (info, _), side in zip(paths, headers, packs, ('before', 'after')):
            require(info == report[side], 'pack changed after comparison')
            stream = stack.enter_context(gzip.open(path, 'rb'))
            require(json.loads(stream.readline()) == header, 'changed manifest')
            rows.append(map(json.loads, stream))
        prior, fresh = rows
        ordinal = 0
        for key in sorted(packs[0][1]):
            (left, _, before), (right, _, after) = [
                delta.job(db[key], key, info['stamp'], ordinal) for info, db in packs]
            for scale, (i, u) in before.items():
                j, v = after[scale]
                require(i == j, 'moved variant')
                row = next(prior, {})
                bind(row, key, left, i, u, headers[0])
                if key[1] in pieces:
                    row = next(fresh, {})
                else:
                    # A scope count is placement metadata, never a sampled hit.
                    row.update(scopes=v['scope'], copies=sum(v['scope'].values()))
                bind(row, key, right, j, v, headers[1])
                if local:
                    focus.counts(totals, row, result)
                else:
                    sight.add_counts(totals, row)
                yield row
            ordinal += len(before)
        for source in rows:
            require(next(source, {}).get('type') == 'end' and next(source, None) is None,
                    'extra or missing variants')
    yield dict(type='end', totals=totals)


def resume(before, after, previous, partial, output, *, pieces, maps):
    require(not output.exists(), 'a fresh output path is required')
    databases = before, after
    paths = previous, partial
    hashes = [sha(p) for p in paths]
    headers = [validate(p, db) for p, db in zip(paths, databases)]
    report = delta.compare(*databases)
    pieces = set(pieces)
    result = check_selection(report, *headers, pieces)
    alpha = result['alphaSHA256']
    mask = maps / 'leafcards_a.png'
    if result['packReceipt']['leafcards']:
        require(alpha and alpha == sha(mask), 'native leaf coverage mismatch')
    else:
        require(alpha is None, 'unexpected cutout hash')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix='.resume-', delete=False) as tmp:
        pending = Path(tmp.name)
    try:
        with pending.open('wb') as dst, gzip.GzipFile(
                filename='', fileobj=dst, mode='wb', mtime=0, compresslevel=5) as out:
            receipt = sight.write(out, records(paths, databases, report, headers, pieces, result))
        require(validate(pending, after) == result, 'recomposed manifest mismatch')
        require([sha(p) for p in paths] == hashes and (not alpha or sha(mask) == alpha),
                'sweep or cutout changed during merge')
        os.link(pending, output)
        return dict(priorSHA256=hashes[0], partialSHA256=hashes[1], pieces=sorted(pieces),
                    replaced=headers[1]['variants'], **receipt)
    finally:
        pending.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ('before', 'after', 'previous', 'partial', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--maps', type=Path, default=Path('materials'))
    parser.add_argument('--piece', dest='pieces', action='append', required=True)
    args = parser.parse_args(argv)
    try:
        print(encoded(resume(**vars(args))))
    except (OSError, ValueError, TypeError, KeyError, IndexError, EOFError, sqlite3.Error, zlib.error) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
