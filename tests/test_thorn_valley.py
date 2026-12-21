"""A shifted return must fail even though the parent would catch rain."""
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

import high_gable
import house
import roomkit
import valley


class Valley(unittest.TestCase):
    @patch.dict(os.environ, KIT_PROFILE='game')
    def test_valley(self):
        scales = json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        for style,w,d in [('temple',3,2),('palace',5,3)]:
            b = dict(style=style,w=w,d=d,levels=2)
            rows,lib = [],{}
            def put(k,*args):
                if k.startswith('TmFold') or k.endswith('Gable'):
                    rows.append([k,*args,'roof',1,1,1])
            house.assemble(lib,put,**b)
            high_gable.dress(lib,put,b)
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                model,_ = roomkit.bake(root,{r[0]:lib[r[0]] for r in rows},rows,scales,interior=False)
                gable = model['pieces'][rows[-1][0]]
                for h in gable['hulls']:
                    if h[5]==.163:
                        y = h[1]-sum(abs(a)*b/2 for a,b in zip(h[9:12],h[3:6]))
                        self.assertGreaterEqual(y,high_gable.Cut.front-.135001)
                for cut in ('render','far','collision'):
                    with self.subTest(style=style,cut=cut):
                        actual = valley.measure(root/'atlas',b,cut)
                        self.assertEqual(actual['failed'],0,actual)
                        self.assertGreaterEqual(actual['minMm'],200)
                        shifted = valley.measure(root/'atlas',b,cut,withdraw=.94)
                        self.assertGreater(shifted['failed'],0)


if __name__=='__main__':
    unittest.main()
