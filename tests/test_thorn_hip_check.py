"""Exercise the hip visibility check and the previously exposed mitred pan."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import Fabric
from fan_trial import precision
from hip_check import camera,trace,views
import house


class HipCheck(unittest.TestCase):
    def test_one_way_and_recessed_faces(self):
        tri=np.array([[[-1,-1,0],[1,-1,0],[0,1,0]]],'f')
        eye=[0,0,-1]
        rays=np.array([[0,0,1],[1,0,0]],'f')
        single=trace({'tile':tri},eye,rays)
        self.assertEqual((single['hits'],single['lost'],single['deeper1mm']),(1,1,0))
        self.assertIsNone(single['samples'][0]['extraMM'])
        for gap,flag in [(0,0),(.0005,0),(.015,1)]:
            pair=trace({'tile':tri,'return':tri[:,::-1]+[0,0,gap]},eye,rays)
            self.assertEqual((pair['lost'],pair['deeper1mm']),(0,flag))
            if flag:
                self.assertAlmostEqual(pair['samples'][0]['extraMM'],15.,places=3)
                self.assertEqual(pair['affected'],{'tile':1})

    def test_mitred_pan(self):
        key='TmHip32'
        f=Fabric(key,0,profile='game')
        house._hip(f,3,2)
        packed=f.pack(json.loads((ROOT/'kits/materials/scales.json').read_bytes()))
        mesh=np.vstack(list(packed.values()))[:,:3].reshape(-1,3,3)
        _,eye,aim,lens=next(row for row in views(3,2) if row[0]=='corner-1+1')
        # Use the original angular divisions to keep the sightline through the covers.
        # The control exposed the rear of the pan 273 mm before the next front face.
        ray=camera(eye,aim,lens,384,288)[35561]
        hit=precision(mesh,np.array(eye,'f'),ray)
        self.assertAlmostEqual(hit['front']['metres'],6.709214,delta=.001)
        self.assertLessEqual(hit['front']['metres'],hit['back']['metres']+.001)
