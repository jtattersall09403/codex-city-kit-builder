"""Check BC3 shallow normal encoding with synthetic game-space tangents."""
import ctypes
import io
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
SRC=HERE if (HERE/'normalblocks.cpp').exists() else HERE.parent/'targets/skyrim-se'


def xy(blocks,rounding):
    # Decode BC3 four-colour XY with either common interpolation convention.
    raw=np.frombuffer(blocks,dtype='u1').reshape(-1,16)
    ends=raw[:,8:12].copy().view('<u2').astype(int)
    x=ends>>11
    y=(ends>>5)&63
    table=np.stack([(x<<3)|(x>>2),(y<<2)|(y>>4)],axis=-1)
    a,b=table[:,0],table[:,1]
    table=np.stack([a,b,(2*a+b+rounding)//3,(a+2*b+rounding)//3],axis=1)
    bits=raw[:,12:].copy().view('<u4')
    index=(bits>>(2*np.arange(16)))&3
    return table[np.arange(len(raw))[:,None],index]


class ShallowNormals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as folder:
            so=Path(folder)/'codec.so'
            subprocess.run(['g++','-shared','-std=c++17','-O3','-fPIC','-DSPEC_AUDIT',
                            str(SRC/'normalblocks.cpp'),'-o',str(so)],check=True)
            cls.lib=ctypes.CDLL(str(so))
            for fn in (cls.lib.refine,cls.lib.specular_only):
                fn.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
                fn.restype=None

    def test_normal_palette_and_polish(self):
        size=64
        y,x=np.indices((size,size))
        rng=np.random.default_rng(308)
        # Repeated waviness at sub-degree to two-degree tilts.
        frame=np.full((size,size,4),255,'u1')
        frame[...,0]=np.rint(127.5+1.6*np.cos(.36*x+.28*y))
        frame[...,1]=np.rint(127.5+1.2*np.sin(.46*y-.15*x))
        frame[...,3]=rng.integers(34,199,(size,size))
        stream=io.BytesIO()
        Image.fromarray(frame).save(stream,'DDS',pixel_format='DXT5')
        head=stream.getvalue()[:128]
        raw=np.frombuffer(stream.getvalue()[128:],'u1').reshape(-1,16)
        prior,refined=raw.copy(),raw.copy()
        self.lib.specular_only(size,frame.ctypes.data,prior.ctypes.data)
        self.lib.refine(size,frame.ctypes.data,refined.ctypes.data)
        np.testing.assert_array_equal(prior[:,:8],refined[:,:8])
        def split(a):
            return a[:,:,:2].reshape(size//4,4,size//4,4,2).transpose(0,2,1,3,4).reshape(-1,16,2)
        with Image.open(io.BytesIO(head+refined.tobytes())) as decoded:
            np.testing.assert_array_equal(split(np.asarray(decoded)),xy(refined,0))
        for rounding in (0,1):
            def error(data):
                return np.square(xy(data,rounding)-split(frame)).sum(axis=2)
            before,after=error(prior),error(refined)
            self.assertTrue((after.sum(1)<=before.sum(1)).all())
            self.assertTrue((after.max(1)<=before.max(1)).all())
            self.assertLess(after.mean(),before.mean()*.65)
        # Uniform tangents, tilted blue and large mean slopes are excluded
        # from the shallow search, regardless of the starting RGB payload.
        off_blue,off_axis=frame.copy(),frame.copy()
        off_blue[...,2]=254
        off_axis[...,0]+=12
        for variant in (np.full_like(frame,[128,128,255,255]),off_blue,off_axis):
            control=raw.copy()
            self.lib.refine(size,variant.ctypes.data,control.ctypes.data)
            np.testing.assert_array_equal(control[:,8:],raw[:,8:])


if __name__=='__main__':
    unittest.main()
