"""Explicit course contacts at recessed opening seals."""
from pathlib import Path
import unittest
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','targets/skyrim-se','cities/gideon','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from stock_trace import TracedFabric


class CourseContact(unittest.TestCase):
    def test_recessed_and_through_designs_are_distinct(self):
        families=[]
        for flush in (False,True):
            f=TracedFabric('Wall')
            f.bedding('plaster',.174,1.16,2.45,1.01,flush_ends=flush)
            info=f.finish()['rows']
            self.assertEqual(len(info),1)
            self.assertEqual(info[0]['profile'].get('flushEnds',False),flush)
            families.append(info[0]['id'])
            self.assertEqual(len(f.faces['plaster']),4)
            heights=sorted({round(z,6)for p,_,_ in f.faces['plaster']for z in p[:,2]})
            self.assertEqual(heights,[0 if flush else .003,1.007,2.453,3.4 if flush else 3.397])
            self.assertEqual(f.hulls,[])
            self.assertEqual(f.sockets,[])
        self.assertNotEqual(*families)

    def test_local_course_plane_near_far_and_master(self):
        angle=.37
        c,s=np.cos(angle),np.sin(angle)
        axes=np.array([[0,-1,0],[c,0,-s],[s,0,c]])
        origin=np.array([1.73,-2.57,5.95])
        for profile,lod in [('game',0),('game',1),('source',0)]:
            with self.subTest(profile=profile,lod=lod):
                f=Fabric('Wall',lod,profile=profile)
                with f.at(*origin,axes=axes):
                    f.bedding('plaster',.174,1.16,2.45,1.01,flush_ends=True)
                v=f.pack({'plaster':[3.6]},detail='master')['plaster']
                self.assertTrue(np.isfinite(v).all())
                xyz=(v[:,:3]-origin)@axes
                self.assertLess(np.min(xyz[:,1]),.174)
                self.assertGreater(np.max(xyz[:,1]),.174)
                ends=(abs(xyz[:,2])<.00001)|(abs(xyz[:,2]-3.4)<.00001)
                np.testing.assert_allclose([xyz[:,2].min(),xyz[:,2].max()],[0.,3.4],atol=2e-6)
                self.assertFalse(((xyz[:,2]>1.011)&(xyz[:,2]<2.449)).any())
                if profile=='game':
                    self.assertEqual(len(v),24)
                    self.assertEqual(ends.sum(),12)
                else:
                    self.assertGreater(ends.sum(),12)

    def test_both_visible_orientations(self):
        from embreex.rtcore_scene import EmbreeScene
        from embreex.mesh_construction import TriangleMesh
        for key in ('plasterlight','plasterlightB','plasterentry'):
            door=key.endswith('entry')
            for lod in (0,1):
                with self.subTest(key=key,lod=lod):
                    f=Fabric(key,lod,profile='game')
                    radius=.75 if door else .58
                    f.bedding('plaster',.174,2*radius,2.29 if door else 2.45,0 if door else 1.01,flush_ends=True)
                    p=f.pack({'plaster':[3.6]})['plaster'][:,:3].reshape(-1,3,3)
                    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                    x=np.r_[radius+np.linspace(-.015,.015,61),-radius+np.linspace(-.015,.015,61)]
                    z=[3.399,3.395,3.38] if door else [.001,.002,.005,.02,3.399,3.395,3.38]
                    for sign in (-1,1):
                        scene=EmbreeScene()
                        tri=TriangleMesh(scene,np.ascontiguousarray(p[n[:,1]*sign<0]))
                        eyes=np.array([(a,.174-.56*sign,b) for a in x for b in z],dtype='f')
                        rays=np.tile([0.,sign,0.],(len(eyes),1)).astype('f')
                        hit=scene.run(eyes,rays,output=1)
                        self.assertTrue((hit['geomID']>=0).all())
                        self.assertLess(float(abs(hit['tfar']-.56).max()),.01)


if __name__=='__main__':
    unittest.main()
