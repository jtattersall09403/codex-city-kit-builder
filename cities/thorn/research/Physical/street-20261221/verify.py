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
    rigs=read(root/'native/readback.json')['rigs']
    assert frames()==18
    for folder in ('Standard','Narrow34'):
        expected=rigs[folder]['inputs']
        views=read(root/folder/'views.json')
        for camera,view in views.items():
            for cut in ([0] if camera=='Back' else [0,1]):
                info=read(root/folder/f'{camera}-{cut}.json')
                assert info['view']==view and info['level']==cut
                assert info['mesh']==expected[f'city{cut}.bin']
                assert info['atlas']==expected['city.json']
                assert info['reverse']==0
    print('18 matched pairs correspond to both native export inputs')
if __name__=='__main__':
    main()
