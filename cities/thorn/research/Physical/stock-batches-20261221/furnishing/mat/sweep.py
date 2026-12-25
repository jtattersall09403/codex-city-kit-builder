"""Trace the three established views at full camera resolution in both cuts.
Resolve every observed reverse pixel independently against all triangle faces.
"""
from pathlib import Path
from collections import Counter
import sys,json
import numpy as np
import thorn_lens as lens


def solve(xyz,group,eye,ray):
    # Independent two-sided Möller–Trumbore on the same float32 world
    # positions, camera and direction, promoted to float64 before arithmetic.
    eye=eye.astype(float)
    ray=ray.astype(float)
    v=xyz.astype(float)
    a=v[:,1]-v[:,0]
    b=v[:,2]-v[:,0]
    p=np.cross(ray,b)
    dot=lambda x,y:np.sum(x*y,axis=1)
    det=dot(a,p)
    valid=abs(det)>1e-14
    inv=np.divide(1.,det,out=np.zeros_like(det),where=valid)
    offset=eye-v[:,0]
    u=dot(offset,p)*inv
    q=np.cross(offset,a)
    w=dot(q,ray)*inv
    d=dot(b,q)*inv
    valid&=(u>=0)&(w>=0)&(u+w<=1)&(d>0)
    hits=[]
    for i in np.flatnonzero(valid):
        key,m,prim=group[i]
        hits.append(dict(piece=key,material=m,primitive=prim,front=bool(det[i]>0),
                         position=(eye+ray*d[i]).tolist(),distance=float(d[i])))
    hits.sort(key=lambda r:r['distance'])
    return hits[:3]


def sweep(root,views,width=960):
    atlas=root/'stock/HomeThorn_Canal25/atlas'
    model=json.loads((atlas/'city.json').read_bytes())
    report=dict(width=width,height=width*3//4,renderer=lens.digest(Path(lens.__file__)),
                views=views,atlas=lens.digest(atlas/'city.json'),levels={})
    for level in (0,1):
        # scene_at returns every draw here. Reuse that same scene for
        # all cameras only after asserting there was no frustum cull.
        a,b,lens_mm=views['Bay']
        scene,objects,tags,info=lens.scene_at(atlas,level,np.array(a,'f'),np.array(b,'f'),lens_mm,20.)
        assert info['culled']==0
        vertices=[]
        group=[]
        material=[]
        for key,x,y,z,angle,*rest in model['layout']:
            for m,_,n in model['pieces'][key][str(level)]:
                if not n:continue
                tag,q,_,axes=tags[len(material)]
                assert tag==m and n==3*len(q)
                vertices.append(q[:,:,:3]@axes.T+np.array([x,y,z],'f'))
                group.extend((key,m,i) for i in range(len(q)))
                material.append(m)
        xyz=np.concatenate(vertices)
        results=report['levels'][str(level)]=dict(mesh=info['mesh'],triangles=info['triangles'],frames={})
        for view,(a,b,lens_mm) in views.items():
            eye,aim=np.array(a,'f'),np.array(b,'f')
            rays=lens.camera(eye,aim,lens_mm,width,width*3//4)
            h=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
            keep=h['geomID']>=0
            visible=(lens.unit(h['Ng'][keep])*rays[keep]).sum(1)
            ix=np.flatnonzero(keep)[visible>0]
            rows=[]
            for i in ix:
                hits=solve(xyz,group,eye,rays[i])
                d=float(h['tfar'][i])
                rows.append(dict(pixel=[int(i%width),int(i//width)],material=material[h['geomID'][i]],
                                 primitive=int(h['primID'][i]),distance=d,float64=hits,
                                 spacing=float(np.spacing(np.float32(d)))))
            results['frames'][view]=dict(covered=int(keep.sum()),reverse=len(rows),
                          reverseInFloat64=sum(not row['float64'][0]['front'] for row in rows),pixels=rows)
            print(root.name,level,view,len(rows),results['frames'][view]['reverseInFloat64'],flush=True)
    return report


if __name__=='__main__':
    root,poses,out=map(Path,sys.argv[1:])
    report=sweep(root,json.loads(poses.read_bytes()))
    out.write_text(json.dumps(report,indent=1)+'\n')
