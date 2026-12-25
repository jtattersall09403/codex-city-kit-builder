"""Verify same-cut matched native archive, repeat in actual near and mid."""
from pathlib import Path
import json,sys,os
from hashlib import sha256
import correspondence
def digest(p):return sha256(Path(p).read_bytes()).hexdigest()
def run(folder,out):
    folder=Path(folder).resolve();out=Path(out).resolve();out.mkdir(exist_ok=False)
    receipt=json.loads((folder/'receipt.json').read_text())
    frames={k:v for k,v in receipt.items() if k.endswith('.jpg')}
    frames.update(json.loads((folder/'palace-context.json').read_text())['views'])
    source=json.loads((folder/'matches.json').read_text())
    for k,v in frames.items():assert digest(folder/k)==v['image'],k
    for stem in ('palace','foot','oblique'):
        keys=[stem+s+'.jpg' for s in ('','-grey','-mid','-mid-grey')]
        group=[frames[k] for k in keys]
        for field in ('view','width','height','sunDirection','renderer','atlas'):
            assert all(q[field]==group[0][field] for q in group),(stem,field)
        for i,v in enumerate(group):
            assert v['grey']==bool(i%2) and v['level']==i//2
    os.chdir(folder); native={}
    for name,suffix in [('near-finish',''),('near-grey','-grey'),('mid-finish','-mid'),('mid-grey','-mid-grey')]:
        items=json.loads(json.dumps(source))
        for k,v in items.items():v['image']=v['image'].replace('.jpg',suffix+'.jpg')
        path=out/(name+'.json');path.write_text(json.dumps(items,indent=1)+'\n')
        correspondence.run(folder/'study.jpg',path,out/name)
        m=correspondence.verify(out/name)
        native[name]={q:v for q,v in m.items() if q in ('study','counts','missing','unavailable','coordinates')}
        native[name]['study'].pop('path',None);native[name]['cells']={}
        for c,v in m['cells'].items():
            assert v['status']=='matched'
            native[name]['cells'][c]={k:v[k] for k in ('status','studyBox','actualBox','feature','defects','note','image')}
            native[name]['cells'][c].update(studyTileSHA256=v['referenceTile']['sha256'],actualTileSHA256=v['actualTile']['sha256'],zoomSHA256=v['zoom']['sha256'],sourceSHA256=v['source']['sha256'])
        print(name,m['counts'])
    (out/'native-pairs.json').write_text(json.dumps(native,indent=1)+'\n')
if __name__=='__main__':run(sys.argv[1],sys.argv[2])
