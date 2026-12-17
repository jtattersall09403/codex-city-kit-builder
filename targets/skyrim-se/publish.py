"""Validate clean output folders before publishing the two independent site variants."""
from pathlib import Path
import csv,json,hashlib,struct,math
from PIL import Image
import reservations
from collections import Counter

def validate_slots(rows,refs,nif):
 expected=set()
 for row in rows:
  k=row['piece']
  role=reservations.PROXIES.get(k) or reservations.BAYS.get(k)
  assert role and row['role']==role and row['proxy']==(k in reservations.PROXIES),row
  assert row['status']=='reserved' and row['base'] is None and row['project_ref_id'] is None,row
  assert row['sig']==('CONT' if role=='strongbox' else 'FURN'),row
  assert row['id'] not in expected,row
  expected.add(row['id'])
  for kind in ('object','actor'):
   points=row[kind+'Corners']
   assert len(points)==8 and reservations.bounds(points)==row[kind+'Bounds'],row
 assert not any(reservations.excluded(k) for k in nif),'physical mesh for a planning proxy'
 assert all(r['type'] in ('STAT','DOOR') and not reservations.excluded(r['mesh']) for r in refs)
 assert all((r['type']=='DOOR')==bool(r.get('slot')) for r in refs)
 return expected

def validate(source,site,game):
 R=source/'Review'
 files=game/'meshes/Argonia/Gideon'
 txt=game/'textures/Argonia/Gideon'
 counts={}
 for mode in ('collision','render'):
  routes=json.loads((R/('nav-'+mode+'.json')).read_text())
  direct=json.loads((R/('direct-'+mode+'.json')).read_text())
  assert len(routes)>0 and all(p['passable'] for p in routes.values()),mode
  assert len(direct)>0 and all(p['continuous'] for p in direct.values()),mode
  counts[mode]=[len(routes),len(direct)]
 for key,lanes in json.loads((R/'support.json').read_text()).items():
  for lane in lanes:assert not lane['blocked'] and not lane['uncovered'] and lane['maxStep']<=32/70,(key,lane)
 for row in csv.DictReader((R/'texels.csv').open()):
  assert not int(row['zeroUV']) and not int(row['zeroArea']),row
 nif={row['mesh']:row for row in csv.DictReader((R/'readback.csv').open())}
 assert {p.stem for p in files.glob('*.nif')}==set(nif)
 for k,row in nif.items():
  assert float(row['minHalfUVArea2'])>0 and (files/(k+'.nif')).stat().st_size==int(row['bytes']),k
 dds={}
 for k in json.loads(Path('materials/index.json').read_text()):
  if k=='silt':continue
  for n in ['', '_n']:
   p=txt/(k+n+'.dds')
   data=p.read_bytes()
   assert data[:4]==b'DDS ' and data[84:88]==(b'DXT5' if n else b'DXT1')
   size=Image.open(p).width
   assert size in (2048,4096) and Image.open(p).height==size
   assert struct.unpack_from('<I',data,28)[0]==size.bit_length()
   if Path('materials',k+n+'.png').is_file():assert Image.open(Path('materials',k+n+'.png')).size==(size,size)
   assert p.stat().st_size==128+sum((16 if n else 8)*max(1,(size>>i)//4)**2 for i in range(size.bit_length()))
   dds[p.name]=hashlib.sha256(data).hexdigest()
 refs=json.loads((source/site/'placements.json').read_text())
 assert all(ref['mesh'] in nif for ref in refs)
 planned=json.loads((source/site/'reservations.json').read_text())
 reserved=validate_slots(planned,refs,nif)
 if site:
  city=json.loads((source/'atlas/city.json').read_text())
  assert reservations.generate(city)==planned,'stale reservation list'
  assert sum(k not in reservations.NO_MESH for k,*_ in city['layout'])==len(refs)
  assert sum(k in reservations.DOORS for k,*_ in city['layout'])==sum(r['type']=='DOOR' for r in refs)
 result=dict(reservations=dict(Counter(row['role'] for row in planned)),nifs=len(nif),dds=len(dds),placements=len(refs),journeys=counts,textureHashes=dds)
 if site=='':
  inter=json.loads((source/'interactions.json').read_text())
  records=[json.loads(r) for p in (source/'refs').glob('*.jsonl') for r in p.read_text().splitlines()]
  bases=json.loads((source/'bases.json').read_text())
  assert len(refs)==len(records)==len(set(row['id'] for row in records))
  assert all(row['cell']==[math.floor(q/4096) for q in row['pos'][:2]] for row in records)
  table={row['id']:row for row in records}
  assert reserved.isdisjoint(table) and reserved.isdisjoint(r['id'] for r in inter)
  assert not any(reservations.excluded(k) or base['sig'] not in ('STAT','DOOR') for k,base in bases.items())
  assert all(r['base'].split(':')[-1] in bases for r in records)
  assert len(inter)==sum(r['type']=='DOOR' for r in refs)
  origin=json.loads((source/'registration.json').read_text())['Gideon']['project']
  for entry in planned:
   assert entry==reservations.world(entry['survey'],origin,70,4096),entry
  for r in inter:
   assert r['sig']=='DOOR'
   assert bases[r['base']]['sig']==r['sig'] and table[r['id']]['base'].endswith(':'+r['base'])
  result['interactions']=len(inter)
 print(source,counts,len(refs),len(nif),len(dds))
 return result
if __name__=='__main__':
 import sys
 from tempfile import mkdtemp
 a,b=map(Path,sys.argv[1:])
 main=validate(Path('.'),'survey',a);proj=validate(b,'',b/'Data')
 assert main['textureHashes']==proj['textureHashes']
 def markers(path):
  rows=json.loads(path.read_text())
  return {(r['id'],r['slot'],r['role'],r['sig']) for r in rows}
 assert markers(Path('survey/reservations.json'))==markers(b/'reservations.json'),'project reservation mismatch'
 cache=Path(mkdtemp(dir='../scratch',prefix='preserved-'))
 if Path('Data/meshes').exists():Path('Data/meshes').rename(cache/'meshes')
 (a/'meshes').rename('Data/meshes')
 if Path('ProjectDraft').exists():Path('ProjectDraft').rename(cache/'ProjectDraft')
 b.rename('ProjectDraft')
 Path('Review/transfer.json').write_text(json.dumps(dict(survey=main,project=proj),indent=1))
