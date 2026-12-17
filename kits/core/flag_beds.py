"""Near, horizontal flags. Recess the worn beds while retaining the cut edges."""
from math import ceil,sin,cos
import numpy as np

def nosing(f,points):
 # A 6 mm perimeter chamfer must not shade the entire walking field.
 # Apply only to the cap triangles that share a registered crown.
 if not hasattr(f,'broad_flags'):
  targets=f.broad_flags=[]
  def apply(material,before,v):
   if material!='flags':return
   from tooling import identify
   pts,axes=zip(*targets)
   xyz=np.concatenate(pts).astype('f')
   normal=np.repeat(np.array(axes),list(map(len,pts)),axis=0)
   pos,ids=identify(np.vstack((xyz,before.reshape(-1,3))).astype('f'))
   table=np.zeros_like(pos);table[ids[:len(xyz)]]=normal
   target=table[ids[len(xyz):]]
   # Limit the blend to the registered top, so no shoulder or flank
   # inherits a floor normal. Every cap triangle has three named corners.
   active=np.repeat(np.all(np.any(target,axis=1).reshape(-1,3),axis=1),3)
   n=.61*target[active]+.39*v[active,3:6]
   v[active,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
  vars(f).setdefault('normal_guides',[]).append(apply)
 f.broad_flags.append((np.asarray(points)@f.R.T+f.org,f.R[:,2]))

def field(f,outline,z,shift,*,max_recess=None):
 # Under shallow inlay, scale the whole worn section so the mortar
 # stays seated. 8.2 mm bounds the deepest cut before final tooling.
 if max_recess is not None and not (np.isfinite(max_recess) and max_recess>=0):
  raise ValueError('Bad paving allowance')
 wear=1. if max_recess is None else min(1.,max_recess/.0082)
 # Native flags have seven beds across the two metre repeat. Recess
 # every second or third bed under use. Leave minor joints on the map.
 (x0,y0),_,(x1,y1),_=outline
 width,depth=x1-x0,y1-y0
 dx=min(.13*width,.074+.009*depth)
 dy=min(.13*depth,.074+.009*width)
 a,b=x0+dx,x1-dx
 c,d=y0+dy,y1-dy
 step=2/7
 j=ceil((c+.102+shift[1]*2)/step)
 phase=x0*2.05+y1*1.68+z*7.2
 lines=[]
 while j*step<d-.102+shift[1]*2:
  lines.append(j*step-shift[1]*2)
  j+=2+int(sin(j*6.94+phase)>.31)
 n=max(2,round((b-a)/2.071))
 xs=[a]+[a+(b-a)*(i+.15*sin(5*i+phase))/n for i in range(1,n)]+[b]
 # Shift charts by whole stones at selected bed troughs. At both
 # returns let the offset fall back to zero before the common edge.
 charts=[0]
 for i,y in enumerate(lines[:-1]):
  choices=[k for k in (-1,0,1) if k!=charts[-1] and (k or i+2<len(lines))]
  charts.append(choices[int(sin(phase+y*4.56)>0)%len(choices)])
 charts.append(0)
 def emit(p,offset=0):
  # V remains calibrated to the physical bed. Vary the head spacing
  # gently across long runs. The small U drift dies at the arris.
  def drift(u,v):
   taper=min(1.,(u-x0)/2.,(x1-u)/2.,(v-y0)/2.,(y1-v)/2.)
   run=min(1.,(u-a)/2.79,(b-u)/2.79)
   return u+.4*offset*run+taper*(.036*sin(u*1.41+v*.45+phase)+.021*cos(.89*v-u*.46)),v
  f.face('flags',p,shift,uv=[drift(u,v) for u,v,_ in p])
 def bridge(top,bottom,offset):
  for i in range(1,len(top)):
   a,b=bottom[i-1:i+1];c,d=top[i-1:i+1]
   if a!=c:emit([a,d,c],offset)
   if b!=d:emit([a,b,d],offset)
 def skin(x,y,side):
  t=13*x+phase-8*y
  bend=.003*sin(t)+.0012*cos(21*x-13*y)
  if not side:return x,y,z-wear*(.0054+bend*.66)
  loss=.00094+.00076*sin(36*x+17*y+phase)+.00042*cos(8*x-y*18+side)
  return x,y+side*(.015+bend),z-wear*loss
 outer=[(*p,z) for p in outline]
 lower=[(x,c,z) for x in xs]
 upper=[(x,d,z) for x in xs]
 rows=[lower]
 for y in lines:
  for side in (-1,0,1):
   rows.append([(a,y,z),*[skin(x,y,side) for x in xs[1:-1]],(b,y,z)])
 rows.append(upper)
 for i,(low,high) in enumerate(zip(rows,rows[1:])):bridge(high,low,charts[(i+1)//3])
 # The whole original perimeter remains untouched. Fan the return
 # towards the nearer endpoint of each side of the original cap.
 sides=[lower,[(b,y,z) for y in [c,*lines,d]],upper[::-1],[(a,y,z) for y in [d,*lines[::-1],c]]]
 for i,edge in enumerate(sides):
  p,q=outer[i],outer[(i+1)%4]
  k=len(edge)//2
  emit([p,q,edge[k]])
  for j,(u,v) in enumerate(zip(edge,edge[1:])):emit([v,u,p if j<k else q])
 nosing(f,[*outer,*[v for row in rows for v in row]])
