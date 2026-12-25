"""Read existing stock_pack, stock_risk and review records. No mesh replay or approval.

Run with --site . --scan ../survey-scan --out ../report.
Optional --lens view.json accepts extra stock_lens captures. --detail writes the
complete per-family checklist with the largest reachable local witness on each.
"""
import argparse,csv,gzip,hashlib,json,sqlite3,sys,zlib
from collections import Counter,defaultdict
from pathlib import Path
sys.dont_write_bytecode=True

ACTIONS=('repeat','reachable','masked','collapsed')
TYPES=('disc','edge','facet','multi','collapsed')
VIEWS=('grey','finished','grazing','underside')
# Scope hints only. Generic stock carrying an analogous finish is not assigned
# a specific fitting review. Operator hints never transfer images or approval.
ROUTES={
 2:'arched infill|drip cap|stone course|sill step|worn door step|keyed upright|tidal nosing',
 3:'peened pin|struck stud|through pin|roof rivet|tread pin|forged loop|diamond head|turned casting|bent bar',
 4:'quadrant knee|gallery knee',
 5:'timber|deck plank|floorboard bay|plank end check|bracket end faces',
 6:'timber',
 7:'scupper tooth|inlet bed|drain quatrefoil|lifting lead|pierced web|outlet recess|drain bore',
 8:'kerb stone|gutter sett|walking shoulder|carriageway bed|paving skirt',
 9:'kerb stone|gutter sett|walking shoulder|carriageway bed|paving skirt|damp paving|yard setts|yard wash paving',
 10:'settled flag|worn flag|settled paver|bedded cover|yard flag paving|annular floor bay|bath lozenge|bath border chip',
 13:'woven drop|reed sheaf|laid fibre|eave splint|reed and binding stock|reed fringe strip|sewn reed skin|rush roof bed|rush course|rooted tuft|creased leaf sprig|trailing shoot|trailing cluster|sedge tuft|coping moss|stonecrop rosette|moss sprig|creeper|fern clump|wound lashing|rigging line|woven banner|edged pennon|scalloped valance|notched cloth|striped awning|awning cloth|banner cloth|judicial cloth|heron hanging|woven lining|ferry hood|settled bed fill|screen panel|mat border weave',
 14:'hip soffit|barrel tile|flat tile|pitched fragment|splayed pan|scribed pan course|hanging lantern|paired apron leaves|apron sheet|flashing sheet|saddle skin|leaded quarry|open fired sleeve|soffit underlay',
 15:'tower pier|riven drum|riven capital|riven archivolt|battered turning|fractured crown faces|battered course|raked ashlar|spoiled plinth face'}
HINTS=defaultdict(list)
for i,ops in ROUTES.items():
    for op in ops.split('|'):HINTS[op].append(f'L1-{i:02}')

def require(q,msg):
    if not q:raise ValueError(msg)
def load(p):return json.loads(p.read_bytes())
def digest(p):
    if not p.is_file():return None
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def db(p):
    x=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
    x.execute('BEGIN')
    return x
def encode(v):return json.dumps(v,separators=(',',':'),allow_nan=False)
def rows(file,values):
    with file.open('w',newline='') as f:
        writer=None
        for v in values:
            if not writer:
                writer=csv.DictWriter(f,fieldnames=list(v))
                writer.writeheader()
            writer.writerow(v)

def method_hints(doc):
    """Optional local method lists supersede the Gideon reading suggestions."""
    rows=[v for v in doc['items'] if v['level']==1]
    chosen=defaultdict(list)
    if any('operators' in r for r in rows):
        for row in rows:
            names=row.get('operators',[])
            require(isinstance(names,list) and all(isinstance(name,str) and name.strip() for name in names),
                    ('bad operator list',row['id']))
            for op in dict.fromkeys(names):chosen[op].append(row['id'])
    else:
        known={v['id'] for v in rows}
        for op,ids in HINTS.items():
            chosen[op]=[key for key in ids if key in known]
    return chosen

def receipts(site,scan):
    # Use the site's own exact review and adjusted-input replay policy.
    sys.path.insert(0,str(site/'src'))
    import work,material_review
    doc=load(site/'plans/work.json')
    report=work.analyse(doc,site)
    active={v['id']:v for v in report['items']}
    seen={}
    for item in doc['items']:
        if item['level']!=1:continue
        rid=item['id'];a=active[rid]
        ms=item.get('milestone',{})
        token=item.get('reviewReceipt')
        state='absent'
        if token:
            state='changed'
            if token==work.receipt(ms) and work.current(site,dict(item,proof=ms)):state='current'
            elif 'replay' in a:state='replayed'
        # A current site receipt may cover different inputs than the scan.
        # Only compare recipe inputs copied into this frozen scan.
        inputs=ms.get('inputs',{}).copy()
        replay=None
        if state=='replayed':
            for trial in reversed(item.get('replays',[])):
                if trial.get('original')==token and trial.get('result')==a['replay'] and work.current(site,dict(item,proof=trial)):
                    inputs.update(trial['inputs']);replay=trial;break
        checked={k:digest(scan/k) for k in inputs if k.split('/')[0] in ('src','plans')}
        seen[rid]=dict(title=item['title'],state=state,receipt=token,scanDifferent=[k for k,h in checked.items() if h!=inputs[k]],
            scanUnchecked=sorted(set(inputs)-checked.keys()),replay=work.receipt(replay) if replay else None,
            evidence=sorted(ms.get('evidence',{})),replayEvidence=sorted((replay or {}).get('evidence',{})),remaining=ms.get('remaining',item['next']))
    path=site/'Review/material-review'
    material=material_review.report(load(path/'register.json'),path/'evidence.jsonl')
    hist=Counter()
    bindings=defaultdict(dict)
    for m in material['details']:
        for e in m['history']:hist[e['status']]+=1
        for u in m['uses']:
            key=(u['scope'],u['piece'],m['level'],u['variant'])
            bindings[key][m['material']]=(u['variant'] in m['measurements'],m['observed'])
    return seen,bindings,dict(summary=material['summary'],status=hist,register=digest(path/'register.json'),log=digest(path/'evidence.jsonl'))

def lenses(site,extras,maps=None,galleries=()):
    import finish
    from stock_lens import stain_digest
    maps=maps or site/'materials'
    extras=set(extras)
    for directory in galleries:
        require(directory.is_dir(),('missing gallery',str(directory)))
        found=list(directory.glob('view*.json'))
        require(found,('empty gallery',str(directory)))
        extras.update(found)
    cache={};records=[];by=defaultdict(list)
    for path in sorted(set((site/'Review/Physical').glob('**/view.json'))|set(extras)):
        d=load(path)
        state='unmatched'
        if not d.get('imageSHA256') or digest(path.with_suffix('.jpg'))!=d['imageSHA256']:state='image changed'
        elif not d.get('materials'):state='missing maps'
        else:
            for mat,hashes in d['materials'].items():
                if mat not in cache:cache[mat]=[digest(maps/(finish.substrate(mat)+ext)) for ext in ('.png','_n.png')]
                if None in cache[mat] or hashes!=cache[mat]:state='maps changed'
                if mat in finish.STAINS and d.get('pigments',{}).get(mat)!=stain_digest(mat):
                    state='pigment changed'
            if set(d['materials'])&{'leafcards','ricecards'} or 'cutout' in d:
                stamp=d.get('alphaSHA256')
                if isinstance(stamp,dict):
                    valid=(bool(stamp) and set(stamp)<={'leafcards','ricecards'} and
                           (set(d['materials'])&{'leafcards','ricecards'})<=stamp.keys() and
                           all(value and value==digest(maps/(key+'_a.png')) for key,value in stamp.items()))
                else:
                    valid=bool(stamp) and 'ricecards' not in d['materials'] and stamp==digest(maps/'leafcards_a.png')
                if not valid:state='mask changed'
        row=dict(file=str(path),image=d.get('imageSHA256'),status=state,groups=len(d.get('exposed',[])))
        records.append(row)
        if state=='unmatched':by[d['zone'],d['key'],d['lod'],d['geometry']].append((d,row))
    return by,records

def check_job(unit,r,record,recipe):
    require(record['profile']==recipe['profile'] and record['cards']==recipe['leafcards'],('profile',unit))
    require(record['families']==[f[0] for f in r['families']],('family order',unit))
    variants={v['sha']:v for v in record['variants']}
    require(len(variants)==len(record['variants'])==len(r['variants']),('variants',unit))
    for v in r['variants']:
        q=variants.pop(v['sha'])
        require(v['scale']==q['scale'] and sum(v['scope'].values())==q['copies'],('placement',unit))
        measures=defaultdict(list)
        for item in q['measure']:
            require(0<=item[0]<len(r['families']) and 0<=item[2]<=3 and item[3]>0,('bad witness',unit))
            measures[item[0]].append(item)
        require(len(v['stats'])==len(r['families']),('stats',unit))
        for i,stats in enumerate(v['stats']):
            totals=[0]*5
            for row in measures.get(i,()):totals[row[1]]+=row[3]
            require(totals==[stats[j] for j in (3,2,4,6,5)],('warnings',unit,i))
        yield v,q['copies'],measures

def witness(w):
    if not w:return ''
    i,c,a,count,mm,m,t,side,aim,eye=w
    return encode([TYPES[c],mm,m,t,side,aim,eye])
def check_flags(c):
    return '|'.join([k for k in ('collapsed','reachable','masked','repeat') if c[k]] or ['no warnings'])
def detail_row(fh,variant,uid,op,joint,materials,scope,stats,paths,best,flags,px):
    fh.writerow([variant,uid,op,joint,','.join(materials),scope,stats[0],paths,check_flags(flags),*(flags[k] for k in ACTIONS),px,witness(best)])

def associations(site,variants,reviews):
    # Check paired records where the piece name and expected packed hash appear
    # together. A SHA found anywhere in a document is insufficient. These are
    # unscaled measurements, independent of scaled-family image receipts.
    keys=defaultdict(list);hashes=defaultdict(set)
    for v in variants:
        if v['zone']=='exterior' and v['lod']==0:
            keys[v['piece']].append(v)
            hashes[v['mesh']].add(v['piece'])
    doc={a['id']:a for a in load(site/'plans/work.json')['items']}
    for rid,file,piece,field in [('L1-13','combined.json','piece','after'),('L1-14','roof152.json','key','mesh'),('L1-14','ends152.json','key','mesh')]:
        relative='Review/Physical/'+rid+'/'+file
        if rid not in reviews or relative not in reviews[rid]['evidence']:continue
        path=site/relative
        if not path.is_file():continue
        valid=digest(path)==doc[rid]['milestone']['evidence'][relative]
        data=load(path)
        entries=data['records'] if rid=='L1-13' else data['receipts']
        if isinstance(entries,dict):entries=entries.values()
        for index,b in enumerate(entries):
            key=b[piece];want=b.get(field);candidates=keys[key]
            if 'geometry' in b:
                candidates=[v for v in candidates if v['geometry']==b['geometry'] and
                            v['owners']==b['owners'] and json.loads(v['scale'])==b['scale']]
            state=('changed evidence' if not valid else 'unavailable' if not candidates else
                   'named mesh' if want and all(want==v['mesh'] for v in candidates)
                   else 'other piece' if hashes.get(want) else 'different mesh')
            yield dict(review=rid,proof=relative,index=index,piece=key,field=field,recorded=want,
                       scanMesh=candidates[0]['mesh'] if candidates else '',match=state,
                       matchingNames='|'.join(sorted(hashes.get(want,()))),
                       scaleRows='|'.join(str(v['variantIndex']) for v in candidates))

def priorities(variants):
    # Keep recurrence and size independent. Isolated backing planes often have
    # larger inscribed discs than the occupied face. Make the ray sign explicit.
    near=[r for r in variants if r['lod']==0 and r['piece'] not in ('Water','Land','Datum')]
    buckets=defaultdict(list)
    for v in near:
        if v['masked']:
            buckets['Alpha both sides'].append((v['copies'],v['masked'],v,''))
        if not v['reachable']:continue
        if v['disc']:
            disc=json.loads(v['disc'])
            aim,eye=disc[-2:];vertical=(eye[2]-aim[2])/.149
            direction='above' if vertical>.8 else 'below' if vertical<-.8 else 'side'
            buckets['Disc from '+direction].append((disc[2],v['copies'],v,'disc'))
        buckets['Recurring '+v['zone']].append((v['copies'],v['reachable'],v,'disc' if v['disc'] else 'edge'))
    for name,items in sorted(buckets.items()):
        seen=set()
        for x,y,v,field in sorted(items,key=lambda a:(-a[0],-a[1],a[2]['variantIndex'])):
            if v['piece'] in seen:continue
            seen.add(v['piece'])
            yield dict(queue=name,rank=len(seen),**{k:v[k] for k in ('variantIndex','zone','piece','scale','copies','reachable','masked')},
                       witness=field,detail=v.get(field,'') if field else '')
            if len(seen)==12:break

def run(args,fh):
    scan=args.scan.resolve();site=args.site.resolve();out=args.out
    frozen=digest(site/'plans/work.json')
    routes=method_hints(load(site/'plans/work.json'))
    logs,bindings,material=receipts(site,scan)
    lenses_by,views=lenses(site,args.lens,args.maps,args.gallery)
    base=db(scan/'game.db');risk=db(scan/'risks.db')
    recipe,=base.execute('SELECT stamp FROM receipt').fetchone()
    recipe=json.loads(recipe)
    reference=load(scan/'disposition.json')
    require(recipe['columns'][2:7]==['longEdges','flatDiscs','facetCandidates','degenerateFaces','nonManifoldEdges'],'unknown pack schema')
    totals=Counter();coverage=Counter();risk_totals=defaultdict(Counter)
    family_seen=defaultdict(set)
    methods=defaultdict(Counter);variants=[];latest={};checks=Counter()
    detail=csv.writer(fh) if fh else None
    if detail:detail.writerow('variantIndex family operator joint materials exposure faces relatedReviews checks repeat reachable masked collapsed lensPixels largestReachable'.split())
    for zone,key,lod,copies,time,error,blob in base.execute('SELECT * FROM scoped_job ORDER BY zone,piece,lod'):
        unit=(zone,key,lod)
        require(blob and not error,('incomplete pack',unit))
        r=json.loads(zlib.decompress(blob));level=('near','far')[lod]
        m=risk.execute('SELECT sha,owner,policy,data FROM jobs WHERE zone=? AND piece=? AND lod=?',unit).fetchone()
        require(m and m[:2]==(r['mesh'],r['owners']),('changed mesh or owners',unit))
        require([m[2],recipe['profile'],recipe['leafcards']] in reference['policies'],('sampling changed',unit))
        coverage['jobs']+=1
        for v,n,measures in check_job(unit,r,json.loads(zlib.decompress(m[3])),recipe):
            ix=len(variants)+1; tag=zone+str(lod)
            coverage[tag]+=n;coverage['variants']+=1
            matched=[bindings[(s,key,level,v['sha'])] for s in v['scope'] if (s,key,level,v['sha']) in bindings]
            px=Counter()
            for d,row in lenses_by.get((*unit,v['sha']),[]):
                if d['profile']!=recipe['profile'] or d['scale']!=v['scale'] or d['mesh']!=r['mesh']:continue
                index={a[0]:a for a in r['families']}
                if d.get('owners')!=r['owners'] or any(t['family'] not in index or index[t['family']][2]!=t['operator'] for t in d['exposed']):
                    row['status']='different owner';continue
                for t in d['exposed']:
                    front=t['pixels']-t['reversePixels']
                    require(0<=front<=t['pixels'],('invalid coverage',d['key']))
                    if front:px[t['family']]=max(px[t['family']],front)
                row.update(status='matched',variantIndex=ix)
            matched_all=bool(matched) and len(matched)==len(v['scope'])
            checks[tag+'_wholeGeometrySameScopes']+=int(matched_all)
            seen=sum(bool(o) for a in matched for b,o in a.values())
            methods_here=defaultdict(Counter);all_flags=Counter();peaks={};groups=0
            for i,(f,stat) in enumerate(zip(r['families'],v['stats'])):
                uid,kind,op,count,active,buried,mats,joint,exposure,profile=f
                if not stat[0]:
                    totals['noSurvivingTriangles']+=1
                    continue
                groups+=1
                hints='|'.join(routes[op])
                flags=Counter();best=None
                for w in measures.get(i,()):
                    _,code,flag,num,mm,mat,triangle,side,aim,eye=w
                    flags[ACTIONS[flag]]+=num
                    risk_totals[tag][TYPES[code]+'_'+str(flag)]+=num*n
                    family_seen[flag].add(uid)
                    if flag==1:
                        if not best or mm>best[4]:best=w
                        if code not in peaks or mm>peaks[code][0][4]:peaks[code]=(w,uid,op)
                if detail:detail_row(detail,ix,uid,op,joint,mats,exposure,stat,hints,best,flags,px[uid])
                all_flags.update(flags)
                totals['familyVariantPairs']+=1
                totals['pairsWithLensPixels']+=int(px[uid]>0)
                totals['pairsWithReachable']+=int(flags['reachable']>0)
                totals['pairsWithoutMethodHint']+=int(not hints)
                row=methods_here[op]
                row['groups']+=1;row['groupsWithLensPixels']+=int(px[uid]>0)
                row.update(flags)
                if best and (op not in latest or (best[4],n)>(latest[op][0][4],latest[op][1])):
                    latest[op]=(best,n,ix,key,uid)
            priority=max((a[0][4] for a in peaks.values()),default=0)
            for op,c in methods_here.items():
                dst=methods[op];dst['variants']+=1;dst['placements']+=n
                dst['groups']+=c['groups'];dst['groupsWithLensPixels']+=c['groupsWithLensPixels']
                dst['sameGeometryVariants']+=int(matched_all)
                for name in ACTIONS:
                    dst[name+'Variants']+=int(c[name]>0)
                    dst[name+'Warnings']+=c[name]*n
                if c['reachable']:dst[level+'ReachablePlacements']+=n
            if not groups:checks['emptyVariants']+=1
            for name in ACTIONS:checks[name+'Variants']+=int(all_flags[name]>0)
            if not all_flags:checks['withoutWarnings']+=1
            # Candidate rays are first-hit proxies only. Keep masked and unobserved
            # groups unresolved even if another family in this same carrier was seen.
            variants.append(dict(variantIndex=ix,zone=zone,piece=key,lod=lod,scale=encode(v['scale']),copies=n,scopes=encode(v['scope']),
                geometry=v['sha'],mesh=r['mesh'],owners=r['owners'],groups=groups,methods='|'.join(sorted(methods_here)),
                matchedScopes=len(matched),registerMeasuredBindings=sum(b for a in matched for b,o in a.values()),
                registerObservedBindings=seen,lensGroups=len(px),checks=check_flags(all_flags),
                **{k:all_flags[k] for k in ACTIONS},maxReachableMM=priority,
                **{TYPES[i]:encode([u,op,*json.loads(witness(w))[1:]]) for i in range(4) for w,u,op in ([peaks[i]] if i in peaks else [])} ))
    require(coverage==reference['coverage'] and coverage['jobs']==recipe['jobs']==risk.execute('SELECT count(*) FROM jobs').fetchone()[0],'coverage mismatch')
    require(risk_totals==reference['totals'],'disposition warning totals differ')
    require({reference['actions'][code]:len(ids) for code,ids in family_seen.items()}==reference['uniqueFamilies'],'disposition family totals differ')
    require(reference['compared']==dict(exact=len(variants)) and not any(reference[k] for k in ['changed','unmeasured']),'incomplete disposition')
    fields='variants placements groups groupsWithLensPixels sameGeometryVariants nearReachablePlacements farReachablePlacements repeatVariants reachableVariants maskedVariants collapsedVariants repeatWarnings reachableWarnings maskedWarnings collapsedWarnings'.split()
    inventory=[]
    for op,c in sorted(methods.items(),key=lambda q:-q[1]['nearReachablePlacements']):
        top=latest.get(op)
        inventory.append(dict(operator=op,relatedReviews='|'.join(routes[op]),**{k:c[k] for k in fields},
            peakVariant=top[2] if top else '',peakKey=top[3] if top else '',peakFamily=top[4] if top else '',peakWitness=witness(top[0]) if top else ''))
    for a in variants:
        for k in TYPES[:4]:a.setdefault(k,'')
        checks['queue_'+a['checks']]+=1
    linked=list(associations(site,variants,logs))
    require(digest(site/'plans/work.json')==frozen,'work list changed during review')
    rows(out/'mesh-receipts.csv',linked)
    rows(out/'priorities.csv',priorities(variants))
    rows(out/'variants.csv',variants);rows(out/'methods.csv',inventory)
    result=dict(meshEvidence=Counter(v['review']+' '+v['match'] for v in linked),siteWorkSHA=frozen,scope='Unresolved stock checklist. No automatic approvals or exceptions. Related review IDs are suggested reading, not transferable coverage.',
        witnessColumns=['family','operator','millimetres','material','triangle','side','aim','eye'],recipe=recipe,disposition=digest(scan/'disposition.json'),
        coverage=coverage,methods=len(inventory),relatedMethods=sum(bool(m['relatedReviews']) for m in inventory),
        checks=checks,totals=totals,uniqueFamilies=reference['uniqueFamilies'],material=material,lens=views,reviews=logs)
    (out/'summary.json').write_text(json.dumps(result,indent=1)+'\n')
    print(encode({k:result[k] for k in ('coverage','methods','relatedMethods','totals','checks','material','lens')}))
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--site',type=Path,required=True);cli.add_argument('--scan',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True);cli.add_argument('--detail',action='store_true')
    cli.add_argument('--lens',type=Path,action='append',default=[])
    cli.add_argument('--maps',type=Path,help='Exact baked colour and normal directory used by lens snapshots')
    cli.add_argument('--gallery',type=Path,action='append',default=[])
    args=cli.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    if args.detail:
        with gzip.open(args.out/'families.csv.gz','wt',compresslevel=3,newline='') as fh:run(args,fh)
    else:run(args,None)
