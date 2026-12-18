"""Index individual assemblies. A missing or stale review stays pending."""
from pathlib import Path
from collections import Counter,defaultdict
from math import *
import numpy as np, hashlib,json,csv,re
def optional(path,default):
 # A site without boardwalks, open spaces or a fleet indexes without them.
 return json.loads(Path(path).read_text()) if Path(path).is_file() else default
def make():
 scene=json.load(open('atlas/city.json'))
 site=json.load(open('survey/district.json'))
 from scrutiny import build_hash
 digest=build_hash()
 records={};views={};ids=defaultdict(list);seen=Counter()
 def add(label,kind,pos,yaw=0,placements=(),focus=1.61):
  k=re.sub('[^a-zA-Z0-9]+','-',label.replace(' -1',' West')).strip('-')
  assert k not in records,k
  x,y,z=pos
  def cam(d,l,h,u):return [x+d*sin(yaw)+u*cos(yaw),y-d*cos(yaw)+u*sin(yaw),z+h]
  for role,d,u,h,lens in [('Edge',2,.53,1.654,31),('Front',8,.15,1.65,25),('Block',30,7,13.1,35),('Return',-5,-2.3,2.2,23)]:
   views[k+'-'+role]=[cam(d,0,h,u),[x,y,z+min(focus,1.45 if role=='Edge' else 9)],lens]
  rec=records[k]=dict(label=label,kind=kind,placements=list(placements),point=pos,views=[k+'-'+v for v in ('Edge','Front','Block','Return')])
  rec['revision']=digest
 for i,(key,x,y,z,a,g,*s) in enumerate(scene['layout']):
  ids[g].append(i)
  if key.startswith(('Delta','WatchApron','Mark','Rim','Saddle','Scarp','StairWing','LeanTo','Stoop','Catch','Boot','Cistern','Scupper','DoorFlags','Eave','ThatchHem','PileSister','WarpEye','WearSill','LeanReed')) or key in ['Stoop','RainShoe','Abutment','CloisterArc','Pent','Lily','Petal','Knee','Casement','StairSeat','Terrace','WallFont','GalleryBay','StoneSeat','Hatch','WallLamp','Strongbox','Shade','Grate','Capstan','RingBitt','Fender','SpoutRun','ReedSign','Medallion','GuildBoard','TideStaff','Slip','Bank','Davit','Landing','Turn','Walk','Ropewalk','Viaduct','Causeway','Throat','Belvedere','Bastion','Curtain','Loggia','DucalGate','DucalReturn','Twyllbek','Shard','Ruin','Keep','WritFrame','SessionBell','Pronaos','WatchDrum','Arena','Stele','SteleFoot','DucalBase','DucalSteps','Stair']:
   seen[(g,key)]+=1
   add(g+' '+key+' '+str(seen[(g,key)]),key,[x,y,z],a,[i],1.08 if key in ['Bank','Turn','Walk','Ropewalk'] else 1.59 if key in ('WritFrame','SessionBell') else 3.8)
 for home in site['homes']:
  x,y,z=home['centre'];a=home['yaw'];p=home['doors'][0] if home['doors'] else [x+3*sin(a),y-3*cos(a),z,a]
  used=ids[home['name']]
  if home['name'].startswith('Reed lodge'):
   used=[i for i in ids['Saxhleel'] if scene['layout'][i][0] in ['Trestle','Leaf','Saxhleel','Ivy','EndTie'] and dist([x,y],scene['layout'][i][1:3])<5]
  add(home['name'],'building',p[:3],p[3],used,home['levels']*1.8+1.2)
 for name,line in {**site['roads'],**optional('survey/walks.json',{})}.items():
  for j,(p,q) in enumerate(zip(line,line[1:])):
   add(name+' segment '+str(j+1),'route',[(x+y)*.5 for x,y in zip(p,q)],atan2(p[0]-q[0],q[1]-p[1]),[],.51)
 # A street or yard is an authored scene, with its own obligations and evidence.
 spaces=optional('survey/spaces.json',{'zones':[]})['zones']
 from zones import survey
 surfaces=survey(scene,spaces,digest)
 for zone,surface in zip(spaces,surfaces['zones']):
  name=zone['name'];pos=surface['arrival']
  add('Ground '+name,'open space',pos,0,surface['owners'],.14)
  k='Ground-'+name.replace(' ','-')
  records[k]['surface']={j:surface[j] for j in ('arrival','arrivalPlacement','arrivalOnStreet','owners','low','high')}
  records[k]['programme']={j:zone[j] for j in ('purpose','area','material','ground','dressing','kind')}
  x,y,z=pos
  for role,u,v,h,tilt,lens in [('Cross',-3.4,.41,1.66,.37,24),('Foot',.784,-1.127,.46,0,38),('Plan',-.01,.002,13.4,0,-20)]:
   views[k+'-'+role]=[[x+u,y+v,z+h],[x,y,z+tilt],lens]
   records[k]['views'].append(k+'-'+role)
 for name,seq in site['roads'].items():
  for j,(a,b) in enumerate(zip(seq,seq[1:])):
   k=name.replace(' ','-')+'-segment-'+str(j+1)
   for role,p,q in [('Inbound',a,b),('Outbound',b,a)]:
    views[k+'-'+role]=[[*p[:2],p[2]+1.67],[*q[:2],q[2]+1.42],25]
    records[k]['views'].append(k+'-'+role)
 for key,idx in ids.items():
  if key in [h['name'] for h in site['homes']]:continue
  first=scene['layout'][idx[0]]
  add(key+' district','vessel' if key in [b['name'] for b in optional('survey/fleet.json',[])] else 'assembly',first[1:4],first[4],idx,3.1)
 # Every named city camera has its own review, including overview and specialist evidence.
 saved=json.load(open('survey/views.json'))
 legacy={'Row','Portal','Study','Scale','Gutter','Crossing'}
 for name,pose in saved.items():
  if name in legacy:continue
  key='Scene-'+name
  views[name]=pose
  kind='skyline' if name in ['North','East','South','West','Plan','Map'] else 'view'
  records[key]=dict(label=name,kind=kind,placements=[],point=pose[1],views=[name],revision=digest)
 # Named site cameras that also inspect a subject, from the site's register-views.json.
 for label,extra in optional('plans/register-views.json',{}).get('views',{}).items():
  k=label.replace(' ','-')
  if k in records:records[k]['views'].extend(extra)
 assert set(range(len(scene['layout'])))==set(i for item in records.values() for i in item['placements'])
 Path('survey/zone-surfaces.json').write_text(json.dumps(surfaces,indent=1,allow_nan=False))
 Path('Review/register.json').write_text(json.dumps(records,indent=1))
 Path('survey/checks.json').write_text(json.dumps(views))
 print(len(records),'review subjects',len(views),'camera stations',len(scene['layout']),'placements indexed')
def verify():
 from scrutiny import passed
 return passed()
if __name__=='__main__':make()
