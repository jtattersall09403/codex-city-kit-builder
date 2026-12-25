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

def validate_assets(R,files,txt):
 masked=set()
 with (R/'texels.csv').open() as data:
  for row in csv.DictReader(data):
   if row['material'] in ('leafcards','ricecards'):masked.add(row['material'])
   assert not int(row['zeroUV']) and not int(row['zeroArea']),row
 with (R/'readback.csv').open() as data:
  nif={row['mesh']:row for row in csv.DictReader(data)}
 assert {p.stem for p in files.glob('*.nif')}==set(nif)
 for k,row in nif.items():
  assert float(row['minHalfUVArea2'])>0 and (files/(k+'.nif')).stat().st_size==int(row['bytes']),k
 dds={}
 index=json.loads(Path('materials/index.json').read_text())
 cards={k:int(row['cutoutTris']) for k,row in nif.items() if int(row.get('cutoutTris',0))}
 if bool(masked)!=bool(cards):raise ValueError('Masked source and packed shapes disagree')
 if cards:
  import leaf_transfer
  from packcheck import decode
  decode.cache_clear()
  index.update({m:[1.] for m in masked})
  for m in masked:leaf_transfer.validate_dds(txt,m)
  observed=set()
  for k,count in cards.items():
   shapes=decode(files/(k+'.nif'))[0]
   present={m for m in shapes if m in leaf_transfer.KEYS}
   observed.update(present)
   if sum(len(shapes[m]) for m in present)!=3*count:
    raise ValueError((k,'wrong cutout triangle count'))
  if observed!=masked:raise ValueError('Cutout material selection differs')
 for k in index:
  if k=='silt':continue
  for n in ['', '_n']:
   p=txt/(k+n+'.dds')
   data=p.read_bytes()
   bc3=bool(n) or k in ('leafcards','ricecards')
   assert data[:4]==b'DDS ' and data[84:88]==(b'DXT5' if bc3 else b'DXT1')
   with Image.open(p) as image:
    size=image.width
    assert size in (2048,4096) and image.height==size
   assert struct.unpack_from('<I',data,28)[0]==size.bit_length()
   native=Path('materials',k+n+'.png')
   if native.is_file():
    with Image.open(native) as image:assert image.size==(size,size)
   assert p.stat().st_size==128+sum((16 if bc3 else 8)*max(1,(size>>i)//4)**2 for i in range(size.bit_length()))
   dds[p.name]=hashlib.sha256(data).hexdigest()
 return nif,dds,cards

def validate(source,site,game,namespace='gideon'):
 R=source/'Review'
 # Meshes live under the site namespace (pack.mesh_folder). Textures are the shared Argonia/Gideon library.
 files=game/'meshes/Argonia'/namespace.capitalize()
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
 nif,dds,cards=validate_assets(R,files,txt)
 refs=json.loads((source/site/'placements.json').read_text())
 assert all(ref['mesh'] in nif for ref in refs)
 planned=json.loads((source/site/'reservations.json').read_text())
 reserved=validate_slots(planned,refs,nif)
 if site:
  city=json.loads((source/'atlas/city.json').read_text())
  assert reservations.generate(city,namespace=namespace,atlas=source/'atlas')==planned,'stale reservation list'
  assert sum(k not in reservations.NO_MESH for k,*_ in city['layout'])==len(refs)
  doors=reservations.door_roles(city)
  assert sum(k in doors for k,*_ in city['layout'])==sum(r['type']=='DOOR' for r in refs)
 result=dict(reservations=dict(Counter(row['role'] for row in planned)),nifs=len(nif),dds=len(dds),placements=len(refs),journeys=counts,textureHashes=dds)
 if cards:result['cutoutTriangles']=cards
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
  origin=json.loads((source/'registration.json').read_text())[namespace.capitalize()]['project']
  for entry in planned:
   assert entry==reservations.world(entry['survey'],origin,70,4096),entry
  for r in inter:
   assert r['sig']=='DOOR'
   assert bases[r['base']]['sig']==r['sig'] and table[r['id']]['base'].endswith(':'+r['base'])
  result['interactions']=len(inter)
 print(source,counts,len(refs),len(nif),len(dds))
 return result
if __name__=='__main__':
 import argparse,shutil,os
 from tempfile import mkdtemp
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('data',type=Path);cli.add_argument('project',type=Path)
 cli.add_argument('--source',type=Path,default=Path('.'),help='packed survey site written by pack.py. Defaults to the modular survey')
 cli.add_argument('--namespace',default=os.environ.get('SITE_NAMESPACE','gideon'),help='site namespace (default SITE_NAMESPACE, set by transfer.sh, else gideon): meshes under meshes/Argonia/<Namespace>, the registration entry <Namespace>')
 args=cli.parse_args()
 a,b,packed=args.data,args.project,args.source
 main=validate(packed,'survey',a,args.namespace);proj=validate(b,'',b/'Data',args.namespace)
 grouped=packed.resolve()!=Path('.').resolve()
 if (b/'groups.json').is_file()!=grouped:raise ValueError('Survey and project must both be packed or both modular')
 import surface_bake
 keys=set(json.loads(Path('materials/index.json').read_bytes()))
 keys.update(k.removesuffix('.dds') for k in main['textureHashes'] if k in ('leafcards.dds','ricecards.dds'))
 try:
  surface_bake.verify(keys,staged=(main['textureHashes'],proj['textureHashes']))
 except ValueError as error:
  raise SystemExit(str(error))
 if main['textureHashes']!=proj['textureHashes']:raise ValueError('DDS registration mismatch')
 assert main.get('cutoutTriangles')==proj.get('cutoutTriangles'),'foliage differs between registrations'
 def markers(path):
  rows=json.loads(path.read_text())
  return {(r['id'],r['slot'],r['role'],r['sig']) for r in rows}
 assert markers(Path('survey/reservations.json'))==markers(b/'reservations.json'),'project reservation mismatch'
 cache=Path(mkdtemp(dir='../scratch',prefix='preserved-'))
 if Path('Data/meshes').exists():Path('Data/meshes').rename(cache/'meshes')
 (a/'meshes').rename('Data/meshes')
 if Path('ProjectDraft').exists():Path('ProjectDraft').rename(cache/'ProjectDraft')
 b.rename('ProjectDraft')
 # Data/meshes, survey/placements.json and Review/readback.csv always describe the same export.
 # survey/groups.json maps each packed placement to its rows in the editable atlas.
 Path('survey/groups.json').unlink(missing_ok=True)
 pack=None
 if grouped:
  for name in ('survey/placements.json','survey/groups.json','Review/readback.csv','Review/pack.json','Review/pack-views.csv','Review/packcheck.json','Review/packing.json'):
   shutil.copyfile(packed/name,name)
  pack=json.loads(Path('Review/pack.json').read_text())
  pack=dict(policy=pack['policy'],modular=pack['modular'],packed=pack['packed'],readback=pack['readback']['verified'])
 Path('Review/transfer.json').write_text(json.dumps(dict(survey=main,project=proj,pack=pack),indent=1))
