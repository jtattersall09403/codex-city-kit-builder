"""Mutation tests for the current unbound design inventory; no game write."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import check

DOC = check.read(check.HERE / 'native-inventory.json')


def ref(d, id):
    return next(r for r in d['references'] if r['id']==id)


class Inventory(unittest.TestCase):
    def test_actual_register(self):
        counts=check.check(DOC)
        self.assertEqual(counts['serviceRows'],27)
        self.assertEqual(counts['obligationRows'],159)
        self.assertEqual(counts['storyAndServiceRows'],61)
        self.assertEqual(counts['portalHosts'],53)
        self.assertEqual(counts['measuredFixedSupports'],2)
        self.assertEqual(counts['nativeBindings'],0)
        self.assertEqual(counts['runtimeVerified'],0)

    def test_refuse_corrupted_registers(self):
        edits={
            'reward multiplied': lambda d: ref(d,'thorn.ulvarys-gold')['known']['contents'].update({'Skyrim.esm:00000F':800}),
            'invented chest lock':lambda d:ref(d,'thorn.ulvarys-letters')['known'].update(containerLock='Expert'),
            'missing letter disclosure':lambda d:ref(d,'thorn.ulvarys-letters')['known']['disclosures'].pop(),
            'owner changed':lambda d:ref(d,'thorn.ulvarys-gold').update(ownerAuthority='unowned'),
            'wrong door schedule':lambda d:ref(d,'thorn.ulvarys-door')['known'].update(lockSchedule={'day':'open','night':'Master'}),
            'missing service':lambda d:d['services'].pop(),
            'wrong site':lambda d:ref(d,'fort.guest-bunk').update(site='thorn'),
            'one harvest missing':lambda d:next(s for s in d['services'] if s['place_id']=='thorn' and s['seq']==20)['requirements'].pop(),
            'unproved form':lambda d:ref(d,'thorn.ulvarys-gold')['binding'].update(base='Skyrim.esm:00000F'),
            'native state fabricated':lambda d:ref(d,'thorn.ulvarys-gold')['binding'].update(status='verified'),
            'duplicate role': lambda d:d['references'].append(d['references'][0]),
            'native law incorrectly has inventory chest':lambda d:d['siteRules']['thorn'].update(noPlayerInventoryChest=False),
            'guest resident overlap':lambda d:next(s for s in d['services'] if s['place_id']=='fort-thornmoth' and s['seq']==4)['requirements'].append('fort.watch-bunk.1'),
            'contraband invented count':lambda d:ref(d,'fort.confiscated-goods')['known'].update(exactCounts={'moon sugar':33}),
            'missing actual portal host':lambda d:d['portals'].pop(),
            'altered actual support pose':lambda d:d['measuredFixedSurfaces'][0]['poseTrial'].__setitem__(0,0),
            'stale historical hint':lambda d:d['historicalInspectionHints'][0].update(role='never authored'),
            'missing authority source':lambda d:d['authoritySources'].pop('countingHouse'),
            'unproved engine test':lambda d:ref(d,'thorn.ulvarys-gold').update(runtime='verified'),
            'missing common requirements':lambda d:d['requiredCommonFields'].pop(),
        }
        for label,edit in edits.items():
            with self.subTest(label=label):
                d=copy.deepcopy(DOC);edit(d)
                with self.assertRaises((ValueError,KeyError),msg=label):
                    check.check(d)

    def test_service_source_exact(self):
        # A synthetic file carrying the documented service rows at their
        # pinned line numbers tests line and value checks. Real authority
        # coverage is additionally checked using --game in the evidence run.
        lines=[json.dumps({'place_id':'unrelated'})]*1400
        for row in DOC['services']:
            n=int(row['authority'].split('#L')[1])
            lines[n-1]=json.dumps({k:row[k] for k in
                                  ('place_id','seq','give_kind_id','detail','count')})
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'newworld/story/data/db/place_give.jsonl'
            p.parent.mkdir(parents=True)
            p.write_text('\n'.join(lines)+'\n')
            self.assertTrue(check.check(DOC,game=root)['gameServiceRowsCompared'])
            x=json.loads(lines[1311]);x['detail']='unapproved service detail'
            lines[1311]=json.dumps(x);p.write_text('\n'.join(lines)+'\n')
            with self.assertRaisesRegex(ValueError,'game source changed'):
                check.check(DOC,game=root)


if __name__=='__main__':
    unittest.main()
