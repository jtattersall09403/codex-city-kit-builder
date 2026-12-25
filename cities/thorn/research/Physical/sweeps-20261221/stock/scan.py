"""Read one prepared Thorn atlas, never run a generator. Python 3.11+, NumPy.
python -B scan.py work/Thorn OUT
OUT must be new. Both geometry levels are in local metres. Unit placements only.
"""
from collections import Counter, defaultdict
import csv, json, math, hashlib, io, sys
from pathlib import Path
import numpy as np

root, out = [Path(p).resolve() for p in sys.argv[1:]]
if root in out.parents or root==out:
    raise ValueError('Select a report directory outside the site')
sys.path.insert(0,str(root/'src'))
import stock_count, budget, consolidate, uvpack, finish, reservations
out.mkdir(parents=True,exist_ok=False)
hashes={}

def read(path):
    data=path.read_bytes()
    hashes[str(path.relative_to(root))]=hashlib.sha256(data).hexdigest()
    return data

def doc(path):
    return json.loads(read(root/path))

def require(ok,*why):
    if not ok:raise ValueError(why)

def table(name, rows):
    with (out/(name+'.tsv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def geometry(key,m,v,period):
    # The two invariants of the UV Jacobian are sufficient for an
    # area-equivalent scale and the ratio of singular values.
    t=v.reshape(-1,3,8)
    require(np.isfinite(t).all(),key,m,'nonfinite')
    p=t[:,:,:3].astype(float)
    x,y=p[:,1]-p[:,0],p[:,2]-p[:,0]
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    area=np.linalg.norm(np.cross(x,y),axis=1)
    uv=t[:,:,6:].copy()
    u=uv.astype(float)
    a,b=u[:,1]-u[:,0],u[:,2]-u[:,0]
    det=np.abs(uvpack.area2(u))
    anis=(dot(x,x)*dot(b,b)+dot(y,y)*dot(a,a)-2*dot(x,y)*dot(a,b)) > 2.5*det*area
    # Absolute tolerance applies to double-area in metres squared.
    ok=(area>1e-12)&(det>0)
    low=(det*period**2 < .75**2*area)
    high=(det*period**2 > 1.25**2*area)
    uv[:,:,1]=1-uv[:,:,1]
    source=uvpack.area2(uv)
    try:
        uvpack.pack_uv(uv,key,atlas=m in finish.CUTOUTS)
        failed=int(np.sum(source*uvpack.area2(uv.astype('f2'))<=0))
    except ValueError as exc:
        # Keep the rest of the sweep. Never credit a failed batch.
        failures.append([key,m,str(exc)])
        failed=len(uv)
    return Counter(area=area.sum()/2, tiles=det[ok].sum()/2, zeroXYZ=int((area<=1e-12).sum()),
                   zeroUV=int((det==0).sum()), halfRisk=failed,
                   anisArea=area[ok&anis].sum()/2, lowArea=area[ok&low].sum()/2,
                   highArea=area[ok&high].sum()/2, triangles=len(t))

def quantified(c):
    area=c['area']
    return dict(tri=int(c['triangles']),shapes=int(c['shapes']),m2=round(area,4),
                triPerM2=round(c['triangles']/area,2) if area else None,
                eq2kPxM=round(2048*math.sqrt(c['tiles']/area),2) if area else None,
                lowM2=round(c['lowArea'],4),highM2=round(c['highArea'],4),anisM2=round(c['anisArea'],4),
                zeroXYZ=int(c['zeroXYZ']),zeroUV=int(c['zeroUV']),halfRisk=int(c['halfRisk']))

def group(key,cell):
    if key in reservations.DOORS:return 'door'
    if cell!='outside':return 'room'
    if key.startswith(('ThornSaltrice','ThornDitch','ThornBund','ThornCrossBank','ThornSluice',
                       'ThornStook','ThornHurdle','ThornRick','ThornLift','ThornHist')):return 'field and Hist'
    if key in ('ThornQuay','ThornCapstan','Rig','HeadSpar','Cabin','Coaster','ThornGangway',
               'Lighter','ThornRig','ThornBoardStrip','WatchWherry','LowStage','BoatShoe'):return 'boats and quay'
    if key in ('Throat','Curtain','HighThroat','Belvedere','Bastion','Causeway','GrainBent',
               'ThreshWall','KeepWall','GrainPaving'):return 'wall and crossing'
    return stock_count.category(key)

def add(counter,values,copies):
    for k,v in values.items():counter[k]+=v*copies

def merge(a,b):
    return {**{'near_'+k:v for k,v in quantified(a).items()},**{'mid_'+k:v for k,v in quantified(b).items()}}

reg=doc('Review/registration.json')
require(reg==doc('atlas/rooms/survey.json'),'room/exterior registration mismatch')
inventory=doc('Review/inventory.json')
reference=doc('Review/stock-count.json')
rooms=doc('atlas/rooms/index.json')
scopes={'outside':root/'atlas'}
for r in rooms.values():
    shell=r['shell']
    require(shell not in scopes,'duplicate shell',shell)
    scopes[shell]=root/'atlas/rooms'/shell/'atlas'
for name in ('stock_count','budget','consolidate','uvpack','finish','reservations','export','thorn_site'):
    read(root/'src'/(name+'.py'))
materials=defaultdict(lambda:[Counter(),Counter()])
groups=defaultdict(lambda:[Counter(),Counter()])
totals=defaultdict(lambda:[Counter(),Counter()])
scales={}
classes={}
proof=defaultdict(list)
failures=[]
rows=[]
views=[]
candidates=[]
sockets=Counter()
pairs=Counter()
for cell,folder in scopes.items():
    model=json.loads(read(folder/'city.json'))
    blobs=[read(folder/f'city{i}.bin') for i in (0,1)]
    streams=[io.BytesIO(b) for b in blobs]
    geo=[np.frombuffer(b,dtype='<f4').reshape(-1,8) for b in blobs]
    pieces=model['pieces']
    count=Counter(r[0] for r in model['layout'])
    require(set(count)==set(pieces),cell,'unknown or unused pieces')
    boxes,cost=budget.stock(model,geo)
    indices=[[],[]]
    for key,part in pieces.items():
        fp=stock_count.fingerprint(part,streams)
        proof[fp].append([cell,key,count[key]])
        family=group(key,cell)
        active=key not in reservations.NO_MESH
        for i in (0,1):
            for m,start,n in part[str(i)]:
                if n:indices[i].append((start,start+n*32))
                period=model['surfaces'][m][0]
                require(period>0 and scales.setdefault(m,period)==period,cell,key,m,'scale drift')
        if fp not in classes:
            metrics=[Counter(),Counter()]
            by_material=[defaultdict(Counter),defaultdict(Counter)]
            for i in (0,1):
                for m,start,n in part[str(i)]:
                    if not n:continue
                    slab=geo[i][start//32:start//32+n]
                    c=geometry(key,m,slab,scales[m])
                    seams=part.get('seams',{}).get(str(i),{}).get(m)
                    c['shapes']=len(consolidate.chunks(n,seams,part.get('cut',False)))
                    by_material[i][m].update(c)
                    metrics[i].update(c)
                if active:add(totals['uniqueActive'][i],metrics[i],1)
            classes[fp]=metrics,by_material
        metrics,by_material=classes[fp]
        if active:
            require(cost[key]==[int(c[k]) for c in metrics for k in ('triangles','shapes')],cell,key,'cost')
        if cell=='outside':
            row=inventory['pieces'][key]
            require((row['occurrences'],row['hulls'],row['triangles'])==
                    (count[key],len(part['hulls']),[c['triangles'] for c in metrics]),key,'inventory')
        for i,c in enumerate(metrics):
            vals=dict(c,placements=1,hulls=len(part['hulls']),sockets=len(part['sockets']))
            add(groups[family][i],vals,count[key])
            which='survey' if not active else 'exterior' if cell=='outside' else 'rooms'
            add(totals[which][i],vals,count[key])
            if active:
                for m,mc in by_material[i].items():
                    add(materials[m][i],mc,count[key])
                    pairs[m]+=count[key] if i==0 else 0
        if active:
            for socket in part['sockets']:sockets[socket[0]]+=count[key]
        rows.append(dict(scope=cell,key=key,group=family,stockSHA256=fp,count=count[key],
                         hulls=len(part['hulls']),sockets=len(part['sockets']),
                         nearMaterials=','.join(sorted(by_material[0])),midMaterials=','.join(sorted(by_material[1])),
                         **merge(*metrics)))
    for i,segments in enumerate(indices):
        pos=0
        for a,b in sorted(segments):
            require(a==pos,cell,i,a,pos,'gap or overlap')
            pos=b
        require(pos==len(blobs[i]),cell,i,'unclaimed bytes')
    for key,x,y,z,yaw,section,*scale in model['layout']:
        require(scale==[1,1,1] and np.isfinite([x,y,z,yaw]).all(),cell,key,'requires finite unit placement')
        if cell!='outside' or key in reservations.NO_MESH:continue
        center,half=boxes[key]
        R=consolidate.rotation(yaw)
        candidates.append([*(R@center+[x,y,z]),*(np.abs(R)@half),*cost[key]])
require(set(proof)==set(reference['witnesses']),'stock class mismatch')
for fp,v in proof.items():
    ref=reference['witnesses'][fp]
    require(sorted(v)==sorted(ref['members']) and sum(p[2] for p in v)==ref['placementsLostIfRemoved'],fp)
for name,d in hashes.items():
    if name in reg:require(reg[name]==d,'registration',name)
require([int(totals['exterior'][i]['triangles']+totals['survey'][i]['triangles']) for i in (0,1)]
        ==inventory['triangles'],'inventory sum')
a=np.asarray(candidates)
for label,(eye,aim,lens) in doc('atlas/views.json').items():
    mask=budget.frustum(eye,aim,lens,a[:,:3],a[:,3:6])
    vals=a[mask,6:].sum(0).astype(int).tolist()
    views.append(dict(view=label,placed=int(mask.sum()),**dict(zip(('nearTri','nearShapes','midTri','midShapes'),vals))))
table('stock',rows)
table('materials',[dict(material=m,substrate=finish.substrate(m),period=scales[m],nearUses=pairs[m],**merge(*v))
                   for m,v in sorted(materials.items())])
table('groups',[dict(group=g,count=int(v[0]['placements']),hulls=int(v[0]['hulls']),
                     sockets=int(v[0]['sockets']),**merge(*v)) for g,v in sorted(groups.items())])
table('cameras',views)
report=dict(note='Legacy atlas. Unmerged source shape forecast. No NIF, DDS, occlusion, SSE or world LOD test.',
            definitions=len(rows),fingerprints=len(classes),roomScopes=len(rooms),materialKeys=len(materials),
            substrates=len({finish.substrate(m) for m in materials}),sockets=sockets,uvFailures=failures,
            totals={g:dict(**merge(*v),**({} if g=='uniqueActive' else
                    dict(placed=int(v[0]['placements']),hulls=int(v[0]['hulls']),sockets=int(v[0]['sockets']))))
                    for g,v in totals.items()})
for file,value in [('summary',report),('inputs',hashes)]:
    (out/(file+'.json')).write_text(json.dumps(value,indent=1,allow_nan=False,sort_keys=True)+'\n')
print(json.dumps(report,allow_nan=False))
