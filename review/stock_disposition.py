"""Summarise physical exposure, with optional exact reconciliation to stock_pack."""
import json,sqlite3,zlib
from pathlib import Path
from collections import Counter,defaultdict
from heapq import heappush,heappop

KINDS=['disc','edge','facet','multi','collapsed']
ACTION=['repeat from installed viewpoints','inspect surface and highlight','verify alpha coverage','repair collapsed geometry']

def connect(db):
    out=sqlite3.connect(Path(db).resolve().as_uri()+'?mode=ro',uri=True)
    out.execute('BEGIN')
    return out

def report(db,reference=None,write=None):
    src=connect(db)
    records=Counter()
    perlevel=defaultdict(Counter)
    top=defaultdict(list)
    unique=defaultdict(set)
    compared=Counter()
    expected={}
    if reference:
        compare=connect(reference)
        for zone,key,level,data in compare.execute('SELECT zone,piece,lod,data FROM scoped_job'):
            expected[(zone,key,level)]=data
    changed=[]
    policies=set()
    for zone,key,lod,h,owner,policy,raw in src.execute('SELECT * FROM jobs ORDER BY zone,piece,lod'):
        record=json.loads(zlib.decompress(raw))
        sig=(policy,record['profile'],record['cards'])
        policies.add(sig)
        if len(policies)>1:raise ValueError('Multiple sampling methods or profiles in database')
        unit=zone+str(lod)
        records['jobs']+=1
        pair=expected.pop((zone,key,lod),None)
        baseline=json.loads(zlib.decompress(pair)) if pair else {}
        prior={r['sha']:r for r in baseline.get('variants',[])}
        match=h==baseline.get('mesh') and owner==baseline.get('owners')
        for v in record['variants']:
            copies=v['copies']
            records['variants']+=1
            records[unit]+=copies
            counts=Counter()
            for i,code,flag,n,size,m,face,side,aim,eye in v['measure']:
                name=KINDS[code]
                family=record['families'][i]
                unique[flag].add(family)
                counts[i,code]+=n
                perlevel[unit][name+'_'+str(flag)]+=n*copies
                row=[size,copies,zone,key,lod,v['scale'],family,m,face,side,aim,eye,n]
                if write:
                    write.write(json.dumps([h,owner,v['sha'],name,ACTION[flag],*row],separators=(',',':'))+'\n')
                if flag==1:
                    heap=top[unit+'_'+name]
                    heappush(heap,row)
                    if len(heap)>8:heappop(heap)
            if not reference:continue
            if not match or v['sha'] not in prior:
                compared['changed']+=1
                changed.append([zone,key,lod,v['scale']])
                continue
            anchor=prior.pop(v['sha'])
            if copies!=sum(anchor['scope'].values()):raise ValueError('Placement count differs')
            if record['families']!=[p[0] for p in baseline['families']]:raise ValueError('Different families')
            for i,r in enumerate(anchor['stats']):
                for code,field in enumerate([3,2,4,6,5]):
                    if counts[i,code]!=r[field]:
                        raise ValueError(('Inconsistent warnings',zone,key,lod,i,KINDS[code],counts[i,code],r[field]))
            compared['exact']+=1
        if reference and match and prior:compared['otherScales']+=len(prior)
    return dict(method='Five directions from each incident front, 150 mm. Midpoint inset 4 percent toward triangle centre. Disc samples at centroid. Masked cards do not obstruct. No-hit evidence cannot excuse a surface.',
        policies=sorted(policies),actions=ACTION,coverage=records,uniqueFamilies={ACTION[k]:len(v) for k,v in unique.items()},
        totals=perlevel,largest={key:sorted(rows,reverse=True) for key,rows in top.items()},
        columns='millimetres copies zone key lod scale family material triangle side aim eye count',
        compared=compared,changed=changed,unmeasured=sorted(expected))

if __name__=='__main__':
    import argparse,gzip
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('db',type=Path)
    cli.add_argument('--pack',type=Path)
    cli.add_argument('--details',type=Path)
    args=cli.parse_args()
    if args.details:
        with gzip.open(args.details,'xt') as stream:out=report(args.db,args.pack,stream)
    else:out=report(args.db,args.pack)
    print(json.dumps(out,indent=1))
