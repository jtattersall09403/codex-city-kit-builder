"""Detached transfer must preserve authored growth ratios and historical placements."""
from pathlib import Path
import sys,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))

import export,site_export


class GrowthScale(unittest.TestCase):
    def test_growth(self):
        for key in ('Ivy','Creeper'):
            rows=[[key,1.,2.,3.,.7,'wall',.66,.66,sz]for sz in (.72,.7201,.66*1.09)]
            city=dict(layout=rows,pieces={key:dict(sockets=[['mount',0.,0.,2.,0.]])})
            old,refs=export.plan(model=city)
            self.assertEqual(len({r['mesh']for r in refs}),1)
            self.assertEqual(old[refs[0]['mesh']][1][2],1.09)
            fresh,updated,sockets=site_export.placement_data(city,'sample',np.zeros(3))
            self.assertEqual(len({r['mesh']for r in updated}),3)
            self.assertEqual(refs[-1]['mesh'],updated[-1]['mesh'])
            for row,ref,socket in zip(rows,updated,sockets,strict=True):
                np.testing.assert_allclose(fresh[ref['mesh']][1]*ref['scale'],row[6:],rtol=0,atol=1e-12)
                self.assertAlmostEqual(socket['position'][2],70*(3+row[8]*2))

    def test_ordinary_unchanged(self):
        city=dict(layout=[['Leaf',1.,2.,3.,.7,'wall',1.,1.,1.],
                          ['Ivy',1.,2.,3.,.7,'roof',.6,.7,.83]],
                  pieces={'Leaf':dict(sockets=[]),'Ivy':dict(sockets=[])})
        _,legacy=export.plan(model=city)
        _,precise=export.plan(model=city,precise_growth=True)
        self.assertEqual(legacy,precise)
        self.assertEqual(precise[0]['type'],'DOOR')


if __name__=='__main__':
    unittest.main()
