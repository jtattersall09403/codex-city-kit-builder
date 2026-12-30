"""Teel-Fen's files agree with its brief: the spots, the enemies' distance, the line, the one door, the costs, and the room of hands."""
import json
import math
import unittest
from pathlib import Path

D = Path(__file__).resolve().parents[1]/"cities"/"teel-fen"/"draft"
read = lambda n: json.loads((D/n).read_text())
ASKED = """arrive.road thing.mn03.sealed-scar npc.mn.heem-jasa bed.heem-jasa bed.hulzeeth bed.paa-shei figure.last figure.last.faced vision npc.mn03.sap-taker-1 npc.mn03.sap-taker-2
 npc.mn03.sap-taker-3 thing.mn.unbound-note thing.mn.sap-jar way.neck way.legs bow.sedge way.south-east hand.a hand.b hand.c hand.d hand.e hand.f hand.g hand.h body.wall scar.hand tree.hist""".split()


class TeelFen(unittest.TestCase):
    def setUp(self):
        s = read("spots.json")
        self.spots = {r["id"]: r for r in (s["spots"] if isinstance(s, dict) else s)}
        self.refs = [json.loads(q) for q in (D/"refs.jsonl").read_text().splitlines()]

    def test_every_spot_asked_for(self):
        self.assertEqual([k for k in ASKED if k not in self.spots], [])

    def test_the_line(self):
        line = [r for r in self.refs if r["key"].startswith(("ARGTeelFigure", "ARGTeelLast"))]
        self.assertGreaterEqual(len(line), 33)
        self.assertLess(max(r["scale"] if isinstance(r.get("scale"), (int, float)) else 1 for r in self.refs), 1.001)

    def test_enemies_are_far(self):
        m = lambda i: self.spots[i]["metres"]
        for i in (1, 2, 3):
            a, b = m(f"npc.mn03.sap-taker-{i}"), m("tree.hist")
            self.assertGreaterEqual(math.dist(a[:2], b[:2]), 170)

    def test_one_door_and_its_partner(self):
        doors, room = read("interactions.json"), read("rooms/RoomOfHands/room.json")
        self.assertEqual([d["id"] for d in doors], ["teel-fen/slump"])
        self.assertEqual(doors[0]["partner"], room["doors"][0]["id"])
        self.assertEqual(room["doors"][0]["partner"], doors[0]["id"])

    def test_every_model_has_a_base(self):
        keys = set(read("bases.json"))
        room = read("rooms/RoomOfHands/room.json")
        self.assertEqual({r["key"] for r in self.refs+room["refs"]+read("interactions.json")+room["doors"]}-keys, set())

    def test_sockets(self):
        a, b = self.spots["body.wall"]["sockets"]
        self.assertAlmostEqual(math.dist(a, b), .4, 2)
        self.assertAlmostEqual(a[2], .45, 2)

    def test_nothing_ends_in_the_air(self):
        """Both ends of every free root lie inside another part of its model, or in the mud (kits/root-and-sap/ends.py)."""
        import sys
        sys.path[:0] = [str(D.parent), str(D.parents[2]/"kits"/"root-and-sap")]
        import egg, ends, people, plan  # noqa: E401
        z = [r for r in plan.seated() if r[0] == "Mouth"][0][4]
        low = lambda p: float(plan.ground(plan.GATE[0]+p[0], plan.GATE[1]+p[1]))-z
        for make, ground in ((egg.rest, None), (egg.mouth, low), (lambda: people.post(2), None), (lambda: people.nearly(0), None)):
            self.assertEqual(ends.loose(make, *([ground] if ground else [])), [])

    def test_the_slump_is_solid_where_it_is_drawn(self):
        """Its bank once had a flat slab half a metre under the crust, and two wedges that stood out of the slope with nothing drawn on them."""
        import sys
        import numpy as np
        from scipy.spatial import ConvexHull
        from lite import walked
        import egg
        m = egg.mouth()
        X, Y = np.meshgrid(np.arange(-4.4, 4.6, .1), np.arange(-2.4, 4.9, .1))
        P = np.column_stack((X.ravel(), Y.ravel(), np.full(X.size, 9.)))
        drawn, solid = (9-walked._drop(walked._scene(t), P, 50)[0] for t in (walked.plain(np.concatenate([np.asarray(r[0]).reshape(-1, 3, 3) for v in m.parts.values() for r in v])), np.concatenate([h[ConvexHull(h).simplices] for h in m.hulls])))
        k = np.isfinite(solid)
        self.assertLess((k & ~np.isfinite(drawn)).sum()*.01, .15)
        k &= np.isfinite(drawn)
        self.assertLess((abs(solid-drawn)[k] > .3).mean(), .03)

    def test_nothing_grows_on_the_walk_or_by_the_tree(self):
        """A metre and a half of the line's walk is clear of every stem, and the ring round the tree is the tree's own."""
        import numpy as np
        L = np.array(read("walk.json")["line"], float)[:, :2]*70+(-81000, 141066)
        P = np.array([p["at"][:2] for p in read("plants.json")], float)
        a, b = L[:-1], L[1:]-L[:-1]
        t = (((P[:, None]-a)*b).sum(-1)/(b*b).sum(-1)).clip(0, 1)
        self.assertGreater(np.linalg.norm(P[:, None]-a-b*t[..., None], axis=-1).min(), .75*70)
        self.assertGreater(np.linalg.norm(P-np.array(self.spots["tree.hist"]["at"][:2]), axis=1).min(), 6*70)

    def test_no_body_is_cut_open(self):
        """The skin of a head on legs is whole above the mud: no rim, so no hole that the sky shows through."""
        import collections
        import sys
        import numpy as np
        sys.path.insert(0, str(D.parent))
        import people
        for v in range(3):
            T = max((np.asarray(q[0]) for rows in people.legshead(v).parts.values() for q in rows), key=len)
            p, i = np.unique(T.reshape(-1, 3).round(4), axis=0, return_inverse=True)
            n = collections.Counter(tuple(sorted((f[a], f[b]))) for f in i.reshape(-1, 3) for a, b in ((0, 1), (1, 2), (2, 0)))
            rim = [e for e, c in n.items() if c == 1 and p[list(e)][:, 2].mean() > .2 and np.linalg.norm(p[e[0]]-p[e[1]]) > .02]
            self.assertEqual(rim, [], v)


if __name__ == "__main__":
    unittest.main()
