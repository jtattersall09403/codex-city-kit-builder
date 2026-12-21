"""No image maps or SSE writer needed for the landing checks."""
from pathlib import Path
import json
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'cities/tsonac/workshop/landing'))
import probe
import headroom
from fabric import Fabric
import landing

META = json.loads((ROOT/'kits/materials/scales.json').read_text())


class ArnesianLanding(unittest.TestCase):
    def test_fit_bounds(self):
        for opts in [dict(water=-.046),dict(water=.051),dict(bed=-.1),dict(bed=-5.),
                     dict(water=np.nan),dict(bed=np.inf)]:
            f = Fabric('Invalid')
            with self.assertRaises(ValueError):
                landing.landing(f,**opts)
            self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_survey(self):
        with np.load(probe.TERRAIN) as grid:
            a = probe.Bank(37,0).survey(grid)
            b = probe.Bank(33,-5).survey(grid)
            self.assertLess(a['upperWalk'][1],0)
            self.assertGreater(b['upperWalk'][1],1.5)
            for bank in [a,b]:
                self.assertLessEqual(bank['bed'],bank['foundation'][0]-.55)
                self.assertLess(bank['berth'][1],-.4)

    def test_tree_and_pole_exclusions(self):
        # Synthetic stem and low branch crossing a reserve, then moved clear.
        boxes = probe.reservations(0.)
        for role,points in [('stair3',[[-.1,.83,0],[.1,.83,0],[.1,.83,3.]]),
                            ('pole',[[.55,4,3.8],[1.35,4,3.8],[1.35,4,3.97]])]:
            mesh = np.array([points])
            self.assertEqual(probe.contacts(mesh,boxes[role]),1)
            self.assertEqual(probe.contacts(mesh+[2,0,0],boxes[role]),0)

    def test_orientation(self):
        f = Fabric('Rotated',1,profile='game')
        with f.at(10,5,.22,-np.pi/2):
            landing.landing(f,bed=-1.29,water=.05)
        sockets = {}
        for role,*xyz,a in f.sockets:
            sockets.setdefault(role,[]).append(xyz)
        np.testing.assert_allclose(sockets['walk'],[[8.40,5,1.72]])
        np.testing.assert_allclose(sockets['landing'],[[13.15,5,.738]])
        self.assertEqual(len(sockets['eye']),4)
        seat = sockets['shoreBitt'] + [x for x in sockets['bitt'] if x[0]<13.5]
        gap = np.linalg.norm(np.array(sockets['eye'])[:,None,:]-seat,axis=-1)
        self.assertLess(gap.min(axis=0).max(),.001)
        self.assertEqual(len(f.hulls),20)

    def test_footing_and_swept_body(self):
        # Run both cuts down the steepest stair. The headroom test sweeps
        # the 32/70 m game radius over the tread centres, corners and ends.
        for level in [0,1]:
            f = Fabric(probe.KEY,level,profile='game')
            landing.landing(f,bed=-1.29,water=-.045)
            rows = np.vstack(list(f.pack(META).values()))
            mesh = rows.reshape(-1,3,8)[:,:,:3]
            sample = probe.measure(mesh,-.045)
            self.assertLess(sample['maxStep'],.19)
            self.assertGreater(min(sample['rubbingContactMm']),0)
            heights = sample['treadCentreHeights'][1]
            y = [-1.2]+[(i+.5)*landing.GOING for i in range(5)]+[2.12,2.8]
            y += [landing.EDGE-.17+(i+.5)*.187 for i in range(4)]
            y += [landing.REACH+.08,landing.REACH+.51]
            path = np.column_stack((np.zeros(len(y)),y,heights))
            for p,q in zip(path,path[1:]):
                self.assertIsNone(headroom.test(mesh,p,q,top=2.33))


if __name__=='__main__':
    unittest.main()
