"""Mirrored texture charts must not share one packed vertex on a fold."""
from pathlib import Path
import os,sys,tempfile,unittest
from unittest.mock import patch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for folder in ('targets/skyrim-se','kits/materials','kits/core','kits/blackwood'):
    if (ROOT/folder).is_dir():sys.path.append(str(ROOT/folder))
import export
from uvpack import area2,pack_uv

def chart(mirror):
    rows=[]
    for side in (1,-1):
        xy=np.array([[0.,0.],[.25,0.],[.25,.25],[0.,.25]])
        uv=xy.copy()
        if not mirror:uv[:,0]*=side
        quad=np.column_stack([xy[:,0]*side,xy[:,1],np.zeros(4),np.tile([0.,0.,1.],(4,1)),uv+.125])
        rows.extend(quad[[0,1,2,2,3,0]][::side])
    return np.asarray(rows,dtype='<f4')

class TestMirror(unittest.TestCase):
    def test_seam_both_directions(self):
        for mirror in (True,False):
            for spin in range(4):
                rows=chart(mirror)
                for _ in range(spin):
                    rows[:,6:]=rows[:,[7,6]]*[-1.,1.]
                rows[:,7]=1.-rows[:,7]
                uv=rows[:,6:].reshape(-1,3,2)
                pack_uv(uv,'Mirror')
                keyed=export.wedge_key(rows)
                # No per-corner split on continuous charts, two new vertices on the fold.
                vertices,where=np.unique(keyed,axis=0,return_inverse=True)
                self.assertEqual(len(vertices),8 if mirror else 6)
                np.testing.assert_equal(vertices[where.ravel(),:8],rows)
                flags=np.repeat(np.sign(area2(uv.astype('f2'))),3)
                for idx in range(len(vertices)):
                    self.assertEqual(len(set(flags[where.ravel()==idx])),1)

    @unittest.skipUnless(os.environ.get('NIF_WRITER'),'set NIF_WRITER for the compiled SSE check')
    def test_writer_frame_sign(self):
        import packcheck
        rows=chart(True)
        model={'pieces':{'Mirror':{'0':[['quarry',0,len(rows)]],'hulls':[]}}}
        with tempfile.TemporaryDirectory() as d,patch.object(export,'out',Path(d)), \
             patch.object(export,'model_data',return_value=model),patch.object(export,'source',return_value=rows), \
             patch.object(export,'writer',Path(os.environ['NIF_WRITER']).resolve()):
            result=export.bake('Mirror',np.ones(3),0)
            self.assertEqual(result[2:4],[8,4])
            v=packcheck.decode(Path(d)/(result[0]+'.nif'))[0]['quarry']
            n=v['normal']/127.5-1
            # SSE stores U in the three split bitangent components and V in tangent.
            u=np.column_stack([v['bx'],v['by']/127.5-1,v['bz']/127.5-1])
            t=v['tangent']/127.5-1
            sign=np.repeat(np.sign(area2(v['uv'].reshape(-1,3,2))),3)
            self.assertTrue(((np.cross(u,t)*n).sum(1)*sign>.97).all())

if __name__=='__main__':unittest.main()
