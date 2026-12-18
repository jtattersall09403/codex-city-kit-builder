"""Guard the explicit opt-in to mixed, same-material, clean camera batches."""
from pathlib import Path
import os,sys,unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))
import consolidate as c


@patch.dict(os.environ,SOILING='0')
class Batches(unittest.TestCase):
    def setUp(self):
        self.rows=[[k,0,i*.3,0,0,'Gate',1,1,1]for i,k in enumerate(['Step','Bond','Cap']*4)]
        self.lib={k:{'0':[['stone',0,60]],'1':[['stone',0,36]],'hulls':[],'sockets':[]}for k in ('Step','Bond','Cap')}

    def group(self,keys=('Step','Bond'),origin=(0,0),**kw):
        return c.batch_plan(self.rows,self.lib,origin,keys,150,1,**kw)

    def test_geometry_scope(self):
        groups=self.group()
        self.assertTrue(any(len(g)>1 for g in groups))
        self.assertEqual([g[0]for g in groups if self.rows[g[0]][0]=='Cap'],[2,5,8,11])
        self.assertTrue(all('Cap' not in [self.rows[i][0]for i in g] for g in groups if len(g)>1))
        self.assertEqual(sorted(i for g in groups for i in g),list(range(12)))

    def test_protect(self):
        for options in ({'separate':['Bond']},{'motifs':{'protected':['Step'],'records':[]}},
                        {'keys':['Missing']},{'keys':[]},{'keys':'Step'}):
            with self.subTest(options=options),self.assertRaises(ValueError):
                self.group(**options)
        with patch.dict(os.environ,SOILING='1'),self.assertRaises(ValueError):
            self.group()
        for values in ({'sockets':[['bitt',0,0,0,0]]},{'1':[]},{'mergedStatic':True},
                       {'0':[['leafcards',0,3]]},{'1':[['amber',0,3]]}):
            with self.subTest(values=values),patch.dict(self.lib['Bond'],values),self.assertRaises(ValueError):
                self.group()

    def test_registration(self):
        # A position just west of zero rounds onto the boundary under legacy staging.
        self.rows[0][1]=-1e-8
        with patch.object(c,'assemble',return_value=[[0,1]]+[[i]for i in range(2,12)]):
            with self.assertRaisesRegex(ValueError,'placement ownership'):
                self.group()


if __name__=='__main__':
    unittest.main()
