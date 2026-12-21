"""Measure the UV fibre (positive V) direction at unobstructed board tops."""
import json
from pathlib import Path
import sys
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh


def axes(root):
    result = {}
    info = json.loads((root/'city.json').read_bytes())['pieces']['DresLedgerShelfCompact']
    for lod in ('0','1'):
        data = np.memmap(root/f'city{lod}.bin','<f4','r').reshape(-1,8)
        start, count = next((i//32, n) for m,i,n in info[lod] if m == 'oak')
        mesh = data[start:start+count].reshape(-1,3,8)
        scene = EmbreeScene()
        geom = TriangleMesh(scene,np.ascontiguousarray(mesh[:,:,:3]))
        result[lod] = {}
        for z in (.34,.86,1.40):
            rays = np.array([[x,y,z+.028] for x in np.linspace(-.34,.34,17)
                             for y in np.linspace(-.17,.157,9)],'f')
            hit = scene.run(rays,np.tile(np.array([0,0,-1],'f'),(len(rays),1)),output=1)
            assert (hit['geomID'] == 0).all() and np.max(abs(hit['tfar']-.028))<.0015
            tri = mesh[hit['primID']].astype(float)
            d = tri[:,1:]-tri[:,:1]
            v = np.linalg.solve(d[:,:,6:8],d[:,:,:3])[:,1,:]
            # Grain direction is unoriented. Compare its plan projection with the span.
            angles = np.degrees(np.arctan2(abs(v[:,1]),abs(v[:,0])))
            result[lod][z] = dict(samples=len(rays), degreesFromSpan=np.percentile(angles,[0,50,100]).tolist())
    return result


if __name__=='__main__':
    print(json.dumps(axes(Path(sys.argv[1])), indent=2))
