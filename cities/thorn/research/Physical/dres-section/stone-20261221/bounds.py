"""Measure all shell triangles after packing. No clipping or filtering by material."""
from pathlib import Path
import sys, json, hashlib
import numpy as np


def measure(root):
    atlas = root/'rooms/HomeThorn_Canal25/atlas'
    pack = json.loads((atlas/'city.json').read_bytes())
    result = {}
    for level in '01':
        path = atlas/f'city{level}.bin'
        vertices = np.memmap(path,mode='r',dtype='<f4').reshape(-1,8)
        stats = {}
        for m,o,n in pack['pieces']['HomeThorn_Canal25'][level]:
            rows = vertices[o//32:o//32+n].astype(float)
            assert np.isfinite(rows).all()
            points = rows[:,:3].reshape(-1,3,3)
            crosses = np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
            areas = np.linalg.norm(crosses,axis=1)/2
            encoded = rows[:,3:6].reshape(-1,3,3).mean(axis=1)
            dots = (crosses*encoded).sum(axis=1)
            outside = (np.abs(rows[:,:2])-[4.8,3.2])*1000
            stats[m] = dict(triangles=len(areas), minAreaMm2=float(areas.min()*1e6),
                            collapsed=int((areas<=1e-10).sum()), reversedNormals=int((dots<=0).sum()),
                            outsideByAxisMm=outside.max(axis=0).round(6).tolist(),
                            outsideOneMicron=int((outside.max(axis=1)>.001).sum()))
        result[level]=dict(mesh=hashlib.sha256(path.read_bytes()).hexdigest(), materials=stats)
    return result


if __name__=='__main__':
    print(json.dumps(measure(Path(sys.argv[1])),indent=1))
