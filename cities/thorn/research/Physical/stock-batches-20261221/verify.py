"""Recheck all stored stock frames and source hashes without rebuilding the geometry."""
from pathlib import Path
from hashlib import sha256
import json
from PIL import Image
root=Path(__file__).resolve().parent
kit=root.parents[4]/'kits/thornmarsh'
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
def read(path):
    return json.loads(path.read_bytes())
def frames():
    n=0
    for p in sorted(root.rglob('*-grey.jpg')):
        q=p.with_name(p.stem[:-5]+'.jpg')
        a,b=[read(i.with_suffix('.json')) for i in (p,q)]
        assert a['grey'] and not b['grey']
        for field in ('view','atlas','mesh','covered','width','height','triangles','level','sunDirection','ambientSamples','renderer'):
            assert a[field]==b[field],(field,p)
        for path,rec in [(p,a),(q,b)]:
            assert rec['image']==digest(path) and not rec['missing'],path
            with Image.open(path) as frame:
                assert frame.size==(rec['width'],rec['height'])
                frame.verify()
        assert not a['materials'] and sum(v['pixels'] for v in b['materials'].values())==a['covered']
        n+=1
    return n
def main():
    f=root/'furnishing'
    hashes=read(f/'contacts/source-hashes.json')
    for i,ver in enumerate(['initial','second','third'],1):
        folder=f/('v'+str(i))
        report=read(f/'contacts'/(ver+'.json'))
        assert bool(report['failures'])==(i<3)
        for name,h in hashes[ver].items():
            file=(kit if name=='wall_stock.py' and i==3 else f/'v1' if name=='batch.py' and i==2 else folder)/name
            assert digest(file)==h,file
        frame=read(folder/'Walls-0.json')
        assert report['files']['city.json']==frame['atlas']
        assert report['files']['city0.bin']==frame['mesh']
    assert digest(f/'mat/pinned.py')==digest(kit/'dres_tally.py')
    count=frames()
    assert count==23,count
    print(count,'paired grey and textured cameras. Three bench revisions verified.')
if __name__=='__main__':
    main()
