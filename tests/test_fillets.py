"""Bound contact angles and set the vertical drop below maximum crossfall."""
import sys
import json
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for path in ('kits/core','kits/materials','kits/blackwood','cities/gideon'):
    sys.path.insert(0,str(ROOT/path))
import ground_fittings
from fabric import Fabric

class Paving(unittest.TestCase):
    def test_contact(self):
        recipes={}
        specs=ground_fittings.register(recipes)
        meta=json.loads((ROOT/'kits/materials/scales.json').read_text()) if (ROOT/'kits/materials/scales.json').exists() else json.loads(Path('materials/index.json').read_text())
        for key,item in specs.items():
            if item['kind']=='guard':
                continue
            for level in (0,1):
                with self.subTest(key=key,level=level):
                    f=Fabric(key,level)
                    recipes[key](f)
                    mesh=f.pack(meta,detail='assembly')
                    self.assertNotIn("silt",mesh)
                    floor=-item['max_delta']
                    # The vertical closing face must stay underground.
                    skirt=mesh['earth'][:,:3].reshape(-1,3,3)
                    skirt=skirt[skirt[:,:,2].min(axis=1)<-.06]
                    self.assertGreater(len(skirt),0)
                    self.assertLess(skirt[:,:,2].max(),floor-.002)
                    if level:
                        continue
                    # Intersect the sediment banks with the full range of
                    # supported grades. A 60-degree bank is the upper bound.
                    for mat in ('damp','basalt'):
                        tri=mesh[mat][:,:3].reshape(-1,3,3)
                        contact=tri[(tri[:,:,2].max(axis=1)>=floor)&(tri[:,:,2].min(axis=1)<=0.)]
                        self.assertGreater(len(contact),0)
                        a,b,c=contact.transpose(1,0,2)
                        n=np.cross(b-a,c-a)
                        self.assertTrue((n[:,2]>.5*np.linalg.norm(n,axis=1)).all())

if __name__=='__main__':
    unittest.main()
