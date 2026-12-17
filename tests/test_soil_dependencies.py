"""Cross-check resolved soil inputs in camera receipts and district archives."""
import json
import os
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'review'))
try:
    import dependencies
    import scene_dependencies
    import scrutiny
finally:
    sys.path.pop(0)


class SoilProof(unittest.TestCase):
    def setUp(self):
        # Use the same two-range scene as the camera frustum tests.
        cls=runpy.run_path(str(ROOT/'tests/test_scene_dependencies.py'))['Receipts']
        self.case=c=cls()
        self.addCleanup(c.doCleanups)
        c.setUp()
        self.root=c.src.parent
        self.path=self.root/'plans/soil.json'
        self.path.parent.mkdir()
        self.enterContext(patch.dict(os.environ,SOIL_PLAN=str(self.path)))
        self.enterContext(patch.object(scrutiny,'root',self.root))
        self.doc={'profiles':{'inside':[.2]*7,'cold':[.5]*7,'hot':[.8]*7},
                  'default':'cold','rules':[['Remote','hot']],
                  'roomRules':[['Hall','inside']],'skip':[],'seams':{},'materials':{}}
        self.beds={'rules':[],'grids':[]}
        self.marks=[]
        self.sources={}
        for name in ('soil_render.py','soil_beds.py','soil_sources.py','export.py','writer.cpp'):
            (c.src/name).write_text('# fixture')
        (c.src/'soiling.py').write_text("register('pine',1,.2)\nregister('slate',1,.3)\n")
        c.city['layout'][0][0]='LaneW2N0'
        c.city['pieces']['LaneW2N0']=c.city['pieces'].pop('P')
        (c.atlas/'city.json').write_text(json.dumps(c.city))
        self.write()

    def write(self):
        self.path.write_text(json.dumps(self.doc))
        self.path.with_name('soil-fields.json').write_text(json.dumps(dict(marks=self.marks)))
        self.path.with_name('soil-sources.json').write_text(json.dumps(dict(sources=self.sources)))
        self.path.with_name('soil-beds.json').write_text(json.dumps(self.beds))

    def receipt(self,force=None,grey=False):
        settings=dict(self.case.settings,grey=grey,soil={'force':force,'sha256':'whole-scene hash'})
        return self.case.scene().receipt(self.case.pose,settings)

    def state(self,old):
        return scene_dependencies.compare(self.case.scene(),self.case.pose,old)[0]

    def district(self):
        city=self.case.city
        recipe=dependencies.Soil(self.case.src)
        row=city['layout'][0]
        pair=recipe.placement(row,city['pieces'][row[0]])
        lit,unlit,replay=dependencies.soil_keys('lights','plain',[pair])
        token=dependencies.key(self.case.pose)
        return dict(cameras={token:lit},unlit={token:unlit},
                    soil=dict(views={token:replay},profiles=recipe.profiles))

    def test_only_local_sources_affect_details(self):
        self.beds['grids']=[['Lane([EW])([0-9]+)([NS])([0-9]+)',24]]
        self.doc['profiles']['paving']=[.4]*7
        self.doc['default']='paving'
        self.write()
        old=self.receipt()
        self.marks.append([200,100,2,3,'cold'])
        self.sources['Absent']={'base':.6}
        self.write()
        self.assertEqual(self.state(old),'captured')
        self.marks.append([-36,12,2,6,'cold'])
        self.write()
        self.assertEqual(self.state(old),'changed')
        old=self.receipt()
        self.sources['LaneW2N0']={'base':.5}
        self.write()
        self.assertEqual(self.state(old),'changed')

    def test_affected_recipe_only(self):
        old=self.receipt()
        built=scrutiny.build_hash()
        self.doc['profiles']['hot'][0]=.74
        self.doc['materials']['slate']=[.34,0]
        self.doc['seams']['WallLamp']=4
        self.beds['rules']=[['WallLamp',-2]]
        self.beds['grids']=[['Yard([EW])([0-9]+)([NS])([0-9]+)',19]]
        self.write()
        self.assertNotEqual(scrutiny.build_hash(),built)
        self.assertEqual(self.state(old),'captured')
        for table,key,value in ((self.doc['seams'],'LaneW2N0',2),
                                 (self.doc['materials'],'pine',[.44,0]),
                                 (self.beds,'rules',[['Lane.*',-1]]),
                                 (self.beds,'grids',[['Lane([EW])([0-9]+)([NS])([0-9]+)',24]])):
            saved=table.copy()
            table[key]=value
            self.write()
            self.assertEqual(self.state(old),'changed',key)
            table.clear()
            table.update(saved)

    def test_proof_ignores_unused_responses_and_tracks_shader_files(self):
        old=self.receipt()
        path=self.case.src/'soiling.py'
        path.write_text(path.read_text().replace('1,.3','1,.6'))
        self.assertEqual(self.state(old),'captured')
        path.write_text(path.read_text().replace('1,.2','1,.7'))
        self.assertEqual(self.state(old),'changed')
        for path in dependencies.soil_paths(self.case.src):
            before=scrutiny.build_hash()
            raw=path.read_bytes()
            path.write_bytes(raw+b'\n')
            self.assertNotEqual(before,scrutiny.build_hash(),path.name)
            path.write_bytes(raw)

    def test_default_neutral_force_and_clay(self):
        old=self.district()
        proofs=[self.receipt(),self.receipt('hot'),self.receipt('clean'),self.receipt(grey=True)]
        self.doc['profiles']['cold'][0]=.12
        self.write()
        new=self.district()
        self.assertEqual([self.state(p) for p in proofs],['changed','captured','captured','captured'])
        for setting,changed in [({},True),({'neutral':True},True),({'clay':True},False),
                                ({'soil':{'force':'clean'}},False),({'soil':{'force':'hot'}},False)]:
            def local(db):return dependencies.local_key(db,self.case.pose,setting)
            self.assertEqual(local(old)!=local(new),changed)
        self.doc['profiles']['hot'][0]=.11
        self.write()
        self.assertEqual(self.state(proofs[1]),'changed')
        self.assertEqual(self.state(proofs[2]),'captured')

    def test_room_shell_and_skipped_mesh(self):
        self.case.room=dict(shell='Hall',operator='home',lights=[],exposure=1)
        old=self.receipt()
        self.doc['profiles']['cold'][0]=.3
        self.write()
        self.assertEqual(self.state(old),'captured')
        self.doc['skip']=['LaneW2N0']
        self.write()
        self.assertEqual(self.state(old),'changed')
        self.assertNotIn('soil',self.receipt(force='hot'))


if __name__=='__main__':
    unittest.main()
