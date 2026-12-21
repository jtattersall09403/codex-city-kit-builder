"""Independent before/after assertions for carved cistern belt mid patch."""
import json,hashlib
from pathlib import Path
NEW=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
baseline=read(NEW/'prebelt-replay.json')
old=read(NEW/'prebelt-carved.json')
new=read(NEW/'carved.json')
original_old=read(NEW/'original-before.json')
original_new=read(NEW/'original.json')
keys=('atlas','streams','sockets')
assert all(baseline[k]==old[k] for k in keys), 'Before control mismatched'
assert all(original_old[k]==original_new[k] for k in keys), 'Original default changed'
assert old['atlas']['city0.bin']==new['atlas']['city0.bin']
assert old['sockets']==new['sockets']
assert old['streams']['near']==new['streams']['near']
assert old['streams']['collision']==new['streams']['collision']
assert all(old['streams']['mid'][k]==new['streams']['mid'][k] for k in ('seats','outlets'))
assert new['streams']['mid']['tris']-old['streams']['mid']['tris']==8*2*3*12
assert old['atlas']['city1.bin']!=new['atlas']['city1.bin']
assert not any(n['blockedSegments'] for n in new['streams']['mid']['outlets'])
assert all(n['waterDepth_m']>.25 for n in new['streams']['mid']['outlets'])
assert not any(new['streams']['mid']['seats'].values())
near_images={}
for name in old['views']:
 if name.endswith('-mid.jpg'):continue
 assert sha(NEW/name)==old['views'][name]['image']==new['views'][name]['image']
 near_images[name]=new['views'][name]['image']
ret=dict(source=new['source'], originalDefaultUnchanged=True, carvedBeforeReproduced=True,
         nearUnchanged=True, collisionUnchanged=True, socketsUnchanged=True, hydraulicAndSeatUnchanged=True,
         oldMidTriangles=old['streams']['mid']['tris'], newMidTriangles=new['streams']['mid']['tris'],
         additionalMidTriangles=new['streams']['mid']['tris']-old['streams']['mid']['tris'],
         nearImages=near_images, scope='Carved variant retains 48 low-poly patina belt blocks at forced mid; native water effects not bound.')
p=NEW/'integrated.json'
if p.exists():
 iold=read(NEW/'prebelt-integrated.json')
 inew=read(p)
 assert iold['control']==inew['control']
 assert iold['counts'][0]==inew['counts'][0] and inew['counts'][1]-iold['counts'][1]==576
 assert iold['atlasHashes']['city0.bin']==inew['atlasHashes']['city0.bin']
 for k in ('eastFit','recast','stations','users','userYaw','streams'):
  assert iold['checks'][k]==inew['checks'][k], k
 ret.update(integratedNearUnchanged=True,integratedChecksUnchanged=True, oldIntegrated=iold['counts'],newIntegrated=inew['counts'])
 ret['integratedNearImages']={}
 for name in iold['views']['files']:
  if name.endswith('-mid.jpg'):continue
  assert sha(NEW/name)==iold['views']['files'][name]['image']==inew['views']['files'][name]['image'],name
  ret['integratedNearImages'][name]=inew['views']['files'][name]['image']
assert ret==read(NEW/'mid-belt-comparison.json')
print(json.dumps(ret,indent=1))
