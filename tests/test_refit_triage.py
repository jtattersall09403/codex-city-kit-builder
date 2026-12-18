"""Ranking and optional thresholds on already measured offline mesh receipts."""
from pathlib import Path
from copy import deepcopy
import json
import sys
import unittest

sys.path.append(str(Path(__file__).resolve().parents[1]/'tools'))
import refit_triage as triage


def measurements(tri, shapes):
    return dict(tri=tri, shapes=shapes, coll=0)


class RefitTriage(unittest.TestCase):
    def setUp(self):
        coverage = dict(refit='plan', writer='tool', missingFar={'Lichen': 3})
        trials = {
            '0': dict(id=0, recipe='porch', types={'STAT': 4},
                      near=measurements(91, 14), far=measurements(30, 8)),
            '1': dict(id=1, recipe='porch', types={'STAT': 5},
                      near=measurements(90, 17), far=dict(omit=1, **measurements(18, 7))),
            '2': dict(id=2, recipe='garden', types={'STAT': 2},
                      near=measurements(89, 11), far=dict(omit=2)),
        }
        models = {
            'near/beam1': dict(key='Beam', scale=[1,1,1], bytes=94, **measurements(17, 4)),
            'near/beam2': dict(key='Beam', scale=[1,2,1], bytes=122, **measurements(14, 6)),
            'near/plant': dict(key='Lichen', scale=[1,1,1], bytes=60, **measurements(14, 2)),
            'far/beam1': dict(key='Beam', scale=[1,1,1], bytes=46, **measurements(7, 3)),
            'far/beam2': dict(key='Beam', scale=[1,2,1], bytes=57, **measurements(5, 2)),
        }
        self.evidence = coverage, trials, models

    def test_separate_witnesses(self):
        d = triage.report(self.evidence)
        self.assertEqual(d['limits'], {})
        self.assertEqual(d['trial']['near']['tri']['top'][0],
                         dict(group='porch', alternatives=2, min=90, peak=91, witness=0))
        self.assertEqual(d['trial']['near']['shapes']['top'][0]['witness'], 1)
        self.assertEqual(d['stock']['near']['tri']['top'][0]['witness'], 'beam1')
        self.assertEqual(d['stock']['near']['bytes']['top'][0]['witness'], 'beam2')
        self.assertEqual(d['stock']['near']['groups'], 2)
        self.assertEqual(d['missingFar']['models'], ['plant'])
        self.assertEqual(d['trial']['far']['tri']['top'][-1]['peak'], 0)
        json.dumps(d, allow_nan=False)

    def test_all_flags_even_outside_top_and_equal_is_allowed(self):
        d = triage.report(self.evidence, limits=['trial.near.tri=88', 'stock.near.shapes=4',
                                                  'trial.far.coll=0'], top=1)
        self.assertEqual(d['trial']['near']['tri']['exceeding'], [0,1,2])
        self.assertEqual(d['trial']['near']['tri']['groupsOver'], 2)
        self.assertEqual(d['stock']['near']['shapes']['exceeding'], ['beam2'])
        self.assertEqual(d['trial']['far']['coll']['exceeding'], [])
        self.assertEqual(len(d['trial']['near']['tri']['top']), 1)

    def test_bad_limits(self):
        for item in ('trial.foo.tri=5', 'trial.far.bytes=0', 'stock.near.tri=-1',
                     'stock.far.x=1', 'trial.near.coll=3.5', 'trial.near.shapes'):
            with self.subTest(item=item), self.assertRaises(ValueError):
                triage.report(self.evidence, limits=[item])
        with self.assertRaises(ValueError):
            triage.report(self.evidence, limits=['stock.far.coll=0']*2)
        with self.assertRaises(ValueError):
            triage.report(self.evidence, top=0)

    def test_bad_receipts(self):
        for mode in ('scale', 'missing', 'omit', 'error', 'cost'):
            summary, trials, models = deepcopy(self.evidence)
            if mode == 'scale':
                models['far/beam1']['scale'][0] += 1
            elif mode == 'missing':
                del models['near/beam1']
            elif mode == 'omit':
                summary['missingFar']['Lichen'] += 1
            elif mode == 'error':
                trials['1']['errors'] = ['incomplete']
            else:
                trials['2']['near']['tri'] = -2
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                triage.report((summary, trials, models))
