"""A shop return and arcade can vary without changing their usable connections."""
from pathlib import Path
import sys, unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/blackwood'):
    sys.path.append(str(ROOT/path))
from fabric import Fabric,frame
from returns import wing,seals
import streets, civic, promenade, fittings

def assemble(angle=0., passage=False, levels=2, **kwargs):
    ends=np.array([(0,0),(0,5.3),(11.5,0),(11.8,5.3)])@frame(angle)[:2,:2].T
    rows=[]
    def place(key,x=0,y=0,z=0,a=0,sx=1,sy=1,sz=1):
        rows.append((key,x,y,z,a,sx,sy,sz))
    wing(place,ends,levels,passage,'ochre',registry={},**kwargs)
    return rows

class Frontage(unittest.TestCase):
    def test_closed_part_seals_toward_open_neighbours(self):
        # Four parts of an unseen wing: open, closed, closed, open.
        flags=[True,False,False,True]
        self.assertEqual([seals(flags,i) for i in range(4)],[(False,False),(True,False),(False,True),(False,False)])
        self.assertEqual(seals([False],0),(False,False))
    def test_shop(self):
        for a in (-1.23,0.,2.47):
            before=assemble(a)
            after=assemble(a,shades=[1,2],folds=[0,3])
            self.assertEqual([r for r in before if r[0]!='Shade'],
                             [r for r in after if r[0] not in ('ShutterFold','Shade')])
            self.assertEqual(len(after),len(before)+2)
            for rows,k,sites,offset,height in (
                (before,'Shade',[1,3],0,3.306),(after,'Shade',[1,2],-.015,3.226),
                (after,'ShutterFold',[0,3],.126,4.021)):
                xyz=[r[1:4] for r in rows if r[0]==k]
                want=[frame(a)@[(i+.5)*11.5/4,offset,height] for i in sites]
                np.testing.assert_allclose(xyz,want,atol=1e-8)
        self.assertFalse(any(r[0]=='Shade' for r in assemble(shades=[])))

    def test_arcade(self):
        original=assemble(passage=True)
        revised=assemble(passage=True,face='plaster',ivy=[1])
        self.assertEqual(len(revised),len(original)+1)
        self.assertEqual(sum(r[0]=='PassageArch' for r in revised),8)
        self.assertEqual(sum(r[0].startswith('plasterlight') for r in revised),4)
        self.assertEqual(original,[(k.replace('plaster','ochre'),*data)
                                   for k,*data in revised if k!='Ivy'])
        np.testing.assert_allclose(next(r[1:4] for r in revised if r[0]=='Ivy'),
                                   [5.75,-.245,6.654])

    def test_sealed_bend(self):
        import shapely as sh
        for a,levels,seal in ((.83,2,(False,True)),(-1.9,3,(True,True))):
            ends=np.array([(0,0),(-1.1,5.9),(9.2,1.4),(9.6,6.4)])@frame(a)[:2,:2].T
            built={}
            for mode in ((False,False),seal):
                lib={}
                wing(lambda *row:None,ends,levels,False,'ochre',registry=lib,seal=mode)
                (key,make),=[(k,v) for k,v in lib.items() if k.startswith('Saddle')]
                f=Fabric(key,0);make(f);built[mode]=key,f
            self.assertNotEqual(built[(False,False)][0],built[seal][0])
            walls=built[seal][1].hulls[len(built[(False,False)][1].hulls):]
            self.assertEqual(len(walls),sum(seal))
            inside=sh.Polygon(ends[[0,2,3,1]]).buffer(.002)
            # A skew cut may bury an inner corner in the front or rear wall, never beyond it.
            fabric=inside.buffer(.38)
            for (x,y,z,w,d,h,*R),(u,v) in zip(walls,[e for e,on in zip((ends[:2],ends[2:]),seal) if on]):
                R=np.array(R).reshape(3,3)
                self.assertAlmostEqual(w,np.linalg.norm(v-u));self.assertAlmostEqual(h,3.4*levels+.36)
                corners=[np.array([x,y])+R[:2,:2]@[sx*w/2,sy*d/2] for sx in (-1,1) for sy in (-1,1)]
                self.assertTrue(all(fabric.covers(sh.Point(c)) for c in corners))
                self.assertTrue(inside.covers(sh.Point(x,y)))
                self.assertAlmostEqual(z-h/2,-.36)
            # Visible masonry never leaves the plot except for the plinth projection into the passage.
            new=[q for m in ('brick','splash') for q,_,_ in built[seal][1].faces[m][len(built[(False,False)][1].faces[m]):]]
            self.assertTrue(new)
            self.assertTrue(all(inside.buffer(.045).covers(sh.Point(*c[:2])) for q in new for c in q))
        with self.assertRaises(ValueError):assemble(passage=True,seal=(True,False))

    def test_skewed_end_closes_blind_bay(self):
        # The far end wall leans back across the last frontage bay, leaving under 1.66 m behind it.
        import shapely as sh
        from returns import throat
        for a in (.4,-2.6):
            ends=np.array([(0,0),(0,4.8),(9.6,0),(4.4,4.8)])@frame(a)[:2,:2].T
            rows=[]
            wing(lambda k,*v:rows.append((k,*v)),ends,1,True,'plaster',registry={})
            ground=[(r[0],np.array(r[1:3])) for r in rows if r[0] in ('PassageArch','bricksolid')]
            self.assertEqual([k for k,_ in ground],['PassageArch','PassageArch','bricksolid','PassageArch'])
            poly=sh.Polygon(ends[[0,2,3,1]])
            for k,(x,y) in ground[:3]:
                depth=throat(ends[[0,2,3,1]],np.array([x,y]),a)
                self.assertEqual(k=='PassageArch',depth>=1.66,(k,depth))
                self.assertTrue(poly.buffer(.01).covers(sh.Point(x,y)))

    def test_actual_connections(self):
        lib={}
        streets.library(lib)
        for lod in (0,1):
            for suffix in ('','B'):
                old=Fabric('ochrelight'+suffix,lod)
                new=Fabric('plasterlight'+suffix,lod)
                lib['ochrelight'+suffix](old)
                lib['plasterlight'+suffix](new)
                self.assertEqual(old.hulls,new.hulls)
                self.assertEqual(old.sockets,new.sockets)
                self.assertEqual(sum(s[0]=='light' for s in new.sockets),1)
                def panes(f):
                    return np.vstack([p for p,_,_ in f.faces['quarry']])
                np.testing.assert_allclose(panes(old),panes(new),atol=.001)
            for key,build in [('Ivy',civic.planted),('ShutterFold',promenade.shutter),
                              ('Shade',fittings.hood)]:
                f=Fabric(key,lod)
                build(f)
                self.assertFalse(f.hulls,key)
                self.assertEqual(f.sockets,[["wall",0.,0.,0.,0.]] if key=="Shade" else [],key)
                if key=='Shade':
                    z=min(p[:,2].min() for p,_,_ in f.faces['madder'])
                    self.assertGreater(3.226+.87*z,2.54)

    def test_rejects_wrong_bays(self):
        for bad in (dict(shades=[1],passage=True),dict(shades=[0]),dict(ivy=[3]),
                    dict(folds=[1],levels=1),dict(folds=[1],face='plaster'),
                    dict(folds=[0,0]),dict(ivy=[-1]),dict(shades=[4]),dict(shades=[True]),
                    dict(face='unknown')):
            with self.subTest(bad=bad),self.assertRaises(ValueError):assemble(**bad)

if __name__=='__main__':
    unittest.main()
