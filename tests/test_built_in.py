"""What a player sees from any side: sewn cloth, blind bays that agree inside and out, fitted desks, and the fixed gear of the pit and the hold."""
import sys, unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'kits'/k) for k in ('core', 'materials', 'blackwood')]
from fabric import Fabric
import hold, homestead, pitworks, reedrooms, shopfloor, wardrooms


def points(f, *materials):
    return np.concatenate([np.asarray(p) for m in materials for p, *_ in f.faces[m]])


class BuiltIn(unittest.TestCase):
    def test_a_worked_lozenge_lies_on_its_cloth(self):
        x, w, h, top = 0., .554, 1.141, 3.072
        f = Fabric('Lodge4', 0); reedrooms.banner(f, x, .278, top, w, h, 'madder')
        cloth = [np.asarray(p) for p, *_ in f.faces['straw'] if len(p) == 4]
        sewn = [np.asarray(p) for p, *_ in f.faces['madder'] if np.asarray(p)[:, 2].max() < top-.05]
        self.assertGreater(len(sewn), 8)
        for p in sewn:
            c = p.mean(0); gap = min(abs(float(np.dot(np.cross(q[1]-q[0], q[2]-q[0]), c-q[0]))/np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0]))) for q in cloth if q[:, 0].min()-.001 <= c[0] <= q[:, 0].max()+.001 and np.ptp(q[:, 2]) > .2)
            self.assertLess(gap, .025)          # the lining is 7 mm behind the cloth

    def test_the_street_side_is_solid_where_the_stair_climbs(self):
        d = homestead.dark()
        self.assertEqual(sum(bool(v) for v in d.values()), 27)
        self.assertEqual(d['Tenement 23'], {(0, 1)})
        self.assertIn("stairs.get(name", (ROOT/'cities/gideon/district.py').read_text())

    def test_no_stone_comes_through_a_fitted_desk(self):
        f = Fabric('HomeCastleBankTallyHouse', 0); shopfloor.bay(f, 'W', 'ochre', board=True)
        sill = points(f, 'patina'); self.assertGreater(sill[:, 2].min(), .919); self.assertLess(sill[:, 1].max(), .405)
        self.assertFalse(f.faces.get('freestone'))

    def test_the_arcade_glass_is_seen_from_along_the_wall(self):
        f = Fabric('HomeCastleBankTallyHouse', 0); wardrooms.paired(f)
        self.assertGreater(points(f, 'quarry')[:, 1].max(), .29)          # the wall's own face is at .38

    def test_a_firebox_is_deep_and_black(self):
        f = Fabric('Home25', 0); homestead.firebox(f); P = points(f, 'shadow', 'smoked')
        back = P[(abs(P[:, 0]) < .3) & (P[:, 2] > .3)]
        self.assertTrue(.28 < back[:, 1].max() < .30)          # before a stud and a sill, behind the arch
        self.assertNotIn('fired', f.faces)

    def test_pit_gear_costs_little(self):
        import json
        meta = json.loads((ROOT/'kits/materials/scales.json').read_text())
        for make, extra in ((pitworks.stand, ()), (pitworks.standing_step, (2.6,)), (pitworks.pell, ()), (pitworks.bell, ()), (pitworks.odds, ())):
            f = Fabric('RuctionHall', 0, profile='game'); make(f, *extra); n = sum(len(v)//3 for v in f.pack(meta).values())
            self.assertTrue(200 < n < 2500, (make.__name__, n))

    def test_the_hold_has_its_frames(self):
        spec = hold.rooms()['Salt hold'] if hasattr(hold, 'rooms') else None
        self.assertIn('stall', spec['stowage']); self.assertIn('rack', spec['stowage'])


if __name__ == '__main__': unittest.main()
