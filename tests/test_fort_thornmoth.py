"""The fort's committed records agree with each other: a room behind every outside door, and every room and yard furnished without a fault against today's table of pieces. The same two questions the rooms of Thorn answer in test_thorn_interior.py, asked of the fort's own files. Needs no game file."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
S = ROOT/'cities/fort-thornmoth'
sys.path.insert(0, str(ROOT/'kits/core'))
import numpy as np
from furnish import check, put

OURS = [S/'build', S/'interior']; KEPT = {}, []


def setUpModule():
    """Other places have a kit.py and a joinery.py too: ours are the ones meant here, and the others get theirs back."""
    names = {f.stem for d in OURS for f in d.glob('*.py')}; KEPT[1][:] = sys.path; sys.path[:0] = [str(d) for d in OURS]
    for k in [k for k in sys.modules if k in names]: KEPT[0][k] = sys.modules.pop(k)


def tearDownModule():
    for k in [k for k in sys.modules if k in {f.stem for d in OURS for f in d.glob('*.py')}]: del sys.modules[k]
    sys.modules.update(KEPT[0]); sys.path[:] = KEPT[1]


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


def test_no_rock_ends_in_the_air():
    """A face is drawn from one side: a crest or an end that stops over the ground is a hole to whoever comes from the hill."""
    import subprocess, sys
    code = '''
import sys, collections; sys.path.insert(0, ".")
import numpy as np
from kit import *
import bluff, hill, rockface, shapely as sh
p = Place(); bluff.place(p, hill.height, sh.box(0, 0, 1, 1))
for n, at, yaw, s, own in p.refs:
    if not n.startswith("Cliff"): continue
    T = np.concatenate([np.asarray(v[0]).reshape(-1, 3, 3) for v in p.pieces[n].merged().values()])+np.array(at); e = collections.Counter()
    for t in T.round(2).tolist():
        for i in range(3): e[frozenset((tuple(t[i]), tuple(t[(i+1) % 3])))] += 1
    m = np.array([[*np.mean([*k], 0), np.linalg.norm(np.subtract(*k))] for k, c in e.items() if c == 1 and len(k) == 2]); up = m[:, 2]-hill.height(m[:, 0], m[:, 1]) > .1
    line, brow = bluff.CLIFFS[n[5:]][:2]; s_, S, Q, _ = rockface._line(line, .5); j = np.argmin(((m[:, None, :2]-Q[None])**2).sum(2), 1); up &= m[:, 2] > np.interp(S, s_, bluff.FEET[n[5:]])[j]+1.          # its foot may hang behind the quay's masonry or in the water
    print(n, round(float(m[up, 3].sum()), 2))
'''
    r = subprocess.run([sys.executable, '-c', code], cwd=ROOT/'cities/fort-thornmoth/build', capture_output=True, text=True); assert r.returncode == 0, r.stderr
    open_ = {k: float(v) for k, v in (l.split() for l in r.stdout.splitlines() if l.startswith('Cliff'))}; assert len(open_) == 10 and not {k: v for k, v in open_.items() if v > 1.}, open_


def test_a_towers_room_is_solid_where_its_wall_is_drawn():
    """The walls lean in and their solids did not: on the wall walk a body went half a metre into the stone of each tower's room."""
    import crown
    for fn, k in ((crown.legion, 0), (crown.watch, 1), (crown.broken, 2), (crown.signal, 3)):
        m = fn(); T = np.concatenate([np.asarray(q[0], float).reshape(-1, 3, 3) for v in m.parts.values() for q in v]); z = T[:, :, 2]
        n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1)/2; c = crown.AT[k]
        low = (z.min(1) < crown.WALK+.2) & (z.max(1) > crown.WALK+.5) & (z.max(1) < crown.WALK+2.7) & (a > .2) & (np.abs(n[:, 2]) < .02*a*2)
        d = np.abs(T[low].mean(1)[:, :2]-c).max(1); seen = d[d < 2.4].min()          # the room's drawn wall, from the tower's middle
        for b in m.boxes:
            if abs(b[4]-1.) < 1e-6 and b[2]-b[5]/2 < crown.WALK+.01 and b[2]+b[5]/2 > crown.WALK+1:
                far = np.abs(np.array(b[:2])-c).max(); assert abs(far-.5-seen) < .12, (fn.__name__, round(far-.5, 2), round(seen, 2))


def test_the_old_stems_leave_the_wall_walk_open():
    """A stem on the parapet left 40 cm of the 1.2 m walk: whoever follows the wall round could not pass."""
    import crown, mending, hill
    from kit import SIDES, T
    R = mending.roots(lambda x, y: float(hill.height(x, y)))
    for k, side, *_ in mending.HOSTS:
        a, _, n, _ = SIDES[side]; P = np.concatenate([np.asarray(q[0], float).reshape(-1, 3) for kk, v in R[k].parts.items() if kk != 'leaf' for q in v])
        d = -(P[:, :2]-a[:2])@n; k_ = (P[:, 2] > crown.WALK+.3) & (P[:, 2] < crown.WALK+1.8) & (d < T+.1)
        assert not k_.any() or T+.12-d[k_].max() > 1., (k, round(d[k_].max(), 2))
