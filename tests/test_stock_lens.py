from pathlib import Path
import sys,unittest,tempfile
from unittest.mock import patch
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
for folder in ('review','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(root/folder))
import stock_lens as lens

class StockLens(unittest.TestCase):
    def test_coverage_and_occluded_family(self):
        mat='iron'
        p=np.float32([[-1,0,-1,0,-1,0,0,0],[1,0,-1,0,-1,0,1,0],[0,0,1,0,-1,0,.5,1]])
        ids=np.array([0,1],dtype='i')
        parts=[dict(id=k,operator='test') for k in ['front','back']]
        q=p.copy()
        q[:,1]+=.1
        packed={mat:(np.vstack([p,q]),ids)}
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            Image.new('RGB',(16,16),(78,102,157)).save(folder/'iron.png')
            Image.new('RGB',(16,16),(128,128,255)).save(folder/'iron_n.png')
            for sign in (-1,1):
                image,data=lens.snapshot(packed,parts,folder,[0,sign*3,0],[0,0,0],36,96,[0,sign,.3],2)
                self.assertEqual(image.size,(192,72))
                self.assertEqual(len(data['exposed']),1)
                r=data['exposed'][0]
                self.assertEqual(r['family'],'front' if sign<0 else 'back')
                self.assertEqual(r['pixels'],data['covered'])
                self.assertGreater(r['pixels'],500)
                self.assertEqual(r['reversePixels'],0 if sign<0 else r['pixels'])
                self.assertAlmostEqual(r['largestDiscMM'],1236.07,places=1)
                self.assertEqual(r['peak'],[mat,int(sign>0)])
            with self.assertRaises(ValueError):
                lens.snapshot({'leafcards':packed[mat]},parts,folder,[0,0,1],[0,0,0],42,64,[0,0,1])

    def test_camera(self):
        rays=lens.camera([0,0,5],[0,0,0],38,5,5)
        np.testing.assert_allclose(rays[12],[0,0,-1])
        np.testing.assert_allclose(np.linalg.norm(rays,axis=1),1.,rtol=1e-6)
        with self.assertRaises(ValueError):lens.camera([0,0,0],[0,0,0],40,3,3)

    def test_bilinear_wrapping(self):
        tex=np.arange(12,dtype='u1').reshape(2,2,3)
        uv=np.array([[.25,.75],[1.25,-.25],[.75,.25],[0,0]])
        values=lens.sample(tex,uv)
        np.testing.assert_allclose(values,[tex[0,0],tex[0,0],tex[1,1],tex.mean(axis=(0,1))])

    def test_masked_ray_depth_and_threshold(self):
        # Two holes 0.1 mm apart, followed by a different card and then iron.
        alpha=np.array([[[127],[128]]],dtype='u1')
        def plane(y,x):
            a=np.float32([[-1,y,-1,0,-1,0,x,.5],[1,y,-1,0,-1,0,x,.5],[0,y,1,0,-1,0,x,.5]])
            return a
        for last,expected in ((.75,2),(.25,3)):
            data=np.array([plane(0,.25),plane(.0001,.25),plane(.000100888,last),plane(.16,0)])
            marked=np.array([True,True,True,False])
            scene=lens.EmbreeScene()
            mesh=lens.TriangleMesh(scene,np.ascontiguousarray(data[:,:,:3]))
            stats={}
            hit=lens._through(scene,np.float32([[0,-.1,0],[2,-.1,0]]),np.float32([[0,1,0]]*2),
                              data,data[:,1:]-data[:,:1],marked,alpha,stats)
            self.assertEqual(hit['primID'][0],expected)
            self.assertAlmostEqual(hit['tfar'][0],.100100888 if expected==2 else .26,places=6)
            self.assertLess(hit['geomID'][1],0)
            self.assertEqual(stats,dict(rays=2,holes=1,throughToSurface=1,maxDepth=expected,discarded=expected))

    def test_masked_visibility_and_lighting(self):
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td)
            for m in ['iron','leafcards']:
                Image.new('RGB',(16,16),(145,103,73)).save(folder/(m+'.png'))
                Image.new('RGB',(16,16),(128,128,255)).save(folder/(m+'_n.png'))
            p=np.float32([[-2,0,-2,0,-1,0,.30,.26],[2,0,-2,0,-1,0,.40,.26],[0,0,2,0,-1,0,.35,.44]])
            q=p.copy()
            q[:,1]+=.13
            card={'leafcards':(p,np.int32([0]))}
            iron={'iron':(q,np.int32([1]))}
            parts=[dict(id=k,operator='test') for k in ['card','wall']]
            def snap(objects,sign=-1):
                return lens.snapshot(objects,parts,folder,[0,sign*1.8,0],[0,0,0],42,80,[0,sign,.2],3,masked=True)
            def change(alpha):
                Image.fromarray(alpha).save(folder/'leafcards_a.png')
            coverage=np.zeros((2048,2048),'u1')
            change(coverage)
            with self.assertRaisesRegex(ValueError,'solid leaf'):snap(card)
            coverage[:,::1024]=255
            change(coverage)
            reference,opaque=snap(iron)
            result,hidden=snap({**card,**iron})
            # Exactly the same wall illumination through the clear cutout.
            np.testing.assert_array_equal(reference,result)
            self.assertEqual(hidden['covered'],opaque['covered'])
            self.assertEqual(hidden['maskedPixels'],0)
            self.assertEqual(hidden['exposed'][0]['family'],'wall')
            for name,counts in hidden['cutout'].items():
                self.assertGreater(counts['discarded'],0,name)
                self.assertEqual(counts['throughToSurface'],hidden['covered'] if name=='primary' else 0)
            coverage[:,1:730]=255
            change(coverage)
            for sign in (-1,1):
                _,visible=snap(card,sign)
                self.assertGreater(visible['covered'],100)
                self.assertEqual(visible['covered'],visible['maskedPixels'])
                self.assertEqual(visible['maskedReverse'],visible['covered'] if sign>0 else 0)
                self.assertEqual(visible['opaqueReverse'],0)
                self.assertEqual(visible['exposed'][0]['maskedReversePixels'],visible['maskedReverse'])

class Restart(unittest.TestCase):
    def test_retry_only_self_intersection(self):
        # The first ray returns to a rejected face. The second has a valid
        # surface immediately behind it. Never advance this second ray twice.
        class Scene:
            calls=[]
            def run(self,start,r,output):
                self.calls.append(start.copy())
                result=[[0,0],[0,1],[1]][len(self.calls)-1]
                n=len(result)
                return dict(primID=np.array(result),geomID=np.zeros(n,dtype=int),
                            u=np.full(n,.2),v=np.full(n,.4),tfar=np.full(n,.0000001,dtype='f'))
        a=np.zeros((2,3,8),dtype='f')
        stats={}
        scene=Scene()
        hit=lens._through(scene,np.zeros((2,3),dtype='f'),np.float32([[0,0,1]]*2),a,
             a[:,1:]-a[:,:1],np.array([True,False]),np.zeros((8,8,1),dtype='u1'),stats)
        self.assertEqual([len(s)for s in scene.calls],[2,2,1])
        self.assertEqual(stats['discarded'],2)
        self.assertEqual(hit['primID'].tolist(),[1,1])
        self.assertGreater(hit['tfar'][0],hit['tfar'][1])
