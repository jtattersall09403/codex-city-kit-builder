"""Opaque diffuse regression checks against actual BC1 decoding."""
from contextlib import chdir
from pathlib import Path
import io
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
for rel in ('kits/materials','targets/skyrim-se'):
    if (ROOT/rel).is_dir():
        sys.path.insert(0,str(ROOT/rel))
with tempfile.TemporaryDirectory() as tmp,chdir(tmp):
    import dds


class OpaqueBC1(unittest.TestCase):
    def test_bounded_tiles_and_colour_scores(self):
        # Independent high-contrast textile with a dominant diagonal stripe.
        side=512
        y,x=np.indices((side,side))
        rgb=np.array([[41,31,24],[207,195,128],[129,33,27],[48,55,63]],dtype='u1')
        target=rgb[((x*3+y*2)//7)%4]
        image=Image.fromarray(target).convert('RGBA')
        out=io.BytesIO()
        image.save(out,'DDS',pixel_format='DXT1')
        head=out.getvalue()[:128]
        raw=out.getvalue()[128:]
        packed=dds.opaque_fit(image,raw)
        self.assertEqual(len(raw),len(packed))
        self.assertNotEqual(raw,packed)

        def score(data):
            with Image.open(io.BytesIO(head+data)) as texture:
                self.assertEqual(texture.getchannel('A').getextrema(),(255,255))
                pixels=np.asarray(texture.convert('RGB'))
            dims=(side//4,4,side//4,4,3)
            err=np.abs(pixels.astype('i4')-target).reshape(dims)
            linear=(dds.linear[pixels]-dds.linear[target]).reshape(dims)
            return ((err*err).sum(axis=(1,3,4)),
                    (linear*linear).sum(axis=(1,3,4)),err.max(axis=(1,3,4)))

        before=score(raw)
        after=score(packed)
        for a,b in zip(before,after):
            self.assertTrue(np.all(b<=a))
        self.assertLess(after[0].sum(),before[0].sum())

    def test_partial_tails_and_three_colour_blocks(self):
        for width in (1,2,4):
            raw=bytes([0,0,255,255,255,255,255,255])
            image=Image.new('RGBA',(width,width),(32,168,20,255))
            self.assertEqual(dds.opaque_fit(image,raw),raw)


if __name__=='__main__':
    unittest.main()
