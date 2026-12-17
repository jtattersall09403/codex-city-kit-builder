from pathlib import Path
import sys,unittest
import numpy as np
root=Path(__file__).resolve().parents[1]
for folder in ('review','kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(root/folder))
import stock_risk as risk

def face(z=0):
    return np.float32([[-2,-2,z,0,0,1,0,0],[2,-2,z,0,0,1,1,0],[0,2,z,0,0,1,.5,1]])

class Risk(unittest.TestCase):
    def test_contact_and_card(self):
        owner=np.array([0,1],dtype='i')
        groups={'oak':(np.vstack((face(),face(.06))),owner)}
        rows=risk.trace(groups,2)
        self.assertEqual([r[:4] for r in rows if r[1]==0],[[0,0,0,1],[1,0,1,1]])
        open_face=next(r for r in rows if r[:3]==[1,0,1])
        self.assertEqual(open_face[5:8],['oak',1,-1])
        self.assertGreater(open_face[-1][-1],.20)
        paired={'oak':(face(),owner[:1]),'leafcards':(face(.06),owner[1:])}
        rows=risk.trace(paired,2)
        self.assertEqual([r[:4] for r in rows if r[1]==0],[[0,0,1,1],[1,0,2,1]])
    def test_degenerate_and_flat_counts(self):
        blank=face()
        blank[2]=blank[1]
        groups={'oak':(np.vstack((face(),face(),face(),blank)),np.array([0,1,2,3]))}
        rows=risk.trace(groups,4)
        self.assertEqual(sum(r[3] for r in rows if r[1]==3),3)
        self.assertEqual(sum(r[3] for r in rows if r[1]==4),1)
        self.assertEqual(sum(r[3] for r in rows if r[1]==0),3)
        self.assertEqual(sum(r[3] for r in rows if r[1]==1),3)
    def test_small_mesh(self):
        self.assertEqual(risk.trace({'clay':(face()*.001,np.array([0]))},1),[])
        self.assertEqual(risk.trace({},0),[])
