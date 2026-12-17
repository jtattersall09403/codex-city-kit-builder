"""Compare both common BC3 interpolation roundings and Pillow's actual readback."""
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


def classify(encoded,width,nearest):
    # Independent scalar decode of the visible alpha plane, including tiny tails.
    result=np.empty((width,width),bool)
    offset=0
    for y in range(0,width,4):
        for x in range(0,width,4):
            a,b=encoded[offset:offset+2]
            indices=int.from_bytes(encoded[offset+2:offset+8],'little')
            n=7 if a>b else 5
            table=[a,b]+[((n-i)*a+i*b+(n//2 if nearest else 0))//n for i in range(1,n)]
            if n==5:
                table.extend([0,255])
            for j in range(min(4,width-y)):
                for i in range(min(4,width-x)):
                    result[y+j,x+i]=table[(indices>>(3*(4*j+i)))&7]>=128
            offset+=16
    return result


class CutoutIndices(unittest.TestCase):
    def check(self,src,blocks=None):
        width=len(src)
        rgba=Image.new('RGBA',(width,width),(101,109,48,255))
        rgba.putalpha(Image.fromarray(src))
        output=io.BytesIO()
        rgba.save(output,'DDS',pixel_format='DXT5')
        raw=output.getvalue()
        data=raw[128:] if blocks is None else blocks
        packed=dds.clip_indices(rgba,data)
        self.assertEqual(len(packed),len(data))
        self.assertEqual(packed,dds.clip_indices(rgba,packed))
        for offset in range(8,len(data),16):
            self.assertEqual(data[offset:offset+8],packed[offset:offset+8])
        for rounding in (True,False):
            np.testing.assert_array_equal(classify(packed,width,rounding),src>=128)
        with Image.open(io.BytesIO(raw[:128]+packed)) as im:
            np.testing.assert_array_equal(np.asarray(im.getchannel('A'))>=128,src>=128)

    def test_measured_mask_tails(self):
        for plane in ([[93]],[[98,75],[141,58]],
                      [[115,99,111,91],[140,143,124,131],[122,105,121,127],[133,155,126,128]]):
            self.check(np.array(plane,'u1'))

    def test_one_sided_palettes_and_boundary(self):
        for endpoints in ((124,18),(235,161),(125,130),(128,127),(127,127)):
            self.check(np.array([[127,128],[128,127]],'u1'),bytes(endpoints)+bytes(14))

    def test_block_order_and_cutout_extremes(self):
        rng=np.random.default_rng(77)
        for width in (1,2,4,8,32):
            self.check(rng.integers(0,256,(width,width),dtype='u1'))
        self.check(np.full((4,4),255,'u1'))
        self.check(np.zeros((4,4),'u1'))
