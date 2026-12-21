"""Measure the two-lift factor bay and a separately placed stock load leaf.
Run from repository root with KIT_PROFILE=game PYTHONPATH=kits/thornmarsh:work/Thorn/src.
"""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import clearance
import dres_bay
import headroom
import roomcheck
import roomkit
import streets


def inspect(temp):
    meta = Path('work/Thorn/materials/index.json')
    key = 'DresFactor'
    row = [key, 0, 0, 0, 0, 'Dres shop', 1, 1, 1]
    model, counts = roomkit.bake(temp, {key:dres_bay.factor, 'Leaf':streets.leaf},
                               [row, ['Leaf',0,0,0,0,'Load',1,1,1]],
                               roomkit.read(meta), interior=False)
    piece = model['pieces'][key]
    socket, = [v for v in piece['sockets'] if v[0]=='load']
    assert np.allclose(socket[1:], [0, .455, 0, 0])
    model['layout'][1][1:5] = socket[1:]
    report = dict(profile='game', sockets=piece['sockets'], hulls=len(piece['hulls']),
                  generator=hashlib.sha256(Path(dres_bay.__file__).read_bytes()).hexdigest(),
                  materialIndex=hashlib.sha256(meta.read_bytes()).hexdigest(),
                  withLeafTriangles=counts, cuts={}, passage={})
    atlas = temp/'atlas'
    for level in ('0','1'):
        v = np.fromfile(atlas/f'city{level}.bin', dtype='<f4').reshape(-1,8)
        count = sum(n for m,i,n in piece[level])
        assert np.isfinite(v).all()
        assert np.max(np.abs(v[:count,0])) <= dres_bay.BAY+.006
        report['cuts'][level] = dict(triangles=count//3, sections=len(piece[level]),
                                     bounds=[a(v[:count,:3],axis=0).astype(float).round(4).tolist()
                                             for a in (np.min,np.max)])
    for mode in ('render','collision'):
        wall = roomcheck.geometry(atlas, dict(model,layout=[row]), mode)
        leaf = roomcheck.geometry(atlas, dict(model,layout=model['layout'][1:]), mode)
        def hit(mesh, centre, radius):
            return bool(clearance.triangles(mesh-centre,np.array(radius)).any())
        # Probe the bed separately, then lift the open volume 1 mm
        # to exclude the intended coplanar floor contact in SAT.
        for x in (-.725,0,.725):
            for y in (.005,.265,.53,.795,1.055):
                assert hit(wall,[x,y,0],[.001,.001,.00001])
        centre = [0., 0., 1.111]
        extent = [.725, 1.6, 1.11]
        assert not hit(wall, centre, extent)
        assert hit(leaf, centre, extent)
        assert hit(wall, [.82, 0., 1.1], [.01,1.6,.01])
        assert hit(wall, [0., 0., 2.34], [.01,1.6,.01])
        assert not hit(wall,[0.,-.83,headroom.HEIGHT/2],[3.2,headroom.RADIUS,headroom.HEIGHT/2])
        assert not hit(wall,[0.,.455,1.14],[.742,.10,1.12])
        report['passage'][mode] = dict(throughClearMetres=[1.45, 2.22],
                                        acrossClearMetres=[2*headroom.RADIUS,headroom.HEIGHT],
                                        sillAtZeroProbes=15, centreBlockedWithLeaf=True, jambAndHeaderDetected=True)
    return report


if __name__=='__main__':
    import os
    assert os.getenv('KIT_PROFILE')=='game'
    with TemporaryDirectory() as tmp:
        result = inspect(Path(tmp))
    dest = Path(__file__).resolve().parents[2]/'research/Physical/restart/dres.json'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(dest,result['cuts'])
