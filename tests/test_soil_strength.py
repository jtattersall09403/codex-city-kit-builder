"""Opt-in dirt control, local receipts and independent export names."""
from unittest.mock import patch
from pathlib import Path
import sys,os,json,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
paths=['kits/materials','targets/skyrim-se','review','viewer','tools']
with patch.object(sys,'path',[str(ROOT/p) for p in paths]+sys.path):
    import export,soiling,soil_render,dependencies,sse_readback,scene_dependencies

class Strength(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ,SOIL_PLAN=str(ROOT/'cities/gideon/soil.json')))
        for k in ('SOIL_STRENGTH','SOIL_FORCE'):os.environ.pop(k,None)
        self.city={'pieces':{'Lens':{}},'layout':[['Lens',0,0,0,0,'Port',1,1,1]]}
        self.rows=np.array([[0,.4,0,0,-1,0,0,0],[0,.3,.8,0,0,1,0,0]],'f')
        self.bounds=(self.rows[:,:3].min(0),self.rows[:,:3].max(0))
        self.enterContext(patch.object(export,'local_bounds',return_value=self.bounds))
        self.enterContext(patch.object(export,'soil_recipe',return_value=soiling))

    def sample(self,amount):
        if amount is not None:os.environ['SOIL_STRENGTH']=str(amount)
        c=soil_render.Coats(self.city)
        name=export.plan(True,model=self.city)[1][0]['mesh']
        self.assertEqual(sse_readback.source_key(name),'ARGGidLens')
        preset=c.by_place['Lens','Port']
        if preset!='clean':
            colors,slots=c._multipliers('Lens',self.rows,[('brick',0,2)],self.bounds,preset)
            rgb=colors[:,:3]
        else:rgb=np.ones((2,3),'f')
        ref=soiling.rgb('brick',self.rows[:,:3],self.rows[:,3:6],self.bounds,'quay',1. if amount is None else amount,key='Lens')
        np.testing.assert_array_equal(rgb,ref)
        np.testing.assert_array_equal(export.vertex_rgb('Lens','brick',self.rows,preset),np.rint(rgb*255))
        return name,c.settings()

    def test_default_intermediate_and_zero(self):
        a=self.sample(None)
        self.assertEqual(a,self.sample(1.))
        self.assertEqual(a[0],'ARGGidLens_soil_quay')
        self.assertNotIn('strength',a[1]['soil'])
        names=set()
        for t in (.25,.5,.50000001,1.25,2):
            name,settings=self.sample(t)
            self.assertNotIn(name,names)
            names.add(name)
            self.assertEqual(sse_readback.soil_override(name),t)
            self.assertEqual(sse_readback.soil_override(name+'_lod_0'),t)
            self.assertEqual(settings['soil']['strength'],t)
        clean,meta=self.sample(0)
        self.assertEqual(clean,'ARGGidLens')
        self.assertEqual(meta['soil']['force'],'clean')

    def test_invalid_and_reserved(self):
        for bad in ('nan','inf','2.00001','-0.1','', 'bad'):
            os.environ['SOIL_STRENGTH']=bad
            with self.assertRaises(ValueError):soil_render.Coats(self.city)
            with self.assertRaises(ValueError):export.plan(True,model=self.city)
        with self.assertRaises(ValueError):sse_readback.soil_override('A_soil_p__g7ff0000000000000')
        with self.assertRaises(ValueError):export.slug('Lens',np.ones(3),'p__g0000000000000000')

    def test_local_digests(self):
        pose=[[0,0,0],[1,2,3],42]
        key=dependencies.key(pose)
        db={'cameras':{key:'input'},'soil':{'views':{key:['clean','grey',[1]]},'profiles':{'p':'p'}}}
        def current(t):return dependencies.local_key(db,pose,{'soil':{'strength':t}})
        self.assertEqual(current(1),dependencies.local_key(db,pose,{}))
        self.assertEqual(current(0),'clean')
        self.assertNotEqual(current(1),current(.5))
        self.assertIsNone(current(float('nan')))
        self.assertIsNone(current(True))
        # Exercise a room and the standalone receipt path with the same material.
        from types import SimpleNamespace as NS
        recipe=NS(preset=lambda *a:'p',profiles={'p':'profile'},response=lambda *a:'local')
        scene=NS(inputs=NS(soil=recipe,room_soil=recipe),room={'shell':'Room'},minimum={(0,'Lens'):0})
        for active in (False,True):
            def deps(t):return scene_dependencies.Scene.deposits(scene,[(None,'Lens','brick','group','section')],{'soil':{'strength':t}},active=active)
            self.assertEqual(deps(0),{})
            self.assertNotEqual(deps(1),deps(.75))
            self.assertNotEqual(deps(.75),deps(2))

if __name__=='__main__':unittest.main()
