"""Workshop-native comparisons; underground illustration scope stays unavailable."""
from pathlib import Path
import json,os
import correspondence
from corner_matches import pairs
P=Path(__file__).parent
r=P/'results'
frames={}
for f in ('integrated','detail'):
    j=json.loads((r/(f+'.json')).read_text())
    for name,v in j['views'].items():
        assert v['atlas']==j['atlas']['city.json']
        assert v['mesh']==j['atlas'][f"city{v['level']}.bin"]
        frames[name]=v
for key,v in frames.items():
    from hashlib import sha256
    assert sha256((r/key).read_bytes()).hexdigest()==v['image']
    if not v['grey'] and v['level']==0:
        other=frames[key.replace('.jpg','-grey.jpg')]
        assert all(other[f]==v[f] for f in ('view','width','height','atlas','mesh','sunDirection','renderer'))
out=P/'pairs';out.mkdir()
os.chdir(r)
summary=pairs(r,out,frames,study='../study.jpg',assignments='../matches.json')
for mode in ('finish','grey'):
    m=correspondence.verify(out/mode)
    summary[mode+'Counts']=m['counts']
(out/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
