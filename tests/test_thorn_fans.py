"""Check edge-directed culling against one-sided and paired splints."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from fan_trial import samples,trace,precision
from fabric import Fabric,frame
import house


class Fan(unittest.TestCase):
    def setUp(self):
        self.mesh = np.array([[[0,0,0],[1,0,0],[.5,1,0]]],'f')
        rows = [dict(endpoints=[[0,0,0],[1,0,0]],faces=[0])]
        self.points,self.ids = samples(self.mesh,rows)

    def test_west_forge_eave(self):
        f = Fabric('TmSheaf3Stop',0,profile='game')
        house._roof(f,3,True,True)
        batches = f.pack(json.loads((ROOT/'kits/materials/scales.json').read_bytes()))
        mesh = batches['rush'][:,:3].reshape(-1,3,3)@frame(np.pi).astype('f').T
        mesh += [-3.2,0,3.4]
        eye = np.array([-6.8,-6.8,1.55],'f')
        for ray,expected in [([.82657808,.31668752,.46527162],4.20012),
                             ([.82596081,.31784683,.46557716],4.20826)]:
            hit = precision(mesh,eye,np.array(ray,'f'))
            for side in ('front','back'):
                self.assertAlmostEqual(hit[side]['metres'],expected,places=4)

    def test_one_side(self):
        self.assertEqual(len(self.points),9)
        counts,seen = trace(self.mesh,[[.5,0,1],[.5,0,-1]],self.points,self.ids)
        self.assertEqual(counts['lost'],9)
        self.assertEqual(seen.tolist(),[18])

    def test_reverse(self):
        pair = np.concatenate([self.mesh,self.mesh[:,::-1]])
        counts,seen = trace(pair,[[.5,0,1],[.5,0,-1]],self.points,self.ids)
        self.assertEqual(counts['lost']+counts['deeper1mm'],0)
        self.assertEqual(seen.tolist(),[18])

    def test_recess(self):
        recess = np.concatenate([self.mesh,self.mesh[:,::-1]+[0,0,.005]])
        counts,seen = trace(recess,[[.5,.1,-1]],self.points,self.ids)
        self.assertEqual(counts['deeper1mm'],9)
        self.assertEqual(seen.tolist(),[9])


if __name__=='__main__':
    unittest.main()
