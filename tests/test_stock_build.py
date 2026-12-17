"""Local stock generation invariants. Tiny buffers and stand-in external writers."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for sub in ('targets/skyrim-se','review','kits/core','kits/materials','kits/blackwood',
            'targets/skyrim-argonia','cities/gideon'):
    if (ROOT/sub).is_dir():
        sys.path.append(str(ROOT/sub))
import stock_build as stock


class TestBuild(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site=Path(tmp.name)/'Site'
        maps=self.site/'materials'
        maps.mkdir(parents=True)
        (maps/'index.json').write_text('{"oak":[1]}')
        for suffix in ('.png','_n.png','_r.png'):
            (maps/('oak'+suffix)).write_bytes(b'fixture')
        self.out=self.site.parent/'New'
        self.keys=['Tread']
        self.calls=[]
        self.lib={'Tread':self.part,'Bond':self.part}

    def part(self,fn,key,lod,master,meta,zone,finishes):
        self.calls.append((key,lod,master))
        return {'oak':np.ones((3,8),'f')},dict(hulls=[[0]*15],sockets=[['pull',0,0,0,0]])

    @staticmethod
    def meshes(game,summary,writer):
        return {k:{l:dict(shapes=1,triangles=q['triangles'],collisionTriangles=q['collisionBoxes']*12,
                          fileBytes=88) for l,q in group.items()} for k,group in summary.items()}

    @staticmethod
    def recipe():
        def prepare(master,native,out):
            if not (master/'city0.bin').is_file() or not (native/'oak.png').is_file():
                raise ValueError('Missing source geometry or maps')
            (out/'sheet.png').write_bytes(b'projected')
            return {'sheet':([1.],object())},dict(samples=47)
        def geometry(key,lod):
            return {'sheet':np.ones((3 if lod else 6,8),'f')}
        return stock.Projection('trim',('Tread','Bond'),prepare,geometry,
                                'Both supports are required.',('left','right'))

    def generate(self,**kwargs):
        import surface_bake
        with patch.object(stock,'_part',self.part),patch.object(stock,'_meshes',self.meshes),\
             patch.object(surface_bake,'ensure',return_value={'mipBytes':456}) as baked:
            result=stock.generate(self.site,self.keys,self.out,registry=self.lib,
                                  writer=sys.executable,**kwargs)
            self.assertEqual(sorted(baked.call_args.args[0]),
                             sorted(json.loads((self.out/'atlas/city.json').read_bytes())['surfaces']))
            return result

    def test_detached_room_constructor(self):
        # Use the ordinary registry. The output stage and source site
        # deliberately have no installed district or entrance records.
        import roomset,smithy,surface_bake
        def part(fn,key,*args):
            self.assertIs(fn.func,smithy.build)
            self.assertEqual(fn.keywords['h']['shell'],key)
            return self.part(fn,key,*args)
        with patch.object(roomset,'exterior',side_effect=AssertionError('matched a door')), \
             patch.object(stock,'_part',part),patch.object(stock,'_meshes',self.meshes), \
             patch.object(surface_bake,'ensure',return_value={'mipBytes':456}):
            result=stock.generate(self.site,['SmithyShop'],self.out,zone='room',
                                  writer=sys.executable,projections=[])
        self.assertEqual(result['zone'],'room')
        self.assertEqual(self.calls,[('SmithyShop',0,True),('SmithyShop',0,False),
                                     ('SmithyShop',1,False)])
        self.assertFalse((self.site/'atlas').exists())
        # The placed path must continue to reject missing entrances.
        with self.assertRaisesRegex(ValueError,'exterior entrance'):
            roomset.rooms(source={'layout':[]},only={'SmithyShop'})

    def test_custom_registered_projection(self):
        result=self.generate(catalogue=[self.recipe()],contacts={'Tread':['right','left']})
        self.assertEqual(result,json.loads((self.out/'stock.json').read_bytes()))
        self.assertEqual(self.calls,[('Bond',0,True),('Tread',0,True)])
        self.assertEqual(result['totals']['near']['triangles'],2)
        self.assertEqual(result['totals']['far']['triangles'],1)
        self.assertEqual(result['totals']['near']['collisionTriangles'],12)
        self.assertEqual(result['totals']['far']['collisionTriangles'],0)
        self.assertEqual(result['projectionEvidence']['trim']['samples'],47)
        self.assertFalse(result['projection']['Tread']['placementChecked'])
        p=json.loads((self.out/'atlas/city.json').read_bytes())['pieces']['Tread']
        self.assertEqual(p['contactContract'],result['projection']['Tread'])
        self.assertEqual(len(p['sockets']),1)
        self.assertFalse(any(p.is_symlink() for p in self.out.rglob('*')))
        self.assertFalse((self.site/'Data').exists())

    def test_unprotected_auto_keeps_original(self):
        result=self.generate(catalogue=[self.recipe()],contacts={'Tread':['right']})
        self.assertFalse(result['projection']['Tread']['applied'])
        self.assertEqual(result['projection']['Tread']['missing'],['left'])
        self.assertEqual(result['game']['Tread']['near']['byMaterial'],{'oak':1})
        self.assertEqual(self.calls,[('Tread',0,True),('Tread',0,False),('Tread',1,False)])
        self.assertFalse((self.out/'materials/leafcards.png').exists())
        self.assertEqual((self.site/'materials/oak.png').read_bytes(),b'fixture')

    def test_explicit_projection_and_contact_errors(self):
        with self.assertRaisesRegex(ValueError,'missing contacts'):
            self.generate(projections=[self.recipe()])
        with self.assertRaisesRegex(ValueError,'unrequested'):
            self.generate(contacts={'Typo':['left']})
        with self.assertRaisesRegex(ValueError,'Multiple projections'):
            self.generate(catalogue=[self.recipe(),self.recipe()])
        self.assertFalse(self.out.exists())

    def test_nosing_requires_support_on_all_sides(self):
        recipe=stock.nosing_recipe()
        key=recipe.keys[0]
        for missing in recipe.contacts:
            contacts={key:set(recipe.contacts)-{missing}}
            chosen,active,states=stock.select([key],[recipe],contacts,automatic=True)
            self.assertEqual((chosen,active),({},[]))
            self.assertEqual(states[key]['missing'],[missing])
        chosen,active,states=stock.select([key],[recipe],{key:recipe.contacts},automatic=True)
        self.assertEqual(chosen[key],recipe)

    def test_existing_destination_and_source_remain_intact(self):
        self.out.mkdir()
        marker=self.out/'keep'
        marker.write_text('original')
        with self.assertRaises(FileExistsError):
            self.generate()
        self.assertEqual(marker.read_text(),'original')
        self.out=self.site/'New'
        with self.assertRaises(ValueError):
            self.generate()
        self.assertFalse(self.out.exists())

    def test_unknown_or_ambiguous_stock(self):
        for keys in (['..'],['Seat','seat'],['Rail','Rail_lod_0'],['Strongbox'],[]):
            self.keys=keys
            with self.assertRaises(ValueError):
                self.generate()
        self.keys=['missing']
        with self.assertRaises(KeyError):
            self.generate()
        self.assertFalse(self.out.exists())

    def test_invalid_mesh_cannot_publish(self):
        self.part=lambda *args:({'oak':np.full((3,8),np.nan)},dict(sockets=[],hulls=[]))
        with self.assertRaisesRegex(ValueError,'invalid triangle'):
            self.generate(projections=[])
        self.assertFalse(self.out.exists())


if __name__=='__main__':
    unittest.main()
