"""Solids read from what is drawn: a notch that nobody drew is never filled. And a place's own furniture as rows of the table. No city's data."""
import sys,tempfile,unittest
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import collide,mesh,walked

def grid(f,x0,y0,x1,y1,step=.1):
    """A closed rock over the plan: its top f(x, y), its foot at -1, its sides."""
    X,Y=np.arange(x0,x1+1e-6,step),np.arange(y0,y1+1e-6,step);T=[]
    q=lambda a,b,c,d:T.extend([[a,b,c],[a,c,d]])
    for a,b in zip(X,X[1:]):
        for c,d in zip(Y,Y[1:]):
            h=f((a+b)/2,(c+d)/2);q((a,c,h),(b,c,h),(b,d,h),(a,d,h));q((a,d,-1),(b,d,-1),(b,c,-1),(a,c,-1))
            for (p,r),(dx,dy) in ((((a,c),(b,c)),(0,-1)),(((b,c),(b,d)),(1,0)),(((b,d),(a,d)),(0,1)),(((a,d),(a,c)),(-1,0))):
                u,v=(a+b)/2+dx*step,(c+d)/2+dy*step;o=f(u,v) if x0<u<x1 and y0<v<y1 else -1
                if o<h:q((*p,o),(*r,o),(*r,h),(*p,h))
    return np.array(T,float)
FLAT=lambda x,y:np.zeros(np.shape(x))

class TestColumns(unittest.TestCase):
    def solid(self,T):
        m=mesh.Mesh();n=collide.columns(m,T,FLAT);S=collide.surface(m.boxes,m.hulls);return n,np.concatenate(S)
    def top(self,S,x,y):
        d,_=walked._drop(walked._scene(S.astype('f4')),np.array([[x,y,9.]],'f4'),1e4);return 9-float(d[0])
    def test_a_whole_rock_is_a_few_large_blocks(self):
        n,S=self.solid(grid(lambda x,y:2.,0,0,3.2,2.4));self.assertEqual(n,12);self.assertAlmostEqual(self.top(S,1.3,1.1),2.,2)
    def test_a_notch_inside_a_square_is_left_open(self):
        """Coldbrine's older shaft: .2 square metres of clear air that the solid had filled .7 m over the ground."""
        notch=lambda x,y:.0 if 1.7<x<2.3 and .9<y<1.5 else 2.
        n,S=self.solid(grid(notch,0,0,3.2,2.4));self.assertLess(self.top(S,2.,1.2),.3);self.assertGreater(self.top(S,.4,.4),1.9);self.assertLess(n,60)

class TestOwn(unittest.TestCase):
    def test_a_made_piece_becomes_a_row_that_is_never_smaller_than_its_model(self):
        from furnish import own
        m=mesh.Mesh();m.quad('wood',(-1,-.3,.9),(1,-.3,.9),(1,.3,.9),(-1,.3,.9));m.quad('wood',(-1,-.3,0),(1,-.3,0),(1,-.3,.9),(-1,-.3,.9))
        r=own.row(m,form='x:Bench',kind='table',suits='Dunmer',like='bench',made='nothing held')
        self.assertEqual(r['size'],[2.,.6,.9]);self.assertEqual(r['use'][0]['stand'],[0.,-.66]);self.assertEqual(r['layers'][-1]['z'],[.6,.9])
        o=np.array(r['layers'][-1]['outlines'][0]);self.assertLessEqual(o[:,0].min(),-1.);self.assertGreaterEqual(o[:,1].max(),.3)

class TestCutGround(unittest.TestCase):
    def test_the_ground_as_the_place_cut_it_is_the_one_walked(self):
        import json
        from unittest import mock
        from lite import cost
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);(d/'Data/meshes').mkdir(parents=True);(d/'refs.jsonl').write_text('')
            x=np.arange(0,701,70.);z=np.zeros((11,11));z[5,5]=-140
            np.savez(d/'LAND.npz',x=x,y=x,z=z);(d/'heights.json').write_text(json.dumps(dict(x0=0,y0=0,step=1,z=np.zeros((11,11)).tolist())))
            with mock.patch.object(cost,'export',return_value=(None,[('gone',(0,0,0),0,1)],None,[],None)):rows=walked.exported(d)[0]
            g=next(r for r in rows if r['name']=='the ground');self.assertAlmostEqual(float(np.asarray(g['solid'])[...,2].min()),-2.,3)

if __name__=='__main__':unittest.main()
