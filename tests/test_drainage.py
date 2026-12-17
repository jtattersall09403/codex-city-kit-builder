"""Portable paving response tests. No city, packed textures or Blender required."""
from contextlib import contextmanager, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
for src in (ROOT / 'kits/materials', ROOT / 'src'):
    if (src / 'native_large.py').is_file():
        sys.path.insert(0, str(src))
        break
import finish
import native_large


@contextmanager
def isolated_bake():
    previous = Path.cwd()
    with TemporaryDirectory() as temp:
        os.chdir(temp)
        try:
            Path('materials').mkdir()
            Path('atlas').mkdir()
            yield
        finally:
            os.chdir(previous)


def tile(key, scale, water):
    u = (np.arange(128, dtype=np.float32) + .5) / 128
    plane = np.zeros((128, 128), dtype=np.float32)
    return native_large.course(key, scale, u[None, :], u[:, None],
                               plane + water, plane, plane, plane, plane)


class Drainage(unittest.TestCase):
    def test_weathering_preserves_highlights_on_crowns(self):
        medians = {}
        for key, scale in (('setts', 3.12), ('wash', 3.2)):
            wet = tile(key, scale, -1)
            dry = tile(key, scale, 1)
            neutral = tile(key, scale, 0)
            for a, b in zip(neutral, tile(key, scale, 0)):
                np.testing.assert_array_equal(a, b)
            heights, _, spec = neutral
            self.assertTrue(np.isfinite(spec).all())
            self.assertTrue(5 <= spec.min() < spec.max() <= 229)
            self.assertGreater(np.median(wet[2]) - np.median(dry[2]), 50)
            self.assertGreater(np.median(spec[heights > 9]) - np.median(spec[heights < 1]), 65)
            medians[key] = np.median(spec)
        self.assertGreater(medians['setts'] - medians['wash'], 38)

    def test_three_outputs_with_the_same_aggregate(self):
        # Neutral pigment and a level normal isolate the two response curves.
        # Broad constant patches avoid including the one-texel filter transition.
        with isolated_bake():
            values = {}
            for key, scale in (('setts', 3.12), ('wash', 3.2)):
                path = Path('materials')
                Image.new('RGB', (2048, 2048), (73, 70, 66)).save(path / f'{key}.png')
                Image.new('RGB', (2048, 2048), (128, 128, 255)).save(path / f'{key}_n.png')
                stripes = []
                for water in (-1, 0, 1):
                    height, _, mask = tile(key, scale, water)
                    stripes.append(np.median(mask[height > 9]))
                stripes.append(np.median(mask[height < 2]))
                image = Image.fromarray(np.asarray([stripes], dtype=np.uint8))
                image.resize((2048, 2048), Image.Resampling.NEAREST).save(path / f'{key}_s.png')
                with redirect_stdout(StringIO()):
                    finish.bake(key)
                with Image.open(path / f'{key}_r.png') as png, Image.open(f'atlas/{key}_r.webp') as webp:
                    self.assertEqual(png.size, webp.size)
                    for channel in webp.convert('RGB').split():
                        self.assertEqual(channel.tobytes(), png.tobytes())
                    r = np.asarray(png)[1024, 256::512] / 255.
                alpha = np.asarray(finish.game_mask(key))[1024, 256::512].astype(int)
                self.assertTrue(np.all(np.diff(r) > .04))
                self.assertTrue(np.all(np.diff(alpha) < 0))
                self.assertGreater(r[-1], .59)
                self.assertGreater(alpha[0] - alpha[-1], 100)
                values[key] = r
            self.assertLess(values['setts'][0], .15)
            self.assertGreater(values['wash'][0], .20)
            self.assertGreater(values['wash'][1] - values['setts'][1], .16)
            self.assertGreater(finish.game('setts')[0], finish.game('wash')[0])


if __name__ == '__main__':
    unittest.main()
