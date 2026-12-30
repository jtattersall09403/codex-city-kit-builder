"""A floor's own boxes stay inside what is drawn, and a broken garden wall is no higher than its stones."""
import math,sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for part in ('kits/core','kits/blackwood','kits/materials'):sys.path.append(str(ROOT/part))
from fabric import Fabric
from lite.collide import bed
class Edges(unittest.TestCase):
    def over(self,deg,w=3.,L=10.):
        """The most a box stands past a road's side, and how many boxes it took."""
        a=math.radians(deg);R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);T=[]
        for i in range(10):
            q=np.column_stack((np.array([[i,-w/2],[i+1,-w/2],[i+1,w/2],[i,w/2]])*[L/10,1]@R.T,np.zeros(4)));T+=[q[[0,1,2]],q[[0,2,3]]]
        f=Fabric('Road');n=bed(f,np.array(T));far=0
        for h in np.array(f.hulls):
            M=h[6:].reshape(3,3);p=np.array([[i,j] for i in(-.5,.5) for j in(-.5,.5)])*h[3:5];v=(p@M[:2,:2].T+h[:2])@R;far=max(far,np.abs(v[:,1]).max()-w/2,-v[:,0].min(),v[:,0].max()-L)
        return far,n
    def test_a_road_aslant_has_no_corners_outside_it(self):
        for deg in (0,14,30,45,77):
            far,n=self.over(deg);self.assertLess(far,.2,deg);self.assertLessEqual(n,4,deg)
    def test_broken_wall(self):
        import twyllbek
        for grade in (1,3,4):
            f=Fabric('PrecinctTest');twyllbek.wall(f,3.8,grade);H=np.array(f.hulls);tops=H[:,2]+H[:,5]/2
            self.assertAlmostEqual(H[:,3].sum(),3.8,places=2);self.assertAlmostEqual((H[:,2]-H[:,5]/2).max(),-.333,places=3)
            self.assertEqual(len(set(tops.round(2)))>1,grade>1)
if __name__=='__main__':unittest.main()
