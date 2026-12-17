"""Build portable SSE static meshes in local coordinates. Isolate scaled variants for the CK."""
import csv,io,json,math,hashlib,struct,subprocess,sys
from pathlib import Path
import numpy as np
import reservations,finish
from tools.navmesh.nif import Nif,collision
from tools.navmesh.nif_bounds import bounds
out=Path(__import__("os").environ.get("MESH_OUT","Data/meshes/Argonia/Gideon"));out.mkdir(parents=True,exist_ok=True)
M=json.load(open('atlas/city.json'))
levels=[np.memmap(f'atlas/city{i}.bin',mode='r',dtype='<f4').reshape(-1,8) for i in range(2)]
def surface_header(stream,key):
 # Companion protocol in writer.cpp. Values travel with the mesh even in isolated exports.
 label=key.encode('ascii')
 stream.write(struct.pack('<I',len(label)))
 stream.write(label)
 stream.write(struct.pack('<ff',*finish.game(key)))
def bake(key,scale,distant):
 info=M['pieces'][key];groups=info[str(distant)]
 if not groups:return
 boxes=[]
 if not distant:
  for h in info['hulls']:
   r=np.array(h[6:]).reshape(3,3)
   ext=np.array(h[3:6])*np.linalg.norm(np.diag(scale)@r,axis=0)
   boxes.append([*(scale*h[:3]*70/69.99125),*(ext*70/69.99125),*h[6:]])
 parts=[];points=[];minuv=1e9
 for m,i,n in groups:
  v=levels[distant][i//32:i//32+n].copy()
  v[:,:3]*=70*scale
  v[:,3:6]/=scale
  v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
  v[:,7]=1-v[:,7]
  assert np.isfinite(v).all(),key
  for start in range(0,len(v),60000):
   piece=v[start:start+60000]
   # Per-triangle integer UV shift preserves texel phase while bounding half-float coordinates.
   uv=piece[:,6:].reshape(-1,3,2)
   uv-=np.floor(uv.mean(axis=1,keepdims=True))
   def differences(uv):
    q=uv.astype('f2').astype('f')
    return q[:,1:]-q[:,:1]
   delta=differences(uv)
   # A near-collinear UV may lose its tangent in half precision. Snap just that
   # triangle to the nearest integer tile at its first vertex, preserving phase.
   weak=np.linalg.det(delta)==0
   if weak.any():
    uv[weak]-=np.round(uv[weak,:1])
    delta=differences(uv)
   for idx in np.flatnonzero(np.linalg.det(delta)==0):
    p=uv[idx];area=np.linalg.det(p[1:]-p[:1])
    best=None
    for j in range(3):
     for axis in range(2):
      for sign in [-1,1]:
       q=p.astype('f2');q[j,axis]=np.nextafter(q[j,axis],np.float16(sign*np.inf))
       value=np.linalg.det(q[1:].astype('f')-q[:1].astype('f'))
       if value*area<=0:continue
       error=abs(value-area)
       if best is None or error<best[0]:best=error,q
    if best is None:raise ValueError((key,p,area))
    uv[idx]=best[1]
   delta=differences(uv)
   assert np.all(abs(np.linalg.det(delta))>0),key
   minuv=min(minuv,float(abs(np.linalg.det(delta)).min()))
   verts,index=np.unique(piece,axis=0,return_inverse=True)
   index=index.astype('<u2').ravel()
   parts.append((m,verts,index))
   points.append(verts[:,:3])
 if not parts:return
 data=io.BytesIO()
 def num(v):data.write(struct.pack('<I',v))
 num(len(parts))
 for m,v,t in parts:
  surface_header(data,m);num(len(v));num(len(t)//3)
  for a in [v[:,:3],v[:,6:],v[:,3:6],t]:data.write(a.tobytes())
 num(len(boxes));data.write(np.asarray(boxes,'<f4').tobytes())
 target=slug(key,scale)+('_lod_0' if distant else '')
 path=out/(target+'.nif')
 subprocess.run([str(Path(__file__).resolve().parents[2]/"scratch/nifwrite"),str(path),"--finish-v1"],check=True,input=data.getvalue())
 raw=path.read_bytes();n=Nif(raw);c=collision(raw);b=bounds(raw)
 assert n.bsver==100 and n.types[0]=='BSFadeNode' and n.types.count('BSTriShape')==len(parts)
 assert len(c.tris)==12*len(boxes),(key,len(c.tris),len(boxes),c.skipped)
 for mat,_,_ in parts:
  for ext in ['.dds','_n.dds']:
   assert ('textures\\Argonia\\Gideon\\'+mat+ext).encode() in raw
 pts=np.concatenate(points)
 assert np.allclose(b['lo'],pts.min(0),atol=.075) and np.allclose(b['hi'],pts.max(0),atol=.075)
 return [target,len(parts),sum(len(v) for _,v,_ in parts),sum(len(t)//3 for _,_,t in parts),len(c.tris),minuv,len(raw)]
def slug(k,s):
 return 'ARGGid'+k+('' if np.all(s==1) else '_'+hashlib.sha1(np.asarray(s,'<f8').tobytes()).hexdigest()[:9])
def run():
 # survey base is Gideon (not the map centre). Add project anchor during staging.
 reservations.write(M)
 variants={};refs=[]
 for key,x,y,z,a,section,sx,sy,sz in M['layout']:
  if key in reservations.NO_MESH:continue
  # Uniform scaling can be represented in a Skyrim REFR
  s=np.round([sx,sy,sz],5)
  factor=1.
  if sx==sy==sz:factor=sx;s=np.ones(3)
  elif key in ['Creeper','Ivy'] and sx==sy:factor=sx;s=np.array([1,1,round(sz/sx,2)])
  variants[slug(key,s)]=(key,s)
  refs.append(dict(mesh=slug(key,s),type='DOOR' if key in reservations.DOORS else 'STAT',slot=reservations.DOORS.get(key),position=[x*70,y*70,z*70],yaw=-a,scale=factor,section=section))
 for key in M['pieces']:
  if key not in reservations.NO_MESH:variants[slug(key,np.ones(3))]=(key,np.ones(3))
 with open('Review/readback.csv','w') as stream:
  w=csv.writer(stream);w.writerow(['mesh','shapes','vertices','tris','collisionTris','minHalfUVArea2','bytes'])
  for k,s in variants.values():
   for l in [0,1]:
    r=bake(k,s,l)
    if r:w.writerow(r)
   stream.flush()
 Path('survey/placements.json').write_text(json.dumps(refs,separators=(',',':')))
 print(len(refs),'refs',len(variants),'statics before LOD')
if __name__=='__main__':run()
