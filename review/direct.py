"""Prove strong connectivity inside each individual corridor, excluding remote detours."""
from pathlib import Path
import math,json,numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
def paths(site):
 for h in site['homes']:
  for i,(x,y,z,a) in enumerate(h.get('galleries',[])):
   def on(u,d=.94):return [x+u*math.cos(a)+d*math.sin(a),y+u*math.sin(a)-d*math.cos(a),z+.037]
   yield h['name']+' gallery '+str(i),on(-.537),on(.537)
 for name,line in {**site['roads'],**json.load(open('survey/walks.json'))}.items():
  for j,(p,q) in enumerate(zip(line,line[1:])):
   yield f'{name} / {j+1}',p,q
 for j,(y,L) in enumerate([(16,17),(-.51,22),(-17,13),(-33,18)]):
  line=[[-85.38,y,2.61],[-88.307,y,2.61],[-91.987,y,1.015],[-91.987-L+.61,y,1.02]]
  for k,(p,q) in enumerate(zip(line,line[1:])):
   yield f'Pier {j+1} / {k+1}',p,q
 for b in json.load(open('survey/fleet.json')):
  if 'landing' in b:
   x,y,z=b['landing'];a=b['yaw']-math.pi/2
   yield b['name'],[x-4.343*math.cos(a),y-4.343*math.sin(a),2.622],[x-.875*math.cos(a),y-.875*math.sin(a),.462]
  if 'boarding' in b:
   x,y,z=b['boarding'];y1={'coaster':-.51,'lighter':-17,'visiting twin canoe':16}[b['type']]
   yield b['name'],[x,y1,1.02],[x,y,z]
def segments(walks):
 for name,line in walks.items():
  for i,(a,b) in enumerate(zip(line,line[1:]),1):
   yield f'{name} / {i}',a,b

def run(site,tag,tree,v,adj,*,walks=None):
 results={}
 for name,p,q in (paths(site) if walks is None else segments(walks)):
  t=np.linspace(p,q,1+max(2,math.ceil(math.dist(p,q)/.19)))
  if walks is None:t=t[(t[:,0]>-309)&(t[:,0]<288)&(t[:,1]>-341)&(t[:,1]<256)]
  if len(t)<2:raise ValueError('off map '+name)
  nearest,ix=tree.query(t)
  # Restrict each graph to a 1.15 m band around this segment, including height.
  ids=np.unique(np.concatenate(tree.query_ball_point(t[::2],1.17)).astype('i'))
  continuous=False;missed=[];closest=nearest
  if len(ids):
   count,parts=connected_components(adj[ids,:][:,ids],directed=True,connection='strong')
   # The strongest component has to include a reachable position at both ends.
   _,endpoints=cKDTree(v[ids]).query(t[[0,-1]])
   focus=parts[endpoints[0]]
   closest,_=cKDTree(v[ids[parts==focus]]).query(t)
   continuous=bool(focus==parts[endpoints[1]] and closest.max()<(.38 if " gallery " in name else .68))
  bad=np.flatnonzero(closest>=.68)
  r=dict(continuous=continuous,stations=len(t),spans=len(ids),worstOffset=round(float(max(closest)),3),worstPoint=t[np.argmax(closest)].round(3).tolist(),uncovered=len(bad))
  results[name]=r
 print(tag,len(results),'local segments',[(k,v['worstPoint'],v['worstOffset']) for k,v in results.items() if not v['continuous']],flush=True)
 Path('Review/direct-'+tag+'.json').write_text(json.dumps(results,indent=1))
