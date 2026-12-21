from pathlib import Path
import json,sys
from corner_matches import pairs,sha
p=Path(sys.argv[1]).resolve()
rendered=json.loads((p/'receipt.json').read_text())
frames={k:v for k,v in rendered.items() if k.endswith('.jpg')}
for name,frame in frames.items():
    assert frame['image']==sha(p/name)
for name in ('hearing','roof','side','arcade','crest','main-stair'):
    a,b=[frames[name+s] for s in ('.jpg','-grey.jpg')]
    for k in ('view','width','height','sunDirection','renderer','atlas','mesh'):
        assert a[k]==b[k],(k,name)
    assert not a['grey'] and b['grey'] and a['level']==b['level']==0
for name in ('hearing','crest'):
    a,b=[frames[name+s] for s in ('.jpg','-mid.jpg')]
    for k in ('view','width','height','sunDirection','renderer','atlas'):
        assert a[k]==b[k],(k,name)
    assert not a['grey'] and not b['grey'] and a['level']==0 and b['level']==1

import os
output=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else p/'comparison'
os.chdir(p)
output.mkdir(exist_ok=False)
summary=pairs(p,output,frames)
(output/'pairs.json').write_text(json.dumps(summary,indent=1)+'\n')
# The compact checked-in receipt records exact native PNG crop and source hashes.
# Absolute paths in the full temporary archive may differ after relocation.
expected=json.loads((p/'native-pairs.json').read_text())
import correspondence
for variant in ('finish','grey'):
    manifest=correspondence.verify(output/variant)
    for key,v in manifest['cells'].items():
        prior=expected[variant]['cells'][key]
        for field,actual in [('studyTileSHA256',v['referenceTile']['sha256']),
                             ('actualTileSHA256',v['actualTile']['sha256']),
                             ('sourceSHA256',v['source']['sha256']),
                             ('zoomSHA256',v['zoom']['sha256'])]:
            assert prior[field]==actual, (variant,key,field)
print('All 24 native zoom and source crops verified')
