"""Pylon passage. Run at repo root, KIT_PROFILE=game PYTHONPATH=kits/thornmarsh:work/Thorn/src."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import os

import numpy as np

import clearance
import dres_crown
import roomcheck
import roomkit


def inspect(temp):
    key = 'DresCrown'
    meta = Path('work/Thorn/materials/index.json')
    model, counts = roomkit.bake(temp,{key:dres_crown.crown},
                                [[key,0,0,0,0,'Dres crown',1,1,1]],roomkit.read(meta),interior=False)
    piece = model['pieces'][key]
    report = dict(generator=hashlib.sha256(Path(dres_crown.__file__).read_bytes()).hexdigest(),
                  profile='game', triangles=counts, hulls=len(piece['hulls']),
                  sockets=piece['sockets'], bounds=[], passage={})
    atlas = temp/'atlas'
    for i in (0,1):
        v = np.fromfile(atlas/f'city{i}.bin',dtype='<f4').reshape(-1,8)
        assert np.isfinite(v).all()
        assert np.max(np.abs(v[:,0]))<3.006 and 11.64<v[:,2].max()<11.71
        report['bounds'].append([a(v[:,:3],axis=0).astype(float).round(4).tolist()
                                 for a in (np.min,np.max)])
    for mode in ('render','collision'):
        mesh = roomcheck.geometry(atlas,model,mode)
        def hit(centre,radius):
            return bool(clearance.triangles(mesh-centre,np.array(radius)).any())
        for x in (-1.43,0,1.43):
            for y in (.01,1.2,2.4,3.6,4.79):
                assert hit([x,y,0],[.001,.001,.00001])
        for x in (-1.55,1.55):
            assert hit([x,2.4,1.12],[.06,.092,.03])
        assert not hit([0,2.4,1.391],[1.45,3.,1.39])
        assert not hit([0,2.4,2.901],[.38,3.,2.9])
        assert hit([0,2.4,6.8],[.02,.17,.085])
        report['passage'][mode] = dict(clearWidth=2.9, height=2.78, axialClearance=[.76,5.8],
                                        floorProbes=15, jambsAndPeakDetected=True)
    return report


if __name__=='__main__':
    assert os.environ['KIT_PROFILE']=='game'
    with TemporaryDirectory() as folder:
        result = inspect(Path(folder))
    out = Path(__file__).resolve().parents[2]/'research/Physical/restart/crown.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    roomkit.write(out,result)
    print(result)
