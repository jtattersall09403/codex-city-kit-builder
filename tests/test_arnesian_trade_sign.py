"""Socket and lamp fit without maps, a writer or any native asset."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
for folder in ('kits/core','kits/materials','kits/blackwood','kits/thornmarsh','kits/arnesian','review'):
    sys.path.append(str(ROOT/folder))
from fabric import Fabric
from clearance import triangles
from trade_sign import Carrier, receiver, oil_lamp

STUDY=ROOT/'cities/tsonac/workshop/trade-sign'
META=json.loads((ROOT/'kits/materials/scales.json').read_text())
NATIVE=json.loads((STUDY/'native.json').read_text())
ARM=NATIVE['arm']


def fixture():
    width,length,height=np.diff(ARM['beamTestBounds'],axis=0)[0]*ARM['beam'][1]/70
    diameter,_,depth=np.diff(ARM['discBounds'],axis=0)[0]*ARM['discScale']/70
    return Carrier(length,width,height,diameter,depth,.039)


class TradeSign(unittest.TestCase):
    def test_scale_and_swing(self):
        c=fixture()
        self.assertAlmostEqual(c.length,1.217142857)
        self.assertAlmostEqual(c.diameter,.801542857)
        self.assertAlmostEqual(c.centre[1]-c.diameter/2,c.root-c.length+.02)
        self.assertAlmostEqual(c.centre[2]+c.diameter/2,-c.height-.12)
        self.assertAlmostEqual(c.low(0),c.centre[2]-c.diameter/2)
        for angle in range(16):
            self.assertEqual(c.low(angle),c.low(-angle))
            self.assertGreater(3.06+c.low(angle),135/70)
        self.assertLess(2.9+c.low(0),135/70)
        for angle in (float('inf'),-31,32):
            with self.assertRaises(ValueError):
                c.low(angle)

    def test_invalid_receiver(self):
        for key in vars(fixture()):
            for value in (np.nan,0,2):
                with self.assertRaises(ValueError):
                    Carrier(**(vars(fixture())|{key:value}))
        f=Fabric('InvalidSign')
        with self.assertRaises(TypeError):
            receiver(f,None)
        self.assertFalse(f.faces or f.hulls or f.sockets)

    def test_return_and_second_seat(self):
        for c in (fixture(),Carrier(1.211,.179,.14,.805,.102,.045)):
            for level in (0,1):
                f=Fabric('ReedSocket',lod=level,profile='game')
                with f.at(1,2,3,np.pi/2):
                    receiver(f,c)
                data=np.concatenate(list(f.pack(META).values()))
                self.assertTrue(np.isfinite(data).all())
                self.assertEqual(len(f.hulls),1)
                self.assertEqual(sum(s[0]=='peg' for s in f.sockets),4)
                tags={name:p for name,*p in f.sockets}
                self.assertNotIn('light',tags)
                np.testing.assert_allclose(tags['beam_top'],[1-c.root,2,3,np.pi/2])
                np.testing.assert_allclose(tags['disc_axis'],[1-c.centre[1],2,3+c.centre[2],np.pi/2])
                self.assertLess(len(data)//3,(750,185)[level])
                if level:
                    self.assertEqual(f.sockets,first.sockets)
                    self.assertEqual(f.hulls,first.hulls)
                first=f

    def test_emitter_and_clear_verge(self):
        for level in (0,1):
            f=Fabric('ReedLamp',lod=level,profile='game')
            oil_lamp(f)
            self.assertEqual(len(f.hulls),5)
            self.assertEqual(sum(s[0]=='peg' for s in f.sockets),3)
            self.assertEqual([s for s in f.sockets if s[0]=='light'],[['light',0,-.422,-.46,0]])
            parts=f.pack(META)
            self.assertEqual(set(parts),{'iron','bronze','amber'})
            v=np.concatenate(list(parts.values()))
            self.assertTrue(np.isfinite(v).all())
            self.assertLess(len(v)//3,(2800,600)[level])
            mesh=v[:,:3].reshape(-1,3,3)+[.297,0,2.84]
            self.assertGreater(mesh[:,:,2].min(),135/70)
            for y in (-2.3,-1.17):
                crossing=triangles(mesh-[0,y,1.168],np.array([1.5,.9,1.167]))
                self.assertEqual(crossing.any(),y>-2)
            if level:
                self.assertEqual(f.sockets,first.sockets)
                self.assertEqual(f.hulls,first.hulls)
            first=f

    def test_disc_inventory(self):
        plan=json.loads((STUDY.parent.parent/'authority/programme.json').read_text())
        discs={r['host']:r['mark'] for r in plan['signs'] if r['mark'].startswith('ArgoniaSignDisc')}
        self.assertEqual(set(discs.values()),{r['edid'] for r in NATIVE['discs']})
        self.assertEqual({k for k,v in discs.items() if v.endswith('Trader')},{'CarversYard','LowerMarket'})
        self.assertEqual(discs['SapSeller'],'ArgoniaSignDiscSap')
        self.assertFalse(NATIVE['reedSapCandidate']['bind'])
        self.assertNotIn(plan['faction_banner']['edid'],discs.values())
        self.assertEqual(len(discs)*(ARM['discCount']+sum(ARM[k][2] for k in ('beam','ties','chime'))),36)


if __name__=='__main__':
    unittest.main()
