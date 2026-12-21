"""Read the actual coloured mid geometry of market gables and plinths."""
from functools import partial
import numpy as np
import unittest

from test_factor_back import Fabric,SCALES,cast
import house
import factor_landing


def meshes(key,fn):
    result=[]
    for lod in (0,1):
        f=Fabric(key,lod,profile='game')
        fn(f)
        parts=f.pack(SCALES)
        result.append({m:v[:,:3].reshape(-1,3,3) for m,v in parts.items()})
    return result


def material_hit(mesh,pts,direction):
    names=list(mesh)
    hits=np.asarray([cast(mesh[m],pts,direction) for m in names])
    i=hits.argmin(axis=0)
    depth=hits.min(axis=0)
    return np.asarray(names)[i],depth


class MarketLod(unittest.TestCase):
    def test_folded_gable_timber(self):
        for depth in (2,3):
            run=1.6*depth+.591
            h=house._rise(run,False)
            points=[]
            for y in np.arange(-run+.591,run-.591,.023):
                t=abs(y)/run
                top=.094+h*(1-t)*(1-.406*t)+.501*(1.56-.88)**2*(1-.34*t)
                for z in (.48,.85,1.25,1.65,2.05):
                    if z<top-.36:points.append([3,y,z])
            pts=np.asarray(points)
            values=[]
            for lod,mesh in enumerate(meshes('TmFold'+str(depth)+'Stop',
                        partial(house._roof,depth=depth,reed=False,end=True))):
                material,ray=material_hit(mesh,pts,[-1,0,0])
                self.assertTrue(np.isfinite(ray).all())
                values.append((material,ray))
                if lod:
                    self.assertLess(sum(len(t) for t in mesh.values()),2400)
            # Equal pitch and projection. A mid gable must keep the dark
            # longitudinal timber on the actual bearing face.
            near,mid=(v[0]=='oak' for v in values)
            self.assertGreater(near.mean(),.25)
            self.assertGreater(mid.mean(),.25)
            self.assertGreater((near&mid).sum()/max(1,near.sum()),.85)
            self.assertLess(abs(float(near.mean()-mid.mean())),.04)

    def test_plinth_course_material_and_footing(self):
        for depths,rise,x,guard in [((6.4,5.6,4.),1.6148,-4.8,False),
                                      ((4.,5.6,6.4),1.05,4.8,True)]:
            fn=partial(factor_landing.landing,depths=depths,rise=rise,stair_x=x,guard=guard)
            m=factor_landing.measures(depths,rise,2.1,x)
            lo,hi=m['bottom'],-.100
            n=int(np.ceil((hi-lo)/.29))
            course_h=(hi-lo)/n
            points=[]
            for i,d in enumerate(depths):
                for z in [lo+(i+.5)*course_h for i in range(n)]:
                    for u in np.linspace(.04,6.36,55):
                        points.append([-m['half']+6.4*i+u,d+1.,z])
            values=[]
            for lod,mesh in enumerate(meshes('FactorLanding',fn)):
                result=material_hit(mesh,np.asarray(points),[0,-1,0])
                values.append(result)
                self.assertTrue(np.isfinite(result[1]).all())
                self.assertLess(abs(result[1]-1.).max(),.02)
                if lod:
                    self.assertLess(sum(len(t) for t in mesh.values()),1000)
                    # Mid course cuts and mortar heads remain planar at
                    # seams despite downstream material relief. Test all
                    # rear courses across the added T-junctions.
                    seam=[]
                    for j,d in enumerate(depths):
                        for zz in [lo+(i+1)*course_h for i in range(n-1)]:
                            for u in np.linspace(.02,6.38,131):
                                seam.append([-m['half']+6.4*j+u,d+1.,zz])
                    kd=cast(np.concatenate((mesh['oldstone'],mesh['splash'])),np.asarray(seam),[0,-1,0])
                    self.assertTrue(np.isfinite(kd).all())
                    self.assertLess(abs(kd-1.).max(),2.e-5)
            near,mid=(v[0].reshape(3,n,55)=='splash' for v in values)
            # Long foundation faces must preserve the near splash-course
            # heights. Individual replacement blocks simplify at distance.
            self.assertTrue(np.array_equal(near.any(axis=2),mid.any(axis=2)))
            self.assertGreater((near&mid).sum()/max(1,near.sum()),.80)
            self.assertLess(abs(float(near.mean()-mid.mean())),.17)


if __name__=='__main__':
    unittest.main()
