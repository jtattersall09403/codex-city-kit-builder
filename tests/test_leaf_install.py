"""Small checkout controls for foliage replay without maps, meshes or a city."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for folder in ('review', 'kits/core', 'kits/blackwood', 'kits/materials', 'cities/gideon'):
    sys.path.append(str(ROOT / folder))

import civic
import fabric
import kit
import leaf_transfer
import stock_inventory as inventory
import twyllbek


class LeafInstall(unittest.TestCase):
    def test_split_source_dependencies(self):
        # Keep the checkout separate from the prepared site. This also runs
        # when the test runner imports its own flat copy of the kit.
        with TemporaryDirectory() as temp:
            checkout = Path(temp).resolve()
            site = checkout / 'work/Gideon'
            core = checkout / 'kits/core/fabric.py'
            core.parent.mkdir(parents=True)
            core.touch()
            with patch.object(fabric, '__file__', str(core)), leaf_transfer.bindings(True):
                stamp = inventory.recipe(site)
                for relative in ('kits/blackwood/civic.py', 'kits/blackwood/kit.py',
                                 'kits/blackwood/twyllbek.py', 'kits/materials/finish.py',
                                 'kits/core/roomkit.py', 'kits/blackwood/base_stock.py',
                                 'kits/blackwood/terrace_parts.py', 'kits/blackwood/keep_parts.py',
                                 'kits/blackwood/arena_parts.py', 'kits/blackwood/outpost_parts.py',
                                 'cities/gideon/build.py', 'cities/gideon/roomset.py',
                                 'targets/skyrim-se/uvpack.py', 'targets/skyrim-se/writer.cpp',
                                 'targets/skyrim-argonia/stage.py'):
                    with self.subTest(relative=relative):
                        source = checkout / relative
                        source.parent.mkdir(parents=True, exist_ok=True)
                        source.write_bytes(b'first')
                        before = inventory.recipe(site)
                        source.write_bytes(b'second')
                        self.assertNotEqual(before, inventory.recipe(site))
                        source.unlink()
                for relative in ('work/Gideon/Review/render.py', 'work/Gideon/plans/work.json',
                                 'kits/blackwood/__pycache__/kit.pyc', 'targets/skyrim-se/mesh.nif',
                                 'cities/other/build.py', 'cities/gideon/research/local.py'):
                    output = checkout / relative
                    output.parent.mkdir(parents=True, exist_ok=True)
                    output.touch()
                self.assertEqual(stamp, inventory.recipe(site))

    def test_flat_kit_uses_its_own_sources(self):
        with TemporaryDirectory() as temp:
            checkout = Path(temp).resolve()
            site = checkout / 'work/Gideon'
            source = site / 'src/fabric.py'
            source.parent.mkdir(parents=True)
            source.touch()
            with patch.object(fabric, '__file__', str(source)):
                before = inventory.recipe(site)
                sibling = checkout / 'kits/blackwood/kit.py'
                sibling.parent.mkdir(parents=True)
                sibling.touch()
                self.assertEqual(before, inventory.recipe(site))
                source.with_name('kit.py').touch()
                self.assertNotEqual(before, inventory.recipe(site))

    def test_game_distant_geometry_is_a_separate_cost(self):
        # Count the constructor's fans. Culling, relief and NIF splitting
        # belong to the packed measurements and can change these counts.
        fern = lambda f: twyllbek.brake(f, 0., 0., 0., 234)
        for name, build in (('Ivy', civic.planted), ('Creeper', kit.garland), ('Brake', fern)):
            def counts(active, lod):
                with leaf_transfer.bindings(active):
                    f = fabric.Fabric(name, lod, profile='game')
                    build(f)
                    self.assertFalse(f.hulls)
                    return {m: sum(len(p) - 2 for p, _, _ in rows)
                            for m, rows in f.faces.items() if rows}
            with self.subTest(name=name):
                solid = counts(False, 0)
                cards = counts(True, 0)
                self.assertNotIn('leafcards', solid)
                self.assertEqual(set(cards), {'moss', 'leafcards'})
                self.assertLess(sum(cards.values()), sum(solid.values()))
                self.assertFalse(counts(False, 1))
                far = counts(True, 1)
                self.assertEqual(set(far), set() if name == 'Brake' else {'leafcards'})
                self.assertLess(sum(far.values()), sum(cards.values()))


if __name__ == '__main__':
    unittest.main()
