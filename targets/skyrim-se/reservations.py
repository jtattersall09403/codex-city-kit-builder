"""Planning-only slots for separate Skyrim furniture and container records."""
from collections import Counter
from pathlib import Path
from itertools import product
import math, json, hashlib
import numpy as np

PROXIES={'StoneSeat':'seat','Strongbox':'strongbox'}
BAYS={'RimSmithBay':'smith','RimClothBay':'cloth'}
DOORS={'Leaf':'entry','Casement':'gallery','Hatch':'trap','WicketLeafL':'swing','WicketLeafR':'swing'}
# Same-cell swinging leaves: no load link and no interior. The placement is the open pose,
# its origin on the hinge line; the closed pose turns by the arc into the reveal, anticlockwise
# for the left hand and clockwise for the right.
SWING={'WicketLeafL':dict(hand='left',arc=90),'WicketLeafR':dict(hand='right',arc=90)}

def swing(piece,position,yaw):
 """Door metadata for a same-cell leaf placed open. Yaw in the reference's own convention."""
 rule=SWING[piece];turn=math.radians(rule['arc'])
 closed=math.remainder(yaw+(turn if rule['hand']=='left' else -turn),math.tau)
 return dict(load=False,sameCell=True,hand=rule['hand'],hinge=list(position),swingDegrees=rule['arc'],
  openYaw=yaw,closedYaw=closed,default='open',authoring='door record, open/close animation and navmesh door link downstream')
NO_MESH={'Land','Water',*PROXIES}
# The same actor envelope as the exterior route sweep. Animation fit is pending.
RADIUS=32/70
HEIGHT=128/70

def excluded(name):
 return any(name=='ARGGid'+piece or name.startswith('ARGGid'+piece+'_') for piece in PROXIES)

def bounds(points):
 return [np.min(points,axis=0).tolist(),np.max(points,axis=0).tolist()]

def identity(text,namespace='gideon'):
 """Keep authored slots separate across sites, with unchanged Gideon IDs."""
 if not isinstance(namespace,str) or not namespace.strip() or '/' in namespace or '\\' in namespace:
  raise ValueError('Expected a non-empty site key')
 return namespace+'/'+hashlib.sha256(text.encode()).hexdigest()[:16]

def generate(city,*,namespace='gideon',atlas=Path('atlas')):
 """Survey metres, CCW radians, front along local -Y. Preserve layout ordinals."""
 slots=Counter()
 result=[]
 proxy_bounds={}
 for i,(k,x,y,z,a,section,u,v,w) in enumerate(city['layout']):
  if k not in PROXIES and k not in BAYS:continue
  info=city['pieces'][k]
  sockets={label:pose for label,*pose in info['sockets']}
  c,s=math.cos(a),math.sin(a)
  basis=np.array([[c*u,-s*v,0],[s*u,c*v,0],[0,0,w]])
  def point(p):return (basis@p[:3]+[x,y,z]).tolist()
  def yaw(b):
   X,Y,_=basis@[math.sin(b),-math.cos(b),0]
   return math.atan2(X,-Y)
  def corners(box):
   lo,hi=box
   if not all(l<h for l,h in zip(lo,hi)):raise ValueError(('invalid reservation',k,box))
   return [point(p) for p in product(*zip(lo,hi))]
  if k in PROXIES:
   role=PROXIES[k]
   if k not in proxy_bounds:
    geo=np.memmap(Path(atlas)/'city0.bin',mode='r',dtype='<f4').reshape(-1,8)
    proxy_bounds[k]=bounds(np.concatenate([geo[j//32:j//32+n,:3] for _,j,n in info['0'] if n]))
   box=proxy_bounds[k]
   if k=='Strongbox':
    pos=[0,0,0,0]
    actor=[*sockets['approach'][:3],math.pi]
   else:
    # Recenter the seat marker on the furniture footprint. Keep the footing datum.
    mid=(box[0][1]+box[1][1])/2
    pos=[0,mid,0,0]
    actor=[0,box[0][1]-.62,0,math.pi]
   actor_box=[[actor[0]+sign*RADIUS/u,actor[1]+sign*RADIUS/v,actor[2]+h/w] for sign,h in [(-1,0),(1,HEIGHT)]]
  else:
   role=BAYS[k]
   pos=sockets['object-'+role];actor=sockets['actor-'+role]
   box=[sockets['object-'+which][:3] for which in ('min','max')]
   actor_box=[sockets['actor-'+which][:3] for which in ('min','max')]
  stub=section+'/'+role
  slots[stub]+=1
  slot=stub+'.'+str(slots[stub])
  ident=identity(slot,namespace)
  obj=corners(box);space=corners(actor_box)
  result.append(dict(slot=slot,id=ident,section=section,placement=i,piece=k,role=role,
                     sig='CONT' if k=='Strongbox' else 'FURN',proxy=k in PROXIES,
                     position=point(pos),yaw=yaw(pos[3]),actor=point(actor),actorYaw=yaw(actor[3]),
                     objectBounds=bounds(obj),actorBounds=bounds(space),objectCorners=obj,actorCorners=space,
                     units='metres',status='reserved',base=None,project_ref_id=None,
                     scope='Planning envelope. Select a separate game object and verify fit, animation and access.'))
 return result

def write(city,*,namespace='gideon'):
 rows=generate(city,namespace=namespace)
 Path('survey/reservations.json').write_text(json.dumps(rows,indent=1,allow_nan=False)+'\n')
 return rows

def world(row,origin,units,grid):
 """Apply the same section origin, scale and Skyrim yaw convention as draft refs."""
 def point(p):return (np.asarray(origin)+units*np.asarray(p)).round(4).tolist()
 def cell(p):return [math.floor(q/grid) for q in p[:2]]
 result={**row,'units':'game units','survey':row}
 for name in ('position','actor'):result[name]=point(row[name])
 for name in ('objectCorners','actorCorners','objectBounds','actorBounds'):
  result[name]=[point(p) for p in row[name]]
 result.update(yaw=-row['yaw'],actorYaw=-row['actorYaw'],cell=cell(result['position']),actorCell=cell(result['actor']))
 return result

if __name__=='__main__':
 rows=write(json.loads(Path('atlas/city.json').read_text()))
 print(len(rows),'unallocated slots',dict(Counter(r['role'] for r in rows)))
