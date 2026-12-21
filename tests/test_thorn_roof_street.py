"""Compare the roof independently from the buildings behind its fringe."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for path in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/path))

from roof_street import neighbours,trace
from roof_review import difference


class InstalledRoof(unittest.TestCase):
    def test_omitted_background_and_lost_fibre(self):
        a=dict(mask=np.array([True,True,False,False]),depth=np.array([1.,2.,3.,np.inf]),
               rgb=np.array([[[1,2,3],[0,0,0],[1,2,3],[0,0,0]]],dtype='u1'))
        b=dict(mask=np.array([False,True,True,False]),depth=np.array([np.inf,2.,3.1,np.inf]),
               rgb=np.array([[[255,255,255],[2,2,2],[1,2,3],[255,255,255]]],dtype='u1'))
        stats=difference(a,b)
        self.assertEqual(stats['meanAbsolute'],1)
        self.assertEqual(stats['common'],2)
        self.assertEqual(stats['lost'],1)
        self.assertAlmostEqual(stats['depthMM'][0],50.)
        self.assertEqual(stats['reed']['lost'],1)
        self.assertEqual(stats['reed']['gained'],1)
        self.assertEqual(stats['reed']['overlap'],.33333)

    def test_nearby_rush_is_excluded(self):
        # Cover the centre third of an installed side with a panel of the
        # very same material on another building, closer to the camera.
        vertices=np.zeros((6,8),'<f4')
        vertices[:,:3]=[[-.5,0,-1],[.5,0,-1],[.5,0,1],
                        [-.5,0,-1],[.5,0,1],[-.5,0,1]]
        rows=[['Sheaf',x,0,0,0,'Main',1,1,1] for x in (-1,0,1)]
        layout=rows+[['Sheaf',0,-.1,0,0,'Adjacent',1,1,1]]
        model=dict(layout=layout,pieces={'Sheaf':{'0':[['rush',0,6]]}})
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            vertices.tofile(path/'city0.bin')
            (path/'city.json').write_text(json.dumps(model))
            depth,mask,stats=trace(path,([0,-3,0],[0,0,0],36),rows,0,96)
        line=mask.reshape(72,96)[36]
        self.assertFalse(line[48])
        self.assertTrue(line[12] and line[84])
        self.assertTrue(np.all(np.isfinite(depth)==mask))
        self.assertEqual(stats['missingFrontWithinMM'],0)

    def test_other_roof_cannot_fill_missing_end(self):
        model=dict(layout=[['TmSheaf2Stop',0,0,0,0,site,1,1,1]
                           for site in ('TwoLanterns','TwoLanterns','WestForge')])
        with self.assertRaisesRegex(ValueError,'two stops'):
            neighbours(None,None,model,'TwoLanterns',None)


if __name__=='__main__':
    unittest.main()
