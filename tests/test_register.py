"""Exercise the register in a temporary two-subject survey."""
import importlib.util
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

REVIEW = Path(__file__).resolve().parents[1] / 'review'


class Register(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for name in ('src', 'atlas', 'survey', 'Review/01', 'Review/Studies'):
            (self.root / name).mkdir(parents=True)
        # Load fresh copies so cached dependency records stay local to each test.
        for name in ('dependencies', 'scrutiny'):
            path = self.root / 'src' / (name + '.py')
            shutil.copyfile(REVIEW / path.name, path)
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            override = patch.dict(sys.modules, {name: module})
            override.start()
            self.addCleanup(override.stop)
            spec.loader.exec_module(module)
        self.deps = sys.modules['dependencies']
        self.s = sys.modules['scrutiny']
        self.pose = [[1, 2, 3], [0, 0, 0], 25]
        self.write('survey/checks.json', dict(Quay=self.pose, Bow=self.pose))
        self.write('Review/register.json', dict(
            Boat=dict(label='Boat', kind='vessel', placements=[0], views=['Quay', 'Bow']),
            Harbour=dict(label='Harbour', kind='view', placements=[], views=['Quay'])))
        self.write('atlas/city.json', dict(layout=[1]))
        for name in ('atlas/city0.bin', 'atlas/city1.bin', 'src/light.py', 'src/render.py',
                     'src/film.py', 'src/export.py', 'src/writer.cpp'):
            (self.root / name).touch()
        self.render = self.root / 'Review/01/Quay.png'
        self.render.write_bytes(b'test frame')

    def write(self, filename, obj):
        (self.root / filename).write_text(json.dumps(obj))

    def snapshot(self, signature):
        revision = self.s.build_hash()
        archive = self.deps.archive(revision)
        archive.parent.mkdir(exist_ok=True)
        self.write(archive, dict(cameras={self.deps.key(self.pose): signature}))
        return revision

    def capture(self):
        self.s.captured('Quay', self.render, self.pose, self.snapshot('initial'))

    def row(self):
        self.s.report()
        return json.loads((self.root / 'atlas/scrutiny.json').read_text())['items']['Boat']['views'][0]

    def test_shared_camera_and_history(self):
        self.capture()
        self.assertEqual(self.row()['status'], 'captured')
        event = dict(path='Review/01/Quay.png', reviewer='Test', decision='rework',
                     findings='Needs repair', open=['Split plank'])
        self.s.observed(dict(event, grid={k: 'Crop ' + k for k in self.s.cells},
                             checks={'scale': 'Checked height', 'relief': ' ', 'other': 'Ignored'}))
        self.s.observed(dict(event, findings='Recheck join', grid={'B2': 'Old gap'}))
        before = self.s.log.read_bytes()
        totals = self.s.report(False)
        self.assertEqual(totals['states'], {'rework': 1, 'unseen': 1})
        self.assertEqual((totals['renders'], totals['inspections'], totals['fullGrids']), (1, 2, 1))
        row = self.row()
        self.assertEqual((row['grid'], row['bestGrid'], row['bestChecks']), (1, 12, 1))
        self.assertEqual(row['history'][0]['grid']['D3'], 'Crop D3')
        self.assertFalse(self.s.passed())
        self.assertEqual(self.s.log.read_bytes(), before)

    def test_retention_and_invalidation(self):
        self.capture()
        self.s.observed(dict(path='Review/01/Quay.png', reviewer='Test', decision='inspected',
                             findings='Inspect bow next', open=[], grid={'A1': 'Visible'}))
        (self.root / 'atlas/city0.bin').write_bytes(b'other district')
        self.snapshot('initial')
        row = self.row()
        self.assertTrue(row['retained'])
        self.assertEqual((row['status'], row['grid']), ('inspected', 1))
        (self.root / 'atlas/city0.bin').write_bytes(b'changed local geometry')
        self.snapshot('changed')
        row = self.row()
        self.assertFalse(row['retained'])
        self.assertEqual((row['status'], row['grid'], row['bestGrid']), ('stale', 0, 1))

    def test_local_pass_survives_unrelated_edit(self):
        self.capture()
        roles = ['reference','comparison','metrics','route','neutral','contact',*self.s.cells]
        evidence = {}
        for role in roles:
            path = self.root/'Review/01'/role
            path.write_text(role)
            evidence[role] = str(path.relative_to(self.root))
        self.s.observed(dict(path='Review/01/Quay.png', reviewer='Test', decision='pass',
                             findings='Retested the quay', source='Study', retest='Quay approach',
                             observedDimensions='Width 4 m', open=[], evidence=evidence,
                             grid={k:'Crop '+k for k in self.s.cells},
                             checks={k:'Checked '+k for k in self.s.checks}))
        (self.root/'atlas/city0.bin').write_bytes(b'unrelated work')
        self.snapshot('initial')
        row = self.row()
        self.assertTrue(row['retained'])
        self.assertEqual((row['status'],row['grid'],row['checks']), ('pass',12,12))
        self.assertEqual(self.s.report(False)['approved'],1)
        (self.root/'Review/01/contact').write_text('altered')
        self.assertEqual(self.row()['status'],'inspected')
        self.assertEqual(self.s.report(False)['approved'],0)

    def test_missing_proof_and_replaced_frame(self):
        self.capture()
        with self.assertRaises(ValueError):
            self.s.observed(dict(path='Review/01/Quay.png', reviewer='Test', decision='pass',
                                 open=[], findings='No supporting files', evidence={}))
        self.assertEqual(len(self.s.load()), 1)
        self.render.write_bytes(b'replacement')
        row = self.row()
        self.assertEqual(row['status'], 'stale')
        self.assertIsNone(row['preview'])
        study = self.root / 'Review/Studies/Quay.png'
        study.write_bytes(b'private source')
        self.assertIsNone(self.s.preview(dict(path='Review/Studies/Quay.png', image=self.s.sha(study))))

    def test_unverified_is_distinct_from_changed(self):
        self.capture()
        self.render.unlink()
        self.assertEqual(self.row()['status'], 'unverified')
        self.render.write_bytes(b'test frame')
        (self.root / 'atlas/city0.bin').write_bytes(b'new build without survey')
        self.assertEqual(self.row()['status'], 'unverified')
        self.write('survey/checks.json', dict(Quay=[[4, 5, 6], [0, 0, 0], 25], Bow=self.pose))
        row = self.row()
        self.assertEqual(row['status'], 'stale')
        self.assertIn('pose', row['reason'])

    def test_light_role_selection_and_world_transform(self):
        from math import pi
        sockets = [['light', 1, 2, 3, 0], ['through', 0, 0, 0, 0]]
        kinds = ('WallLamp', 'LeanTo7', 'Saddle7', 'RimArch', 'Window')
        city = dict(layout=[[k, 5, 6, 7, pi/2, 'Block', 2, 3, 4] for k in kinds],
                    pieces={k: dict(sockets=sockets) for k in kinds})
        lights = list(self.deps.lamps(city))
        self.assertEqual([p[3] for p in lights], [42, 52, 52, 52])
        for actual, expected in zip(lights[0][:3], [-1, 8, 18.709]):
            self.assertAlmostEqual(actual, expected)

    def test_neutral_frames_use_unlit_survey(self):
        token = self.deps.key(self.pose)
        db = dict(cameras={token: 'lit'}, unlit={token: 'plain'})
        self.assertEqual(self.deps.local_key(db, self.pose, {}), 'lit')
        for option in ('clay', 'neutral'):
            self.assertEqual(self.deps.local_key(db, self.pose, {option: True}), 'plain')
        self.assertIsNone(self.deps.local_key(db, self.pose, {'lod': 1}))

    def test_incompatible_survey_has_no_change_proof(self):
        self.capture()
        event = self.s.load()[0]
        event.pop('method')
        event.pop('localKey')
        (self.root / 'atlas/city0.bin').write_bytes(b'new geometry')
        current = self.snapshot('new')
        db = self.deps.records(current)
        db['method'] = self.deps.METHOD
        state, reason = self.deps.Catalog(current).classify(event, self.pose)
        self.assertEqual(state, 'unverified')
        self.assertIn('original', reason)

    def test_finish_inputs_are_local_to_their_material(self):
        path = self.root / 'src/finish.py'
        recipe = "def assign(*args): pass\nassign('oak', 0.91)\nassign('iron bronze', 0.7)\n"
        path.write_text(recipe)
        before = self.s.build_hash()
        common, profiles = self.deps.finish_inputs(path)
        path.write_text(recipe.replace('0.91', '0.74'))
        shared, edited = self.deps.finish_inputs(path)
        self.assertNotEqual(self.s.build_hash(), before)
        self.assertEqual(common, shared)
        def stamp(name, data):
            return self.deps.surface_input(name, [], data, self.root)
        self.assertNotEqual(stamp('oak', profiles), stamp('oak', edited))
        self.assertEqual(stamp('iron', profiles), stamp('iron', edited))
        expected = stamp('oak', edited)
        (self.root / 'oak_r.png').write_bytes(b'new roughness')
        self.assertNotEqual(expected, stamp('oak', edited))
        path.write_text(recipe.replace('pass', 'return 4'))
        self.assertNotEqual(common, self.deps.finish_inputs(path)[0])
