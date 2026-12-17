"""Run with python -m unittest discover -s tests -p test_colour_audit.py."""
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import colour_audit as colour


def dds(rgb,alpha=None,width=8):
    """Constant blocks, independently indexed at each mip including 2 and 1."""
    stream=io.BytesIO()
    Image.new('RGBA',(width,width)).save(stream,'DDS',pixel_format='DXT1' if alpha is None else 'DXT5')
    head=bytearray(stream.getvalue()[:128])
    struct.pack_into('<I',head,28,width.bit_length())
    block=struct.pack('<HHI',rgb,0,0)
    if alpha is not None:
        block=bytes([alpha])+bytes(7)+block
    return head+b''.join(block*(((width>>level)+3)//4)**2 for level in range(width.bit_length()))


class ColourTests(unittest.TestCase):
    def test_linear_reference(self):
        # Half white, half black has a true linear mean .5 or 187.516 sRGB.
        image=Image.new('RGB',(2,2))
        image.paste((255,255,255),(0,0,1,2))
        top=np.asarray(image.convert('RGBA'))
        def comparison(grey):
            tail=np.array([[[grey,grey,grey,255]]],'u1')
            return list(colour.measure(image,[top,tail]))[1]['overall']
        correct=comparison(188)
        self.assertAlmostEqual(correct['srgbRMS'],.48397,places=4)
        self.assertAlmostEqual(correct['linearRMS'],.00288646,places=6)
        self.assertEqual(correct['p95Byte'],0)
        self.assertGreater(comparison(128)['srgbRMS'],59)
        self.assertGreater(comparison(128)['linearRMS'],.28)

    def test_cutout_separates_colour_and_coverage(self):
        image=Image.new('RGB',(2,2))
        mask=Image.fromarray(np.array([[255,255],[0,0]],'u1'))
        top=np.array([[[0,0,0,128],[255,255,255,127]],[[0,0,0,128],[255,255,255,127]]],'u1')
        tail=np.zeros((1,1,4),'u1')
        full,small=colour.measure(image,[top,tail],mask)
        self.assertEqual(full['overall']['srgbRMS'],colour.bc.rounded(255/np.sqrt(2)))
        self.assertEqual(full['visible']['srgbRMS'],0)
        self.assertEqual((full['lost'],full['gained'],full['visible']['texels']),(1,1,2))
        self.assertEqual(small['visible'],{'texels':0})
        self.assertEqual(small['lost'],1)
        with self.assertRaisesRegex(ValueError,'transparency'):
            next(colour.measure(image,[top]))
        with self.assertRaisesRegex(ValueError,'matching'):
            next(colour.measure(image,[top],Image.new('L',(1,2))))

    def test_real_blocks_partial_tails_and_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/'materials'
            folder.mkdir()
            Image.new('RGB',(8,8),'red').save(folder/'oak.png')
            Image.new('RGB',(8,8),(128,128,255)).save(folder/'oak_n.png')
            Image.new('L',(8,8),120).save(folder/'oak_r.png')
            (root/'oak.dds').write_bytes(dds(0xf800))
            (root/'oak_n.dds').write_bytes(dds(0x841f,90))
            row=colour.audit(root,root,['oak'],True)['materials']['oak']
            self.assertEqual(row['format'],'BC1')
            self.assertEqual(len(row['sha256']),2)
            self.assertEqual([m['overall']['texels'] for m in row['mips']],[64,16,4,1])
            for m in row['mips']:
                self.assertLess(m['overall']['srgbRMS'],.0001)
            self.assertIn('maskRMS',row['normalSpec']['mips'][3]['overall'])
            Image.new('L',(8,8),255).save(folder/'oak_a.png')
            with self.assertRaisesRegex(ValueError,'DXT5'):
                colour.material(folder,root,'oak')
            (root/'oak.dds').write_bytes(dds(0xf800,128))
            row=colour.material(folder,root,'oak')
            self.assertEqual(row['format'],'BC3')
            json.dumps(row,allow_nan=False)
            self.assertEqual([m['visible']['texels'] for m in row['mips']],[64,16,4,1])
            self.assertEqual(len(row['sha256']),3)

    def test_reject_malformed_and_wrong_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            Image.new('RGB',(8,8)).save(root/'oak.png')
            good=dds(0)
            for data in (good[:-1],good+b'X',good[:21],dds(0,255),dds(0,width=4)):
                (root/'oak.dds').write_bytes(data)
                with self.assertRaises(ValueError):
                    colour.material(root,root,'oak')
            with self.assertRaises(ValueError):
                colour.material(root,root,'../oak')
