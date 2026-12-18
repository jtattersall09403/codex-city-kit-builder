"""Read service identifiers only. No art or executable imports from the project."""
import json,ast,sys
from pathlib import Path
from collections import Counter
from heraldry import service,silent,boards,mark_for
def survey(layout,offers,hosts,*,marks=None):
 """Separate sign poses, service instances and advertised hosts.
 Keys in hosts may be individual sequence numbers for repeated services.
 Pass only public-facing service categories to offers. Hidden keys and
 explicitly quiet assignments retain their own offer records.
 """
 sites=[];used=set()
 for i,(name,*pose) in enumerate(layout):
  if name not in boards.values():continue
  matches=[j for j,(k,*pos) in enumerate(layout) if k.startswith('Mark') and pos==pose]
  if len(matches)!=1 or matches[0] in used:raise ValueError((name,pose,matches))
  j=matches[0];used.add(j)
  sites.append(dict(host=pose[4],board=name,emblem=layout[j][0],pose=pose))
 if used!={j for j,r in enumerate(layout)if r[0].startswith('Mark')}:raise ValueError('unpaired emblem')
 rows=[];seen=set();assigned=set()
 for r in offers:
  seq=r['seq'];k=r['give_kind_id']
  if seq in seen:raise ValueError(('Duplicate service sequence',seq))
  seen.add(seq)
  host=hosts.get(seq,hosts.get(k))
  asset=mark_for(k,marks)
  if host is not None:
   if not host or asset is None or sum(s['host']==host and s['emblem']==asset for s in sites)!=1:
    raise ValueError(('Invalid service assignment',seq,k,host))
   assigned.add(seq if seq in hosts else k)
  rows.append(dict(seq=seq,service=k,option=asset,publicHost=host,policy='hidden' if asset is None else 'placed' if host else 'no separate advertisement'))
 if set(hosts)!=assigned:raise ValueError(('Unused sign assignments',set(hosts)-assigned))
 return sites,rows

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
 sites,gideon=survey(layout,[r for r in allg if r['place_id']=='gideon' and r['give_kind_id'] in canonical],assignments)
 print(dict(by_kind),len(vendors),'trade IDs,',len(set(skills.values())),'trainer disciplines,',len(gideon),'Gideon records,',len(sites),'fitted signs')
 return dict(canonical={k:kinds[k] for k in sorted(canonical)},vendors=sorted(vendors),aliases=sorted(other-canonical),trainer={k:'MarkLaurel' for k in skills},options={k:'Mark'+v for k,v in sorted(service.items())},suppressed=sorted(silent),gideon=gideon,fittings=sites)
if __name__=='__main__':
 Path('Review/services.json').write_text(json.dumps(audit(Path(sys.argv[1])),indent=2))
