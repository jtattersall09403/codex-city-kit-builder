"""Run with python -m unittest discover -s tests -p test_bc3_audit.py."""
import contextlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

tools=Path(__file__).resolve().parents[1]/'tools'
if (tools/'bc3_audit.py').is_file():
    sys.path.insert(0,str(tools))
import bc3_audit as bc


def encode(width):
    """Independent constant-colour BC3 blocks including partial tail levels."""
    out=io.BytesIO()
    Image.new('RGBA',(width,width),(128,127,255,80)).save(out,'DDS',pixel_format='DXT5')
    block=out.getvalue()[128:144]
    head=bytearray(out.getvalue()[:128])
    struct.pack_into('<I',head,28,width.bit_length())
    return bytes(head)+b''.join(block*(((width>>level)+3)//4)**2
                             for level in range(width.bit_length()))


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.p=bc.profiles()['oak']._replace(normal=1.,rough=.8,smooth=.2,bright=192,dark=8)

    def test_green_and_roughness(self):
        p=self.p._replace(normal=1.5)
        lut=bc.mask_lut(p)
        normal=Image.new('RGB',(2,1),(255,255,255))
        rough=Image.fromarray(np.array([[0,255]],'u1'))
        n,amplitude=bc.source_tile(normal,rough,p,lut,(0,0,2,1))
        np.testing.assert_allclose(n[0,0],np.array([1.5,-1.5,1])/np.sqrt(5.5),rtol=1.e-6)
        np.testing.assert_array_equal(amplitude,[[192,8]])

    def test_corner_only_defect_and_counts(self):
        native=Image.new('RGB',(8,8),(128,128,255))
        rough=Image.new('L',(8,8),0)
        encoded=np.full((8,8,4),[128,127,255,192],'u1')
        encoded[3::4,3::4]=[255,127,128,0]
        level=next(bc.measure(native,rough,self.p,[encoded]))
        self.assertEqual(level['tilt']['0-15']['texels'],64)
        self.assertEqual(level['tilt']['50+'],{'texels':0})
        self.assertEqual(level['overall']['maskRMS'],48)
        for i,row in enumerate(level['phase']):
            for j,group in enumerate(row):
                self.assertEqual(group['texels'],4)
                if (i,j)==(3,3):
                    self.assertGreater(group['p95'],89)
                    self.assertEqual(group['maskRMS'],192)
                else:
                    self.assertLess(group['p95'],.05)
                    self.assertEqual(group['maskRMS'],0)

    def test_mip_filter_uses_lost_variance(self):
        raw=np.full((2,2,3),[0,128,143],'u1')
        raw[:,1,0]=255
        mips=[np.full((w,w,4),[128,127,255,192],'u1') for w in (2,1)]
        top,tail=bc.measure(Image.fromarray(raw),Image.new('L',(2,2)),self.p,mips)
        self.assertEqual(top['tilt']['50+']['texels'],4)
        self.assertEqual(tail['tilt']['0-15']['texels'],1)
        self.assertLess(tail['expectedMeanAmplitude'],top['expectedMeanAmplitude']*.1)
        self.assertEqual(tail['phase'][0][0]['texels'],1)
        self.assertEqual(tail['phase'][0][1],{'texels':0})
        self.assertGreater(tail['overall']['maskRMS'],160)

    def test_stratified_axes_and_motion(self):
        ids=bc.sample_axis(4096,32,47)
        self.assertEqual(len(set(ids)),128)
        np.testing.assert_array_equal(ids,bc.sample_axis(4096,32,47))
        np.testing.assert_array_equal(ids%4,np.tile(np.arange(4),32))
        np.testing.assert_array_equal(ids[::4]//128,np.arange(32))
        np.testing.assert_array_equal(bc.sample_axis(2,32,47),np.arange(2))
        reference=np.array([[0,0,1]],'f')
        mask=np.array([200],'f')
        same=bc.movement((reference,reference,mask,mask),self.p)
        tilted=bc.movement((reference,np.array([[1,0,0]],'f'),mask,mask),self.p)
        for k in ('alongX','alongY'):
            self.assertEqual(same[k]['differenceRMS'],0)
            self.assertEqual(same[k]['stepDifferenceRMS'],0)
            self.assertGreater(tilted[k]['stepDifferenceRMS'],0)
            self.assertGreater(tilted[k]['differenceRMS'],0)

    def test_strict_chain(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'fixture.dds'
            good=encode(8)
            path.write_bytes(good)
            self.assertEqual([m.shape for m in bc.unpack(path,8)],[(w,w,4) for w in (8,4,2,1)])
            for bad in (good[:27],good[:-1],good+b'X',good.replace(b'DXT5',b'DXT1')):
                path.write_bytes(bad)
                with self.assertRaises(ValueError):
                    list(bc.unpack(path,8))

    def test_complete_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            src=root/'materials'
            src.mkdir()
            (src/'index.json').write_text('{"silt": [], "oak": []}')
            Image.new('RGB',(8,8),(128,128,255)).save(src/'oak_n.png')
            Image.new('L',(8,8),0).save(src/'oak_r.png')
            (root/'oak_n.dds').write_bytes(encode(8))
            with contextlib.redirect_stderr(io.StringIO()):
                report=bc.audit(root,root)
            json.dumps(report,allow_nan=False)
            self.assertIn('silt',report['skipped'][0])
            result=report['materials']['oak']
            self.assertEqual(set(result['sha256']),{'oak_n.png','oak_r.png','oak_n.dds'})
            for m in result['mips']:
                count=m['width']**2
                self.assertEqual(sum(q['texels'] for row in m['phase'] for q in row),count)
                self.assertEqual(sum(q['texels'] for q in m['tilt'].values()),count)
                self.assertEqual(m['motion']['texels'],count)
            with self.assertRaises(FileNotFoundError):
                bc.audit(root,root,only=['silt'])


if __name__=='__main__':
    unittest.main()
