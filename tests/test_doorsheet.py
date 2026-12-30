"""A door's woods and metals on one sheet: the same faces in the same place, each inside its own strip."""
import json,os,sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
root=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    if str(root/folder) not in sys.path:sys.path.append(str(root/folder))
import doorsheet

def quad(x,y,z,w,h,u,v):
    """Two triangles of a packed model: place, turn, picture."""
    p=np.array([[x,y,z],[x+w,y,z],[x+w,y,z+h],[x,y,z+h]],'f4');t=np.array([[u,v],[u+w,v],[u+w,v+h],[u,v+h]],'f4')
    return np.column_stack((p,np.tile([0,-1,0],(4,1)),t))[[0,1,2,0,2,3]].astype('f4')
class DoorSheet(unittest.TestCase):
    def test_one_shape_same_faces(self):
        meta=dict(oak=[.91,24,.8],iron=[1.,40,.5],bronze=[1.,40,.5],endgrain=[.368,24,.8],cedar=[.91,24,.8],shadow=[1.,24,.5],quarry=[1.62,40,.4])
        out=dict(oak=quad(0,0,0,.2,2.3,.1,.2),iron=quad(.3,0,1,.1,.2,.3,.1),quarry=quad(1,0,1,.4,.4,0,0))
        new=doorsheet.join({k:v.copy() for k,v in out.items()},meta)
        self.assertEqual(set(new),{'doorsheet','quarry'});np.testing.assert_array_equal(new['quarry'],out['quarry'])
        def area(rows):
            t=np.concatenate(rows).reshape(-1,3,8)[:,:,:3].astype(float);return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2
        self.assertAlmostEqual(area([new['doorsheet']]),area([out['oak'],out['iron']]),places=5)
        t=new['doorsheet'];self.assertTrue(((t[:,6]>0)&(t[:,6]<1)).all());np.testing.assert_allclose(t[:,3:6],np.tile([0,-1,0],(len(t),1)),atol=1e-6)
    def test_small_things_of_any_piece(self):
        meta=dict(oak=[.91,24,.8],iron=[1.,40,.5],shadow=[1.,24,.5])
        out=dict(oak=quad(0,0,0,.2,2.3,.1,.2),iron=quad(0,0,1,.7,.9,.3,.1),shadow=quad(0,0,3,1.,2.,.3,.1));new=doorsheet.small({k:v.copy() for k,v in out.items()},meta)
        self.assertEqual(set(new),{'oak','doorsheet'});np.testing.assert_array_equal(new['oak'],out['oak'])
        t=new['doorsheet'].reshape(-1,3,8).astype(float);area=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1).sum()/2;self.assertAlmostEqual(area,.63+2.,places=4)
        at=doorsheet.places()
        for m,k in (('iron',t[:,0,2]<2),('shadow',t[:,0,2]>=2)):
            a,w=at[m];self.assertGreaterEqual(t[k][:,:,6].min(),a-1e-6);self.assertLessEqual(t[k][:,:,6].max(),a+w+1e-6)
    def test_faces_that_hang_together_stay_together(self):
        # A knob's face: a fan round one point. On the sheet it is still one round picture.
        a=np.linspace(0,2*np.pi,9);rim=np.column_stack((np.cos(a),np.sin(a)))*.03;rows=[]
        for i in range(8):
            for x,y in ((0,0),rim[i],rim[i+1]):rows.append([x,0,y,0,-1,0,x+.4,y+.7])
        for m in ('bronze','iron'):
            t=doorsheet.join({m:np.array(rows,'f4')},{m:[1.,40,.5]})['doorsheet'].reshape(-1,3,8);self.assertLess(np.ptp(t[:,0,6:8],axis=0).max(),1e-5)
if __name__=='__main__':unittest.main()
