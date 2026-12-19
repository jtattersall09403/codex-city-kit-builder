"""Which pieces keep their master cut in a NEAR render. Pure numpy, so it is tested without Blender."""
import math
import numpy as np

def near_pieces(layout,pieces,far,eyes,near):
 """Keys of pieces placed within `near` metres of any lens or target, measured in plan from each point to
 the placed (scaled, rotated) footprint of the far cut. A piece with no far cut always keeps its master.
 `far` is the level-1 vertex stream (rows of 8 floats), `eyes` an (n, 2) array of lens and target points."""
 eyes=np.asarray(eyes,float).reshape(-1,2);local=set();boxes={}
 for k,x,y,z,a,g,sx,sy,sz in layout:
  if k in local:continue
  cut=pieces[k]['1']
  if not cut:local.add(k);continue
  if k not in boxes:
   q=np.concatenate([far[i//32:i//32+n,:2] for m,i,n in cut]);boxes[k]=q.min(0),q.max(0)
  # Distance from each lens and target to the placed footprint of the far cut.
  c,t=math.cos(a),math.sin(a);d=eyes-(x,y);q=np.stack([d[:,0]*c+d[:,1]*t,d[:,1]*c-d[:,0]*t],1)
  lo,hi=np.sort(np.array(boxes[k])*(sx,sy),0)
  if np.linalg.norm(q-q.clip(lo,hi),axis=1).min()<near:local.add(k)
 return local
