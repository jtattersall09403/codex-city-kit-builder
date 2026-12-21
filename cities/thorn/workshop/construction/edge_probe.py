"""Repeat the two grazing ray reports against the triangles in float64.

Run from a prepared work/Thorn after building. Each ray passes through the
centre of a particular camera pixel. Intersect every triangle in its host
and compare the closest front and back surfaces without raster tolerances.
"""
import json
from pathlib import Path
import tempfile

import numpy as np
import joint_study
import thorn_lens as lens


def trace(src,host,view,width,index,lod):
    eye,aim,focus = view
    eye = np.asarray(eye,'f')
    v = lens.camera(eye,np.asarray(aim,'f'),focus,width,width*3//4)[index].astype(float)
    data = json.loads((src/'city.json').read_bytes())
    buf = np.memmap(src/f'city{lod}.bin',dtype='<f4',mode='r').reshape(-1,8)
    result = {}
    for key,x,y,z,a,name,sx,sy,sz in data['layout']:
        rot = lens.frame(a).astype('f')*np.array([sx,sy,sz],'f')
        for mat,start,n in data['pieces'][key][str(lod)]:
            tri = buf[start//32:start//32+n,:3].reshape(-1,3,3)@rot.T+np.array([x,y,z],'f')
            tri = tri.astype(float)
            p,e,f = tri[:,0],tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
            normal = np.cross(e,f)
            facing = normal@v
            with np.errstate(divide='ignore',invalid='ignore'):
                depth = np.sum(normal*(p-eye),1)/facing
                q = eye+depth[:,None]*v-p
                det = np.sum(normal**2,1)
                u = np.sum(np.cross(q,f)*normal,1)/det
                w = np.sum(np.cross(e,q)*normal,1)/det
            margin = np.minimum(np.minimum(u,w),1-u-w)
            for side,mask in [('front',facing<0),('back',facing>0)]:
                idx = np.flatnonzero(mask & (depth>0) & (margin>=0))
                if not len(idx):
                    continue
                i = idx[np.argmin(depth[idx])]
                if side not in result or depth[i]<result[side]['metres']:
                    result[side] = dict(piece=key,material=mat,triangle=int(i),
                                        metres=float(depth[i]),minWeight=float(margin[i]))
    return dict(host=host,level=lod,view=view,width=width,pixel=index,nearest=result)


def run(root):
    plan = json.loads((root/'survey/plan.json').read_bytes())
    buildings = {b['id']:b for b in plan['buildings']}
    evidence = []
    for i,width,index,lods in [(0,720,304228,[1]),(7,448,139839,[0,1])]:
        host,*view = joint_study.VIEWS['returns'][i]
        with tempfile.TemporaryDirectory() as tmp:
            joint_study.isolate(root/'atlas',Path(tmp),host,buildings)
            for level in lods:
                evidence.append(trace(Path(tmp),host,view,width,index,level))
    out = dict(atlas=lens.digest(root/'atlas/city.json'),probe=lens.digest(Path(__file__)),rays=evidence)
    (root/'Review/edges.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    run(Path.cwd())
