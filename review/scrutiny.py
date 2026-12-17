"""Per-view immutable evidence and current review status. No automatic aesthetic approvals."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib,json,os,sys,csv
import dependencies
root=Path(__file__).resolve().parents[1]
R=root/'Review'
log=R/'actions.jsonl'
cells=[c+str(j+1) for j in range(3) for c in 'ABCD']
checks='scale silhouette relief texels materials supports joins purpose navigation lighting variation performance'.split()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build_hash():
 h=hashlib.sha256()
 for p in [root/k for k in ['atlas/city.json','atlas/city0.bin','atlas/city1.bin','src/light.py','src/render.py','src/film.py','src/export.py','src/writer.cpp']]+sorted((root/'materials').glob('*')):
  h.update(p.name.encode())
  if p.name=='render.py':h.update(dependencies.render_bytes(p))
  else:
   with p.open('rb') as stream:
    for data in iter(lambda:stream.read(1<<20),b''):h.update(data)
 # Account for all emitters in the build digest, and only sampled contributors
 # in each camera digest. A new socket selector can leave distant views intact.
 city=json.loads((root/'atlas/city.json').read_text())
 if 'pieces' in city:h.update(dependencies.key(sorted(dependencies.lamps(city))).encode())
 for script in ('src/filter.py','src/finish.py'):
  if (root/script).is_file():h.update((root/script).read_bytes())
 for path in dependencies.soil_paths(root/'src'):
  if path.is_file():h.update(path.name.encode());h.update(path.read_bytes())
 return h.hexdigest()
def fingerprint(revision,pose):return hashlib.sha256((revision+json.dumps(pose)).encode()).hexdigest()
def load():
 return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
def record(e):
 e['loggedUTC']=datetime.now(timezone.utc).isoformat()
 with log.open('a') as f:f.write(json.dumps(e,separators=(',',':'))+'\n')
def captured(view,file,pose,revision,**settings):
 p=Path(file)
 record(dict(type='capture',view=view,path=str(p.relative_to(root)),image=sha(p),revision=fingerprint(revision,pose),camera=pose,settings=settings,method=dependencies.METHOD,localKey=dependencies.for_capture(revision,pose,settings)))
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
def preview(event):
 # Only derive small previews from the exact logged render. Never publish source studies.
 src=(root/event['path']).resolve()
 if src.parent.parent!=R or src.parent.name.lower()=='studies' or src.suffix.lower()!='.png':return None
 try:
  if not src.is_file() or sha(src)!=event['image']:return None
  rel='previews/'+event['image']+'.jpg'
  dest=root/'atlas'/rel
  if not dest.is_file():
   from PIL import Image
   dest.parent.mkdir(exist_ok=True)
   with Image.open(src) as image:
    image.thumbnail((720,540))
    tmp=dest.with_suffix(f'.{os.getpid()}.tmp')
    image.convert('RGB').save(tmp,'JPEG',quality=88)
    os.replace(tmp,dest)
  return rel
 except (ImportError,OSError,ValueError):
  return None

def measurements():
 # Display-only. Omit older survey runs after a rebuild or camera edit.
 stamp=max((root/f).stat().st_mtime_ns for f in
           ['atlas/city.json','atlas/city0.bin','atlas/city1.bin','Review/register.json'])
 cameras=(root/'survey/checks.json').stat().st_mtime_ns
 sight,cost={},{}
 s=R/'sight.json'
 # sight.py writes final camera poses immediately after writing sight.json.
 if s.is_file() and s.stat().st_mtime_ns>=max(stamp,cameras-1_000_000_000):
  sight=json.loads(s.read_text())
 c=R/'views-cost.csv'
 if c.is_file() and c.stat().st_mtime_ns>=max(stamp,cameras):
  with c.open() as f:
   for row in csv.DictReader(f):
    cost[row['view']]={k:int(row[k]) for k in ('combinedTris','combinedShapes','nearTris','distantSourceTris')}
 return sight,cost

def notes(event,key,names):
 values=event.get(key,{})
 return {k:values[k] for k in names if isinstance(values.get(k),str) and values[k].strip()}

def observation(event,publish):
 grid=notes(event,'grid',cells)
 result=dict(path=event['path'],date=event['loggedUTC'],decision=event['decision'],
             cells=len(grid),grid=grid,checks=notes(event,'checks',checks),findings=event['findings'],
             issues=event.get('open',[]),reviewer=event.get('reviewer',''),source=event.get('source',''),
             retest=event.get('retest'),observedDimensions=event.get('observedDimensions'),
             revision=event.get('revision'),image=event['image'])
 if publish and grid:result['preview']=preview(event)
 return result

def report(publish=True):
 registry=json.loads((R/'register.json').read_text())
 poses=json.loads((root/'survey/checks.json').read_text())
 events=defaultdict(list)
 for e in load():events[e['view']].append(e)
 current=build_hash()
 catalog=dependencies.Catalog(current)
 sight,cost=measurements()
 result={};counts=Counter();cameras={}
 for key,item in registry.items():
  entries=[]
  for view in item['views']:
   if view in cameras:
    entries.append(cameras[view])
    continue
   actions=events[view];caps=[a for a in actions if a['type']=='capture'];reviews=[a for a in actions if a['type']=='inspection']
   cap=caps[-1] if caps else {}
   state,reason=catalog.classify(cap,poses[view])
   active=state in ('captured','retained')
   last=reviews[-1] if reviews else {}
   valid=active and last.get('revision')==cap.get('revision') and last.get('image')==cap.get('image')
   status='captured' if active else state
   if valid:status='pass' if sufficient(last) else 'rework' if last.get('open') else 'inspected'
   counts[status]+=1
   history=[observation(a,publish) for a in reviews]
   prior=history[-1]['cells'] if history else 0
   row=dict(view=view,status=status,renders=len(caps),inspections=len(reviews),
            retests=sum(bool(t.get('retest')) for t in reviews),
            grid=prior if valid else 0,priorGrid=prior,checks=len(history[-1]['checks']) if valid else 0,
            bestGrid=max((a['cells'] for a in history),default=0),
            bestChecks=max((len(a['checks']) for a in history),default=0),
            issues=last.get('open',[]),findings=last.get('findings',''),
            lastAttempt=cap.get('path',''),lastReview=last.get('path',''),
            reviewTime=last.get('loggedUTC',''),reviewer=last.get('reviewer',''),
            source=last.get('source',''),history=history,retained=state=='retained',reason=reason,
            pose=poses[view],sight=sight.get(view),cost=cost.get(view))
   if cap:
    row.update(captureTime=cap['loggedUTC'],settings=cap.get('settings',{}),
               revision=cap.get('revision'),image=cap['image'],capturePose=cap.get('camera'))
    if publish:row['preview']=preview(cap)
   cameras[view]=row
   entries.append(row)
  result[key]=dict(programme=item.get('programme'),subject=item['label'],kind=item['kind'],point=item.get('point'),
                   placements=item['placements'],views=entries,approved=bool(entries and all(v['status']=='pass' for v in entries)),
                   placementCount=len(item['placements']))
 rows=cameras.values()
 totals=dict(subjects=len(result),approved=sum(item['approved'] for item in result.values()),
             views=len(cameras),states=dict(counts),inspections=sum(v['inspections'] for v in rows),
             coverage=len(set(i for item in registry.values() for i in item['placements'])),revision=current,
             rendered=sum(bool(v['renders']) for v in rows),reviewed=sum(bool(v['inspections']) for v in rows),
             renders=sum(v['renders'] for v in rows),retained=sum(v['retained'] for v in rows),
             fullGrids=sum(v['bestGrid']==12 for v in rows),fullChecks=sum(v['bestChecks']==12 for v in rows),
             sightMeasured=sum(bool(v['sight']) for v in rows),costMeasured=sum(bool(v['cost']) for v in rows))
 if publish:
  data=json.dumps(dict(totals=totals,items=result),separators=(',',':'))
  for path in [R/'scrutiny.json',root/'atlas/scrutiny.json']:
   tmp=path.with_suffix(f'.{os.getpid()}.partial');tmp.write_text(data);os.replace(tmp,path)
  with open(R/'scrutiny.csv','w') as f:
   columns='subject kind approved view status renders inspections retests grid priorGrid checks issues findings lastAttempt lastReview reviewer reviewTime source bestGrid bestChecks retained captureTime reason'.split()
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
