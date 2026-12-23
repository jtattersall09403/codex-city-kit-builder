"""Exercise shore fixups against packed stock. No large maps or writer needed."""
import json
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'cities/tsonac/workshop/shore'))
import inspect_shore as shore
import shore_seat
from fabric import Fabric,frame
import landing

META=json.loads((ROOT/'kits/materials/scales.json').read_text())


def build(f):
    return np.vstack(list(f.pack(META).values())).reshape(-1,3,8)[:,:,:3]


class Shore(TestCase):
    def test_held_inputs(self):
        record=shore.fit.read(shore.HERE.parent/'crane/report.json')
        np.testing.assert_allclose(shore.sweep.ORIGIN,record['placement']['landing'])
        np.testing.assert_allclose(shore.sweep.PIVOT,record['placement']['pivot'])
        self.assertLessEqual(max(c['bounds'][1][2] for c in record['cuts'].values()),shore.HOOK_TOP)
        self.assertRaises(ValueError,shore_seat.seat_depth,float('nan'))
        self.assertRaises(ValueError,shore_seat.seat_depth,.56)
        with self.assertRaises(ValueError):
            shore_seat.carver(Fabric('BadSeat'),11,41.6)

    def test_cargo_controls(self):
        route=shore.crane_clearance()
        self.assertGreater(route['originalOverlap_m2'],11)
        self.assertGreater(route['loadClear_m'],.08)
        with patch.object(shore,'LIMIT',1.80),self.assertRaises(ValueError):
            shore.crane_clearance()

    def test_footing_and_departure(self):
        site=shore.fit.TRIAL
        lib,layout,base=shore.layout(site)
        # Fit both the existing and repaired runs to the exact same terrain.
        heights=[]
        for repaired in (False,True):
            f=Fabric(shore.STEPS,0,profile='game')
            if repaired:
                lib[shore.STEPS](f)
            else:
                landing.landing(f,bed=base)
            xyz=build(f)@frame(-np.pi/2).T+shore.sweep.ORIGIN
            placed=shore.placement(xyz,[0,0],site)
            points=shore.fit.world(shore.dense(shore.paths()['board'])[:30],site)
            heights.append(shore.heights(placed,points))
            if repaired:
                dep=shore.departure(xyz,site)
                self.assertGreater(dep['outsideOriginal'],.014)
                self.assertGreater(dep['lowClear'],.44)
                self.assertAlmostEqual(dep['swept'][3]-dep['swept'][1],4.2)
        self.assertGreater(abs(np.diff(heights[0])).max(),.8)
        self.assertLess(abs(np.diff(heights[1])).max(),.2)

    def test_two_beds(self):
        records=shore.fit.read(shore.HERE/'report.json')
        for key,site in shore.CONTEXTS.items():
            lib,_,base=shore.layout(site)
            self.assertEqual(records[key]['base'],base)
            f=Fabric(shore.DECK,1,profile='game')
            lib[shore.DECK](f)
            sockets=[s[1:4] for s in f.sockets if s[0]=='sole']
            self.assertEqual(len(sockets),52)
            for x,y,z in sockets:
                minimum=shore.fit.bed_range(shore.box(x-.27,y-.27,x+.27,y+.27),site)[0]
                self.assertGreaterEqual(minimum-z,.55-1e-6)
            for cut in records[key]['cuts'].values():
                self.assertGreater(cut['bearing']['minEmbed'],.55)
                self.assertLess(max(v['maxStep'] for v in cut['walks'].values()),.19)
                self.assertGreater(cut['departure']['lowClear'],.44)
            checks=records[key].get('renders',{})
            for name,view in checks.items():
                self.assertEqual(shore.thorn_lens.digest(shore.HERE/(name+'.jpg')),view['sha256'])


if __name__=='__main__':
    main()
