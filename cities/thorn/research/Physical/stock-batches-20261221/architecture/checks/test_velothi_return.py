"""Read back the actual game-profile entry and pool edge, including the narrower bay."""
from functools import partial
import unittest
import numpy as np
from test_factor_landing import streams, downcast
import headroom
from fabric import Fabric
from velothi_return import build


def proof():
    results={}
    for w,h in [(4.,4.),(3.4,3.8)]:
        label=f'{w:.1f}x{h:.1f}'
        meshes=streams(partial(build,width=w,height=h),key='VelothiReturn')
        results[label]=report={}
        for mode,tri in meshes.items():
            if not np.isfinite(tri).all():
                raise AssertionError('nonfinite '+mode)
            # Swept 32-unit radius on each line, extending above actor height.
            for x in (-.23,0.,.23):
                if headroom.test(tri,np.array([x,-2.1,0.]),np.array([x,.91,0.]),bottom=.012,top=2.1):
                    raise AssertionError((label,mode,'blocked route',x))
            # Horizontal casts against each jamb at 51 stations. Project the
            # cast direction onto the down axis used by the workshop probe.
            widths=[]
            for sign in (-1,1):
                ray_mesh=tri[:,:,[1,2,0]]*[1,1,-sign]
                rays=[[y,z,0.] for y in (.045,.15,.44) for z in np.linspace(.1,1.9,17)]
                widths.append(-downcast(ray_mesh,rays))
            span=sum(widths)
            if not np.allclose(span,1.6,rtol=0,atol=.013):
                raise AssertionError((label,mode,'jamb width',span))
            ceiling=[[x,y,-1.] for x in np.linspace(-.60,.60,21) for y in (.065,.135,.36,.445)]
            overhead=-downcast(tri*[1,1,-1],ceiling)
            if not np.isfinite(overhead).all() or min(overhead)<2.10:
                raise AssertionError((label,mode,'arch soffit',overhead))
            toes=[[sign*x,y,.12] for sign in (-1,1) for x in np.linspace(1.15,1.48,15)
                  for y in (-.53,-.37,-.18)]
            feet=-downcast(tri*[1,1,-1],toes)
            if not np.allclose(feet,0.,rtol=0,atol=.0001):
                raise AssertionError((label,mode,'toe bearing',feet))
            coping=[[2.65-r*np.cos(t),-.46-r*np.sin(t),.94]
                    for t in np.linspace(.18,1.545,47) for r in (1.18,1.24,1.30)]
            z=downcast(tri,coping)
            if not np.allclose(z,.58,rtol=0,atol=.012):
                raise AssertionError((label,mode,'coping',z))
            if len(tri)>{'near':2800,'mid':1500,'collision':240}[mode]:
                raise AssertionError((label,mode,'budget',len(tri)))
            report[mode]=dict(triangles=len(tri),widthM=[float(min(span)),float(max(span))],
                              minOverheadM=float(min(overhead)),maxBearingErrorM=float(max(abs(feet))),
                              copingM=[float(min(z)),float(max(z))])
    return results


class Return(unittest.TestCase):
    def test_physical(self):
        proof()

    def test_bad_dimensions(self):
        f=Fabric('VelothiReturn',0,profile='game')
        for w,h in ((3.,4.),(5.21,4.),(4.,3.7),(4.,4.9)):
            with self.assertRaises(ValueError):
                build(f,w,h)
        self.assertFalse(f.hulls or f.sockets or f.faces)


if __name__=='__main__':
    unittest.main()
