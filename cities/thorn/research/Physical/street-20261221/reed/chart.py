"""Read actual packed test stand triangles. Run with the folder of both cuts."""
from pathlib import Path
from hashlib import sha256
import json, sys
import numpy as np

def digest(p):return sha256(p.read_bytes()).hexdigest()

def measure(folder,key,w):
    atlas=folder/'atlas'
    city=json.loads((atlas/'city.json').read_bytes())
    p=city['pieces'][key]
    row,=[pose for pose in city['layout'] if pose[0]==key]
    assert row[1:5]==[0,0,0,0] and row[6:]==[1,1,1]
    assert len(p['hulls'])==5
    for hull in p['hulls']:
        c=np.array(hull[:3]);r=abs(np.array(hull[6:]).reshape(3,3))@(np.array(hull[3:6])*.5)
        assert abs(c[0])-r[0]>.85 or c[2]-r[2]>2.2
    checks=[]
    for level in (0,1):
        packed=atlas/f'city{level}.bin'
        raw=np.fromfile(packed,dtype='<f4').reshape(-1,8)
        pieces={name:raw[off//32:off//32+n].astype(float).reshape(-1,3,8) for name,off,n in p[str(level)]}
        tris=np.concatenate(list(pieces.values()))
        low=tris[:,:,:3].min(1);high=tris[:,:,:3].max(1)
        assert np.isfinite(tris).all()
        centre=(low[:,0]<.85)&(high[:,0]>-.85)
        z=float(low[centre,2].min())
        assert z>=2.2
        wood=pieces['drift']
        # Full-span front face, using geometry alone to select its two triangles.
        face=wood[(np.ptp(wood[:,:,0],axis=1)>w-.01)&(abs(wood[:,:,1]).max(axis=1)<.012)]
        assert len(face)==2
        plane=np.stack([face[:,:,0],face[:,:,2],np.ones_like(face[:,:,0])],-1)
        linear=np.linalg.solve(plane,face[:,:,6:8])[:,:2]
        # Drift grain runs along the V coordinate. Surface derivative in repeats/m.
        grain=np.degrees(np.arctan2(abs(linear[:,1,1]),abs(linear[:,0,1])))
        checks.append(dict(level=level,mesh=digest(packed),n=len(tris),materials={k:len(v) for k,v in pieces.items()},
                           grainDegFromHorizontal=grain.tolist(),dUVdxz=linear.tolist(),
                           centreMinZ=z,passageWidth=1.7))
    return dict(atlas=digest(atlas/'city.json'),hulls=len(p['hulls']),cuts=checks)

if __name__=='__main__':
    root=Path(sys.argv[1])
    out={key:measure(root/folder,key,w) for folder,key,w in
         [('Standard','ReedStandard',4.),('Narrow34','ReedNarrow',3.2)]}
    print(json.dumps(out,indent=2))
    if '--strict' in sys.argv:
        assert all(max(c['grainDegFromHorizontal'])<.1 for p in out.values() for c in p['cuts'])
