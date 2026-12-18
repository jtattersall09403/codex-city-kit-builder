"""Audit stock_evidence details against the exact stock_pack snapshot.

python stock_groups.py current --pack game.db
python stock_groups.py current --format cuts --piece Home20
python stock_groups.py current --format families --limit 20 --state split

Reports on stdout only. Reads no source assets, rewrites no review state.
The lens column records the greatest matched front pixel count from the input
report. A repeat or a physical counterpart does not inherit that count.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import zlib

ACTIONS=('repeat','reachable','masked','collapsed')
HEAD=('faces','features','longEdges','flatDiscs','facetCandidates','degenerateFaces',
      'nonManifoldEdges','longest','diameter','shapeTouches','firstTriangle')


def encode(x):
    return json.dumps(x,allow_nan=False,sort_keys=True,separators=(',',':'))


def token(x):
    return hashlib.sha256(encode(x).encode()).hexdigest()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def need(condition,hint):
    if not condition:
        raise ValueError(hint)


def parsed(family,lod):
    uid,kind,operator,count,active,buried,materials,joint,exposure,profile=family
    spec=dict(kind=kind,operator=operator,materials=materials,join=joint,
              exposure=exposure,profile=profile,lod=lod)
    need(uid==token(spec)[:24],('invalid family ID',uid))
    need(min(count,active,buried)>=0 and (active<=count or (kind=='raw' and count==0 and active==1)) and len(materials)==len(set(materials)),
         ('invalid stock definition',uid))
    return spec


def status(counts):
    return '|'.join(k for k in ("collapsed","reachable","masked","repeat") if counts[k]) or 'no warnings'


def integer(row,k):
    value=int(row[k])
    need(value>=0,('negative count',k))
    return value


def collect(directory,pack):
    folder=Path(directory)
    pack=Path(pack or folder.parent/'game.db').resolve()
    inputs=[folder/'summary.json',folder/'variants.csv',folder/'families.csv.gz',pack]
    fingerprints={p.name:digest(p) for p in inputs}
    doc=json.loads(inputs[0].read_bytes())
    con=sqlite3.connect(pack.as_uri()+'?mode=ro',uri=True)
    try:
        con.execute('PRAGMA query_only=ON')
        con.execute('BEGIN')
        with inputs[1].open(newline='') as a,gzip.open(inputs[2],'rt',newline='') as b:
            out=validate(con,doc,csv.DictReader(a),csv.DictReader(b))
    finally:
        con.close()
    need(all(fingerprints[p.name]==digest(p)for p in inputs),'inputs changed during audit')
    return Audit(out,fingerprints)


def validate(con,doc,variants,details):
    stamp,=con.execute('SELECT stamp FROM receipt').fetchall()
    recipe=json.loads(stamp[0])
    need(doc['recipe']==recipe,'different pack recipe')
    need(recipe['schema']==2 and tuple(recipe['columns'])==HEAD,'unsupported stock_pack schema')
    families={}
    coverage=Counter()
    totals=Counter()
    mapped=Counter()
    for proof in doc['lens']:
        if proof['status']=='matched':
            mapped[proof['variantIndex']]+=proof['groups']
    pieces={}
    rows=[]
    for zone,key,lod,copies,error,blob in con.execute(
            'SELECT zone,piece,lod,copies,error,data FROM scoped_job ORDER BY zone,piece,lod'):
        need(not error and blob and lod in (0,1),('invalid pack job',zone,key,lod))
        job=json.loads(zlib.decompress(blob))
        ids=[f[0] for f in job['families']]
        need(len(ids)==len(set(ids)),('duplicate family',key))
        for f in job['families']:
            spec=parsed(f,lod)
            need(families.setdefault(f[0],spec)==spec,('family collision',f[0]))
        coverage['jobs']+=1
        placements=0
        scales=set()
        for v in job['variants']:
            coverage['variants']+=1
            ix=coverage['variants']
            label=(ix,zone,key,lod)
            vr=next(variants,None)
            need(vr and (int(vr['variantIndex']),vr['zone'],vr['piece'],int(vr['lod']))==label,
                 ('variant mismatch',label))
            scale=tuple(v['scale'])
            need(len(scale)==3 and all(x>0 and math.isfinite(x) for x in scale)
                 and scale not in scales,('invalid or duplicate scale',label))
            scales.add(scale)
            n=sum(v['scope'].values())
            need(n>0 and all(type(i)is int and i>0 for i in v['scope'].values()),('copies',label))
            placements+=n
            coverage[zone+str(lod)]+=n
            need(json.loads(vr['scale'])==list(scale) and json.loads(vr['scopes'])==v['scope']
                 and int(vr['copies'])==n,('variant placement mismatch',label))
            need((vr['geometry'],vr['mesh'],vr['owners'])==(v['sha'],job['mesh'],job['owners']),
                 ('packed geometry or ownership mismatch',label))
            stats=v['stats']
            need(len(stats)==len(ids) and sum(r[0]for r in stats)==job['faces'],('faces',label))
            materials=Counter(m for f,r in zip(job['families'],stats) if r[0] for m in f[6])
            variant=dict(index=ix,zone=zone,piece=key,lod=lod,scale=scale,copies=n,scopes=v['scope'],
                         geometry=v['sha'],mesh=job['mesh'],owners=job['owners'],faces=job['faces'])
            pieces[ix]=variant
            check=Counter()
            peak=0
            methods=set()
            for f,r in zip(job['families'],stats):
                uid,kind,op,count,active,buried,mats,joint,env,profile=f
                if not r[0]:
                    totals['noSurvivingTriangles']+=1
                    continue
                d=next(details,None)
                need(d and (int(d['variantIndex']),d['family'],d['operator'],d['joint'],d['materials'],
                     d['exposure'],int(d['faces']))==(ix,uid,op,joint,','.join(mats),env,r[0]),
                     ('detail mismatch',label,uid))
                methods.add(op)
                flags={k:integer(d,k) for k in ACTIONS}
                # stock_risk routes every measured warning to exactly one action.
                need(sum(flags.values())==sum(r[2:7]) and d['checks']==status(flags),
                     ('warning mismatch',label,uid))
                px=integer(d,'lensPixels')
                locator=r[-1]
                need(locator and locator[0]in mats and locator[1]>=0,('bad first triangle',label,uid))
                witness=d['largestReachable']
                need(bool(witness)==bool(flags['reachable']),('witness mismatch',label,uid))
                if witness:
                    w=json.loads(witness)
                    need(len(w)==7 and w[0] in ('edge','disc','facet','multi') and w[2]in mats and w[1]>=0 and w[3]>=0,('bad witness',label,uid))
                    peak=max(peak,w[1])
                # The scaled SHA covers the complete ordered material buffers,
                # including normals and UVs. DB statistics alone cannot identify
                # a submesh inside a shared material. Require sole ownership of
                # ALL materials for cross-level geometry-only comparisons.
                unique=bool(mats) and all(materials[m]==1 for m in mats)
                common=(recipe["profile"],recipe["leafcards"],zone,key,job['mesh'],v['sha'],scale)
                if unique:
                    descriptor=(kind,op,joint,env,mats,profile,count,active,buried,r)
                    probe=token([common,descriptor])
                else:
                    probe=token([common,lod,job['owners'],uid])
                rows.append((uid,ix,probe,px,flags,count,active,buried,r[0],locator,unique,witness))
                check.update(flags)
                check['groups']+=1
                check['lensGroups']+=int(px>0)
                totals['familyVariantPairs']+=1
                totals['pairsWithLensPixels']+=int(px>0)
                totals['pairsWithReachable']+=bool(flags['reachable'])
                totals['pairsWithoutMethodHint']+=not d['relatedReviews']
            need(all(check[k]==integer(vr,k)for k in (*ACTIONS,'groups','lensGroups'))
                 and vr['checks']==status(check),('variant counts',label))
            need(float(vr['maxReachableMM'])==peak and vr['methods']=='|'.join(sorted(methods)),('variant measurements',label))
            need(check['lensGroups']<=mapped[ix],('missing matched lens record',label))
        need(placements==copies,('placement total',key,lod))
    need(next(variants,None)is None and next(details,None)is None,'extra input rows')
    need(not set(mapped)-pieces.keys(),'orphan lens')
    need(coverage==Counter(doc['coverage'])and coverage['jobs']==recipe['jobs'],'coverage mismatch')
    need(totals==Counter(doc['totals']),('summary mismatch',totals))
    return pieces,families,rows,recipe


class Audit:
    def __init__(self,raw,hashes):
        self.variants,self.families,self.rows,self.recipe=raw
        self.hashes=hashes
        self.by_family=defaultdict(list)
        self.by_probe=defaultdict(list)
        self.by_variant=defaultdict(list)
        for r in self.rows:
            self.by_family[r[0]].append(r)
            self.by_variant[r[1]].append(r)
            self.by_probe[r[2]].append(r)
        for bucket in self.by_probe.values():
            need(len(bucket)==1 or (len(bucket)==2 and {self.variants[r[1]]['lod']for r in bucket}=={0,1}),
                 'ambiguous equivalence')

    def counts(self,rows):
        direct=sum(bool(r[3])for r in rows)
        return dict(cuts=len(rows),direct=direct,unseen=len(rows)-direct,
                    reachable=sum(bool(r[4]['reachable'])for r in rows),
                    masked=sum(bool(r[4]['masked'])for r in rows),
                    repeat=sum(bool(r[4]['repeat'])for r in rows),
                    collapsed=sum(bool(r[4]['collapsed'])for r in rows),
                    multiOccurrence=sum(r[6]>1 for r in rows),
                    placementCuts=sum(self.variants[r[1]]['copies']for r in rows),
                    distinctPhysicalGroups=len({r[2]for r in rows}))

    def cut(self,r):
        uid,ix,probe,px,flags,n,active,buried,faces,loc,unique,witness=r
        item=self.variants[ix]
        peers=[(u,j) for u,j,*_ in self.by_probe[probe] if j!=ix]
        return dict(variant=ix,piece=item['piece'],zone=item['zone'],lod=item['lod'],scale=item['scale'],
                    family=uid,**{k:v for k,v in self.families[uid].items()if k!='lod'},
                    copies=item['copies'],scopes=item['scopes'],occurrences=n,active=active,
                    buried=buried,faces=faces,first=loc,probe=probe,soleOwner=unique,
                    counterpart=peers,frontPixels=px,**flags,witness=json.loads(witness) if witness else None)

    def family(self,uid,rows):
        return dict(family=uid,**self.families[uid],**self.counts(rows),
                    variants=[r[1]for r in rows])

    def variant(self,ix,rows):
        return dict(**self.variants[ix],**self.counts(rows))

    def probe(self,probe,rows):
        sample=self.cut(rows[0])
        return dict(probe=probe,**self.counts(rows),piece=sample['piece'],zone=sample['zone'],
                    scale=sample['scale'],kind=sample['kind'],operator=sample['operator'],
                    materials=sample['materials'],join=sample['join'],exposure=sample['exposure'],
                    profile=sample['profile'],members=[
                        dict(family=r[0],variant=r[1],lod=self.variants[r[1]]['lod'],
                             copies=self.variants[r[1]]['copies'],frontPixels=r[3]) for r in rows])

    def report(self):
        groups=list(self.by_family.values())
        pairs=[p for p in self.by_probe.values()if len(p)>1]
        hits=Counter('all' if all(r[3]for r in group) else 'some' if any(r[3]for r in group)
                     else 'none' for group in groups)
        distinct={(v['piece'],v['zone'],v['geometry'],v['mesh'],v['scale']) for v in self.variants.values()}
        def best(log,fn,order):
            return [fn(k,rows)for k,rows in sorted(log.items(),key=order)[:12]]
        return dict(
            scope='Snapshot measurements only. No review decisions. A direct sample is any positive matched front pixel count. It may show only part of a cut.',
            reuse='Repeated placements can share an isolated shape probe. Cross-level candidates require identical piece, zone, scale, full scaled and unscaled mesh, construction excluding detail, counts, measured statistics and unambiguous material ownership. Light, maps, dirt, contact, reverse views and placed visibility remain separate. No pixel counts transfer.',
            limits='One row can aggregate several occurrences. This pack does not retain individual cut lengths or per-occurrence geometry hashes. Equal methods, profiles, face counts or warning totals cannot establish an identical cut.',
            terms='Cuts are family and variant pairs with surviving triangles. MultiOccurrence counts cuts with several surviving operations. PlacementCuts sums copies per pair across both levels. DistinctPhysicalGroups is a count of shape groups, not a camera or review count. Priority carriers rank by unseen cuts times copies.',
            distinctScaledMeshHashes=len({v['geometry'] for v in self.variants.values()}),
            inputs=self.hashes,profile=self.recipe['profile'],leafcards=self.recipe['leafcards'],
            variants=len(self.variants),geometryCarriers=len(distinct),families=len(groups),
            directByFamily=hits,familiesAcrossVariants=sum(len(g)>1 for g in groups),
            repeatedPlacementPairs=sum(self.variants[r[1]]['copies']>1 for r in self.rows),
            equivalentDetailPairs=len(pairs),directInOnlyOneDetail=sum(bool(p[0][3])!=bool(p[1][3])for p in pairs),
            totals=self.counts(self.rows),
            sections={z+str(l):self.counts([r for r in self.rows if self.variants[r[1]]['zone']==z and self.variants[r[1]]['lod']==l])
                      for z,l in sorted({(i['zone'],i['lod'])for i in self.variants.values()})},
            mostSplit=best(self.by_family,self.family,lambda p:(-len(p[1]),p[0])),
            priorityCarriers=best(self.by_variant,self.variant,
                lambda p:(-sum(not r[3]for r in p[1])*self.variants[p[0]]['copies'],p[0])),
            counterpartExamples=[self.cut(p[0])for p in pairs[:6]])


def selected(audit,args):
    for r in audit.rows:
        uid,ix,probe,px,flags=r[:5]
        spec=audit.families[uid]
        v=audit.variants[ix]
        if args.family and args.family!=uid:continue
        if args.variant and args.variant!=ix:continue
        if args.piece and v['piece']!=args.piece:continue
        if args.zone and v['zone']!=args.zone:continue
        if args.operator and args.operator!=spec['operator']:continue
        if args.material and args.material not in spec['materials']:continue
        if args.lod is not None and args.lod!=v['lod']:continue
        state=args.state
        if state=='direct' and not px:continue
        if state=='unseen' and px:continue
        if state=='split' and len(audit.by_family[uid])<=1:continue
        if state=='counterpart' and len(audit.by_probe[probe])<=1:continue
        if state=='copies' and v['copies']<=1:continue
        if state in flags and not flags[state]:continue
        yield r


def lines(audit,args):
    if args.format=='cuts':
        for r in selected(audit,args):
            yield audit.cut(r)
        return
    column,fn={'families':(0,audit.family),'variants':(1,audit.variant),'probes':(2,audit.probe)}[args.format]
    group=defaultdict(list)
    for r in selected(audit,args):
        group[r[column]].append(r)
    for k in sorted(group):
        yield fn(k,group[k])


def main(argv=None):
    from itertools import islice
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Direct means any matched positive front pixel count. No decisions transfer. '
               'JSONL filters select rows before computing family and variant totals. '
               'Split and counterpart refer to the full snapshot. '
               'Repeat selects the warning category. Copies selects multiple physical placements.')
    p.add_argument('directory',type=Path,help='Directory of stock_evidence summary and both detail tables')
    p.add_argument('--pack',type=Path,help='Defaults to game.db one directory above')
    p.add_argument('--format',choices=('summary','cuts','families','variants','probes'),default='summary',
                   help='Default full summary JSON. Other options emit JSON lines')
    g=p.add_argument_group('JSONL filters, exact values')
    g.add_argument('--family')
    g.add_argument('--variant',type=int)
    g.add_argument('--piece')
    g.add_argument('--zone')
    g.add_argument('--operator')
    g.add_argument('--material')
    g.add_argument('--lod',type=int,choices=(0,1),help='0 near or 1 far')
    g.add_argument('--state',choices=('all','direct','unseen','split','counterpart','copies',*ACTIONS))
    g.add_argument('--limit',type=int)
    args=p.parse_args(argv)
    if args.format=='summary' and any(getattr(args,k) is not None for k in
            ('family','variant','piece','zone','operator','material','lod','state','limit')):
        p.error('Select --format cuts, probes, families or variants for filtered JSONL')
    for k in ('variant','limit'):
        x=getattr(args,k)
        if x is not None and not 0<x<=sys.maxsize:p.error('--'+k+' must be positive')
    try:
        audit=collect(args.directory,args.pack)
        if args.format=='summary':
            print(json.dumps(audit.report(),allow_nan=False,indent=2))
        else:
            for item in islice(lines(audit,args),args.limit):
                print(encode(item))
    except BrokenPipeError:
        return
    except (ValueError,KeyError,TypeError,IndexError,OverflowError,sqlite3.Error,zlib.error,
            OSError,EOFError,csv.Error) as exc:
        p.error(str(exc))


if __name__=='__main__':
    main()
