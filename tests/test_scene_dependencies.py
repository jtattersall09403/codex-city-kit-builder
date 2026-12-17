"""Local receipts for a camera, two actual vertex ranges and scene emitters."""
import json
from pathlib import Path
import struct
import sys
import unittest
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'review'))
try:
    import scene_dependencies as proof
finally:
    sys.path.pop(0)


def triangle(x=0):
    return struct.pack('<24f',x-1,0,0,0,-1,0,0,0,x+1,0,0,0,-1,0,1,0,x,0,2,0,-1,0,0,1)


class Receipts(unittest.TestCase):
    def setUp(self):
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root=Path(folder.name)
        self.src=root/'src'
        self.maps=root/'materials'
        self.atlas=root/'atlas'
        for directory in (self.src,self.maps,self.atlas):
            directory.mkdir()
        for filename in ('roomview.py','render.py','light.py','film.py','filter.py'):
            (self.src/filename).write_text('# renderer')
        (self.src/'finish.py').write_text("assign('pine',.6)\nassign('slate',.3)\n")
        for name in ('pine','slate'):
            for suffix in ('','_n','_r'):
                (self.maps/(name+suffix+'.png')).write_bytes(b'fixture')
        (self.maps/'sky.hdr').write_bytes(b'sky')
        self.bin=self.atlas/'city0.bin'
        self.bin.write_bytes(triangle()+triangle())
        (self.atlas/'city1.bin').write_bytes(triangle())
        self.city=dict(layout=[['P',0,6,0,0,'House',1,1,1],['WallLamp',90,6,0,0,'Remote',1,1,1]],
                       pieces={'P':{'0':[['pine',0,3]],'1':[['pine',0,3]],'sockets':[]},
                               'WallLamp':{'0':[['slate',96,3]],'1':[],'sockets':[['light',0,0,1,0]]}})
        self.pose=[[0,0,1],[0,6,1],35]
        self.settings=dict(level=0,raw=True,grey=False)
        self.room=None
        self.original=self.scene().receipt(self.pose,self.settings)
        self.assertEqual(self.original['pieces'],['P'])

    def scene(self):
        return proof.Scene(self.atlas,proof.Inputs(self.src,self.maps),self.room,self.city)

    def check(self,expected,old=None):
        state,why=proof.compare(self.scene(),self.pose,old or self.original)
        self.assertEqual(state,expected,why)
        return why

    def test_selected_ranges_and_lod(self):
        self.bin.write_bytes(triangle()+triangle(.4))
        (self.atlas/'city1.bin').write_bytes(triangle(.6))
        self.city['layout'][1][1]+=1
        self.check('captured')
        # Repacking the same selected range at a new offset preserves its receipt.
        self.bin.write_bytes(triangle(.4)+triangle())
        self.city['pieces']['P']['0'][0][1]=96
        self.city['pieces']['WallLamp']['0'][0][1]=0
        self.check('captured')
        self.bin.write_bytes(triangle(.4)+triangle(.1))
        self.assertIn('Mesh ranges',self.check('changed'))

    def test_incoming_mesh_and_camera(self):
        self.city['layout'][1][1]=0
        self.check('changed')
        self.city['layout'][1][1]=90
        self.pose[2]=34
        self.assertIn('Camera',self.check('changed'))

    def test_unrelated_and_visible_material_and_missing_proof(self):
        (self.maps/'slate.png').write_bytes(b'new slate')
        (self.src/'finish.py').write_text("assign('pine',.6)\nassign('slate',.9)\n")
        self.check('captured')
        (self.maps/'pine_r.png').write_bytes(b'new polish')
        self.assertIn('Surface inputs changed · pine',self.check('changed'))
        (self.maps/'pine.png').unlink()
        self.check('unverified')

    def test_near_and_far_lamp_and_global_lighting(self):
        self.city['pieces']['WallLamp']['sockets'][0][2]=.14
        self.check('captured')
        self.city['pieces']['WallLamp']['sockets'][0][1]=-89
        self.assertIn('Lighting',self.check('changed'))
        self.city['pieces']['WallLamp']['sockets'][0][1]=0
        (self.src/'light.py').write_text('# new skylight')
        self.assertIn('Renderer',self.check('changed'))

    def test_room_slot_change_and_near_light(self):
        self.room=dict(exposure=1,operator='home',lights=[dict(position=[3,4,1],watts=10),dict(position=[66,4,1],watts=10)])
        old=self.scene().receipt(self.pose,self.settings)
        self.city['pieces']['P']['sockets'].append(['chest',0,0,1,0])
        self.room['lights'][1]['watts']=12
        self.check('captured',old)
        self.room['lights'][0]['watts']=12
        self.assertIn('Lighting',self.check('changed',old))

    def test_grazing_key_checks_nearby_obstacles(self):
        self.room=dict(exposure=1,operator='home',lights=[])
        self.pose[2]=120
        self.settings.update(graze='left',inspection=dict(source=[1,6,1],point=[0,6,1],watts=100))
        old=self.scene().receipt(self.pose,self.settings)
        self.city['layout'][1][1]=2
        self.assertIn('Mesh ranges',self.check('changed',old))

    def test_metadata_instrumentation_leaves_renderer_digest_intact(self):
        renderer=self.src/'render.py'
        renderer.write_text('# BEGIN RECEIPT\nreceipt=True\n# END RECEIPT\n# renderer')
        self.check('captured')
        renderer.write_text('# BEGIN RECEIPT\nreceipt=True\n# END RECEIPT\n# different renderer')
        self.check('changed')

    def test_room_program_tracks_only_active_modes_and_render_operations(self):
        self.room=dict(exposure=1,operator='home',lights=[])
        script=self.src/'roomview.py'
        text="""def graze(scene):
    scene.power=12

def render(args,scene):
    if args.graze:
        graze(scene)
    scene.bounces=4

cli.add_argument('--layer',help='Example')
"""
        script.write_text(text)
        normal=self.scene().receipt(self.pose,self.settings)
        grazing=dict(self.settings,graze='left',inspection=dict(source=[1,6,1],point=[0,6,1],watts=100))
        comparison=self.scene().receipt(self.pose,grazing)
        script.write_text('# documentation\n'+text.replace('Example','Reworded'))
        self.check('captured',normal)
        self.check('captured',comparison)
        script.write_text(text.replace('power=12','power=14'))
        self.check('captured',normal)
        self.assertIn('Renderer',self.check('changed',comparison))
        script.write_text(text.replace('bounces=4','bounces=5'))
        self.assertIn('Renderer',self.check('changed',normal))
        self.assertIn('Renderer',self.check('changed',comparison))

    def test_legacy_renderer_option_requires_other_inputs_and_unlocked_source(self):
        from unittest.mock import patch
        self.room=dict(exposure=1,operator='home',lights=[])
        self.settings.update(raw=False)
        script=self.src/'roomview.py'
        before=proof.file_hash(script)
        old=self.scene().receipt(self.pose,self.settings)
        del old['roomProgram']
        script.write_text('# additional replay option')
        after=proof.file_hash(script)
        self.check('changed',old)
        with patch.object(proof,'_LOCK_OPTION',after),patch.object(proof,'_BEFORE_LOCK',before):
            self.check('captured',old)
            self.assertIsNone(proof.prior_renderer(after,dict(inspection=dict(radius=.1))))
            (self.src/'film.py').write_text('denoise=2')
            self.assertIn('Renderer',self.check('changed',old))
            (self.src/'film.py').write_text('# renderer')
            script.write_text('energy=999')
            self.assertIn('Renderer',self.check('changed',old))

    def test_canonical_and_flat_source_layouts_agree(self):
        import shutil
        self.room=dict(exposure=1,operator='home',lights=[])
        self.settings.update(raw=False)
        old=self.scene().receipt(self.pose,self.settings)
        review=self.src.parent/'review'
        review.mkdir()
        for item in self.src.iterdir():
            folder=self.src.parent/('kits/materials' if item.name=='finish.py' else 'viewer')
            folder.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(item,folder/item.name)
        self.src=review
        self.check('captured',old)
        (review.parent/'viewer'/'roomview.py').write_text('exposure=1.')
        self.assertIn('Renderer',self.check('changed',old))
