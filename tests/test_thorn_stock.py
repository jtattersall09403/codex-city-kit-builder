"""Stock sharing requires equality in the two packed cuts, sockets and collision."""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import sys
import unittest

from thorn_paths import WORKSHOP
sys.path[:0] = [str(folder) for folder in WORKSHOP]
from stock_count import fingerprint

class Stock(unittest.TestCase):
    def test_binary_identity(self):
        def store(data):return [BytesIO(data),BytesIO(data)]
        block=b'a'*96
        piece={'0':[['oak',0,3]],'1':[['oak',0,3]],'sockets':[],'hulls':[]}
        digest=fingerprint(piece,store(block))
        moved=deepcopy(piece)
        moved['1'][0][1]=96
        self.assertEqual(fingerprint(moved,store(block*2)),digest)
        self.assertNotEqual(fingerprint(moved,store(block+b'b'*96)),digest)
        for key,value in [('sockets',[['test',0,0,0,0]]),('hulls',[[1]]),('1',[['iron',0,3]])]:
            self.assertNotEqual(fingerprint({**piece,key:value},store(block)),digest)
        with self.assertRaises(ValueError):fingerprint(moved,store(block))

if __name__=='__main__':unittest.main()
