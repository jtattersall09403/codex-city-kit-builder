import sys,unittest,subprocess,tempfile
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'review'))
import exposed as x

def rect(l,r,b,t,z):
    a,c,d,e=(l,b,z),(r,b,z),(r,t,z),(l,t,z)
    return np.array([[a,c,d],[a,d,e]],float)
class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.exe=Path(cls.tmp.name)/'grain'
        subprocess.run(['g++','-O2','-std=c++17',Path(x.__file__).with_name('grain.cpp'),'-o',cls.exe],check=True)
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def setUp(self):
        self.c=x.Camera([[0,0,5],[0,0,0],-4],(160,120),.035,10.)
        self.q=rect(-1,1,-1,1,0)
        self.ends=np.array([[-1,1,0],[1,1,0]])
    def test_occlusion(self):
        f=x.Frame(self.c)
        f.add(69,self.q);f.add(13,rect(-2,2,-2,2,1));f.trace()
        for kind in ['joined','run']:
            info,p=x.measure(f,69,np.arange(2),kind,self.ends,self.q)
            self.assertEqual(info['status'],'blocked probes')
            self.assertEqual(info['blocker'],13)
            self.assertFalse(len(p))
    def test_split_streak(self):
        f=x.Frame(self.c)
        f.add(5,np.vstack([self.q,rect(-.25,.25,-2,2,.1)]))
        f.trace()
        info,px=x.measure(f,5,np.arange(2),'run',self.ends,self.q)
        self.assertLess(abs(info['longestPx']-30),2)
        self.assertLess(abs(info['exposedPx']-60),2)
        self.assertTrue(np.all(f.tri[px]<2))
    def test_hole(self):
        f=x.Frame(self.c)
        u=np.vstack([rect(-1,1,-1,-.5,0),rect(-1,-.5,-.5,1,0),rect(.5,1,-.5,1,0)])
        f.add(10,u);f.trace()
        info,px=x.measure(f,10,np.arange(6),'joined',self.ends,u)
        self.assertEqual(info['areaPx'],4000)
        self.assertEqual(info['corePx'],19)
        self.assertNotIn(60*160+80,px)
    def test_perspective(self):
        cam=x.Camera([[0,0,0],[0,1,0],36],(100,80))
        clip=cam.clip(cam.local([[0,-3,0],[0,1,0]]))
        self.assertAlmostEqual(clip[0,2],.035)
        np.testing.assert_allclose(cam.xy(cam.local(np.array([[.1,1,.1]]))),[[60,30]])
        np.testing.assert_allclose([1,0,0]@x.yaw(np.pi/2),[0,1,0],atol=1e-10)
    def test_replay(self):
        # First face collapsed, next two join; a larger single
        # triangle must not replace the actual joined witness.
        grid=np.vstack([np.zeros((1,3,3)),self.q,[[[0,0,4],[8,0,4],[1,4,4]]]])
        vertices=np.zeros((len(grid)*3,8),'<f4')
        vertices[:,:3]=grid.reshape(-1,3);vertices[:,5]=1
        marks={k:ids.tolist() for m,k,v,ends,ids in x.stock(self.exe,[('test',0,len(vertices))],vertices)}
        self.assertEqual(marks['joined'],[1,2])
        self.assertEqual(marks['face'],[3])
        self.assertEqual(marks['edge'],[3])
    def test_run(self):
        grid=np.vstack([rect(0,.5,0,.2,0),rect(.5,1,0,.2,0)])
        v=np.zeros((len(grid)*3,8),'<f4');v[:,:3]=grid.reshape(-1,3);v[:,5]=1
        marks={k:amount for m,k,amount,ends,ids in x.stock(self.exe,[('test',0,len(v))],v)}
        self.assertAlmostEqual(marks['run'],1.)
        self.assertAlmostEqual(marks['joined'],.2)

if __name__=='__main__':unittest.main()
