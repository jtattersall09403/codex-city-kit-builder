"""Independent application of repeated assemblies. Tests transformations, role counts, sockets and creative variants."""
from compose import compile_plan,catalogue,Group,Path,json,np,Counter,frame,recipes as assembly_recipes
from itertools import product
from ground_fittings import KIT
from settlement import registry
catalog=catalogue()
trials=[];used=Counter()
def run(recipe,params):
 def make(pose):return compile_plan({'site':[dict(recipe=recipe,id='test',parameters=params,pose=pose)]})
 # Road sections are cut on the fixed site grid and walls are lofted in site axes. The rigid parts must still follow the pose.
 rigid=lambda rows:[p for p in rows if recipe!='roadway' or not p[0].startswith(('Lane','RoadWall'))]
 a=make([0,0,0,0]);assert len(a)
 # The catalogue can contain city-only placements or lack new stock.
 # Resolve from constructors after compiling the local assembly.
 library=registry(a)
 for key in {p[0] for p in a}:
  if not callable(library.get(key)):raise ValueError((recipe,key,'missing constructor'))
 for yaw in [17,90,156,274]:
  t=[-231.4,308.26,8.614]
  b=make([*t,yaw]);assert len(rigid(a))==len(rigid(b)) and (len(a)==len(b) or recipe=='roadway')
  for p,q in zip(rigid(a),rigid(b)):
   k=p[0];v=np.radians(yaw)
   assert k==q[0] and p[5:]==q[5:]
   assert np.linalg.norm(frame(v)@np.array(p[1:4])+t-q[1:4])<.00001
   assert abs(q[4]-v-p[4])<.00001
 codes=Counter(p[0] for p in a);used.update(codes)
 seen=set()
 for k,x,y,z,rot,label,u,v,w in a:
  key=(k,round(x,5),round(y,5),round(z,5),round(rot,5))
  assert key not in seen,key
  seen.add(key)
  if k in ('Leaf','Casement','Strongbox','Hatch'):assert u==v==w==1
 if recipe in ('hut','house'):assert codes['Leaf']==1 and codes['Casement']==len(params.get('balcony',[]))
 if recipe in ['berth','slip','landing']:assert sum(n for k,n in codes.items() if k.startswith('Painter_'))==2
 if recipe=='slip' or (recipe=='landing' and params.get('shoe',True)):
  assert codes['RaftShoe' if params['craft']=='TailRaft' else 'BoatShoe']==1
  if params.get('host'):assert codes['Walk']==2
 if recipe=='house':assert codes['Plinth']==int(np.prod(params['bays']))
 if recipe=='south-watch':
  assert codes['WatchApron']==codes['WatchDrum']==1
  assert codes['DeltaTip']+codes['DeltaPier']==(params.get('bays',2) if params.get('shore',True) else 0)
  assert codes['DeltaCellar']==codes['Hatch']==int(params.get('cache',True))
 if recipe=='watchwalk':
  n=params.get('count',5)
  assert codes['WatchWalk']==n and codes['WatchGuard']==2*n-1
  assert codes['WatchFoot']==codes['WatchTurn']==1 and codes['WatchFlight']==6
  assert codes['TowerStep']==2 and codes['Bastion']==2*params.get('defences',True)
  assert codes['QuayFlight']==int(params.get('lower',True))
 if recipe=='quay':
  assert codes['Landing']==params['bays'].count('stairs')
  assert codes['Davit']==params['bays'].count('hoist')
 if recipe=='gate':assert codes['Curtain']==params['left']+params['right']
 if recipe=='kerb':
  expected=sorted((x,k,high) for k,x,low,high in params['slots'])
  assert a==[[k,x,0,high,0,'test',1,1,1] for x,k,high in expected]
  for k in codes:
   entry=catalog[k];bed=KIT[k]
   assert entry['bedding']==bed and entry['near'] and entry['far']
   assert bool(entry['proxies'])==(bed['kind']=='guard')
   lo,hi=np.array(entry['bounds'])
   assert lo[2]<=-bed['embed'] and 0<hi[2]<=bed['height']
   assert np.max(np.abs([lo[:2],hi[:2]]))<=bed['radius']
 trials.append(dict(recipe=recipe,args=params,placements=len(a),orientations=4))
for n,d,l in product([2,3,5,6],[1,2,3],[1,2,3]):
 run('house',dict(bays=[n,d],levels=l,entry=n-1,style=['brick','ochre','plaster']))
run('hut',dict(count=2,width=5.68,abutting=True))
for n,w,porch in product([1,2,3,5],[5.68,6.49,7.43,8.7],[True,False]):run('hut',dict(count=n,width=w,porched=porch))
for a,b in [(1,1),(1,3),(0,5)]:run('gate',dict(left=a,right=b))
for sequence in [['warp','stairs','bitt'],['stairs','gauge','hoist','bitt','clear','warp']]:run('quay',dict(bays=sequence,drains=[1],rub=[0]))
for k in ('lodge','customs'):run(k,{})
for k in ['Causeway','Walk','Ruin','Loggia','Terrace','Rail','Colonnade','Ropewalk','ReedSide','Order','Twyllbek','Viaduct']:
 run('repeat',dict(piece=k,count=4,pitch=[0,4,0] if k in ('Causeway','Walk','Ropewalk') else [0,6.4,0] if k=='Viaduct' else [6.4 if k=='Ruin' else 5.84 if k=='Twyllbek' else 2.4 if k=='ReedSide' else 3.2,0,0]))
for k in ['coaster','twin','lighter']:run('berth',dict(craft=k))
for key in ('Canoe','TailRaft','Wherry','Ferry'):
 for light in (True,False):run('landing',dict(craft=key,light=light))
 run('landing',dict(craft=key,host=True))
for k in ['Canoe','TailRaft']:run('slip',dict(craft=k))
for finish in ('defaced','plain'):run('ruin-gate',dict(left=2,right=1,standing=1,armorial=finish))
run('ruin-gate',dict(left=1,right=2,standing=-1,buttresses=True,debris=True))
run('ruin-gate',dict(left=3,right=1,standing=1,debris=False))
for n in [3,5,7]:
 for damage in ('legacy','breach','fallen'):
  run('ruins',dict(width=n,depth=n+1,raised=n!=3,damage=damage,phase=n))
 run('garden',dict(bays=n+2,broken=[1,3],openings=[0]))
 run('bridge',dict(count=n,arched=n!=3))
 run('boardwalk',dict(nodes=[[0,0],[0,n*4],[11,n*4],[11,0]]))
 run('flight',dict(start=[0,0,0],end=[n,n*2,n*.58],lo=0,hi=0))
 run('terrace',dict(points=[[0,0,0],[0,n*3.2,0],[10,n*3.2,0]]))
for n,d in [(2,2),(3,2),(4,2),(3,1),(2,1),(4,3)]:
 run('house',dict(bays=[n,d],levels=2,roof='pitch',style=['brick','plaster'],dormers=[0],balcony=[[n-1,1]]))
for j,(n,d) in enumerate([(11,3),(4,3),(4,2),(7,3),(8,3),(2,4)]):
 run('house',dict(bays=[n,d],levels=2,style=[['ashlar','ochre','plaster','brick'][j%4]],blank=[2],shop=dict(service='trade',lit=True,shade=True)))
run('house',dict(bays=[3,2],raised=True,shop={'waste':True}))
run('terrace-row',{'plots': [{'name': 'West', 'width': 3}, {'name': 'Middle', 'width': 4, 'style': ['ashlar', 'ochre'], 'chimney': False}, {'name': 'East', 'width': 3}], 'knots': [[0, 2.76], [3.1, 2.76], [12, 3.94], [24.31, 5.24], [32, 5.51]], 'pitch': 0.31})
run('gate',dict(left=1,right=2,roof=False))
for k in ['forecourt','portico','council','watercourt','pit','shelter','lookout']:run(k,{})
for count in range(2,13):run('portico',dict(count=count))
run('south-watch',{})
run('south-watch',dict(shore=False,cache=False))
run('south-watch',dict(bays=1,start=9,depth=1.23,distance=25))
run('south-watch',dict(bays=8,start=23,cache=False))
run('watchwalk',{})
run('watchwalk',dict(count=3,stair=2,standards=False))
run('watchwalk',dict(count=8,stair=6,defences=False,ivy=False))
run('watchwalk',dict(count=12,lower=False,roof=False))
run('council',dict(temple=True));run('portico',dict(count=3,roof=False))
for n in [2,3,5]:run('cloister',dict(count=n))
for d in (1,2,3):
 run('row',dict(depth=d,plots=[dict(name=str(j),width=w,levels=h) for j,(w,h) in enumerate([(2,2),(3,3),(2,3),(4,1)])]))
import heraldry
for board in heraldry.boards:
 for service in heraldry.service:run('sign',dict(service_id=service,board=board))
assert not compile_plan(dict(site=[dict(id='hidden',recipe='sign',parameters=dict(service_id='fence'))]))
for w,d,r in [(4.45,3.6,1.41),(5.5,4.24,1.83),(7.62,5.71,2.571)]:run('outshut',dict(width=w,depth=d,rise=r))
for side in (-1,0,1):run('records-board',dict(bell=side))
for tiered in (False,True):run('ducal-pedestal',dict(steps=tiered))
run('garden',dict(bays=5,truncated=True))
run('topal-factor',{})
run('topal-factor',dict(height=3.61))
for width in (8.2,15.6):run('paving-field',dict(width=width,bands=[[3.16,'patina',.818,.748],[1.04,'basalt',.724,.78],[2.76,'freestone',.721,.56]]))
for n in (4,7):run('market-walk',dict(n=n,stalls=[0,n-1],lamps=[2],growth=[1]))
for widths in ((3,3),(4,3,4)):
 n=sum(widths)
 run('market-row',dict(plots=[dict(name=str(i),width=w) for i,w in enumerate(widths)],
     knots=[[0,3.8],[n*3.2,3.8]],stalls=[0,n-1],drainage=True,datum=-.035))
for degrees in (22,31):
 run('curtain-band',dict(runs=[
     dict(spans=[6.4]*3,turn=i*degrees,depth=3.36,pitch=3.6,
          homes=[dict(name=f'Home{i*2+j}',face=face,door=j,gallery=i)
                 for j,face in enumerate(('brick','ochre'))]) for i in range(2)]))
run('stair-flanks',{})
for drift in [-.32,.21,0.]:
 u=np.array([drift,(1-drift**2)**.5])
 run('ceremonial-stair',dict(axis=[[0,0,0],[0,9,3.9],[0,10.6,3.9],[*(np.array([0,10.6])+1.62*u),3.9],[*(np.array([0,10.6])+12.42*u),8.7]]))
for profile in ['arch','tile','fall']:
 run('street-tie',dict(seq=[[[2.7,0],[0,0]],[[2.7,4],[0,4]]] if profile!='arch' else [[[0,0]],[[0,4]]],profile=profile))
run('common',{})
for side in (-1,1):run('pier-repair',dict(side=side))
run('quay',dict(bays=['warp','stairs','bitt'],rings=[0],wear=[2]))
for i,name in enumerate(('Spate','Ripple','Fork')):run('lodge',dict(trim=name,offset=i))
for step in ('Bow','Narrow','Set'):
 for tail in ('Fine','Long'):run('doorway',dict(step=step,boot=1,walk='Fan',font=[-3.2,'Oval'],pipe=[3.348,tail,1]))
run('stalls',dict(start=24,uses=['cellar','bench','forge','gate','draper','trough']))
run('gallery',dict(span=5.664,left=2.642,right=2.958,pitch=.47))
run('gallery',dict(span=2.464,left=4.105,right=4.687,pitch=.54,low=True))
run('doorway',dict(step='Split',boot=-1,walk='Set',font=[-3.2,'Cut'],pipe=[4.526,'Short',2]))
run('arena',dict(runs=[dict(start=8,uses=['bench','gate','shop']),dict(start=24,uses=['shop','bench','forge','gate','draper','trough'])]))
run('arena-join',dict(start=0,count=3,rear=[[-4,-17],[5,-17.64]]))
run('arena-house',dict(start=2,use='smoke',count=2,skew=9))
run('arena-house',dict(start=32,use='wrap',count=1,bays=[3,1],skew=-8))
run('arena-house',dict(start=12,use='ice',levels=1,count=3,skew=-12))
run('arena-house',dict(start=21,use='forge',levels=1,count=2,bays=[3,2]))
run('stalls',dict(start=24,uses=['shop','bench','forge','gate','draper','trough'],ivy=[0,5]))
run('stalls',dict(start=8,uses=['bench','gate','blind'],flues=[2]))
run('stalls',dict(start=24,flues=[0],ivy=[1]))
for passage in [True,False]:run('return',dict(ends=[[0,0],[0,6.4],[7,3],[3.8,7.2]],passage=passage))
for bays in (4,6,9):
 run('promenade',dict(bays=bays,start=1,count=bays-2,font=bays-1,seats=[1],drops=[0],hang=[bays-2]))
for drift in (-1,0,1):run('inlay',dict(points=[[-10,0],[0,0],[11,drift]]))
garden=json.load(open('plans/twyllbek.json'))
run('precinct',{k:v for k,v in garden.items() if k not in ('pose','name')})
example=json.load(open('plans/trades.json'))
parts=compile_plan(example)
counts=Counter(r[0] for r in parts)
assert counts['Leaf']==3 and counts['Casement']==1 and counts['Party']==4 and counts['Pan2']==9 and counts['Firebreak2']==4,counts
for case in [dict(depth=0),dict(depth=4),dict(plots=[dict(name="one",width=2,levels=1)]*2)]:
 try:compile_plan(dict(site=[dict(id='invalid',recipe='row',parameters={**example['site'][0]['parameters'],**case})]))
 except ValueError:pass
 else:raise AssertionError(case)
# Every fitted type is verified at each depth, independently from the
# fixed mesh catalogue. Do not count a fitted roof as a loose placable.
import roofing
from compose import variants
from fabric import Fabric
# A guarded facade and a wet landing. The two edges have different datum
# heights and the slots deliberately arrive out of station order.
edges=[
 dict(slots=[['RubPost',5,.01,.055],['DrainSlot',0,-.012,.003],['RubStone',-5,-.038,.001]]),
 dict(quay=True,slots=[['CoverRound',0,0,0],['QuayScupper',4.4,.013,.02],['CoverGrid',8.8,.022,.03],
                        ['CoverRound',13.2,.031,.043],['DrainShell',17.6,.021,.032]])]
for edge in edges:run('kerb',edge)
assert set(KIT)<=set(used)
rows=compile_plan(dict(site=[dict(id=str(i),recipe='kerb',parameters=e,pose=[0,i*12,0,0]) for i,e in enumerate(edges)]))
assert not variants(rows,catalog)
assert set(variants(rows,{}))==set(KIT)
for slots in [[],[['DrainSlot',0,.02,0]],[['DrainSlot',0,0,.016]],[['RubPost',0,0,.046]],
              [['QuayScupper',0,0,0]],[['CoverRound',0,0,0],['CoverGrid',4.39,0,0]],
              [['DrainShell',0,0,0],['CoverGrid',5,0,0],['DrainShell',9.9,0,0]],
              [['CoverGrid',0,0,0],['RubPost',5,0,0],['DrainSlot',10,0,0]]]:
 try:compile_plan(dict(site=[dict(id='bad-bed',recipe='kerb',parameters=dict(slots=slots))]))
 except ValueError:pass
 else:raise AssertionError(slots)
derived=[]
for kind in ['pan','pitch','hip','end']:
 for depth in (1,2,3):
  pieces=[]
  roofing.dormer_pose(Group(pieces),.38,depth,3.4,kind,5)
  recipes=variants(pieces,{})
  assert sorted(k.split(kind.title())[0] for k in recipes)==['Dormer','Soaker']
  for key,make in recipes.items():
   for level in (0,1):
    f=Fabric(key,level);make(f)
    assert len(f.faces) and all(np.isfinite(p).all() for rows in f.faces.values() for p,_,_ in rows)
  derived.append(list(recipes))
spec=json.load(open('plans/crossing.json'));sc=compile_plan(spec);assert sc==compile_plan(spec)
# Raised town shops at one and three storeys put rain shoes on the opposite
# bearing from the unraised houses. The tiled pitches omit the dormer collars.
for roofing_type,cuts in [('pitch',[(2,2),(3,2),(4,2),(3,1),(2,1),(4,3)]),
                          ('hip',[(11,3),(4,3),(4,2),(7,3),(8,3),(2,4)])]:
 for w,d in cuts:
  options=dict(bays=[w,d],roof=roofing_type,levels=1 if w>4 or d==1 else 3,
               chimney=False,style=['plaster','brick'],blank=[1,3])
  if w>=3 and roofing_type=='pitch':
   options.update(raised=True,shop=dict(service='dyer',waste=True,side=1,board='round'))
  run('house',options)
run('hut',dict(count=4,width=7.43,height=1.13,porched=False,vent=3,abutting=True))
run('quay',dict(bays=['bitt','hoist','clear','warp','gauge','stairs'],wear=[0],
                rub=[2],rings=[3],drains=[1]))
# Lead to different measured mooring posts. Keep the walk under the gangway.
for craft,left,right,y in [('coaster',-6.4,9.6,4.537),('twin',-3.18,4.82,2.945),
                          ('lighter',-5.67,2.33,2.478)]:
 run('berth',dict(craft=craft,anchors=[[left,y,1.265],[right,y,1.265]]))
run('ruin-gate',dict(left=1,right=3,standing=-1,armorial='defaced',debris=False,buttresses=False))
run('forecourt',dict(n=7,d=3,balustrade=False))
run('garden',dict(bays=8,openings=[1,4],broken=[5],planted=False,truncated=True))
run('common',dict(drains=False))
run('stalls',dict(start=8,uses=['shop','gate','cellar','trough'],ivy=[3]))
run('doorway',dict(step='Split',boot=1,walk='Set',font=[3.45,'Cut'],pipe=[-3.34,'Short',1],pavement=-.282))
run('doorway',dict(step='Narrow',boot=-1,pipe=[2.45,'Short',3],pavement=-.247))
# Different bed slopes, end guards and cover stations on a wharf edge.
run('kerb',dict(quay=True,slots=[['RubStone',0,-.012,.018],['QuayScupper',4.78,-.008,.003],
    ['DrainShell',10.25,.018,.028],['DrainSlot',15.57,.026,.038],
    ['CoverGrid',21.6,.021,.035],['RubPost',26.2,.031,.055]]))
# Second, compact well with a straight north walk and paired arched approaches.
run('precinct',dict(well=[0,0,1.58,4.71,16],stoop=[-14,0,.63,4.19,3.2],
    paths=[[2.8,[[-13,0],[0,0]]],[2.4,[[0,-14],[0,0],[0,14]]]],
    arches=[['Crown',0,-8.52,0],['Scar',-7.6,0,-1.5707963267948966]],
    walls=[[[-12,-11],[-12,-6],[2]],[[12,-5],[12,5],[3,2]]],
    shutters=[[8.1,-7.5,0]],springers=[[-8.08,-8.1,0,4],[8.08,7.49,0,6],[-10.55,9.42,0,8]],
    returns=[[5.22,-2.13,5.22,3.24,.531,4]]))
# An unseen dyke with a settled arch crossing, then a surveyed slab ford of the other width and hand.
run('roadway',dict(line=[[0,0],[30,0],[52,-12],[92,-12]],width=5.,start=2.3,
    ground=[[0,2.],[60,2.1],[64,-1.2],[83,-1.4],[87,2.4],[96,3.1]]))
run('roadway',dict(line=[[0,0,2],[10,0,2],[40,0,2],[52,-5,2.6]],width=5.6,walls=False,
    ground=[[0,1.8],[14,1.7],[16,-.9],[32,-1.],[34,1.9],[60,2.4]],spans=[{'from':14,'to':34,'kind':'deck'}]))

untried_recipes=sorted(set(assembly_recipes)-{row['recipe'] for row in trials})
if untried_recipes:raise ValueError(('untested recipes',untried_recipes))
result=dict(registryChecked=len(used),outsideCatalogue=sorted(set(used)-set(catalog)),trials=trials,fitted=derived,rotations=4*len(trials),crossing=len(sc),kitParts=len(catalog),covered=sorted(set(catalog)&set(used)),untried=sorted(set(catalog)-set(used)),scope='Transformation and assembly tests only. No aesthetic or traversal verdict.')
Path('Review/refit.json').write_text(json.dumps(result,indent=1))
print(len(trials),result['rotations'],len(result['covered']),'out of',len(catalog),len(sc))
