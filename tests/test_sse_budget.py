"""Small packed survey fixtures exercise the independent cost model."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import sse_budget as budget


def triangle(x=0, y=0):
    v = np.zeros((3, 8), '<f4')
    v[:, :3] = [(x, y, 0), (x+.5, y, 0), (x, y+.5, 0)]
    v[:, 5] = 1
    v[:, 6:] = [(0, 0), (1, 0), (0, 1)]
    return v


def place(name, x=0, y=0, yaw=0, scale=(1, 1, 1)):
    return [name, x, y, 0, yaw, 'study', *scale]


FORWARD = [[1, 1, 0], [1, 2, 0], 36]


class SseBudget(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.atlas = self.root/'atlas'
        self.atlas.mkdir()
        (self.root/'survey').mkdir()

    def bake(self, groups, layout):
        pieces = {k: dict(hulls=[[0]*15]) for k in groups}
        for level in (0, 1):
            with (self.atlas/f'city{level}.bin').open('wb') as stream:
                for k, pair in groups.items():
                    parts = pieces[k][str(level)] = []
                    for material, data in pair[level]:
                        parts.append([material, stream.tell(), len(data)])
                        stream.write(data.tobytes())
        data = dict(pieces=pieces, layout=layout)
        (self.atlas/'city.json').write_text(json.dumps(data))
        (self.root/'survey/views.json').write_text(json.dumps({'forward': FORWARD}))
        return data

    def test_split_before_welding_and_proxy_exclusion(self):
        # All repeated corners could be welded. The writer still splits first.
        block = np.tile(triangle(), (20_000, 1))
        pair = ([('oak', block), ('iron', np.vstack((block, triangle())))], [('oak', triangle())])
        self.bake({'Beam': pair, 'StoneSeat': ([('wood', triangle())], [])},
                  [place('Beam', 1, 4), place('Beam', 1, 7), place('StoneSeat', 1, 6)])
        summary, tables = budget.measure(self.root)
        self.assertEqual(summary['whole'], dict(nearTris=80002, nearBatches=6, farTris=2,
                                                farBatches=2, collisionBoxes=2))
        self.assertEqual(summary['writer']['vertexUpperBound'], 60000)
        self.assertEqual(summary['writer']['splitMaterialGroups'], 1)
        self.assertEqual([r['lastBatchTris'] for r in tables['materials']], [20000, 1, 1])
        self.assertEqual(summary['excluded'], {'StoneSeat': 1})
        self.assertEqual(tables['views'][0]['blockBatches'], 6)

    def test_negative_cells_neighbourhood_and_absent_far(self):
        pair = ([('oak', np.tile(triangle(), (3, 1)))], [('oak', triangle())])
        self.bake({'A': pair, 'B': (pair[0], [])},
                  [place('A', 1, 6), place('A', 1, 70), place('B', 1, 70), place('A', 1, -4)])
        s, t = budget.measure(self.root, anchor=(-128, 0), radius=0)
        v = t['views'][0]
        self.assertEqual((v['x'], v['y']), (-1, 0))
        self.assertEqual((v['nearTris'], v['farTris'], v['missingFarRefs']), (3, 1, 1))
        self.assertEqual(v['combinedBatches'], 2)
        self.assertEqual(s['referencesWithoutFar'], 1)
        self.assertEqual(sum(c['nearTris'] for c in t['cells'] if c['basis'] == 'pivot'), 12)
        _, t = budget.measure(self.root, anchor=(-128, 0), radius=1)
        self.assertEqual(t['views'][0]['nearTris'], 9)
        self.assertEqual(t['views'][0]['farTris'], 0)

    def test_rotated_nonuniform_bounds_and_batch_visibility(self):
        pair = ([('wood', triangle(-4)), ('metal', triangle(2))], [])
        # Local X rotates to Y. The stretched first shape is behind the camera.
        self.bake({'Bridge': pair}, [place('Bridge', 1, 60, np.pi/2, (21, 1, 1))])
        _, t = budget.measure(self.root, radius=0)
        v = t['views'][0]
        self.assertEqual((v['nearTris'], v['blockNearTris']), (2, 1))
        self.assertEqual((v['nearBatches'], v['blockNearBatches']), (2, 1))
        hit = {(r['x'], r['y'], r['basis']): r['refs'] for r in t['cells']}
        self.assertEqual(hit[0, 0, 'pivot'], 0)
        self.assertEqual(hit[0, 1, 'pivot'], 1)
        self.assertEqual(hit[0, 0, 'touching'], 1)

    def test_room_is_one_cell_with_matching_revision(self):
        self.bake({'Room': ([('stone', triangle())], [('stone', triangle())])}, [place('Room', 1, 170)])
        paths = [self.atlas/f for f in ('city.json', 'city0.bin', 'city1.bin')]
        digest = hashlib.sha256(b''.join(f.read_bytes() for f in paths)).hexdigest()
        (self.root/'room.json').write_text(json.dumps(dict(shell='Local', views={'Entry': FORWARD},
                                                          revision=digest)))
        s, t = budget.measure(self.root, radius=0)
        self.assertIsNone(s['anchor'])
        self.assertEqual(t['cells'][0]['basis'], 'interior')
        self.assertEqual(len(t['cells']), 1)
        v = t['views'][0]
        self.assertEqual((v['view'], v['nearTris'], v['farTris']), ('Entry', 1, 0))
        paths[1].write_bytes(triangle(3).tobytes())
        with self.assertRaisesRegex(ValueError, 'revision'):
            budget.measure(self.root)

    def test_orthographic_and_perspective(self):
        boxes = np.array([[2, 5, 0, 0, 0, 0], [2.1, 5, 0, 0, 0, 0],
                          [1, 5, .76, 0, 0, 0], [1, 0, 0, 0, 0, 0]])
        orthogonal = FORWARD[:2]+[-2]
        self.assertEqual(budget.visible(boxes, *budget.camera(orthogonal, 4/3)).tolist(),
                         [True, False, False, False])
        self.assertEqual(budget.visible(boxes, *budget.camera(FORWARD, 4/3)).tolist(),
                         [True, True, True, False])
        for pose in (FORWARD[:2]+[0], [FORWARD[0], FORWARD[0], 35]):
            with self.assertRaises(ValueError):
                budget.camera(pose, 4/3)

    def test_inconsistent_spans_and_nonfinite_data(self):
        for name in ('gap', 'truncated', 'trailing', 'nan'):
            with self.subTest(name=name):
                geometry = triangle()
                if name == 'nan':
                    geometry[1, 6] = np.nan
                obj = self.bake({'A': ([('oak', geometry)], [])}, [place('A', 1, 5)])
                path = self.atlas/'city0.bin'
                if name == 'gap':
                    obj['pieces']['A']['0'][0][1] += 32
                    (self.atlas/'city.json').write_text(json.dumps(obj))
                if name == 'truncated':
                    path.write_bytes(path.read_bytes()[:-1])
                if name == 'trailing':
                    path.write_bytes(path.read_bytes()+b'x')
                with self.assertRaises(ValueError):
                    budget.measure(self.root)

    def test_conflicting_view_names_require_explicit_selection(self):
        self.bake({'A': ([('oak', triangle())], [])}, [place('A', 1, 5)])
        path = self.root/'survey/checks.json'
        path.write_text(json.dumps({'forward': FORWARD[:2]+[-4]}))
        with self.assertRaisesRegex(ValueError, 'conflicting'):
            budget.measure(self.root)
        self.assertEqual(budget.measure(self.root, files=[path])[1]['views'][0]['lens'], -4)

    def test_cli_and_stage_rounding(self):
        # A pivot fractionally west of world zero rounds onto the boundary.
        self.bake({'Panel': ([('oak', triangle())], [])}, [place('Panel', -1e-7, 4)])
        path = self.root/'report'
        command = [sys.executable, budget.__file__, str(self.root), '--out', str(path)]
        rendered = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(json.loads(rendered.stdout), json.loads((path/'summary.json').read_text()))
        self.assertIn('0,0,pivot,1,1,1,0,0,1', (path/'cells.csv').read_text().splitlines())
        self.assertEqual({p.stem for p in path.glob('*.csv')}, {'views', 'materials', 'cells', 'pieces'})
        self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
