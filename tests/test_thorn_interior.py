"""The committed rooms of Thorn agree with the buildings outside: a room behind every door, each door once, inside the budgets, walked in its own collision. Needs no game file."""
import json, sys, unittest
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

S = Path(__file__).resolve().parents[1]/'cities/thorn'
read = lambda n: json.loads((S/n).read_text())
B = read('buildings.json')['buildings']; ROOMS = {p.stem: json.loads(p.read_text()) for p in (S/'rooms').glob('*.json')}; COST = read('interior/budgets.json')
MOTH = read('interior/fort.json'); FORT = {r for _, r in MOTH['inside']}          # the fort is not in buildings.json: this is its own session's record of its doors
PLACED = [json.loads(v) for v in (S/'draft/rooms/placements.jsonl').read_text().splitlines()]


def furnished(k):
    """The shared furnishing check on the committed files, in the room as it is drawn: the last export's shell where there is one, else built here."""
    sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import build, export, numpy as np; from furnish import check
    sh = export.OUT/k/'shell.npy'; tris = np.load(sh) if sh.exists() else export.shell(build.make(build.layout.cells()[k]))
    return k, check.check(ROOMS[k], read(f'rooms/furnish/{k}.json'), check.read_solids(S/f'rooms/solids/{k}.json'), drawn=tris)[0]


def loose(k):
    sys.path.insert(0, str(S/'interior')); import goods
    return k, goods.faults(k)


class ThornInterior(unittest.TestCase):
    def test_every_outside_door_opens_on_one_room(self):
        want = Counter(d['id'] for b in B if b['player_can_enter'] for l in b['lots'] for d in l['doors'])+Counter(set(MOTH['outside'])-set(MOTH['only_in_the_fort'])); D = read('draft/rooms/doors.json'); self.assertEqual(want, Counter(d['outside'] for d in D))
        self.assertEqual({(d['outside'], d['room']) for d in D if d['room'] in FORT}, {(d, r) for d, r in MOTH['inside'] if d not in MOTH['only_in_the_fort']})

    def test_the_forts_doors_are_as_the_fort_has_them(self):
        F = S.parent/'fort-thornmoth/draft'
        if not (F/'rooms/interactions.json').exists(): self.skipTest('the fort is not in this tree: fort.json is its record at the commit it names')
        entry = lambda p: [q for q in json.loads((F/p).read_text()) if q['kind'] == 'entry']
        self.assertEqual(sorted(q['slot'] for q in entry('interactions.json')), MOTH['outside']); self.assertEqual(sorted([q['slot'], q['room']] for q in entry('rooms/interactions.json')), MOTH['inside'])

    def test_records_match_the_build(self):
        self.assertEqual(set(ROOMS), set(COST['cells'])); self.assertEqual(set(ROOMS), {p['section'] for p in PLACED}); self.assertEqual({d['room'] for d in read('draft/rooms/doors.json')}, set(ROOMS))
        self.assertEqual(Counter(p['type'] for p in PLACED)['DOOR'], COST['totals']['doors'])

    def test_budgets(self):
        self.assertEqual(COST['totals']['over'], [])
        for k, c in COST['cells'].items(): 
            bare = {a: c[a]-c['furniture'][a] for a in ('triangles', 'draws')}          # docs/skyrim-asset-methods.md: nine in ten of the game's shells, and of its rooms with everything in them
            self.assertTrue(bare['triangles'] < 190874 and bare['draws'] < 1085 and c['triangles'] < 432794 and c['draws'] < 1793 and c['lights'] <= 44 and c['reach'] <= 6 and c['heaviest'][0] <= 6000 and c['things'] < 1486, k)

    def test_rooms_are_as_full_as_such_rooms_are(self):
        sys.path.insert(0, str(S/'interior')); import full          # docs/rooms-for-furnishing.md, "How full a room is"
        left = FORT          # the fort's own session has these four; no other room is passed as bare by its use
        got = read('interior/full.json'); self.assertEqual(set(got), set(ROOMS))
        for k, (floor, walls) in got.items():
            _, f, _, w = full.MIDDLE[full.kind(k)]; self.assertTrue(k in left or floor > f-.005 and walls > w-.005, (k, floor, walls))

    def test_needs_named_in_rooms_exist(self):
        ids = {n['id'] for n in read('programme.json')['needs']}
        def served(x):
            if isinstance(x, dict): return [i for k, v in x.items() for i in (v if k == 'serves' and isinstance(v, list) else served(v))]
            return [i for v in x for i in served(v)] if isinstance(x, list) else []
        self.assertTrue(set(served(list(ROOMS.values()))) <= ids)

    def test_every_room_can_be_walked(self):
        sys.path.insert(0, str(S/'interior')); import walk
        self.assertEqual([(k, lost) for k, _, lost in walk.main() if lost], [])

    def test_every_bed_seat_and_work_place_can_be_reached_with_the_furniture_in(self):
        sys.path.insert(0, str(S/'interior')); import walk
        self.assertEqual([(k, bad) for k, _, bad in walk.main_used() if bad], [])

    def test_beds_and_seats_are_as_high_as_people_are_drawn_to_them(self):
        sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import furniture; T = json.loads(furniture.TABLE.read_text())['pieces']
        for n, e in T.items():
            if e['kind'] == 'bed': self.assertTrue(furniture.LIE[0] <= e['lie']['z'] <= furniture.LIE[1], n)
            if e['kind'] == 'seat': self.assertTrue(furniture.SIT[0] <= e['sit']['z'] <= furniture.SIT[1], n)
            if n.split()[-1] in ('stool', 'bench') and e['kind'] == 'seat': self.assertLess(e['size'][2]-e['sit']['z'], .04, f'{n}: its top stands above where people sit')

    def test_every_room_is_furnished_without_a_fault(self):
        with Pool(4) as p: R = p.map(furnished, sorted(ROOMS), chunksize=1)
        self.assertEqual([r for r in R if r[1]], [])

    def test_a_sheet_is_drawn_again_when_what_it_is_drawn_from_changes(self):
        sys.path[:0] = [str(S/'interior')]; import inspect, re, palette, export; made = {k: inspect.getsource(getattr(palette, k)) for k in palette.SKINS}; core = S.parents[1]/'kits/core/sheets'
        for k, s in made.items():
            uses = set(re.findall(r'from sheets import (\w+)', s)) | ({'wood'} if '= timber()' in s or '= beam()' in s else set())
            for part in uses: self.assertIn((core/f'{part}.py').read_text(), palette.recipe(k), (k, part))
        self.assertIn('palette.build()', inspect.getsource(export.main))          # or a container's old sheets go over the new ones

    def test_every_loose_thing_lies_on_something(self):
        with Pool(4) as p: self.assertEqual([r for r in p.map(loose, sorted(ROOMS)) if r[1]], [])

    def test_every_table_tells_of_its_own_household(self):
        sys.path[:0] = [str(S/'interior')]; import told
        held, none = told.words(); say = [x for o in told.OWN.values() for x in o.split('|')]+sum(told.DECK.values(), [])
        self.assertEqual([x for x in say if not told.names(x, held) or told.names(x, none)], [])          # each names a thing that will be laid
        seen = {}
        for k in ROOMS:
            for r in json.loads((S/f'rooms/furnish/{k}.json').read_text())['things']:
                if told.said(r.get('why') or ''): seen.setdefault(told.said(r['why']), []).append(k)
        self.assertGreater(len(seen), 600); self.assertEqual({w: k for w, k in seen.items() if len(k) > 1}, {})          # and no two rooms tell the same

    def test_own_furniture_is_in_budget_and_measured_as_it_is(self):
        sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import furniture
        from furnish import check
        T = json.loads(furniture.TABLE.read_text())['pieces']; self.assertEqual(list(T), furniture.MADE)
        with Pool(4) as p: R = p.map(furniture.entry, furniture.MADE)
        for n, e, c in R: self.assertEqual(json.loads(json.dumps(e)), T[n], n); self.assertTrue(c['triangles'] <= 4900 and c['shapes'] <= 7, n)
        self.assertEqual([n for n in T if check.LOOSE & set(n.split())], [])          # what a player takes is the game's own

    def test_nothing_shows_a_walker_its_back(self):
        """The game draws a face from its front alone. The two attics whose floors once faced down, a hall of parapets, and all made furniture."""
        import backs
        self.assertEqual(backs.pieces(), 0); self.assertEqual(backs.rooms(['OldKeepReturn1.1', 'NineReturn1.1', 'ThornPalace']), 0)

    def test_every_interior_gives_the_player_something(self):
        """The owner's order of 24 December: a home is about a fifth of a city, most doors open by day, and nothing is there to be looked at only."""
        sys.path.insert(0, str(S/'interior')); import uses
        s = uses.shares(); self.assertEqual(s['nothing'], []); self.assertEqual(set(uses.USES), set(ROOMS)); self.assertLess(s['homes'], s['buildings']/4); self.assertGreater(s['open'], .55*s['buildings'])
        for k, r in ROOMS.items(): self.assertEqual(r['gives'], uses.put({}, k)['gives'], k); self.assertTrue(r['purpose']['use'] and all(g['kind'] and g['detail'] for g in r['gives']), k)
        self.assertEqual((S/'USES.md').read_text(), uses.page())

    def test_every_fire_is_written(self):
        sys.path.insert(0, str(S.parents[1]/'kits/core')); from lite import fire
        self.assertEqual([(k, b) for k, b in fire.export(S/'draft') if k != 'outside' and b], [])
        for k, r in ROOMS.items(): self.assertTrue(r['lights'] or any(f.get('light') for f in r['fires']), k)

    def test_a_sawn_board_shows_one_board_of_its_sheet(self):
        """Readers saw the sheet's own seams and butt joints across chair legs and shelf edges."""
        sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import furniture, numpy as np
        for i, d in enumerate(([1.2, .2, .03], [.05, .05, .9], [.33, 1.9, .04], [.02, .3, .3])):
            for a in range(3):
                for o in (.03, .41, .77):
                    P = np.array([[x*d[0], y*d[1], z*d[2]] for x in (0, 1) for y in (0, 1) for z in (0, 1)]); uv = furniture.plank(P, a, np.zeros(3), np.array(d), o); c = {int(q) for q in uv[:, 0]//.125}; self.assertEqual(len(c), 1, (i, a, o)); b = c.pop()
                    x = uv[:, 0]-b*.125; self.assertTrue(x.min() > .01 and x.max() < .115, (i, a, o)); _, v0, span = furniture.PLANK[b]; self.assertTrue(uv[:, 1].min() > v0-1e-6 and uv[:, 1].max() < v0+span+1e-6, (i, a, o))

    def test_no_two_bookcases_of_a_house_hold_the_same_books(self):
        sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import furniture
        for k in ROOMS:
            f = S/f'rooms/furnish/{k}.json'; N = Counter(r.get('piece') for r in json.loads(f.read_text())['things']) if f.exists() else {}
            for b, names in furniture.CASES.items(): n = [N[x] for x in names]; self.assertLessEqual(max(n)-min(n), 1, (k, b))

    def test_nothing_tall_stands_across_a_way(self):
        """A press once stood half into the frame of a doorway, where nothing walks but every eye goes."""
        sys.path[:0] = [str(S/'interior'), str(S.parents[1]/'kits/core')]; import furnishing; from types import SimpleNamespace as O; from shapely.geometry import box
        F = furnishing.Fit.__new__(furnishing.Fit); F.ways_ = [['way', 0, 0, 1.2, 0, 0.]]; T = lambda x, h, kind='store': O(t=O(piece={'kind': kind}, on=None), lo=0., hi=h, plan=box(x, .1, x+.5, .6))
        self.assertTrue(F.across(T(.9, 1.9))); self.assertFalse(F.across(T(1.3, 1.9))); self.assertFalse(F.across(T(1.1, .8))); self.assertTrue(F.across(T(.6, .8)));          # a table may stand near a way, never across half of it
        self.assertFalse(F.across(T(.9, 1.9, 'hung')))


if __name__ == '__main__': unittest.main()
