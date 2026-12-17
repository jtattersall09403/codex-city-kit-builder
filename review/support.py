"""Sample the top surfaces of real oriented collision and LAND along traversable strips."""
from metrics import *
def sweep(name,points):
 t=route(points)
 delta=t[1:,:2]-t[:-1,:2]
 lengths=np.linalg.norm(delta,axis=1);ok=lengths>.00001
 u=delta[ok]/lengths[ok,None];left=np.column_stack([-u[:,1],u[:,0]])
 lanes=[]
 for off in (-.52,0,.52):
  a=t[:-1][ok].copy();a[:,:2]+=off*left
  ground=map_coordinates(heights,[(y1-a[:,1])*2,(a[:,0]-x0)*2],order=1,mode='nearest')
  floor=np.minimum(ground,a[:,2]+climb)
  p,b=tree.query(sh.points(a[:,:2]),predicate='dwithin',distance=.001)
  top=surface_top(a[p],b)
  nearby=top<=a[p,2]+climb
  np.maximum.at(floor,p[nearby],top[nearby])
  gaps=a[:,2]-floor
  jumps=abs(np.diff(floor))
  bad=np.flatnonzero((gaps>.21)|(ground>a[:,2]+climb))
  collision=conflicts(a)
  lanes.append(dict(offset=off,high=round(float(-gaps.min()),3),low=round(float(gaps.max()),3),maxStep=round(float(jumps.max()),3),uncovered=len(bad),samples=len(a),first=a[bad[0]].round(3).tolist() if len(bad) else None,blocked=collision))
 return lanes
def run():
 lines={**site['roads'],**json.load(open('survey/walks.json'))}
 for i,(y,L) in enumerate([(16,17),(-.51,22),(-17,13),(-33,18)]):
  lines['Pier '+str(i+1)]=[[-85,y,2.61],[-88.307,y,2.61],[-91.987,y,1.015],[-91.987-L+.61,y,1.02]]
 results={k:sweep(k,v) for k,v in lines.items()}
 Path('Review/support.json').write_text(json.dumps(results,indent=1))
 for k,lanes in results.items():
  if any(v['blocked'] or v['maxStep']>climb or v['uncovered'] for v in lanes):
   print(k,[(v['offset'],v['maxStep'],v['first'],v['blocked']) for v in lanes if v['blocked'] or v['maxStep']>climb or v['uncovered']])
if __name__=='__main__':run()
