"""Band audit on a made-up square town. No Gideon data."""
import json, sys, tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
for sub in ('kits/core','review'):sys.path.append(str(ROOT/sub))
import curtain_gap

class TestCurtainGap(unittest.TestCase):
    def town(self,d,prefix='W',radius=3.):
        root=Path(d);(root/'survey').mkdir();(root/'plans').mkdir()
        (root/'survey/plan.json').write_text(json.dumps(dict(wall=[[0,0],[40,0],[40,40],[0,40]])))
        (root/'plans/drum.json').write_text(json.dumps(dict(middle=[30,4,0])))
        (root/'plans/curtain.json').write_text(json.dumps(dict(audit=dict(prefix=prefix,depth=8.,
            solids=[dict(plan='drum.json',key='middle',radius=radius)]))))
        P=np.array
        seg=[('W01',P([0.,0.]),P([40.,0.]),0,0),('H01',P([0.,40.]),P([40.,40.]),0,1),('X02',P([40.,0.]),P([40.,40.]),0,2)]
        house=sh.box(2,0,12,8);yard=sh.box(12,0,26,8)
        return SimpleNamespace(root=root,segments=seg,obstacles={'House':house},plots={'House':house},
            zones={'Yard':yard},roads={})
    def test_band(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.town(d);rule=curtain_gap.rules(s.root)
            rows,masks,solid,named=curtain_gap.audit(s,rule['depth'],rule)
            self.assertEqual(list(rows),['W01'])
            r=rows['W01']
            drum=sh.Point(30,4).buffer(3,64).area
            self.assertAlmostEqual(r['band'],320.);self.assertAlmostEqual(r['named'],112.)
            self.assertAlmostEqual(r['built'],80+drum,2)
            self.assertAlmostEqual(r['residual'],320-80-112-drum,2)
            self.assertEqual((r['builtAgainst'],r['spaces']),(['House'],['Yard']))
            # The 1 m gaps between drum and wall are wider than a body; none is a slit.
            self.assertEqual(r['slits'],0)
            self.assertAlmostEqual(sh.geometry.shape(masks['W01']).area,240-drum,2)
            # A rim stall and a join to a house count as built.
            s.stalls={'A01':sh.box(34,0,36,2)};s.links={'A02':(sh.box(36,0,38,2),['House'])}
            again,*_=curtain_gap.audit(s,rule['depth'],rule)
            self.assertAlmostEqual(again['W01']['residual'],r['residual']-8,2)
    def test_site_rules(self):
        with tempfile.TemporaryDirectory() as d:
            s=self.town(d,prefix='X',radius=3.8);rule=curtain_gap.rules(s.root)
            rows,*_=curtain_gap.audit(s,rule['depth'],rule)
            self.assertEqual(list(rows),['X02'])
            self.assertAlmostEqual(rows['X02']['residual'],320-sh.box(32,0,40,8).intersection(sh.Point(30,4).buffer(3.8,64)).area,2)

if __name__=='__main__':unittest.main()
