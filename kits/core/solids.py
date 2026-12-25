"""Conservative same-mesh burial tests on packed, opaque static geometry.

Call exterior(mesh) once after all deformation and normal processing and before
writing LOD0. Each input value must be a packed Nx8 triangle array. Re-run the
test per altered mesh. Never cull across movable references or variants.
Preserve original source for regeneration, future cuts and visual inspection.
"""
import ctypes as c
from functools import lru_cache
from pathlib import Path
import subprocess,tempfile
import numpy as np

from relief import STAINS
OPAQUE=frozenset(STAINS)|frozenset('ashlar basalt brick bronze gilt cedar clay damp dreslime dresochre drift earth endgrain fired flags freestone iron oak ochre oldstone patina plaster setts smoked splash umber wash wet worn'.split())

@lru_cache(None)
def kernel():
 with tempfile.TemporaryDirectory() as td:
  dest=Path(td)/'buried.so'
  subprocess.run(['g++','-std=c++17','-shared','-fPIC','-O3',str(Path(__file__).with_name('buried.cpp')),'-o',str(dest)],check=True)
  fn=c.CDLL(str(dest)).buried
  fn.argtypes=[c.c_void_p,c.c_int,c.c_void_p,c.c_double,c.c_void_p,c.c_void_p]
  fn.restype=c.c_int
 return fn

def cover(p,opaque=None,margin=.00025):
 """Indices of covering components, or -1 if the triangle must be retained.
 Per-call statistics count shells, shell triangles, box candidates,
 separated candidates, and wholly buried triangles. Margin in metres.
 """
 p=np.ascontiguousarray(p,dtype=np.float32)
 if (p.shape!=(len(p),3,3) or len(p)>=2**29 or not np.isfinite(p).all()
     or not np.isfinite(margin) or margin<.00001):raise ValueError('Invalid input geometry or clearance')
 if opaque is None:opaque=np.ones(len(p),dtype=np.uint8)
 opaque=np.ascontiguousarray(opaque,dtype=np.uint8)
 if opaque.shape!=(len(p),):raise ValueError('Wrong opacity flags')
 out=np.full(len(p),-1,np.int32);stats=np.zeros(5,dtype=np.int64)
 if kernel()(p.ctypes.data,len(p),opaque.ctypes.data,margin,out.ctypes.data,stats.ctypes.data):
  raise ValueError('Cover query failed')
 return out,stats

def exterior(mesh,*,margin=.00025,opaque=OPAQUE,audit=None):
 """Return retained triangle rows in original material and triangle order.

 Only allowlisted opaque materials can form a covering shell. Each candidate
 needs a fully paired, consistently oriented, positive-volume component.
 Its bounds must enclose the entire candidate. Vertex-plane and separating
 axis tests exclude any contact within margin before two interior winding
 queries. Open, non-manifold, mixed-translucency or ambiguous occluders keep
 their neighbours. The premise is that views start outside opaque solids.
 """
 if not mesh:return {}
 spans={};n=0
 for mat,v in mesh.items():
  if v.ndim!=2 or v.shape[1]!=8 or len(v)%3 or v.dtype!=np.float32:raise ValueError(('Invalid triangle group',mat))
  start=n;n+=len(v)//3;spans[mat]=slice(start,n)
 xyz=np.empty((n,3,3),np.float32);enabled=np.empty(n,np.uint8)
 for mat,sl in spans.items():
  xyz[sl]=mesh[mat][:,:3].reshape(-1,3,3);enabled[sl]=mat in opaque
 cover_ids,stats=cover(xyz,enabled,margin)
 del xyz
 if audit is not None:
  audit.update(dict(zip(('shells','shellFaces','candidates','separated','buried'),map(int,stats))))
  audit.update(faces=n,margin=margin,perMaterial={m:int(np.sum(cover_ids[sl]>=0)) for m,sl in spans.items()})
 result={}
 for mat,sl in spans.items():
  keep=cover_ids[sl]<0
  if keep.any():
   v=mesh[mat];result[mat]=v if keep.all() else v.reshape(-1,3,8)[keep].reshape(-1,8)
 return result
