"""Read actual room atlas near/mid tile surfaces (material, geometry, UV), not timestamps."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame
TILE=('fired','smoked')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def ray_material_uv(atlas,model,grid,level):
    a=np.memmap(atlas/f'city{level}.bin','<f4','r').reshape(-1,8)
    s=EmbreeScene();pins=[];mats=[];uvs=[]
    for key,x,y,z,angle,*rest in model['layout']:
        M=(frame(angle)*np.asarray(rest[1:])).T
        for mat,off,n in model['pieces'][key][str(level)]:
            rows=a[off//32:off//32+n]
            tri=(rows[:,:3]@M+[x,y,z]).reshape(-1,3,3)
            pins.append(TriangleMesh(s,np.ascontiguousarray(tri,dtype='f')))
            mats.append(mat);uvs.append(rows[:,6:8].reshape(-1,3,2))
    h=s.run(grid,np.ascontiguousarray(np.tile([0,0,-1.],(len(grid),1)),'f'),output=1)
    assert (h['geomID']>=0).all()
    uv=np.empty((len(grid),2))
    for i in np.unique(h['geomID']):
        mask=h['geomID']==i
        v=uvs[i][h['primID'][mask]];u=h['u'][mask];w=h['v'][mask]
        uv[mask]=v[:,0]*(1-u-w)[:,None]+v[:,1]*u[:,None]+v[:,2]*w[:,None]
    return np.array(mats)[h['geomID']],h['tfar'],uv

def audit(folder):
    atlas=folder/'atlas';model=json.loads((atlas/'city.json').read_text())
    room=json.loads((folder/'room.json').read_text())
    walls=room['programme']['walls'];W=len(walls[0][0])*1.6;D=len(walls[0][1])*1.6
    # Four away-from-joint samples per authored 400mm tile; half-way
    # samples are not used to infer material at exact seam crossings.
    grid=np.array([[(i+u)*.4-W,(j+v)*.4-D,.055]
        for i in range(round(W*2/.4)) for j in range(round(D*2/.4))
        for u,v in ((.25,.25),(.25,.75),(.75,.25),(.75,.75))],dtype='f')
    near,mid=[ray_material_uv(atlas,model,grid,l) for l in (0,1)]
    a,b=near,mid
    anynear=np.isin(a[0],TILE);anymid=np.isin(b[0],TILE);same=(a[0]==b[0])&anynear
    duv=a[2][same]-b[2][same]
    delta=np.abs(duv-np.rint(duv));dz=abs(a[1][same]-b[1][same])
    rec=dict(shell=room['shell'],roomRevision=room['revision'],
             atlas={f:sha(atlas/f) for f in ('city.json','city0.bin','city1.bin')},
             probes=len(grid),nearFiredOrSmoked=int(sum(anynear)),midFiredOrSmoked=int(sum(anymid)),
             nearLostToFoundation=int(sum(anynear&(b[0]=='flags'))),
             materialSame=int(sum(same)),
             differentTileMaterial=int(sum(anynear&anymid&(a[0]!=b[0]))),
             materialsNear=dict(zip(*[q.tolist() for q in np.unique(a[0],return_counts=True)])),
             materialsMid=dict(zip(*[q.tolist() for q in np.unique(b[0],return_counts=True)])),
             maxHeightDelta_m=float(max(dz)) if len(dz) else None,
             maxUVRepeatDelta=float(delta.max()) if len(delta) else None,
             uvRepeatMedian=float(np.median(delta)) if len(delta) else None,
             uvRepeat95=float(np.percentile(delta,95)) if len(delta) else None)
    rec['clear']=bool(sum(anynear)>0 and not rec['nearLostToFoundation'] and not rec['differentTileMaterial'] and sum(same)==sum(anynear) and rec['maxHeightDelta_m']<.004 and rec['maxUVRepeatDelta']<.004)
    return rec

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folders',type=Path,nargs='+');p.add_argument('--out',type=Path,required=True);p.add_argument('--require-clear',action='store_true');a=p.parse_args()
    r=[audit(f) for f in a.folders]
    a.out.write_text(json.dumps(r,indent=2)+'\n')
    if a.require_clear:assert all(i['clear'] for i in r),r
