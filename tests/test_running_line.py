"""Game hoist cost, seating and continuous-yarn contract. No atlas required."""
import math
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch
from collections import Counter
import numpy as np
for part in ('review','kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.append(str(Path(__file__).resolve().parents[1]/part))
from fabric import Fabric,turn_sides
import cranelift as crane
from stock_trace import TracedFabric


def closed(faces):
    paths=[]
    for p,uv,_ in faces:
        paths.extend((tuple(a),tuple(b)) for a,b in zip(p,np.roll(p,-1,axis=0)))
    edges=Counter(paths)
    return all(count==1 and edges[b,a]==1 for (a,b),count in edges.items())


class RunningLine(TestCase):
    def test_circumference_opt_in(self):
        stem=[(0,.112),(.064,.112)]
        count=turn_sides(stem,.0024)
        self.assertLessEqual(.112*(1-math.cos(math.pi/count)),.0024)
        f=TracedFabric('Pin')
        f.profile='game'
        f.turn('bronze',0,0,stem,game_error=.0024)
        desc=f.finish()['rows'][0]['profile']
        self.assertEqual(desc['sides'],count)
        self.assertEqual(desc['radialError'],2.4)
        with self.assertRaises(ValueError):
            turn_sides(stem,.1)

    def test_hoist(self):
        load=crane.lead
        calls=[]
        def capture(f,path,diameter,material='cord',caps=False,**kw):
            if material!='cord':return
            part=Fabric('Line',profile='game')
            load(part,path,diameter,material,caps,**kw)
            calls.append(part.faces['cord'])
        f=Fabric('Davit',profile='game')
        with patch.object(crane,'lead',capture):crane.davit(f)
        self.assertEqual(len(calls),7)
        self.assertLess(sum(len(p)-2 for faces in calls for p,_,_ in faces),9200)
        for faces in calls:self.assertTrue(closed(faces))
        caps=[p for p,_,_ in calls[0] if len(p)>4]
        self.assertEqual(len(caps),2)
        self.assertLess(max(np.linalg.norm(caps[0][:,1:]-(.341,1.597),axis=1)),.264)
        self.assertLess(max(np.linalg.norm(caps[1][:,1:]-(-4.65+.223,6.80232-.702),axis=1)),.049)
        for q in calls[1:]:
            self.assertTrue(all(len(p)==4 for p,_,_ in q))
            # Exactly whole map repeats around the closed horizontal path.
            span=(q[-1][1][-1,1]-q[0][1][0,1])/.471
            self.assertAlmostEqual(span,round(span))
        self.assertEqual(len({faces[0][1][0,1] for faces in calls[1:]}),6)

    def test_extreme_reaches(self):
        for reach,drop in [(4.25,5.11),(5.35,3.21)]:
            f=Fabric('Davit',profile='game')
            crane.davit(f,reach,drop)
            self.assertEqual(f.sockets[0][:4],['hook',0,-reach,drop-.855])
            self.assertEqual(f.sockets[1][:4],['crank',1.162,.341,2.003])
            self.assertLess(sum(len(p)-2 for p,_,_ in f.faces['cord']),11000)

    def test_pin_seats(self):
        part=Fabric('Bearing',profile='game')
        crane.pin(part,0,0,.049,.246,cheek=.196)
        extents=np.abs(np.concatenate([v[:,0] for v,_,_ in part.faces['bronze']]))
        shaft=max(abs(x) for v,_,_ in part.faces['iron'] for x in v[:,0])
        self.assertAlmostEqual(.196-extents.min(),.005)
        self.assertAlmostEqual(shaft-extents.min(),.013)
