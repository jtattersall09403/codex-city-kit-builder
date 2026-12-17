"""Independent application of repeated assemblies. Tests transformations, role counts, sockets and creative variants."""
from compose import compile_plan,catalogue,Group,Path,json,np,Counter,frame
from itertools import product
catalog=catalogue()
trials=[];used=Counter()
def run(recipe,params):
 def make(pose):return compile_plan({'site':[dict(recipe=recipe,id='test',parameters=params,pose=pose)]})
 a=make([0,0,0,0]);assert len(a)
 for yaw in [17,90,156,274]:
  t=[-231.4,308.26,8.614]
  b=make([*t,yaw]);assert len(a)==len(b)
  for p,q in zip(a,b):
   k=p[0];v=np.radians(yaw)
   assert k==q[0] and p[5:]==q[5:]
   assert np.linalg.norm(frame(v)@np.array(p[1:4])+t-q[1:4])<.00001
   assert abs(q[4]-v-p[4])<.00001
   assert k in catalog or k.startswith('Hip')
 codes=Counter(p[0] for p in a);used.update(codes)
 seen=set()
 for k,x,y,z,rot,label,u,v,w in a:
  key=(k,round(x,5),round(y,5),round(z,5),round(rot,5))
  assert key not in seen,key
  seen.add(key)
  if k in ('Leaf','Casement','Strongbox','Hatch'):assert u==v==w==1
 if recipe in ('hut','house'):assert codes['Leaf']==1 and codes['Casement']==len(params.get('balcony',[]))
 if recipe in ['berth','slip']:assert codes['Painter']==2
 if recipe=='house':assert codes['Plinth']==int(np.prod(params['bays']))
 if recipe=='quay':
  assert codes['Landing']==params['bays'].count('stairs')
  assert codes['Davit']==params['bays'].count('hoist')
 if recipe=='gate':assert codes['Curtain']==params['left']+params['right']
 trials.append(dict(recipe=recipe,args=params,placements=len(a),orientations=4))
for n,d,l in product([2,3,5,6],[1,2,3],[1,2,3]):
 run('house',dict(bays=[n,d],levels=l,entry=n-1,style=['brick','ochre','plaster']))
for n,w,porch in product([1,2,3,5],[5.68,6.49,7.43,8.7],[True,False]):run('hut',dict(count=n,width=w,porched=porch))
for a,b in [(1,1),(1,3),(0,5)]:run('gate',dict(left=a,right=b))
for sequence in [['warp','stairs','bitt'],['stairs','gauge','hoist','bitt','clear','warp']]:run('quay',dict(bays=sequence,drains=[1],rub=[0]))
for k in ('lodge','customs'):run(k,{})
for k in ['Causeway','Walk','Ruin','Loggia','Terrace','Rail','Colonnade','Ropewalk','ReedSide','Order','Twyllbek','Viaduct']:
 run('repeat',dict(piece=k,count=4,pitch=[0,4,0] if k in ('Causeway','Walk','Ropewalk') else [0,6.4,0] if k=='Viaduct' else [6.4 if k=='Ruin' else 5.84 if k=='Twyllbek' else 2.4 if k=='ReedSide' else 3.2,0,0]))
for k in ['coaster','twin','lighter']:run('berth',dict(craft=k))
for k in ['Canoe','TailRaft']:run('slip',dict(craft=k))
for n in [3,5,7]:
 run('ruins',dict(width=n,depth=n+1))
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
run('gate',dict(left=1,right=2,roof=False))
for k in ['forecourt','portico','council','watercourt','pit','shelter','lookout']:run(k,{})
run('council',dict(temple=True));run('portico',dict(count=3,roof=False))
for n in [2,3,5]:run('cloister',dict(count=n))
for d in (1,2,3):
 run('row',dict(depth=d,plots=[dict(name=str(j),width=w,levels=h) for j,(w,h) in enumerate([(2,2),(3,3),(2,3),(4,1)])]))
import heraldry
for board in heraldry.boards:
 for service in heraldry.service:run('sign',dict(service_id=service,board=board))
assert not compile_plan(dict(site=[dict(id='hidden',recipe='sign',parameters=dict(service_id='fence'))]))
example=json.load(open('plans/trades.json'))
parts=compile_plan(example)
counts=Counter(r[0] for r in parts)
assert counts['Leaf']==3 and counts['Casement']==1 and counts['Party']==4 and counts['Pan2']==9 and counts['Firebreak2']==4,counts
for case in [dict(depth=0),dict(depth=4),dict(plots=[dict(name="one",width=2,levels=1)]*2)]:
 try:compile_plan(dict(site=[dict(id='invalid',recipe='row',parameters={**example['site'][0]['parameters'],**case})]))
 except ValueError:pass
 else:raise AssertionError(case)
spec=json.load(open('plans/crossing.json'));sc=compile_plan(spec);assert sc==compile_plan(spec)
result=dict(trials=trials,rotations=4*len(trials),crossing=len(sc),kitParts=len(catalog),covered=sorted(set(catalog)&set(used)),untried=sorted(set(catalog)-set(used)),scope='Transformation and assembly tests only. No aesthetic or traversal verdict.')
Path('Review/refit.json').write_text(json.dumps(result,indent=1))
print(len(trials),result['rotations'],len(result['covered']),'out of',len(catalog),len(sc))
