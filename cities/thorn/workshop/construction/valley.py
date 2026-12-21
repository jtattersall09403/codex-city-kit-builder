"""Measure the two packed roofs separately along each valley in metres."""
import json
from pathlib import Path
import tempfile

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

import envelope
from high_gable import Cut
from joint_study import isolate
from thorn_lens import digest


def field(c):
    n = 6 if c.temple else 9
    xs = np.linspace(0,c.width,n+1)
    # Probe just inside both edges of every board and through its middle.
    x = (xs[:-1,None]+np.linspace(.005,c.width/n-.005,43)).ravel()
    x = np.r_[-x[::-1],x]
    y = np.interp(abs(x),xs,[c.end(u) for u in xs])
    # Include the course beneath the valley. The cut line is only the
    # search centre. Neither sampled height comes from the drawing.
    y = y[:,None]+np.arange(-.75,.151,.005)
    return np.broadcast_to(x[:,None],y.shape),y


def depths(mesh,x,y):
    scene = EmbreeScene()
    solid = TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    xyz = np.column_stack([x.ravel(),y.ravel(),np.zeros(x.size)]).astype('f')
    def height(z,sign,missing):
        xyz[:,2] = z
        ray = np.zeros_like(xyz)
        ray[:,2] = sign
        hit = scene.run(xyz,ray,output=1)
        return np.where(hit['geomID']>=0,z+sign*hit['tfar'],missing).reshape(x.shape)
    return height(-2.,1,np.inf),height(8.,-1,-np.inf)


def measure(root,b,stream,withdraw=0.):
    c = Cut(b['style']=='temple')
    source = json.loads((root/'city.json').read_bytes())
    x,y = field(c)
    layers = []
    for gable in (False,True):
        model = dict(source)
        model['layout'] = [r for r in source['layout'] if
                           (r[0].endswith('Gable') if gable else r[0].startswith('TmFold'))]
        for piece in model['pieces'].values():
            for level in ('0','1'):
                piece[level] = [batch for batch in piece[level] if batch[0]=='smoked']
            piece['hulls'] = [h for h in piece['hulls'] if h[5]<.2 and h[4]>.5]
        # Use independent batches so a wall, post or ridge ornament cannot
        # mask a missing roof or supply a spurious contact.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'city.json').write_text(json.dumps(model))
            for i in (0,1):
                name = f'city{i}.bin'
                (p/name).symlink_to((root/name).resolve())
            mesh = envelope.geometry(p,stream)
        mesh += [0,1.6*b['d']-(withdraw if gable else 0),-6.8]
        layers.append(depths(mesh,x,y))
    (lo,hi),(a,z) = layers
    overlap = np.minimum(z,hi)-np.maximum(a,lo)
    good = overlap>=.02
    # Longest uninterrupted strip per section, not the sum of islands.
    run = np.zeros(len(x),int)
    longest = run.copy()
    for column in good.T:
        run = np.where(column,run+1,0)
        longest = np.maximum(longest,run)
    span = np.maximum(0,longest-1)*5
    failed = span<50
    return dict(sections=len(span),failed=int(failed.sum()),minMm=int(min(span)),
                medianMm=float(np.median(span)),maxMm=int(max(span)),
                worstX=round(float(x[span.argmin(),0]),4),
                perBoardMm=span.reshape(-1,43).min(1).tolist())


def run(root):
    atlas = root/'atlas'
    buildings = {b['id']:b for b in json.loads((root/'survey/plan.json').read_bytes())['buildings']}
    report = dict(script=digest(Path(__file__)),atlas=digest(atlas/'city.json'),
                  binaries=[digest(atlas/f'city{i}.bin') for i in (0,1)],hosts={})
    for host in ('SaintRoris','ThornPalace'):
        with tempfile.TemporaryDirectory() as tmp:
            isolate(atlas,Path(tmp),host,buildings)
            rows = report['hosts'][host] = {}
            for stream in ('render','far','collision'):
                rows[stream] = measure(Path(tmp),buildings[host],stream)
                print(host,stream,rows[stream])
    (root/'Review/valley.json').write_text(json.dumps(report,indent=1)+'\n')
    if any(r['failed'] for rows in report['hosts'].values() for r in rows.values()):
        raise ValueError('Short valley bearing')


if __name__=='__main__':
    run(Path.cwd())
