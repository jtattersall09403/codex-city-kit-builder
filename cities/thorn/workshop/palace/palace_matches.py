from pathlib import Path
import json,sys
from corner_matches import pairs,sha
p=Path(sys.argv[1]).resolve()
rendered=json.loads((p/'receipt.json').read_text())
frames={k:v for k,v in rendered.items() if k.endswith('.jpg')}
for name,frame in frames.items():
    assert frame['image']==sha(p/name)
for name in ('hearing','roof','side','arcade','crest','main-stair',*(x for x in ('gallery-close','lower-left','lower-right') if x+'.jpg' in frames)):
    a,b=[frames[name+s] for s in ('.jpg','-grey.jpg')]
    for k in ('view','width','height','sunDirection','renderer','atlas','mesh'):
        assert a[k]==b[k],(k,name)
    assert not a['grey'] and b['grey'] and a['level']==b['level']==0
for name in ('hearing','crest',*(x for x in ('side','gallery-close') if x+'-mid.jpg' in frames)):
    a,b=[frames[name+s] for s in ('.jpg','-mid.jpg')]
    for k in ('view','width','height','sunDirection','renderer','atlas'):
        assert a[k]==b[k],(k,name)
    assert not a['grey'] and not b['grey'] and a['level']==0 and b['level']==1

import os
os.chdir(p)
output=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else p/'comparison';output.mkdir(exist_ok=False)
summary=pairs(p,output,frames)
(output/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
