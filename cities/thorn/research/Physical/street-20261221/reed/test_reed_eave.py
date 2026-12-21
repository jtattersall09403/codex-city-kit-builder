"""Run from a staged Thorn site or set THORN_MATERIALS to its materials/index.json."""
from hashlib import sha256
from pathlib import Path
import json,os,unittest
import numpy as np
from fabric import Fabric,frame
from reed_eave import build

def sample(tris,x,y):
 p=tris[:,0]
 a=tris[:,1]-p;b=tris[:,2]-p
 d=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 m=np.abs(d)>1e-10
 d=d[m];P=p[m];A=a[m];B=b[m]
 u=((x-P[:,0])*B[:,1]-(y-P[:,1])*B[:,0])/d
 v=((y-P[:,1])*A[:,0]-(x-P[:,0])*A[:,1])/d
 sel=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
 z=P[:,2]+u*A[:,2]+v*B[:,2]
 return sorted(zip(z[sel],np.sign(d[sel])))


def inspect(width,height,lod,origin,angle,meta):
    f=Fabric('ReedEave',lod,profile='game')
    R=frame(angle)
    with f.at(*origin,a=angle): build(f,width,height)
    mesh=f.pack(meta)
    tris={}
    for mat,rows in mesh.items():
        assert np.isfinite(rows).all(),mat
        uv=rows[:,6:8].astype(float).reshape(-1,3,2)
        delta=uv[:,1:]-uv[:,:1]
        det=delta[:,0,0]*delta[:,1,1]-delta[:,0,1]*delta[:,1,0]
        assert np.all(abs(det)>1.e-11),(mat,'collapsed UV',min(abs(det)))
        tris[mat]=((rows[:,:3].astype(float)-origin)@R).reshape(-1,3,3)
    allv=np.concatenate(list(tris.values())).reshape(-1,3)
    low=allv.min(0);high=allv.max(0)
    eps=.000025
    assert abs(low[0]+width/2)<eps and abs(high[0]-width/2)<eps,(low,high)
    assert abs(low[2])<eps and abs(high[1]-1.35)<eps and high[2]<=height+eps,(low,high)
    wood=np.concatenate([tris[k] for k in ('drift','endgrain') if k in tris])
    roof=tris['rush']
    plate=height-1.30
    end=width/2-.24
    errors={}
    def check(tag,stock,x,y,z,normal):
        surfaces=sample(stock,x,y)
        err=min((abs(h-z) for h,s in surfaces if int(s)==normal),default=np.inf)
        errors[tag]=max(errors.get(tag,0),err)
    for sign in (-1,1):
        x=sign*end
        for u in (-.05,0,.05):
            check('foot',wood,x+u,.135,0,-1)
            check('post',wood,x+u,.135,plate,1)
            check('plate',wood,x+u,.135,plate,-1)
        check('knee',wood,x-sign*.58,.135,plate,1)
        check('plate',wood,x-sign*.58,.135,plate,-1)
        check('forward',wood,x+.008,-.34,plate+.24,1)
        check('under',wood,x+.008,-.34,plate+.24,-1)
    for x in np.linspace(-end,end,5):
        for u in (-.037,.037):
            check('beam',wood,x+u,.16,plate+.24,1)
            check('under',wood,x+u,.16,plate+.24,-1)
            for y in (-.47,.17,.53,1.13):
                bed=plate+.38+.32*(y+.58)
                check('rafter',wood,x+u,y,bed,1)
                check('soffit',roof,x+u,y,bed,-1)
    # Local box transforms and a conservative central passage check.
    assert len(f.hulls)==5
    for hull in f.hulls:
        centre=(np.array(hull[:3])-origin)@R
        basis=R.T@np.array(hull[6:]).reshape(3,3)
        radii=abs(basis)@(np.asarray(hull[3:6])*.5)
        assert abs(centre[0])-radii[0]>.85 or centre[2]-radii[2]>2.2
    print(width,height,lod,len(allv)//3,'triangles',len(f.hulls),'hulls',
          'errors mm',{k:round(float(v)*1000,5) for k,v in errors.items()},flush=True)
    assert max(errors.values())<eps,errors
    return np.asarray(f.hulls),len(allv)//3


class ReedEaveTests(unittest.TestCase):
    def test_bays(self):
        path=Path(os.environ.get('THORN_MATERIALS','materials/index.json'))
        meta=json.loads(path.read_bytes())
        print('material index',sha256(path.read_bytes()).hexdigest())
        for w,h,pos,angle in [(4.,4.,np.zeros(3),0.),(3.2,3.85,np.array([7.,-4.,1.75]),.42)]:
            with self.subTest(width=w):
                h0,n0=inspect(w,h,0,pos,angle,meta)
                h1,n1=inspect(w,h,1,pos,angle,meta)
                np.testing.assert_allclose(h0,h1,atol=1.e-7)
                self.assertLess(n1,n0*.50)
                self.assertLess(n0,4000)

    def test_dimensions(self):
        for w,h in [(3.,4.),(4.,3.5),(5.,4.),(np.nan,4.),(4.,np.inf)]:
            with self.assertRaises(ValueError):build(Fabric('ReedEave'),w,h)


if __name__=='__main__':
    unittest.main()
