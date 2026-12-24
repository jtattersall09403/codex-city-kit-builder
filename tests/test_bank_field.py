"""Game-profile wear reduction on harbour paving and the bank coping."""
from pathlib import Path
import random
import sys
from unittest import TestCase,main
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','cities/gideon','targets/skyrim-argonia'):
    sys.path.insert(0,str(ROOT/folder))
from fabric import Fabric
import tidal


def bank(profile, lod, thin=True):
    f=Fabric('Bank',lod,profile=profile)
    def prior(fn):
        def original(*args,**kwargs):
            kwargs.pop('field',None)
            return fn(*args,**kwargs)
        return original
    if thin:
        tidal.bank(f)
    else:
        with patch.object(tidal,'flag',prior(tidal.flag)),patch.object(tidal,'riser',prior(tidal.riser)):
            tidal.bank(f)
    return f


def identity(f,material):
    return [(p.tobytes(),q.tobytes(),tuple(uv)) for p,q,uv in f.faces[material]]


class TestBankField(TestCase):
    def test_only_near_game_wearing_surfaces(self):
        for profile,lod in [('source',0),('game',0),('game',1)]:
            full=bank(profile,lod,False)
            trial=bank(profile,lod)
            self.assertEqual(full.hulls,trial.hulls)
            self.assertEqual(full.sockets,trial.sockets)
            self.assertEqual(full.r.getstate(),trial.r.getstate())
            self.assertEqual(set(full.faces),set(trial.faces))
            for key in full.faces:
                if profile=='game' and lod==0 and key in ('wet','worn','patina'):
                    # A game flag is lean by itself now: thinning its field may save nothing more, and never adds.
                    self.assertLessEqual(len(trial.faces[key]),len(full.faces[key]))
                    self.assertLess(len(trial.faces[key]),.6*len(bank('source',0).faces[key]))
                else:
                    self.assertTrue(identity(full,key)==identity(trial,key),key)

    def test_stations_hold_each_of_the_five_rings(self):
        actual=tidal._riser_stations
        checked=[]
        def check(run):
            trim=list(actual(run))
            ids=[run.index(item) for item in trim]
            self.assertEqual(ids[:2],[0,1])
            self.assertEqual(ids[-1],len(run)-1)
            for i,j in zip(ids,ids[1:]):
                self.assertLessEqual(j-i,4)
                for k in range(i+1,j):
                    line=np.array(run[i])+(np.array(run[j])-run[i])*(k-i)/(j-i)
                    self.assertLessEqual(np.linalg.norm(line-run[k],axis=1).max(),.001601)
            checked.append(len(run)-len(trim))
            return trim
        with patch.object(tidal,'_riser_stations',check):
            f=Fabric('Bank',profile='game')
            r=random.Random(31)
            for w,d in [(.68,.214),(.801,.66),(.68,.417)]:
                tidal.riser(f,'wet',0,0,0,w,d,.19,r,field=True)
        self.assertEqual(len(checked),12)
        self.assertGreater(sum(checked),20)


if __name__=='__main__':main()
