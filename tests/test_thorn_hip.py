"""The shared Imperial hip keeps its contact planes across the distance switch."""
import json
from itertools import product
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for family in ('core', 'materials', 'blackwood', 'thornmarsh'):
    sys.path.insert(0, str(ROOT/'kits'/family))

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
sys.path.insert(0,str(ROOT/'review'))
from fabric import Fabric
import house


class ImperialHips(unittest.TestCase):
    def test_projecting_starter_and_rafters(self):
        from hip_master import imperial
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        lib=imperial()
        for key,near,far,depth in [('TmHip32',37000,3800,2),('TmHip53',66000,6100,3)]:
            cuts=[]
            for lod,limit in enumerate((near,far)):
                f=Fabric(key,lod,profile='game')
                lib[key](f)
                self.assertFalse(hasattr(f,'compact_hip'))
                mesh=f.pack(meta)
                self.assertLessEqual(sum(map(len,mesh.values()))//3,limit)
                # Mid-eave covers project beyond the bed in both cuts.
                v=mesh['fired'][:,:3]
                mouth=v[(abs(v[:,0])<1.2)&(v[:,2]<.2)]
                self.assertLess(mouth[:,1].min(),-depth*1.6-.68)
                cuts.append((f.hulls,f.sockets,mesh['cedar'][:,:3]))
            self.assertEqual(cuts[0][:2],cuts[1][:2])
            for bound in (np.min,np.max):
                np.testing.assert_allclose(bound(cuts[0][2],0),bound(cuts[1][2],0),atol=.015)

    def test_distant_hip_mouth(self):
        import roofing
        from fan_trial import precision
        meta=json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        f=Fabric('HipMouth',1,profile='game')
        state=f.r.getstate()
        roofing.seam(f,(0,0,0),(0,4,0),projecting=True)
        self.assertEqual(f.r.getstate(),state)
        tri=f.pack(meta)['clay'][:,:3].reshape(-1,3,3)
        # A ray along the bore should make it into the following cap.
        def depth(z):
            return precision(tri,np.array([.003,-1.,z]),np.array([0.,1.,0.]))['front']['metres']
        self.assertGreater(depth(0),1.30)
        self.assertLess(depth(.123),1.02)
        self.assertLess(depth(0),1.42)

    def test_distance_pans(self):
        lib = {}
        for w,d in product((3,5),(2,3)):
            with self.subTest(width=w,depth=d):
                key = f'TmHip{w}{d}'
                poses = []
                house.assemble(lib, lambda *r: poses.append(r), 'imperial', w, d, 2)
                self.assertEqual([k for k,*_ in poses if k.startswith('TmHip')], [key])
                self.assertEqual(poses[-1], (key,0,0,2*house.RISE,0))
                baseline = Fabric(key, 1, profile='game')
                house._hip(baseline,w,d)
                far = Fabric(key, 1, profile='game')
                lib[key](far)
                self.assertFalse(hasattr(far,'distant_ceramic'))
                self.assertEqual(far.hulls,baseline.hulls)
                # 36 of the house, and three under each of the four roof faces: a roof carries whoever steps on it.
                self.assertEqual(len(far.hulls),36+4*3)
                self.assertEqual(set(far.faces), (set(baseline.faces)-{'clay'}) | {'fired','smoked'})
                self.assertIn('cedar',far.faces)
                self.assertGreater(len(far.faces['smoked']),0)
                self.assertLess(len(far.faces['smoked']),len(far.faces['fired']))
                self.assertGreater(len(far.faces['fired']),len(baseline.faces['clay']))
                pans = np.concatenate([p for p,uv,phase in far.faces['fired']])
                self.assertTrue(np.isfinite(pans).all())
                source = Fabric(key, 1, profile='source')
                lib[key](source)
                self.assertIn('clay',source.faces)
                self.assertNotIn('fired',source.faces)


if __name__ == '__main__':
    unittest.main()
