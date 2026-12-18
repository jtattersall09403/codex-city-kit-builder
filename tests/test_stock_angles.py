"""Oblique openings and false positives from within closed assemblies."""
import unittest
from test_stock_focus import layer
import stock_angles as angles
import numpy as np

class Glance(unittest.TestCase):
    def shoot(self,cover=None,mask=None):
        deck,owner=layer(0,0)
        deck[:,:2]*=.01
        parts={'oak':(deck,owner)}
        if cover is not None:parts['leafcards' if mask is not None else 'iron']=cover
        scene=angles.sight.Carrier(parts,2,mask)
        return angles.investigate(scene,0,['board','cover'],72)
    def test_open(self):
        row=self.shoot()
        self.assertGreater(row['camera']['frontPixels'],0)
        self.assertTrue(row['camera']['outside'])
    def test_covered(self):
        row=self.shoot(layer(.01,1))
        self.assertIsNone(row['camera'])
        self.assertEqual(row['blockers'],[['cover',row['probes']]])
    def test_inside(self):
        top,t=layer(.23,1)
        top[:,:2]*=3
        self.assertFalse(self.shoot((top,t))['camera']['outside'])
    def test_mask(self):
        for val in (0,255):
            cam=self.shoot(layer(.009,1),np.full((16,16,1),val,dtype='u1'))['camera']
            self.assertEqual(bool(cam),val==0)
    def test_side_gap(self):
        top,t=layer(.05,1)
        top[:,:2]*=.024
        self.assertTrue(self.shoot((top,t))['camera']['outside'])
