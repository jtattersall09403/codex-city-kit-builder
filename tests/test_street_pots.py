"""Every pot of Gideon's streets has its plant, standing in its earth, and no two share a spot."""
from pathlib import Path
import json,math,unittest
SITE=Path(__file__).resolve().parents[1]/'cities/gideon'
SOIL=dict(StreetPotRound=.40,StreetPotTall=.55,StreetTub=.34)


class Pots(unittest.TestCase):
    def test_pairs(self):
        rows=json.loads((SITE/'street-pots.json').read_text());plants=json.loads((SITE/'draft/plants.json').read_text())
        self.assertEqual(len(rows),len(plants))
        for (k,x,y,z,_),p in zip(rows,plants):
            self.assertEqual(p['fixture'],'ARGGid'+k)
            for a,b in zip(p['at'],(x*70-242503.7,y*70-450.6,(z+SOIL[k])*70)):self.assertAlmostEqual(a,b,delta=.7)
        for i,a in enumerate(rows):
            for b in rows[:i]:self.assertGreater(math.dist(a[1:3],b[1:3]),.8)


if __name__=='__main__':unittest.main()
