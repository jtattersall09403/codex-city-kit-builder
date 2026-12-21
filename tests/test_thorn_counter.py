"""Prove the flagged bud is the only change to a packed counter."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

import counter_trial
import homestead
import roomkit


class CounterTrial(unittest.TestCase):
    @patch.dict(os.environ,KIT_PROFILE='game')
    def test_ends_and_front(self):
        scales = json.loads((ROOT/'kits/materials/scales.json').read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            for name,flags in [('original',{}),('revised',{'single_bud':True})]:
                def make(f):
                    homestead.counter(f,[(-.563,1.126,1.061),(.563,1.126,1.061)],True,**flags)
                roomkit.bake(parent/name,{'Stock':make},[['Stock',0,0,0,0,'trial',1,1,1]],scales)
            a,b = [parent/k/'atlas' for k in ('original','revised')]
            result = counter_trial.compare(a,b)
            self.assertEqual(result['changes'],[dict(piece='Stock',material='smoked',removed=512)])
            with self.assertRaises(ValueError):
                counter_trial.compare(b,a)


if __name__=='__main__':
    unittest.main()
