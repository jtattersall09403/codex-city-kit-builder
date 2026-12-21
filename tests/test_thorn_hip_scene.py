"""Installed hip front-face, neighbour selection and depth regression tests."""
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

from hip_scene import compare_images, neighbourhood, trace


class InstalledHip(unittest.TestCase):
    def test_occluder_between_eye_and_roof(self):
        model = dict(layout=[['TmHip32',0,0,0,0,'Barracks',1,1,1],
                             ['TmHip32',7,-12,0,0,'Captain',2,2,1],
                             ['TmHip32',22,-4,0,0,'Bond',1,1,1]])
        chosen = neighbourhood(model,{'TmHip32':2},'Barracks',[0,-16,1.65])
        self.assertEqual(len(chosen),2)
        self.assertEqual(chosen,model['layout'][:2])

    def test_hidden_and_reversed_half(self):
        # Another roof made with the same prototype hides the centre.
        # The right triangle faces away. Test with and without a recessed back.
        face = np.array([[[-1,0,-1],[1,0,-1],[1,0,1]],
                         [[-1,0,-1],[1,0,1],[-1,0,1]]],dtype='f')
        roof = ['TmHip32',0,0,0,0,'Barracks',1,1,1]
        other = ['TmHip32',0,-.1,0,0,'Captain',.25,1,1]
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            for offset in (None,.01,0.):
                front = [face[0,::-1],face[1]]
                if offset is not None:
                    front.append(face[0]+[0,offset,0])
                data = np.zeros((len(front),3,8),dtype='<f4')
                data[:,:,:3] = front
                data.tofile(path/'city0.bin')
                pieces = {'TmHip32':{'0':[['fired',0,len(front)*3]]}}
                (path/'city.json').write_text(json.dumps(dict(layout=[roof,other],pieces=pieces)))
                depth,stats = trace(path,([0,-3,0],[0,0,0],36),0,96)
                line = np.isfinite(depth).reshape(72,96)[36]
                self.assertFalse(line[48])
                self.assertTrue(line[25] and line[70])
                self.assertEqual(stats['lost']>0,offset is None)
                self.assertEqual(stats['deeper1mm']>0,offset==.01)

    def test_separate_grey_and_textured_samples(self):
        a = dict(depth=np.array([1.,np.inf,1.]),grey=np.zeros((3,3)),rgb=np.zeros((3,3)))
        b = dict(depth=np.array([1.1,1.,np.inf]),grey=np.full((3,3),5),rgb=np.eye(3)*18)
        stats = compare_images(a,b)
        self.assertEqual(stats['grey']['meanAbsolute'],5)
        self.assertEqual(stats['rgb']['meanAbsolute'],6)
        self.assertAlmostEqual(stats['rgb']['depthMM'][1],100.)
        self.assertAlmostEqual(stats['rgb']['overlap'],1/3)


if __name__=='__main__':
    unittest.main()
