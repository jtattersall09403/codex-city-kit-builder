"""Ysan's outside, from its records: what the quests need, the gap between giant and head, the budget, and the guards of faults once cured."""
import json
import math
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]/"cities"/"ysan"
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"kits"/"core")]
import form  # noqa: E402
import giant  # noqa: E402
import head  # noqa: E402
import plan  # noqa: E402
import stone  # noqa: E402

D = HERE/"draft"
read = lambda f: json.loads((D/f).read_text())
NEEDED = "arrive.road arrive.jetty jetty.end diver.cords cords buyer.jetty keeper.shed keeper.mat keeper.chest berth.a berth.b".split()


class Ysan(unittest.TestCase):
    def test_every_quest_spot_stands(self):
        ids = [s["id"] for s in read("spots.json")]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([i for i in NEEDED if i not in ids], [])

    def test_a_space_with_one_front_says_so(self):
        """Once the tents did not say it: a refurnishing walked a way through each and left out the counter and the shelf across its back."""
        S = {s["id"]: s for s in read("spaces.json")["spaces"]}
        self.assertEqual(sorted(k for k, s in S.items() if s.get("one_way_in")), ["Burner", "Buyer", "HeadHall", "Mason", "Trader"])
        self.assertTrue(all(len(S[k]["ways_in"]) == 1 for k in S if S[k].get("one_way_in")))

    def test_stone_underfoot_through_every_doorway(self):
        """The sill between the passage and the drowned hall was once solid with nothing drawn: a black slot across the way in."""
        sys.path.insert(0, str(HERE/"inside"))
        import hall
        import rooms
        P = {k: f()[0] for k, f in hall.ROOMS.items()}
        T = np.asarray(rooms.tris(P, [(k, (0., 0., 0.), 0.) for k in hall.ROOMS])).reshape(-1, 3, 3)
        cx, y1 = hall.CELL[0], hall.HY[1]
        way = [(x, hall.AXIS) for x in np.arange(-31.5, -11.3, .1)]+[(cx, y) for y in np.arange(y1-1, y1+3.5, .1)]
        a, b, c = T[:, 0, :2], T[:, 1, :2], T[:, 2, :2]
        d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1])
        ok = abs(d) > 1e-6
        d = np.where(ok, d, 1)
        for x, y in way:
            u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d
            v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d
            z = u*T[:, 0, 2]+v*T[:, 1, 2]+(1-u-v)*T[:, 2, 2]
            self.assertTrue((ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (z < 1.3)).any(), f"nothing drawn underfoot at {x:.1f}, {y:.1f}")

    def test_sky_between_giant_and_head(self):
        """From the road, the jetty's end, the sea and the island. Once the head stood right in front of the giant."""
        spots = {s["id"]: s["metres"] for s in read("spots.json")}
        body = [plan.at(plan.GIANT, x, y)[:2] for x in (-21, 11) for y in (-10, 14)]
        skull = [plan.at(plan.HEAD, x, y)[:2] for x in (-4, 4) for y in (-9, 9)]
        for eye in (spots["arrive.road"], spots["jetty.end"], (95, -30), (150, 4)):
            mid = math.atan2((plan.GIANT[1]+plan.HEAD[1])/2-eye[1], (plan.GIANT[0]+plan.HEAD[0])/2-eye[0])
            a, b = [[math.remainder(math.atan2(y-eye[1], x-eye[0])-mid, math.tau) for x, y in P] for P in (body, skull)]
            gap = max(min(a)-max(b), min(b)-max(a))
            self.assertGreater(math.degrees(gap), 1.5, f"seen from {eye}")

    def test_nothing_stands_east_of_the_jetty(self):
        end = plan.world(plan.JX+40.5, 0, 0)[0]
        self.assertEqual([r["what"] for r in map(json.loads, (D/"refs.jsonl").read_text().splitlines()) if r["pos"][0] > end], [])

    def test_budget(self):
        self.assertLessEqual(len(list(read("lod/lod.json"))), len(read("bases.json")))
        self.assertLess(max(m["triangles"] for m in read("lod/lod.json")), 1500)

    def test_no_step_over_a_knee(self):
        self.assertLessEqual(giant.RISE, .40)

    def test_lid_stands_clear_of_the_ground(self):
        G = plan.heights()
        x, y, z = plan.at(plan.GIANT, *giant.LID)
        self.assertLess(max(plan.ground(G, x+i, y+j) for i in (-.6, 0, .6) for j in (-.6, 0, .6)), z-.1)

    def test_neck_stones_have_a_bed(self):
        """Two of them once stood on air, where the front of the neck is lower."""
        self.assertLess(min(giant.bed(x, y) for x in (.5, 1.6, 2.9) for y in (.5, .8)), giant.NECK-.3)
        self.assertGreater(giant.bed(2.5, -4.9), giant.NECK-.3)

    def test_jaw_hinge_is_solid(self):
        """Day once showed behind the home's table, through a gap at the corner of the mouth."""
        P = np.array([(s*2.3, y, z) for s in (-1, 1) for y in (-.1, .3, .7) for z in (1.4, 2., 2.6)])
        self.assertLess(head.whole(P).max(), 0)

    def test_stretched_sheet_is_refused(self):
        T = np.array([[(0, 0, 0), (1, 0, 0), (0, 1, 0)]], float)
        self.assertTrue(form.even(T, T[..., :2]))
        self.assertFalse(form.even(T, T[..., :2]*(1, .05)))

    def test_a_rope_round_a_stone_lies_on_it(self):
        """The slings of the drawn stone once stood off its top and turned square corners in the air, and read as rods."""
        from stock import mesh, strap
        M = mesh.Mesh()
        strap(M, (0, 0, 0), .96, 1.05, 2, .022)
        P = np.concatenate([v[0].reshape(-1, 3) for v in M.merged().values()])
        off = np.maximum(abs(P[:, 1])-.48, abs(P[:, 2])-.525)
        self.assertLess(off.max(), .022*1.8)
        self.assertGreater(np.hypot(.48-abs(P[:, 1]), .525-abs(P[:, 2])).min(), .02)       # it bends over the arris, and turns no square corner

    def test_the_raised_stone_rests_on_its_sledge(self):
        """Its two outer bearers once stood past its ends: it lay on the middle one alone and seemed to hang."""
        import haul
        import inspect
        import re
        src = inspect.getsource(haul)
        bars = [float(v) for v in re.search(r"for x in \((-[.\d]+), 0, ([.\d]+)\):.*under the load", src).groups()]
        lo, hi = (float(v) for v in re.search(r"block\(M, \((-[.\d]+), -.48, z0\), \(([.\d]+),", src).groups())
        self.assertGreater(bars[0]-.075, lo)
        self.assertLess(bars[1]+.075, hi)

    def test_two_doors_with_partners(self):
        doors = read("interactions.json")
        self.assertEqual({d["id"]: d["partner"] for d in doors}, {"ysan/last-arch": "ysan/hall/slab", "ysan/seat-lid": "ysan/hall/shaft"})


if __name__ == "__main__":
    unittest.main()


def test_no_day_through_the_walls_of_the_divers_room():
    """A crossing of joints once let the sky show as a white fleck beside the floor."""
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    out = stone.head_piece()
    T = np.concatenate([np.asarray(p[0], float).reshape(-1, 3, 3) for m in out.values() for p in m.merged().values()])
    world = rtcore_scene.EmbreeScene()
    TriangleMesh(world, T.astype('f4'))
    R = np.random.default_rng(2)
    for eye in ((-.5, -3.6, 1.9), (1.4, -2.6, 2.6), (.4, -4.4, 1.6), (-1.2, -2.2, 2.0)):
        to = np.stack([R.choice([-2.6, 2.6], 60000), R.uniform(-5., -1.9, 60000), R.uniform(1.2, 3.3, 60000)], 1)
        hit = world.run(np.repeat([eye], len(to), 0).astype('f4'), (to-eye).astype('f4')) >= 0
        assert hit.all(), (eye, to[~hit][:3])


def test_no_sky_through_the_giant_or_the_head():
    """Rays at what is solid by the form must meet stone, from all round; the joints of the skins once let the sky show."""
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    R = np.random.default_rng(3)
    for ms, f, eyes, lo, hi in ((stone.giant_pieces(), giant.whole, ((-30, -25, 3), (30, -20, 3), (0, 45, 3), (25, 30, 3), (-30, 30, 3), (0, -40, 3), (0, -9, 30)), (-15, -13, .5), (19, 18, 22)),
                                (stone.head_piece(), head.whole, ((14, 10, 2), (-14, 10, 2), (0, 22, 2), (-14, -10, 2), (12, -14, 2)), (-5, -8, .5), (5, 10, 9))):
        T = np.concatenate([np.asarray(p[0], float).reshape(-1, 3, 3) for m in ms.values() for p in m.merged().values()])
        world = rtcore_scene.EmbreeScene()
        TriangleMesh(world, T.astype('f4'))
        P = R.uniform(lo, hi, (150000, 3))
        P = P[f(P) < -.25]
        for eye in eyes:
            hit = world.run(np.repeat([eye], len(P), 0).astype('f4'), (P-eye).astype('f4')) >= 0
            assert hit.all(), (eye, P[~hit][:3])


def test_he_reads_as_a_seated_man():
    """Shoulders wide and well above the knees, a waist drawn in, sky under the finished arm and between the shins. Built once as two towers and a lump."""
    at = lambda x, y, z: giant.mass(np.array([[x, y, z]], float))[0]
    wide = lambda y, z: np.ptp([x for x in np.arange(-12, 12, .1) if giant.body(np.array([[x, y, z]]))[0] < 0])
    assert giant.SHO[2]-giant.KNEE[2] > 4 and wide(-3.1, 16.5) > 1.5*wide(-3.1, 10.5)
    assert at(-6.6, 4.5, 13.2) > .2 or at(-6.6, 2.5, 13.2) > .2       # under the arm
    assert at(0, 12.2, 8.) > 1 and at(5.5, 5.5, 4.) > .2             # between the shins, and under a thigh
    assert giant.nape(np.array([[1.1, -5., giant.NECK+2]]))[0] < 0     # the neck broke ragged
