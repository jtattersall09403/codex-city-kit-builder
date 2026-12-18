"""Run with python -m unittest test_stock_seam."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1]/'review'))
from stock_seam import probe


def strip(left=-1., right=1., depth=0., slope=0.):
    xy=np.array([[left,-1],[right,-1],[right,1],[left,1]])
    v=np.column_stack([xy,depth+slope*xy[:,0]])
    return v[[[0,1,2],[0,2,3]]]


class SeamTests(unittest.TestCase):
    def test_hairline_and_oblique_rotation(self):
        # Gap sits between regular 0.5 mm probe stations.
        mesh=np.vstack([strip(),strip(right=.000173,depth=.2),strip(left=.000247,depth=.2)])
        for m in (np.eye(3), np.array([[0.,0.,1.],[.6,.8,0.],[-.8,.6,0.]])):
            origin=[1.,-7.,.35]
            r=probe(mesh@m + origin,[1,0],m[2]*3)
            self.assertEqual(r['status'],'visible')
            self.assertAlmostEqual(r['residualMM2'],148.,places=5)
            w=r['witness']
            self.assertTrue(.000173 < (w['aim']-np.array(origin))@m[0] < .000247)
            self.assertGreater(w['radiusMM'],0.)
            self.assertIsNone(w['marginMM'])
            json.dumps(r,allow_nan=False)

    def test_warped_shield_intersects_eye_and_surface(self):
        # Blocker Z=X runs from behind the bed through an eye plane at Z=.4.
        mesh=np.vstack([strip(),strip(slope=1)])
        r=probe(mesh,[0,1],[0,0,1],.4)
        self.assertEqual(r['status'],'visible')
        self.assertAlmostEqual(r['residualMM2'],3_200_002.,places=4)

    def test_both_sides_and_culling(self):
        target=strip()
        mesh=np.vstack([target,target[:,::-1],strip(depth=.2),strip(depth=.1)[:,::-1]])
        a=probe(mesh,range(4),[0,0,1])
        b=probe(mesh,range(4),[0,0,-1])
        self.assertEqual((a['status'],b['status']),('occluded','visible'))
        self.assertIn(b['witness']['triangle'],[2,3])
        self.assertAlmostEqual(b['witness']['marginMM'],100.)
        self.assertEqual(probe(mesh,[0,1],[0,0,-1])['status'],'edge-or-reverse')
        self.assertEqual(probe(mesh,range(4),[1,0,0])['status'],'edge-or-reverse')

    def test_grazing_after_rigid_motion(self):
        rng=np.random.default_rng(7)
        for _ in range(25):
            r,_=np.linalg.qr(rng.normal(size=(3,3)))
            tri=strip()@r + [41.,-8.,10.]
            self.assertEqual(probe(tri,[0,1],r[0])['status'],'edge-or-reverse')

    def test_tie_is_ambiguous(self):
        for height in [0.,.0000004,-.0000004]:
            r=probe(np.vstack([strip(),strip(depth=height)]),[0,1],[0,0,1])
            self.assertEqual(r['status'],'unresolved')
            self.assertIsNone(r['witness'])

    def test_bad_query(self):
        for ids,d,s in [([], [0,0,1],1),([-1],[0,0,1],1),([2],[0,0,1],1),
                        ([1],[0,0,0],1),([0],[0,0,1],0)]:
            with self.assertRaises(ValueError):
                probe(strip(),ids,d,s)


if __name__=='__main__':
    unittest.main()
