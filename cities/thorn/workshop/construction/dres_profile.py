"""Compare draped ceiling and rib cross-sections against collision, in actual atlas metres."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import roomcheck


def measure(folder):
    atlas = folder/'atlas'
    model = json.loads((atlas/'city.json').read_text())
    shell = model['layout'][0][0]
    if shell != 'HomeThorn_Canal25':
        raise ValueError(shell)
    x = np.linspace(-4.45, 4.45, 891)
    y = np.linspace(-2.65, 2.65, 41)
    points = np.array([(i,j,1.6) for j in y for i in x], dtype='f')
    casts = np.zeros_like(points)
    casts[:,2] = 1
    def heights(tri):
        scene = EmbreeScene()
        keep = TriangleMesh(scene, np.ascontiguousarray(tri, dtype='f'))
        hits = scene.run(points, casts, output=1)
        if np.any(hits['geomID']<0):
            raise ValueError('open ceiling')
        return hits['tfar'] + points[:,2]
    collision = heights(roomcheck.geometry(atlas, model, 'collision'))
    def stats(v):
        return [round(float(k), 3) for k in np.percentile(v, [0,50,95,100])]
    report = dict(source={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sorted(atlas.glob('city*'))},
                  probe_count=len(points), bounds_m=[[-4.45,4.45],[-2.65,2.65]],
                  statistics=['min','median','p95','max'], collision_m=stats(collision))
    streams = []
    for level in ('0','1'):
        raw = np.memmap(atlas/f'city{level}.bin', mode='r', dtype='<f4').reshape(-1,8)
        verts = np.concatenate([raw[offset//32:offset//32+n,:3]
                                for _,offset,n in model['pieces'][shell][level]])
        z = heights(verts.reshape(-1,3,3))
        delta = (collision-z)*1000
        report[level]=dict(ceiling_m=stats(z), collision_minus_visual_mm=stats(delta),
                           abs_error_mm=stats(abs(delta)), over_30mm=int((abs(delta)>30).sum()),
                           outside_x_mm=round(float((abs(verts[:,0]).max()-4.8)*1000),3))
        streams.append(z)
    report['near_mid_abs_mm'] = stats(abs(streams[0]-streams[1])*1000)
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    args = cli.parse_args()
    print(json.dumps(measure(args.folder), indent=2))
