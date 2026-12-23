"""Fast integrity checks on the two recorded trials. The workshop rebuild checks the actual NIFs."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUDGET = ROOT / 'cities/tsonac/workshop/budget'


class BudgetEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original, cls.changed = [json.loads((BUDGET/p).read_bytes())
                                     for p in ('audit.json','weathered.json')]

    def test_reference(self):
        path = BUDGET/'audit.json'
        self.assertEqual(self.changed['inputs']['audit.json'],hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(self.original['textures']['basalt'],self.changed['textures']['basalt'])

    def test_chains_and_counts(self):
        for run in (self.original,self.changed):
            size = 0
            for pair in run['textures'].values():
                widths = [row[0] for row in pair['mips']]
                self.assertEqual(widths,[2048>>level for level in range(12)])
                size += 24*sum(((w+3)//4)**2 for w in widths)
            for key in ('near','mid'):
                trial = run['repeated'][key]
                totals = trial['totals']
                self.assertEqual(totals['fullMipBytes'],size)
                self.assertEqual(totals['textureCount'],2*len(run['textures']))
                self.assertEqual(totals['uniqueMeshes'],1)
                for src,dst in [('vertices','vertices'),('triangles','renderTris'),
                                ('collision','collisionTris'),('shapes','shapeBatches')]:
                    self.assertEqual(totals[dst],run['cuts'][key][src]*totals['references'])
                for radius in ('radius','floor'):
                    for test in ('sphere','box','vertex'):
                        samples = trial[radius][test]
                        counts = samples['histogram']
                        self.assertEqual(sum(counts.values()),totals['shapeBatches'])
                        self.assertEqual(sum(v for k,v in counts.items() if int(k)>4),samples['overFour'])

    def test_decoded_score_and_report(self):
        report = BUDGET.parent/'patina/report.json'
        source = json.loads(report.read_bytes())
        self.assertEqual(self.changed['inputs'][report.name],hashlib.sha256(report.read_bytes()).hexdigest())
        for i, label in enumerate(('near','mid')):
            cut = self.changed['cuts'][label]
            exported = source['SSE']['damp'][i]
            for name in ('triangles','vertices','shapes','bytes','collision'):
                self.assertEqual(cut[name],exported[name])
            groove = cut['groove']
            self.assertEqual(groove['floor'],'basalt')
            self.assertEqual(groove['flanks'],'patina')
            self.assertEqual(groove['samples'],source['cuts'][label]['scoreSamples'])
            for actual, expected in zip(groove['minMedianMaxMM'],source['cuts'][label]['scoreDepthMm'],strict=True):
                self.assertAlmostEqual(actual,expected,delta=.002)

    def test_first_hits(self):
        for run in (self.original,self.changed):
            for cut in run['cuts'].values():
                clear, side, top = cut['clearanceAndControls']
                self.assertEqual(clear,0)
                self.assertGreater(min(side,top),0)
            for view in run['depth'].values():
                for other in ('collision','mid'):
                    hit = view[other]
                    self.assertEqual(hit['common']+hit['onlyNear'],view['near']['covered'])
                    self.assertEqual(hit['common']+hit['onlyOther'],hit['covered'])
                    self.assertLessEqual(hit['ahead100mm']+hit['behind100mm'],hit['common'])


if __name__ == '__main__':
    unittest.main()
