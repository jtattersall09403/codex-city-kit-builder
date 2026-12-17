"""Ray transfer from packed masters. Array axes are right, up, outward.
Colour is sampled in linear light, tangent maps use positive V up.
"""
import numpy as np
from pathlib import Path
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import finish

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

def sample(a,uv):
    xy=uv*[a.shape[1],-a.shape[0]]-.5
    i=np.floor(xy).astype(int)
    u,v=(xy-i).T
    x,y=i.T
    x=x%a.shape[1];y=y%a.shape[0]
    r=(x+1)%a.shape[1];b=(y+1)%a.shape[0]
    u=u[:,None];v=v[:,None]
    return ((1-u)*a[y,x]+u*a[y,r])*(1-v)+((1-u)*a[b,x]+u*a[b,r])*v

def maps(root,key):
    p=finish.profiles[key]
    def get(suffix,mode):
        a=np.asarray(Image.open(root/(key+suffix+'.png')).convert(mode))
        if a.shape[0] not in (2048,4096) or a.shape[0]!=a.shape[1]:raise ValueError(key)
        return a
    return get('','RGB'),get('_n','RGB'),get('_r','L')[:,:,None],p

class Model:
    def __init__(self,groups,images):
        self.names=list(groups)
        self.tags=np.repeat(np.arange(len(groups)),[len(v)//3 for v in groups.values()])
        v=np.concatenate(list(groups.values())).reshape(-1,3,8).astype('f')
        self.base=v[:,0]
        self.du,self.dv=(v[:,1:]-v[:,:1]).transpose(1,0,2)
        self.scene=EmbreeScene()
        self.mesh=TriangleMesh(self.scene,np.ascontiguousarray(v[:,:,:3]))
        self.images=images
        a,b=self.du,self.dv
        self.sign=np.sign(a[:,6]*b[:,7]-a[:,7]*b[:,6])[:,None]
        self.tan=unit(a[:,:3]*b[:,7,None]-b[:,:3]*a[:,7,None])*self.sign

    def trace(self,origin,ray,limit=100.):
        h=self.scene.run(np.ascontiguousarray(origin,'f'),np.ascontiguousarray(ray,'f'),output=1)
        good=(h['geomID']>=0)&(h['tfar']<limit)
        i=h['primID'][good]
        v=self.base[i]+self.du[i]*h['u'][good,None]+self.dv[i]*h['v'][good,None]
        n=unit(v[:,3:6])
        t=self.tan[i]
        b=unit(np.cross(n,t))
        t=np.cross(b,n)
        b*=self.sign[i]
        rgb=np.zeros_like(n)
        micro=np.zeros_like(n)
        rough=np.zeros((len(n),1),'f')
        ids=self.tags[i]
        for j,key in enumerate(self.names):
            pick=ids==j
            if not pick.any():continue
            c,m,r,p=self.images[key]
            uv=v[pick,6:]
            rgb[pick]=(sample(c,uv)/255)**2.2
            micro[pick]=(sample(m,uv)/127.5-1)*[p.normal,p.normal,1.]
            rough[pick]=sample(r,uv)/255
        world=unit(t*micro[:,:1]+b*micro[:,1:2]+n*micro[:,2:])
        return good,v[:,:3],rgb,world,rough

def project(model,points,frame,reach=.048):
    """Project one continuous strip. Rows of frame are the target tangent basis."""
    front=frame[:,2]
    good,hit,rgb,n,r=model.trace(points+front*reach,-front,reach*2.8)
    depth=np.sum((points[good]-hit)*front[good],axis=1)
    local=np.einsum('ijk,ik->ij',frame[good],n)
    local[:,2]=np.maximum(.08,local[:,2])
    # Confine contact darkening to actual recessed parts. No directional shadow.
    rgb*=1.-.50*np.clip((depth[:,None]-.0015)/.012,0,1)
    values=np.zeros((len(points),7),'f')
    values[good]=np.column_stack([rgb,unit(local),r])
    return good,values

def dilate(values,mask,pad):
    from scipy.ndimage import distance_transform_edt
    if not mask.any():raise ValueError('Empty chart')
    if not mask.all():
        q=distance_transform_edt(~mask,return_distances=False,return_indices=True)
        values[~mask]=values[q[0][~mask],q[1][~mask]]
    return np.pad(values,((pad,pad),(pad,pad),(0,0)),mode='edge')

def save(sheet,path,key):
    path=Path(path);path.mkdir(parents=True,exist_ok=True)
    if sheet.shape not in ((2048,2048,7),(4096,4096,7)):raise ValueError(sheet.shape)
    for ext,field in [('',sheet[:,:,:3].clip(0,1)**(1/2.2)),('_n',sheet[:,:,3:6]*.5+.5),('_r',sheet[:,:,6])]:
        Image.fromarray(np.rint(field.clip(0,1)*255).astype('uint8')).save(path/(key+ext+'.png'))
