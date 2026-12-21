"""Probe actual atlas and native working surfaces across three widths and both cuts."""
from pathlib import Path
import sys, hashlib, json
import numpy as np
import packcheck
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(root, fixture, lod):
    data = json.loads((root/'native/native.json').read_bytes())
    receipt = data['fixtures'][fixture]['native'][str(lod)]
    path = root/'native/meshes'/receipt['mesh']
    assert digest(path) == receipt['sha256']
    nif, _, _ = packcheck.decode(path)
    return nif


def axes(mesh, half, samples):
    result = {}
    scene = EmbreeScene()
    geom = TriangleMesh(scene, np.ascontiguousarray(mesh[:,:,:3], 'f'))
    for z in (.34, .86, 1.40):
        rays = np.array([[x,y,z+.028] for x in np.linspace(-half,half,17)
                         for y in np.linspace(-.17,.157,9)],'f')
        hit = scene.run(rays,np.tile(np.array([0,0,-1],'f'),(len(rays),1)),output=1)
        assert (hit['geomID'] == 0).all() and np.max(abs(hit['tfar']-.028))<.0015
        tri = mesh[hit['primID']].astype(float)
        d = tri[:,1:]-tri[:,:1]
        v = np.linalg.solve(d[:,:,-2:],d[:,:,:3])[:,1,:]
        # Compare the wrapped UV at the same world-space hit, even if the
        # barycentric triangle or integral island offsets differ by cut.
        w = np.linalg.solve(d[:,:,:2].transpose(0,2,1), (rays[:,:2]-tri[:,0,:2])[...,None])
        samples.extend(tri[:,0,-2:] + (w * d[:,:,-2:]).sum(axis=1))
        angles = np.degrees(np.arctan2(abs(v[:,1]),abs(v[:,0])))
        result[z] = dict(samples=len(rays), degreesFromSpan=np.percentile(angles,[0,50,100]).tolist())
        assert angles.max()<3, (z,angles.max())
    return result


def verify(previous, root):
    results = {}
    for fixture, half in [('DresLedgerShelfCompact',.34),('DresLedgerShelfNarrow',.46),('DresLedgerShelf',.60)]:
        a = (root/'revised/HomeThorn_Ulvarys-stock' if half == .34 else root/fixture)/'atlas'
        table = json.loads((a/'city.json').read_bytes())['pieces']
        info, = table.values()
        rows = results[fixture] = {}
        phases = {}
        for lod in ('0','1'):
            data = np.memmap(a/f'city{lod}.bin','<f4','r').reshape(-1,8)
            start, count = next((i//32,n) for m,i,n in info[lod] if m=='oak')
            atlas = data[start:start+count].reshape(-1,3,8)
            after = read(root,fixture,lod)
            before = read(previous,fixture,lod)
            excluded = {'oak','endgrain'} if lod=='1' else set()
            assert set(before)-excluded == set(after)-excluded
            for m in set(before)-excluded:
                for field in ('xyz','uv','normal'):
                    assert np.array_equal(before[m][field],after[m][field]), (fixture,lod,m,field)
            wood = after['oak']
            decoded = np.concatenate((wood['xyz'].astype(float)/70,wood['uv']),axis=-1).reshape(-1,3,5)
            phases[lod] = {'atlas':[], 'native':[]}
            rows[lod] = dict(atlas=axes(atlas,half,phases[lod]['atlas']),
                             native=axes(decoded,half,phases[lod]['native']),
                             stableMaterials=sorted(set(before)-excluded))
        for stream in ('atlas','native'):
            delta = np.array(phases['0'][stream])-np.array(phases['1'][stream])
            rows[stream+'WrappedPhaseDifference'] = np.percentile(abs(delta-np.rint(delta)),[0,50,100]).tolist()
    rooms = {}
    for room in ['HomeThorn_Ulvarys','HomeThorn_Riana']:
        for suffix in ('','-stock'):
            path = Path('revised')/(room+suffix)/'atlas/city0.bin'
            rooms[room+suffix] = digest(root/path)
            assert digest(previous/path)==rooms[room+suffix]
    return dict(nearSHA256=rooms, probes=results)


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),indent=1))
