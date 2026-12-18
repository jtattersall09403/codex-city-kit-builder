"""Triangulating a splayed deck as a quad must not cut through the clay."""
import os, sys, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

for area in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/area))
from fabric import Fabric
import rings


def height(mesh, seat):
    scene = EmbreeScene()
    triangles = TriangleMesh(scene, np.ascontiguousarray(mesh[:, :3].reshape(-1, 3, 3)))
    hit = scene.run((seat+[0,0,1]).astype('f'),np.tile(np.array([0,0,-1],'f'), (len(seat),1)),output=1)
    if (hit['geomID']<0).any():
        raise AssertionError('Gap across a continuous pitched sheet')
    return 1-hit['tfar']


@patch.dict(os.environ, KEEP_BURIED='1')
class SplayedDeck(unittest.TestCase):
    def fabricate(self, corners, lod):
        roof = Fabric('RakingDeck', lod, profile='game')
        # Examine both continuous layers even where cap rolls and beams cover them.
        with patch.object(rings,'cover_between'), patch.object(roof,'beam'):
            rings.tiles(roof, corners)
        return roof.pack({'oak':[.91], 'fired':[1.283], 'clay':[2.32]})

    def test_two_directions_of_twist(self):
        s,t = np.meshgrid(np.linspace(.02,.98,67), np.linspace(.02,.98,91))
        s,t = s.reshape(-1,1), t.reshape(-1,1)
        for left,right in ((4.8,2.7),(2.7,4.8)):
            corners = np.array([[0,0,5],[2.4,0,5],[-.23,-left,3],[2.51,-right,3]])
            p,q,a,b = corners
            seat = ((1-s)*p+s*q)*(1-t)+((1-s)*a+s*b)*t
            for lod in (0,1):
                with self.subTest(left=left,lod=lod):
                    mesh = self.fabricate(corners,lod)
                    deck = height(mesh['oak'],seat)
                    pan = height(mesh['clay' if lod else 'fired'],seat)
                    self.assertLess(np.max(abs(deck+.056)), .069 if lod else .027)
                    self.assertGreater(np.min(pan-deck), .029)
                    self.assertLess(np.max(pan-deck), .13)
                    self.assertLessEqual(sum(len(v)//3 for v in mesh.values()), 204 if lod else 620)

    def test_untwisted_trapezoid_keeps_its_stock(self):
        corners = np.array([[0,0,5],[2.4,0,5],[-.23,-4.,3],[2.51,-4.,3]])
        for lod in (0,1):
            mesh = self.fabricate(corners,lod)
            self.assertEqual(len(mesh['oak'])//3,12)


if __name__=='__main__':unittest.main()
