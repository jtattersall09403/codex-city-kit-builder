"""Compare complete stock_pack snapshots without rebuilding stock.

    python stock_delta.py old.db new.db --out delta.json
    python stock_delta.py old.db new.db --families --out detailed.json

Variant indices refer only to the corresponding old or new sight stream.
Join by zone, piece, LOD and exact XYZ scale. Compare families by stable ID.
An exact mesh need not have identical ownership. The database stores an
order-sensitive owner digest, not a reversible triangle assignment.
"""
import argparse
from collections import Counter
from contextlib import contextmanager, ExitStack
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import zlib


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


@contextmanager
def snapshot(path):
    path = Path(path).resolve(strict=True)
    require(not Path(str(path)+'-wal').exists(), 'Checkpoint the database before comparing')
    sha = digest(path)
    db = sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        rows = db.execute('SELECT stamp FROM receipt').fetchall()
        require(len(rows)==1, 'Expected a single stock_pack receipt')
        stamp = json.loads(rows[0][0])
        require(stamp['schema']==2 and stamp['profile']=='game', 'Expected schema 2 game stock')
        require('faces' in stamp['columns'], 'Missing triangle column')
        keys = list(db.execute('SELECT zone,piece,lod FROM scoped_job ORDER BY zone,piece,lod'))
        require(len(set(keys))==len(keys)==stamp['jobs'], 'Incomplete job list')
        yield dict(sha256=sha,stamp=stamp), {key:db for key in keys}
    finally:
        db.close()
    require(sha==digest(path), 'Snapshot changed during comparison')


def job(db, key, stamp, offset):
    if db is None:
        return {},{},{}
    copies,error,data = db.execute(
        'SELECT copies,error,data FROM scoped_job WHERE zone=? AND piece=? AND lod=?',key).fetchone()
    require(data and not error, ('Unfinished or failed job',key))
    item = json.loads(zlib.decompress(data))
    require(item['mesh'] and item['owners'], ('Missing mesh or owners',key))
    fam = {r[0]:(i,r) for i,r in enumerate(item['families'])}
    require(len(fam)==len(item['families']), ('Duplicate family',key))
    variants = {}
    for i,v in enumerate(item['variants'], offset+1):
        scale = tuple(v['scale'])
        require(len(scale)==3 and all(math.isfinite(x) and x>0 for x in scale)
                and scale not in variants and v['sha'], ('Invalid scale or signature',key))
        require(v['scope'] and all(type(n) is int and n>0 for n in v['scope'].values()),
                ('Invalid scope counts',key))
        stats = v['stats']
        columns = stamp['columns']
        require(len(stats)==len(fam) and all(len(r)==len(columns) for r in stats)
                and sum(r[columns.index('faces')] for r in stats)==item['faces'],
                ('Inconsistent family attribution',key))
        variants[scale] = (i,v)
    require(variants and copies==sum(sum(v['scope'].values()) for _,v in variants.values()),
            ('Inconsistent placements',key))
    return item,fam,variants


def compare(before, after, *, families=False):
    """Return a compact JSON-ready report. Use families=True for per-ID differences."""
    states = ('reusable','changed','scaled','removed','new')
    groups = {name:[] for name in states}
    changes,placements,installed = [],[],[]
    count = Counter(before=0,after=0,exactGeometry=0,matchedFamilyIDs=0)
    family_counts = Counter(added=0,removed=0,moved=0,descriptor=0,stats=0)
    with ExitStack() as stack:
        (old,db1),(new,db2) = [stack.enter_context(snapshot(p)) for p in (before,after)]
        a,b = old['stamp'],new['stamp']
        metrics = [k for k in ('kernel','columns','chunkTriangles') if a[k]!=b[k]]
        for key in sorted(db1.keys() | db2.keys()):
            l,x,u = job(db1.get(key),key,a,count['before'])
            r,y,v = job(db2.get(key),key,b,count['after'])
            count['before'] += len(u)
            count['after'] += len(v)
            if l.get('installed')!=r.get('installed'):
                installed.append([*key,l.get('installed'),r.get('installed')])
            common = x.keys() & y.keys()
            edits = dict(added=y.keys()-x.keys(), removed=x.keys()-y.keys(),
                         descriptor={i for i in common if x[i][1]!=y[i][1]},
                         moved={i for i in common if x[i][0]!=y[i][0]})
            for scale in sorted(u.keys() | v.keys()):
                i,p = u.get(scale,(None,{}))
                j,q = v.get(scale,(None,{}))
                ident = [*key, list(scale), i, j]
                left,right = p.get('scope',{}),q.get('scope',{})
                for scope in sorted(left.keys() | right.keys()):
                    n,m = left.get(scope,0),right.get(scope,0)
                    if n!=m:
                        placements.append([*ident,scope,n,m])
                if not p or not q:
                    state = 'removed' if not q else 'scaled' if l else 'new'
                    diff = dict(added=set(y) if q else set(),removed=set(x) if p else set())
                else:
                    flags = [k for k in ('mesh','faces') if l[k]!=r[k]]
                    if p['sha']!=q['sha']:
                        flags.append('scaledMesh')
                    exact = not flags
                    count['exactGeometry'] += exact
                    if l['owners']!=r['owners']:
                        flags.append('owners')
                    if p['shapes']!=q['shapes']:
                        flags.append('shapes')
                    diff = dict(edits)
                    if not metrics:
                        diff['stats'] = {f for f in common if p['stats'][x[f][0]]!=q['stats'][y[f][0]]}
                    flags.extend(k for k,ids in diff.items() if ids)
                    flags.extend(metrics)
                    state = 'changed' if flags else 'reusable'
                    if flags:
                        changes.append(dict(before=i,after=j,exactGeometry=exact,reasons=flags,
                                            old=[l['mesh'],l['owners'],p['sha']],
                                            new=[r['mesh'],r['owners'],q['sha']],
                                            counts={k:len(ids) for k,ids in diff.items() if ids}))
                    count['matchedFamilyIDs'] += len(common)
                family_counts.update({k:len(ids) for k,ids in diff.items()})
                if families and any(diff.values()):
                    ident.append({k:sorted(ids) for k,ids in diff.items() if ids})
                groups[state].append(ident)
    return dict(before=old,after=new,metricChanges=metrics,counts=dict(count),
                totals={k:len(rows) for k,rows in groups.items()},familyDelta=dict(family_counts),
                key=['zone','piece','lod','scale','beforeIndex','afterIndex'],
                changeSignatures=['mesh','owners','scaledMesh'],
                placementKeySuffix=['scope','beforeCopies','afterCopies'],
                variants=groups,changes=changes,placements=placements,installed=installed,
                scope=('Exact geometry requires matching mesh, faces and scaled hash. Reuse also '
                       'requires ordered owner and family evidence and compatible metrics. '
                       'Scaled is a new scale on a retained job. Removed includes retired scales. '
                       'Family differences are per variant and can overlap. Optional seventh field '
                       'lists differing family IDs. Scope counts are per LOD. No pose, material, '
                       'visibility, installed geometry match or review approval is inferred.'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('--families',action='store_true')
    parser.add_argument('--out',type=Path)
    args = parser.parse_args()
    report = compare(args.before,args.after,families=args.families)
    data = json.dumps(report,separators=(',',':'),allow_nan=False)
    if args.out:
        with args.out.open('x') as stream:
            print(data,file=stream)
        print(json.dumps(report['totals']))
    else:
        print(data)


if __name__=='__main__':
    main()
