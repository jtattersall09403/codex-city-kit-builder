from pathlib import Path
from hashlib import sha256
import json
from PIL import Image
root=Path(__file__).resolve().parent
def verify(p,h):
    assert sha256(p.read_bytes()).hexdigest()==h,p
    with Image.open(p) as im: im.verify()
def read(p):return json.loads(p.read_bytes())
rooms=root/'rooms'
keys=[]
for key in ['city','canal-a','canal-b','fort-ships','first']:
    sheet=read(rooms/(key+'.json'))
    verify(rooms/(key+'.jpg'),sheet['sha256'])
    for item in sheet['sheets']:
        r=read(rooms/item)
        verify((rooms/item).with_suffix('.jpg'),r['jpegSha'])
        assert not r['missing'] and not r['grey'] and r['level']==0
        if key!='first':keys.append(r['shell'])
assert len(keys)==len(set(keys))==52
pairs=read(root/'city/pairs.json')['pairs']
for pair in pairs:
    for suffix,k in [('-grey','grey'),('','texture')]:
        p=root/'city'/(pair['name']+suffix+'-full.jpg')
        verify(p,pair[k])
        r=read(p.with_suffix('.json'))
        assert r['view']==pair['view'] and not r['missing']
assert len(pairs)>=5
for model in ['ordinary','second']:
    r=read(root/'roof'/model/'report.json')
    assert r['fixedBefore']==r['fixedAfter']
print(len(keys),'rooms',len(pairs),'legacy exterior pairs, both roof controls verified')
