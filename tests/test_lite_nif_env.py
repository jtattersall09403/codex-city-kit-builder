"""Metal's reflection map: written as Skyrim's own Dwemer metal has it, never with a glow, never in a far cut."""
import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'kits/core'))
from lite import nif  # noqa: E402

NIFLY = Path(os.environ.get('NIFLY', ROOT/'work/scratch/nifly'))
P = np.array([[[0, 0, 0], [1, 0, 0], [0, 1, 0]]], float)
PART = {'iron': (P, P[:, :, :2], np.ones((1, 3, 3)), np.tile([0., 0, 1], (1, 3, 1)))}
LOOK = {'iron': dict(gloss=200, spec=.5, env=('Bronze_e', 1.5))}


class ReflectionMap(unittest.TestCase):
    def test_never_with_a_glow(self):
        with self.assertRaises(ValueError): nif.pack(dict(path='x.nif', parts=PART), 'Argonia\\T', {'iron': LOOK['iron'] | dict(glow=1.)})

    def test_written_near_and_left_out_far(self):
        if not (NIFLY/'build/libnifly.a').exists(): self.skipTest('nifly is not built')
        with TemporaryDirectory() as d:
            nif.write([dict(path=f'{d}/a.nif', parts=PART), dict(path=f'{d}/a_lod_0.nif', parts=PART, far=True)], 'Argonia\\T', LOOK)
            near, far = (Path(d, n).read_bytes() for n in ('a.nif', 'a_lod_0.nif'))
        self.assertIn(b'textures\\cubemaps\\Bronze_e.dds', near); self.assertNotIn(b'cubemaps', far)


if __name__ == '__main__': unittest.main()
