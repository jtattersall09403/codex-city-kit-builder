"""Run directly or through discovery from the city checkout."""
from pathlib import Path
import runpy
import unittest

audit = runpy.run_path(str(Path(__file__).with_name('check.py')))
load, check = audit['load'], audit['check']


class AuthorityTest(unittest.TestCase):
    def setUp(self):
        self.p = load('programme.json')
        self.f = load('furnishing.json')
        self.d = load('../blocks/district.json')

    def run_audit(self):
        return check(self.p, self.f, self.d)

    def test_matches_district(self):
        result = self.run_audit()
        self.assertEqual((result['hosts'],result['services'],result['promises']), (59,19,32))
        self.assertEqual(result['bound'],0)

    def test_changed_inputs(self):
        for label, mutate in [
            ('faction at gate', lambda: self.p['faction_banner'].update(host='WestWay')),
            ('unapproved bind', lambda: self.p['faction_banner'].update(bind=True)),
            ('sign swap', lambda: self.p['signs'][3].update(host='Quay')),
            ('duplicate promise', lambda: self.p['promises'].append(self.p['promises'][0])),
            ('missing room', lambda: self.d['plots'].pop('QuarryBunks')),
            ('lost stage', lambda: self.p['stages'].pop()),
            ('lost trade', lambda: self.p['services'].pop(10)),
            ('bad fare', lambda: self.p['routes'][0].update(fare=99)),
            ('copied Hist', lambda: self.p['vegetation'][0].update(supplier='kit')),
            ('unverified completion', lambda: self.p['services'][2].update(status='done')),
            ('swap workbench', lambda: self.f['assets']['armour'].update(keyword='CraftingCookpot')),
            ('missing anvil', lambda: self.f['requests'][0].update(seq=[3])),
            ('static sleep prop', lambda: self.f['assets']['bed'].update(type='STAT')),
            ('renter replaces keeper', lambda: self.f.update(requests=[
                r for r in self.f['requests'] if r['id']!='sleep-QuayHouse'])),
        ]:
            with self.subTest(label=label):
                self.setUp()
                mutate()
                with self.assertRaises(ValueError):
                    self.run_audit()


if __name__ == '__main__':
    unittest.main()
