"""Check lens provenance against the final counter buffers and the bare control."""
from pathlib import Path
from hashlib import sha256
import json

root = Path(__file__).resolve().parent
for profile in ('game', 'source', 'empty'):
    folder = root/profile
    basis = 'game' if profile == 'empty' else profile
    ceiling = json.loads((root/basis/'ceiling.json').read_text())['source']
    for p in sorted(folder.glob('*-grey.jpg')):
        grey, finish = [p, p.with_name(p.name.replace('-grey', ''))]
        a,b = [json.loads(x.with_suffix('.json').read_text()) for x in (grey,finish)]
        assert a['grey'] and not b['grey']
        for k in ('atlas','mesh','view','level','width','height','placed','triangles','renderer'):
            assert a[k] == b[k], (p,k)
        for v,f in ((a,grey),(b,finish)):
            assert v['image'] == sha256(f.read_bytes()).hexdigest()
            assert not v['missing']
            assert v['placed'] == (2 if profile=='empty' else 3)
            assert (v['mesh']==ceiling['city%d.bin'%v['level']]) == (profile=='empty')
        if p.name.startswith('Bay'):
            if profile=='game' and a['level']==0:
                view = a['view']
            assert a['view']==view
        print(profile, p.name, a['triangles'], a['mesh'][:12])
