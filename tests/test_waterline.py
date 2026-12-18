"""In-memory-shaped fixture written in the release atlas layout."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'review'))
import waterline


def panel(z, a=3.17, b=.66):
    p = np.zeros((6, 8), dtype='<f4')
    p[:, :2] = [[-a,-b],[a,-b],[a,b],[-a,-b],[a,b],[-a,b]]
    p[:, 2] = z
    p[:, 5] = 1
    return p


class PackedWaterline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.atlas = Path(tmp.name)
        self.fleet = self.atlas/'fleet.json'
        self.output = self.atlas/'check.json'
        self.fleet.write_text(json.dumps([dict(name='Relay', type='Canoe',
            centre=[73.,-182.,.21], yaw=1.19)]))

    def write(self, floor=.12, far=None, hood=False, shift=0., yaw=1.19):
        # Both objects are translated and rotated. Unscaled water is only
        # slightly wider than the boat, so a misplaced yaw cannot pass.
        water = ['Water',73.+shift,-182.,.2,1.19,'River',1,1,1]
        hull = ['Canoe',73.,-182.,.21,yaw,'Relay',1.02,.86,.93]
        pieces = {'Water':{},'Canoe':{}}
        for lod in (0,1):
            top = floor if not lod or far is None else far
            w = panel(0,3.30,.67)
            boat = np.vstack([panel(-.337),panel(top)] + ([panel(.73)] if hood else []))
            with (self.atlas/f'city{lod}.bin').open('wb') as stream:
                w.tofile(stream)
                boat.tofile(stream)
            pieces['Water'][str(lod)] = [['glaze',0,len(w)]]
            pieces['Canoe'][str(lod)] = [['oak',w.nbytes,len(boat)]]
        (self.atlas/'city.json').write_text(json.dumps(dict(layout=[water,hull],pieces=pieces)))

    def run_check(self, game=.2):
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            return waterline.main(['--atlas',str(self.atlas),'--fleet',str(self.fleet),
                '--out',str(self.output),'--game-water',str(game),'--pitch','.02'])

    def test_transforms_and_both_streams(self):
        self.write()
        self.assertEqual(self.run_check(),0)
        report = json.loads(self.output.read_text())
        self.assertEqual([c['lod'] for c in report['checks']],[0,1])
        for row in report['checks']:
            self.assertAlmostEqual(row['clearanceM'],.01+.12*.93,places=5)
            self.assertEqual(row['floodedM2'],0)

    def test_far_only_regression(self):
        self.write(far=-.17)
        self.assertEqual(self.run_check(),1)
        near, far = json.loads(self.output.read_text())['checks']
        self.assertFalse(near['failures'])
        self.assertAlmostEqual(far['depthM'],.17*.93-.01,places=5)
        self.assertGreater(far['floodedM2'],4.)

    def test_hood_cannot_conceal_submerged_sole(self):
        self.write(floor=-.16,hood=True)
        self.assertEqual(self.run_check(),1)
        row = json.loads(self.output.read_text())['checks'][0]
        self.assertEqual(row['floodedM2'],0.)
        self.assertGreater(row['hiddenM2'],2.)

    def test_raft_platform_reserve_excludes_floating_logs(self):
        water = waterline.Surface(panel(0, 4, 3)[:, :3].reshape(-1, 3, 3))
        plane = ['Water',0,0,0,0,'River',1,1,1]
        hull = ['TailRaft',0,0,0,.56,'Raft',1,1,1]
        for z, expected in ((.135, []), (.09, ['less than 100 mm dry reserve'])):
            # Log ends continue beyond the raised deck and may stay wet.
            tri = np.vstack([panel(-.08,2,.77), panel(z,1.36,.73)])
            result = waterline.inspect(hull,tri[:, :3].reshape(-1,3,3),water,plane,.012,0.)
            self.assertEqual(result['failures'],expected)
            self.assertAlmostEqual(result['clearanceM'],z,places=5)

    def test_water_mismatch_and_no_reserve(self):
        self.write()
        self.assertEqual(self.run_check(game=.18),1)
        self.write(floor=.06)
        self.assertEqual(self.run_check(),1)

    def test_misplaced_and_missing_assets(self):
        self.write(shift=1.)
        self.assertEqual(self.run_check(),2)
        self.write(yaw=.7)
        self.assertEqual(self.run_check(),2)
        self.write()
        (self.atlas/'city1.bin').write_bytes(panel(0.).tobytes())
        self.assertEqual(self.run_check(),2)


if __name__ == '__main__':
    unittest.main()
