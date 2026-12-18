"""Join isolated stock_sight projections to exact packed construction.

python src/stock_sight_report.py sight.jsonl.gz checked/families.csv.gz --pack game.db
python src/stock_sight_report.py sight.jsonl.gz checked --pack game.db --format methods
python src/stock_sight_report.py sight.jsonl.gz checked --pack game.db --format reverse --limit 20

The checked directory must include the stock_evidence summary and both CSVs.
All counts describe surviving family and variant pairs. Projected front hits
are separate from sampled lens pixels. No material, placement or approval credit.
"""
import argparse
from collections import Counter,defaultdict
import csv
from decimal import Decimal
import gzip
from itertools import islice
import json
from pathlib import Path
import shlex
import sqlite3
import zlib

import stock_groups as groups
import stock_sight as sight
from stock_sight import require,encoded


def number(x):
    # argparse can mistake negative exponents for switches in --eye or --aim.
    return format(Decimal(str(x)),'f')


def command(header,v,cam):
    eye,aim,lens=v['cameras'][cam]
    profile=header['packReceipt']
    args=['python','-B','src/stock_lens.py',v['piece'],
          'Review/Sight-%s-%02d'%(v['variantIndex'],cam),'--profile',profile['profile'],
          '--zone',v['zone'],'--lod',str(v['lod']),'--scale',*map(number,v['scale']),
          '--eye',*map(number,eye),'--aim',*map(number,aim),'--lens',number(lens),
          '--width',str(header['width'])]
    if profile['leafcards']:args.append('--leafcards')
    return shlex.join(args)


def join(header,variants,audit):
    """Validate the complete selected job set, including unattributed zeroes."""
    require(header['packReceipt']==audit.recipe,'different pack receipt')
    require(header['hit']==['cameraIndex',*sight.CHANNELS],'different hit layout')
    require(header['camera']==['eye','aim','lensMM'] and header['family']==['family','hits'],
            'different camera or family layout')
    require(header['height']==header['width']*3//4 and 8<=header['poses']<=14,'camera format')
    def job(v):return v['zone'],v['piece'],v['lod']
    selected=set()
    seen=set()
    for v in variants:
        ix=v['variantIndex']
        require(ix not in seen and ix in audit.variants,('unknown or repeated variant',ix))
        seen.add(ix)
        selected.add(job(v))
        meta=audit.variants[ix]
        require(tuple(v['scale'])==meta['scale'] and all(v[k]==meta[k]for k in
                ('zone','piece','lod','geometry','mesh','owners','copies','scopes')),
                ('variant binding mismatch',ix))
        rows=audit.by_variant[ix]
        require([pair[0]for pair in v['families']]==[r[0]for r in rows],
                ('family order or membership changed',ix))
        yield v,rows
    expected={ix for ix,m in audit.variants.items()if job(m)in selected}
    require(seen==expected and len(seen)==header['variants'] and len(selected)==header['jobs'],
            'selected jobs must include every scale')
    require(header['completeSelection']==(len(seen)==len(audit.variants)),'selection scope mismatch')


def peak(hits):
    # Highest single-view opaque reverse area wins. Masked backs are secondary.
    return max(hits,key=lambda r:(r[2]-r[4],r[2],-r[0]),default=None)


def count(hits,direct,flags):
    front=max((h[1]for h in hits),default=0)
    reverse=max((h[2]for h in hits),default=0)
    opaque=max((h[2]-h[4]for h in hits),default=0)
    only=bool(reverse and not front)
    return dict(pairs=1,front=int(front>0),front64=int(front>=64),front256=int(front>=256),
                reverse=int(reverse>0),both=int(bool(front and reverse)),reverseOnly=int(only),
                opaqueReverseOnly=int(only and opaque>0),maskedReverseOnly=int(only and not opaque),
                masked=int(any(h[3]or h[4]for h in hits)),noHit=int(not hits),
                lensSample=int(direct>0),lensWithoutOrbitFront=int(bool(direct and not front)),
                orbitFrontWithoutLens=int(bool(front and not direct)),reachable=int(flags['reachable']>0))


def order(pair):
    v,r,front,best=pair
    return (best[4]-best[2],-best[2],-v['copies'],v['variantIndex'],r[0])


def ranked(rows):
    return sorted(rows,key=lambda c:(-c['opaqueReverseOnly'],-c['reverseOnly'],-c['noHit'],
                                      -c['pairs'],c['lod'],c.get('method',c.get('piece',''))))


class Report:
    def __init__(self,header,variants,audit):
        self.header=header
        self.audit=audit
        self.totals=Counter()
        self.methods=defaultdict(Counter)
        self.assets=defaultdict(Counter)
        self.lods=defaultdict(Counter)
        self.queue=defaultdict(list)
        self.pairs=[]
        for v,rows in join(header,variants,audit):
            lod=v['lod']
            asset=(v['zone'],v['piece'],lod)
            self.assets[asset]['variants']+=1
            self.assets[asset]['copies']+=v['copies']
            family_rows=v['families']
            v={k:q for k,q in v.items()if k!='families'}
            for r,(_,hits)in zip(rows,family_rows):
                spec=audit.families[r[0]]
                method=spec['operator'],lod
                values=count(hits,r[3],r[4])
                front=max(hits,key=lambda a:a[1],default=None)
                back=peak(hits)
                pair=(v,r,front,back)
                self.pairs.append(pair)
                for c in (self.totals,self.methods[method],self.assets[asset],self.lods[lod]):
                    c.update(values)
                if values['reverseOnly']:
                    self.queue['reverse'].append(pair)
                if values['both']:
                    self.queue['both'].append(pair)
                only_back=peak(h for h in hits if h[1]==0 and h[2]>0)
                if only_back:
                    self.queue['reverse-views'].append((v,r,front,only_back))
                if not hits:
                    self.queue['misses'].append(pair)
        for key,q in self.queue.items():
            if key!='misses':q.sort(key=order)

    def describe(self,pair):
        v,r,front,back=pair
        spec=self.audit.families[r[0]]
        f=front[1]if front else 0
        b=back[2]if back else 0
        row=dict(variantIndex=v['variantIndex'],zone=v['zone'],piece=v['piece'],lod=v['lod'],
                 copies=v['copies'],scale=v['scale'],family=r[0],method=spec['operator'],
                 materials=spec['materials'],joint=spec['join'],exposure=spec['exposure'],
                 profile=spec['profile'],faces=r[8],lensPixels=r[3],warnings=r[4],
                 peakFront=f,frontCamera=front[0]if f else None,
                 state=('both' if f and b else 'reverseOnly' if b else 'frontOnly' if f else 'noHit'))
        if b:
            i,forward,rev,_,masked=back
            row.update(cameraID=[v['variantIndex'],i],eye=v['cameras'][i][0],aim=v['cameras'][i][1],
                       lensMM=v['cameras'][i][2],width=self.header['width'],height=self.header['height'],
                       frontAtCamera=forward,reverseAtCamera=rev,opaqueReverse=rev-masked,
                       maskedReverse=masked,geometry=v['geometry'],owners=v['owners'],
                       rerun=command(self.header,v,i))
            if 'maskStats' in v:row['alphaSHA256']=self.header['alphaSHA256']
        return row

    def lines(self,kind):
        if kind=='methods':
            return ranked([dict(method=m,lod=l,**c)for (m,l),c in self.methods.items()])
        if kind=='assets':
            return ranked([dict(zone=z,piece=p,lod=l,**c)for (z,p,l),c in self.assets.items()])
        pairs=self.pairs if kind=='pairs' else self.queue[kind]
        return map(self.describe,pairs)

    def summary(self,n):
        return dict(schema=1,scope='One row per surviving family and scaled variant. Isolated projections and matched lens samples are independent. No review credit. Counts at 64 and 256 require that many front pixels in one camera.',
                    priority='Reverse only means no front hits across the orbit. Sort by largest opaque reverse area in one view, then total reverse at that view and copies. Two-sided leaf backs may be intentional.',
                    rerun='Use the named packed source and native maps in site materials, with a fresh destination. Verify geometry and owner hashes after rendering.',
                    inputs=self.audit.hashes,profile=self.audit.recipe['profile'],
                    selectedAll=self.header['completeSelection'],variants=self.header['variants'],
                    allPackVariants=len(self.audit.variants),poses=self.header['poses'],
                    width=self.header['width'],height=self.header['height'],totals=self.totals,
                    byLOD={k:self.lods[k]for k in sorted(self.lods)},
                    methodRows=len(self.methods),assetRows=len(self.assets),
                    methods=self.lines('methods')[:n],assets=self.lines('assets')[:n],
                    reverseOnly=list(islice(self.lines('reverse'),n)),
                    reverseWithoutFrontInOneView=len(self.queue['reverse-views']))


def load(path,checked,pack):
    if checked.is_dir():checked=checked/'families.csv.gz'
    require(checked.name=='families.csv.gz','use the checked families.csv.gz or its directory')
    pack=pack or checked.parent.parent/'game.db'
    before=sight.sha(path)
    header,footer=sight.read(path,pack)
    audit=groups.collect(checked.parent,pack)
    require(audit.hashes[pack.name]==header['packSHA256'],'pack changed during join')
    with gzip.open(path,'rb')as f:
        rows=(json.loads(line)for line in f)
        report=Report(header,(v for v in rows if v['type']=='variant'),audit)
    require(before==sight.sha(path),'sight changed during join')
    for k in ('front','front64','front256','reverse','reverseOnly','masked','noHit'):
        require(report.totals[k]==footer['totals'].get(k,0),('sight totals changed',k))
    require(report.totals['pairs']==footer['totals'].get('familyVariantPairs',0),'pair count mismatch')
    audit.hashes['sightSHA256']=before
    return report


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sight',type=Path)
    parser.add_argument('checked',type=Path)
    parser.add_argument('--pack',type=Path,help='Defaults to game.db one directory above checked')
    parser.add_argument('--format',choices=('summary','methods','assets','reverse','reverse-views','both','misses','pairs'),default='summary',
                        help='Default compact JSON, other formats emit JSON lines. '
                        'Reverse reports no front across the orbit. Reverse-views reports the '
                        'worst frame with reverse and no front per pair, including pairs seen head-on elsewhere.')
    parser.add_argument('--limit',type=int,help='Default eight examples in summary, unlimited in JSON lines')
    args=parser.parse_args(argv)
    if args.limit is not None and args.limit<1:parser.error('positive limit required')
    try:
        report=load(args.sight,args.checked,args.pack)
        if args.format=='summary':print(json.dumps(report.summary(args.limit or 8),indent=1))
        else:
            for row in islice(report.lines(args.format),args.limit):print(encoded(row))
    except BrokenPipeError:return
    except (OSError,ValueError,KeyError,TypeError,IndexError,EOFError,csv.Error,zlib.error,sqlite3.Error)as exc:
        parser.error(str(exc))


if __name__=='__main__':main()
