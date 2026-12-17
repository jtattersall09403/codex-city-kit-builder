import unittest, json, sys, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for p in ['kits/core','cities/gideon','kits/blackwood','targets/skyrim-argonia']:
    sys.path.insert(0,str(root/p))
from compose import compile_plan
from collections import Counter
class Plans(unittest.TestCase):
    def test_row(self):
        plan=json.loads((root/'examples/trades.json').read_text())
        parts=compile_plan(plan)
        covers=[r[1:] for r in parts if r[0].startswith('Soaker')]
        apertures=[r[1:] for r in parts if r[0].startswith('Dormer')]
        self.assertEqual(len(apertures),2)
        self.assertEqual(covers,apertures)
        self.assertEqual(len(parts)-len(covers),94)
        # Recreate fittings with an empty registry as when reading a disk plan.
        import compose, roofing
        from unittest.mock import patch
        with patch.dict(roofing.variants,clear=True):
            selected=[r for r in parts if r[0].startswith('Soaker')]
            self.assertEqual(set(compose.variants(selected,{})),{r[0] for r in selected})
        c=Counter(r[0] for r in parts)
        self.assertEqual([c[k] for k in ['Party','Firebreak2','Pan2','Leaf','Casement']],[4,4,9,3,1])
        self.assertEqual(parts,compile_plan(plan))
        plan['site'][0]['parameters']['depth']=0
        with self.assertRaises(ValueError):compile_plan(plan)
    def test_turn(self):
        job={'id':'lamp','piece':'WallLamp','pose':[2,0,3,10]}
        plan={'site':[dict(id='corner',use='set',pose=[4,6,0,90])],'definitions':{'set':[job]}}
        p=compile_plan(plan)[0]
        for x,y in zip(p[1:5],[4,8,3,math.radians(100)]):self.assertAlmostEqual(x,y)
    def test_interaction(self):
        with self.assertRaises(ValueError):compile_plan({'site':[dict(id='s',piece='Strongbox',scale=[2,1,1])]})
    def test_loop(self):
        use=dict(id='a',use='b')
        with self.assertRaises(ValueError):compile_plan({'site':[use],'definitions':{'b':[use]}})
    def test_skills(self):
        for name in ['build-with-gideon','derive-architecture-kit']:
            d=root/'skills'/name
            self.assertTrue((d/'SKILL.md').read_text().startswith('---\nname: '+name+'\n'))
            self.assertEqual((d/'scripts/grid-pairs.sh').read_bytes(),(root/'review/grid-pairs.sh').read_bytes())
    def test_sign(self):
        import heraldry
        def sign(service_id,board='shield'):
            return compile_plan(dict(site=[dict(id='corner',recipe='sign',pose=[-3,1,2,311],parameters=dict(service_id=service_id,board=board))]))
        self.assertEqual(len(set(heraldry.service.values())),20)
        self.assertEqual(len(heraldry.service),sum(len(s.split()) for s in heraldry.groups.values()))
        for name,part in heraldry.boards.items():
            for code,mark in heraldry.service.items():
                a,b=sign(code,name)
                self.assertEqual(a[1:],b[1:])
                self.assertEqual([a[0],b[0]],[part,'Mark'+mark])
        for k in heraldry.silent:self.assertFalse(sign(k))
        with self.assertRaises(ValueError):sign('unrecognised')
        with self.assertRaises(ValueError):sign('shrine','unrecognised')
