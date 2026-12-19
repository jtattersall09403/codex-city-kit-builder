"""Write an auditable pending list. A goal turn can never auto-sign visual acceptance."""
from pathlib import Path
import hashlib,json,subprocess,time,sys
root=Path(__file__).resolve().parents[1]
criteria={
 'package':'rebuild from a clean checkout using independent artwork, map and prose inputs, with no Gideon plan or baked city dependency, test variation, access, materials, inspection and transfer',
 'survey':'versioned city and interior data, stable interactions and tested agent queries',
 'services':'project taxonomy reconciled, swappable boards and double-sided badges, paired placement and visibility verified in game',
 'blocks':'each urban block, frontage transition, turn, rear court, curtain and hillside junction measured and compared at street and roof level',
 'placements':'every area and instance reviewed from all station views, including navigation, bearing, joining and visual detail',
 'boats':'researched moored fleet, port and reed settlements, access, ground clearance, paired large hull interiors',
 'dressing':'varied permanent attachments, angular and functional clearance, CONT references and in-game activation',
 'underground':'Giovesse trapdoor and researched multi-room dungeon, return routes and full interior scrutiny',
 'reuse':'independent settlement reconstruction for every family, end conditions and fit trials',
 'kit':'kit coverage and removal trials for each style, shape and joint',
 'map':'anchors, site extents, road and water trace residuals, terrain',
 'routes':'swept approach, thresholds, stairs, harbour, gate continuity',
 'relief':'texel density, DDS mip readback, tangent basis, vertex relief and UV audits',
 'nif':'all SSE meshes, collision, transforms, texture links and LOD read back independently',
 'budget':'matched Skyrim asset class counts and measured performance',
 'atlas':'desktop and mobile 3D, controls, locations and kit inspection tested',
 'skills':'both complete skill recipes and clean rebuild tested',
 'macro':'inspect 4 compass views and enlarged source regions with discrepancies resolved',
 'near':'visually inspect each family at player scale and 2/8/30 m, including joins and growth',
 'integration':'stage, game validation, traversal, navigation, distant and runtime checks',
 'interiors':'research, assemble, inspect, pair and test each functional interior across styles, sizes, rooms and floors, retest each after its exterior is accepted',
 'review':'final visual signoff against the request, no outstanding defects'}
def digest():
 h=hashlib.sha256()
 for folder in ['src','plans','skills','materials','Data','atlas','survey','ProjectDraft']:
  for p in sorted((root/folder).rglob('*')):
   if not p.is_file() or '__pycache__' in p.parts or p in (root/'plans/work.json',root/'atlas/work.json'):continue
   h.update(str(p.relative_to(root)).encode())
   with p.open('rb') as f:
    for buf in iter(lambda:f.read(1<<20),b''):h.update(buf)
 return h.hexdigest()
def check():
 import work
 pending={}
 try:
  ledger=work.publish(root,criteria)
  for row in ledger['items']:
   if row['status']!='verified':pending[row['id']]=row['next']
 except (OSError,ValueError,TypeError,KeyError) as error:
  pending['work']='Invalid or missing three-level register. '+str(error)
 key=digest()
 for item,meaning in criteria.items():
  path=root/'Review'/f'{item}.json'
  record=json.loads(path.read_text()) if path.exists() else {}
  if not (record.get('sha256')==key and record.get('passed') is True and record.get('evidence') and all((root/file).is_file() for file in record['evidence']) and record.get('findings') and not record.get('open')):pending[item]=meaning
 from register_review import verify
 if not verify():pending['placements']=criteria['placements']
 for base in [root,root/'ProjectDraft']:
  for mode in ['collision','render']:
   for name,flag in [('nav','passable'),('direct','continuous')]:
    report=base/'Review'/(name+'-'+mode+'.json')
    rows=json.loads(report.read_text()) if report.exists() else {}
    if not rows or not all(r[flag] for r in rows.values()):pending['routes']=criteria['routes']
  path=base/'Review/berths.json'
  fleet=json.loads(path.read_text()) if path.exists() else {}
  water=base/'Review'/'waterline.json'
  audit=json.loads(water.read_text()) if water.is_file() else {}
  if audit.get('failures')!=0 or not audit.get('checks') or audit.get('vessels')!=len(fleet):pending['boats']=criteria['boats']
  if not fleet or any(r['otherHulls'] or r['moorings']!=2 or r['underKeel']<=0 or r['intersect']>0 for r in fleet.values()):pending['boats']=criteria['boats']
  # Installed lines on catalogue bitts and the boarding gaps, measured on the packed scene.
  lines=base/'Review/moorings.json'
  tied=json.loads(lines.read_text()) if lines.is_file() else {}
  if tied.get('failures')!=0 or tied.get('vessels')!=len(fleet):pending['boats']=criteria['boats']
 for name,test,criterion in [('sight',lambda d:any(r['concerns'] for r in d.values()),'placements'),('refit',lambda d:d['untried'] or not d['trials'],'reuse')]:
  p=root/'Review'/(name+'.json')
  if not p.is_file() or not (d:=json.loads(p.read_text())) or test(d):pending[criterion]=criteria[criterion]
 state=dict(sha256=key,pending=pending,verified=not pending)
 (root/'Review/status.json').write_text(json.dumps(state,indent=2))
 print(key,list(pending),flush=True)
 return len(pending)
if __name__=='__main__':
 if '--watch' in sys.argv:
  last=None
  while True:
   stamp=max(f.stat().st_mtime_ns for d in ['src','plans','survey','skills','atlas','Review'] for f in (root/d).rglob('*') if f.is_file() and f.name!='status.json')
   if stamp!=last:
    last=stamp
    if not check():break
   time.sleep(30)
 else:sys.exit(bool(check()))
