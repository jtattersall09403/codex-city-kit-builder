"""Independent transfer controls, run without a texture bake or game installation."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'cities/tsonac/workshop/stock-transfer'
sys.path.insert(0,str(HERE))
import stock_transfer as audit
import palette


def miniature(key='TsoWatchWalk'):
    return dict(pieces={key:{'0':[['patina',0,6]],'1':[['patina',0,3]],'hulls':[[]]}},
                layout=[[key],[key]])


class StockTransfer(unittest.TestCase):
    def test_inventory_rejects_surrogates_even_if_registered(self):
        for name in ('TsoDiscGauge','TsoForgeProxy','TsoDummy','ArmGauge','TsoDoorStandIn'):
            with self.assertRaises(ValueError):
                audit.verify_registry(miniature(name),[name])

    def test_missing_poses_and_cuts(self):
        key='TsoWatchWalk'
        model=miniature()
        audit.verify_registry(model,[key])
        for bad in [dict(model,layout=[]),dict(model,pieces={})]:
            with self.assertRaises(ValueError):
                audit.verify_registry(bad,[key])
        model['pieces'][key]['1']=[]
        with self.assertRaises(ValueError):
            audit.verify_registry(model,[key])

    def test_placed_cost_counts_repetitions(self):
        model=miniature()
        levels={}
        for key,tris,body in [('near',4,24),('far',2,0)]:
            levels[key]=dict(noFile=[],lightOverlap={},sha256PlacementsAndNifDigests='dummy',
                totals=dict(references=2,uniqueMeshes=1,collisionTris=body,
                            renderTris=tris,shapeBatches=2))
        self.assertEqual(audit.verify_placed(model,dict(levels=levels))['near']['renderTris'],4)
        for field in ('shapeBatches','collisionTris','renderTris','references'):
            levels['near']['totals'][field]//=2
            with self.assertRaises(ValueError):
                audit.verify_placed(model,dict(levels=levels))
            levels['near']['totals'][field]*=2
        levels['far']['noFile'].append('MissingCut')
        with self.assertRaises(ValueError):
            audit.verify_placed(model,dict(levels=levels))

    def test_invalid_materials(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            for key in ('../freestone','missing','patina_n'):
                with self.assertRaises(ValueError):
                    palette.inputs(root,key)
            (root/'patina.dds').write_bytes(b'DDS '+bytes(123))
            with self.assertRaises(ValueError):
                palette.check_pair(root,'patina')

    def test_recipe_and_pose_policy(self):
        import soiling
        source=ROOT/'cities/thorn/soil.json'
        with TemporaryDirectory() as tmp:
            target=Path(tmp)/'soil.json'
            target.write_text(json.dumps(audit.stock.exhibit_soil(source)))
            with audit.stock.environment(SOIL_PLAN=str(source),SOIL_FORCE='tsonac'):
                self.assertEqual(soiling.resolve('Market','TsoMarketHead'),'street')
            with audit.stock.environment(SOIL_PLAN=str(target)):
                for group in audit.stock.ORIGINS:
                    self.assertEqual(soiling.resolve(group,'TsoMarketHead'),'tsonac')

    def test_receipts_cover_current_pack(self):
        pack=HERE.parent/'pack/report.json'
        source=json.loads(pack.read_bytes())
        result=json.loads((HERE/'report.json').read_bytes())
        self.assertEqual(result['inputs']['report.json'],palette.digest(pack))
        for field in ('atlas','projectors','soil'):
            self.assertEqual(result[field],source[field])
        self.assertEqual(set(result['items']),set(audit.stock.register({})))
        self.assertEqual(set(result['pairs']),set(source['materials'].values()))
        self.assertEqual(set(result['local']),{'freestone','patina'})
        for label in audit.LEVELS:
            expected=source['total'][label]
            self.assertEqual(result['placed'][label]['renderTris'],expected['placedTriangles'])
            self.assertFalse(any(result['checks'][label]['gate']['route']['clear']))
            for name,item in result['items'].items():
                self.assertEqual(item[label]['triangles'],source['pieces'][name][label]['triangles'])
                self.assertRegex(item[label]['boundSHA256'],'^[0-9a-f]{64}$')


if __name__=='__main__':
    unittest.main()
