"""Distant cover option for clay-free zones."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for directory in ('kits/core', 'kits/materials', 'kits/blackwood'):
    sys.path.append(str(ROOT/directory))
from fabric import Fabric
import roofing


def shape(key, lod, **kw):
    lib = {}
    roofing.register(lib, **kw)
    f = Fabric(key, lod, profile='game')
    lib[key](f)
    return f


class DistantCovers(unittest.TestCase):
    def test_far_pitch(self):
        for d in (1, 2, 3):
            key = 'Pan' + str(d)
            existing = shape(key, 1)
            selected = shape(key, 1, distant='fired')
            self.assertEqual(existing.sockets, selected.sockets)
            self.assertEqual(existing.hulls, selected.hulls)
            self.assertEqual(existing.faces.keys()-selected.faces.keys(), {'clay'})
            self.assertEqual(selected.faces.keys()-existing.faces.keys(), {'fired'})
            for m in ('oak', 'endgrain'):
                self.assertEqual(len(existing.faces[m]), len(selected.faces[m]))
                for a,b in zip(existing.faces[m], selected.faces[m], strict=True):
                    np.testing.assert_array_equal(a[0], b[0])
            def count(f):
                return sum(len(p)-2 for group in f.faces.values() for p,_,_ in group)
            self.assertEqual(count(selected), (356,516,676)[d-1])
            # The eave covers sit on the 31 mm bed. Each of the ten
            # lanes on each slope has staggered starts and a buried tail.
            mouths = [q for _,q,_ in selected.faces['fired'] if len(q)==3 and
                      .112 < q[:,2].max() < .128 and abs(q[:,2].min()-.026)<1e-6]
            self.assertEqual(sum(abs(q[0,1]-.002)<1e-6 for q in mouths), 20)
            self.assertGreater(len({round(q[0,1],2) for q in mouths}), 5)
            self.assertTrue(all(max(abs(q[:,0])) < 1.6 for q in mouths))
            self.assertEqual(set(selected.faces), {'fired','oak','endgrain'})

    def test_near_invariant(self):
        def digest(f):
            h = sha256()
            for name, faces in sorted(f.faces.items()):
                h.update(name.encode())
                for row in faces:
                    for a in row:
                        h.update(np.asarray(a, '<f8').tobytes())
            return h.hexdigest()
        self.assertEqual(digest(shape('Pan2', 0)), digest(shape('Pan2', 0, distant='fired')))
        with self.assertRaises(ValueError):
            shape('Pan1', 1, distant='slate')
