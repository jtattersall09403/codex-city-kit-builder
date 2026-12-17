"""A tall, clear sign is still wrong when its seat misses the structure."""
from pathlib import Path
import sys, tempfile, json
import unittest
import math
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for path in ['kits/core','kits/blackwood','review']:
    sys.path.append(str(ROOT/path))
from signfit import measure, rotation
from fabric import Fabric
from fittings import blade_arm

class SignBearings(unittest.TestCase):
    def trial(self,delta,angle=0.0):
        with tempfile.TemporaryDirectory() as folder:
            folder=Path(folder)
            f=Fabric('GuildBoard')
            blade_arm(f)
            tri=np.array([[-.17,delta, .058],[ .17,delta, .058],[ .17,delta,-.058],
                          [-.17,delta, .058],[ .17,delta,-.058],[-.17,delta,-.058]])
            points=np.zeros((6,8),dtype='<f4')
            points[:,:3]=tri@rotation(angle).T
            points.tofile(folder/'city0.bin')
            at=[10,34,8,angle,'Shop',1,1,1]
            plank=[10,34,8,0,'Shop',1,1,1]
            city={'pieces':{'GuildBoard':{'0':[],'sockets':f.sockets},'MarkSail':{'0':[]},
                            'Fascia':{'0':[['oak',0,6]]}},
                  'layout':[['GuildBoard',*at],['MarkSail',*at],['Fascia',*plank]]}
            (folder/'city.json').write_text(json.dumps(city))
            return measure(folder)[0]

    def test_rotated_bearing(self):
        for angle in [0,math.pi/2,.378,-2.25]:
            row=self.trial(.002,angle)
            self.assertTrue(row['ok'])
            self.assertEqual(4,row['bolts'])
            self.assertEqual([2.]*19,row['faceOffsetsMM'])

    def test_reject_bracket_buried_or_detached(self):
        for gap in [-.171,.089,.6]:
            self.assertFalse(self.trial(gap)['ok'])

    def test_fascia_changes_with_roof_and_post(self):
        from fittings import frontage
        for n,roof,timber,x,depth,height in [
            (1,'hip',False,1.187,.612,3.254),
            (1,'pitch',False,1.187,.645,3.254),
            (1,'pan',False,1.187,.4505,3.297),
            (2,'pan',True,.951,.2115,3.327),
            (3,'hip',False,1.187,.2115,3.327),
        ]:
            with self.subTest(n=n,roof=roof,timber=timber):
                out=[]
                frontage(lambda *p:out.append(p),3,2,n,service='weaver',
                         roof_type=roof,timber_face=timber,waste=False)
                self.assertEqual(2,len(out))
                self.assertEqual(out[0][1:],out[1][1:])
                self.assertEqual('MarkShuttle',out[1][0])
                np.testing.assert_allclose(out[0][1:],[x,-3.2-depth,height,0])
