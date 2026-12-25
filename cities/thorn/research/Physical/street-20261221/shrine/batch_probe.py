"""Replay the tests on a rendered Standard and Narrow34 atlas pair."""
import sys,hashlib,json
from pathlib import Path
from unittest.mock import patch
import numpy as np
from test_factor_landing import CUBE,FACES
import test_velothi_return as tv


def source(root,b,receipt):
    w=b.keywords['width']
    variant,piece=('Standard','PortalStandard') if w==4 else ('Narrow34','PortalNarrow')
    atlas=root/variant/'atlas'
    proof=receipt[variant]={}
    for fn in ('city.json','city0.bin','city1.bin'):
        proof[fn]=hashlib.sha256((atlas/fn).read_bytes()).hexdigest()
    city=json.loads((atlas/'city.json').read_bytes())
    refs=[r for r in city['layout'] if r[0]==piece]
    assert len(refs)==1 and refs[0][-3:]==[1,1,1]
    data=city['pieces'][piece]
    proof['placement']=refs[0]
    result={}
    for lod,name in enumerate(('near','mid')):
        raw=np.memmap(atlas/f'city{lod}.bin',mode='r',dtype='<f4').reshape(-1,8)
        groups=data[str(lod)]
        stream=np.concatenate([raw[i//32:i//32+n] for mat,i,n in groups])
        assert np.isfinite(stream).all()
        tri=stream.reshape(-1,3,8)
        p=tri[:,1:,:3]-tri[:,:1,:3]
        u=tri[:,1:,6:]-tri[:,:1,6:]
        normals=np.cross(p[:,0],p[:,1])
        a=np.linalg.norm(normals,axis=1)
        uv=abs(np.linalg.det(u))
        aligned=(tri[:,:,3:6]*normals[:,None]).sum(2)
        assert min(a)>1e-8 and min(uv)>1e-10 and aligned.min()>0
        proof[name]=dict(shapes=len(groups),minAreaM2=float(a.min()/2),minUVArea=float(uv.min()/2),heightM=float(tri[:,:,2].max()))
        result[name]=tri[:,:,:3]
    result['collision']=np.concatenate([(CUBE*h[3:6]@np.reshape(h[6:],(3,3)).T+h[:3])[FACES] for h in data['hulls']])
    return result


def main(root):
    receipt={}
    with patch.object(tv,'streams',lambda b,**kwargs:source(root,b,receipt)):
        values=tv.proof()
    return dict(atlases=receipt,measurements=list(values.values()))


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1])),indent=1))
