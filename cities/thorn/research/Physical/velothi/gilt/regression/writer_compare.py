import argparse,hashlib,importlib.util,struct,json,subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import finish,stock_refresh,relief,soiling,solids
p=Path.cwd()
cli=argparse.ArgumentParser(description='Compare existing shader profiles, scale tables and exact legacy NIF bytes. Run from candidate root with candidate modules on PYTHONPATH.')
cli.add_argument('--before-root',type=Path,required=True)
cli.add_argument('--before-writer',type=Path,required=True)
cli.add_argument('--after-writer',type=Path,required=True)
args=cli.parse_args()
before=args.before_root.resolve()
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
old=load('finish_old',before/'kits/materials/finish.py')
assert {k:v for k,v in finish.profiles.items() if k!='gilt'}==old.profiles
assert finish.refreshed_fields()==old.refreshed_fields()==stock_refresh.CHOICES
assert all(finish.game(k)==old.game(k) for k in old.profiles)
for name,oldfile,values in [('relief','kits/core/relief.py','lookup'),('soiling','kits/materials/soiling.py','MATERIALS')]:
 m=load(name+'_old',before/oldfile)
 new=globals()[name]
 assert {k:v for k,v in getattr(new,values).items() if k!='gilt'}==getattr(m,values)
assert solids.OPAQUE-{'gilt'}==load('solids_old',p.parent/'city/kits/core/solids.py').OPAQUE
scales=json.loads((p/'kits/materials/scales.json').read_text())
assert {k:v for k,v in scales.items() if k!='gilt'}==json.loads((before/'kits/materials/scales.json').read_text())
def stream(mode):
 keys=list(old.profiles)+['leafcards']
 seq=bytearray(struct.pack('<I',len(keys)))
 def txt(s):seq.extend(struct.pack('<I',len(s)));seq.extend(s.encode())
 for k in keys:
  txt(k)
  expected=old.game('leaf' if k=='leafcards' else k)
  seq.extend(struct.pack('<2f',*expected))
  painted=mode=='--finish-v2' or mode=='--finish-v3' and k in ('oak','bronze','redcedar')
  if mode=='--finish-v3':
   txt(old.substrate(k));seq.extend(struct.pack('<I',painted))
  seq.extend(struct.pack('<2I',3,1))
  seq.extend(struct.pack('<9f',0,0,0,1,0,0,0,1,0))
  seq.extend(struct.pack('<6f',0,0,1,0,0,1))
  seq.extend(struct.pack('<9f',0,0,1,0,0,1,0,0,1))
  if painted:seq.extend(bytes([10,20,30,50,75,100,150,200,250]))
  seq.extend(struct.pack('<3H',0,1,2))
 seq.extend(struct.pack('<I',0))
 return seq
result={}
with TemporaryDirectory() as temp:
 for mode in ('--finish-v1','--finish-v2','--finish-v3','--lod'):
  paths=[]
  for writer,path in [(args.before_writer,Path(temp)/'before.nif'),(args.after_writer,Path(temp)/'after.nif')]:
   subprocess.run([str(writer.resolve()),str(path),mode],input=stream(mode),check=True)
   paths.append(path)
  data=paths[0].read_bytes();other=paths[1].read_bytes()
  assert data==other,(mode,len(data),len(other))
  result[mode]={'byteIdentical':True,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'shapes':len(old.profiles)+1}
  for path in paths:path.unlink()
print(json.dumps({'defaultFields':list(stock_refresh.CHOICES),'oldProfiles':len(old.profiles),'equalScaleMetadata':len(scales)-1,'writer':result},indent=2))
