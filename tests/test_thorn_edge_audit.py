"""Independent edge fixtures and reconciliation against the C++ workshop."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
sys.path.insert(0,str(ROOT/'review'))
import edge_audit


A,B = (0,0,0),(1,0,0)
C,D,E,F = (0,1,0),(0,0,1),(0,-1,0),(0,0,-1)


class Edges(unittest.TestCase):
    def test_kinds(self):
        first = (A,B,C)
        for name,extra in [
            ('opposedPairs',[(B,A,C),(B,A,D),(A,B,D)]),
            ('partialPair',[(B,A,C),(A,B,D)]),
            ('repeatedWinding',[(A,B,C),(B,A,D)]),
            ('balancedFan',[(B,A,D),(B,A,E),(A,B,F)]),
            ('unbalancedFan',[(B,A,D),(A,B,E)]),
            ('weldedEndpoints',[(B,A,D),((.000004,0,0),B,E)])]:
            with self.subTest(kind=name):
                rows = list(edge_audit.classify([first,*extra],[3,len(extra)*3]))
                owner,kind,witness = next(r for r in rows if r[2]['uses']==len(extra)+1)
                self.assertEqual((owner,kind),(0,name))
                self.assertEqual(witness['materials'],[0]+[1]*len(extra))

    def test_repeated_face(self):
        p = np.array([(A,B,C),(C,A,B),(C,B,A)],dtype=float)
        sizes = [3,6]
        rows = list(edge_audit.classify(p,sizes))
        self.assertEqual(len(rows),3)
        self.assertEqual(edge_audit.duplicates(p,sizes,rows),[([0,1],[0,1])])
        p[1,0,0] += .000001
        rows = list(edge_audit.classify(p,sizes))
        self.assertEqual(edge_audit.duplicates(p,sizes,rows),[])

    def test_rounding_and_collapses(self):
        for dx in (-.000005,.000005):
            raw = [(A,B,C),(B,A,D),((dx,0,0),B,E),(A,B,(.5,0,0))]
            self.assertEqual(list(edge_audit.classify(raw,[12])),[])
        with self.assertRaises(ValueError):
            list(edge_audit.classify([(A,B,C)],[1,2]))

    def test_reference(self):
        # Layout uses the scaled variant twice. grain also includes a unit
        # reference. Only the unit weld joins these three faces.
        raw = [(A,B,A),(A,B,C),(B,A,D),((.000004,0,0),B,E)]
        buf = np.zeros((12,8),dtype='<f4')
        buf[:,:3] = np.array(raw).reshape(-1,3)
        buf[:,5] = 1.
        groups = [['x',0,3],['y',96,3],['z',192,6]]
        layout = [['post',0,0,0,0,'test',2,1,1]]*2
        with TemporaryDirectory() as tmp, patch.dict(os.environ, KIT_BINARY_CACHE=tmp):
            folder = Path(tmp)/'atlas'
            (folder/'rooms').mkdir(parents=True)
            (folder/'rooms/index.json').write_text('{}')
            model = dict(pieces={'post':{'0':groups,'1':groups}},layout=layout)
            (folder/'city.json').write_text(json.dumps(model))
            for cut in (0,1):
                buf.tofile(folder/f'city{cut}.bin')
            report = edge_audit.inspect(Path(tmp))
            self.assertEqual(report['grainTotal'],2)
            self.assertEqual(report['counts'],{'weldedEndpoints':2})
            self.assertEqual(report['mostFrequent']['weldedEndpoints'],[('post / y',2)])
            for sample in report['longestPerGroup'].values():
                self.assertEqual(sample['faces'],[1,2,3])


if __name__=='__main__':
    unittest.main()
