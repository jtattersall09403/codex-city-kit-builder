"""Negative controls for the diagnostic readback. Use Argonia on PYTHONPATH."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for d in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,
          'tools','review','targets/skyrim-se'):
    sys.path.insert(0,str(ROOT/d))

try:
    from tools.navmesh import nif
except ModuleNotFoundError as exc:
    if exc.name not in ('tools','tools.navmesh','tools.navmesh.nif'):
        raise
    nif=None


@unittest.skipUnless(nif,'Supply the Argonia readers on PYTHONPATH')
class MeshTest(unittest.TestCase):
    def setUp(self):
        from mesh_audit import compare,packcheck
        self.compare=compare
        self.source=np.array([[0,0,0,0,0,1,0,0],[1,0,0,0,0,1,1,0],[0,1,0,0,0,1,0,1]],'f')
        self.vertices=np.zeros(3,packcheck.VERTEX)
        self.vertices['xyz']=self.source[:,:3]*[140,70,70]
        self.vertices['normal']=[128,128,255]
        self.vertices['uv']=[[2,1],[3,1],[2,0]]

    def audit(self):
        return self.compare(self.source,self.vertices,np.array([2.,1.,1.]))

    def test_tile_shift(self):
        self.assertEqual(self.audit()['repeat'],0.)

    def test_winding(self):
        self.vertices['uv'][:]=self.vertices['uv'][::-1].copy()
        with self.assertRaisesRegex(ValueError,'winding'):
            self.audit()

    def test_offset(self):
        self.vertices['xyz'][2,2]=.1
        with self.assertRaisesRegex(ValueError,'Position'):
            self.audit()

    def test_normal(self):
        self.vertices['normal'][0,2]=0
        with self.assertRaisesRegex(ValueError,'Normal'):
            self.audit()


if __name__=='__main__':
    unittest.main()
