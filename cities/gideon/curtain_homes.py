"""Occupied curtain runs from wallhomes.json. Call after every numbered house.

Door slots stay host/entry.1. Towers and gates are guards with 0.06 m of air.
Each run reserves its floor, porch strip and both exposed host ends.
curtain-walk.json roofs a rear service walk from a house back to the wall.
"""
import json,math
from pathlib import Path
import shapely as sh
from shapely.affinity import rotate,translate
from fabric import site_plan,around
import curtain_band

def guards(scene):
 # Packed tower collision is 5.64 m square. The gate passage is 9.6 by 6.14 m.
 out=[]
 for k,x,y,z,a,*_ in scene:
  size={'Belvedere':(5.76,5.76),'Bastion':(5.76,5.76),'Throat':(9.6,6.14)}.get(k)
  if size:out.append(translate(rotate(sh.box(-size[0]/2,-size[1]/2,size[0]/2,size[1]/2),a,origin=(0,0),use_radians=True),x,y))
 return out

def place(lib,at,scene,homes,reserve):
 specs=site_plan('wallhomes.json')
 if scene is None or not specs:return []
 towers=guards(scene)
 built,fits,rooms,report=curtain_band.install(lib,at,scene,specs,[list(g.exterior.coords)[:-1] for g in towers])
 if {h['name'] for h in built}&{h['name'] for h in homes}:raise ValueError('Duplicate household')
 closed=[]
 for fit in fits:
  x,y,z,a=fit['frame'];w,d=fit['width'],fit['depth']
  reserve(sh.Polygon(fit['footprint']),z-.15)
  # Stoop, gallery posts and a clear turn stand on the court level.
  porch=sh.Polygon([(x+u,y+v) for u,v in (around(s*w/2,t,a) for s,t in ((-1,-2.01),(1,-2.01),(1,0),(-1,0)))])
  reserve(porch.difference(sh.union_all(towers)),z-.15)
  closed.extend(sh.Polygon(r['outline']) for r in fit.get('returns',[]))
 homes.extend(built)
 Path('survey/wallhomes.json').write_text(json.dumps(dict(fits=fits,report=report,
  rooms=[r.room() for r in rooms]),indent=1,default=float))
 return closed

def shelter(lib,at,scene,homes):
 """Continuous lean-to cover over a back walk. The high ledger seats on the
 inner curtain face, 1.05 m inside the wall axis. Bays count from the local left."""
 specs=site_plan('curtain-walk.json')
 if scene is None or not specs:return []
 import numpy as np
 from backing import gallery
 faces=[]
 for k,x,y,z,a,n,sx,*_ in scene:
  if k!='Curtain':continue
  p=np.array([x,y])+around(0,1.05,a)
  faces.append(sh.LineString([p+around(s*3.2*sx,0,a) for s in (-1,1)]))
 edge=sh.union_all(faces);towers=sh.union_all(guards(scene))
 others={h['name']:h for h in homes if 'bays' in h}
 records=[]
 for spec in specs:
  h=others[spec['house']];x,y,z=h['centre'];a=h['yaw'];n,d=h['bays']
  i,j=spec['bays'];a0,a1=spec.get('inset',[.08,.08])
  if not 0<=i<j<=n or h['levels']<2:raise ValueError((h['name'],'check rear bays'))
  W=(j-i)*3.2-a0-a1
  origin=np.array([x,y])+around((i-n/2)*3.2+a0,1.6*d,a)
  across=np.array(around(1,0,a));up=np.array(around(0,1,a))
  def measure(X):
   p=origin+across*X;q=sh.LineString([p,p+up*9]).intersection(edge)
   if q.geom_type!='Point':raise ValueError((h['name'],X,'unseated'))
   return q.distance(sh.Point(p))
  depths=[measure(X) for X in (0,W)]
  back=[origin+across*X+up*t for X,t in zip((0,W),depths)]
  seam=sh.LineString(back)
  if max(seam.interpolate(t,normalized=True).distance(edge) for t in np.linspace(0,1,41))>.002:raise ValueError((h['name'],'bent curtain'))
  pg=sh.Polygon([origin,origin+across*W,*back[::-1]])
  if pg.intersects(towers):raise ValueError((h['name'],'tower'))
  for name,o in others.items():
   q=sh.Polygon([(o['centre'][0]+u,o['centre'][1]+v) for u,v in (around(s*1.6*o['bays'][0],t*1.6*o['bays'][1],o['yaw']) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)))])
   if name!=h['name'] and pg.intersection(q).area>.01:raise ValueError((h['name'],'conflict with',name))
  key=gallery(at(*origin,a,h['name'],z),W,*depths,spec['pitch'],False,lib)
  records.append(dict(key=key,**spec,origin=[*origin,z],yaw=a,coverage=pg.area,front=W,depths=depths,
   footprint=[list(c) for c in pg.exterior.coords][:-1],clearUnder=3.736-.087-.33))
 Path('survey/curtain-walk.json').write_text(json.dumps(records,indent=1,default=float))
 print('Curtain walk roofs',len(records),'cover m2',round(sum(r['coverage'] for r in records),2),flush=True)
 return records
