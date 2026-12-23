"""Tsonac working arc, two stops and shared crane sockets, without map files."""
import importlib.util
import json
from math import pi
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for source in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','kits/arnesian','review'):
    sys.path.append(str(ROOT/source))
from fabric import Fabric, frame
import quay_crane as stock

spec=importlib.util.spec_from_file_location('cargo_probe',ROOT/'cities/tsonac/workshop/crane/sweep.py')
trial=importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)
META=json.loads((ROOT/'kits/materials/scales.json').read_text())


class CraneTests(unittest.TestCase):
    def test_bad_travel_stops_before_assembly(self):
        for kwargs in (dict(drop=3.20),dict(drop=5.12),dict(drop=np.nan),
                       dict(swing=-.1),dict(swing=3.15),dict(swing=np.inf)):
            f=Fabric('Bad')
            with self.assertRaises(ValueError):
                stock.crane(f,**kwargs)
            self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_static_cuts(self):
        near=None
        for level in (0,1):
            f=Fabric(trial.KEY,level,profile='game')
            stock.crane(f)
            parts=f.pack(META)
            self.assertTrue({'iron','bronze','ironred','malachite','freestone','cord','drift'}<=parts.keys())
            xyz=np.vstack(list(parts.values()))[:,:3]
            self.assertTrue(np.isfinite(xyz).all())
            self.assertLess(len(xyz)//3,(37000,6700)[level])
            self.assertEqual(len(f.hulls),32)
            mesh=xyz.reshape(-1,3,3)
            self.assertGreater(trial.swept_frame(mesh,trial.reservations())['innerGap'],.35)
            self.assertGreater(trial.contact(mesh,[1.162,.341,2.189,.16,.13,.2]),0)
            self.assertGreater(trial.contact(mesh,[0,-4.65,3.621,.2,.1,.16]),0)
            self.assertEqual(trial.contact(mesh,[1.895,.341,.496,.916,.916,2.33]),0)
            if near:
                self.assertEqual(near.hulls,f.hulls)
                self.assertEqual(near.sockets,f.sockets)
            near=f

    def test_both_stops_and_turn(self):
        x,y,z=trial.PIVOT
        for a,drop,target in [(0,stock.PICK,[x+4.65,y]),(pi/2,stock.CARRY,[x,y+4.65]),
                              (pi,stock.PICK+z-trial.FLOAT,[x-4.65,y])]:
            f=Fabric(trial.KEY,1,profile='game')
            with f.at(x,y,z,pi/2):
                stock.crane(f,swing=a,drop=drop)
            poses={name:xyz for name,*xyz in f.sockets}
            np.testing.assert_allclose(poses['sling'][:3],[*target,z+stock.SEAT+drop-.803])
            np.testing.assert_allclose(poses['hook'][:3],[*target,z+stock.SEAT+drop-.855])
            stands=[p for k,*p in f.sockets if k=='crankStand']
            self.assertEqual(len(stands),2)
            if a in (0,pi):
                spot=stands[int(a==0)]
                direction=frame(spot[-1])[:2,0]
                np.testing.assert_allclose(np.subtract(poses['crank'][:2],spot[:2]),.733*direction,
                                           atol=1.e-9)

    def test_cargo_envelope(self):
        slots=trial.reservations()
        proof=trial.envelope(trial.PIVOT,7.344,slots)
        self.assertGreater(proof['margins']['buyerStation'],.20)
        self.assertGreater(proof['margins']['publicRoute'],.90)
        self.assertGreater(proof['margins']['carriedFloor'],.56)
        for pivot,kwargs in [((46,10,1.5),{}),((48.3,14.5,1.5),{}),
                             (trial.PIVOT,dict(sway=8)),(trial.PIVOT,dict(width=2.4))]:
            with self.assertRaises(ValueError):
                trial.envelope(pivot,7.344,slots,**kwargs)
        with self.assertRaises(ValueError):
            trial.envelope(trial.PIVOT,7.344,dict(slots,blocked=[43.65,12.5,1.5,1.2,1.2,2.33]))


if __name__=='__main__':
    unittest.main()
