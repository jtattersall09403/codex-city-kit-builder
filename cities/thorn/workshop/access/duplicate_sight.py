"""Locate potentially visible, coincident faces in occupied room shells.

Run python src/duplicate_sight.py Review/coincidences.json in the staged kit.
Use actual near and distant triangles, including the door assembly. A clear
probe from any eye flags a face for inspection even if it faces away.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np

import edge_audit
import envelope
import roomcheck
from thorn_lens import digest


def probe(mesh,eyes,faces):
    scene = EmbreeScene()
    keep = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    weights = np.array([[1/3]*3]+[[.8 if i==j else .1 for i in range(3)] for j in range(3)])
    targets = (weights@faces).reshape(-1,3)
    visible = []
    for key,eye in eyes.items():
        origin = np.tile(np.array(eye,'f'),(len(targets),1))
        d = targets-origin
        length = np.linalg.norm(d,axis=1)
        if length.min()<.001:
            raise ValueError(('Eye on face',key))
        ray = np.ascontiguousarray(d/length[:,None],'f')
        hit = scene.run(origin,ray,output=1)
        reach = (hit['geomID']<0)|(hit['tfar']>=length-.001)
        visible.append(reach.reshape(-1,4))
    return np.stack(visible)


def audit(root):
    report = dict(script=digest(Path(__file__)),groups={},byRoom={})
    counts = {}
    rooms = root/'atlas/rooms'
    for job in json.loads((rooms/'index.json').read_bytes()).values():
        key = job['shell']
        folder = rooms/key/'atlas'
        rev = roomcheck.digest([folder/n for n in ('city.json','city0.bin','city1.bin')])
        if rev!=job['revision']:
            raise ValueError(('Stale room',key))
        model = json.loads((folder/'city.json').read_bytes())
        row, = [r for r in model['layout'] if r[0]==key]
        if row[1:5]!=[0]*4 or row[6:]!=[1]*3:
            raise ValueError(('Expected unit shell at origin',key))
        eyes = {'@arrival':np.add(job['arrival'][:3],[0,0,1.5]),
                **{k:v[0] for k,v in job['views'].items()}}
        for cut,stream in enumerate(('render','far')):
            buf = np.fromfile(folder/f'city{cut}.bin','<f4').reshape(-1,8)
            batches = model['pieces'][key][str(cut)]
            xyz = np.concatenate([buf[o//32:o//32+n,:3] for _,o,n in batches])
            sizes = [n for _,o,n in batches]
            groups = edge_audit.duplicates(xyz,sizes,edge_audit.classify(xyz,sizes))
            if not groups:
                continue
            targets = xyz.reshape(-1,3,3)[[faces[0] for faces,mats in groups]]
            vis = probe(envelope.geometry(folder,stream),eyes,targets)
            cases = []
            for i,(faces,mats) in enumerate(groups):
                mat = ' + '.join(sorted({batches[m][0] for m in mats}))
                name = stream+' / '+mat
                c = counts.setdefault(name,Counter(groups=0,visible=0,rays=0,clear=0))
                c.update(groups=1,visible=int(vis[:,i].any()),rays=vis[:,i].size,clear=int(vis[:,i].sum()))
                if vis[:,i].any():
                    cases.append(dict(faces=faces,materials=mat,eyes=[k for j,k in enumerate(eyes)
                                                                      if vis[j,i].any()]))
            report['byRoom'][key+'/'+stream] = dict(revision=rev,groups=len(groups),exposed=cases)
    report['groups'] = counts
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    out = cli.parse_args().output
    report = audit(Path.cwd())
    out.write_text(json.dumps(report,indent=1,sort_keys=True)+'\n')
    print(report['groups'])
