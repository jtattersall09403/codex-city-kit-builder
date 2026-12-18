from pathlib import Path
import unittest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "review"))
from roof_access import shortlist
from math import pi

bounds={'Hip3x2':[[-5.48,-3.87,-.29],[5.48,3.87,3.14]]}
zone=('terrain',[(-40,-40),(40,-40),(40,40),(-40,40)],1.)
a=['Hip3x2',1,0,8.,0,'High',1,1,1]
b=['Hip3x2',-19,10,9.,pi/2,'Second',1,1,1]
low=['Hip3x2',-19,10,4.4,pi/2,'Low',1,1,1]
gallery=['Casement',-19,4.7,5.6,.1,'Neighbour',1,1,1]

class Policy(unittest.TestCase):
    def test_every_use(self):
        for poses in ([a,b],[b,a]):
            self.assertEqual(shortlist(poses,bounds,[zone],reviewed=True)['selected'],['Hip3x2'])
        for poses in ([a,low],[low,a],[a,b,gallery],[gallery,b,a]):
            self.assertFalse(shortlist(poses,bounds,[zone],reviewed=True)['selected'])
        trial=shortlist([a,b,gallery],bounds,[zone],reviewed=True)
        self.assertEqual([r['status'] for r in trial['instances']['Hip3x2']],['eligible','player gallery'])

        low_deck=[*gallery[:3],0,*gallery[4:]]
        self.assertFalse(shortlist([a,b,low_deck],bounds,[zone],reviewed=True)['selected'])

    def test_fail_closed(self):
        self.assertFalse(shortlist([a],bounds,[zone])['selected'])
        self.assertFalse(shortlist([a],bounds,[zone],profile='source',reviewed=True)['selected'])
        self.assertFalse(shortlist([a],{},[zone],reviewed=True)['selected'])
        self.assertFalse(shortlist([a],bounds,[],reviewed=True)['selected'])
        with self.assertRaises(ValueError):
            shortlist([a],bounds,[zone],reviewed='yes')
        with self.assertRaises(ValueError):
            shortlist([a],bounds,[zone],distance=3)
        with self.assertRaises(ValueError):
            shortlist([[*a[:-1],0]],bounds,[zone],reviewed=True)

    def test_graded_and_scaled(self):
        # High footpath beside the eastern edge only after rotating the long span.
        raised=('walk',[(-10.4,8),(-9.9,8),(-9.9,11),(-10.4,11)],5)
        turn=[*b[:4],0,*b[5:]]
        self.assertFalse(shortlist([turn],bounds,[zone,raised],reviewed=True)['selected'])
        self.assertTrue(shortlist([b],bounds,[zone,raised],reviewed=True)['selected'])
        self.assertFalse(shortlist([[*b[:7],1.4,1]],bounds,[zone,raised],reviewed=True)['selected'])
        a2=[*a[:3],7.12,*a[4:]]
        self.assertFalse(shortlist([a2],bounds,[zone],reviewed=True)['selected'])
        crop=('partial',[(-10,-10),(10,-10),(10,10),(-10,10)],1)
        self.assertFalse(shortlist([a],bounds,[crop],reviewed=True)['selected'])

if __name__=='__main__':unittest.main()
