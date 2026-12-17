"""Tests of block tails, light transforms, depth and optional independent NIF checks."""
import csv
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import sse_readback as readback
from sse_visibility import Camera, renderer


class Blocks(unittest.TestCase):
    def test_small_and_rectangular(self):
        self.assertEqual(readback.mip_bytes(8,4,'DXT1'),[16,8,8,8])
        self.assertEqual(readback.mip_bytes(5,5,'DXT5'),[64,16,16])
        self.assertEqual(readback.mip_bytes(1,1,'DXT5'),[16])
        with self.assertRaises(ValueError):
            readback.mip_bytes(8,8,'DXT3')

    def test_unique_chains(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'test.dds'
            head=bytearray(128)
            head[:8]=b'DDS |\0\0\0'
            head[84:88]=b'DXT5'
            struct.pack_into('<II8xI',head,12,4,4,3)
            p.write_bytes(head+bytes(48))
            info=readback.texture(p)
            stats=readback.totals()
            stats['dds'].update(['floor','floor'])
            s=readback.summarize(stats,{'floor':info})
            self.assertEqual((s['textureCount'],s['fullMipBytes'],s['afterTopMipBytes']),(1,48,32))
            p.write_bytes(head+bytes(47))
            with self.assertRaisesRegex(ValueError,'incomplete'):
                readback.texture(p)

    def test_variants(self):
        self.assertEqual(readback.source_key('Lamp_f2cbf710f_soil_wet-north'),'Lamp')
        self.assertEqual(readback.source_key('South_Lamp'),'South_Lamp')


class Lights(unittest.TestCase):
    def test_inverse_scale_and_clockwise(self):
        # Local point [2,0,0] at twice scale and clockwise 90 degrees maps to [1,6,3].
        _,rows=readback.lamps([{'id':'a','pos':[1,6,3],'radius':4}])
        p,r=readback.local_lights(rows,dict(position=[1,10,3],scale=2,yaw=math.pi/2))
        np.testing.assert_allclose(p,[[2,0,0]],atol=1e-10)
        np.testing.assert_allclose(r,[2])

    def test_proxy_bounds(self):
        part=dict(sphere=np.array([0,0,0,5]),lo=[-5,0,0],hi=[5,0,0],
                  points=np.array([[-5,0,0],[5,0,0]]))
        s,b,v=readback.overlap(part,np.array([[0,4,0],[0,0,0],[6,0,0]]),np.ones(3))
        self.assertEqual((list(s),list(b),list(v)),([0,1,2],[1,2],[2]))
        with self.assertRaises(ValueError):
            readback.lamps([dict(id='a',pos=[0,0,0],radius=-1)])


class Raster(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paint=renderer()

    def test_nearer_wins_both_orders(self):
        triangle=np.array([[-1,2,-1],[1,2,-1],[0,2,1]],float)
        part=dict(tris=1,indices=np.array([0,1,2],'<u2'))
        for order in [(1,2),(2,1)]:
            cam=Camera([[0,0,0],[0,1,0],25],80,60)
            for key in order:
                cam.add(key,triangle*key*70,part,self.paint)
            result=cam.report({1:('near',1),2:('far',1)})
            self.assertEqual(result['nearest']['stock'],{'near':1})
            self.assertEqual(result['hidden']['stock'],{'far':1})
            self.assertEqual(cam.owners[30,40],1)

    def test_near_clip_and_behind(self):
        cam=Camera([[0,0,0],[0,1,0],18],64,64)
        part=dict(tris=1,indices=np.array([2,1,0],'<u2'))
        tri=np.array([[-1,2,-1],[1,2,-1],[0,-1,1]],float)
        cam.add(1,tri*70,part,self.paint)
        tri[:,1]=-2
        cam.add(2,tri*70,part,self.paint)
        self.assertEqual(set(cam.covered),{1})
        self.assertGreater(cam.depth.max(),0)


@unittest.skipUnless(os.environ.get('SSE_SNAPSHOT'),'Set SSE_SNAPSHOT to exported root with Review/readback.csv')
class Writer(unittest.TestCase):
    def test_actual_shape_counts_and_collision(self):
        root=Path(os.environ['SSE_SNAPSHOT'])
        report=readback.scan(root)
        records=json.loads((root/'survey/placements.json').read_bytes())
        with (root/'Review/readback.csv').open() as fp:
            expected={r['mesh']:r for r in csv.DictReader(fp)}
        for level,end in [('near',''),('far','_lod_0')]:
            result=report['levels'][level]
            names=[r['mesh']+end for r in records if r['mesh']+end in expected]
            self.assertEqual(len(names),result['totals']['references'])
            self.assertIsNone(result['lightOverlap'])
            self.assertEqual(sum(int(expected[k]['bytes']) for k in set(names)),
                             result['totals']['uniqueNifBytes'])
            for src,dst in [('tris','renderTris'),('vertices','vertices'),
                            ('collisionTris','collisionTris'),('shapes','shapeBatches')]:
                self.assertEqual(sum(int(expected[k][src]) for k in names),result['totals'][dst])


if __name__ == '__main__':
    unittest.main()
