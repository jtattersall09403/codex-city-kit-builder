"""Exercise both fitted shield recipes across the workshop and game profiles."""
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('core','materials','blackwood','thornmarsh'):
    sys.path.insert(0,str(ROOT/'kits'/sub))

from fabric import Fabric
from moth_house import _facing
from moth_yard import _drill


def stock(practice,cut,profile='game'):
    f=Fabric('MothPell' if practice else 'TmMothArmsJamb',cut,profile=profile)
    if practice:
        _drill(f)
    else:
        _facing(f,role='MothArms')
    return f


def points(f,material):
    return np.concatenate([t for t,_,_ in f.faces[material]])


class Buckler(unittest.TestCase):
    def test_frames_survive_all_cuts(self):
        for practice in (True,False):
            base=stock(practice,0,'source')
            for cut in (0,1):
                other=stock(practice,cut)
                self.assertEqual(other.sockets,base.sockets)
                np.testing.assert_allclose(other.hulls,base.hulls)

    def test_overhanging_issue_and_straps(self):
        for cut in (0,1):
            f=stock(False,cut)
            pins=points(f,'bronze')
            for x in (1.077,1.395):
                for z in (1.256,2.044):
                    cap=pins[(abs(pins[:,0]-x)<.023)&(abs(pins[:,2]-z)<.023)]
                    self.assertLessEqual(cap[:,1].min(),-.2649)
                    self.assertGreater(cap[:,1].max(),-.249)
            # Every point on the metal must project within the frontage
            # of a contact box. Check front depth separately in pell_check.
            samples=np.concatenate([pins,points(f,'iron')])
            covered=np.zeros(len(samples),bool)
            for h in f.hulls:
                self.assertGreaterEqual(abs(h[0])-h[3]/2,.923)
                covered|=(np.abs(samples[:,[0,2]]-np.array(h)[[0,2]])<=np.array(h)[[3,5]]/2+1e-6).all(1)
            self.assertTrue(covered.all())

    def test_forged_lip_is_inside_contact(self):
        # Project the actual vertices, including off-radius variations.
        for cut in (0,1):
            f=stock(True,cut)
            samples=np.concatenate([points(f,m) for m in ('iron','bronze')])
            mask=np.zeros(len(samples),bool)
            for h in f.hulls:
                local=(samples-h[:3])@np.array(h[6:]).reshape(3,3)
                mask|=(abs(local)<=np.array(h[3:6])/2+1e-6).all(1)
            self.assertTrue(mask.all())

    def test_practice_board_and_rim(self):
        for cut in (0,1):
            f=stock(True,cut)
            wood=points(f,'oak')
            disc=wood[(wood[:,2]>.88)&(wood[:,1]<-.24)]
            self.assertAlmostEqual(np.ptp(disc[:,1]),.052,places=5)
            self.assertGreater(np.ptp(disc[:,0]),.63)
            rim=points(f,'iron')
            self.assertGreater(np.ptp(rim[:,0]),.68)
            self.assertLess(rim[:,1].min(),disc[:,1].min()-.02)
            self.assertGreater(rim[:,1].max(),disc[:,1].min()+.02)


if __name__=='__main__':
    unittest.main()
