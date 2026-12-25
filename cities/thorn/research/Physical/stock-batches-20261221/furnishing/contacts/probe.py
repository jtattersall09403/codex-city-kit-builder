"""Independent wall-stock readback in metres. No reconstruction or generator imports."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import sys, hashlib, json
import numpy as np
from triangle_gap import closest, point_tri

EXPECTED={'DockCupRail':(1.18,2,'peg-tip',5),'CanalWrapRail':(.78,2,'peg-tip',2),
          'KeepBeltRail':(1.42,6,'belt-hook',4),'HideDryingBar':(1.7,4,'bar-centre',1),
          'UlvarysSkid':(1.82,9,None,0),'GrainRubBoard':(1.92,6,None,0)}
EPS=1e-7

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def xyz(t):return t.reshape(-1,3)
def bounds(t):
    v=xyz(t)
    return np.array([v.min(0),v.max(0)])
def short(t):return np.round(t,7).tolist()
def check(ok,msg):
    if not ok:raise ValueError(msg)

def stream(atlas,p,level):
    data=np.memmap(atlas/f'city{level}.bin',mode='r',dtype='<f4').reshape(-1,8)
    arrays=[]; tags=[]
    for mat,offset,n in p[str(level)]:
        check(offset%32==0 and n%3==0 and offset//32+n<=len(data),'bad byte range')
        arrays.append(data[offset//32:offset//32+n].reshape(-1,3,8))
        tags.extend([mat]*(n//3))
    v=np.concatenate(arrays).astype(float)
    check(np.isfinite(v).all(),'nonfinite vertex')
    return v,np.array(tags)

def shells(t):
    # Shared positions across UV seams. Use seven decimals to bridge float32 rounding.
    pts,ix=np.unique(np.round(xyz(t),7),axis=0,return_inverse=True)
    ix=ix.reshape(-1,3)
    parent=list(range(len(pts)))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in ix:
        for i in (b,c): parent[root(i)]=root(a)
    groups=defaultdict(list)
    for k,a in enumerate(ix[:,0]):groups[root(a)].append(k)
    return ix,[np.array(g) for g in groups.values()]

def properties(t,ix,tags):
    edges=Counter((a,b) for row in ix for a,b in zip(row,np.roll(row,-1)))
    undirected=Counter()
    for (a,b),n in edges.items():undirected[min(a,b),max(a,b)]+=n
    boundary=sum(n==1 for n in undirected.values())
    manifold=sum(n>2 for n in undirected.values())
    reversed_edges=sum(n==2 and edges[a,b]!=1 for (a,b),n in undirected.items())
    p,q,r=(t-t.mean((0,1))).transpose(1,0,2)
    volume=float(np.sum(p*np.cross(q,r))/6)
    closed=not(boundary or manifold or reversed_edges)
    b=bounds(t)
    return dict(materials=sorted(set(tags.tolist())),triangles=len(t),bounds=short(b),
                boundaryEdges=boundary,nonManifoldEdges=manifold,windingConflicts=reversed_edges,
                closed=closed,volumeCm3=round(volume*1e6,6) if closed else None,
                reversedClosed=closed and volume<0,wallCrossing=bool(b[0,1]<-EPS and b[1,1]>EPS))

def topology(v,tags):
    t=v[:,:,:3]
    ix,groups=shells(t)
    bodies=[properties(t[g],ix[g],tags[g]) for g in groups]
    d=v[:,1:,:]-v[:,:1,:]
    cross=np.cross(d[:,0,:3],d[:,1,:3])
    uv=d[:,0,6]*d[:,1,7]-d[:,0,7]*d[:,1,6]
    normal=(cross*v[:,:,3:6].mean(axis=1)).sum(1)
    return groups,bodies,dict(degenerate=int((np.linalg.norm(cross,axis=1)<1.e-11).sum()),
           duplicateFaces=len(ix)-len(np.unique(np.sort(ix,axis=1),axis=0)),
           uvZero=int((abs(uv)<1.e-14).sum()),opposedNormals=int((normal<-1.e-11).sum()),
           boundaryEdges=sum(b['boundaryEdges'] for b in bodies),
           nonManifoldEdges=sum(b['nonManifoldEdges'] for b in bodies),
           windingConflicts=sum(b['windingConflicts'] for b in bodies),
           reversedClosed=[i for i,b in enumerate(bodies) if b['reversedClosed']])


def intersects(a,b):
    """Triangle SAT. Include coplanar in-plane axes for a shared face."""
    low,high=b.min(1),b.max(1)
    for i in range(0,len(a),32):
        aa=a[i:i+32]
        j,k=np.where(((aa.max(1)[:,None]>=low-EPS)&(aa.min(1)[:,None]<=high+EPS)).all(2))
        if not len(j):continue
        x,y=aa[j],b[k]
        u=np.roll(x,-1,axis=1)-x
        v=np.roll(y,-1,axis=1)-y
        n=np.cross(u[:,0],u[:,1])[:,None]
        m=np.cross(v[:,0],v[:,1])[:,None]
        axes=np.concatenate((n,m,np.cross(u[:,:,None],v[:,None,:]).reshape(-1,9,3),
                             np.cross(u,n),np.cross(v,m)),axis=1)
        lengths=np.linalg.norm(axes,axis=2)
        ax=axes.transpose(0,2,1)
        p=x@ax;q=y@ax
        sep=np.maximum(p.min(1)-q.max(1),q.min(1)-p.max(1))
        if np.any(np.all((sep<=EPS*lengths)|(lengths<1e-15),axis=1)):return True
    return False

def enclosed(points,tri):
    """Absolute solid angle at query points. Exact for closed consistently wound meshes."""
    out=[]
    for i in range(0,len(points),64):
        a,b,c=(tri[None]-points[i:i+64,None,None,:]).transpose(2,0,1,3)
        r,s,t=[np.linalg.norm(v,axis=-1) for v in (a,b,c)]
        def dot(x,y):return (x*y).sum(2)
        num=dot(a,np.cross(b,c))
        den=r*s*t+dot(a,b)*t+dot(b,c)*r+dot(c,a)*s
        out.extend(abs(np.arctan2(num,den).sum(axis=1))>np.pi)
    return np.array(out)

def inspect_links(tri,ix,groups,bodies,roots):
    graph=defaultdict(set); links=[];cuts=[]
    parts=[tri[g] for g in groups]
    limits=[bounds(t) for t in parts]
    for i,j in combinations(range(len(groups)),2):
        a,b=parts[i],parts[j]
        A,B=limits[i],limits[j]
        if np.maximum(A[0]-B[1],B[0]-A[1]).max()>EPS:continue
        mode=None
        if intersects(a,b):mode='surface'
        elif bodies[i]['closed'] and enclosed(b[:1,0],a)[0]:mode='inside'
        elif bodies[j]['closed'] and enclosed(a[:1,0],b)[0]:mode='inside'
        if mode:
            links.append([i,j,mode]);graph[i].add(j);graph[j].add(i)
    # An intentional buried end cap may be absent in the packed profile.
    for i,g in enumerate(groups):
        if not bodies[i]['boundaryEdges']:continue
        edges=defaultdict(list)
        for face,v in zip(ix[g],parts[i]):
            for k in range(3):edges[tuple(sorted((face[k],face[k-1])))].append((v[k],v[k-1]))
        rows=np.array([vals[0] for vals in edges.values() if len(vals)==1])
        points=(rows[:,0,None,:]*(1-np.array([.05,.5,.95])[None,:,None])+rows[:,1,None,:]*np.array([.05,.5,.95])[None,:,None]).reshape(-1,3)
        inside=np.zeros(len(points),bool)
        for j,other in enumerate(parts):
            if i==j:continue
            lo,hi=limits[j]
            use=((points>=lo)&(points<=hi)).all(1)
            if use.any():inside[use]|=enclosed(points[use],other)
        cuts.append(dict(body=i,samples=len(points),uncovered=int((~inside).sum()),
                         examples=short(points[~inside][:2])))
    seen=roots.copy();q=list(roots)
    while q:
        i=q.pop()
        for j in graph[i]-seen:seen.add(j);q.append(j)
    loose=[]
    for i in set(range(len(parts)))-seen:
        data=closest(parts[i],np.concatenate([parts[j] for j in seen]),limit=.04) if seen else None
        loose.append(dict(body=i,nearestAnchored=data))
    return dict(links=links,roots=sorted(roots),loose=loose,cutEdges=cuts)


def axis_cuts(tri,q,axis):
    i,j=[k for k in range(3) if k!=axis]
    a=tri[:,0];u=tri[:,1]-a;v=tri[:,2]-a
    det=u[:,i]*v[:,j]-u[:,j]*v[:,i]
    with np.errstate(divide='ignore',invalid='ignore'):
        b=((q[i]-a[:,i])*v[:,j]-(q[j]-a[:,j])*v[:,i])/det
        c=((q[j]-a[:,j])*u[:,i]-(q[i]-a[:,i])*u[:,j])/det
        mask=(abs(det)>1e-14)&(b>=-EPS)&(c>=-EPS)&(b+c<=1+EPS)
    return np.sort(a[mask,axis]+b[mask]*u[mask,axis]+c[mask]*v[mask,axis])

def anchors(t,tags,sockets,groups,origin,wall,hull):
    result=[];roots=set()
    for name,x,y,z,_ in sockets:
        q=np.array([x,y,z])
        select=t[tags=='bronze'] if name=='wall-pin' else t
        dist=float(point_tri(np.repeat(q[None,:],len(select),axis=0),select).min())
        row=dict(kind=name,at=short(q),surfaceDistanceMm=round(dist*1000,5))
        if name=='wall-pin':
            at=q+origin
            w=axis_cuts(wall,at,1)
            check(len(w)>=2,'no wall')
            pinBodies=[]
            for k,g in enumerate(groups):
                if not np.all(tags[g]=='bronze'):continue
                depths=axis_cuts(t[g],q,1)
                if len(depths)>=2 and depths.min()<w.min()<depths.max()<w.max() and intersects(t[g]+origin,wall):
                    pinBodies.append(k)
                    roots.add(k)
            row['bronzeAtYmm']=short(axis_cuts(select,q,1)*1000)
            row['wallAtYmm']=short(w*1000)
            row['bodies']=pinBodies
            inHull=abs(at[1]-hull[0,1])<EPS and (hull[0]<=at+EPS).all() and (at<=hull[1]+EPS).all()
            row['pin']=bool(abs(y)<EPS and inHull and len(pinBodies)==1)
        else:
            row['inSolid']=any(enclosed(q[None],t[g])[0] for g in groups)
        result.append(row)
    return result,roots

def host(atlas,city):
    p=city['pieces']['Stand']
    check(any(r[0]=='Stand' and r[1:5]==[0,0,0,0] and r[6:]==[1,1,1] for r in city['layout']),'reference pose')
    hulls=[]
    for row in p['hulls']:
        check(np.allclose(row[6:],np.eye(3).flatten()),'rotated host')
        hulls.append(np.array(row[:3])+np.array([[-.5],[.5]])*row[3:6])
    wallHull,floorHull=hulls
    check(abs(wallHull[0,1])<EPS and abs(floorHull[1,2])<EPS,'nominal wall/floor')
    cuts=[]
    for l in (0,1):
        v,tags=stream(atlas,p,l)
        wall=v[tags=='dreslime',:,:3];floor=v[tags=='patina',:,:3]
        cuts.append((wall,floor))
    return wallHull,floorHull,cuts

def feet(tri,groups,bodies,origin,floor,hull):
    rows=[]
    for i,b in enumerate(bodies):
        if 'patina' not in b['materials']:continue
        foot=tri[groups[i]]+origin
        lo,hi=bounds(foot)
        check((lo[:2]>=hull[0,:2]).all() and (hi[:2]<=hull[1,:2]).all(),'outside floor')
        gaps=[]
        for x in np.linspace(lo[0]+.02,hi[0]-.02,5):
            for y in np.linspace(lo[1]+.02,hi[1]-.02,5):
                q=np.array([x,y,0])
                gaps.append(axis_cuts(foot,q,2).min()-axis_cuts(floor,q,2).max())
        rows.append(dict(body=i,intersection=intersects(foot,floor),hullGapMm=round(float(lo[2]-hull[1,2])*1000,5),
                         gapsMm=short(np.array(gaps)*1000)))
    return rows

def inspect(atlas):
    city=read(atlas/'city.json')
    report=dict(files={f:sha(atlas/f) for f in ('city.json','city0.bin','city1.bin')},
                probe=sha(Path(__file__)),scope='Packed meshes only. Local metres. Geometric intersections do not prove strength. Host wall supplies collision.',pieces={})
    wh,fh,cuts=host(atlas,city)
    report['hostHulls']=short(np.array([wh,fh]))
    report['hostBounds']=[[short(bounds(t)) for t in pair] for pair in cuts]
    report['failures']=[]
    for key,(width,pin,role,num) in EXPECTED.items():
        p=city['pieces'][key]
        place,=[r for r in city['layout'] if r[0]==key]
        check(place[2]==0 and place[4]==0 and place[6:]==[1,1,1],('unexpected pose',key))
        counts=Counter(a[0] for a in p['sockets'])
        expected=Counter({'wall-pin':pin})
        if role:expected[role]=num
        check(counts==expected,(key,counts,expected))
        data=dict(pose=place,hulls=p['hulls'],sockets=p['sockets'],levels={})
        report['pieces'][key]=data
        for level in (0,1):
            v,tags=stream(atlas,p,level)
            tri=v[:,:,:3]
            groups,bodies,info=topology(v,tags)
            ix,_=shells(tri)
            wall,floor=cuts[level]
            origin=np.array(place[1:4])
            sockets,roots=anchors(tri,tags,p['sockets'],groups,origin,wall,wh)
            graph=inspect_links(tri,ix,groups,bodies,roots)
            support=feet(tri,groups,bodies,origin,floor,fh)
            b=bounds(tri)
            bad=[s for s in sockets if s.get('pin') is False]
            rec=dict(triangles=len(tri),shapes=len(p[str(level)]),materials=dict(Counter(tags.tolist())),
                     bounds=short(b),widthDeltaMm=round(float(b[1,0]-b[0,0]-width)*1000,5),
                     floorClearanceMm=round(float(place[3]+b[0,2])*1000,5),
                     feet=support,topology=info,bodies=bodies,contact=graph,socketResults=sockets)
            issues=[k for k,value in info.items() if k!='boundaryEdges' and value]
            if p['hulls']:issues.append('unexpected fixture collision')
            if abs(rec['widthDeltaMm'])>10:issues.append('width drift over 10 mm')
            if any(r['kind'] in ['peg-tip','belt-hook'] and r['surfaceDistanceMm']>3 for r in sockets):issues.append('tip drift over 3 mm')
            if any(r['kind']=='bar-centre' and not r['inSolid'] for r in sockets):issues.append('bar centre outside')
            if bad or len(roots)!=pin:issues.append('bad pins')
            if graph['loose']:issues.append('unanchored')
            if any(c['uncovered'] for c in graph['cutEdges']):issues.append('open edge')
            if key=='GrainRubBoard' and (len(support)!=3 or any(not r['intersection'] or r['hullGapMm']>0 or max(r['gapsMm'])>0 for r in support)):issues.append('floor gap')
            if any('cord' in r['materials'] and r['wallCrossing'] for r in bodies):issues.append('cord in wall')
            if issues:report['failures'].append([key,level,issues])
            data['levels'][str(level)]=rec
            print(key,level,len(tri),'projection,bed mm',short(-b[:,1]*1000),'floor mm',rec['floorClearanceMm'],
                  'bad pins',len(bad),'loose',graph['loose'],'uncovered',sum(c['uncovered'] for c in graph['cutEdges']),
                  'reversed',info['reversedClosed'],flush=True)
    return report

if __name__=='__main__':
    out=inspect(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(out,indent=1)+'\n')
    print(out['failures'])
    if '--strict' in sys.argv and out['failures']:sys.exit(1)
