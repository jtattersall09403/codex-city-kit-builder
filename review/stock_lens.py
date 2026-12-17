"""Reproject packed stock and identify the actual visible construction families.

Run from a prepared site. Each camera is in scaled local metres. Examples

    python src/stock_lens.py OldArc4 ../Arc --eye -1.09 -.655 1.096 --aim .423 .057 .076 --lens 33
    python src/stock_lens.py ashlarlight ../Window --width 640

Opaque, isolated stock only. The camera counts both sides and reports reverse
views. It does not infer placement visibility from a part alone. The comparison
uses the source PNGs and finish response on the exact assembled triangle buffer.
"""
import argparse,hashlib,json
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import stock_pack,stock_inventory,finish

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def derivatives(data):
    d=data[:,1:]-data[:,:1]
    c=np.cross(d[:,0,:3],d[:,1,:3])
    lengths=np.linalg.norm(d[:,:,:3],axis=-1).sum(axis=1)+np.linalg.norm(d[:,0,:3]-d[:,1,:3],axis=1)
    diam=2*np.linalg.norm(c,axis=1)/np.maximum(lengths,1e-12)
    hand=np.sign(d[:,0,6]*d[:,1,7]-d[:,1,6]*d[:,0,7])
    tangent=unit((d[:,0,:3]*d[:,1,7:8]-d[:,1,:3]*d[:,0,7:8])*hand[:,None])
    return d,unit(c),diam,hand,tangent

def camera(eye,aim,lens,w,h):
    look=unit(np.asarray(aim,dtype='f')-np.asarray(eye,dtype='f'))
    if not look.any():raise ValueError('Coincident camera and target')
    right=unit(np.cross(look,[0.,0.,1.] if abs(look[2])<.999 else [0.,1.,0.]))
    up=np.cross(right,look)
    i,j=np.indices((h,w))
    return unit(look+((j[...,None]+.5-w/2)*right-(i[...,None]+.5-h/2)*up)*36/(lens*w)).astype('f').reshape(-1,3)

@lru_cache(maxsize=8)
def maps(root,material):
    paths=[root/(material+s+'.png') for s in ('','_n')]
    fields=tuple(np.asarray(Image.open(p).convert('RGB')) for p in paths)
    if fields[0].shape!=fields[1].shape:raise ValueError('Colour and normal resolutions differ')
    return *fields,[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]

def sample(a,uv):
    size=np.array([a.shape[1],a.shape[0]])
    xy=uv*[1,-1]*size-.5
    cell=np.floor(xy).astype(int)
    u,v=(xy-cell).T[:,:,None]
    x,y=(cell%size).T
    X,Y=((cell+1)%size).T
    return ((a[y,x]*(1-u)+a[y,X]*u)*(1-v)+(a[Y,x]*(1-u)+a[Y,X]*u)*v).astype('f')

def snapshot(packed,parts,root,eye,aim,lens,width,sun,ambient_samples=8):
    if 'leafcards' in packed:raise ValueError('Use masked coverage inspection for nonopaque stock')
    if not 32<=width<=2048 or lens<=0 or not 1<=ambient_samples<=64:raise ValueError('Camera range')
    height=width*3//4
    names=list(packed)
    data=np.concatenate([x.reshape(-1,3,8) for x,_ in packed.values()])
    groups=np.repeat(np.arange(len(names)),[len(ids) for _,ids in packed.values()])
    owners=np.concatenate([ids for _,ids in packed.values()])
    if len(data)!=len(owners):raise ValueError('Missing triangle owners')
    first=np.cumsum([0]+[len(ids) for _,ids in packed.values()])[:-1]
    d,normal,diam,hand,tangent=derivatives(data)
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(data[:,:,:3]))
    rays=camera(eye,aim,lens,width,height)
    origins=np.tile(np.array(eye,dtype='f'),(len(rays),1))
    hits=scene.run(origins,rays,output=1)
    keep=hits['geomID']>=0
    if not keep.any():raise ValueError('Empty framing')
    ids=hits['primID'][keep]
    p=data[ids,0]+d[ids,0]*hits['u'][keep,None]+d[ids,1]*hits['v'][keep,None]
    V=-rays[keep]
    reverse=np.sum(V*normal[ids],axis=1)<0
    towards=np.where(reverse,-1.,1.).astype('f')[:,None]
    N=unit(p[:,3:6])*towards
    T=unit(tangent[ids]-N*np.sum(N*tangent[ids],axis=1,keepdims=True))
    B=np.cross(N,T)*hand[ids,None]
    origin=np.ascontiguousarray(p[:,:3]+normal[ids]*towards*.00016)
    sun=unit(np.asarray(sun,dtype='f'))
    if not sun.any():raise ValueError('Missing sun direction')
    lit=scene.run(origin,np.tile(sun,(len(p),1)))<0
    # Finite-range cosine hemisphere. Stable screen-space noise for A/B views.
    rng=np.random.default_rng(109)
    angle=rng.uniform(0,2*np.pi,len(p)).astype('f')
    ambient=np.zeros(len(p),dtype='f')
    for j in range(ambient_samples):
        u=(j+.5)/ambient_samples
        ray=N*np.sqrt(1-u)+(T*np.cos(angle)[:,None]+B*np.sin(angle)[:,None])*np.sqrt(u)
        step=scene.run(origin,np.ascontiguousarray(ray,dtype='f'),output=1)
        ambient+=np.where(step['geomID']<0,1,np.clip(step['tfar']/.48,0,1))
        angle+=2.399963
    ao=.25+.75*ambient[:,None]/ambient_samples
    colour=np.empty_like(N)
    mapped=np.empty_like(N)
    materials={}
    for g in np.unique(groups[ids]):
        key=names[g]
        base,ts,hashes=maps(root,key)
        materials[key]=hashes
        which=groups[ids]==g
        uv=p[which,6:8]
        colour[which]=(sample(base,uv)/255)**2.2
        slope=sample(ts,uv)/127.5-1
        slope[:,:2]*=finish.profiles[key].normal
        mapped[which]=unit(T[which]*slope[:,0:1]+B[which]*slope[:,1:2]+N[which]*slope[:,2:3])
    def shade(norm,albedo):
        sky=(.5+.5*norm[:,2:3])*[.19,.25,.34]+[.165,.15,.136]
        shade=(np.maximum(0,norm@sun)*lit)[:,None]*[1.28,1.107,.91]
        out=np.full((len(rays),3),.036,dtype='f')
        out[keep]=albedo*(sky*ao+shade)
        return (np.clip(out.reshape(height,width,3),0,1)**(1/2.2)*255+.5).astype('u1')
    result=np.hstack([shade(N,.43),shade(mapped,colour)])
    counts=np.bincount(ids,minlength=len(data))
    triangles=np.flatnonzero(counts)
    back=np.bincount(owners[ids[reverse]],minlength=len(parts))
    exposed=[]
    for f in np.unique(owners[triangles]):
        selected=triangles[owners[triangles]==f]
        peak=selected[counts[selected].argmax()]
        large=selected[diam[selected].argmax()]
        info=parts[f]
        exposed.append(dict(family=info['id'],operator=info['operator'],pixels=int(counts[selected].sum()),
                        reversePixels=int(back[f]),seenTriangles=len(selected),peakPixels=int(counts[peak]),
                        peak=[names[groups[peak]],int(peak-first[groups[peak]])],
                        largestDiscMM=round(float(diam[large])*1000,2),
                        largest=[names[groups[large]],int(large-first[groups[large]])]))
    report=dict(eye=list(map(float,eye)),aim=list(map(float,aim)),sun=sun.tolist(),lens=lens,width=width,
                height=height,ambientSamples=ambient_samples,covered=int(len(ids)),reverse=int(reverse.sum()),
                materials=materials,exposed=sorted(exposed,key=lambda r:-r['pixels']),
                note='Isolated opaque geometry. Both sides sampled. Disc size belongs to the entire triangle with at least one visible pixel. Source maps and diffuse direct and ambient lighting only.')
    return Image.fromarray(result),report

def run(args):
    site=Path.cwd()
    lib=stock_inventory.registry(site,site,args.zone)
    meta=json.loads(Path('materials/index.json').read_bytes())
    finishes=json.loads(Path('plans/finishes.json').read_bytes())
    fab,digest,total=stock_pack.replay(lib[args.key],args.zone,args.key,args.lod,args.profile,meta,finishes)
    packed,variant=stock_pack.scale_mesh(fab.packed,args.scale)
    v=np.concatenate([v[:,:3] for v,ids in packed.values()])
    lo,hi=v.min(0),v.max(0)
    aim=args.aim if args.aim is not None else .5*(lo+hi)
    eye=args.eye if args.eye is not None else aim+unit(np.array([.34,-1.,.22]))*np.linalg.norm(hi-lo)*(.64+args.lens/26)
    frame,report=snapshot(packed,fab.parts,site/'materials',eye,aim,args.lens,args.width,args.sun,args.samples)
    report.update(profile=args.profile,zone=args.zone,lod=args.lod,key=args.key,scale=args.scale,mesh=digest,geometry=variant,triangles=total)
    args.out.mkdir(exist_ok=False,parents=True)
    path=args.out/'view.jpg'
    frame.save(path,quality=95,subsampling=0)
    report['imageSHA256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (args.out/'view.json').write_text(json.dumps(report,indent=1)+'\n')
    print(args.key,len(report['exposed']),report['covered'],report['reverse'])

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('key')
    cli.add_argument('out',type=Path)
    cli.add_argument('--zone',default='exterior',choices=('room','exterior'))
    cli.add_argument('--eye',type=float,nargs=3)
    cli.add_argument('--aim',type=float,nargs=3)
    cli.add_argument('--scale',type=float,nargs=3,default=[1.,1.,1.])
    cli.add_argument('--sun',type=float,nargs=3,default=[.78,-.64,.67])
    cli.add_argument('--profile',default='game',choices=('source','game'))
    cli.add_argument('--lens',type=float,default=44.)
    cli.add_argument('--lod',type=int,choices=(0,1),default=0)
    cli.add_argument('--width',type=int,default=640)
    cli.add_argument('--samples',type=int,default=8)
    run(cli.parse_args())
