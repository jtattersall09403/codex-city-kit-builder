"""The site chooses from the local fixture recipes."""
from fittings import *
from heraldry import signboard,topal_factor,bathhouse_inn
def gallery(j,name,n,levels):
 if levels<2:return
 if name=='Governor':return n//2
 if name.startswith('Governor wing'):return 1
 if j in (8,9,12,15,16,17,19,20,22,25,27,30,31,33,34) and (name.startswith('Tenement') or name in ['General store','Bathhouse','Company','Jail','Herbalist']):return n-1 if j%2 else 0
def dress(lib,homes,at):
 fit(lib)
 # Only this district uses the Gideon house painters. Independent kit builds
 # keep the ordinary sign keys and the generic models installed by fit().
 houses={'Company':('MarkSail',topal_factor),'Bathhouse':('MarkCup',bathhouse_inn)}
 for j,h in enumerate(homes):
  name=h['name']
  if not (name.startswith('Tenement') or name in ['Weaver','Dyer','Smithy','Company','Bathhouse','General store','Herbalist','Jail']):continue
  x,y,z=h['centre']
  A=at(x,y,h['yaw'],name,z)
  service={'Weaver':'weaver','Dyer':'dyer','Smithy':'trader-blacksmith','General store':'trader-general','Herbalist':'trader-apothecary','Bathhouse':'trader-innkeeper','Company':'company'}.get(name,'home')
  trade=service!='home'
  n=h['bays'][0];gb=gallery(j,name,n,h['levels'])
  side=-1 if j%3 or n==2 else 1
  if n//2+side>=n:side=-1
  if name in houses:
   key,paint=houses[name]
   lib[key]=paint
  board='bound' if name in houses or name in ('Smithy','Weaver') else 'round' if name in ('Herbalist','Dyer') else 'shield'
  frontage(A,*h['bays'],h['levels'],service,side,((trade and name!='Smithy') or j in (23,34)) and gb!=n//2+side,(j%3!=0 or trade) and gb!=n//2,j%4!=0 and gb!=(0 if side==-1 else n-1),raised=True,board=board)
  if name=='General store':
   A('Repair',1.982,-3.226,.409)
  if j in (8,9,12,15,16,17,19,20,22,25,27,30,31,33,34):
   n,d=h['bays']
   sign=1 if j%2 else -1
   from roofing import dormer_pose
   dormer_pose(A,.43*sign*(n-2),d,h['levels']*3.4,'pitch' if j==15 else 'hip' if j in (20,30) else 'pan',n)
  if j in (14,17,22,24,25,29,30,34):
   n,d=h['bays']
   # Reserve the upper arrival and the whole vertical stack of the rain outlet.
   drain=side if j%4!=0 and gb!=(0 if side==-1 else n-1) else 0
   for end in (1,-1):
    if end==drain or gb==(0 if end==-1 else n-1):continue
    A('Ivy',end*(1.6*n-.79),-1.6*d-.264,h['levels']*3.4-.203,0,.72,1,1.65)
    break
  if j in (15,16,20,21,23,28,32):
   A('StoneSeat',-1.6*(h['bays'][0]-1),-h['bays'][1]*1.6-.239,-.246)
 for j in [0,2,4,5]:at(-83.455,-.5-j*3.2,-pi/2,'Port',2.61)('WallLamp',0,-.298,3.041)
 customs(at(-83.315,-5.288,-pi/2,'Port customs',2.61))
 signboard(at(-83.455,-3.7,-pi/2,'Port customs',2.61),'customs',0,-.29,3.295,board='bound')
