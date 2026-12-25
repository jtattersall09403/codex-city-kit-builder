"""Cut long edges consistently before forming the material. Preserve UV seams at a common cut."""
import numpy as np
def split(v,limit):
 # Split the longest edge first. Neighbours converge to identical dyadic samples on shared spans.
 if not len(v):return v
 q=v.reshape(-1,3,8)
 out=[]
 for _ in range(40):
  d=q[:,:,:3]-np.roll(q[:,:,:3],-1,axis=1)
  lengths=np.einsum('ijk,ijk->ij',d,d)
  mask=lengths.max(1)>limit*limit
  out.append(q[~mask])
  if not mask.any():break
  t=q[mask];i=lengths[mask].argmax(1);j=np.arange(len(t))
  a=t[j,i];b=t[j,(i+1)%3];c=t[j,(i+2)%3]
  m=(a+b)*.5
  q=np.stack([a,m,c,m,b,c],1).reshape(-1,3,8)
  if len(q)>2000000:raise ValueError('excessive surface sampling')
 else:raise ValueError('edge subdivision stalled')
 return np.concatenate(out).reshape(-1,8)

def finish(v,angle=49):
 # Evaluate the same corner-angle-weighted normal on both sides of a continuous turn.
 # Keep hard shoulders and separations over the cutoff distinct.
 if not len(v):return
 V=v[:,:3].reshape(-1,3,3).astype('d')
 a=np.roll(V,1,axis=1)-V;b=np.roll(V,2,axis=1)-V
 weights=np.arctan2(np.linalg.norm(np.cross(a,b),axis=2),(a*b).sum(2)).ravel()
 p=v[:,:3].copy();p[p==0]=0
 ids=np.unique(p.view('V12'),return_inverse=True)[1].ravel()
 order=np.argsort(ids);counts=np.bincount(ids);starts=np.cumsum(counts)-counts
 normals=v[:,3:6].astype('d')
 cutoff=np.cos(np.deg2rad(angle))
 for n in np.unique(counts):
  if n<=1:continue
  ix=order[starts[counts==n,None]+np.arange(n)]
  N=normals[ix];W=weights[ix]
  r=((N@N.swapaxes(1,2))>cutoff)*W[:,None,:]
  avg=r@N;avg/=np.maximum(1e-12,np.linalg.norm(avg,axis=2,keepdims=True))
  keep=(avg*N).sum(2)>.67
  v[ix[keep],3:6]=avg[keep]

def lattice(v,limit):
 """A shared chain of points along every edge, with interior stations only where the face can carry them."""
 from scipy.spatial import Delaunay
 q=v.reshape(-1,3,8)
 edges=np.roll(q[:,:,:3].astype(float),-1,axis=1)-q[:,:,:3]
 lengths=np.linalg.norm(edges,axis=2)
 n=np.ceil(lengths/limit).astype(int)
 out=[q[(n<=1).all(axis=1)]]
 for i in np.flatnonzero((n>1).any(axis=1)):
  a,b,c=q[i].astype('d')
  u=b[:3]-a[:3];w=c[:3]-a[:3]
  L=lengths[i,0];x=u@w/L;y=np.linalg.norm(np.cross(u,w))/L
  h=np.array([[0,0],[L,0],[x,y]])
  s=np.roll(h,-1,axis=0)-h
  pts=[h[j]+s[j]*np.arange(n[i,j])[:,None]/n[i,j] for j in range(3)]
  j=lengths[i].argmax();r=lengths[i,j];left=h[j];right=h[(j+1)%3];tip=h[(j+2)%3]
  altitude=L*y/r
  rows=int(altitude/(limit*.86))
  for row in range(1,rows+1):
   t=row/(rows+1)
   start=left+(tip-left)*t;end=right+(tip-right)*t
   count=int(r*(1-t)/limit)
   if count>0:pts.append(start+(end-start)*((np.arange(count)+.5)/count)[:,None])
  pts=np.concatenate(pts)
  t2=pts[:,1]/y;t1=(pts[:,0]-x*t2)/L
  values=a+(b-a)*t1[:,None]+(c-a)*t2[:,None]
  tri=Delaunay(pts).simplices
  S=pts[tri];tri=tri[np.linalg.det(S[:,1:]-S[:,:1])>1.e-11]
  out.append(values[tri])
 return np.concatenate(out).reshape(-1,8).astype('f')

from functools import lru_cache
def _sampling_cache(root,src,cmd):
 """Optional process-shared cache. Trust only the calling user and local toolchain."""
 import ctypes,fcntl,hashlib,os,stat,subprocess,tempfile,shutil
 from pathlib import Path
 # Do not use a checkout, a public scratch directory or a symlink for native code.
 if not root.is_absolute() or '..' in root.parts:raise ValueError('absolute cache path required')
 uid=os.geteuid()
 for parent in reversed(root.parents):
  if parent.parent==parent:continue
  s=parent.lstat()
  if not stat.S_ISDIR(s.st_mode) or s.st_uid not in (0,uid) or s.st_mode&0o022:
   raise ValueError('unsafe sampling cache ancestor')
 root.mkdir(mode=0o700,exist_ok=True)
 fd=os.open(root,os.O_DIRECTORY|os.O_NOFOLLOW|os.O_RDONLY)
 try:
  s=os.fstat(fd)
  if s.st_uid!=uid or s.st_mode&0o077:raise ValueError('sampling cache needs private ownership and mode 0700')
  compiler=shutil.which(cmd[0])
  if compiler is None:raise FileNotFoundError(cmd[0])
  compiler=Path(compiler).resolve()
  driver=hashlib.sha256(compiler.read_bytes()).hexdigest()
  version=subprocess.check_output([cmd[0],'-v'],stderr=subprocess.STDOUT)
  # Snapshot the translation unit once, including system headers and defines.
  source=hashlib.sha256(src.read_bytes()).hexdigest()
  unit=subprocess.check_output([*cmd,'-E',src])
  recipe=(*cmd,'-x','c++-cpp-output','-')
  key=hashlib.sha256(repr((recipe,str(compiler),driver,version,source)).encode()+unit).hexdigest()
  lib=root/(key+'.so')
  receipt=root/(key+'.sha256')
  fcntl.flock(fd,fcntl.LOCK_EX)
  def valid(path):
   try:s=path.lstat()
   except FileNotFoundError:return False
   return stat.S_ISREG(s.st_mode) and s.st_uid==uid and s.st_nlink==1 and not s.st_mode&0o022
  if not (valid(lib) and valid(receipt) and
          receipt.read_bytes()==hashlib.sha256(lib.read_bytes()).hexdigest().encode()):
   with tempfile.TemporaryDirectory(dir=root) as td:
    trial=Path(td)/'refine.so'
    subprocess.run([*recipe,'-o',trial],input=unit,check=True)
    stamp=Path(td)/'stamp'
    stamp.write_text(hashlib.sha256(trial.read_bytes()).hexdigest())
    trial.chmod(0o500)
    stamp.chmod(0o400)
    os.replace(trial,lib)
    os.replace(stamp,receipt)
  return ctypes.CDLL(str(lib))
 finally:os.close(fd)

@lru_cache(None)
def library():
 import ctypes,tempfile,subprocess,os
 from pathlib import Path
 src=Path(__file__).with_name('sampling.cpp')
 cmd=['g++','-shared','-fPIC','-std=c++17','-O3']
 cache=os.getenv('KIT_SAMPLING_CACHE')
 if cache and os.name=='posix':
  return _sampling_cache(Path(cache),src,cmd)
 with tempfile.TemporaryDirectory() as td:
  lib=Path(td)/'refine.so'
  subprocess.run([*cmd,str(src),'-o',str(lib)],check=True)
  return ctypes.CDLL(str(lib))
@lru_cache(None)
def sampler():
  import ctypes
  fn=library().sample_edges
  fn.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_double,ctypes.c_double,ctypes.c_void_p,ctypes.c_longlong]
  fn.restype=ctypes.c_longlong
  return fn
def courses(v,pitch,face):
 if not len(v):return v
 assert 0<pitch<=face
 v=np.ascontiguousarray(v,dtype=np.float32)
 fn=sampler()
 args=(v.ctypes.data,len(v)//3,pitch,face)
 size=fn(*args,None,0)
 if size>12000000:raise ValueError(('split assembly into modules',len(v),size))
 out=np.empty((size,8),dtype=np.float32)
 assert fn(*args,out.ctypes.data,size)==size
 return out

@lru_cache(None)
def profile_sampler():
 import ctypes
 f=library().sample_profiles
 f.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_double,ctypes.c_double,ctypes.c_double,ctypes.c_int,ctypes.c_void_p,ctypes.c_longlong]
 f.restype=ctypes.c_longlong
 return f

def profiles(v,pitch,face,*,angle=2.56,ribbons=False):
 """Conforming metric stations on creases and boundaries with sparse inset points.
 With ribbons=True, also sample every edge of bands narrower than pitch.
 Only in these narrow bands may a nearly planar ruled quad lose a diagonal
 within 0.12 mm of plane deviation. The default tolerance is 0.002 mm.
 Each original corner and the UV seam along the perimeter stay fixed.
 """
 if not len(v):return v
 if not (0<pitch<=face<np.inf and 0<angle<180):raise ValueError('invalid profile limits')
 v=np.ascontiguousarray(v,dtype=np.float32)
 if v.ndim!=2 or v.shape[1]!=8 or len(v)%3 or not np.isfinite(v).all():raise ValueError('invalid triangle stream')
 fn=profile_sampler()
 args=(v.ctypes.data,len(v)//3,pitch,face,np.cos(np.deg2rad(angle)),int(bool(ribbons)))
 size=fn(*args,None,0)
 if size==-2 or size>12000000:raise ValueError(('split assembly into modules',len(v),size))
 if size<0:raise ValueError('invalid source face')
 out=np.empty((size,8),dtype=np.float32)
 if fn(*args,out.ctypes.data,size)!=size:raise ValueError('profile triangulation failed')
 return out

@lru_cache(None)
def _normal_tools():
 from ctypes import c_void_p as P,c_int as I,c_double as D
 identify=library().index_positions
 identify.argtypes=[P,I,I,I,P,P];identify.restype=I
 smooth=library().smooth_corners
 smooth.argtypes=[P,I,I,P,D];smooth.restype=I
 return identify,smooth

def identify(v):
 """Exact position index in first-use order for Nx3 positions or Nx8 corners.
 Returns (unique_xyz, flat_ids). The original input order governs the IDs.
 """
 x=np.asarray(v)
 if x.ndim!=2 or x.shape[1] not in (3,8) or x.dtype not in (np.float32,np.float64):
  raise ValueError('Expected float position or packed corner rows')
 if len(x)>=2**31 or not np.isfinite(x[:,:3]).all():raise ValueError('Invalid positions')
 if not x.flags.c_contiguous:x=np.ascontiguousarray(x)
 ids=np.empty(len(x),dtype=np.int32)
 out=np.empty((len(x),3),dtype=x.dtype)
 size=_normal_tools()[0](x.ctypes.data,len(x),x.shape[1],x.itemsize,out.ctypes.data,ids.ctypes.data)
 if size<0:raise ValueError('Cannot index positions')
 out.resize((size,3),refcheck=False)
 return out,ids

def smooth(v,angle=49,ids=None):
 """Angle-weighted normals in place on packed triangle rows.
 Nearby facets at a weld use a shared direction for the hard angle test.
 Supply the original exact position IDs when all welded points deform together.
 """
 if not len(v):return
 if (v.ndim!=2 or v.shape[1]!=8 or v.dtype!=np.float32 or len(v)%3 or
     len(v)>=2**31 or not v.flags.c_contiguous or not v.flags.writeable):
  raise ValueError('Expected contiguous, writable float32 triangle rows')
 if ids is None:ids=identify(v)[1]
 ids=np.asarray(ids)
 if ids.size!=len(v) or ids.dtype.kind not in 'iu' or ids.min()<0 or ids.max()>=len(v):raise ValueError('Invalid position IDs')
 ids=np.ascontiguousarray(ids,dtype=np.int32)
 if _normal_tools()[1](v.ctypes.data,len(v),int(ids.max())+1,ids.ctypes.data,np.cos(np.deg2rad(angle))):
  raise ValueError('Corner normal calculation failed')

@lru_cache(None)
def _apply():
 from ctypes import c_void_p as P,c_int as I,c_double as D
 fn=library().apply_displacement;fn.argtypes=[P,I,P,P,I,D];fn.restype=I
 return fn

def displace(v,d,ids,limit=.74):
 """Apply per-corner displacement to packed rows and set geometric normals in place.
 IDs must index equal positions with equal displacement. Triangles whose
 orientation changes too much share a simultaneous correction at each weld.
 Returns the number of correction passes. Use smooth afterwards if needed.
 """
 if not len(v):return 0
 if (v.ndim!=2 or v.shape[1]!=8 or v.dtype!=np.float32 or len(v)%3 or
     len(v)>=2**29 or not v.flags.c_contiguous or not v.flags.writeable):
  raise ValueError('Expected contiguous, writable float32 triangle rows')
 ids=np.asarray(ids)
 if ids.size!=len(v) or ids.dtype.kind not in 'iu' or ids.min()<0 or ids.max()>=len(v):raise ValueError('Invalid position IDs')
 ids=np.ascontiguousarray(ids,dtype=np.int32)
 d=np.ascontiguousarray(d,dtype=np.float64)
 if d.shape not in ((len(v),3),(len(v)//3,3,3)) or not np.isfinite(d).all() or not 0<limit<1:raise ValueError('Invalid displacement or threshold')
 count=_apply()(v.ctypes.data,len(v),d.ctypes.data,ids.ctypes.data,int(ids.max())+1,limit)
 if count<0:raise ValueError('Invalid or degenerate triangle during displacement')
 return count

def selftest():
 """Synthetic seams, coverage, narrow stock, folded displacement and normal parity."""
 def corners(positions,triangles):
  p=np.asarray(positions,dtype=np.float32)[triangles]
  n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  n/=np.linalg.norm(n,axis=1,keepdims=True)
  v=np.zeros((*p.shape[:2],8),dtype=np.float32)
  v[:,:,:3]=p;v[:,:,3:6]=n[:,None,:];v[:,:,6:]=p[:,:,:2]
  return v.reshape(-1,8)
 def area(v):
  p=v[:,:3].astype(float).reshape(-1,3,3)
  n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  assert np.all(np.einsum('ij,ij->i',n,v[::3,3:6])>0)
  return np.linalg.norm(n,axis=1).sum()*.5
 strip=corners([(x,y,0.) for x in range(6) for y in (0,.013)],
               [[i,i+2,i+3] if t==0 else [i,i+3,i+1] for i in range(0,10,2) for t in range(2)])
 fine=profiles(strip,.034,.179,ribbons=True)
 assert abs(area(strip)-area(fine))<1.e-7
 assert np.array_equal(fine[:,:2],fine[:,6:])
 u,i=identify(fine);assert np.array_equal(u[i],fine[:,:3])
 assert np.diff(np.sort(u[u[:,1]==0,0])).max()<.034001
 seam=corners([[0,0,0],[1,0,0],[1,1,0],[0,1,0]],[[0,1,2],[0,2,3]])
 seam[3:,6:]+=2
 for fn in (courses,profiles):
  v=fn(seam,.034,.111)
  q=v[v[:,0]==v[:,1]]
  left=q[q[:,6]<1.5];right=q[q[:,6]>1.5]
  assert len(left)>2 and np.array_equal(np.unique(left[:,0]),np.unique(right[:,0]))
  assert abs(area(v)-1)<1.e-6
  assert np.allclose(left[:,6],left[:,0]) and np.allclose(right[:,6]-2,right[:,0],atol=2.e-7)
 folded=corners([[0,0,0],[1,0,0],[1,1,0],[0,1,.24]],[[0,1,2],[0,2,3]])
 v=profiles(folded,.034,.171)
 assert abs(area(v)-area(folded))<1.e-6
 u,ids=identify(v[:,:3].astype(float))
 delta=np.zeros_like(u);delta[np.argmin(np.linalg.norm(u-[.51,.51,0],axis=1)),2]=.4
 assert displace(v,delta[ids],ids)>0
 untouched=v.copy()
 finish(untouched)
 smooth(v,ids=ids)
 assert np.allclose(v,untouched,rtol=0,atol=1.e-6)
 # Two facets of one handrail meet a bevel on opposite sides of the
 # 52-degree cutoff. Neither face may shed the bevel on just one diagonal.
 def corner_test(stock):
  h=stock*np.tan(np.deg2rad(11.))
  a=stock*np.tan(np.deg2rad(51.4))
  t=corners([[0,0,0],[stock,0,0],[0,stock,0],[-stock,0,h],[0,-stock,a]],
            [[0,1,2],[0,2,3],[0,4,1]])
  t[3:6,6:]+=1
  plain=t.copy();finish(plain,52)
  assert np.linalg.norm(plain[0,3:6]-plain[3,3:6])>.14
  result=t.copy();smooth(result,52)
  assert np.array_equal(result[0,3:6],result[3,3:6])
  assert np.array_equal(t[:,[0,1,2,6,7]],result[:,[0,1,2,6,7]])
  assert np.allclose(np.linalg.norm(result[:,3:6],axis=1),1,atol=1e-6)
  # Verify both sides of a square shoulder remain independent.
  square=corners([[0,0,0],[stock,0,0],[0,stock,0],[-stock,0,0],[0,0,stock]],
                 [[0,1,2],[0,2,3],[0,4,1]])
  for angle in (44,52):
   out=square.copy();smooth(out,angle)
   assert np.array_equal(out,square)
 for stock in (.003,.091,.429):corner_test(stock)
 print('Profile, ribbon, UV seam, displacement, bevel and smoothing checks passed')

if __name__=='__main__':selftest()
