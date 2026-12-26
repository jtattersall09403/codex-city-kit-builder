"""Rooms are built for the game, never from the heavy master by default."""
import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT/p) for p in ('kits/blackwood', 'kits/core', 'kits/materials', 'targets/skyrim-se')]
import homestead, roomkit
from fabric import Fabric

SCALES = json.loads((ROOT/'kits/materials/scales.json').read_text())


def built(shell, profile=None):
    old, env = Fabric.__dict__['LEAN'], {k: v for k, v in os.environ.items() if k != 'KIT_PROFILE'}
    if profile: env['KIT_PROFILE'] = profile
    try:
        with patch.dict(os.environ, env, clear=True):
            roomkit.light_cut(); lib = {}; homestead.register(lib); f = Fabric(shell); lib[shell](f); return f, sum(v.size//24 for v in f.pack(SCALES).values())
    finally: Fabric.LEAN = old


class RoomCut(unittest.TestCase):
    def test_a_home_is_light_unless_the_master_is_asked_for_and_nothing_solid_moves(self):
        shell = sorted(r['shell'] for r in homestead.rooms().values())[0]; (a, light), (b, master) = built(shell), built(shell, 'source')
        self.assertLess(light, 60000); self.assertGreater(master, 4*light)
        flat = lambda f: json.dumps([f.hulls, f.sockets], default=lambda x: np.asarray(x, float).round(6).tolist()); self.assertEqual(flat(a), flat(b))

    def test_a_door_is_not_cut(self):
        old = Fabric.__dict__['LEAN']
        try:
            with patch.dict(os.environ, KIT_PROFILE='game'):
                roomkit.light_cut(); self.assertTrue(Fabric('HomeUpperGateEelSeller').lean); self.assertFalse(any(Fabric(k).lean for k in roomkit.DOORS))
        finally: Fabric.LEAN = old

    def test_the_export_refuses_a_master(self):
        import export
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as t:
            os.chdir(t); Path('atlas').mkdir(); export.model_data.cache_clear()
            try:
                Path('atlas/city.json').write_text(json.dumps(dict(profile='source', pieces={})))
                with self.assertRaisesRegex(ValueError, 'heavy master'): export.model_data()
                Path('atlas/city.json').write_text(json.dumps(dict(profile='game', pieces={}))); self.assertEqual(export.model_data()['pieces'], {})
            finally: os.chdir(here); export.model_data.cache_clear()


if __name__ == '__main__': unittest.main()
