"""Read-only rollups of stock_pack results. No generated geometry is required."""
from collections import Counter,defaultdict
from pathlib import Path
import gzip,json,sqlite3,zlib

MEASURES=['faces','features','longEdges','flatDiscs','facetCandidates','degenerateFaces','nonManifoldEdges']
PEAKS=['longest','diameter']
INVENTORY={'surface','stock','composite'}
NOTES=[
    'Counts use actual copies of each scale. Families shared by two or more placements or occurrences are flagged separately.',
    'Each named operation is measured after relief, erosion and burial. Fully removed operations have no surviving triangles. No evidence is granted by removal.',
    'Shape count follows the export limit of 60,000 corners per material chunk. A shape may touch multiple families. Only placement and job totals are additive across material chunks.',
    'Whole carriers retain exact packed triangle order through the grain reader. Edges crossing families belong to the first incident triangle. Long features and single-triangle discs use the 40 mm reference. Intentional sharp folds can be facet candidates.',
    'Representative cuts favour retained geometry, then repeat count. Exception counts cover hidden surfaces too. Local triangle indices are zero-based within their material group.',
    'Matches compare incoming atlas buffers to generated local geometry. A different source or game variant stays unbound. Planned seats and boxes are included as planning proxies.',
    'This diagnostic cannot establish visibility, good joins, shader response, collision, game performance, export or visual acceptance.'
]


def build(path,query=None):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    db.execute('BEGIN')
    stamp=json.loads(db.execute('SELECT stamp FROM receipt').fetchone()[0])
    if not stamp or stamp.get('schema') not in (1,2) or stamp['columns']!=MEASURES+PEAKS+['shapeTouches','firstTriangle']:
        raise ValueError('Invalid or incompatible receipt')
    families={}
    stats=defaultdict(Counter)
    work=Counter(complete=0,failed=0,pending=0,seconds=0.)
    matches=[]
    errors=[]
    differences=[]
    diagnostics=[]
    for zone,key,lod,copies,elapsed,error,data in db.execute('SELECT * FROM scoped_job ORDER BY lod,zone,piece'):
        unit=stats[lod,zone]
        unit['placements']+=copies
        unit['keys']+=1
        if error:
            errors.append([zone,key,lod,copies,error])
            work['failed']+=1
            continue
        if not data:
            work['pending']+=1
            continue
        work['seconds']+=elapsed
        work['complete']+=1
        unit['measured']+=copies
        row=json.loads(zlib.decompress(data))
        descriptor=row['families']
        if query and not any(f[0].startswith(query) for f in descriptor):continue
        if row['faces']==0:unit['empty']+=copies
        if sum(sum(v['scope'].values()) for v in row['variants'])!=copies:
            raise ValueError('Inconsistent placement weights')
        for v in row['variants']:
            n=sum(v['scope'].values())
            matched=sum(ct for scope,ct in v['scope'].items() if row['installed'][scope]==row['mesh'])
            unit['matched' if row['faces'] else 'matchedEmpty']+=matched
            unit['different']+=n-matched
            if n!=matched:differences.append((zone,key,lod,v['scale'],n-matched))
            unit['scales']+=1
            unit['reusedMeasurements']+=int(v.get('reused',False))
            unit['shapeChunks']+=n*v['shapes']
            unit['uniqueScaleFaces']+=row['faces']
            unit['uniqueScaleShapes']+=v['shapes']
            if sum(r[0] for r in v['stats'])!=row['faces']:raise ValueError('Inconsistent face count')
            for desc,m in zip(descriptor,v['stats'],strict=True):
                fid,kind,operator,count,retained,buried,materials,joint,exposure,profile=desc
                if query and not fid.startswith(query):continue
                named=kind in INVENTORY
                if fid not in families:
                    families[fid]=dict(id=fid,lod=lod,kind=kind,operator=operator,materials=materials,
                       joint=joint,exposure=exposure,profile=profile,counts=Counter(),variants=0,
                       longest=0.,diameter=0.,representative=None,rank=(),issues=Counter())
                record=families[fid]
                record['variants']+=1
                c=record['counts']
                c['copies']+=n
                c['operations']+=n*count
                c['boundOperations']+=matched*count if row['faces'] else 0
                c['surviving']+=n*retained if named else 0
                c['removed']+=n*(count-retained) if named else 0
                c['buriedTriangles']+=n*buried
                c['shapeTouches']+=n*m[9]
                if not named:
                    unit[kind+'Triangles']+=n*m[0]
                    if kind!='raw':diagnostics.append((zone,key,lod,v['scale'],kind,fid,n*m[0]))
                if named:
                    unit['operations']+=n*count
                    unit['surviving']+=n*retained
                    if joint=='unspecified':unit['unspecifiedJoint']+=n*count
                for j,k in enumerate(MEASURES):
                    c[k]+=n*m[j]
                    unit[k]+=n*m[j]
                    if j>1 and m[j]:record['issues'][k]+=1
                if not m[0]:record['issues']['absent']+=1
                if n!=matched:record['issues']['unbound']+=1
                for j,k in enumerate(PEAKS):
                    record[k]=max(record[k],m[7+j])
                    unit[k]=max(unit[k],m[7+j])
                rank=(bool(m[0]),n*max(1,retained),n,m[0])
                if rank>record['rank']:
                    record['rank']=rank
                    record['representative']=dict(zone=zone,piece=key,scale=v['scale'],copies=n,
                       scope=min(v['scope']),locator=m[10],mesh=row['mesh'],geometry=v['sha'])
                if query:
                    matches.append(dict(id=fid,lod=lod,zone=zone,piece=key,scale=v['scale'],
                      placements=v['scope'],matchedCopies=matched,installed=row['installed'],
                      mesh=row['mesh'],geometry=v['sha'],measurement=dict(zip(stamp['columns'],m)),
                      occurrences=count,surviving=retained if named else None,buriedTriangles=buried))
    db.close()
    ordered=sorted(families.values(),key=lambda f:(f['lod'],-f['counts']['operations'],f['id']))
    operators=defaultdict(Counter)
    distribution=defaultdict(Counter)
    for row in ordered:
        del row['rank']
        c=row['counts']
        row['shared']=c['operations']>1 and row['kind'] in INVENTORY
        row['multiplePlacements']=c['copies']>1
        if row['kind'] not in INVENTORY:continue
        op=operators[row['lod'],row['operator']]
        op.update(c)
        op['families']+=1
        for name in ('all','shared') if row['shared'] else ('all',):
            d=distribution[row['lod'],name]
            d['families']+=1
            d['operations']+=c['operations']
            d['survivingOperations']+=c['surviving']
            d['represented']+=int(bool(c['faces']))
            d['fullyRemoved']+=int(not c['faces'])
            d['multiplePlacements']+=int(row['multiplePlacements'])
            d['unknownJoint']+=int(row['joint']=='unspecified')
            d['partlyUnbound']+=int(bool(row['issues']['unbound']))
            for k in MEASURES[2:]:d[k]+=int(bool(c[k]))
    if query:
        if not matches:raise ValueError('No family with that ID prefix')
        return dict(receipt=stamp,families=ordered,variants=matches,notes=NOTES),ordered
    def rank(field):
        return [[f['id'],f['operator'],f['representative']['piece'],f['counts'][field]]
                for f in sorted(ordered,key=lambda f:-f['counts'][field])
                if f['kind'] in INVENTORY and f['counts'][field]][:15]
    if work['complete']+work['pending']+work['failed']!=stamp['jobs']:
        raise ValueError('Missing job rows')
    result=dict(receipt=stamp,work=work,errors=errors,
        placementTotals=[dict(lod=lod,zone=zone,**row) for (lod,zone),row in sorted(stats.items())],
        familyTotals=[dict(lod=lod,scope=name,**row) for (lod,name),row in sorted(distribution.items())],
        operatorTotals=[dict(lod=lod,operator=op,**row) for (lod,op),row in sorted(operators.items())],
        top={k:rank(k) for k in ('operations','faces','longEdges','flatDiscs','facetCandidates','degenerateFaces','nonManifoldEdges')},
        unassigned=diagnostics,unboundScaleCount=len(differences),notes=NOTES)
    return result,ordered


def report(args):
    result,families=build(args.db,args.family)
    if args.out:
        if args.out.resolve()==args.db.resolve():raise ValueError('Choose a separate report file')
        if args.out.suffix=='.gz' and not args.family:
            with gzip.open(args.out,'wt',compresslevel=5) as stream:
                stream.write(json.dumps(dict(receipt=result['receipt'],work=result['work'],notes=NOTES))+'\n')
                for r in families:
                    stream.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
        else:args.out.write_text(json.dumps(result,indent=2)+'\n')
    else:print(json.dumps(result,indent=2))
    return 0
