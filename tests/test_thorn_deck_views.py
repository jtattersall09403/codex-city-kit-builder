"""Visibility and paired depth tests for the Grain bridge."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

from deck_views import compare,corridor,trace


class DeckViews(unittest.TestCase):
    def test_collect_all_beds_before_background(self):
        beds = [['Causeway',i*4-6,-76,0,0,'Grain bridge',1,1,1] for i in range(12)]
        shore = ['Road',-27,-76,0,0,'Shore',2,2,1]
        other = ['Causeway',400,-76,0,0,'Other',1,1,1]
        sizes = {'Road':3.,'Causeway':4.}
        model = dict(layout=[shore,other,*beds])
        self.assertEqual(corridor(model,sizes),[*beds,shore])
        with self.assertRaises(ValueError):
            corridor(dict(layout=model['layout'][:-1]),sizes)

    def test_projection_ignores_identical_foreground_material(self):
        quad = np.zeros((6,8),'<f4')
        quad[:,:3] = [[-1,0,-1],[1,0,-1],[1,0,1],[-1,0,-1],[1,0,1],[-1,0,1]]
        layout = [['Causeway',x,0,0,0,'Grain bridge',1,1,1] for x in (-1,1)]
        layout.append(['Causeway',0,-.1,0,0,'Other',.25,1,1])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            quad.tofile(path/'city1.bin')
            pieces = {'Causeway':{'1':[['basalt',0,6]]}}
            (path/'city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
            depth,counts = trace(path,([0,-3,0],[0,0,0],36),1,96,bed_count=2)
        mask = np.isfinite(depth).reshape(72,96)
        self.assertFalse(mask[36,48])
        self.assertTrue(mask[36,12] and mask[36,84])
        self.assertEqual(counts['basalt'],mask.sum())

    def test_only_common_samples_contribute_to_luma(self):
        a = dict(depth=np.array([1.,np.inf,1.,1.]),rgb=np.zeros((4,3)),grey=np.zeros((4,3)))
        b = dict(depth=np.array([1.1,1.,np.inf,1.1]),rgb=np.eye(4,3)*100,
                 grey=np.repeat([[10],[255],[255],[30]],3,axis=1))
        stats = compare(a,b)
        self.assertAlmostEqual(stats['grey']['meanLuma'][1],20)
        self.assertAlmostEqual(stats['grey']['rmsContrast'][1],10)
        self.assertAlmostEqual(stats['rgb']['meanLuma'][1],10.63)
        self.assertAlmostEqual(stats['rgb']['depthMM'][1],100.)
        self.assertEqual(stats['rgb']['overlap'],.5)


if __name__=='__main__':
    unittest.main()
