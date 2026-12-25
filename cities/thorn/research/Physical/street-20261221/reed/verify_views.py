"""Check the observed Line and Back pairs against the corresponding chart report."""
from pathlib import Path
from hashlib import sha256
import json,sys

root=Path(sys.argv[1])
report=json.loads(Path(sys.argv[2]).read_bytes())
out={}
for folder,key in [('Standard','ReedStandard'),('Narrow34','ReedNarrow')]:
    for view,lod in [('Line',0),('Line',1),('Back',0)]:
        axis=None
        for mode in ('-grey',''):
            name=folder+'/'+view+'-'+str(lod)+mode
            p=root/(name+'.json')
            row=json.loads(p.read_bytes())
            assert row['image']==sha256(p.with_suffix('.jpg').read_bytes()).hexdigest()
            assert row['atlas']==report[key]['atlas'] and row['mesh']==report[key]['cuts'][lod]['mesh']
            assert row['grey']==bool(mode) and row['level']==lod and not row['missing']
            data={k:row[k] for k in ('view','width','height','renderer','sunDirection','covered','reverse')}
            if axis is not None:assert data==axis
            axis=data
            out[name]=dict(**data,image=row['image'],receipt=sha256(p.read_bytes()).hexdigest())
print(json.dumps(out,indent=2))
