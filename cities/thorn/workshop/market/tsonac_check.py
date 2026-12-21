"""From repository root after staging Thorn, run

PYTHONPATH=kits/thornmarsh:work/Thorn/src python cities/thorn/workshop/market/tsonac_check.py
"""
from pathlib import Path
import hashlib
import json
import os
import tempfile

import numpy as np

from clearance import triangles
from roomcheck import geometry
from roomkit import bake, read
from tsonac_bay import porch


def check():
    os.environ['KIT_PROFILE']='game'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        atlas = path/'atlas'
        key = 'TsonacPorch'
        city, counts = bake(path, {key:porch}, [[key,0,0,0,0,'Tsonac market',1,1,1]],
                            read('work/Thorn/materials/index.json'), interior=False)
        piece = city['pieces'][key]
        size = [3.2,4.4,2.7]
        receipt = dict(profile='game', piece=key, passageMetres=size,
                       hulls=len(piece['hulls']), sockets=piece['sockets'],
                       trianglesNearFar=counts, hashes={}, streams={})
        for i in (0,1):
            file = atlas/f'city{i}.bin'
            receipt['hashes'][file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
        distant = np.fromfile(atlas/'city1.bin','<f4').reshape(-1,3,8)[:,:,:3]
        for stream in ('render','collision','distant'):
            t = distant if stream=='distant' else geometry(atlas,city,stream)
            if not len(t) or not np.isfinite(t).all():
                raise ValueError(stream)
            centre = [0,1,1.35]
            collisions = triangles(t-centre,np.array(size)/2)
            # Two negative controls, a cut through a pier and through the lintel.
            controls = [int(triangles(t-c,np.array(size)/2).sum())
                        for c in ([1.6,1,1.35],[0,1,2.1])]
            if collisions.any() or not all(controls):
                raise AssertionError((stream,collisions.sum(),controls))
            bounds = np.array([t.min((0,1)),t.max((0,1))],float).round(4)
            if max(abs(bounds[:,0]))>3.2:
                raise ValueError('pitch exceeded',bounds)
            receipt['streams'][stream] = dict(bounds=bounds.tolist(),
                triangles=len(t), contacts=int(collisions.sum()),pierLintelControls=controls)
        if counts[1]>=counts[0] or len(piece['sockets'])!=2:
            raise ValueError('LOD or passage frames')
        return receipt


if __name__=='__main__':
    out = Path(__file__).resolve().parents[2]/'research/Physical/restart/tsonac.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(check(),indent=2)+'\n')
    print(out.read_text())
