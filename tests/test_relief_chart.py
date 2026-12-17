"""Relief mapping never changes a motif, its cut lines or its exterior rim."""
from pathlib import Path
import sys
import unittest
import numpy as np

here=Path(__file__).resolve().parent
for name in ('core','blackwood'):
    folder=here.parent/'kits'/name
    if folder.exists():
        sys.path.insert(0,str(folder))
from relief_chart import relief_chart
import votive


def area(p):
    return np.linalg.det(p[:,1:]-p[:,:1])


def bad_faces(points,uv):
    xyz=points[:,1:]-points[:,:1]
    unit=np.linalg.qr(xyz.transpose(0,2,1),mode='r').transpose(0,2,1)
    metric=np.linalg.solve(unit,uv[:,1:]-uv[:,:1])
    sigma=np.linalg.svd(metric,compute_uv=False)
    return (np.minimum(sigma[:,1],1/sigma[:,0])<.65).sum()


class ReliefChart(unittest.TestCase):
    def test_flat_and_gently_cut(self):
        p=np.array([[0,0,0],[1,0,0],[1,.01,1],[0,0,1]],float)
        tri=np.array([[0,1,2],[0,2,3]])
        np.testing.assert_array_equal(relief_chart(p,tri),p[:,[0,2]])
        with self.assertRaisesRegex(ValueError,'wound'):
            relief_chart(p,np.array([[0,1,2],[0,3,2]]))

    def test_steep_fold(self):
        p=np.array([[0,0,0],[1,2,0],[2,0,0],[0,0,1],[1,2,1],[2,0,1]],float)
        t=np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4]])
        q=relief_chart(p,t)
        self.assertTrue(np.all(area(q[t])>0))
        lengths=np.linalg.norm(q[t][:,1:]-q[t][:,:1],axis=2)
        world=np.linalg.norm(p[t][:,1:]-p[t][:,:1],axis=2)
        np.testing.assert_allclose(lengths,world,atol=1e-8)

    def test_carving(self):
        class Capture:
            lod=0
            def __init__(self):self.mesh=[];self.rim=[]
            def face(self,mat,p,uv=None):
                if uv is None:
                    self.rim.append(np.array(p))
                    return
                for j in range(2,len(p)):
                    self.mesh.append((mat,np.array(p)[[0,j-1,j]],np.array(uv)[[0,j-1,j]]))
        old=Capture();new=Capture()
        params=dict(material='freestone',ground='basalt',base=.276,depth=.00122)
        votive.mount(old,votive.watch,**params)
        votive.mount(new,votive.watch,metric=True,**params)
        np.testing.assert_array_equal(old.rim,new.rim)
        self.assertEqual([q[0] for q in old.mesh],[q[0] for q in new.mesh])
        xyz=np.stack([q[1] for q in old.mesh])
        np.testing.assert_array_equal(xyz,np.stack([q[1] for q in new.mesh]))
        a,b=(np.stack([q[2] for q in sample.mesh]) for sample in (old,new))
        np.testing.assert_array_equal(a,xyz[:,:,[0,2]])
        self.assertTrue(np.all(area(a)*area(b)>0))
        for material in ('freestone','basalt'):
            active=np.array([q[0]==material for q in old.mesh])
            self.assertLess(bad_faces(xyz[active],b[active]),bad_faces(xyz[active],a[active]))
        _,ids=np.unique(xyz.reshape(-1,3),axis=0,return_inverse=True)
        first=np.zeros((ids.max()+1,2))
        first[ids.ravel()]=b.reshape(-1,2)
        np.testing.assert_array_equal(first[ids.ravel()],b.reshape(-1,2))


if __name__=='__main__':unittest.main()
