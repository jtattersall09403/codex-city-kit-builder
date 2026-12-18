"""Synthetic two-cell handoff with one independent room and one missing distant file."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import site_costs


class CellCosts(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        def write(name, obj):
            path = self.root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(obj))
            return sha256(path.read_bytes()).hexdigest()
        roof = dict(piece='Pan', lod=0, triangles=4, shapes=1, bytes=17, collisionTriangles=12)
        bed = dict(roof, piece='Floor')
        cells = []
        for name in (None, 'Upper'):
            item = 'Floor' if name else 'Pan'
            spans = {'0': [['fired', 0, 12]], '1': [] if name else [['clay', 0, 3]]}
            digest = write(('rooms/Upper/' if name else '')+'atlas/city.json',
                           dict(pieces={item: spans}))
            models = {'A': roof, 'A_lod_0': dict(roof, lod=1, triangles=1, collisionTriangles=0)}
            paths = ['textures/Argonia/Gideon/'+m+ext for m in (['fired'] if name else ['fired','clay'])
                     for ext in ('.dds', '_n.dds')]
            refs = [dict(mesh='B', cell=name)] if name else [dict(mesh='A', cell=[x, 1]) for x in (-1, 0)]
            cells.append(dict(shell=name, models={'B': bed} if name else models,
                              revision='abc', refs=refs, textures=paths))
            if not name:
                write('survey/site.json', dict(sourceSHA256='plan', geometrySHA256={'city.json':digest}))
            else:
                write('rooms/Upper/room.json', dict(revision='abc'))
        self.report = dict(sourceSHA256='plan', namespace='mint', cells=cells)

    def test_no_assumed_residency(self):
        result = site_costs.costs(self.report, self.root)
        self.assertEqual(len(result['exteriorCells']), 2)
        self.assertEqual(result['groups']['Upper']['distant']['missing'], {'B_lod_0':1})
        self.assertIsNone(result['unionFullMipBytes'])

    def test_shared_and_new_texture_paths(self):
        with patch.object(site_costs, 'texture', return_value=dict(mipBytes=[32, 8])) as count:
            report = site_costs.costs(self.report, self.root, self.root)
        self.assertEqual(count.call_count, 4)
        self.assertEqual(report['unionFullMipBytes'], 160)
        outside = report['groups']['exterior']
        self.assertEqual(outside['near']['modelBytes'], 17)
        self.assertEqual(outside['near']['triangles'], 8)
        self.assertEqual(outside['near']['fullMipBytes'], 80)
        self.assertEqual(outside['near']['afterTopMipBytes'], 16)
        self.assertEqual(len(outside['distantOnlyPaths']), 2)
        self.assertEqual(report['exteriorCells'][0]['near']['placedShapes'], 1)

    def test_wrong_sources(self):
        self.report['cells'][0]['models']['A']['triangles'] = 99
        with self.assertRaisesRegex(ValueError, 'Different packed geometry'):
            site_costs.costs(self.report, self.root)
