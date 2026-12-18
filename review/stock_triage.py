"""Combine the full orbit and close-range probes with the packed family census.

From the prepared site
    python src/stock_triage.py ../scan ../report
Inputs are game.db, orbit.jsonl.gz, focus.jsonl.gz and checked/ from one scan.
No absence of hits is a finding of invisibility.
"""
import gzip,json,argparse
from collections import Counter,defaultdict
from pathlib import Path
from itertools import zip_longest
import stock_focus as close
import stock_sight_report as orbit
from stock_sight import require,sha,encoded

def combine(report,frames):
    pairs=iter(report.pairs)
    expected=1
    for local in frames:
        require(local['variantIndex']==expected,'incomplete local frame sequence')
        expected+=1
        base=report.audit.variants[local['variantIndex']]
        for key in ('mesh','owners','geometry','zone','piece','lod','copies','scopes'):
            require(base[key]==local[key],('wrong local geometry or placement',key))
        require(tuple(base['scale'])==tuple(local['scale']),'wrong scale')
        for probe in local['probes']:
            pair=next(pairs,None)
            require(pair is not None,'unexpected probe')
            v,r,front,back=pair
            uid,faces,probed,clear,t,d,eye,aim,f,b,s,m,o,rev,e=probe
            require((local['variantIndex'],uid,faces)==(v['variantIndex'],r[0],r[8]),'target mismatch')
            a=front[1] if front else 0
            reverse=back[2] if back else 0
            lens=r[3]
            method=report.audit.families[uid]['operator']
            local_only=f>0 and not (a or lens)
            anyfront=bool(a or f or lens)
            # Priority does not determine validity or imply acceptance.
            if reverse and not a:reason='reverse in orbit'
            elif not anyfront and r[4]['reachable']:reason='open approach without front sample'
            elif not anyfront:reason='no front sample'
            elif local_only:reason='close range only'
            elif max(a,f,lens)<64:reason='small sample'
            else:reason='sampled'
            yield dict(index=v['variantIndex'],piece=v['piece'],zone=v['zone'],lod=v['lod'],
                       copies=v['copies'],family=uid,method=method,faces=faces,probed=probed,
                       clear=clear,triangle=t,diameterMM=d,eye=eye,aim=aim,focus=f,
                       focusBack=b,original=s,otherBack=rev,otherFront=o,orbit=a,
                       orbitBack=reverse,render=lens,reason=reason,
                       reachable=r[4]['reachable'],masked=r[4]['masked'])
    require(next(pairs,None) is None and expected-1==len(report.audit.variants),'incomplete local report')

def summary(rows,stream=None):
    counters=defaultdict(Counter)
    largest={}
    for item in rows:
        if stream:stream.write(encoded(item)+'\n')
        kind=item['reason']
        pixels=max(item['focus'],item['orbit'],item['render'])
        c=dict(groups=1,front=int(pixels>0),front64=int(pixels>=64),
               front256=int(pixels>=256),rendered=int(item['render']>0),
               clear=int(item['clear']>0),noFront=int(pixels==0),
               noFrontOpen=int(pixels==0 and item['reachable']>0),reverseOrbitOnly=int(kind=='reverse in orbit'),
               closeOnly=int(kind=='close range only'),probedFaces=item['probed'],faces=item['faces'])
        for key in [('all','all'),('method',item['method']),('lod',str(item['lod'])),('reason',kind)]:
            counters[key].update(c)
        if pixels==0:
            k=item['method']
            if k not in largest or item['diameterMM']>largest[k]['diameterMM']:
                largest[k]=item
    result=defaultdict(dict)
    for (label,key),values in sorted(counters.items()):result[label][key]=values
    result['totals']=result.pop('all')['all']
    result['largestUnseen']=sorted(largest.values(),key=lambda x:-x['diameterMM'])[:20]
    return result

def run(scan,dest):
    db=scan/'game.db'
    focus=scan/'focus.jsonl.gz'
    stamp=sha(focus)
    footer=close.verify(focus,db)
    report=orbit.load(scan/'orbit.jsonl.gz',scan/'checked',db)
    require(report.header['completeSelection'],'full orbit required')
    dest.mkdir(parents=True,exist_ok=True)
    with gzip.open(focus,'rt')as lines:
        header=json.loads(next(lines))
        require(header['completeSelection'] and all(header[k]==report.header[k] for k in
                 ('alphaSHA256','packReceipt','packSHA256','variants','jobs')),'different pack or opacity')
        with gzip.open(dest/'targets.jsonl.gz','wt',compresslevel=4)as out:
            result=summary(combine(report,(v for v in map(json.loads,lines) if v['type']=='variant')),out)
    require(stamp==sha(focus) and result['totals']['groups']==footer['totals']['families'],'focus changed')
    result['inputs']=dict(report.audit.hashes,focusSHA256=stamp)
    result['scope']='Geometry sampling, no approval. The largest isolated front count uses any one local, orbit or matched rendered image. Local lenses may be inside a joint. Missing hits still need investigation in context.'
    result['sameLensImplementation']=header['versions']['sources']['stock_lens.py']==report.header['versions']['sources']['stock_lens.py']
    result['focusLensMM']=54
    (dest/'summary.json').write_text(json.dumps(result,indent=1)+'\n')
    print(encoded(result['totals']))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scan',type=Path)
    p.add_argument('dest',type=Path)
    a=p.parse_args()
    run(a.scan,a.dest)
