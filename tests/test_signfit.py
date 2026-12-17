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
            (2,'pan',True,.951,.209,3.327),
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

    def test_worked_oak_support_in_both_hands(self):
        """The nominal box misses local recesses in the finished timber."""
        from fittings import frontage
        from streets import bay
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text())
        cuts=[('source',0,'site'),('source',0,'edge'),('source',0,'master'),
              ('game',0,'site'),('source',1,'site'),('game',1,'site')]
        for profile,lod,detail in cuts:
            with self.subTest(profile=profile,lod=lod,detail=detail), tempfile.TemporaryDirectory() as folder:
                folder=Path(folder)
                wall=Fabric('plasterentry',lod,profile=profile)
                bay(wall,'plaster','entry')
                board=Fabric('GuildBoard',lod,profile=profile)
                blade_arm(board)
                parts=[]
                with (folder/f'city{lod}.bin').open('wb') as stream:
                    for material,vertices in wall.pack(meta,detail=detail).items():
                        parts.append([material,stream.tell(),len(vertices)])
                        vertices.tofile(stream)
                # The probe reads the actual bolt sockets and excludes both sign meshes.
                pieces={'plasterentry':{str(lod):parts},
                        'GuildBoard':{str(lod):[],'sockets':board.sockets},'MarkShuttle':{str(lod):[]}}
                for side in (-1,1):
                    layout=[['plasterentry',0,-3.2,0,0,'Shop',1,1,1]]
                    def place(key,x,y,z,a=0):
                        layout.append([key,x,y,z,a,'Shop',1,1,1])
                    frontage(place,3,2,2,'weaver',side,board='bound',timber_face=True,waste=False)
                    (folder/'city.json').write_text(json.dumps(dict(layout=layout,pieces=pieces)))
                    row,=measure(folder,lod)
                    self.assertTrue(row['ok'],(side,row))
