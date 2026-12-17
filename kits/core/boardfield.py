"""Jointed timber panels in metres. U crosses boards, V follows fibres."""
from math import sin,cos,ceil,isfinite
from itertools import pairwise

def _guides(f,m):
 # Confine rounded highlights to the eased shoulders. On each face
 # follow the displaced plane, retaining a little of the welded normal
 # at the arrises. Use original welded coordinates even in rotated bays.
 if not hasattr(f,'panel_guides'):
  import numpy as np
  all_panels=f.panel_guides={}
  def apply(material,before,v):
   if material not in all_panels:return
   from tooling import identify
   faces,types=zip(*all_panels[material])
   xyz=np.concatenate(faces).astype('f')
   pts,ids=identify(np.vstack((xyz,before.reshape(-1,3))).astype('f'))
   table=np.zeros(len(pts),dtype=np.uint8)
   # The trough and shoulders share points. A broad triangle is
   # bounded by shoulders only. A bevel includes at least one trough.
   np.maximum.at(table,ids[:len(xyz)],np.repeat(types,4))
   mask=table[ids[len(xyz):]].reshape(-1,3).min(1)
   keep=mask!=0
   block=v.reshape(-1,3,8)
   p=block[keep,:,:3].astype(float)
   geom=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
   geom/=np.maximum(np.linalg.norm(geom,axis=1,keepdims=True),1e-12)
   plane=np.where(mask[keep]==2,.917,.58)[:,None,None]
   n=plane*geom[:,None,:]+(1-plane)*block[keep,:,3:6]
   block[keep,:,3:6]=n/np.linalg.norm(n,axis=2,keepdims=True)
  vars(f).setdefault('normal_guides',[]).append(apply)
 return f.panel_guides.setdefault(m,[])

def panel(f,m,x,y,z,w,d,h,shift,lining):
 # Use local coordinates for each joint. The shoulders flank each trench, but one
 # continuous core carries the field. Joist stations are local offsets
 # along X from the centre, never guessed from the size of the host.
 screen=isinstance(lining,str) and lining=='screen'
 if screen:
  W,L,t=w,h,d
  pitch=max(2,ceil(h/1.07))
  stations=[(i/pitch-.5)*L for i in range(1,pitch)]
  def xyz(u,v,c):return x+u,y-c,z+v
 else:
  W,L,t=d,w,h
  if isinstance(lining,str):raise ValueError('Unknown timber facing')
  stations=list(lining)
  if not stations:raise ValueError('A soffit needs joist stations')
  def xyz(u,v,c):return x+v,y+u,z-c
 if W<.55 or L<.7 or t<.044 or not all(isfinite(v)for v in stations):
  raise ValueError('Invalid board bed')
 rows=[-L/2,*stations,L/2]
 if min(v-u for u,v in pairwise(rows))<.12:raise ValueError('Uneven joist stations')
 phase=shift[0]*6.283
 count=max(2,round(W/.253))
 cuts=[-W/2]+[-W/2+W*(i+.082*sin(phase+i*4.015))/count for i in range(1,count)]+[W/2]
 last=len(rows)-1
 def joint(i,j):
  u,v=cuts[i],rows[j]
  if i in (0,count) or j in (0,last):return u,v,t/2
  return u+.00092*sin(i*7.11+v*4.14+phase),v,t/2-(.00445+.00121*cos(i*6.81+v*3.912))
 def strip(i,j):
  l,r=joint(i,j),joint(i+1,j)
  def shoulder(point,s):
   u,v,_=point
   q=phase+i*1.97+v*4.415+s*.73
   rise=0 if j in (0,last) else .00066*cos(3.37*i+phase)+.00059*sin(q)
   return u+s*(.0103+.00236*sin(q)),v,t/2+rise
  return l,shoulder(l,1),shoulder(r,-1),r
 def point(p,side):return xyz(p[0],p[1],p[2]*side if side>0 or screen else -t/2)
 targets=_guides(f,m)
 for i in range(count):
  prev=strip(i,0)
  piece=start=0
  for j in range(1,last+1):
   nxt=strip(i,j)
   U=(shift[0]+.391*i+.113*piece)%1
   V=(shift[1]+.6273*i+.417*piece)%1
   for side in (1,-1):
    for k in range(3):
     if side<0 and not screen:
      # One backing quad per board span. The unlit side needs no grooves.
      if k:continue
      seq=[prev[0],prev[-1],nxt[-1],nxt[0]]
     else:seq=[prev[k],prev[k+1],nxt[k+1],nxt[k]]
     seq=seq[::side]
     f.face(m,[point(p,side) for p in seq],(U,V),[(u,v) for u,v,_ in seq])
     if screen or side==1:targets.append((f.faces[m][-1][0],2 if k==1 else 1))
   # End cuts fall inside the joist width. Shift grain only there.
   if not screen and j<last-1 and rows[j]-rows[start]>2.4+.51*sin(i*5.41+j):
    piece+=1;start=j
   prev=nxt
  for j,direction in ((0,1),(last,-1)):
   seq=strip(i,j)[::direction]
   bot=[point(p,-1)for p in seq]
   top=[point(p,1)for p in seq]
   if screen:
    for k in range(3):f.face(m,[top[k+1],top[k],bot[k],bot[k+1]],shift)
   else:
    f.face(m,[top[1],top[0],bot[0]],shift)
    f.face(m,[top[2],top[1],bot[0],bot[-1]],shift)
    f.face(m,[top[3],top[2],bot[-1]],shift)
 for i,direction in ((count,1),(0,-1)):
  for p,q in pairwise([joint(i,j)for j in range(last+1)][::direction]):
   f.face(m,[point(q,1),point(p,1),point(p,-1),point(q,-1)],shift)
