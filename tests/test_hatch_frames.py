"""The hatch handle cannot serve as its own frame."""
import sys,unittest
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se'):
    sys.path.append(str(ROOT/folder))

import site_export,boats
from fabric import Fabric


class HatchFrames(unittest.TestCase):
    def test_hull(self):
        lib={}
        boats.register_parts(lib)
        for k,x,y,z in [('Coaster',1.417,-.964,1.397), ('Lighter',1.93,0,.923)]:
            f=Fabric(k,1,profile='game')
            lib[k](f)
            layout=[[k,0,0,0,0,'boat',1,1,1],['Hatch',x,y,z,0,'boat',1,1,1]]
            pieces={k:dict(sockets=f.sockets),'Hatch':dict(sockets=[['trap',0,0,.222,0]])}
            _,refs,sockets=site_export.placement_data(dict(layout=layout,pieces=pieces),'trial',np.zeros(3))
            site_export.check_frames(dict(refs=refs,sockets=sockets))
            fixture=next(s for s in sockets if s['id']==refs[1]['frame'])
            self.assertEqual(fixture['owner'],refs[0]['id'])

    def test_traps(self):
        lid=dict(id='L',type='DOOR',section='tower',piece='Hatch',position=[10,12,22],yaw=0,address='tower/trap.1')
        host=dict(id='C',type='STAT',section='tower')
        def check(roles):
            sockets=[dict(id=str(i),label=tag,owner=k,position=[10,12,22],yaw=0) for i,(tag,k)in enumerate(roles)]
            site_export.check_frames(dict(refs=[host,lid],sockets=sockets))
        for tag in ('trap','load'):
            check([(tag,'C'),('trap','L')])
            self.assertEqual(lid['frame'],'0')
        for roles in [[('trap','L')],[('trap','C'),('load','C')],[('exit','C')]]:
            with self.assertRaisesRegex(ValueError,'missing frame'):
                check(roles)
        host['section']='other'
        with self.assertRaisesRegex(ValueError,'missing frame'):
            check([('trap','C')])


if __name__=='__main__':
    unittest.main()
