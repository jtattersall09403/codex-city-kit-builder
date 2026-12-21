"""Side probes across timber load paths on the packed game gallery."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_thorn_walk_roof import parts
import high_gable
from fabric import Fabric


def stock(level, temple):
    name = 'TmSanctuaryGable' if temple else 'TmPetitionGable'
    f = Fabric(name, level, profile='game')
    high_gable._cover(f,high_gable.Cut(temple))
    path = Path(__file__).resolve().parents[1]/'kits/materials/scales.json'
    data = f.pack(json.loads(path.read_text()))
    return {k: v[:,:3].reshape(-1,3,3)+[0,0,6.8] for k,v in data.items()}, f.hulls


def scene(tri):
    s = EmbreeScene()
    mesh = TriangleMesh(s,np.ascontiguousarray(tri,dtype='f'))
    return s, mesh


def timber(data):
    return np.concatenate([data[k] for k in ('oak','endgrain')])


def probe(obj, xyz, axis, distance):
    start = xyz.copy()
    start[:,axis] -= distance
    rays = np.zeros(xyz.shape,dtype='f')
    rays[:,axis] = 1
    hit = obj[0].run(start.astype('f'),rays,output=1)
    return (hit['geomID']<0) | (hit['tfar']>distance*2)


def lap(upper,lower,x):
    # Measure the upper post foot independently from the top of the lower
    # assembly. Isolate timber so the roof tiles cannot mask a short joint.
    u,v = np.mgrid[-.06:.06:25j,-.05:.05:21j].reshape(2,-1)
    def distance(obj, z, sign):
        start = np.column_stack((x+u,v-1.721,np.full(len(u),z))).astype('f')
        rays = np.tile(np.array([[0,0,sign]],'f'),(len(u),1))
        hit = obj[0].run(start,rays,output=1)
        if np.any(hit['geomID']<0):
            raise AssertionError('missing post bearing')
        return hit['tfar']
    return 1.1-distance(scene(upper),2.,1)-distance(scene(lower),3.1,-1)


def strip(a,b,axis):
    line = np.array(b)-a
    n = int(np.ceil(np.linalg.norm(line)*1000))+1
    width = np.cross(line,np.eye(3)[axis])
    width /= np.linalg.norm(width)
    return (np.linspace(a,b,n)[:,None,:]+np.linspace(-.026,.026,7)[:,None]*width).reshape(-1,3)


class Gallery(unittest.TestCase):
    def test_contacts(self):
        for level in (0,1):
            walk = parts(False,level)
            porch = parts(True,level)
            for middle in (walk,porch):
                for side in (-1,1):
                    pair = scene(np.concatenate([timber(middle),timber(walk)+[side*3.2,0,0]]))
                    x,z = np.mgrid[1.585:1.615:121j,2.417:2.535:119j].reshape(2,-1)
                    p = np.column_stack([x*side,np.full(len(x),-1.727),z])
                    leaks = probe(pair,p,1,.213)
                    self.assertFalse(leaks.any(),(level,side,leaks.sum()))

            for temple in (True,False):
                high,hulls = stock(level,temple)
                upper = timber(high)
                span = 2.22 if temple else 3.78
                totals = {}
                laps = []
                for side in (-1,1):
                    x = side*(1.281 if temple else 1.919)
                    offset = 0 if temple else side*3.2
                    low = timber(porch if temple else walk)+[offset,0,0]
                    obj = scene(np.concatenate([low,upper]))
                    laps.extend(lap(upper,low,x))
                    def check(label,a,b,axis):
                        xyz = strip(a,b,axis)
                        misses = probe(obj,xyz,axis,.218)
                        totals[label] = totals.get(label,0)+len(xyz)
                        self.assertFalse(misses.any(),(level,temple,label,misses.sum(),xyz[misses][:3]))
                    check('post',(x,-1.721,.375),(x,-1.721,6.82),1)
                    check('tie',(0,-1.721,6.814),(side*(span-.038),-1.721,6.814),1)
                    check('knee',(x,-1.721,1.93),(x,-1.721,2.05),0)
                    check('lower',(x,-1.721,1.981),(x,-1.041,2.661),0)
                    check('purlin',(x,-2.083,2.47),(x,.006,2.922),0)
                    check('upper',(x,-1.721,5.266),(side*span*.91,-1.721,6.814),1)
                    check('return',(x,-1.721,6.517),(x,.006,6.924),0)
                    # The visible post and its hull must share the same
                    # gallery centre and carry into the tie, clear of traffic.
                    column, = [h for h in hulls if h[5]>4.55 and h[0]*side>0]
                    np.testing.assert_allclose(column[:2],[x,-1.721])
                    bottom = 6.8+column[2]-column[5]/2
                    self.assertTrue(2.39 < bottom < 2.45)
                print(level,temple,sum(totals.values()),len(laps),min(laps),max(laps))
                self.assertTrue(.10 < min(laps) and max(laps)<.32)


if __name__=='__main__':
    unittest.main()
