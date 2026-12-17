"""Mirror seam detection for both supported static layouts."""
from pathlib import Path
import sys,struct,unittest
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'targets/skyrim-se'))
from stock_build import _verify_uv_folds

def sample(desc,stride,indices):
    uv=np.array([[0.,0.],[0.,.25],[.25,.25],[0.,0.],[0.,.25],[.25,.25]],dtype='<f2')
    raw=bytearray(116+6*stride+12)
    struct.pack_into('<QHHI',raw,100,desc,2,6,6*stride+12)
    np.ndarray((6,2),dtype='<f2',buffer=raw,offset=132,strides=(stride,2))[:]=uv
    struct.pack_into('<6H',raw,116+6*stride,*indices)
    return raw

class TestFoldReadback(unittest.TestCase):
    def test_shared_versus_cloned_vertices(self):
        for desc,stride in [(0x1b00000650407,28),(0x3b00007650408,32)]:
            def check(indices):
                raw=sample(desc,stride,indices)
                _verify_uv_folds(raw,0,2,6,'Mirror')
            check([0,1,2,4,3,5])
            check([0,1,2,0,1,5])
            with self.assertRaisesRegex(ValueError,'opposite UV windings'):check([0,1,2,1,0,5])
            with self.assertRaisesRegex(ValueError,'degenerate packed UV'):check([0,1,2,0,3,5])
            with self.assertRaisesRegex(ValueError,'invalid SSE index'):check([0,1,2,1,0,6])

if __name__=='__main__':unittest.main()
