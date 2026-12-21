"""Run python cities/thorn/workshop/market/silt_check.py from a checkout with Thorn prepared."""
import json
from pathlib import Path
import sys

import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT = Path(__file__).resolve().parents[4]
STAGE = ROOT/'work/Thorn'
sys.path[:0] = [str(ROOT/'kits/thornmarsh'), str(STAGE/'src')]
from fabric import Fabric
from silt_way import build


def seam(mesh, x):
    # Compare exposed ends including facings and exact material chart phase.
    # The mud skirt at each end is entirely buried in the wearing course.
    result = {}
    for mat, points in mesh.items():
        if mat == 'earth':
            assert np.all(points[points[:,0] == x,2] < -.017)
            continue
        edge = points[points[:,0] == x,1:].astype(float)
        edge[:,5:] -= np.floor(edge[:,5:] + .00001)
        result[mat] = np.unique(edge.round(5),axis=0)
    return result


def check(variant, lod, meta, baseline):
    f = Fabric(f'SiltWay{variant}', lod, profile='game')
    build(f, variant)
    mesh = f.pack(meta)
    scene = EmbreeScene()
    handles = []
    costs = {}
    for mat, points in mesh.items():
        assert np.isfinite(points).all()
        assert (abs(points[:,:2]) <= [4.,3.]).all()
        tri = np.ascontiguousarray(points[:,:3].reshape(-1,3,3))
        handles.append(TriangleMesh(scene,tri))
        costs[mat] = len(tri)
    assert len(f.hulls) == 1
    hull = f.hulls[0]
    assert hull[:6] == [0.,0.,-.155,8.,6.,.31]
    np.testing.assert_equal(hull[6:], np.eye(3).ravel())
    for end in [-4,4]:
        profile = seam(mesh,end)
        if not baseline:
            baseline.update(profile)
        assert profile.keys() == baseline.keys()
        for mat, values in profile.items():
            np.testing.assert_allclose(values, baseline[mat], atol=.000011)
    # Compare the first visible surface with the continuous collision box
    # top. Include the entire spillway and the support by each shop door.
    x,y = np.mgrid[-3.99:4:.02,-2.99:3:.02].reshape(2,-1)
    origins = np.column_stack([x,y,np.ones_like(x)]).astype('f')
    hits = scene.run(origins,np.tile(np.array([0,0,-1],'f'),(len(x),1)),output=1)
    ids = hits['geomID']
    assert min(ids) >= 0
    delta = (1-hits['tfar'] - (hull[2]+hull[5]/2))*1000
    trough = abs(y+1.5) < .09
    assert min(delta[trough]) > -67 and max(delta[trough]) < -50
    assert max(abs(delta[abs(y+1.5) > .12])) < 58
    assert max(abs(delta[abs(y) > 2.96])) < 2
    visible = {mat:int(np.sum(ids==i)) for i,mat in enumerate(mesh)}
    assert visible['earth'] > 8000 and visible['setts'] > 6000
    return dict(variant=variant, lod=lod, triangles=sum(costs.values()), byMaterial=costs,
                collisionBoxes=len(f.hulls), rays=len(x), visibleHits=visible,
                visualMinusCollisionMM=[round(float(a),3) for a in (min(delta),max(delta))])


def main():
    meta = json.loads((STAGE/'materials/index.json').read_text())
    baseline = {}
    results = [check(variant,lod,meta,baseline) for variant in (0,1) for lod in (0,1)]
    report = dict(profile='game', footprintMetres=[8,6], wheelGaugeMetres=1.372,
                  openChannelWidthMetres=.21, samplePitchMM=20, results=results,
                  equalEndProfiles=8, checks=['XYZ translated to join','normal','UV modulo repeat'],
                  scope='Directly packed kit triangles and box supports. No game traversal test.')
    print(json.dumps(report,indent=2))
    out = Path(__file__).resolve().parents[2]/'research/Physical/restart/silt.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    main()
