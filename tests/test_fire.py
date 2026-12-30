"""A kit's fires: every fixture has its fire, every fire its light, each light written once (kits/core/lite/fire.py)."""
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import fire  # noqa: E402

BOWL = dict(id='b1', kind='brazier', at=[1., 2., 1.2], width=.8, light=True, fixture='FireBowl')
MODELS = [('FireBowl', [1., 2., 0.], 1.3)]


class Fires(unittest.TestCase):
    def bad(self, *a, **k): return fire.faults(*a, **k)

    def test_a_whole_fire_passes(self): self.assertEqual(self.bad([BOWL], MODELS), [])

    def test_a_fixture_with_no_fire_fails(self):
        self.assertIn('no fire in it', self.bad([], MODELS)[0])
        self.assertIn('no fire in it', self.bad([BOWL | dict(at=[9., 9., 1.2])], MODELS)[0])
        self.assertEqual(self.bad([], [('FireBowlCold', [0, 0, 0], 1), ('Bench', [0, 0, 0], 1), ('NewelPost', [0, 0, 0], 1), ('HearthHood', [0, 0, 0], 1)]), [])
        self.assertEqual(len(self.bad([], [('ARGThoLampPost', [0, 0, 0], 1)])), 1)

    def test_a_fire_with_no_light_fails(self):
        self.assertIn('no `light`', self.bad([{k: v for k, v in BOWL.items() if k != 'light'}], MODELS)[0])
        self.assertIn('why', self.bad([BOWL | dict(light=False)], MODELS)[0])
        self.assertEqual(self.bad([BOWL | dict(light=False, why='six reach this spot')], MODELS), [])

    def test_a_light_is_written_once(self):
        self.assertIn('write it as a fire', self.bad([BOWL], MODELS, [dict(kind='flame', at=[1, 2, 2])])[0])
        self.assertEqual(self.bad([BOWL], MODELS, [dict(kind='daylight', at=[1, 2, 2])]), [])

    def test_kind_and_width(self):
        self.assertIn('not one of', self.bad([BOWL | dict(kind='bonfire')])[0])
        self.assertIn('suits hearth', self.bad([BOWL | dict(width=2.2)])[0])
        self.assertEqual(self.bad([BOWL | dict(kind='hearth', width=.7, own_logs=True)]), []); self.assertIn('0.85 to', self.bad([BOWL | dict(kind='hearth', width=.7)])[0])
        self.assertEqual(self.bad([dict(id='o', kind='shut', at=[0, 0, 1], fixture='Oven')]), [])
        self.assertIn('how wide', self.bad([{k: v for k, v in BOWL.items() if k != 'width'}])[0])

    def test_lights_in_metres(self):
        f = BOWL | dict(at=[70., 140., 84.])
        q = fire.lights([f, dict(id='s', kind='smoke', at=[0, 0, 0]), f | dict(light=False)], 70.)
        self.assertEqual(len(q), 1); self.assertEqual(q[0]['at'][:2], [1., 2.]); self.assertGreater(q[0]['at'][2], 1.6)

    def test_glass_tints_the_one_lantern_light(self):
        lamp = dict(id='red', kind='lantern', fixture='Lamp', at=[70, 140, 210], light=True)
        glass = lamp | dict(colour=[1., .5, .25])
        self.assertEqual(self.bad([glass]), [])
        red, = fire.lights([glass], 70., outside=True)
        bare, = fire.lights([lamp], 70., outside=True)
        self.assertEqual(red, bare | dict(colour=[1., .218, .047]))
        self.assertGreater(bare['colour'][1], .8)
        self.assertEqual(fire.lights([glass | dict(light=False)]), [])
        for channels in ([0, 0, 0], [1, 0], [2, 0, 0], None):
            self.assertIn("glass colour", self.bad([lamp | dict(colour=channels)])[0])

    def test_an_export_is_read_whole(self):
        with TemporaryDirectory() as d:
            d = Path(d)/'draft'; (d/'rooms/Inn').mkdir(parents=True)
            (d/'bases.json').write_text(json.dumps({'Lamp': dict(obnd=[-20, -20, 0, 20, 20, 60]), 'Wall': dict(obnd=[0, 0, 0, 9, 9, 9])}))
            (d/'refs.jsonl').write_text(json.dumps(dict(key='Lamp', pos=[700, 700, 0], scale=1))+'\n')
            (d/'lamps.json').write_text(json.dumps([dict(key='Lamp', at=[700, 700, 40])]))
            (d/'rooms/Inn/room.json').write_text(json.dumps(dict(arrival=[0, 0, 0, 0], refs=[dict(mesh='Oven-150', position=[70, 0, 0])], lights=[])))
            self.assertEqual({s: len(b) for s, b in fire.export(d)}, {'outside': 2, 'Inn': 1})
            (d/'lamps.json').unlink(); (d/'fires.json').write_text(json.dumps([dict(id='l', kind='lantern', at=[700, 700, 40], light=True, fixture='Lamp')]))
            (d/'rooms/Inn/room.json').write_text(json.dumps(dict(arrival=[0, 0, 0, 0], refs=[dict(mesh='Oven-150', position=[70, 0, 0])], lights=[], fires=[dict(id='o', kind='hearth', at=[1., .4, .6], width=.9, light=True, fixture='Oven-150')])))
            self.assertEqual({s: b for s, b in fire.export(d)}, {'outside': [], 'Inn': []})

    def test_the_picture_of_a_flame_is_light_on_black(self):
        a = fire._tongue(3); self.assertEqual(float(a[-1, :, :3].max()), 0.); self.assertEqual(float(a[:, 0, :3].max()), 0.); self.assertGreater(float(a[60:200, 60:130, 0].mean()), .3)


if __name__ == '__main__':
    unittest.main()
