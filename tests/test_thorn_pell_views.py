"""Measure the intended fitting with its neighbours available for occlusion."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

import pell_views as views


class Yard(unittest.TestCase):
    def setUp(self):
        self.pell = [views.PELL,-152,-61,0,0,'Practice',1,1,1]
        self.second = [views.PELL,-152,-59,0,0,'Practice',1,1,1]
        self.door = [views.ISSUE,-156,-75,0,0,'Arms',1,1,1]
        self.wall = ['Wall',-135,-70,0,0,'East',2,2,1]
        self.distant = ['Wall',-130,-70,0,0,'Other',2,2,1]
        self.model = dict(layout=[self.door,self.wall,self.distant,self.second,self.pell])
        self.sizes = {views.ISSUE:2,views.PELL:1,'Wall':2}

    def test_measure_both_in_order_and_keep_occluders(self):
        self.assertEqual(views.yard(self.model,self.sizes,views.PELL,0),
                         [self.pell,self.door,self.wall,self.second])
        self.assertEqual(views.yard(self.model,self.sizes,views.PELL,1)[0],self.second)
        self.assertEqual(views.yard(self.model,self.sizes,views.ISSUE,0)[0],self.door)

    def test_missing_or_duplicate_targets_fail(self):
        self.model['layout'].pop()
        self.model['layout'].append(self.door)
        for key in (views.PELL,views.ISSUE):
            with self.assertRaises(ValueError):
                views.yard(self.model,self.sizes,key,0)

    def test_moved_target_fails_before_image_comparison(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            for i,position in enumerate((self.pell,self.second)):
                capture = dict(model='control',script=views.digest(Path(views.__file__)),
                               helpers={},views={'Practice':dict(placements=[position])})
                root = path/str(i)
                root.mkdir()
                (root/'index.json').write_text(json.dumps(capture))
            with self.assertRaisesRegex(ValueError,'Placement change'):
                views.pair(path/'0',path/'1',path/'pair')


if __name__=='__main__':
    unittest.main()
