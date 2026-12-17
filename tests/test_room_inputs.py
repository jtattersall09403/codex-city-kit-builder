"""Room camera input regression tests on two synthetic triangles."""
from pathlib import Path
import runpy
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'review'))
try:
    import scene_dependencies as proof
finally:
    sys.path.pop(0)


class RoomInputs(unittest.TestCase):
    def setUp(self):
        fixture=runpy.run_path(str(ROOT/'tests/test_scene_dependencies.py'))['Receipts']
        self.case=c=fixture()
        self.addCleanup(c.doCleanups)
        c.setUp()
        c.room=dict(shell='Test',operator='shopfloor',lights=[
            dict(position=[0,6,1],watts=60,color=[.8,.5,.25],size=.32)],exposure=1.)
        self.clay={**c.settings,'grey':True}

    def capture(self,grey=False,legacy=False):
        c=self.case
        return c.scene().receipt(c.pose,self.clay if grey else c.settings,legacy=legacy)

    def state(self,old):
        return proof.compare(self.case.scene(),self.case.pose,old)[0]

    def test_clay_ignores_uv_only(self):
        color,clay,older=self.capture(),self.capture(True),self.capture(True,True)
        self.assertEqual((clay['method'],older['method']),(proof.ROOM_METHOD,proof.METHOD))
        source=self.case.bin
        xyz=source.read_bytes()
        # The first vertex has 3 floats of position and 3 of normal.
        source.write_bytes(xyz[:24]+b'\0\0\x80?'+xyz[28:])
        self.assertEqual([self.state(p) for p in (color,clay,older)],['changed','captured','changed'])
        source.write_bytes(xyz[:12]+b'\0\0\x80?'+xyz[16:])
        self.assertEqual(self.state(clay),'changed')
        source.write_bytes(xyz)
        self.case.city['layout'][0][2]+=.2
        self.assertEqual(self.state(clay),'changed')

    def test_clay_uses_white_lights(self):
        color,clay,older=self.capture(),self.capture(True),self.capture(True,True)
        light=self.case.room['lights'][0]
        light['color']=[.5,1.,.7]
        self.assertEqual([self.state(p) for p in (color,clay,older)],['changed','captured','changed'])
        light['watts']+=.1
        self.assertEqual(self.state(clay),'changed')

    def test_web_response_is_ignored_only_while_unreferenced(self):
        src=self.case.src/'finish.py'
        script=(ROOT/'kits/materials/finish.py').read_text()
        src.write_text(script)
        old=self.capture()
        src.write_text(script.replace('def response(key):','def response(key):\n print(key)'))
        self.assertEqual(self.state(old),'captured')
        src.write_text(script.replace('return mat','response(m)\n return mat'))
        self.assertEqual(self.state(old),'changed')

    def test_packing_and_game_only_controls(self):
        src=self.case.src/'finish.py'
        script=(ROOT/'kits/materials/finish.py').read_text()+"\nassign('pine',.9,.54,.82,.34,25,.5,31,67,.32)\n"
        src.write_text(script)
        old,legacy=self.capture(),self.capture(legacy=True)
        src.write_text(script.replace(',25,.5,31,67,',',32,.68,24,81,'))
        self.assertEqual(self.state(old),'captured')
        self.assertEqual(self.state(legacy),'changed')
        src.write_text(script.replace("def bake(key):","def bake(key):\n print(key)"))
        self.assertEqual(self.state(old),'captured')
        self.assertEqual(self.state(legacy),'changed')
        for term in (',.82,',',.34,',',.32)'):
            src.write_text(script.replace(term,term.replace('.', '.1')))
            self.assertEqual(self.state(old),'changed')
        src.write_text(script.replace('return mat','return None'))
        self.assertEqual(self.state(old),'changed')

    def test_new_indirect_finish_consumer_falls_back(self):
        src=self.case.src/'finish.py'
        script=(ROOT/'kits/materials/finish.py').read_text()+"\nassign('pine',.9,.54,.82,.34,25,.5,31,67,.32)\n"
        script=script.replace('return mat','return helper(m)')+'\ndef helper(m):return profiles[m].gloss\n'
        src.write_text(script)
        old=self.capture()
        src.write_text(script.replace(',25,.5,',',27,.5,'))
        self.assertEqual(self.state(old),'changed')

    def test_web_publish_is_not_blender_shading(self):
        fixture=runpy.run_path(str(ROOT/'tests/test_soil_dependencies.py'))['SoilProof']
        soil=fixture()
        self.addCleanup(soil.doCleanups)
        soil.setUp()
        soil.case.room=self.case.room
        self.case=soil.case
        src=self.case.src/'soiling.py'
        script=src.read_text()+"\ndef publish():return 'web'\ndef rgb():return .62\n"
        src.write_text(script)
        old,legacy=self.capture(),self.capture(legacy=True)
        src.write_text(script.replace('web','viewer'))
        self.assertEqual(self.state(old),'captured')
        self.assertEqual(self.state(legacy),'changed')
        src.write_text(script.replace('.62','.72'))
        self.assertEqual(self.state(old),'changed')

    def test_room_method_must_match(self):
        clay=self.capture(True)
        self.case.room=None
        self.assertEqual(self.state(clay),'unverified')


if __name__=='__main__':
    unittest.main()
