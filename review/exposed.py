"""Camera-limited first-hit evidence for grain candidates, in packed scene metres.

    python exposed.py atlas Footway StreetEdge --views survey/views.json --out review
    python exposed.py atlas/rooms/Shopfloor/atlas Sales --room --out review

Use the sibling grain.cpp with --witness support. Measurements are deliberately
per-camera and per-material maxima. A clear witness invites inspection. It does
not judge intent, lighting or whether a player will notice the feature.
"""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import product
import argparse,csv,gzip,hashlib,json,math,struct,subprocess,tempfile,zlib
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_cdt,label
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def yaw(a):
    c,s=math.cos(a),math.sin(a)
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def unit(p):return p/np.maximum(1e-20,np.linalg.norm(p,axis=-1,keepdims=True))

class Camera:
    def __init__(self,pose,size,near=.035,far=20.):
        eye,aim,lens=pose
        self.w,self.h=size
        self.eye=np.array(eye,float)
        self.pose=pose
        if lens==0 or self.w<=0 or self.h<=0 or far<=near or near<=0 or np.allclose(eye,aim):raise ValueError('Invalid camera')
        f=unit(np.subtract(aim,eye))
        r=unit(np.cross(f,[0,0,1.])) if np.linalg.norm(f[:2])>1e-9 else np.array([1.,0,0])
        self.axes=np.stack((r,np.cross(f,r),f))
        self.scale=self.w*lens/36 if lens>0 else self.w/(-lens)
        self.near,self.far=near,far
        self.ortho=lens<0
    def local(self,points):return (points-self.eye)@self.axes.T
    def xy(self,p):
        return p[...,:2]*self.scale/(1. if self.ortho else p[...,2,None])+[self.w/2,self.h/2]
    def planes(self,p):
        a,b,z=p.T
        d=(np.ones_like(z) if self.ortho else z)/self.scale
        return np.array([z-self.near,self.far-z,self.w*.5*d-a,self.w*.5*d+a,self.h*.5*d-b,self.h*.5*d+b])
    def inside(self,points):
        return (self.planes(self.local(points)).max(1)>=-1e-5).all()
    def clip(self,p):
        # Homogeneous line clipping prevents falsely reversing behind-eye endpoints.
        v=self.planes(p)
        if (v.max(1)<0).any():return None
        lo,hi=0.,1.
        for a,b in v:
            if a<0:lo=max(lo,a/(a-b))
            if b<0:hi=min(hi,a/(a-b))
        if hi<=lo:return None
        return p[0]+np.array([[lo],[hi]])*(p[1]-p[0])
    def rays(self,pixel):
        delta=(pixel-[self.w/2,self.h/2])@self.axes[:2]/self.scale
        direction=self.axes[2]+(0. if self.ortho else delta)
        origin=self.eye+(delta if self.ortho else 0.)
        d=np.broadcast_to(direction,delta.shape)
        # Unnormalised rays parameterised by forward depth in metres.
        return np.ascontiguousarray(origin+d*self.near,'f'),np.ascontiguousarray(d,'f')

def decode(raw,count,n):
    data=np.frombuffer(gzip.decompress(raw),np.uint8)
    vertex=data[:count*32].reshape(32,count).T.copy().view('<f4')
    index=data[count*32:].reshape(4,n).T.copy().view('<u4').ravel()
    return vertex[index]

class Source:
    def __init__(self,path):
        self.path=path
        raw=(path/'city.json').read_bytes()
        self.layout=sha(raw)
        doc=json.loads(raw)
        self.groups={k:v['0'] for k,v in doc['pieces'].items()}
        self.placements=doc['layout']
        self.packed=not (path/'city0.bin').exists()
        self.used={}
        if self.packed:
            index=load(path/'geometry/index.json')
            if index['format']!='indexed-f32-gzip-1' or index['cityCRC32']!=zlib.crc32(raw):raise ValueError('Stale geometry package')
            self.index=index['pieces']
        else:
            self.stream=np.memmap(path/'city0.bin','<f4','r').reshape(-1,8)
            if len(self.stream)!=sum(n for groups in self.groups.values() for _,_,n in groups):raise ValueError('Bad geometry length')
        self.boxes={}
    def raw(self,key):
        row=self.groups[key]
        n=sum(g[2] for g in row)
        if self.packed:
            m=self.index[key];digest=m['id']
            if len(digest)!=64 or not all(c in '0123456789abcdef' for c in digest):raise ValueError(key)
            b=(self.path/'geometry'/(digest+'.bin')).read_bytes()
            if sha(b)!=digest:raise ValueError('Invalid mesh '+key)
            data=decode(b,m['vertices'],n)
        else:
            data=np.concatenate([self.stream[j//32:j//32+cnt] for _,j,cnt in row])
        self.used[key]=sha(data)
        return data
    def placements_in(self,c):
        for i,(key,x,y,z,a,label,*scale) in enumerate(self.placements):
            if not self.groups[key]:continue
            if key not in self.boxes:
                if self.packed:lo,hi=np.array(self.index[key]['bounds']).reshape(2,3)
                else:
                    p=self.raw(key)[:,:3]
                    lo,hi=p.min(0),p.max(0)
                self.boxes[key]=np.array(list(product(*zip(lo,hi))))
            box=(self.boxes[key]*scale)@yaw(a)+[x,y,z]
            if c.inside(box):yield i,key,tuple(scale)
    def scaled(self,key,scale):
        v=self.raw(key)
        if min(scale)<=0 or not np.isfinite(scale).all():raise ValueError('Invalid scale')
        if tuple(scale)!=(1.,1.,1.):
            v=v.copy();v[:,:3]*=scale;v[:,3:6]/=scale
            v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
        return v

def variant_digest(groups,vertices,scale):
    # Same hash and ordering as grain.measure's grain.csv geometrySHA256.
    h=hashlib.sha256(struct.pack('<3d',*scale));start=0
    for mat,_,n in groups:
        h.update(mat.encode()+b'\0'+struct.pack('<Q',n))
        h.update(vertices[start:start+n])
        start+=n
    return h.hexdigest()

def stock(exe,groups,vertices):
    # Triangle indices are local to the concatenated packed piece.
    buf=[struct.pack('i',len(groups))];first=0
    for _,_,n in groups:
        buf.extend([struct.pack('i',n//3),memoryview(vertices[first:first+n]).cast('B')])
        first+=n
    raw=subprocess.check_output([exe,'--witness'],input=b''.join(buf))
    for line in raw.splitlines():
        m,kind,amount,coords=line.split(None,3)
        if kind not in (b'run',b'edge',b'face',b'joined'):raise ValueError('Recompile grain.cpp with --witness support')
        values=np.fromstring(coords,sep=' ')
        yield groups[int(m)][0],kind.decode(),float(amount),values[:6].reshape(2,3),np.unique(values[6:].astype('i'))

class Frame:
    def __init__(self,camera):
        self.camera=camera
        self.scene=EmbreeScene()
        self.meshes=[];self.ids=[];self.count=0
    def add(self,placement,p):
        tri=np.ascontiguousarray(p.reshape(-1,3,3),dtype='f')
        self.count+=len(tri)
        self.meshes.append(TriangleMesh(self.scene,tri))
        self.ids.append(placement)
    def trace(self):
        c=self.camera
        n=c.w*c.h
        self.pid=np.full(n,-1,'i');self.tri=np.full(n,-1,'i')
        self.z=np.full(n,np.inf,'f');self.rgb=np.full((n,3),22,np.uint8)
        ids=np.array(self.ids+[-1],'i')
        for a in range(0,n,65536):
            ii=np.arange(a,min(a+65536,n))
            xy=np.array([ii%c.w,ii//c.w]).T+.5
            o,d=c.rays(xy);hits=self.scene.run(o,d,output=1)
            depth=hits['tfar']+c.near
            keep=(hits['geomID']>=0)&(depth<=c.far)
            j=ii[keep]
            self.pid[j]=ids[hits['geomID'][keep]]
            self.tri[j]=hits['primID'][keep]
            self.z[j]=depth[keep]
            normal=unit(hits['Ng'][keep])
            value=(48+84*np.abs(normal@unit(np.array([.32,-.46,.83]))))*(.62+.38*np.exp(-depth[keep]/10))
            self.rgb[j]=value[:,None]
        # Inverted index by placement and local packed triangle.
        self.order=np.lexsort((self.tri,self.pid))
        self.owner=self.pid[self.order];self.primitive=self.tri[self.order]
    def pixels(self,i,ids):
        lo=self.owner.searchsorted(i);hi=self.owner.searchsorted(i+1)
        subset=self.primitive[lo:hi]
        l=subset.searchsorted(ids);r=subset.searchsorted(ids+1)
        return self.order[lo+np.concatenate([np.arange(a,b) for a,b in zip(l,r) if b>a])] if np.any(r>l) else np.empty(0,'i')

def coverage(c,triangles):
    # Preserve disconnected exposures and holes in a region. The straight
    # extremal chord has no role in its pixel visibility or projected area.
    local=c.local(triangles)
    sides=c.planes(local.reshape(-1,3)).reshape(6,-1,3)
    use=(sides.max(2)>=0).all(0)
    whole=(sides.min(2)>=0).all(0)
    polygons=[]
    for poly in local[use&~whole]:
        for side in range(6):
            if len(poly)<3:break
            coords=c.planes(poly)[side]
            if coords.min()>=0:continue
            points=[]
            for j,d in enumerate(coords):
                last=coords[j-1]
                if (last<0)!=(d<0):points.append(poly[j-1]+(poly[j]-poly[j-1])*last/(last-d))
                if d>=0:points.append(poly[j])
            poly=np.array(points)
        if len(poly)>=3:polygons.extend([[poly[0],poly[j-1],poly[j]] for j in range(2,len(poly))])
    valid=local[whole]
    if polygons:valid=np.vstack((valid,polygons))
    if not len(valid):return None
    uv=c.xy(valid)
    e,f=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    area=.5*np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])
    # Oversized regions use the 64 largest projected triangle interiors.
    probes=valid[np.argsort(-area,kind='stable')[:64]].mean(1)
    return probes,float(area.sum())

def why_hidden(frame,local):
    # Support the no-pixel result with actual depth probes. A narrow
    # unsampled face is never labelled as obstructed merely from its size.
    c=frame.camera
    o,d=c.rays(c.xy(local))
    hits=frame.scene.run(o,d,output=1)
    shadow=(hits['tfar']+c.near < local[:,2]-.0005)&(hits['geomID']>=0)
    n=int(shadow.sum())
    item=dict(status='blocked probes' if n==len(local) else 'unresolved',blocked=n,probes=len(local))
    if n:
        counts=Counter(frame.ids[i] for i in hits['geomID'][shadow])
        item['blocker']=counts.most_common(1)[0][0]
    return item

def line_mask(frame,i,ids,ends):
    c=frame.camera;clip=c.clip(ends)
    if clip is None:return None
    a,b=c.xy(clip);length=np.linalg.norm(b-a)
    n=max(1,math.ceil(length*2))
    t=(np.arange(n)+.5)/n
    samples=a+t[:,None]*(b-a)
    # Four closest pixel centres. Only an actual first hit on an incident
    # triangle in the correct placement counts. Never follow a hidden chord
    # across another part of the same mesh.
    xy=samples-.5
    pix=np.floor(xy[:,None,:]).astype(int)+np.array([[0,0],[0,1],[1,0],[1,1]])
    ok=np.all((pix>=0)&(pix<[c.w,c.h]),axis=2)
    index=np.where(ok,pix[:,:,0]+pix[:,:,1]*c.w,0)
    close=np.linalg.norm(pix-xy[:,None,:],axis=2)<=1.
    visible=ok&close&(frame.pid[index]==i)&np.isin(frame.tri[index],ids)
    mask=visible.any(1)
    start,end=np.where(np.diff(np.r_[0,mask.astype(int),0]))[0].reshape(-1,2).T
    longest=max(end-start,default=0)*length/n
    px=np.unique(index[visible])
    info=dict(clippedPx=round(float(length),2),exposedPx=round(float(mask.mean()*length),2),
              longestPx=round(float(longest),2),screen=np.round([a,b],2).tolist())
    if len(start):
        j=np.argmax(end-start)
        section=(np.array([[start[j]],[end[j]]])/n)*(b-a)+a
        info['streak']=np.round(section,2).tolist()
    else:
        u=t[np.linspace(0,n-1,min(n,64),dtype=int)]
        if not c.ortho:u=u*clip[0,2]/((1-u)*clip[1,2]+u*clip[0,2])
        probes=clip[0]+u[:,None]*(clip[1]-clip[0])
        info.update(why_hidden(frame,probes))
    return info,px

def footprint(px,w):
    # Largest odd square fully contained in the first-hit mask. A broad
    # mortar bed exposed through 1 px joints can cover thousands of pixels
    # while having no visible 3x3 interior.
    y,x=np.divmod(px,w)
    left,top=int(x.min()),int(y.min())
    mask=np.zeros((int(np.ptp(y))+3,int(np.ptp(x))+3),bool)
    mask[y-top+1,x-left+1]=True
    depth=distance_transform_cdt(mask,metric='chessboard')
    y0,x0=np.unravel_index(depth.argmax(),mask.shape)
    groups,n=label(mask)
    return dict(corePx=int(2*depth.max()-1),componentPx=int(np.bincount(groups.ravel())[1:].max()),
                islands=int(n),pixel=[int(x0+left-1),int(y0+top-1)])

def measure(frame,i,ids,kind,xyz,triangles):
    c=frame.camera;line=kind in ('run','edge')
    outside=(dict(status='outside'),np.empty(0,'i'))
    if line:
        result=line_mask(frame,i,ids,c.local(xyz))
        if result is None:return outside
        info,px=result
    else:
        px=frame.pixels(i,ids)
        result=coverage(c,triangles)
        if result is None and not len(px):return outside
        info={'areaPx':int(len(px)),'projectedPx':round(result[1],2) if result else 0.}
        if len(px):info.update(footprint(px,c.w))
        else:info.update(why_hidden(frame,result[0]))
    if len(px):
        yy,xx=np.divmod(px,c.w)
        if line:
            point=np.mean(info['streak'],axis=0)
            target=np.argmin((xx+.5-point[0])**2+(yy+.5-point[1])**2)
            info['pixel']=[int(xx[target]),int(yy[target])]
        info.update(status='exposed',box=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)],
                    depth=round(float(frame.z[px].min()),4))
    return info,px

def inspect(source,exe,pose,room,width,far,output):
    c=Camera(pose,(width,width*3//4),.025 if room else .035,far)
    frame=Frame(c);variants=defaultdict(list)
    for i,k,scale in source.placements_in(c):variants[k,scale].append(i)
    labels=[];stock_count=0;hashes={}
    for (key,scale),placements in variants.items():
        v=source.scaled(key,scale)
        marks=[] if key in ('Water','Land','Datum','StoneSeat','Strongbox') else list(stock(exe,source.groups[key],v))
        stock_count+=len(marks)
        digest=variant_digest(source.groups[key],v,scale)
        for i in placements:
            hashes[i]=digest
            _,x,y,z,a,section,*_=source.placements[i]
            rot=yaw(a);off=[x,y,z]
            triangles=(v[:,:3]@rot+off).reshape(-1,3,3)
            frame.add(i,triangles)
            for mat,kind,amount,ends,ids in marks:
                labels.append((i,key,section,mat,kind,amount,ends@rot+off,ids,triangles[ids]))
    print(output.name,'placements',len(frame.ids),'triangles',frame.count,'candidates',len(labels),flush=True)
    frame.trace()
    rows=[];colors={'joined':[130,92,205],'face':[99,129,151],'run':[255,189,28],'edge':[2,230,235]}
    for i,key,section,mat,kind,amount,xyz,ids,faces in sorted(labels,key=lambda a:a[4] in ('run','edge')):
        r,px=measure(frame,i,ids,kind,xyz,faces)
        row=dict(placement=i,piece=key,section=section,material=mat,kind=kind,
                 quantity=amount,extentM=round(float(np.linalg.norm(xyz[1]-xyz[0])),6),
                 endpoints=np.round(xyz,6).tolist(),members=len(ids),**r)
        if "blocker" in row:
            blocker=row["blocker"]
            row.update(blockingPiece=source.placements[blocker][0],samePlacement=i==blocker)
        row["geometrySHA256"]=hashes[i]
        frame.rgb[px]=colors[kind]
        rows.append(row)
    summary={}
    for kind in colors:
        q=[r for r in rows if r['kind']==kind]
        summary[kind]=dict(count=len(q),exposed=sum(r['status']=='exposed' for r in q),
            outside=sum(r['status']=='outside' for r in q),
            blocked=sum(r['status']=='blocked probes' for r in q),
            unresolved=sum(r['status']=='unresolved' for r in q),
            review=sum(r.get('longestPx',0)>=8 or (r.get('areaPx',0)>=64 and r.get('corePx',0)>=5) for r in q))
    output.parent.mkdir(exist_ok=True,parents=True)
    Image.fromarray(frame.rgb.reshape(c.h,c.w,3)).save(output.with_suffix('.png'))
    with output.with_suffix('.csv').open('w') as f:
        log=csv.DictWriter(f,fieldnames='placement piece section material kind quantity extentM endpoints members status pixel box depth clippedPx exposedPx longestPx areaPx projectedPx corePx componentPx islands screen streak blocked probes blocker blockingPiece samePlacement geometrySHA256'.split())
        log.writeheader();log.writerows(rows)
    manifest=dict(camera=pose,size=[c.w,c.h],near=c.near,far=far,scope=str(source.path),layout=source.layout,
                  inspectedMeshes={k:source.used[k] for k,_ in variants},placements=frame.ids,
                  triangles=frame.count,variants=len(variants),stock=stock_count,summary=summary,
                  witness=sha(Path(exe).read_bytes()),tool=sha(Path(__file__).read_bytes()),legend=colors,
                  mapping='pixel origins upper left, placement indices zero based, +Z up',
                  scopeNote='AABB frustum candidates. Environment and proxies occlude but have no witnesses.',
                  reviewRule='Prioritise a streak of 8 px or a patch of 64 px with a 5 px interior. No visual pass is implied.')
    output.with_suffix('.json').write_text(json.dumps(manifest,indent=1))
    print(summary,flush=True)
    return rows

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('atlas',type=Path);p.add_argument('names',nargs='+')
    p.add_argument('--out',type=Path,required=True);p.add_argument('--views',type=Path)
    p.add_argument('--width',type=int,default=960);p.add_argument('--far',type=float,default=20)
    p.add_argument('--room',action='store_true');p.add_argument('--exe',type=Path)
    args=p.parse_args()
    views=load(args.views or args.atlas/'views.json');source=Source(args.atlas)
    with tempfile.TemporaryDirectory() as tmp:
        exe=args.exe
        if exe is None:
            exe=Path(tmp)/'grain'
            subprocess.run(['g++','-std=c++17','-O3',Path(__file__).with_name('grain.cpp'),'-o',exe],check=True)
        for name in args.names:
            if Path(name).name!=name or name in ('.','..'):raise ValueError(name)
            inspect(source,exe.resolve(),views[name],args.room,args.width,args.far,args.out/name)
if __name__=='__main__':main()
