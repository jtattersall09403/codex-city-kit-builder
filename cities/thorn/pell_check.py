"""Probe Thornmoth's two shield faces, pins and collision in local millimetres."""
import argparse
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np

from finish_fit import pack,batch
from hip_check import trace
import roomcheck
from thorn_lens import camera,digest


# Centre x,z, front datum y, outer iron radius and boss radius.
CENTRES={'MothPell':(.372,1.314,-.191,345,135),'TmMothArmsJamb':(1.236,1.65,-.213,242,101)}


def cast(mesh,x,z):
    """Parallel +Y rays from the front. Use the geometric winding of source triangles."""
    tri=np.ascontiguousarray(mesh[:,:,:3],'f')
    origins=np.column_stack((x,np.full_like(x,-1.),z)).astype('f')
    if not len(tri):
        return np.full(len(x),np.inf),np.full(len(x),-1)
    scene=EmbreeScene()
    obj=TriangleMesh(scene,tri)
    hit=scene.run(origins,np.tile(np.array([0,1,0],'f'),(len(x),1)),output=1)
    mask=hit['geomID']>=0
    return np.where(mask,hit['tfar']-1,np.inf),np.where(mask,hit['primID'],-1)


def mm(d):
    if not len(d):return None
    return dict(min=round(float(np.min(d)),3),max=round(float(np.max(d)),3),
                absP50P95P99=np.round(np.percentile(abs(d),[50,95,99]),3).tolist())


def outlines(tris,x,z,radius):
    """Measure outermost projected material at half degree steps, excluding the jamb straps."""
    d=np.arange(0,radius+11,.5)
    angles=np.arange(720)*np.pi/360.
    u,v=np.cos(angles)[:,None]*d,np.sin(angles)[:,None]*d
    y,_=cast(tris,x+u.ravel()/1000,z+v.ravel()/1000)
    hits=np.isfinite(y.reshape(u.shape))
    r=np.max(np.where(hits,d,-1),axis=1)
    valid=r>=0
    return dict(missing=int((~valid).sum()),radialErrorMM=mm(r[valid]-radius)),r


def face(parts,origins,collision,key):
    x,z,datum,radius,boss=CENTRES[key]
    m=np.concatenate([t[:,:,:3] for t in parts.values()])
    labels=np.repeat(list(parts),[len(t) for t in parts.values()])
    a,b,c=m.transpose(1,0,2)
    front=np.cross(b-a,c-a)[:,1]<0
    u,v=origins
    y,index=cast(m[front],x+u/1000,z+v/1000)
    mat=np.where(index<0,'',labels[front][index])
    visible=(mat=='iron')|(mat=='bronze')
    valid=visible&np.isfinite(collision)
    stats=dict(visibleMM2={str(k):int((mat==k).sum()) for k in ('iron','bronze')},
               collisionMiss=int((visible&~valid).sum()),
               aheadOfCollisionMM=mm((collision[valid]-y[valid])*1000),
               bossProudMM=mm((datum-y[(u*u+v*v)<100])*1000))
    if key=='TmMothArmsJamb':
        stats['pinsMM2']=[int(((mat=='bronze')&((u-dx)**2+(v-dz)**2<=25**2)).sum())
                          for dz in (-394,394) for dx in (-159,159)]
    rings={}
    for material,r in [('iron',radius),('bronze',boss)]:
        stats[material],rings[material]=outlines(parts[material],x,z,r)
    return stats,(mat,y,rings)


def compare(first,second):
    a,y,r=first
    b,t,s=second
    def overlap(mask,other):
        union=int((mask|other).sum())
        return dict(lost=int((mask&~other).sum()),gained=int((other&~mask).sum()),
                    iou=round(float((mask&other).sum())/union,6) if union else None)
    common=np.isin(a,['iron','bronze'])&np.isin(b,['iron','bronze'])
    return dict(commonMetalMM2=int(common.sum()),farMinusNearMM=mm((t[common]-y[common])*1000),
                materials={k:dict(overlap(a==k,b==k),
                    radialDifferenceMM=mm((s[k]-r[k])[(r[k]>=0)&(s[k]>=0)])) for k in r})


def run(src):
    model,streams=pack(src)
    result=dict(script=digest(Path(__file__)),atlas=[digest(src/n) for n in
        ('city.json','city0.bin','city1.bin')],pieces={})
    u,v=np.meshgrid(np.arange(-399.5,400),np.arange(-449.5,450))
    uv=(u.ravel(),v.ravel())
    for key,(x,z,*_) in CENTRES.items():
        p=model['pieces'][key]
        temp=dict(model,layout=[[key,0,0,0,0,'local',1,1,1]])
        hulls=roomcheck.geometry(src,temp,'collision')
        collision=cast(hulls,x+uv[0]/1000,z+uv[1]/1000)[0]
        info=result['pieces'][key]=dict(hulls=p['hulls'],sockets=p['sockets'])
        frames=[]
        for level,name in enumerate(('near','far')):
            parts=batch(p,level,streams)
            info[name],frame=face(parts,uv,collision,key)
            frames.append(frame)
            tests=info[name]['culling']={}
            for tag,eye in [('straight',[x,-1.8,z]),('side',[x+1.14,-.85,z+.13]),
                            ('below',[x-.71,-.91,z-.74]),('above',[x+.45,-.79,z+.88])]:
                rays=camera(eye,[x,-.21,z],36,384,288)
                tests[tag]=trace(parts,eye,rays)
        info['change']=compare(*frames)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(run(args.atlas),indent=1,allow_nan=False)+'\n')
