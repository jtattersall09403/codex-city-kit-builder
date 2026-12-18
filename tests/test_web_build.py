"""No district, authored plans or reference textures needed."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'viewer'))
import web_build as stream
import web_geometry as pack


class WebBuild(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.corners = np.arange(9*8, dtype='<f4').reshape(9, 8)
        self.corners[3:6] = self.corners[:3]
        self.corners[3, 0] = -0.
        self.corners[4, 4] *= -1
        self.corners[5, 6] += .125

    def bake(self, name='new', reuse=None, budget=None):
        root = self.root/name/'atlas'
        sink = stream.WebBuild(root, reuse=reuse, budget=budget)
        pieces = {}
        for key, groups in [('Blade',[('metal',0),('oak',3)]),
                            ('Empty',[]), ('Cap',[('lead',6)]), ('Twin',[('iron',6)])]:
            pieces[key] = {'0':[],'1':[]}
            for material, i in groups:
                pieces[key]['0'].append([material, sink.tell(), 3])
                sink.write(self.corners[i:i+3].tobytes())
            sink.seal(key)
        pieces['Cap']['1'] = [['lead',0,3]]
        (root/'city1.bin').write_bytes(self.corners[:3].tobytes())
        stream.write(root/'city.json', {'pieces':pieces})
        result = sink.publish()
        self.assertEqual(result['keys'], 3)
        self.assertEqual(result['files'], 2)
        self.assertFalse((root/'city0.bin').exists())
        self.assertEqual(sink.positions('Empty').shape,(0,3,3))
        np.testing.assert_array_equal(sink.positions('Blade'), self.corners[:6,:3].reshape(-1,3,3))
        return root, sink.reused

    def test_existing_loader_and_exact_mesh_equivalence(self):
        root, _ = self.bake()
        raw = self.root/'reference'
        raw.mkdir()
        (raw/'city.json').write_bytes((root/'city.json').read_bytes())
        (raw/'city0.bin').write_bytes(self.corners.tobytes()+self.corners[6:].tobytes())
        pack.publish(raw)
        for path in (raw/'geometry').iterdir():
            self.assertEqual(path.read_bytes(), (root/'geometry'/path.name).read_bytes())
        with self.assertRaises(FileExistsError):
            stream.WebBuild(root)

    def test_reuse_by_actual_bytes_and_disjoint_changes(self):
        first, _ = self.bake()
        second, reused = self.bake('again', first)
        self.assertEqual(reused, 2)
        self.corners[3,0] = +0.
        third, reused = self.bake('edited',second)
        self.assertEqual(reused, 1)
        self.assertNotEqual(stream.verify(first)['nearSHA256'],stream.verify(third)['nearSHA256'])
        self.assertEqual(stream.verify(first),stream.verify(second))

    def test_reject_bad_chunk_stale_city_and_damaged_far(self):
        root, _ = self.bake()
        for path in (root/'city.json', root/'city1.bin',next((root/'geometry').glob('*.bin'))):
            raw = path.read_bytes()
            path.write_bytes(raw+b' ' if path.suffix=='.json' else b'\0'*len(raw))
            with self.assertRaises(ValueError):
                stream.verify(root)
            path.write_bytes(raw)
        path.write_bytes(b'broken')
        with self.assertRaises(ValueError):
            self.bake('stale',root)

    def test_budget_and_finite_attributes(self):
        with self.assertRaises(ValueError):
            self.bake('budget',budget=1)
        self.corners[4, 6] = np.nan
        with self.assertRaises(ValueError):
            self.bake('invalid')


if __name__ == '__main__':
    unittest.main()
