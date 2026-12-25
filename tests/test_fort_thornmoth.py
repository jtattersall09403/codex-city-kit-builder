"""The fort's committed records agree with each other: a room behind every outside door, and every room and yard furnished without a fault against today's table of pieces. The same two questions the rooms of Thorn answer in test_thorn_interior.py, asked of the fort's own files. Needs no game file."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT/'cities/fort-thornmoth'
sys.path[:0] = [str(ROOT/'kits/core'), str(S/'build'), str(S/'interior')]
import numpy as np
from furnish import check, put

read = lambda n: json.loads((S/n).read_text())
B = read('buildings.json')['buildings']
ROOMS = sorted(p.parent.name for p in (S/'draft/rooms').glob('*/room.json'))
YARDS = sorted(p.parent.name for p in (S/'draft/outdoors').glob('*/room.json'))


def rooms():
    """Each room's shell as it is drawn, built here: the check reads the arches and the joinery from it, not from the plain solids."""
    import joinery, make
    joinery.table(); return {k: make.Laid(k).shell for k in ROOMS}


def yards():
    """What is drawn round each yard: the last build's where it is, else the fort is put together here."""
    f = {k: ROOT/'work/Thornmoth/outdoors'/k/'shell.npy' for k in YARDS}
    if not all(p.exists() for p in f.values()): import outdoors, scene; outdoors.shells(scene.assemble(shaded=False))
    return {k: np.load(p) for k, p in f.items()}


class Fort(unittest.TestCase):
    def test_every_outside_door_opens_on_one_room(self):
        want = Counter(d['id'] for b in B if b['player_can_enter'] for l in b['lots'] for d in l['doors'])
        inside = Counter(d['slot'] for d in read('draft/rooms/interactions.json') if d['kind'] == 'entry')
        outside = {d['slot']: d for d in read('draft/interactions.json') if d['kind'] == 'entry'}
        self.assertEqual(len(want), 9); self.assertEqual(want, inside); self.assertEqual(want, Counter(list(outside))); self.assertEqual({b['id'] for b in B}, set(ROOMS))
        n = read('draft/counts.json'); a, u = n['anchor'], n['units_per_metre']
        for b in B:
            for l in b['lots']:
                for d in l['doors']:          # the leaf hangs in the wall the record names
                    p = outside[d['id']]['pos']; self.assertLess(max(abs((p[i]-(a[i] if i < 2 else 0))/u-d['at'][i]) for i in range(3)), .3, d['id'])

    def test_every_room_is_furnished_without_a_fault(self):
        drawn = rooms()
        for k in ROOMS:
            d = S/'draft/rooms'/k; f = json.loads((d/'furnish.json').read_text()); self.assertEqual(f['table'], put.table()['digest'], k)
            self.assertEqual(check.check(json.loads((d/'room.json').read_text()), f, check.read_solids(d/'solids.json'), drawn=drawn[k])[0], [], k)

    def test_every_yard_is_furnished_without_a_fault(self):
        drawn = yards()
        for k in YARDS:
            d = S/'draft/outdoors'/k; f = json.loads((d/'furnish.json').read_text()); self.assertEqual(f['table'], put.table()['digest'], k)
            bad = [b for b in check.check(json.loads((d/'room.json').read_text()), f, check.read_solids(d/'solids.json'), drawn=drawn[k])[0] if not (b[0] == 'room' and any(w in b[1] for w in ('bare', 'blank', 'dark at night')))]          # asked of walls and ceilings
            self.assertEqual(bad, [], k)

    def test_each_room_and_yard_has_what_a_garrison_builds_in(self):
        """The owner's ruling of 25 December: no room or yard is passed as bare by its use."""
        has = {k: {r.get('piece') for r in read(f'draft/{w}/{k}/furnish.json')['things']} for w, K in (('rooms', ROOMS), ('outdoors', YARDS)) for k in K}
        for k in ROOMS: self.assertTrue(has[k] & {'fort hearth', 'fort narrow hearth'}, k)
        placed = {json.loads(v)['key'] for v in (S/'draft/refs.jsonl').read_text().splitlines() if v}; self.assertIn('ARGFtmWalkWorks', placed)          # the walk's shields and spears hang on its battlement: .75 m is no place for a rack
        for k in set(YARDS)-{'FortWalk'}: self.assertTrue(has[k] & {'weapon rack', 'shield stand', 'fort pike stand', 'fort oar rack'}, k)


if __name__ == '__main__':
    unittest.main()
