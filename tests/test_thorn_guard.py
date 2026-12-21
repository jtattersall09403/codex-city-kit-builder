"""Exercise the new and legacy shopfloor guards independently of room exports."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/blackwood','kits/materials',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from fabric import Fabric
from guard_trial import assess,sections,longest_gap
from grille_trial import mask
from headroom import RADIUS
import homestead
import roomcheck
import shopfloor
from watchproof import scene


class Guards(unittest.TestCase):
    def test_legacy_and_fitted(self):
        for lod in (0,1):
            cuts=[]
            for mode in ({},{'open_guard':False},{'open_guard':True}):
                f=Fabric('TestGuard',lod,profile='game')
                homestead.stair(f,19,4.727,2.099,True,**mode)
                cuts.append(f)
            old,same,new=cuts
            self.assertEqual(old.hulls,same.hulls)
            self.assertEqual(len(new.hulls)-len(old.hulls),176)
            # Face order and shaping RNG must remain intact across the opt-in.
            meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
            a,b=old.pack(meta),new.pack(meta)
            self.assertEqual(a.keys(),b.keys())
            for m in a:
                np.testing.assert_array_equal(a[m],b[m])

    def test_packed_return(self):
        f=Fabric('Guard',0,profile='game')
        with f.at(-4.727/2,.903):
            homestead.stair(f,19,4.727,2.099,True,open_guard=True)
        mesh=f.pack(json.loads((ROOT/'kits/materials/scales.json').read_bytes()))
        visual=scene(np.concatenate([t[:,:3].reshape(-1,3,3) for t in mesh.values()]))
        model=dict(layout=[['Guard',0,0,0,0,'',1,1,1]],pieces={'Guard':dict(hulls=f.hulls)})
        with TemporaryDirectory() as tmp:
            atlas=Path(tmp)
            np.zeros(8,'f').tofile(atlas/'city0.bin')
            solid=scene(roomcheck.geometry(atlas,model,'collision'))
            for label,grid,ray,high in sections(2):
                hits=[mask(t[0],grid,ray) for t in (visual,solid)]
                report=assess(hits[0],np.ones_like(hits[0]),hits[1],high)
                self.assertLess(report['widestOpening'],2*RADIUS)
                self.assertLess(report['after']['invisibleBlock'],.05*hits[0].size,label)
                self.assertLess(report['after']['missingBlock'],.06*hits[0].size,label)

    def test_gap_including_edges(self):
        self.assertEqual(longest_gap(np.array([[0,0,1],[1,0,0]],bool)),.01)
        self.assertEqual(longest_gap(np.ones((3,5),bool)),0)

    def test_other_rake(self):
        f=Fabric('Guard')
        shopfloor.rail(f,1.,2.,-1.43,.5,0,start=False,open_guard=True)
        self.assertEqual(sum(h[3]==.044 for h in f.hulls),13)
        self.assertEqual(sum(h[3]==.115 for h in f.hulls),1)
        for h in f.hulls:
            self.assertAlmostEqual(np.linalg.det(np.reshape(h[6:],(3,3))),1)


if __name__=='__main__':
    unittest.main()
