import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import faces


class Piece:
    def __init__(self, T): self.parts = {'ashlar': [(T, np.zeros((len(T), 3, 2)), np.ones((len(T), 3, 3)), np.zeros((len(T), 3, 3)))]}


def box(out=True, s=10.):
    c = np.array([[x, y, z] for z in (0, s) for y in (-s, s) for x in (-s, s)], float); quad = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]
    T = np.array([t for a, b, d, e in quad for t in ([c[a], c[b], c[d]], [c[a], c[d], c[e]])]); return T if out else T[:, ::-1]


class Mend(unittest.TestCase):
    def test_an_open_box_gets_its_inside_and_a_wall_laid_wrong_is_turned(self):
        class M: pass
        T = box(s=2.); up = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])[:, 2] > 1e-6; T = T[~up]; eyes = np.array([[x, y, z] for x in (-9., 0, 9) for y in (-9., 0, 9) for z in (3., 14.)]); eyes = eyes[abs(eyes).max(1) > 5]
        part = lambda T: [(T, np.zeros((len(T), 3, 2)), np.ones(T.shape), np.repeat(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])[:, None], 3, 1))]
        T[0] = T[0][::-1]; m = M(); m.parts = {'a': part(T)}; refs = [('m', np.zeros(3), 0., 1., None)]; found = faces.mend({'m': m}, refs, eyes); W, _ = faces.world({'m': m}, refs, ()); self.assertGreater(found[0], 0); self.assertFalse(faces.backs(W, eyes)); self.assertEqual(len(W), 2*len(T)-2)          # four walls from both sides, and the floor turned to face up


class Unmet(unittest.TestCase):
    def test_a_wall_no_eye_stands_before_has_its_outside_out(self):
        """Fort Thornmoth's west wall: every eye stood inside the fort's ground, none in the field."""
        for out in (True, False):
            p = {'Fort': Piece(box(out))}; eyes = np.array([[500., 0, 2], [500., 9, 2]])     # sees one side only
            faces.repair(p, [('Fort', np.zeros(3), 0., 1.)], eyes, rays=200, rounds=1)
            T = np.concatenate([q[0] for q in p['Fort'].parts['ashlar']]); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
            side = T.mean(1)[:, 2] > .1; self.assertTrue(((N*(T.mean(1)-[0, 0, 5])).sum(1) > 0)[side].all())          # its underside no walker sees

    def test_a_wall_met_only_from_behind_is_doubled_never_turned(self):
        """Thorn's palace tower stood torn: its front showed only from far off, its back through a passage, and the mending turned it over."""
        x = np.array([[0, -5, 0], [0, 5, 0], [0, 5, 9], [0, -5, 9]], float); T = np.array([x[[0, 1, 2]], x[[0, 2, 3]]]); p = {'Wall': Piece(T)}; faces.mend(p, [('Wall', np.zeros(3), 0., 1., None)], np.array([[-8., 0, 2], [-8., 1, 2], [-6., -1, 2]])); W = np.concatenate([q[0] for q in p['Wall'].parts['ashlar']]); N = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0])[:, 0]
        self.assertEqual(((N > 0).sum(), (N < 0).sum()), (2, 2))

    def test_a_high_wall_no_line_met_is_not_turned(self):
        """The front of Thorn's Great Gate had a hole under its crown: no line had met one large piece of it, and three had met its back from within the hollow top."""
        T = box(s=2.); T = T[T[:, :, 2].min(1) < 1.9]; N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); p = {'Gate': Piece(T)}          # no lid: air on both sides
        faces.repair(p, [('Gate', np.zeros(3), 0., 1.)], np.array([[0., 0, 3.5], [.5, .3, 3.5]]), rays=400, rounds=1); W = np.concatenate([q[0] for q in p['Gate'].parts['ashlar']]); M = np.cross(W[:, 1]-W[:, 0], W[:, 2]-W[:, 0]); side = abs(M[:, 2]) < 1e-6
        self.assertEqual((((W.mean(1)-[0, 0, 1])*M).sum(1) > 0)[side].sum(), 8)          # each of the four walls still has its outside

    def test_an_eye_set_inside_the_masonry_takes_no_outside_away(self):
        p = {'Fort': Piece(box())}; faces.repair(p, [('Fort', np.zeros(3), 0., 1.)], np.array([[500., 0, 2]]*3+[[0., 0, 5]]), rays=200, rounds=1)
        T = np.concatenate([q[0] for q in p['Fort'].parts['ashlar']]); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0])
        self.assertEqual((((N*(T.mean(1)-[0, 0, 5])).sum(1) > 0) & (T.mean(1)[:, 2] > .1)).sum(), 10)          # five sides, each still drawn from outside

    def test_the_shared_check_finds_a_face_turned_about(self):
        T = box(); eyes = np.array([[30., 0, 2], [0, 30., 2], [0, -30., 2], [-30., 0, 2]]); self.assertFalse(faces.backs(T, eyes)); T[8] = T[8][::-1]; self.assertEqual(list(faces.backs(T, eyes)), [8])

    def test_a_back_under_a_thin_overlay_is_hidden_and_a_sheet_laid_twice_is_right(self):
        """Thorn's rooms: the back of a panel 3 mm under its painted band, and a cloth with a face each way."""
        x = np.array([[0, -1, 0], [0, 1, 0], [0, 1, 3], [0, -1, 3]], float); towards = np.array([x[[0, 1, 2]], x[[0, 2, 3]]]); eyes = np.array([[4., 0, 1.7], [3., .5, 1.7]]); away = towards[:, ::-1]
        self.assertEqual(sorted(faces.backs(away, eyes)), [0, 1]); self.assertFalse(faces.backs(np.concatenate([away-[.003, 0, 0], towards]), eyes)); self.assertFalse(faces.backs(np.concatenate([away, towards]), eyes))
        self.assertTrue(faces.backs(np.concatenate([away, away]), eyes))
        other = np.array([x[[1, 2, 3]], x[[1, 3, 0]]]); self.assertFalse(faces.backs(np.concatenate([away, other]), eyes))          # its two sides cut along other diagonals (Tsonac)

    def test_the_last_pass_gives_a_far_face_its_missing_side(self):
        """Thorn's tower heads: seen from a field 100 m off, turned the wrong way, and the sky showed through them."""
        class Piece: pass
        T = box(s=6.); T[8] = T[8][::-1]; m = Piece(); one = np.ones((len(T), 3, 3)); m.parts = {'plaster': [(T, one[..., :2], one, one)]}; eyes = np.array([[100., 0, 2], [0, 100., 2], [0, -100., 2], [-100., 0, 2]]); refs = [('Tower', (0, 0, 0), 0., 1.)]
        self.assertFalse(faces.backs(T, eyes)); self.assertTrue(faces.backs(T, eyes, reach=160.)); g = np.random.default_rng(1).uniform(-20, 20, (3000, 2)); g = g[(abs(g) > 8).any(1)]; faces.seal({'Tower': m}, refs, np.concatenate([np.column_stack((g, np.zeros(len(g))+.2)), eyes])); W, _ = faces.world({'Tower': m}, refs, ()); self.assertEqual(len(W), len(T)+1); self.assertFalse(faces.backs(W, eyes, reach=160.))

    def test_a_face_with_its_other_side_laid_on_it_is_closed_from_every_low_angle(self):
        """Tsonac's rooms: along its edge a low ray passes between the two, and random looks went on finding faces that were already closed."""
        x = np.array([[0, -1, 0], [0, 1, 0], [0, 1, .1]], float); T = np.array([x, x[[2, 1, 0]], x+[5, 0, 0]]); g = np.random.default_rng(1); eyes = np.stack([g.uniform(-.2, .2, 400), g.uniform(-4, 4, 400), g.uniform(-1, 1, 400)], 1)
        self.assertEqual(list(faces.twinned(T)), [True, True, False])
        for k in range(6): self.assertFalse({0, 1} & set(faces.backs(T, eyes, seed=k)))

    def test_a_closed_post_shows_no_back(self):
        T = box(s=1.); T = np.concatenate([T*[.02, .02, 2], T+[3, 0, 0]]); g = np.random.default_rng(1); a = g.uniform(0, 7, 4000); eyes = np.stack([np.cos(a), np.sin(a), g.uniform(0, 2, 4000)], 1)
        self.assertFalse(faces.backs(T, eyes, least=1e-4))

    def test_the_previews_draw_one_side(self):
        for f in ('kits/core/lite/show.py', 'kits/materials/finish.py'): self.assertIn("'Backfacing'", (Path(__file__).resolve().parents[1]/f).read_text())

    def test_a_line_is_strung_between_the_walls_that_are_there(self):
        """Flags once hung between the outlines on the plan: a leaning or lower wall left an end in the air."""
        T = np.concatenate([box(s=2.)+[-5, 0, 0], box(s=6.)+[10, 0, 0]]); rays = faces._scene(T)
        np.testing.assert_allclose(faces.strung(rays, T, np.array([0., 0, 1]), np.array([1., 0])), [3, 4], atol=1e-4)
        self.assertEqual(faces.strung(rays, T, np.array([0., 0, 3]), np.array([1., 0]))[0], np.inf)


if __name__ == '__main__': unittest.main()
