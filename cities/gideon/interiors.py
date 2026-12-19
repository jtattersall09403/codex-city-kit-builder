"""Function briefs for the surveyed district. Does not allocate rooms, doors or NPCs.
Run from the kit with python src/interiors.py. Call index(db) after exterior
placements, interactions and subjects have been inserted by almanac.make.
"""
from collections import Counter,defaultdict
from pathlib import Path
import json,math,os

root=Path(__file__).resolve().parents[1]
def read(name):return json.loads((root/(name+'.json')).read_text())
def require(condition,*reason):
 if not condition:raise ValueError(reason)
def pairs(fields,values):
 return dict(zip(fields,values,strict=True))
def unique(items,key):
 result={}
 for row in items:
  k=key(row)
  require(k not in result,'duplicate',k)
  result[k]=row
 return result

def sources(plan):
 # Keep stable sequence IDs, including repeated trainer and spell vendor records.
 out=unique([pairs(plan['functionFields'],v) for v in plan['functions']],lambda r:(r['place'],r['sequence']))
 project=Path(os.environ.get('ARGONIA_PROJECT',root.parent/'project'))
 db=project/'newworld/story/data/db'
 if (db/'place_give.jsonl').is_file():
  def records(name):
   for line in (db/(name+'.jsonl')).read_text().splitlines():
    if line.strip():
     r=json.loads(line)
     if r['place_id'] in ('gideon','giovesse'):yield r
  live=unique(records('place_give'),lambda r:(r['place_id'],r['seq']))
  require(set(live)==set(out),'project functions changed',set(live)^set(out))
  for key,v in live.items():
   require(v['give_kind_id']==out[key]['kind'],'project function changed',key)
   out[key].update(sourceDetail=v['detail'],count=v['count'])
  if (db/'give_delivery.jsonl').is_file():
   for r in records('give_delivery'):
    out[r['place_id'],r['give_seq']].setdefault('delivery',[]).append(r['status'])
 policy=root/'Review/services.json'
 if policy.is_file():
  report=unique(read('Review/services')['gideon'],lambda r:r['seq'])
  require(set(report)=={i for p,i in out if p=='gideon'},'service report drift')
  for i,v in report.items():
   f=out['gideon',i]
   require(v['service']==f['kind'] and v['publicHost'] in (None,f['brief']),'advertised host mismatch',f)
   require(v['policy']!='hidden' or not (v['option'] or v['publicHost']),'concealed service advertised',i)
   f['advertising']=v['policy']
 for f in out.values():
  if f['kind']=='fence':f['advertising']='hidden'
 return list(out.values())

def portals(layout,homes,briefs):
 # Follow the exterior key scheme exactly. The Saxhleel placement section
 # contains nine separate houses. A name alone cannot identify a lodge door.
 counts=Counter()
 lodges=[v for k,v in homes.items() if k.startswith('Reed lodge')]
 roles={'Leaf':'entry','Casement':'gallery','Hatch':'trap'}
 targets={('Watch','trap'):'South Watch',('Soulrest coaster','trap'):'Coaster hold',('West arena yard','entry'):'Ruction Ring'}
 for ordinal,(piece,x,y,z,a,g,*scale) in enumerate(layout):
  if piece not in roles:continue
  require(all(math.isfinite(v) for v in (x,y,z,a,*scale)) and min(scale)>0,'invalid exterior transform',ordinal,piece)
  role=roles[piece]
  counts[g,role]+=1
  slot=f'{g}/{role}.{counts[g,role]}'
  name=targets.get((g,role),g)
  if g=='Saxhleel':
   name=min(lodges,key=lambda h:math.dist(h['doors'][0][:3],[x,y,z]))['name']
  require(name in briefs,'unscheduled interaction',slot)
  entry=briefs[name]
  if name in homes and role in ('entry','gallery'):
   h=homes[name]
   expected=h['doors'] if role=='entry' else h.get('galleries',[])
   err=min((math.dist([x,y,z],p[:3]) for p in expected if math.cos(a-p[3])>.9999),default=math.inf)
   require(err<.115,'entry does not match exterior pose',slot,name,err)
  if role=='entry' and name in ('Soulrest coaster','Tide-Born visitor'):
   require(math.dist([x,y,z,a],entry['survey']['door'])<.01,'vessel door drift',slot)
  entry['access'].append(dict(slot=slot,ordinal=ordinal,role=role,pose=[x,y,z,a],piece=piece,level=1 if role=='gallery' else 0,
    check={'trap':'Validate both vertical landings and return orientation.','entry':'Match jambs, sill, yaw and reverse approach.','gallery':'Verify the upper landing and balustrade clearance.'}[role]))
 for name,b in briefs.items():
  b['status']='design only'
  if name in homes:
   require(Counter(p['role'] for p in b['access'])==Counter(entry=len(homes[name]['doors']),gallery=len(homes[name].get('galleries',[]))),'building door count drift',name)
  if b['mode'] in ('hatch','cabin','undercroft'):
   expected='trap' if b['mode']=='hatch' else 'entry'
   require([p['role'] for p in b['access']]==[expected],'wrong ship or dungeon door',name)
  if b['mode']=='proposed':b['status']='entrance unsurveyed'
  if b['mode']=='candidate':b['status']='location unconfirmed'
  if b['mode'] in ('open','shell'):b['status']='exterior only'
  # Only enclosed destinations with a real load leaf or hatch can enter
  # the playable programme. Casements are subsidiary gallery transitions.
  direct=[v for v in b['access'] if v['role'] in ('entry','trap')]
  enclosed=b['mode'] in ('load','cabin','hatch','undercroft')
  require(not direct or (enclosed and len(direct)==1),'unexpected load door',name)
  b['classification']='enclosed load destination' if direct else 'exterior' if b['mode'] in ('open','shell','candidate') else 'unassigned volume'
  if direct:b['entrySlot']=direct[0]['slot']
  if b['mode']=='link':b['status']='no separate load door, potential dependent space only'

def schedule(plan=None):
 plan=read('plans/interiors') if plan is None else plan
 homes=unique(read('survey/district')['homes'],lambda h:h['name'])
 fleet=unique(read('survey/fleet'),lambda b:b['name'])
 wings=unique(read('survey/blocks')['wings'],lambda g:g['name'])
 roofs=unique(read('survey/backing'),lambda r:r['house'])
 city=read('atlas/city')
 layout=city['layout']
 groups=defaultdict(Counter)
 for k,x,y,z,a,g,*s in layout:groups[g][k]+=1
 require(set(homes)==set(plan['buildings']),'building coverage',set(homes)^set(plan['buildings']))
 require(set(wings)==set(plan['wings']),'return coverage',set(wings)^set(plan['wings']))
 briefs={}
 def add(name,host,mode,desc,survey):
  require(name not in briefs and (host in groups or host in homes),'unknown or duplicate host',name,host)
  b=pairs(plan['fields'],desc)
  require(all(b.values()) and all(len(v) and len(set(v))==len(v) for v in b['zonesByLevel']),'empty or duplicate zone',name)
  b.update(host=host,mode=mode,survey=survey,access=[],subject=host if host in homes else host+' district')
  if name in plan.get('occupancy',{}):b['occupancy']=plan['occupancy'][name]
  if name.startswith('Giovesse hut '):b['occupancy']=dict(state='inhabited',safe=True,settlement='Giovesse common')
  if mode=='link':
   parent=plan['connectFrom'][name]
   require(parent in homes and parent in survey.get('hosts',['Governor']),'invalid internal connection',name,parent)
   b['via']=parent
  briefs[name]=b
  return b
 for name,h in homes.items():
  survey={k:h[k] for k in ('centre','yaw','bays','levels','style','bearing','kit') if k in h}
  if 'bays' in h:survey['shellMetres']=[round(u*3.2,4) for u in h['bays']]
  if h.get('party'):survey['row']=h['party']['run']
  if name in roofs:survey['serviceRoof']=roofs[name]['key']
  if name.startswith('Governor'):survey['floorRise']=4.08
  elif h['levels']>1:survey['floorRise']=3.4
  b=add(name,name,'load' if h['doors'] else 'link',plan['buildings'][name],survey)
  require(len(b['zonesByLevel'])==h['levels'],'storey mismatch',name)
 for name,w in wings.items():
  b=add(name,name,'link',plan['wings'][name],{k:w[k] for k in ('hosts','levels','passage','footprint','area','z')})
  b['firstLevel']=int(w['passage'])
  require(len(b['zonesByLevel'])+b['firstLevel']==w['levels']<=homes[b['via']]['levels'],'wing conflicts with passage or adjacent floor',name)
 for name,(host,mode,*desc) in plan['other'].items():
  survey=fleet.get(host,dict(pieces=dict(groups[host])))
  add(name,host,mode,desc,survey)
 for name,v in fleet.items():
  if v['type'] in plan['openCraft']:
   add(name,name,'open',plan['openCraft'][v['type']],v)
  require(name in briefs,'vessel missing',name)
 require(set(plan['connectFrom'])=={n for n,b in briefs.items() if b['mode']=='link'},'internal link drift')
 for run in read('plans/arena')['runs']:
  require(run['uses']==briefs[run['name']]['zonesByLevel'][0],'radial stall programme changed',run['name'])
 portals(layout,homes,briefs)
 # The same operator registry drives the shell tests and the design register.
 # Resolve by ordinal and compare the independent interaction key and world pose.
 from roomset import rooms
 byOrdinal=unique([dict(a,brief=name) for name,b in briefs.items() for a in b['access']],lambda row:row['ordinal'])
 for trialName,trial in rooms(source=city).items():
  door=byOrdinal[trial['exteriorOrdinal']]
  name=door['brief'];b=briefs[name]
  require(door['slot']==trial['slot']==b.get('entrySlot') and trial['door']==door['piece'] and door['pose']==trial['exteriorPose'],'prototype entry mismatch',trialName)
  require('trial' not in b,'duplicate prototype',name)
  if 'draft' in trial:
   require(abs(trial['draft']-b['survey']['draft'])<.001,'hold draft mismatch',name)
  b['trial']=trial
  b['status']='prototype registered, enclosure and use require verification'
 for b in briefs.values():
  for a in b['access']:
   parent=briefs[b['via']] if b['mode']=='link' else b
   a['primarySlot']=parent['entrySlot']
 functions=sources(plan)
 actor=plan['actor']
 occupied={p:len(v) for p,v in plan['reservations'].items()}
 require(Counter(f['place'] for f in functions)==occupied,'missing placement briefs')
 def allowance(reserve,brief):
  require(all(reserve.values()),'empty reservation',brief)
  require(reserve['zone'] in sum(briefs[brief]['zonesByLevel'],[]),'unknown furnishing zone',brief,reserve['zone'])
  reserve.update(radiusM=actor['radiusUnits']/actor['unitsPerMetre'],heightM=actor['heightUnits']/actor['unitsPerMetre'],placement='separate Skyrim references',fit='actual object and animation bounds pending')
  return reserve
 for name,values in plan['furnishings'].items():
  briefs[name]['furnishing']=allowance(pairs(plan['furnishingFields'],values),name)
 for f in functions:
  f['reservation']=allowance(dict(zone=f['zone'],**pairs(plan['reserveFields'],plan['reservations'][f['place']][f['sequence']])),f['brief'])
  b=briefs[f['brief']]
  levels=[i for i,v in enumerate(b['zonesByLevel']) if f['zone'] in v]
  require(len(levels)==1,'missing or ambiguous service location',f)
  f['level']=levels[0]+b.get('firstLevel',0)
  b.setdefault('functions',[]).append([f['place'],f['sequence']])
 access=[a for b in briefs.values() for a in b['access']]
 require(len({a['slot'] for a in access})==len(access),'duplicate exterior slot')
 summary=dict(buildings=len(homes),wings=len(wings),vessels=len(fleet),briefs=len(briefs),modes=dict(Counter(b['mode'] for b in briefs.values())),interactions=dict(Counter(p['role'] for p in access)),functions=dict(Counter(f['place'] for f in functions)))
 enclosed={k:b['entrySlot'] for k,b in briefs.items() if 'entrySlot' in b}
 require(set(enclosed)<=set(plan['furnishings']),'furnishings missing',set(enclosed)-set(plan['furnishings']))
 summary['loadDestinations']=len(enclosed)
 summary['prototypes']=sum('trial' in b for b in briefs.values())
 summary['classifications']=dict(Counter(b['classification'] for b in briefs.values()))
 require(len(enclosed)==sum(p['role'] in ('entry','trap') for p in access),'load coverage')
 return dict(schema=1,basis=plan['basis'],sources=plan['sources'],scope=plan['scope'],actor=actor,summary=summary,loadDestinations=enclosed,briefs=briefs,functions=functions)

def write():
 data=schedule()
 (root/'survey/interiors.json').write_text(json.dumps(data,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
 print(json.dumps(data['summary']))
 return data

def index(db):
 """Extend the in-memory survey without claiming geometric rooms or inspection passes."""
 data=write()
 for definition in [
  'interior_brief(id TEXT PRIMARY KEY,host REFERENCES host,mode,status,brief_json)',
  'interior_access(slot PRIMARY KEY REFERENCES interaction,brief REFERENCES interior_brief,anchor_json)',
  'interior_function(place,seq,kind,brief REFERENCES interior_brief,level,zone,details_json,PRIMARY KEY(place,seq))',
  'interior_trial(brief PRIMARY KEY REFERENCES interior_brief,slot UNIQUE REFERENCES interior_access,operator,shell,return_json,arrival_json,views_json,status)',
  'interior_furnishing(brief PRIMARY KEY REFERENCES interior_brief,zone,game_references_json,actor_positions_json,radius_m,height_m,sweep,fit)',
  'interior_allowance(place,seq,fixed,game_references_json,actor_positions_json,radius_m,height_m,sweep,fit,PRIMARY KEY(place,seq),FOREIGN KEY(place,seq) REFERENCES interior_function(place,seq))',
  'interior_review(brief PRIMARY KEY REFERENCES interior_brief,exterior REFERENCES subject,required_test,status)']:
  db.execute('CREATE TABLE '+definition)
 hosts=dict(db.execute('SELECT label,id FROM host'))
 subjects=dict(db.execute("SELECT name,id FROM subject WHERE kind IN ('building','assembly','vessel')"))
 slots={s:(host,ordinal) for s,host,ordinal in db.execute('SELECT i.slot,i.host,p.ordinal FROM interaction i JOIN placement p ON p.id=i.placement WHERE i.signature=\'DOOR\' AND i.role!=\'swing\'')}  # same-cell swing leaves lead nowhere
 def dump(v):return json.dumps(v,separators=(',',':'),allow_nan=False)
 for name,b in data['briefs'].items():
  host=hosts[b['host']]
  db.execute('INSERT INTO interior_brief VALUES (?,?,?,?,?)',(name,host,b['mode'],b['status'],dump(b)))
  db.execute('INSERT INTO interior_review VALUES (?,?,?,?)',(name,subjects[b['subject']],b['test'],'pending'))
  if 'entrySlot' in b:
   r=b['furnishing']
   db.execute('INSERT INTO interior_furnishing VALUES (?,?,?,?,?,?,?,?)',(name,r['zone'],dump(r['gameReferences']),dump(r['actorPositions']),r['radiusM'],r['heightM'],r['sweep'],r['fit']))
  for a in b['access']:
   require(slots.pop(a['slot'])==(host,a['ordinal']),'almanac interaction mismatch',name,a)
   db.execute('INSERT INTO interior_access VALUES (?,?,?)',(a['slot'],name,dump(a)))
  if 'trial' in b:
   t=b['trial']
   db.execute('INSERT INTO interior_trial VALUES (?,?,?,?,?,?,?,?)',(name,t['slot'],t['operator'],t['shell'],dump(t['transform']),dump(t['arrival']),dump(t['views']),'pending'))
 require(not slots,'unmapped almanac slots',slots)
 for f in data['functions']:
  db.execute('INSERT INTO interior_function VALUES (?,?,?,?,?,?,?)',(*(f[k] for k in ('place','sequence','kind','brief','level','zone')),dump(f)))
  r=f['reservation']
  db.execute('INSERT INTO interior_allowance VALUES (?,?,?,?,?,?,?,?,?)',(f['place'],f['sequence'],r['fixed'],dump(r['gameReferences']),dump(r['actorPositions']),r['radiusM'],r['heightM'],r['sweep'],r['fit']))
 db.execute("CREATE VIEW enclosed_programme AS SELECT b.id,b.host,a.slot,b.status FROM interior_brief b JOIN interior_access a ON b.id=a.brief JOIN interaction i ON i.slot=a.slot WHERE i.role IN ('entry','trap')")
 return data['summary']

if __name__=='__main__':write()
