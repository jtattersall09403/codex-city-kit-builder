"""The Tsonac atlas builds on the portable scale table without texture files."""
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'kits/arnesian'))
import stock_arnesian as stock

PACK=ROOT/'cities/tsonac/workshop/pack'
spec=importlib.util.spec_from_file_location('tsonac_pack_checks',PACK/'check.py')
checks=importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class StockTests(unittest.TestCase):
    def test_register(self):
        lib={'Legacy':object()}
        self.assertIs(stock.register(lib),lib)
        self.assertEqual(len(lib),30)
        self.assertTrue(all(k.startswith('Tso') and 'Gauge' not in k for k in lib if k!='Legacy'))
        target={'tsohearth':None}
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            stock.register(target)
        self.assertEqual(target,{'tsohearth':None})

    def test_reject_material_and_socket_drift(self):
        def bad(f):
            f.box('iron',0,0,0,1,1,1)
        with self.assertRaisesRegex(ValueError,'Unsupported'):
            stock.checked({'Bad':bad},{})['Bad'](stock.Fabric('Bad',1,profile='game'))
        def moving(f):
            f.socket('bearing',0,0,f.lod*.01)
        build=stock.checked({'Bad':moving},{})['Bad']
        build(stock.Fabric('Bad',0))
        with self.assertRaisesRegex(ValueError,'drift'):
            build(stock.Fabric('Bad',1))

    def test_exhibit_interfaces(self):
        lib=stock.register({})
        rows=stock.layout(lib)
        self.assertEqual({r[0] for r in rows},set(lib))
        self.assertEqual({r[5] for r in rows},set(stock.ORIGINS))
        self.assertEqual(len(rows),len(set(map(tuple,rows))))
        def poses(group):
            return {r[0]:np.array(r[1:5]) for r in rows if r[5]==group}
        def socket(poses,key,label):
            f=stock.Fabric(key,1,profile='game')
            with f.at(*poses[key]):
                lib[key](f)
            return [s[1:] for s in f.sockets if s[0]==label]
        for group,blind in [('Market','TsoSalesBlind'),('Privacy','TsoPrivacyBlind')]:
            p=poses(group)
            np.testing.assert_allclose([p[blind]],socket(p,'TsoMarketReturn','screen'))
            self.assertEqual(sum(r[5]==group and r[0]=='TsoFlankHead' for r in rows),2)
        for group,prefix,bed in [('Gate','TsoWatch','beam_seat'),('DryStone','TsoDry','bed'),
                                 ('Market','TsoMarket','bed')]:
            p=poses(group)
            seats=socket(p,prefix+'Head','bearing')
            for side,seat in zip(('Left','Right'),seats):
                support=prefix+('' if group=='Gate' else 'Pier')+side
                top,=socket(p,support,bed)
                np.testing.assert_allclose(np.subtract(top,seat),[0,0,0 if group=='Gate' else .002,0],
                                           atol=1.e-9)

    def test_local_soil_fields(self):
        fields=stock.projectors()
        self.assertTrue(fields.keys()<=stock.register({}).keys())
        self.assertEqual(len(fields),8)
        for key,length,seed in [('TsoWatchHead',stock.GATE.span,41),
                                ('TsoMarketHead',3.6,1),('TsoFlankHead',3.6,6)]:
            joints=stock.surface.cap_joints(length,seed)
            x=[p[-1][1] for p in fields[key]['plumes']]
            np.testing.assert_allclose(x,joints)
        for key in ('TsoMarketPierLeft','TsoMarketPierRight'):
            self.assertTrue(all(p[1]==0 for p in fields[key]['plumes'][0]))

    def test_pack_and_walk(self):
        with TemporaryDirectory() as tmp:
            dest=Path(tmp)/'sample'
            result=stock.pack(dest,soil=ROOT/'cities/thorn/soil.json')
            self.assertFalse(result['mapsLinked'])
            self.assertEqual(result['materials']['malachite'],'freestone')
            self.assertEqual(result['materials']['ironred'],'freestone')
            self.assertEqual(result['total']['stock'],29)
            self.assertEqual(result['total']['placements'],42)
            for group,checks_by_cut in checks.check(dest).items():
                self.assertEqual(set(checks_by_cut),{'near','mid','collision'})
                for item in checks_by_cut.values():
                    self.assertGreater(item['headroomMm'],2200)
                    self.assertTrue(all(item['controls']))
            with self.assertRaises(FileExistsError):
                stock.pack(dest)
            file=dest/'atlas/city1.bin'
            with file.open('r+b') as stream:
                stream.truncate(file.stat().st_size-32)
            with self.assertRaisesRegex(ValueError,'Incomplete'):
                checks.check(dest)


if __name__=='__main__':
    unittest.main()
