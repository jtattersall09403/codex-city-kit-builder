"""Furniture put by relation into a plain room, and the faults the check must find."""
import copy
from pathlib import Path
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kits/core'))
from furnish.check import check, loose
from furnish.put import BARE, Boxes, Room, Unput, backed, facing, table, turned

I = np.eye(3)
P = table()['pieces']
SOLIDS = [((2.5, 2, -.1), (5.4, 4.4, .2), I), ((2.5, 2, 2.9), (5.4, 4.4, .2), I), ((2.5, 4.1, 1.4), (5.4, .2, 2.8), I),
          ((-.1, 2, 1.4), (.2, 4.4, 2.8), I), ((5.1, 2, 1.4), (.2, 4.4, 2.8), I), ((1.5, -.1, 1.4), (3.4, .2, 2.8), I), ((4.8, -.1, 1.4), (.8, .2, 2.8), I)]
ROOM = dict(shell='Test', arrival=[3.8, .7, 0, 0], doors=[dict(position=[3.8, -.1, 0, 0], arrival=[3.8, .7, 0, 0])],
            zones=[dict(zone='A', lo=[0, 0, 0], hi=[5, 4, 2.8])], uses=[dict(use='eat', at=[3.6, 2.6, 0], size=[2, 2])],
            reserves=[dict(id='berth-1', role='berth', position=[.55, 2.85, 0, -np.pi / 2], extent=[2.1, .95, 1.3], sleeper='the potter')],
            checks={'berth-1': [1.4, 2.85, 0]}, lights=[dict(kind='daylight', at=[2, 4.1, 1.6], radius=4), dict(kind='lamp', at=[4.9, 2, 1.9], radius=3.5)], serves=['home'])
THINGS = [dict(id='bed', piece='sleeping pallet', role='bed', put=dict(fills='berth-1'), serves=['home'], why='hers'),
          dict(id='table', piece='small table', role='table', put=dict(middle='eat'), why='meals'),
          dict(id='stool', piece='stool', role='seat', put=dict(at='table', side='left'), why='hers'),
          dict(id='chest', piece='household chest', role='container', owner='the potter', contents='household', put=dict(corner='sw', **{'in': 'zone:A'}, back='s'), why='clothes'),
          dict(id='meal', role='goods', goods='household', owner='the potter', put=dict(on='table')),
          dict(id='stores', role='goods', goods='stores', owner='the potter', wide=1.2, put=dict({'against': 'n', 'in': 'zone:A'}, along=.95)),
          dict(id='star', piece='woven star', role='dressing', put=dict({'hung': 's', 'in': 'zone:A'}, along=.75, height=1.7), why='hers'),
          dict(id='panel', piece='woven panel', role='dressing', put=dict({'hung': 'e', 'in': 'zone:A'}, along=.5, height=1.5), why='her mother wove it'),
          dict(id='baskets', role='goods', goods='household', owner='the potter', wide=1., put=dict({'hung': 'n', 'in': 'zone:A'}, along=.8, height=1.7)),
          dict(id='disc', piece='flat basket', role='dressing', put=dict({'hung': 'w', 'in': 'zone:A'}, along=.5, height=1.7), why='over the bed')]


def tried(*more, drop=(), room=ROOM, **change):
    rows = [dict(r, **change.get(r['id'], {})) for r in copy.deepcopy(THINGS) if r['id'] not in drop] + list(more)
    return check(room, dict(things=rows), SOLIDS)


class Furnish(unittest.TestCase):
    def test_a_measured_building_gives_the_same_faults(self):
        """A search gives every try the same `Drawn`: what it remembers of the building must never change an answer, nor carry one try into the next."""
        from furnish.check import Drawn
        rows = lambda along: [dict(r, put=dict(r['put'], along=along)) if r['id'] == 'panel' else dict(r) for r in copy.deepcopy(THINGS)]
        world = None
        for along in (.5, .1, .9, .5):
            fresh = check(ROOM, dict(things=rows(along)), SOLIDS)[0]
            world = world or Drawn(np.zeros((0, 3, 3)), SOLIDS)
            self.assertEqual(check(ROOM, dict(things=rows(along)), SOLIDS, drawn=world)[0], check(ROOM, dict(things=rows(along)), SOLIDS, drawn=Drawn(np.zeros((0, 3, 3)), SOLIDS))[0])
            short = check(ROOM, dict(things=rows(along)), SOLIDS, drawn=world, full=False)[0]
            self.assertTrue({i for i, _ in short} <= {i for i, _ in fresh} | {i for i, _ in check(ROOM, dict(things=rows(along)), SOLIDS, drawn=world)[0]})

    def test_many_rays_and_points_read_as_each_alone(self):
        a = .4
        turned_box = ((1.2, 1., .5), (1., .4, 1.), np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.]]))
        world, o = Boxes([*SOLIDS, turned_box]), np.random.default_rng(3).uniform([-.3, -.3, -.3], [5.3, 4.3, 3.], (300, 3))
        for d in ([0, 0, -1], [1, 0, 0], [.6, .8, 0], [.5, .5, .7071]):
            np.testing.assert_allclose(world.cast(o, d), [world.cast(q, d)[0] for q in o])
        self.assertEqual(world.inside(o).tolist(), [bool(world.inside(q)[0]) for q in o])
        self.assertTrue(world.inside([1.2, 1., .5])[0])

    def test_a_hatch_overhead_swings_over_nobodys_bed(self):
        """A room gone into by a hole in its roof: the bed may stand under the hatch, where a door in the wall would swing over it."""
        near = lambda **d: dict(ROOM, arrival=[3.2, 2.9, 0, 0], doors=[dict(position=[1.7, 2.85, d.pop('z'), 0], arrival=[3.2, 2.9, 0, 0], **d)])
        of = lambda room: [w for i, w in tried(room=room)[0] if i == 'bed' and 'leaf' in w]
        self.assertTrue(of(near(z=0.)))
        self.assertFalse(of(near(z=2.8, kind='trap')))

    def test_good_room(self):
        faults, room = tried()
        self.assertEqual(faults, [])
        x, y, z, a = room.things['chest'].pose
        self.assertAlmostEqual(y - .3, .012, delta=.02)            # its back is at the south wall
        self.assertAlmostEqual(x - .55, .012, delta=.04)
        self.assertTrue(np.allclose(room.things['chest'].way('-y'), (0, 1), atol=1e-3))
        self.assertTrue(np.allclose(room.things['stool'].way('+y'), (-1, 0), atol=1e-3) or np.allclose(room.things['stool'].way('+y'), (1, 0), atol=1e-3))

    def says(self, got, who, words):
        self.assertTrue(any(i == who and words in w for i, w in got[0]), got[0])

    def test_no_relation(self):
        self.says(tried(table=dict(put=None, pose=[1, 1, 0, 0])), 'table', 'no relation')
        self.says(tried(table=dict(put=dict(x=1))), 'table', 'no relation')

    def test_faults(self):
        self.says(tried(drop=('bed',)), 'berth-1', 'the potter sleeps there')
        self.says(tried(drop=('bed',)), 'home', 'no thing serves')
        self.says(tried(dict(id='low', piece='wall shelf', role='store', put=dict(hung='s', along='right', height=.9, **{'in': 'zone:A'}), why='x')), 'chest', 'lid cannot open')
        self.says(tried(dict(id='b2', piece='small table', role='table', put=dict(middle='eat', faces='n'), why='x')), 'table', 'into b2')
        self.says(tried(dict(id='w', piece='woven panel', role='dressing', put=dict(hung='n', along=.35, height=1.4, **{'in': 'zone:A'}), why='x')), 'w', 'window')
        self.says(tried(dict(id='door', piece='long shelf', role='store', put=dict(at='door-1', gap=.05), why='x')), 'door', 'in the way in')

    def test_a_deep_bed_stands_at_a_kept_wall(self):
        """A kept wall is seen from 0.6 off it; a bed of half a room's depth still has its back to it."""
        wall = [((2.5, 2, -.1), (6, 8, .2), I), ((2.5, 3.1, 1.4), (6, .2, 2.8), I)]
        room = Room(dict(arrival=[2.5, 1, 0, 0], walls=[dict(use='wall-1', position=[2.5, 3., 0, 0], extent=[4., .1, 2.])]), Boxes(wall), P)
        deep = next(k for k, p in P.items() if p['kind'] == 'bed' and min(p['size'][:2]) > 1.25)
        t = room.put(dict(id='b', piece=deep, put={'against': 'wall-1', 'along': .5}))
        self.assertAlmostEqual(t.middle()[1] + t.half(np.array([0, 1.])), 3., delta=.03)

    def test_bare(self):
        """What a room is sent back for: nothing on a table, a blank wall, a dark place, too few things; each says what to do."""
        self.says(tried(drop=('meal',)), 'table', 'nothing lies on it')
        self.says(tried(drop=('panel',)), 'zone:A', 'its e wall is blank')
        self.says(tried(room=dict(ROOM, lights=ROOM['lights'][:1])), 'eat', 'dark at night')
        fire = dict(ROOM, lights=ROOM['lights'][:1], fires=[dict(id='h', kind='hearth', at=[4.5, 1.2, 0], light=True)])
        self.assertEqual(tried(room=fire)[0], [])
        self.says(tried(drop=('stores', 'star', 'panel', 'baskets', 'chest')), 'room', 'it is bare')
        rows = [r for r in copy.deepcopy(THINGS) if r['id'] not in ('panel', 'meal')]
        free = [dict(id='a', at='zone:A', wall='e', why='the kiln side'), dict(id='b', at='table', why='she clears it')]
        self.assertEqual(check(ROOM, dict(things=rows, left_free=free), SOLIDS)[0], [])

    def test_goods_runs(self):
        """A stretch of goods takes its wall like any piece, and only a kind that lies there."""
        faults, room = tried()
        self.assertAlmostEqual(room.things['stores'].half((1, 0)), .6, delta=.02)
        self.says(tried(stores=dict(goods='papers')), 'stores', 'no goods of that kind lie there')

    def test_no_wall_through_a_door(self):
        """A place wanted where the wall has its door goes to the wall beside it, never to what is seen through the door."""
        t = tried(star=dict(put=dict({'hung': 's', 'in': 'zone:A'}, along=.24, height=1.7)))[1].things['star']
        self.assertLess(t.middle()[1], .3)
        self.assertGreater(t.middle()[1], 0)
        self.assertTrue(t.middle()[0] < 3.2 or t.middle()[0] > 4.4, t.pose)

    def test_seats(self):
        """A seat at each side of a table faces it, just clear of its edge."""
        for side in ('front', 'back', 'left', 'right'):
            for piece in ('stool', 'back bench'):
                room = tried(stool=dict(piece=piece, put=dict(at='table', side=side)))[1]
                s, t = room.things['stool'], room.things['table']
                to = t.middle() - s.middle()
                self.assertGreater(s.way(s.piece['front']) @ to / np.linalg.norm(to), .996, (side, piece))
                d = to / np.linalg.norm(to)
                self.assertLess(abs(np.linalg.norm(to) - s.half(d) - t.half(-d)), .06)
    def test_lights_of_a_drawn_room(self):
        """Lights written for the renderer (a position, no reach) are read too."""
        lit = [dict(position=[2, 4.1, 1.6], direction=[0, -1, 0], watts=80, size=1), *[dict(position=[3.6, 2.6, 2.5], watts=80, size=.5)] * 6]
        got = tried(dict(id='w', piece='woven panel', role='dressing', put=dict(hung='n', along=.35, height=1.4, **{'in': 'zone:A'}), why='x'), room=dict(ROOM, lights=lit))
        self.says(got, 'w', 'window')
        self.says(got, 'eat', '7 lights')

    def test_slanted_wall(self):
        """A piece stands square to the wall of a round lodge, in the middle of it, for each of its twelve sides."""
        from furnish.put import Boxes, Room, table
        ring = []
        for k in range(12):
            a = k * np.pi / 6
            ring.append(((3.1 * np.cos(a), 3.1 * np.sin(a), 1.5), (.2, 1.6, 3), np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])))
        for k, side in enumerate('eennnwwwssse'):
            a = k * np.pi / 6
            room = Room(dict(arrival=[0, 0, 0, 0], uses=[dict(use='here', at=[2.1 * np.cos(a), 2.1 * np.sin(a), 0], size=[1.4, 1.4])]), Boxes(ring), table()['pieces'])
            t = room.put(dict(id='c', piece='household chest', put={'against': side, 'in': 'here'}))
            self.assertTrue(np.allclose(t.way('-y'), (-np.cos(a), -np.sin(a)), atol=.02), (k, t.pose))
            self.assertTrue(np.allclose(t.middle() / np.linalg.norm(t.middle()), (np.cos(a), np.sin(a)), atol=.03), (k, t.pose))

    def test_leaning_hull(self):
        """Goods and casks stand against a ship's side, which leans out from its foot, clear of it at every height."""
        lean = np.radians(20)
        turn = np.array([[1, 0, 0], [0, np.cos(lean), np.sin(lean)], [0, -np.sin(lean), np.cos(lean)]])
        from furnish.put import Boxes, Room, table
        hull = [((2.5, 2, -.1), (6, 6, .2), I), ((2.5, 3.5, 1), (6, .1, 3), turn)]
        room = Room(dict(arrival=[2.5, 1, 0, 0], uses=[dict(use='side', at=[2.5, 2.4, 0], size=[3, 1.4])]), Boxes(hull), table()['pieces'])
        for row in (dict(id='sacks', role='goods', goods='stores', owner='x', wide=1., put={'against': 'n', 'in': 'side', 'along': 'left'}),
                    dict(id='cask', piece='store barrel', put={'against': 'n', 'in': 'side', 'along': 'right'})):
            t = room.put(row)
            foot = 3.5 - np.tan(lean) - .05 / np.cos(lean)        # where the hull's inner face meets the floor
            self.assertLess(t.middle()[1] + t.half(np.array([0, 1.])), foot + .04)
            self.assertGreater(t.middle()[1] + t.half(np.array([0, 1.])), foot - .1)

    def test_a_bed_may_stand_nearer_its_wall(self):
        from furnish.put import Boxes, Room, Unput, table
        P = table()['pieces']
        room = Room(dict(arrival=[2.5, 1, 0, 0], reserves=[dict(id='berth', role='berth', position=[2.5, 2, 0, 0], extent=[2.1, .95, 1.])]),
                    Boxes([((2.5, 2, -.1), (6, 6, .2), I)]), P)
        at = [room.put(dict(id=f'b{b}', piece='sleeping pallet', put=dict(fills='berth', back=b))).pose[1] for b in (0, .3)]
        self.assertAlmostEqual(at[0] - at[1], .3, places=3)
        with self.assertRaises(Unput):
            room.put(dict(id='c', piece='sleeping pallet', put=dict(fills='berth', back=.5)))

    def test_how_full_follows_the_kind_of_room(self):
        from types import SimpleNamespace as N
        from furnish.check import fullness
        room = N(things={}, walked=718.)
        self.assertAlmostEqual(fullness(room, 'hall')[1], 718 * .13)       # a palace's great hall is thinner than a longhouse
        room.walked = 248.
        self.assertEqual(fullness(room, 'hall')[1], 62.)
        self.assertLess(fullness(room, 'temple')[1], fullness(room, 'hall')[1])
        self.assertLess(fullness(room, 'ring')[1], fullness(room, 'temple')[1])
        room.walked = 60.
        self.assertEqual(fullness(room)[1:], (30., 45.))

    def test_a_bed_is_got_into_from_the_floor_it_stands_on(self):
        """A bed on a plinth too high to climb is refused, one on a berth is climbed into from the floor below it, and one on a dais with a step up to it is not."""
        from furnish.check import check
        def said(*more, bed=(2.5, 3.2, .46, 0)):
            solids = [((3, 3, -.1), (8, 8, .2), I), *((m, s, I) for m, s in more)]
            r = dict(arrival=[2.5, .5, 0, 0], doors=[], uses=[dict(use='floor', at=[2.5, 1, 0], size=[1.5, 1.5]), dict(use='sleep', at=[2.5, 2.4, .46], size=[1.5, 1.5])],
                     reserves=[dict(id='berth', role='berth', position=list(bed), extent=[2.1, .95, 1.3])])
            faults = check(r, dict(things=[dict(id='bed', role='bed', piece='sleeping pallet', put=dict(fills='berth'), why='x')], left_free=[]), solids)[0]
            return [w for i, w in faults if i == 'bed']
        self.assertTrue(any('0.62 m lower' in w for w in said(((2.5, 3.2, .31), (2.1, .95, .62)), bed=(2.5, 3.2, .62, 0))))
        self.assertEqual(said(((2.5, 3.2, .23), (2.1, .95, .46))), [])
        dais = ((2.5, 3.2, .23), (6, 3, .46))
        self.assertTrue(any('nobody steps' in w for w in said(dais)))
        self.assertEqual(said(dais, ((2.5, 1.5, .115), (1.5, .4, .23))), [])

    def test_a_built_berth_can_be_climbed_into_from_just_below(self):
        """The built bunk has its own frame. A half-metre climb still needs a step."""
        for height in (.46, .52):
            with self.subTest(height=height):
                solids = [((3, 3, -.1), (8, 8, .2), I), ((2.5, 3.2, height / 2), (2.1, .95, height), I)]
                room = dict(arrival=[2.5, .5, 0, 0], doors=[], uses=[dict(use='sleep', at=[2.5, 2.4, 0], size=[1.5, 1.5])],
                            reserves=[dict(id='bunk', role='berth', built=True, position=[2.5, 3.2, height, 0], extent=[2.1, .95, 1.3])])
                bed = dict(id='bed', role='bed', piece='sleeping pallet', put=dict(fills='bunk'), why='the bunk takes its own pallet')
                faults, _ = check(room, dict(things=[bed], left_free=[]), solids)
                reasons = [why for key, why in faults if key == 'bed']
                if height == .46:
                    self.assertEqual(reasons, [])
                else:
                    self.assertTrue(any('0.52 m lower' in why for why in reasons), reasons)

    def test_berth_drawn_end_on(self):
        """A berth whose long side runs along its own look takes the bed, got onto from the open side."""
        r = dict(ROOM, reserves=[dict(id='berth-1', role='berth', position=[.55, 2.85, 0, 0], extent=[.84, 2.07, .5])])
        faults, room = tried(room=r)
        self.assertEqual(faults, [])
        self.assertTrue(np.allclose(np.abs(room.things['bed'].way('+x')), (1, 0), atol=1e-3))

    def test_a_landing_hides_no_floor(self):
        """With a landing between two storeys, the upper storey's ways are still walked."""
        from furnish.check import Floors
        from furnish.put import Boxes, Room, table
        solid = [((3, 2, z - .1), (6, 4, .2), I) for z in (0, 3.4)] + [((8, 2, 1.6), (2, 4, .2), I)]
        spots = {'hall': (1, 2, 0), 'landing': (8, 2, 1.7), 'left': (1, 2, 3.4), 'right': (5, 2, 3.4)}
        rec = dict(arrival=[1, 1, 0, 0], uses=[dict(use=k, at=list(p), size=[1.2, 1.2]) for k, p in spots.items()])
        room = Room(rec, Boxes(solid), table()['pieces'])
        floors = Floors(room, {k: (np.array(p, float), .6) for k, p in spots.items()})
        self.assertEqual(floors.z, [0., 1.7, 3.4])
        self.assertTrue(any({'left', 'right'} <= g for g in floors.home[2][0]))

    def test_boards_with_gaps(self):
        """A floor of boards with narrow gaps is level."""
        boards = [((x, 2, -.1), (.23, 4.4, .2), I) for x in np.arange(-.1, 5.2, .25)] + [((2.5, 2, -.3), (5.4, 4.4, .2), I)] + SOLIDS[1:]
        self.assertEqual(check(ROOM, dict(things=copy.deepcopy(THINGS)), boards)[0], [])

    def test_who_sits_at_a_table_looks_at_it(self):
        from furnish import put
        P = put.table()['pieces']
        world = put.Boxes(SOLIDS)
        for name in (k for k, p in P.items() if p['kind'] == 'seat' and p.get('sit')):
            for side in ('front', 'back', 'left', 'right'):
                rows = [dict(id='t', piece='small table', put=dict(middle='eat')), dict(id='s', piece=name, put=dict(at='t', side=side))]
                room, why = put.lay(ROOM, rows, world, P)
                self.assertEqual(why, {}, name)
                t, q = room.things['t'], room.things['s']
                look, to = q.way(P[name]['sit']['faces']), t.middle() - q.middle()
                self.assertGreater(look @ to / np.linalg.norm(to), np.cos(np.radians(8)), (name, side))
                gap = np.linalg.norm(to) - t.half(look) - q.half(look)
                self.assertTrue(-.12 < gap < .12, (name, side, gap))      # its front edge a hand under the edge of the table, or just clear

    def test_what_stands_already_is_not_put_again(self):
        from furnish import put
        P = put.table()['pieces']
        rows = [dict(id='t', piece='small table', put=dict(against='n', **{'in': 'zone:A'})), dict(id='s', piece='stool', put=dict(at='t', side='left'))]
        room, why = put.lay(ROOM, rows, put.Boxes(SOLIDS), P, standing={'t': [2., 2., 0., 0.]})
        self.assertEqual((why, room.things['t'].pose), ({}, [2., 2., 0., 0.]))
        self.assertIn('s', room.things)

    def test_a_wall_thing_has_wall_behind_all_of_it(self):
        """An arch, a doorway or the end of a wall behind part of a hanging or a wall shelf: it is moved to whole wall, and said where there is none."""
        rug = dict(id='rug', piece='woven panel', role='dressing', why='x', put=dict(hung='s', along=.62, height=1.8, **{'in': 'zone:A'}))
        arch = [*SOLIDS, ((3.8, -.1, 2.35), (1.2, .2, .9), I)]          # the wall goes on over the way in, 2.4 m up
        hangs = lambda solids: Room(ROOM, Boxes(solids), P)
        room = hangs(arch)
        t = room.put(rug)
        self.assertLessEqual(backed(room.world, t), BARE)
        t.pose[0] = 3.3
        self.assertGreater(backed(room.world, t), .25)
        self.assertEqual(backed(room.world, room.put(dict(rug, put=dict(rug['put'], hung='w', along=.5)))), 0)
        hole = [((-.1, 2, .5), (.2, 4.4, 1.), I) if b[0][0] == -.1 else b for b in arch]        # a west wall that ends a metre up
        with self.assertRaises(Unput):
            hangs(hole).put(dict(rug, put=dict(rug['put'], hung='w', height=1.3)))

    def test_a_word_no_loose_piece_shows_is_said(self):
        from kits.core.furnish.check import unheld
        rows = [dict(id='a', role='goods', why='two combs and a knife'), dict(id='b', role='goods', why='a knife'), dict(id='c', role='table', why='combs')]
        self.assertEqual(unheld(dict(things=rows)), [('a', ['comb'])])

    def test_facing(self):
        for own in ('+x', '-y'):
            from furnish.put import OWN
            self.assertTrue(np.allclose(turned(OWN[own], facing(own, (0, 1))), (0, 1)))

    def test_a_made_thing_a_player_would_take_is_sent_back(self):
        made = lambda **k: dict(things=[dict(id='a', made='a clay jug 0.3 high, tried the glazed jug', **k)])  # noqa: E731
        self.assertEqual(len(loose({}, made())), 1)
        self.assertEqual(loose({}, made(fixed='mortared into the shelf')), [])
        bowl = dict(mesh='ARGRcBowl', id='b'); self.assertTrue(loose({'refs': [bowl]}, {'things': []})); self.assertEqual(loose({'refs': [dict(bowl, item='red-clay-mound:bowl')]}, {'things': []}), [])          # a kit's own item, placed by itself, can be taken
        self.assertEqual(loose({}, dict(things=[dict(id='a', made='a loom 1.9 wide, tried the held loom')])), [])
        refs = dict(refs=[dict(mesh='ARGTsoInBowl17'), dict(mesh='ARGTsoInFireBowl105'), dict(mesh='ARGTsoInTray2'), dict(mesh='ARGTsoInWallLinedx3')])
        self.assertEqual([i for i, _ in loose(refs, dict(things=[]))], ['ARGTsoInTray2'])


if __name__ == '__main__':
    unittest.main()


def test_a_goods_row_may_name_a_real_book_and_a_kits_own_item():
    """The city's check took the short list alone: it refused every book chosen by its title from books.jsonl, which the brief asks for."""
    import json
    from pathlib import Path

    import furnished
    root = Path(furnished.__file__).resolve().parents[1]
    book = json.loads((root/'kits/core/furnish/books.jsonl').read_text(encoding='utf-8').splitlines()[0])['id']
    row = lambda i: {'room': {'things': [{'id': 'desk', 'piece': 'table', 'role': 'furniture'}, {'id': 'on', 'role': 'goods', 'items': [i]}]}}
    say = lambda i: [w for w in furnished.faults(row(i), [], set(), older=True) if 'no thing one can carry' in w]
    assert say(book) == []
    assert say('Skyrim.esm:FFFFFF')
