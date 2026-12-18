"""Compare two refit_transfer results before accepting a change to shared stock.

A cost delta is a review queue, never an approval. A test matrix consists of
alternatives. Its total installed triangles would not be a meaningful budget.
"""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path


def load(folder):
    root = Path(folder)
    summary = json.loads((root/'coverage.json').read_bytes())
    manifest = json.loads((root/'manifest.json').read_bytes())
    if summary['errors'] or summary['failed'] or summary['changedDuringRun']:
        raise ValueError('Repeat the complete transfer on a stable revision')
    if any(summary[k] != manifest[k] for k in ('refit','writer','keys','trials')):
        raise ValueError('Transfer identity mismatch')
    with gzip.open(root/'frames.gz') as f:
        frames = json.load(f)
    if len(frames) != summary['trials'] or any(k != str(v['id']) or len(v['frames']) != len(summary['poses']) for k,v in frames.items()):
        raise ValueError('Incomplete placement evidence')
    models = {}
    keys = set()
    with gzip.open(root/'stream.gz') as f:
        for line in f:
            row = json.loads(line)
            key = row['key']
            if key in keys or len(row['lods']) != 2:
                raise ValueError('Invalid stock record '+key)
            keys.add(key)
            for i,lod in enumerate(row['lods']):
                for name,entry in lod.get('entries',{}).items():
                    address = ('near' if i == 0 else 'far')+'/'+name
                    if address in models:
                        raise ValueError('Repeated file '+address)
                    models[address] = dict(entry,key=key)
    if len(keys) != summary['keys']:
        raise ValueError('Missing stock records')
    for i,prefix in enumerate(('near/','far/')):
        rows = [r for k,r in models.items() if k.startswith(prefix)]
        stats = dict(models=len(rows),tris=sum(v['tri'] for v in rows),
                     bytes=sum(v['bytes'] for v in rows),shapes=sum(v['shapes'] for v in rows),
                     collision=sum(v['coll'] for v in rows))
        if any(summary['levels'][i][k] != v for k,v in stats.items()):
            raise ValueError('File totals disagree with coverage report')
    return summary,frames,models


def compare(before,after):
    a,x,m = before
    b,y,n = after
    if any(a[k] != b[k] for k in ('refit','writer','poses')) or x.keys()!=y.keys():
        raise ValueError('Use the same trial plan, writer and poses')
    keys = ('tri','shapes','coll')
    by_id = []
    for trial,old in x.items():
        new = y[trial]
        for field in ('recipe','layoutHash','types','idsSHA256','reserved','sockets','frames'):
            if old[field] != new[field]:
                raise ValueError('Recheck placement identity in trial '+trial+' for '+field)
        delta = {lod:{k:new[lod][k]-old[lod][k] for k in keys} for lod in ('near','far')}
        if any(v for fields in delta.values() for v in fields.values()):
            by_id.append(dict(id=old['id'],recipe=old['recipe'],before={k:old[k] for k in delta},delta=delta))
    changed = []
    for address in sorted(m.keys() & n.keys()):
        old,new = m[address],n[address]
        if old['key'] != new['key'] or old['scale'] != new['scale']:
            raise ValueError('File rebound '+address)
        if old['hash'] != new['hash']:
            changed.append(dict(model=address,key=old['key'],
                                delta={k:new[k]-old[k] for k in (*keys,'vertices','bytes')},
                                texturesAdded=sorted(set(new['textures'])-set(old['textures'])),
                                texturesRemoved=sorted(set(old['textures'])-set(new['textures']))))
    ranks = {}
    for lod in ('near','far'):
        for k in keys:
            ordered = sorted(y.values(),key=lambda r:(-r[lod][k],r['id']))
            ranks[lod+'/'+k] = [[r['id'],r['recipe'],r[lod][k]] for r in ordered[:10]]
    return dict(trials=len(x),unchangedFiles=len(m.keys() & n.keys())-len(changed),
                removed=sorted(m.keys()-n.keys()),added=sorted(n.keys()-m.keys()),
                fileDeltas=changed,trialDeltas=by_id,largest=ranks,
                changesByRecipe=dict(Counter(r['recipe'] for r in by_id)))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('baseline',type=Path)
    cli.add_argument('candidate',type=Path)
    args = cli.parse_args()
    print(json.dumps(compare(load(args.baseline),load(args.candidate)),indent=1))
