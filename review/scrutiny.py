"""Per-view immutable evidence and current review status. No automatic aesthetic approvals."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib,json,os,sys,csv
root=Path(__file__).resolve().parents[1]
R=root/'Review'
log=R/'actions.jsonl'
cells=[c+str(j+1) for j in range(3) for c in 'ABCD']
checks='scale silhouette relief texels materials supports joins purpose navigation lighting variation performance'.split()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build_hash():
 h=hashlib.sha256()
 for p in [root/k for k in ['atlas/city.json','atlas/city0.bin','atlas/city1.bin','src/light.py','src/render.py','src/film.py','src/export.py','src/writer.cpp']]+sorted((root/'materials').glob('*')):
  h.update(p.name.encode());h.update(p.read_bytes())
 return h.hexdigest()
def fingerprint(revision,pose):return hashlib.sha256((revision+json.dumps(pose)).encode()).hexdigest()
def load():
 return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
def record(e):
 e['loggedUTC']=datetime.now(timezone.utc).isoformat()
 with log.open('a') as f:f.write(json.dumps(e,separators=(',',':'))+'\n')
def captured(view,file,pose,revision,**settings):
 p=Path(file)
 record(dict(type='capture',view=view,path=str(p.relative_to(root)),image=sha(p),revision=fingerprint(revision,pose),camera=pose,settings=settings))
def observed(e):
 history=load()
 cap=next(a for a in reversed(history) if a['type']=='capture' and a['path']==e['path'])
 assert e['decision'] in ('rework','inspected','pass') and e['findings'].strip() and e['reviewer'].strip()
 assert cap['image']==sha(root/cap['path'])
 e.update(type='inspection',view=cap['view'],image=cap['image'],revision=cap['revision'])
 for k,file in e.get('evidence',{}).items():assert (root/file).is_file()
 if e['decision']=='pass':
  e['proof']={k:sha(root/f) for k,f in e['evidence'].items()}
  if not sufficient(e):raise ValueError('missing review evidence')
 record(e)
def sufficient(e):
 if e.get('decision')!='pass' or not e.get('revision') or e.get('open',True):return False
 if not all(isinstance(e.get('checks',{}).get(k),str) and e['checks'][k].strip() for k in checks):return False
 if not all(e.get('grid',{}).get(k,'').strip() for k in cells):return False
 if len(set(e['grid'].values()))<12:return False
 if not e.get('source') or not e.get('observedDimensions') or not e.get('retest'):return False
 for role in ['reference','comparison','metrics','route','neutral','contact',*cells]:
  file=root/e.get('evidence',{}).get(role,'')
  if not file.is_file() or sha(file)!=e.get('proof',{}).get(role):return False
 return True
def backfill():
 # No inference of inspection, camera or current revision for an untracked old render.
 seen={(a['path'],a['image']) for a in load() if a['type']=='capture'}
 for p in sorted(R.glob('*/*.png')):
  if p.parent.name=='Studies':continue
  key=str(p.relative_to(root)),sha(p)
  if key not in seen:record(dict(type='capture',path=key[0],image=key[1],view=p.stem,revision=None,settings={'legacy':True}))
def report(publish=True):
 registry=json.loads((R/'register.json').read_text())
 poses=json.loads((root/'survey/checks.json').read_text())
 events=defaultdict(list)
 for e in load():events[e['view']].append(e)
 result={};counts=Counter();tally=set()
 current=build_hash()
 for key,item in registry.items():
  entries=[]
  for view in item['views']:
   target=fingerprint(current,poses[view])
   actions=events[view];caps=[a for a in actions if a['type']=='capture'];reviews=[a for a in actions if a['type']=='inspection']
   cap=caps[-1] if caps else {}
   active=bool(cap and cap.get('revision')==target and (root/cap['path']).is_file() and sha(root/cap['path'])==cap['image'])
   last=reviews[-1] if reviews else {}
   valid=active and last.get('revision')==target and last.get('image')==cap.get('image')
   status='unseen' if not caps else 'captured' if active else 'stale'
   if valid:status='pass' if sufficient(last) else 'rework' if last.get('open') else 'inspected'
   if view not in tally:counts[status]+=1;tally.add(view)
   entries.append(dict(view=view,status=status,renders=len(caps),inspections=len(reviews),retests=sum(bool(t.get('retest')) for t in reviews),grid=len(last.get('grid',{})) if valid else 0,priorGrid=len(last.get('grid',{})),checks=len(last.get('checks',{})) if valid else 0,issues=last.get('open',[]),findings=last.get('findings',''),lastAttempt=cap.get('path',''),lastReview=last.get('path',''),reviewTime=last.get('loggedUTC',''),reviewer=last.get('reviewer',''),source=last.get('source',''),history=[dict(path=a['path'],date=a['loggedUTC'],decision=a['decision'],cells=len(a.get('grid',{})),findings=a['findings']) for a in reviews]))
  result[key]=dict(programme=item.get('programme'),subject=item['label'],kind=item['kind'],views=entries,approved=bool(entries and all(v['status']=='pass' for v in entries)),placementCount=len(item['placements']))
 totals=dict(subjects=len(result),approved=sum(item['approved'] for item in result.values()),views=sum(counts.values()),states=dict(counts),inspections=sum(a['type']=='inspection' for key in tally for a in events[key]),coverage=len(set(i for item in registry.values() for i in item['placements'])),revision=current)
 if publish:
  for path in [R/'scrutiny.json',root/'atlas/scrutiny.json']:
   tmp=path.with_suffix('.partial');tmp.write_text(json.dumps(dict(totals=totals,items=result),separators=(',',':')));os.replace(tmp,path)
  with open(R/'scrutiny.csv','w') as f:
   columns='subject kind approved view status renders inspections retests grid priorGrid checks issues findings lastAttempt lastReview reviewer reviewTime source'.split()
   w=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore');w.writeheader()
   for item in result.values():
    for v in item['views']:w.writerow({**item,**v})
 return totals
def passed():
 r=report(False)
 return r['subjects']>0 and r['approved']==r['subjects'] and r['coverage']==len(json.loads((root/'atlas/city.json').read_text())['layout'])
if __name__=='__main__':
 if 'legacy' in sys.argv:backfill()
 if 'record' in sys.argv:observed(json.load(sys.stdin))
 print(report())
