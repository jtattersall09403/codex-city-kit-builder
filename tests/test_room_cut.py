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
        self.assertLess(light, 140000); self.assertGreater(master, 4*light)
        flat = lambda f: json.dumps([f.hulls, f.sockets], default=lambda x: np.asarray(x, float).round(6).tolist()); self.assertEqual(flat(a), flat(b))

    def test_a_door_is_not_cut(self):
        old = Fabric.__dict__['LEAN']
        try:
            with patch.dict(os.environ, KIT_PROFILE='game'):
                roomkit.light_cut(); self.assertTrue(Fabric('CouncilSoffit').lean); self.assertFalse(any(Fabric(k).lean for k in (*roomkit.DOORS, 'Home25', 'CouncilDrum')))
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


class Joined(unittest.TestCase):
    def test_the_mansions_blocks_hold_its_pieces_where_they_stood(self):
        import residence
        from joinery import casement
        old = Fabric.__dict__['LEAN']
        try:
            with patch.dict(os.environ, KIT_PROFILE='game'):
                roomkit.light_cut(); lib = dict(Casement=casement); residence.register(lib); loose = residence.layout(residence.allocate(residence.PLAN))[0]
                def whole(rows):
                    solid, faces, tags, draws, kept = [], {}, [], 0, {}
                    for k, x, y, z, a in rows:
                        if k not in kept: f = kept[k] = Fabric(k); lib[k](f); roomkit.fired(f); f.out = f.pack(SCALES)
                        f, c, s = kept[k], np.cos(a), np.sin(a); Q = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); draws += len(f.out)
                        solid += [[*(Q@h[:3]+(x, y, z)), *h[3:6], *(Q@np.reshape(h[6:], (3, 3))).ravel()] for h in f.hulls]; tags += [(t[0], *np.round(Q@t[1:4]+(x, y, z), 3)) for t in f.sockets]
                        for m, v in f.out.items(): faces.setdefault(m, []).append(np.asarray(v, float).reshape(-1, 8)[:, :3]@Q.T+(x, y, z))
                    return np.round(solid, 4), {m: np.concatenate(v) for m, v in faces.items()}, sorted(tags), draws
                a, b = whole(loose), whole(residence.rooms()['Governor']['parts'])
        finally: Fabric.LEAN = old
        self.assertEqual(len(a[0]), len(b[0])); np.testing.assert_allclose(np.sort(a[0], 0), np.sort(b[0], 0), atol=2e-3); self.assertEqual(len(a[2]), len(b[2])); self.assertEqual(set(a[1]), set(b[1]))
        for m in a[1]: self.assertEqual(a[1][m].shape, b[1][m].shape); np.testing.assert_allclose(np.sort(a[1][m], 0), np.sort(b[1][m], 0), atol=2e-3)
        self.assertLess(b[3], 1085); print('draws', a[3], '->', b[3])


if __name__ == '__main__': unittest.main()
