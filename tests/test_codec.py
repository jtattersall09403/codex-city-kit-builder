"""SSE half phase and BC3 alpha checks. Run in repo or alongside candidate files."""
from pathlib import Path
import ctypes, importlib.util, subprocess, tempfile, unittest
import numpy as np

_here=Path(__file__).resolve().parent
_src=_here if (_here/'normalblocks.cpp').exists() else _here.parent/'targets/skyrim-se'
_file=_src/('centred.py' if (_src/'centred.py').exists() else 'uvpack.py')
_spec=importlib.util.spec_from_file_location('uv_candidate',_file)
uv=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(uv)

class Codec(unittest.TestCase):
 def test_half_phase(self):
  ref=np.array([[[.8621,.9412],[.8617,.9423],[.8602,.9425]]],np.float32)
  p=np.concatenate([ref+[[-8,14]],ref[:,::-1]+[[13,-6]],ref]).astype('f')
  v=p.copy()
  uv.pack_uv(v,'band')
  self.assertTrue(np.all(uv.area2(v.astype('f2'))*uv.area2(p)>0))
  old=p-np.floor(p.mean(axis=1,keepdims=True))
  def loss(w):return np.linalg.norm(w.astype('f2').astype('f')-w)
  self.assertLess(loss(v),loss(old))
  np.testing.assert_allclose(v-p,np.rint(v-p))
 def test_polish(self):
  with tempfile.TemporaryDirectory() as d:
   so=Path(d)/'alpha.so'
   subprocess.run(['g++','-shared','-std=c++17','-O2','-fPIC',str(_src/'normalblocks.cpp'),'-o',str(so)],check=True)
   f=ctypes.CDLL(str(so)).refine
   f.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
   f.restype=None
   # A neutral tangent field makes RGB refinement a no-op.
   image=np.full((8,8,4),128,np.uint8)
   image[:,:,2]=255
   target=image[:,:,3]
   target[:4,:4]=np.arange(16).reshape(4,4)*2+81
   target[:4,4:]=0
   target[4:,:4]=255
   blocks=np.array([[81,111]+[0]*6+[21]*8,[0]*16,[255]*16,[128,128]+[0]*14],np.uint8)
   before=blocks.copy()
   f(8,image.ctypes.data,blocks.ctypes.data)
   np.testing.assert_array_equal(blocks[1:],before[1:])
   np.testing.assert_array_equal(blocks[:,8:],before[:,8:])
   a,b=map(int,blocks[0,:2])
   self.assertGreater(a,b)
   table=[a,b]+[((7-i)*a+i*b)//7 for i in range(1,7)]
   bits=int.from_bytes(blocks[0,2:8].tobytes(),'little')
   restored=np.array([table[bits>>(3*i)&7] for i in range(16)])
   self.assertLessEqual(abs(restored-target[:4,:4].ravel()).max(),3)
if __name__=='__main__':unittest.main()
