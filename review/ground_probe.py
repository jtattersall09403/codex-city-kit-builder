"""Inspect native settlement ground using first hits on final packed triangles.

python ground_probe.py atlas footprint.geojson --out check.json
python ground_probe.py atlas mask.json --terrain Earth --cover Pavement --pitch .05 --strict

The mask is a Polygon or MultiPolygon in world XY metres, or a list of local
XY stations with --origin X Y and --yaw degrees. Grid phase follows that local
mask. Holes are excluded. Only suspected gaps need the full placement pass.
"""
import argparse,hashlib,json,math,zlib
from collections import Counter
from pathlib import Path
from itertools import product
import numpy as np
import shapely as sh
from shapely.affinity import rotate,translate
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

def matrix(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def mask_shape(doc):
    if isinstance(doc,list):pg=sh.Polygon(doc)
    else:pg=sh.geometry.shape(doc['geometry'] if doc.get('type')=='Feature' else doc)
    if not isinstance(pg,(sh.Polygon,sh.MultiPolygon)) or pg.is_empty or not pg.is_valid:raise ValueError('Invalid footprint mask')
    return pg

class Terrain:
    def __init__(self,path):
        raw=(path/'city.json').read_bytes();doc=json.loads(raw)
        self.layout=doc['layout'];self.groups=doc['pieces']
        self.keys=np.array([p[0] for p in self.layout])
        file=path/'city0.bin'
        self.data=np.memmap(file,'<f4','r').reshape(-1,8)
        with file.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
        self.hashes=dict(layout=hashlib.sha256(raw).hexdigest(),near=digest)
        packed=path/'geometry/index.json'
        index=json.loads(packed.read_bytes()) if packed.exists() else {}
        bounds={}
        for k,group in self.groups.items():
            if not group['0']:continue
            if index.get('nearSHA256')==digest and index.get('cityCRC32')==zlib.crc32(raw):
                lo,hi=np.array(index['pieces'][k]['bounds']).reshape(2,3)
            else:
                data=self.vertices(k);lo,hi=data.min(0),data.max(0)
            bounds[k]=np.array(list(product(*zip(lo,hi))))
        self.box={}
        for i,(k,x,y,z,a,_,*scale) in enumerate(self.layout):
            if k in bounds:
                v=(bounds[k]*scale)@matrix(a)+[x,y,z]
                self.box[i]=v.min(0),v.max(0)
        self.sky=max(hi[2] for lo,hi in self.box.values())+1.
    def vertices(self,k):
        return np.concatenate([self.data[o//32:o//32+n,:3] for _,o,n in self.groups[k]['0']])
    def mesh(self,i):
        k,x,y,z,a,_,*scale=self.layout[i]
        p=(self.vertices(k)*scale)@matrix(a)+[x,y,z]
        return np.ascontiguousarray(p.reshape(-1,3,3),dtype='f')

class Rays:
    def __init__(self,scene,indices):
        self.rtc=EmbreeScene()
        self.tri=[TriangleMesh(self.rtc,scene.mesh(i)) for i in indices]
        self.ids=np.array([*indices,-1],int)
    def cast(self,points,direction):
        d=np.ascontiguousarray(np.broadcast_to(direction,points.shape),'f')
        o=np.ascontiguousarray(points,'f')
        hit=self.rtc.run(o,d,output=1)
        valid=hit['geomID']>=0
        front=valid&((hit['Ng']*d).sum(1)<0)
        return self.ids[hit['geomID']],hit['tfar'],front

def screen(scene,pg,origin,yaw,pitch,terrain,cover):
    low=Rays(scene,terrain);high=Rays(scene,cover)
    l,b,r,t=pg.bounds
    x=np.arange(l+pitch*.5,r,pitch);y=np.arange(b+pitch*.5,t,pitch)
    sh.prepare(pg);basis=matrix(math.radians(yaw))[:2,:2]
    count=holes=reverse=0;gap=[];minimum=np.inf;maximum=-np.inf
    for start in range(0,len(y),max(1,80000//max(len(x),1))):
        yy,xx=np.meshgrid(y[start:start+max(1,80000//max(len(x),1))],x,indexing='ij')
        valid=sh.contains_xy(pg,xx,yy)
        if not valid.any():continue
        xy=np.column_stack((xx[valid],yy[valid]))@basis+origin
        cast=np.column_stack((xy,np.full(len(xy),scene.sky)))
        i,d,f=low.cast(cast,[0,0,-1]);k,e,g=high.cast(cast,[0,0,-1])
        count+=len(xy);holes+=int((i<0).sum());reverse+=int(((i>=0)&~f).sum())
        both=(k>=0)&(i>=0)
        if both.any():
            delta=d[both]-e[both]
            minimum=min(minimum,float(delta.min()));maximum=max(maximum,float(delta.max()))
        suspect=(i>=0)&((k<0)|(d<=e)|~g)
        if suspect.any():
            diff=np.where(k<0,np.nan,d-e)
            gap.append(np.column_stack((xy,scene.sky-d,diff,~g))[suspect])
    if not count:raise ValueError('No grid samples in mask')
    return dict(samples=count,terrainMissing=holes,terrainReverse=reverse,
       supportAboveTerrainMM=None if not np.isfinite(minimum) else [round(minimum*1000,3),round(maximum*1000,3)]),np.concatenate(gap) if gap else np.empty((0,5))

def detect(scene,p,terrain):
    # Down from sky, down from actor height, then four oblique sightlines
    # from 0.85 m away. Keep exact first-hit owner and sidedness in every pass.
    eye=np.array([[0.,0.,0.],[0.,0.,1.8],[.85,0.,1.62],[-.85,0.,1.62],[0.,.85,1.62],[0.,-.85,1.62]])
    targets=p[:,None,:3]
    starts=targets+eye;starts[:,0,2]=scene.sky
    length=np.linalg.norm(targets-starts,axis=2)
    dirs=(targets-starts)/length[:,:,None]
    dist=np.full(length.shape,np.inf);owner=np.full(length.shape,-1,int);front=np.zeros_like(dist,bool)
    batch=[];size=0
    def render(batch):
        rays=Rays(scene,batch)
        for s in range(0,len(p),8192):
            cut=slice(s,s+8192)
            i,d,f=rays.cast(starts[cut].reshape(-1,3),dirs[cut].reshape(-1,3))
            i,d,f=[a.reshape(-1,len(eye)) for a in (i,d,f)]
            use=(i>=0)&(d<dist[cut])
            dist[cut][use]=d[use];owner[cut][use]=i[use];front[cut][use]=f[use]
    for i,(lo,hi) in scene.box.items():
        # Every probe segment lies inside the expanded target column up to sky.
        if not np.any(np.all((p[:,:2]>=lo[:2]-.851)&(p[:,:2]<=hi[:2]+.851),axis=1)):continue
        batch.append(i);size+=sum(n//3 for _,_,n in scene.groups[scene.keys[i]]['0'])
        if size>=950000:render(batch);batch=[];size=0
    if batch:render(batch)
    direct=np.isin(owner,terrain)&(np.abs(dist-length)<=.0002)
    return owner,front,direct

def probe(scene,pg,origin=(0.,0.),yaw=0.,pitch=.05,terrain='Land',cover='Yard',limit=120):
    if pitch<=0 or not np.isfinite(pitch):raise ValueError('Invalid pitch')
    ids=[i for i in scene.box if scene.keys[i]==terrain]
    cap=[i for i in scene.box if scene.keys[i].startswith(cover)]
    if not ids or not cap or set(ids)&set(cap):raise ValueError('Check distinct terrain name and cover prefix')
    s,bad=screen(scene,pg,origin,yaw,pitch,ids,cap)
    world=translate(rotate(pg,yaw,origin=(0,0)),*origin)
    rules=dict(local=sh.geometry.mapping(pg),world=sh.geometry.mapping(world),area=pg.area,
        origin=origin,yawDegrees=yaw,pitch=pitch,grid='local bbox min + (index + 0.5)*pitch, strict interior, no boundary or holes')
    s.update(suspects=len(bad),missingCover=int(np.isnan(bad[:,3]).sum()),
             belowOrLevel=int((bad[:,3]<=0).sum()),reversedCover=int(((bad[:,4]>0)&np.isfinite(bad[:,3])).sum()))
    masks={};rows=[];blockers=Counter()
    if len(bad):
        owner,front,target=detect(scene,bad,ids)
        masks={'down':target[:,0],'actorDown':target[:,1],'frontDown':(target&front)[:,0],
               'frontActorDown':(target&front)[:,1],'frontOblique':(target&front)[:,2:].any(1)}
        for j,q in enumerate(bad):
            if not masks['actorDown'][j] and owner[j,1]>=0:blockers[scene.keys[owner[j,1]]]+=1
            if len(rows)<limit:
                rows.append(dict(at=np.round(q[:3],6).tolist(),coverMM=None if np.isnan(q[3]) else round(1000*q[3],3),
                   first=owner[j].tolist(),terrain=target[j].tolist(),front=front[j].tolist()))
    for k in ('down','actorDown','frontDown','frontActorDown','frontOblique'):s[k]=int(masks[k].sum()) if k in masks else 0
    return dict(source=scene.hashes,mask=rules,terrain=terrain,coverPrefix=cover,summary=s,
        rays='Sky down, terrain +1.8 m down, oblique +X/-X/+Y/-Y 0.85 m away and 1.62 m high. Front if normal opposes ray. Target tolerance 0.2 mm.',
        limits='Suspects only. Geometric visibility, no collision or path inference. First IDs are zero-based placements. -1 means a miss.',
        blockers=dict(blockers),sample=rows,truncated=len(bad)>len(rows))

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('atlas',type=Path);cli.add_argument('mask',type=Path)
    cli.add_argument('--out',type=Path,required=True);cli.add_argument('--pitch',type=float,default=.05)
    cli.add_argument('--origin',nargs=2,type=float,default=[0.,0.]);cli.add_argument('--yaw',type=float,default=0.)
    cli.add_argument('--terrain',default='Land');cli.add_argument('--cover',default='Yard')
    cli.add_argument('--limit',type=int,default=120);cli.add_argument('--strict',action='store_true')
    a=cli.parse_args()
    doc=probe(Terrain(a.atlas),mask_shape(json.loads(a.mask.read_text())),a.origin,a.yaw,a.pitch,a.terrain,a.cover,a.limit)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(doc,allow_nan=False,indent=1)+'\n')
    s=doc['summary'];print(a.out,s)
    if a.strict and (s['suspects'] or s['terrainMissing'] or s['terrainReverse']):raise SystemExit(1)
if __name__=='__main__':main()
