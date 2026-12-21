"""Exercise door-specific target selection, world poses and capture identity."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh',*WORKSHOP,'review'):
    sys.path.insert(0,str(ROOT/folder))

import door_views as views


class DoorStudy(unittest.TestCase):
    def setUp(self):
        self.leaf=[views.LEAF,4,1,1,np.pi/2,'Arms',1,1,1]
        self.bay=[views.BAY,4.103,1,1,np.pi/2,'Arms',1,1,1]
        self.other=[views.LEAF,8,1,1,0.,'Other',1,1,1]
        self.near=['Block',23,1,0,0,'Near',2,2,1]
        self.far=['Block',35,1,0,0,'Far',2,2,1]
        self.model=dict(layout=[self.bay,self.other,self.leaf,self.near,self.far])
        self.sizes={views.LEAF:2,views.BAY:4,'Block':2}
        self.pose=([.25,-3,1.65],[0,0,1.18],35)

    def setting(self,key):
        return views.setting(self.model,self.sizes,key,'Arms',self.pose)

    def test_trace_first_with_surroundings(self):
        layout,world,sun=self.setting(views.LEAF)
        self.assertEqual(layout,[self.leaf,self.bay,self.other,self.near])
        np.testing.assert_allclose(world[0],[7,1.25,2.65])
        np.testing.assert_allclose(world[1],[4,1,2.18])
        np.testing.assert_allclose(sun,[.84,.55,.41])
        self.assertEqual(self.setting(views.BAY)[0][0],self.bay)

    def test_require_original_single_unit_placement(self):
        self.model['layout'].remove(self.leaf)
        with self.assertRaises(ValueError):
            self.setting(views.LEAF)
        self.model['layout'].append(self.bay)
        with self.assertRaises(ValueError):
            self.setting(views.BAY)
        self.leaf[-1]=.8
        self.model['layout'].append(self.leaf)
        with self.assertRaises(ValueError):
            self.setting(views.LEAF)

    def test_pair_detects_target_or_camera_change(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            for i,target in enumerate([self.leaf,self.bay]):
                info=dict(script=views.digest(Path(views.pell_views.__file__)),model='model',
                          helpers={'door_views':views.digest(Path(views.__file__))},
                          views={'Arms':dict(placements=[target])})
                folder=root/str(i)
                folder.mkdir()
                (folder/'index.json').write_text(json.dumps(info))
            with self.assertRaisesRegex(ValueError,'Placement change'):
                views.pair(root/'0',root/'1',root/'out')
            info['helpers']['door_views']='old'
            (folder/'index.json').write_text(json.dumps(info))
            with self.assertRaisesRegex(ValueError,'Camera driver changed'):
                views.pair(root/'0',root/'1',root/'out')


if __name__=='__main__':
    unittest.main()
