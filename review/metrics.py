"""Inspect real placement-space collision volumes and road grades. Dimensions are metres."""
from pathlib import Path
from collections import Counter
from math import *
import numpy as np,json,shapely as sh,csv
from scipy.ndimage import map_coordinates
from land import plan,loc,x0,y1
root=Path('Review')
city=json.load(open('atlas/city.json'));site=json.load(open('survey/district.json'))
heights=np.load('survey/height.npy')
r=32/70;h=128/70;climb=32/70
planes=[];bounds=[];ids=[];foot=[];head=[]
for i,(k,x,y,z,a,g,u,v,w) in enumerate(city['layout']):
 for j,box in enumerate(city['pieces'][k]['hulls']):
  cx,cy,cz,W,D,H=box[:6]
  R=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])@np.diag([u,v,w])
  verts=np.array([[p*W/2,q*D/2,s*H/2] for p in (-1,1) for q in (-1,1) for s in (-1,1)])
  corners=(verts@np.array(box[6:]).reshape(3,3).T+[cx,cy,cz])@R.T+[x,y,z]
  # Exact top plane of a sloped slab, evaluated at each sample below.
  # AABB height at the uphill end is not the height under a walker.
  if k.startswith("Lane"):
   c=R@[cx,cy,cz]+[x,y,z]
   plane=R@np.array(box[6:]).reshape(3,3)
   top=c+.5*H*plane[:,2]
   normal=np.cross(plane[:,0],plane[:,1])
   assert normal[2]>.5
   grad=-normal[:2]/normal[2]
   planes.append([*grad,top[2]-top[:2]@grad])
  else:planes.append([0,0,corners[:,2].max()])
  bounds.append(sh.MultiPoint(corners[:,:2]).convex_hull);ids.append((k,g,i,j));foot.append(corners[:,2].min());head.append(corners[:,2].max())
tree=sh.STRtree(bounds);head=np.array(head);foot=np.array(foot)
planes=np.asarray(planes)
def surface_top(points,indices,radius=0):
 g=planes[indices,:2]
 # Upper bound over the actor footprint. Clip to the actual extreme of the slab.
 return np.minimum(head[indices],np.sum(points[:,:2]*g,axis=1)+planes[indices,2]+radius*np.linalg.norm(g,axis=1))
def conflicts(t,ignore=None):
 hits=tree.query(sh.points(t[:,:2]),predicate='dwithin',distance=r)
 p,b=hits
 overlapping=(t[p,2]+h>foot[b]+.002)&(t[p,2]+climb<surface_top(t[p],b,r)-.002)
 return sorted(set((ids[n][0],ids[n][1]) for n in b[overlapping] if not (ids[n][0]=='Leaf' and ids[n][1]==ignore)))
def route(points):
 out=[]
 for a,b in zip(points,points[1:]):out.extend(np.linspace(a,b,max(2,ceil(dist(a,b)/.08))))
 return np.array(out)
def test(name,t,ignore=None):
 actual=map_coordinates(heights,[(y1-t[:,1])*2,(t[:,0]-x0)*2],order=1,mode='nearest')
 above=actual-t[:,2]
 ob=conflicts(t,ignore)
 return [name,len(t),round(float(above.max()),3),round(float(-above.min()),3),len(ob),' | '.join(str(k)+'@'+g for k,g in ob)]
def write(name,results):
 with open(root/name,'w') as f:
  wr=csv.writer(f);wr.writerow(['name','samples','terrainAboveMax','terrainBelowMax','collisionGroups','obstructions']);wr.writerows(results)
 print(name,len(results),'collisions',sum(bool(row[4]) for row in results),'terrain intrusions',sum(row[2]>.15 for row in results))
roads=[test(k,route(line)) for k,line in site['roads'].items()]
write('routes.csv',roads)
doors=[]
for home in site['homes']:
 for x,y,z,a in home['doors']:
  doors.append(test(home['name'],route([[x+l*sin(a),y-l*cos(a),z] for l in (.62,2.25)]),home['name'] if not home['name'].startswith('Reed') else 'Saxhleel'))
write('doors.csv',doors)
import register
metrics=dict(mapPins={k:loc(p) for k,p in plan['pins'].items()},anchors={'Gideon':(0,0),'Giovesse':register.place(104,34,'Giovesse'),'SouthWatch':register.place(139.21875,-171.5647,'Watch')},levels={},buildings=len(site['homes']),proxies=len(ids),agent=[r,h],placements=len(city['layout']))
for l in [0,1]:
 stream=np.memmap(f'atlas/city{l}.bin',mode='r',dtype='<f4').reshape(-1,8)
 assert np.isfinite(stream).all()
 assert np.allclose(np.linalg.norm(stream[:,3:6],axis=1),1,atol=.0003)
 counts=Counter(row[0] for row in city['layout'])
 metrics['levels'][str(l)]={'tris':sum(g[2]//3*counts[k] for k,info in city['pieces'].items() for g in info[str(l)]),'submissions':sum(counts[k]*len(info[str(l)]) for k,info in city['pieces'].items()),'libraryBytes':stream.nbytes}
report=Path('Review/measurements.json');report.write_text(json.dumps(metrics,indent=2));print(metrics)
