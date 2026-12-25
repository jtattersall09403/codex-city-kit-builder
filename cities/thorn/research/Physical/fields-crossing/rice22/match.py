"""Workshop replay: both matching camera passes of actual masked foliage."""
from pathlib import Path
import json,os,hashlib
import correspondence
from corner_matches import pairs
P=Path(__file__).resolve().parent
r=P/'results'/'first'
j=json.loads((r/'views.json').read_text())
frames={k:v for k,v in j['views'].items() if k.split('.')[0].split('-')[0] in ('eye','close')}
for k,v in frames.items():
    assert hashlib.sha256((r/k).read_bytes()).hexdigest()==v['image']
    assert j['atlas']['city.json']==v['atlas'] and j['atlas'][f"city{v['level']}.bin"]==v['mesh']
for key in ('eye','close','eye-mid'):
    a,b=frames[key+'.jpg'],frames[key+'-grey.jpg']
    assert a['grey']==False and b['grey']==True
    for k in ('view','width','height','atlas','mesh','sunDirection','renderer','alphaSHA256'):assert a[k]==b[k],(key,k)
for k in ('view','width','height','atlas','sunDirection','renderer','alphaSHA256'):
    assert frames['eye.jpg'][k]==frames['eye-mid.jpg'][k]
out=P/'pairs';out.mkdir()
os.chdir(r)
summary=pairs(r,out,frames,study='../../../rice21/study/study.jpg',assignments='../../matches.json')
for mode in ('finish','grey'):
    m=correspondence.verify(out/mode)
    summary[mode+'Counts']=m['counts']
(out/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
