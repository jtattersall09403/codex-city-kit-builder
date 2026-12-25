"""Check the image receipts and camera pairs. Run from a staged work/Thorn."""
from pathlib import Path
import json, hashlib,sys
root=Path(__file__).resolve().parent
def digest(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def read(f):return json.loads(f.read_bytes())
atlas=Path('atlas')
survey=Path('survey/views.json')
views=read(survey)
sha={p.name:digest(p) for p in [survey,atlas/'city.json',atlas/'city1.bin',root/'sweep.py',Path('src/thorn_lens.py'),Path('src/stock_lens.py')]}
source=read(atlas/'city.json')
tri=sum(n//3 for piece,*_ in source['layout'] for _,_,n in source['pieces'][piece]['1'])
pairs=[]
for p in sorted(root.glob('*-full.json')):
    if p.name.endswith('-grey-full.json'):continue
    q=p.with_name(p.name.replace('-full.json','-grey-full.json'))
    if not q.exists():continue
    a,b=read(p),read(q)
    for f,r in [(p,a),(q,b)]:
        assert r['triangles']==tri and len(source['layout'])==r['placements']
        assert r['image']==digest(f.with_suffix('.jpg'))
        assert r['sourceMesh']==sha['city1.bin'] and r['sourceAtlas']==sha['city.json']
        assert r['renderer']==sha['thorn_lens.py'] and r['groupingScript']==sha['sweep.py']
        assert r['survey']==sha['views.json']
        assert r['level']==1 and r['gameCapture']==False
        if r['surveyKey'] in views: assert r['view']==views[r['surveyKey']]
        assert not r['missing']
    for k in ('width','height','level','view','covered','mesh','atlas','sunDirection','diagnosticSeaLevel','ambientSamples','reverse'):
        assert a[k]==b[k],(k,p.name)
    assert not a['grey'] and b['grey'] and not b['materials']
    assert a['covered']==sum(mat['pixels'] for mat in a['materials'].values())
    pairs.append(dict(name=a['surveyKey'],view=a['view'],cameraOrigin=a['cameraOrigin'],covered=a['covered'],texture=a['image'],grey=b['image']))
print('matched',len(pairs),[row['name'] for row in pairs])
(root/'pairs.json').write_text(json.dumps(dict(inputs=sha,cut='legacy compact city forced mid, offline',placed=len(source['layout']),triangles=tri,pairs=pairs),indent=1)+'\n')
