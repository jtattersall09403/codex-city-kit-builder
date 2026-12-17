"""Read service identifiers only. No art or executable imports from the project."""
import json,ast,sys
from pathlib import Path
from collections import Counter
from heraldry import service,silent,boards
def audit(root):
 db=root/'newworld/story/data/db'
 def records(path):
  for line in path.read_text().splitlines():
   if line.strip():yield json.loads(line)
 def keys(file,name):
  for x in ast.parse((root/'tools/places'/file).read_text()).body:
   if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')==name:return set(ast.literal_eval(x.value))
  raise ValueError(name)
 kinds={v['id']:v['group'] for v in records(db/'give_kind.jsonl')}
 canonical={k for k,g in kinds.items() if g not in ('combat','loot','resource')}
 allg=list(records(db/'place_give.jsonl'))
 vendors=keys('people.py','TRADE')
 other=keys('placemap.py','STATION_WORD')|keys('placemap.py','SERVICE_WORD')
 for file in ['npc_service','place_services']:
  other.update(row['value'] for row in records(root/'story/data/db'/(file+'.jsonl')))
 missing=sorted(((canonical|vendors|other)-service.keys()-silent)|({r['give_kind_id'] for r in allg}-kinds.keys()))
 if missing:raise ValueError('Decide how to treat '+str(missing))
 skills=json.loads((root/'tools/places/service_talk.json').read_text())['skill_names']
 by_kind=Counter(kinds[k] for k in canonical)
 assignments={'trader-general':'General store','trader-blacksmith':'Smithy','trader-innkeeper':'Bathhouse','trader-apothecary':'Herbalist'}
 layout=json.load(open('atlas/city.json'))['layout']
 sites=[]
 for name,*pose in layout:
  if name not in boards.values():continue
  faces=[k for k,*pos in layout if k.startswith('Mark') and pos==pose]
  if len(faces)!=1:raise ValueError((name,pose,faces))
  sites.append(dict(host=pose[4],board=name,emblem=faces[0],pose=pose))
 if sum(x[0].startswith('Mark') for x in layout)!=len(sites):raise ValueError('unpaired emblem')
 gideon=[]
 for r in allg:
  k=r['give_kind_id']
  if r['place_id']!='gideon' or k not in canonical:continue
  host=assignments.get(k)
  asset='Mark'+service[k] if k in service else None
  if host and sum(s['host']==host and s['emblem']==asset for s in sites)!=1:raise ValueError(host)
  gideon.append(dict(seq=r['seq'],service=k,option=asset,publicHost=host,policy='hidden' if k in silent else 'placed' if host else 'no separate advertisement'))
 print(dict(by_kind),len(vendors),'trade IDs,',len(set(skills.values())),'trainer disciplines,',len(gideon),'Gideon records,',len(sites),'fitted signs')
 return dict(canonical={k:kinds[k] for k in sorted(canonical)},vendors=sorted(vendors),aliases=sorted(other-canonical),trainer={k:'MarkLaurel' for k in skills},options={k:'Mark'+v for k,v in sorted(service.items())},suppressed=sorted(silent),gideon=gideon,fittings=sites)
if __name__=='__main__':
 Path('Review/services.json').write_text(json.dumps(audit(Path(sys.argv[1])),indent=2))
