"""Regression coverage for a clipped flag and a protected penetration."""
from collections import Counter
import unittest
import numpy as np
import shapely as sh
from pathlib import Path
import sys
for part in ("review","kits/core","kits/blackwood","kits/materials","cities/gideon","targets/skyrim-se"):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric
from stock_trace import TracedFabric
from twyllbek import flag_shell


def old(f,p,top):
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
        pts=list(sh.orient_polygons(tri).exterior.coords)[:-1]
        f.loft('patina',[[(x,y,z) for x,y in pts]for z in (-.127,top)])
        a,b,c,d=tri.bounds
        f.hit((a+c)/2,(b+d)/2,top-.095,c-a,d-b,.19)


def check(p,lod=0):
    source=Fabric('walk',lod)
    result=TracedFabric('walk',lod)
    old(source,p,.029)
    flag_shell(result,'patina',p,.029)
    assert source.hulls==result.hulls
    assert source.sockets==result.sockets
    def caps(f):
        return Counter(tuple(map(tuple,a))for a,q,uv in f.faces['patina']if len(a)==3)
    assert caps(source)==caps(result)
    edges=Counter()
    volume=0.
    top=0.
    for a,q,uv in result.faces['patina']:
        for u,v in zip(a,np.roll(a,-1,axis=0)):
            edges[tuple(u),tuple(v)]+=1
        for j in range(2,len(a)):
            u,v,w=a[0],a[j-1],a[j]
            volume+=u@np.cross(v,w)/6
            if min(u[2],v[2],w[2])==.029:
                top+=np.cross(v-u,w-u)[2]/2
        if len(a)==4:
            assert p.boundary.covers(sh.LineString(a[:2,:2]))
    assert all(edges[v,u]==n==1 for (u,v),n in edges.items())
    assert abs(volume-.156*p.area)<1e-9
    assert abs(top-p.area)<1e-9
    report=result.finish()
    assert len(report['rows'])==1 and report['rows'][0]['operator']=='scribed flag'
    return len(result.faces['patina']),len(source.faces['patina'])


class FlagShell(unittest.TestCase):
    def test_concave(self):
        for lod in (0,1):
            for p in [sh.Polygon([(0,0),(1,0),(1,.3),(.6,.3),(.59,.301),(.56,1),(0,1)]),
                      sh.Polygon([(0,0),(0,1),(.55,1),(.55,.4),(1,.4),(1,0)])]:
                result,old_count=check(p,lod)
                self.assertLess(result,old_count)

    def test_hole(self):
        check(sh.box(0,0,2,2)-sh.box(.4,.6,1.1,1.5))

    def test_actual_joint_gaps(self):
        f=TracedFabric('walk')
        for dx in (0,1.009):
            with f.at(dx,0,0):
                flag_shell(f,'patina',sh.Polygon([(0,0),(1,0),(1,.25),(.8,.25),(.8,.7),(0,.7)]),.04)
        x=np.concatenate([a[:,0]for a,q,u in f.faces['patina']])
        self.assertFalse(np.any((x>1)&(x<1.009)))
        self.assertEqual(f.finish()['rows'][0]['occurrences'],2)


if __name__=='__main__':unittest.main()
