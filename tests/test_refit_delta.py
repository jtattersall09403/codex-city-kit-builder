from pathlib import Path
from copy import deepcopy
import sys,unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import refit_delta

class TransferChanges(unittest.TestCase):
    def setUp(self):
        stats = dict(tri=400, shapes=3, coll=48)
        trial = dict(id=7, recipe='bridge', layoutHash='q', types={'STAT':3}, idsSHA256='a',
                     frames=[{'angle':0}], reserved=0, sockets=2, near=stats.copy(), far=stats.copy())
        model = dict(key='arch',hash='ab', scale=[1]*3, textures=['a.dds'],
                     vertices=780, bytes=9000, **stats)
        self.a = (dict(writer='x',refit='y',poses=[0]), {'7':trial}, {'far/arch':model})
        self.b = deepcopy(self.a)

    def test_hash_only(self):
        self.b[2]['far/arch'].update(hash='ac',textures=['b.dds'])
        comparison = refit_delta.compare(self.a,self.b)
        self.assertEqual(comparison['trialDeltas'],[])
        self.assertEqual(comparison['fileDeltas'][0]['texturesAdded'],['b.dds'])
        self.assertEqual(comparison['unchangedFiles'],0)

    def test_costs_separate(self):
        self.b[1]['7']['near']['shapes']=2
        self.b[1]['7']['far']['tri']=250
        result = refit_delta.compare(self.a,self.b)
        change = result['trialDeltas'][0]['delta']
        self.assertEqual(change['near'],dict(tri=0,shapes=-1,coll=0))
        self.assertEqual(change['far'],dict(tri=-150,shapes=0,coll=0))

    def test_moved_or_reassigned(self):
        for i,key in ((0,'writer'),(0,'poses'),(1,'layoutHash'),(1,'frames'),(1,'idsSHA256'),(2,'scale')):
            b=deepcopy(self.a)
            obj=b[0] if i==0 else b[1]['7'] if i==1 else b[2]['far/arch']
            obj[key]=None
            with self.assertRaises(ValueError):
                refit_delta.compare(self.a,b)
