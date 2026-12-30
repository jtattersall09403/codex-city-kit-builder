"""The wall walk goes through every tower of the wall: in at one side, out at the other, up to the top and over the gates."""
import os,sys,unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
root=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','cities/gideon','kits/materials'):
    if str(root/folder) not in sys.path:sys.path.append(str(root/folder))
import base_stock,towerwalk
from fabric import Fabric
KEYS=('BelvedereWalkSS','BastionWalkSS','BelvedereWalkSG','BelvedereWalkGS','BelvedereWalkNG','BelvedereWalkGN','BastionWalkNS','BelvedereWalkGO')

def solid(key):
    f=Fabric(key,0,profile='game');towerwalk.fitted(key)(f);base_stock.fit_defences(key,f);return np.asarray(f.hulls,float).reshape(-1,15)
def inside(h,p):
    d=np.einsum('nji,nj->ni',h[:,6:].reshape(-1,3,3),np.asarray(p,float)-h[:,:3]);return (np.abs(d)<h[:,3:6]/2-1e-6).all(1).any()
def floor(h,x,y,z):
    return any(inside(h,(x,y,t)) for t in np.arange(z-.3,z+.02,.02))

@patch.dict(os.environ,{'KIT_PROFILE':'game','SURFACE_DETAIL':'assembly'})
class WallWalk(unittest.TestCase):
    def clear(self,h,x,y,z,what):
        for t in (.45,1.,1.6,1.8):self.assertFalse(inside(h,(x,y,z+t)),(what,x,y,z+t))
        self.assertTrue(floor(h,x,y,z),(what,x,y,z))
    def test_doors_stair_and_gate(self):
        T=towerwalk
        for key in KEYS:
            with self.subTest(key):
                h=solid(key);_,left,right=T.split(key);w=T.Walk(left,right)
                for side,s in ((left,-1),(right,1)):
                    if side in 'SO':
                        m=sum(T.DOOR[side])/2
                        for x in (2.9,2.5,2.1,1.7):self.clear(h,s*x,m,T.FLOOR,'side door')
                    elif side=='N':
                        m=s*sum(T.DOOR['N'])/2
                        for y in (2.9,2.5,2.1,1.7):self.clear(h,m,y,T.FLOOR,'town door')
                    elif side=='G':
                        for x in (1.9,2.4,2.8):self.clear(h,s*x,0,T.TOP,'gate')
                turn=-1 if w.turn else 1;flip=-turn if w.flip else turn
                for k in range(1,11):self.clear(h,flip*(T.FOOT-T.RUN*(k-.5)),turn*(T.MID+T.EDGE)/2,T.FLOOR+T.RISE*k,'first flight')
                for k in range(12,22):self.clear(h,flip*(T.TURN+T.RUN*(k-11.5)),turn*(T.MID-T.IN)/2,T.FLOOR+T.RISE*k,'second flight')
    def test_places(self):
        """Doors follow the way each length of wall meets its tower; a tower alone is left as it is."""
        rows=[['Belvedere',0,0,0,0,'Curtain',1,1,1],['Belvedere',50,0,0,0,'Curtain',1,1,1],
              ['Curtain',-5.365,0,0,0,'Curtain',1,1,1],['Curtain',5.365*np.cos(.7),5.365*np.sin(.7),0,.7,'Curtain',1,1,1]];lib={}
        towerwalk.install(lib,rows);self.assertEqual([r[0] for r in rows[:2]],['BelvedereWalkSN','Belvedere']);self.assertEqual(len(rows),4)
if __name__=='__main__':unittest.main()
