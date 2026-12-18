"""Compile residential rooms directly from an independent settlement.

python src/housing.py plans/madderbank.json NewRooms --walk
python src/housing.py --regression OtherRooms --walk
python src/clearance.py NewRooms OtherRooms --strict --out clear.json

Widths start at two bays. A standing hatch in a single-depth terrace uses
three bays. A second work area for alchemy or dining needs at least three
bays by two. Service names select a work board, dyer's masonry, warp rails,
a trader's counter, the wash facilities and spare furniture volumes.
Run the actual walk and clearance trials after changing the design.
--walk checks both empty geometry streams. Review/occupied.json records a
second collision trial with the reserved non-actor volumes filled together.
These are planning checks only. Test the actual activated objects in the game.
The shell is local to the plot floor. Actual placed wall panels determine every
opening, even on a reversed run. Party walls with no exterior panel are blind.
The settlement input supplies names only as keys. Neither the dimensions nor the
programme depend on a named location. Dimensions in metres, positive Z up.
"""
import argparse, json, math, re, hashlib
from collections import defaultdict
from pathlib import Path
import numpy as np
from fabric import frame, around
import homestead as kit
import roomkit
from roomkit import check


H=kit.H
PITCH=3.2

def recover(rows,host,plot):
 """Measure the four runs counterclockwise, in wall panel coordinates."""
 n,d=plot['bays'];levels=plot['levels']
 check(n>=2 and d in (1,2,3) and levels>=1,host,'expected two or more bays and one to three bays deep')
 A=math.radians(plot['yawDegrees'])
 def local(p):
  return (np.asarray(p[:3])-plot['centre'])@frame(A)
 widths=[n,d,n,d];walls=[[['S']*w for w in widths] for _ in range(levels)]
 materials=[None]*levels;seen=set();ends=[];flue=None
 for r in rows:
  if r[5]!=host:continue
  piece=r[0];x,y,z=local(r[1:])
  if piece=='Chimney':
   check(flue is None,host,'multiple flues')
   flue=[x,y]
  if piece in ('Leaf','Casement'):
   check(abs(math.cos(r[4]-A)-1)<1e-8 and np.allclose(r[6:],[1,1,1]),host,'leaf orientation or scale')
   ends.append([piece,x,y,z,math.pi])
  wall=re.fullmatch(r'([A-Za-z]+?)(light|entry|solid)B?',piece)
  if not wall:continue
  mat,kind=wall.groups()
  quarter=(r[4]-A)*2/math.pi
  face=round(quarter)%4
  u,v=around(x,y,-face*math.pi/2)
  w=widths[face];i=u/PITCH+(w-1)*.5;k=z/H
  check(max(abs(t-round(t)) for t in [quarter,k,i])<1e-5 and
        abs(v+widths[(face+1)%4]*1.6)<1e-5 and np.allclose(r[6:],[1,1,1]),
        host,'wall off grid',piece)
  i,k=round(i),round(k)
  check(0<=i<w and 0<=k<levels and (face,k,i) not in seen,host,'wall overlap or outside envelope')
  seen.add((face,k,i))
  # A party gable may be exposed brick above its lower neighbour.
  if face==0:materials[k]=mat
  walls[k][face][i]={'light':'W','solid':'S','entry':'C' if k else 'D'}[kind]
 check(all(materials) and all((face,k,i) in seen for face in (0,2) for k in range(levels) for i in range(n)),host,'incomplete frontage')
 check(sum(w[0].count('D') for w in walls)==1,host,'one entrance required')
 service=plot['service']
 return dict(walls=[[''.join(w) for w in level] for level in walls],style=materials,
             trade=service,flue=flue,rank=2 if service.startswith('trader-') else 1,
             paving='damp' if service=='dyer' else 'clay' if service in ('weaver','trader-apothecary') else 'flags',
             leaves=ends,**({'wing':plot['wing']} if 'wing' in plot else {}))

class Dwelling(kit.House):
 """Parametric shell and furniture clearances. Trades use the free end bay."""
 def __init__(self,host,spec):
  # Geometry is shared with the household wall, deck, and stair operators.
  super().__init__(host.replace('/','__'),spec)
  self.name=host
  self.parts=[]
  waiting=[[(i-(self.n-1)*.5)*PITCH,-self.D+.103,k*H,math.pi] for k,level in enumerate(spec['walls']) for i,c in enumerate(level[0]) if c=='C']
  self.checks.pop('gallery',None)
  self.views.pop('Hearth',None)
  if spec['flue'] and self.hearthY is not None:
   self.views['Hearth']=[[-self.W+2.55,min(self.hearthY+.7,self.stairy-.818),1.563],[-self.W+.413,self.hearthY,1.313],19]
  for piece,x,y,z,a in spec['leaves']:
   if piece=='Leaf':
    check(np.allclose(self.entry,[x,y,z,a],atol=.0001),host,'entrance disagrees with panel')
   else:
    match=next((i for i,p in enumerate(waiting) if np.allclose([x,y,z,a],p,atol=.0001)),None)
    check(match is not None,host,'casement disagrees with wall panel')
    waiting.pop(match)
    self.parts.append([piece,x,y,z,a])
    self.checks['gallery' if len(self.parts)==1 else 'gallery'+str(len(self.parts))]=[x,y+(.796 if self.thin else 1),z]
  check(sum(level[0].count('C') for level in spec['walls'])==len(self.parts),host,'gallery count')
 def room(self):
  r=super().room()
  r.update(parts=self.parts,programme=self.spec)
  return r

 def reserve(self,role,x,y,z,w,d,h,a=0):
  self.reserves.append(dict(role=role,position=[x,y,z,a],extent=[w,d,h]))
 def station(self,name,x,y,z=.021,a=0):
  self.checks[name]=[x,y,z]
  self.reserve(name,x,y,z,.916,.916,1.846,a)

 def programme(self):
  D,W=self.D,self.W
  trade=self.trade=self.spec['trade']
  self.store=trade.startswith('trader-')
  self.bench=X=W-1.6 if self.entry[0]<W-1.61 else -W+1.6
  self.sign=S=1 if X>0 else -1
  if self.n==2 and self.store:
   X=self.bench=X-S*.679
  self.fixture=trade if trade in ('dyer','weaver') else 'counter' if self.store else 'board'
  if self.thin and self.n==2 and self.levels>1 and self.fixture!='board':
   raise ValueError('Use a wider work bay or omit the stair for this shop')
  if self.store and self.thin:
   check(self.n>=3 and trade not in ('trader-apothecary','trader-innkeeper'),self.name,'counter and second service need more space')
   self.fixture='hatch'
  if trade in ('trader-apothecary','trader-innkeeper'):
   check(self.n>=3 and self.d>=2,self.name,'secondary fixture needs a separate bay')
  self.hearthY=-1.303 if self.n==2 and self.d==2 else 0 if self.d<3 else -1.6
  if self.thin and self.n==2 and self.levels>1:self.hearthY=None
  self.views['Service']=[[self.entry[0],-D+1.157,1.593],[X,-D+1.547,1.219],20]
  if self.fixture=='hatch':
   self.station('seller',X+.758,-D+.878,a=math.pi/2)
   self.station('buyer',X-.996,-D+.878,a=-math.pi/2)
   self.reserve('till',X-.123,-D+.573,1.069,.351,.412,.412)
   self.reserve('inventory',-W+.969 if self.levels>1 else -X,.937,(H if self.levels>1 else 0)+.02,.559,.671,.944)
  elif self.fixture=='counter':
   self.station('seller',X,-D+.899,a=0)
   self.station('buyer',X,-D+2.686,a=math.pi)
   self.reserve('till',X+S*.542,-D+1.775,1.069,.421,.331,.412)
   self.reserve('inventory',X+S*.945,-D+.844,.02,.561,.72,.942)
   if trade=='trader-apothecary':
    self.reserve('alchemy station',X,D-.979,.022,1.753,1.089,1.828)
    self.station('alchemist',X,D-2.122)
    self.views['Laboratory']=[[X-S*2.45,-D+2.884,1.651],[X,D-1.031,1.08],21]
   if trade=='trader-innkeeper':
    self.reserve('guest table',-X,-D+1.849,.024,1.941,.832,1.072)
    self.station('dining',-X,-D+2.924,a=math.pi)
  elif self.fixture=='dyer':
   # Keep both approaches the same distance from the actual pot axis.
   # The matching gutter runs between the worker and the masonry.
   kettle=X+.108
   self.reserve('kettle',kettle,-D+.871,.339,.488,.488,.481)
   self.station('dyer',kettle-1.483*S,-D+.913,a=-S*math.pi/2)
  elif self.fixture=='weaver':
   self.reserve('loom',X-.35*S,-D+2.076,.025,1.237,1.083,1.846)
   # Approach the exposed end of the loom outside the winding post toes.
   self.station('weaver',X-.351 if S>0 else X+.520,-D+.925)
  else:
   self.station('worker',X,-D+(.924 if self.thin else 1.592),a=math.pi)
  # Upper berths choose a window or solid bay away from every casement.
  for level in range(1,self.levels):
   self.checks['floor'+str(level)]=[0,-D+(.827 if self.thin else 1.461),level*H+.015]
  if self.levels>1:
   top=self.levels-1
   candidates=[(i-(self.n-1)/2)*PITCH for i,c in enumerate(self.spec['walls'][top][0]) if c!='C']
   if candidates:
    x=min(candidates) if self.thin else max(candidates,key=lambda q:abs(q-(self.spec['flue'] or (0,0))[0]))
    bedZ=top*H+.018
    if abs(x)<.1:self.checks['floor'+str(top)][0]=1.741
    self.reserve('bed',x,-D+.783,bedZ,2.049,.857,1.163)
    if self.thin:self.station('wake',x+(1.568 if x<0 else -1.568),-D+.783,bedZ)
    else:self.station('wake',x,-D+1.891,bedZ,a=math.pi)
  if self.wing:
   # Reserve the far part of each occupied return beyond the passage.
   # Keep the same clear station in the room check and the slot audit.
   poly=np.asarray(self.wing['polygon'])
   far=poly[[1,2] if self.openSide==1 else [0,3]].mean(0)
   loc=.59*poly.mean(0)+.41*far
   for j in range(self.wing['first'],self.wing['levels']):
    self.station('return'+str(j)+' access',*loc,H*j+.02)
  self.spec['services']=[dict(service=trade,reserves=[r['role'] for r in self.reserves])]
 def fitting(self,f):
  D,W=self.D,self.W
  X,S=self.bench,self.sign
  flue=self.spec['flue']
  if flue is not None:
   x,y=flue
   if self.hearthY is None:kit.vent(f,x,y,levels=self.levels)
   else:
    with f.at(-W,self.hearthY,0,-math.pi/2):
     jog=self.n==2 and self.d==2 and self.levels>2
     kit.hearth(f,W+x,0 if jog else y-self.hearthY,1 if jog else self.levels,self.trade=='trader-innkeeper')
    if jog:
     # Keep the flue west of the intermediate stair. Carry across only
     # above the head of the final flight to the recorded chimney centre.
     z0=self.levels*H-1.039
     f.box('brick',x,self.hearthY,(z0+H)/2,.488,.491,z0-H+.014,.01,True)
     f.beam('brick',(x,self.hearthY,z0-.146),(x,y,z0+.868),.487,.491,.009)
     f.box('brick',x,y,z0+.912,.488,.491,.341,.009)
   f.socket('flue',x,y,H*self.levels)
  for j,walls in enumerate(self.spec['walls']):
   if not ('W' in ''.join(walls) or 'C' in walls[0]):f.socket('light',0,-D+.956,H*j+2.923)
  for r in self.reserves:f.socket('reserve-'+r['role'].replace(' ','-'),*r['position'])
  with f.at(X,-D):
   if self.fixture=='dyer':kit.dyehouse(f,hand=S)
   elif self.fixture=='weaver':kit.warp(f,hand=S)
   elif self.fixture=='hatch':
    with f.at(-.123,.806,0,-math.pi/2):kit.counter(f,[(0,1.329,1.061)],True)
   elif self.fixture=='counter':
    with f.at(0,1.778,0,math.pi):
     kit.counter(f,[(-.563,1.126,1.061),(.563,1.126,1.061)],True)
    if self.trade=='trader-apothecary':
     with f.at(0,1.72):kit.drying(f,2)
   else:
    # House the writing board into the sill on the short stair approach.
    inset=.048 if self.thin and self.n==2 and self.levels>1 and S<0 else 0
    with f.at(y=-inset):kit.craft(f,'scribe',self.thin,1,False)
  if self.trade=='trader-innkeeper':
   with f.at(X,D,0,math.pi):kit.craft(f,'wash',False,1,False)
  if self.trade=='trader-apothecary':
   # Leave turning room at the foot of the flight in a three-bay shop.
   with f.at(-X,D,0,math.pi):kit.craft(f,'wash',self.n==3 and self.levels>1,2,False)
   with f.at(X,D-1.1):kit.drying(f,3)

def assemble(rows,site):
 """Pair a local room and mesh operator with each measured leaf on a street."""
 jobs={};library={'Leaf':roomkit.leaf,'Casement':roomkit.casement}
 panels=defaultdict(list)
 for row in rows:panels[row[5]].append(row)
 check(site['houses'],'settlement has no residential plots')
 for host,plot in site['houses'].items():
  model=Dwelling(host,recover(panels[host],host,plot))
  key=roomkit.valid(model.shell)
  check(key not in library,'shell name collision',key)
  library[key]=model.build
  spec=model.room()
  spec.update(roomkit.exterior({'layout':rows},spec),name=host,operator='homestead')
  check(spec['slot']==plot['loadSlot'] and np.allclose(spec['exteriorPose'],plot['leaf']),host,'door pairing')
  jobs[host]=spec
 return jobs,library

def occupied(output,jobs):
 """Test stationary object envelopes as obstacles without baking any props."""
 import tempfile, roomcheck
 from fabric import Fabric
 report={}
 with tempfile.TemporaryDirectory() as tmp:
  _,driver=roomcheck.recast(Path(tmp))
  for host,record in jobs.items():
   key=record['shell'];atlas=output/key/'atlas'
   model=roomkit.read(atlas/'city.json')
   targets,lines=roomcheck.programme(record,model)
   box=Fabric('Occupied');objects=[]
   for slot in record['reserves']:
    if slot['role'] in record['checks']:continue
    x,y,z,a=slot['position'];w,d,h=slot['extent']
    with box.at(x,y,z,a):box.hit(0,0,h*.5,w,d,h)
    objects.append(slot['role'])
   if not objects:continue
   model['layout'].append(['Occupied',0,0,0,0,host,1,1,1])
   model['pieces']['Occupied']=dict(hulls=box.hulls,sockets=[])
   tri=roomcheck.geometry(atlas,model,'collision')
   result=roomcheck.validate(tri,driver,4,targets,lines,key)
   report[key]=dict(revision=record['revision'],objects=objects,stations=targets,
                    lines=lines,issues=result['issues'],clear=result['ok'])
 path=output/'Review'/'occupied.json'
 path.parent.mkdir(parents=True,exist_ok=True)
 roomkit.write(path,report)
 check(all(item['clear'] for item in report.values()),'interference with future fixtures, see',path)

def compile_rooms(rows,site,output,walk=False):
 jobs,library=assemble(rows,site)
 output=Path(output)
 output.mkdir(parents=True,exist_ok=False)
 meta=roomkit.read('materials/index.json')
 for host,record in jobs.items():
  key=record['shell'];directory=output/key
  parts=[[key,0,0,0,0],['Leaf',*record['transform']],*record['parts']]
  layout=[[*p,host,1,1,1] for p in parts]
  city,counts=roomkit.bake(directory,library,layout,meta)
  roomkit.seat(directory,city,record)
  digest=hashlib.sha256()
  for path in ('city.json','city0.bin','city1.bin'):
   with (directory/'atlas'/path).open('rb') as stream:
    for chunk in iter(lambda:stream.read(1<<20),b''):digest.update(chunk)
  record.update(lights=roomkit.lights('homestead',city),triangles=counts,
                boxes=sum(len(city['pieces'][p[0]]['hulls']) for p in parts),
                enclosure=roomkit.enclosure(directory,record,city),revision=digest.hexdigest())
  check(record['lights'],key,'no lighting sockets')
  sockets=city['pieces'][key]['sockets']
  for tag,pose in [('load',record['transform']),('arrival',record['arrival'])]:
   check(any(t==tag and np.allclose(p,pose,atol=.0001) for t,*p in sockets),key,'socket mismatch',tag)
  flue=record['programme']['flue']
  if flue:check(any(t=='flue' and np.allclose(p[:2],flue,atol=.0001) for t,*p in sockets),key,'flue mismatch')
  roomkit.write(directory/'room.json',record)
  roomkit.write(directory/'atlas/views.json',record['views'])
  print(host,key,record['slot'],counts,'triangles',len(record['reserves']),'reservations',flush=True)
 roomkit.write(output/'index.json',jobs)
 if walk:
  import roomcheck
  report=roomcheck.run(output,output/'Review'/'roomcheck')
  check(report['clear']==len(jobs),'walk failures, see roomcheck reports')
  occupied(output,jobs)
 return jobs

def regression():
 """Offset, non-cardinal street with split galleries and a blind rear wall."""
 return dict(name='SixPines',datum=2.76,streets=[
  dict(id='Quay',axis=[[-20,15],[12,-20]],width=8.6,runs=[
   dict(id='Rooks',side=-1,depth=1,offset=.16,plots=[
    dict(name='Narrow',width=3,levels=2,entry=0,chimney=False,balcony=[[1,1],[2,1]]),
    dict(name='Cutter',width=2,levels=1,entry=0),
    dict(name='Mid',width=3,levels=1,blank=[2],shop=dict(service='dyer')),
    dict(name='Closet',width=3,levels=2,shop=dict(service='trader-general'))]),
   dict(id='Shale',side=1,depth=2,plots=[
    dict(name='Quay',width=4,levels=2,balcony=[[1,1],[3,1]],shop=dict(service='trader-general')),
    dict(name='Tanner',width=3,levels=3,entry=2,balcony=[[2,1],[0,2]],blank=[1])])])])

if __name__=='__main__':
 import settlement
 cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
 cli.add_argument('source',type=Path,nargs='?')
 cli.add_argument('output',type=Path)
 cli.add_argument('--walk',action='store_true')
 cli.add_argument('--regression',action='store_true')
 args=cli.parse_args()
 if bool(args.source)==args.regression:cli.error('choose an input file or --regression')
 spec=regression() if args.regression else json.loads(args.source.read_text())
 rows,_,site,_=settlement.design(spec)
 jobs=compile_rooms(rows,site,args.output,args.walk)
 roomkit.write(args.output/'source.json',spec)
 if args.regression:
  check(len(jobs)==6 and sum(len(r['galleries']) for r in jobs.values())==6,'missing interior or gallery')
  check(jobs['Rooks/Narrow']['programme']['flue'] is None,'spurious chimney')
  check(jobs['Rooks/Mid']['programme']['walls'][0][2]=='SSS','spurious windows')
