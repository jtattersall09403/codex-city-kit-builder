"""Planning-only slots for separate Skyrim furniture and container records."""
from collections import Counter
from pathlib import Path
from itertools import product
import math, json, hashlib
import numpy as np

PROXIES={'StoneSeat':'seat','Strongbox':'strongbox'}
BAYS={'RimSmithBay':'smith','RimClothBay':'cloth'}
DOORS={'Leaf':'entry','Casement':'gallery','Hatch':'trap'}
# Same-cell swinging leaves: no load link and no interior. A leaf is one when it is placed on
# another piece's 'swing' socket; swings() reads hand and arc from that frame. Callers that
# know only a piece name see the leaves the bundled kit hangs this way.
DOORS.update(dict.fromkeys(('WicketLeafL','WicketLeafR'),'swing'))

def swings(city,*,tol=1e-3):
 """Swing door terms of each leaf hung on a frame, by layout index.

 A frame piece marks each hinge with a 'swing' socket at the leaf's open pose, its leaf
 running along local -Y. The leaf closes across the opening towards the frame's other
 'swing' (or 'strike') sockets: anticlockwise for the left hand, clockwise for the right,
 through the angle between the open leaf and that target, in whole degrees.
 """
 layout=city['layout'];pieces=city.get('pieces',{})  # a layout without pieces hangs no leaf
 frames={k for k,p in pieces.items() if any(q[0]=='swing' for q in p.get('sockets',()))}
 if not frames:return {}
 near={}
 for i,(k,x,y,*_) in enumerate(layout):near.setdefault((round(x,2),round(y,2)),[]).append(i)
 out={}
 for i,(k,x,y,z,a,section,u,v,w) in enumerate(layout):
  if k not in frames:continue
  c,s=math.cos(a),math.sin(a);basis=np.array([[c*u,-s*v,0],[s*u,c*v,0],[0,0,w]])
  marks=[(label,basis@q[:3]+[x,y,z],a+q[3]) for label,*q in pieces[k]['sockets'] if label in ('swing','strike')]
  for label,h,yaw in marks:
   if label!='swing':continue
   hung=[j for dx in (-.01,0,.01) for dy in (-.01,0,.01) for j in near.get((round(h[0]+dx,2),round(h[1]+dy,2)),())
         if j!=i and layout[j][5]==section and math.dist(layout[j][1:4],h)<tol
         and abs(math.remainder(layout[j][4]-yaw,math.tau))<1e-4 and layout[j][0] not in frames]
   others=[q for _,q,_ in marks if math.dist(q,h)>tol]
   if not others:raise ValueError(('swing socket with no opening to close across',k,i))
   t=np.mean(others,axis=0)[:2]-h[:2];d=(math.sin(yaw),-math.cos(yaw))
   cross=d[0]*t[1]-d[1]*t[0]
   rule=dict(hand='left' if cross>0 else 'right',arc=round(math.degrees(math.atan2(abs(cross),d[0]*t[0]+d[1]*t[1]))))
   for j in dict.fromkeys(hung):
    if j in out:raise ValueError(('leaf on two swing sockets',layout[j][0],j))
    out[j]=rule
 return out

def door_roles(city):
 """DOORS with every piece the city hangs on a 'swing' socket."""
 return {**DOORS,**{city['layout'][j][0]:'swing' for j in swings(city)}}

def swing(rule,position,yaw):
 """Door metadata for a same-cell leaf placed open, from its swings() terms. Yaw in the reference's own convention."""
 turn=math.radians(rule['arc'])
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
