"""NEAR renders keep the master cut only for pieces placed near a requested lens or target."""
from pathlib import Path
import math,sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'viewer'))
import near_cut

def stream(boxes):
    # One far group per piece: two vertices at opposite plan corners, eight floats a row, 32 bytes a row.
    rows=[];pieces={}
    for k,(lo,hi) in boxes.items():
        if lo is None:pieces[k]={'1':[]};continue
        pieces[k]={'1':[['m',len(rows)*32,2]]}
        rows+=[[*lo,0,0,0,0,0,0],[*hi,0,0,0,0,0,0]]
    return np.array(rows,'f'),pieces

class Near(unittest.TestCase):
    def test_scaled_and_rotated_footprint(self):
        far,pieces=stream({'Wall':((-1,-.5),(1,.5)),'Post':((-.1,-.1),(.1,.1)),'Lamp':(None,None)})
        # The wall is scaled twice along its length and turned a quarter: its footprint is x -0.5..0.5, y 8..12.
        layout=[['Wall',0,10,0,math.pi/2,'g',2,1,1],['Post',30,0,0,0,'g',1,1,1],['Lamp',90,90,0,0,'g',1,1,1]]
        eye=np.array([[3.,10.],[3.4,40.]])
        self.assertEqual(near_cut.near_pieces(layout,pieces,far,eye,3.),{'Wall','Lamp'})
        self.assertEqual(near_cut.near_pieces(layout,pieces,far,eye,2.4),{'Lamp'})
        # The target counts as much as the lens, and the unscaled length would fall short.
        self.assertEqual(near_cut.near_pieces(layout,pieces,far,[[0.,15.],[30.,2.5]],2.5),{'Lamp','Post'})
        self.assertIn('Wall',near_cut.near_pieces(layout,pieces,far,[[0.,13.9],[99.,99.]],2.))

    def test_one_near_placement_keeps_the_piece(self):
        far,pieces=stream({'Post':((-.1,-.1),(.1,.1))})
        layout=[['Post',100,0,0,0,'a',1,1,1],['Post',0,0,0,0,'b',1,1,1]]
        self.assertEqual(near_cut.near_pieces(layout,pieces,far,[[1.,0.],[1.,0.]],1.),{'Post'})

if __name__=='__main__':unittest.main()
