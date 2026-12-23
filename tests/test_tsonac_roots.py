"""Check the static Tsonac reservation from source without owned game assets."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

import numpy as np

HERE = Path(__file__).resolve().parents[1]/'cities/tsonac/workshop/roots'
spec = spec_from_file_location('tsonac_root_survey',HERE/'survey.py')
survey = module_from_spec(spec)
spec.loader.exec_module(survey)


class TsonacRoots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fit = survey.evaluate()

    def test_fit_repeats(self):
        recorded = survey.read(HERE/'report.json')
        for k in ('metres','margins','negativeMargins'):
            self.assertEqual(set(recorded[k]),set(self.fit[k]))
            for name,v in self.fit[k].items():
                self.assertAlmostEqual(recorded[k][name],v,places=5)
        self.assertEqual(recorded['sources'],self.fit['sources'])

    def test_root_and_tread(self):
        v = self.fit['metres']
        self.assertLess(v['nominalRing']-survey.RUN,v['root'])
        self.assertGreater(v['minimum']-survey.RUN,v['root'])
        self.assertLess(v['minimum']-survey.STEP-survey.RUN,v['root'])
        self.assertGreaterEqual(self.fit['margins']['root'],v['going'])
        self.assertAlmostEqual(v['outer']-v['inner'],3*v['going'])

    def test_crown_branch_and_planter(self):
        for k in ('crownPastWall','loweredBranch','extraFoliage','seatOverrun',
                  'rootAcrossPrayer','twoExtraRootGoings'):
            self.assertLess(self.fit['negativeMargins'][k],0)
        self.assertGreater(min(self.fit['margins'].values()),0)
        self.assertGreater(self.fit['metres']['stepHeadroom'],survey.HEAD)
        # The edge crosses the cylinder below either exterior vertex.
        tri = np.array([[[0.,0.,0.],[4.,0.,4.],[0.,4.,4.]]])
        self.assertAlmostEqual(survey.overhang(tri,1),1)
        self.assertIsNone(survey.overhang(tri,5))
        self.assertAlmostEqual(survey.ground_band(tri),survey.HEAD)

    def test_routes_and_blessing(self):
        self.assertTrue(self.fit['routes']['connected'])
        self.assertEqual(self.fit['routes']['targets'],60)
        self.assertIn('HistSquare',self.fit['blockedRoute']['blocked'])
        self.assertTrue(all(x['clear'] for x in self.fit['spurs'].values()))
        self.assertEqual(sum(x['hits'] for x in self.fit['rays'].values()),0)
        self.assertGreater(self.fit['blockedBlessingHits'],0)

    def test_terrain_is_registration_dependent(self):
        a,b = (self.fit['terrain'][key] for key in ('pin','quayOnCutBank'))
        self.assertEqual(a['samples'],b['samples'])
        self.assertNotEqual(a['originEN'],b['originEN'])
        self.assertGreater(a['maxFill'],0)
        self.assertEqual(b['maxFill'],0)


if __name__=='__main__':
    unittest.main()
