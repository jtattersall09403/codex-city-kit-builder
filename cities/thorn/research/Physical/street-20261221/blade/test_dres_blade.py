"""Bilateral survey of the actual packed cuts. Run from the workshop root."""
import json,sys,unittest,os
from pathlib import Path
import numpy as np
from unittest.mock import patch
root=Path.cwd()
for p in ('kits/core','kits/materials','kits/thornmarsh','targets/skyrim-se'):
    sys.path.append(str(root/p))
from fabric import Fabric
from dres_blade import build,WIDTHS
from uvpack import pack_uv,area2
from solids import exterior


def stations(tri,x,y):
    # Vertical intersections at a horizontal witness, including both windings.
    a,b,c=tri.transpose(1,0,2)
    u,v=b-a,c-a
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    take=np.flatnonzero(abs(det)>1e-12)
    dx=x-a[take,0]
    dy=y-a[take,1]
    p=(dx*v[take,1]-dy*v[take,0])/det[take]
    q=(u[take,0]*dy-u[take,1]*dx)/det[take]
    z=a[take,2]+u[take,2]*p+v[take,2]*q
    return np.sort(z[(p>=-1e-7)&(q>=-1e-7)&(p+q<=1.0000001)])


from sections import scan

def read(profile,width,level,canted):
    f=Fabric('BladeTest',level,profile=profile)
    build(f,width,canted=canted)
    mesh=f.pack(json.loads((root/'kits/materials/scales.json').read_bytes()))
    raw={k:v[:,:3].astype(float).reshape(-1,3,3) for k,v in mesh.items()}
    if not level:mesh=exterior(mesh)
    triangles={}
    ratio=[]
    for key,rows in mesh.items():
        if not np.isfinite(rows).all():raise ValueError(key)
        tri=rows[:,:3].astype(float).reshape(-1,3,3)
        triangles[key]=tri
        xyz=tri[:,1:]-tri[:,:1]
        area=np.linalg.norm(np.cross(xyz[:,0],xyz[:,1]),axis=1)
        if np.any(area<=1e-12):raise ValueError((key,'degenerate'))
        uv=rows[:,6:8].reshape(-1,3,2).copy()
        uv[:,:,1]=1-uv[:,:,1]
        sign=area2(uv)
        pack_uv(uv,key)
        ratio.extend(area2(uv.astype('f2'))/sign)
    tri=np.concatenate(list(triangles.values()))
    # Every single triangle and every collision box must miss the 1.46 × 2.08
    # entrance prism. Its depth is deliberately unbounded.
    def touches(p):
        return int(np.sum((p[:,:,0].min(1)<.73)&(p[:,:,0].max(1)>-.73)&(p[:,:,2].min(1)<2.08)&(p[:,:,2].max(1)>0)))
    corners=np.indices((2,2,2)).reshape(3,-1).T-.5
    boxes=np.array([h[:3]+(corners*h[3:6])@np.array(h[6:]).reshape(3,3).T for h in f.hulls])
    seats=[]
    reveals=[]
    # Independently probe the actual box sections on the native rear plane.
    misses=[0,0]
    lower,upper=boxes.min(1),boxes.max(1)
    for x in np.linspace(-32/70,32/70,17):
        valid=(lower[:,0]<=x)&(upper[:,0]>=x)&(lower[:,1]<=.345)&(upper[:,1]>=.345)&(lower[:,2]>1.)
        if not valid.any(): misses[0]+=1
        elif lower[valid,2].min()<=2.10: raise ValueError('low head')
    for z in np.linspace(.1,2.09,15):
        valid=(lower[:,2]<=z)&(upper[:,2]>=z)&(lower[:,1]<=.345)&(upper[:,1]>=.345)
        if not ((valid&(lower[:,0]>.744)).any() and (valid&(upper[:,0]<-.744)).any()): misses[1]+=1
    for side in (-1,1):
        lower_x=side*(1.29 if width==3.2 else 1.44)
        upper_x=next(sock[1] for sock in f.sockets if sock[0]=='blade-seat' and sock[1]*side>0)
        vent=side*(1.482 if width==3.2 else 1.79)
        for z in (2.95,3.11,3.31,3.43):
            hits=stations(triangles['amber'][:,:,[0,2,1]],vent,z)
            cover=stations(triangles['dresochre'][:,:,[0,2,1]],vent,z)
            if not len(hits) or len(cover) and hits.min()>=cover.min():raise ValueError(('blocked vent',vent,z,hits,cover))
            reveals.append(hits.min())
        for dx in (-.037,.0,.037):
            for y in (-.075,-.125,-.167):
                foot=stations(raw['basalt'],lower_x+dx,y)
                bottom=stations(raw['fired'],lower_x+dx,y)
                top=stations(raw['fired'],upper_x+dx,y)
                oak=stations(raw['oak'],upper_x+dx,y)
                if not all(map(len,(foot,bottom,top,oak))):raise ValueError(('seat',lower_x,upper_x,dx,y,foot,bottom,top,oak))
                for x,z in ((lower_x,.55),(upper_x,3.81)):
                    front=stations(triangles['fired'][:,:,[0,2,1]],x+dx,z)
                    if not len(front) or front.min()>-.18:raise ValueError(('broken skin',x,z,front))
                seats.append([foot.max()-bottom.min(),top.max()-oak.min()])
    sections=scan(mesh,width/2)
    return dict(profile=profile,width=width,canted=canted,level=level,shapes=len(mesh),
                rearMisses=misses,vent=[min(reveals),max(reveals)],**sections,
                boxes=len(f.hulls),sockets=f.sockets,low=tri.min((0,1)).tolist(),high=tri.max((0,1)).tolist(),
                blocked=[touches(tri),touches(boxes)],minBedMm=(np.min(seats,0)*1000).tolist(),
                maxBedMm=(np.max(seats,0)*1000).tolist(),halfAreaRatio=[float(min(ratio)),float(max(ratio))])


class BladeTest(unittest.TestCase):
    def test_transformed_guide(self):
        # The party restraint must work inside a rotated assembly and leave
        # stock beyond the module untouched. Supply a 3 mm test displacement.
        f=Fabric('BladePose')
        with f.at(2.5,-7.4,.3,.82):
            build(f)
            local=np.array([[2.,.1,1.8],[-2.,.2,3.7],[.33,.1,4.],[2.7,.1,3.8]])
            before=local@f.R.T+f.org
            rows=before+.003
            f.normal_guides[-1]('oak',before,rows)
            actual=(rows-f.org)@f.R
            np.testing.assert_allclose(actual[:2,0],local[:2,0],atol=1e-6)
            self.assertAlmostEqual(actual[2,2],4.)
            np.testing.assert_array_equal(rows[3],before[3]+.003)

    def test_bounds(self):
        for dims in [(2.5,4.),(4.,2.),(3.2,5.)]:
            with self.assertRaises(ValueError):build(Fabric('bad'),*dims)

    @patch.dict(os.environ,MASTER='',SURFACE_DETAIL='assembly',KEEP_BURIED='1')
    def test_cuts(self):
        for width in WIDTHS:
            for canted in (False,True):
              for profile in ('game','source'):
                for level in (0,1):
                    with self.subTest(width=width,canted=canted,profile=profile,level=level):
                        r=read(profile,width,level,canted)
                        print(json.dumps(r),flush=True)
                        self.assertEqual(r['blocked'],[0,0])
                        self.assertLessEqual(max(abs(r['low'][0]),r['high'][0]),width/2+.00001)
                        self.assertLessEqual(r['high'][2],4.00001)
                        self.assertGreater(min(r['minBedMm']),.5)
                        self.assertLess(max(r['maxBedMm']),24)
                        self.assertGreater(r['halfAreaRatio'][0],0)
                        self.assertEqual(r['boxes'],23)
                        self.assertEqual(r['rearMisses'],[0,0])
                        self.assertGreater(r['vent'][0],.10)
                        self.assertLess(r['maxProjection'],.85)
                        self.assertGreater(r['bootGapHigh']-r['bootGapLow'],.03)
                        self.assertGreater(min(z['frontBreakDeg'] for z in r['sections']),45)
                        self.assertGreater(r['upperCant'],.10 if canted else .035)
                        self.assertEqual([s[0] for s in r['sockets']],['blade-seat','blade-seat','load'])
                        if profile=='game':
                            self.assertLessEqual(r['triangles'],900 if level else 2000)
                            self.assertLessEqual(r['shapes'],6)


if __name__=='__main__':unittest.main()
