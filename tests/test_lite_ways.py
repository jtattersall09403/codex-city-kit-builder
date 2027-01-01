"""The stair that brings its own room, the way kept clear, the frame bent to its wall, and the check that walks and looks. No city's data."""
import math, sys
from pathlib import Path
import numpy as np
import pytest
sys.path.append(str(Path(__file__).resolve().parents[1]/'kits/core'))
from lite import layout, seat, ways
from lite.mesh import Mesh


def block(x, y, z, X, Y, Z): return np.array([(a, b, c) for a in (x, X) for b in (y, Y) for c in (z, Z)], float)


def skin(P):
    from scipy.spatial import ConvexHull
    h = ConvexHull(P); T = P[h.simplices]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); k = (n*h.equations[:, :3]).sum(1) < 0; T[k] = T[k][:, ::-1]; return T


def row(name, *bodies): return dict(name=name, drawn=[('stone', np.concatenate([skin(b) for b in bodies]))], solids=[(b, layout.planes(b)) for b in bodies], members=layout.members([('stone', np.concatenate([skin(b) for b in bodies]))])[1])


def place(*rows, start=(1, 2, 0), inside=True, doors=()):
    return dict(name='a room', inside=inside, rows=list(rows), doors=list(doors), start=[np.array(start, float)], water=None, earth=None, lo=[-1, -1, -1], hi=[13, 7, 8], gone=set(), flats=[])


def kinds(s): return sorted({f['kind'] for f in layout.looked(s)['found']})


FLOOR = block(0, 0, -.3, 12, 6, 0)


def house(st, *more, well=True):
    """A floor, a storey over its eastern half with the stair's well left open, and the stair."""
    m = Mesh(); st.lay(m); w = st.well; x0, y0, x1, y1 = w[:, 0].min(), w[:, 1].min(), w[:, 0].max(), w[:, 1].max(); z = st.top[2]
    up = [block(x0 if well else 0, 0, z-.3, 12, y0, z), block(x0, y1, z-.3, 12, 6, z), block(x1, y0, z-.3, 12, y1, z)] if well else [block(x1, 0, z-.3, 12, 6, z), block(3, 0, z-.3, x1, 6, z-.25)]
    return place(row('floor', FLOOR), row('storey', *up), row('stair', *ways.bodies(m)), *more)


def test_a_flight_with_its_own_well_is_walked_and_nothing_is_said():
    for turn, foot in ((0., (3, 3, 0)), (math.pi/2, (4, .9, 0))):
        st = ways.Flight(foot, turn, 2.8, going=.26)
        s = house(st) if turn == 0 else None
        if s: assert kinds(s) == []
        assert st.riser <= .19 and len(st.treads) == st.n-1


def test_a_floor_closed_over_a_flight_is_found_and_the_flight_refuses_it():
    st = ways.Flight((3, 3, 0), 0., 2.8); s = house(st, well=False); assert {'no headroom', 'flight blocked'} & set(kinds(s))
    with pytest.raises(ValueError, match='the loft'): st.lay(Mesh(), [('the loft', block(3, 0, 2.5, 12, 6, 2.8))])


def test_two_flights_that_knock_into_one_another():
    a, b = ways.Flight((3, 3, 0), 0., 2.8), ways.Flight((5, .9, .6), math.pi/2, 2.8); m = Mesh(); b.lay(m)
    assert a.blocked([('the other stair', P) for P in ways.bodies(m)]); assert 'flights cut' in set(kinds(house(a, row('the other stair', *ways.bodies(m)))))


def test_a_stair_that_ends_in_the_air():
    m = Mesh(); ways.Flight((3, 3, 0), 0., 2.8).lay(m); assert 'leads nowhere' in kinds(place(row('floor', FLOOR), row('stair', *ways.bodies(m))))


def test_a_stair_that_doubles_back_has_its_landing():
    a, b = ways.turned((3, 2, 0), 0., 3.2); ring, z = ways.half_landing(a, b); assert z == pytest.approx(1.6) and np.ptp(ring[:, 0]) > .9 and np.ptp(ring[:, 1]) > 2.2 and b.top[2] == pytest.approx(3.2)


def test_a_low_arch_shuts_a_room_off_and_a_high_one_does_not():
    wall = lambda h: row('wall', block(6, 0, 0, 6.4, 2.4, 3), block(6, 3.6, 0, 6.4, 6, 3), block(6, 2.4, h, 6.4, 3.6, 3))
    assert kinds(place(row('floor', FLOOR), wall(1.5))) == ['shut off'] and kinds(place(row('floor', FLOOR), wall(2.1))) == []


def test_a_narrow_door_and_a_post():
    wall = row('wall', block(6, 0, 0, 6.4, 2.8, 3), block(6, 3.25, 0, 6.4, 6, 3)); assert kinds(place(row('floor', FLOOR), wall)) == ['shut off']
    d = dict(name='out', also=['out'], partner=None, at=np.array([0., 2, 0]), arrival=np.array([1.3, 2, 0]), key=None)
    assert 'in the door' in kinds(place(row('floor', FLOOR), row('post', block(.75, 1.9, 0, .95, 2.1, 2.5)), start=(1.3, 2, 0), doors=[d]))


def test_a_ladder_joins_two_floors():
    rungs = [block(5, 2.8, z, 5.05, 3.3, z+.04) for z in np.arange(.3, 2.9, .3)]; poles = [block(5, y, 0, 5.05, y+.05, 3.2) for y in (2.75, 3.3)]; r = row('a ladder', *rungs, *poles); r['climbs'] = layout.rungs(r['drawn'][0][1], r['members']); assert len(r['climbs']) == 1
    loft = row('loft', block(5.1, 0, 2.5, 12, 6, 2.8)); assert kinds(place(row('floor', FLOOR), loft, r)) == [] and 'no way' not in kinds(place(row('floor', FLOOR), loft, r))


def test_a_louvred_shutter_is_no_ladder():
    slats = [block(5, 2.8, z, 5.05, 3.3, z+.015) for z in np.arange(.3, 2., .085)]; r = row('a shutter', *slats); assert not layout.rungs(r['drawn'][0][1], r['members'])


def test_a_way_is_cut_out_of_coarse_solids():
    m = Mesh(); m.solid((3, 0, 1.6), (.3, 3, 1.), 0.); m.solid((3, 0, 3.3), (.3, 3, 1.), 0.); assert ways.clear(m, [(0, 0, 0), (6, 0, 1.2)], .9, 1.9) == 1 and len(m.boxes) == 1 and m.hulls
    assert all(ways.common(P, ways.prism((0, 0, 0), (6, 0, 1.2), .88, .08, 1.88)) is None for P in ways.bodies(m))


def test_upright_solids_stay_upright():
    m = Mesh(); m.solid((3, 0, 1.), (.3, 3, 2.), 0.); assert ways.clear(m, [(0, 0, 0), (6, 0, 1.2)], .9, 1.9, upright=.3) == 1 and m.hulls and all(len(np.unique(np.round(h[:, 2], 4))) == 2 for h in m.hulls)


def ring(r=.5, n=24, x=0.):
    m = Mesh(); A = np.linspace(0, math.tau, n+1); G = np.array([[(x+d, q*math.cos(a), 1.5+q*math.sin(a)) for d, q in ((0, r), (.06, r), (.06, r+.1), (0, r+.1))] for a in A]); m.grid('wood', G, np.zeros((*G.shape[:2], 2))); return m


def drum(R=2., hole=.5):
    """A round wall with a round hole through it at the height 1.5, its reveal half a metre deep."""
    A = np.linspace(-1.2, 1.2, 49); Z = np.linspace(0, 3, 31); G = np.array([[(R*math.cos(a)-R, R*math.sin(a), z) for z in Z] for a in A]); T = []
    for i in range(48):
        for j in range(30):
            q = [G[i, j], G[i+1, j], G[i+1, j+1], G[i, j+1]]
            if math.hypot(np.mean([p[1] for p in q]), np.mean([p[2] for p in q])-1.5) > hole: T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array(T)


def test_a_flat_frame_on_a_round_wall_is_seen_and_a_bent_one_is_not():
    wall, out = drum(), (1, 0, 0); flat = ring(x=.003); bent = seat.frame(Mesh(), flat, wall, out); tris = lambda m: np.concatenate([np.asarray(r[0]) for R in m.parts.values() for r in R])
    def see(T): r = dict(name='house', drawn=[('clay', wall), ('wood', T)], solids=[], members=layout.members([('clay', wall), ('wood', T)])[1]); said = []; layout.fittings(dict(rows=[r], earth=None, water=None, doors=[]), lambda kind, *a, **k: said.append(kind)); return said
    assert see(tris(flat)) == ['off its wall'] and see(tris(bent)) == [] and see(tris(flat)+[.5, 0, 0]) == ['floats']
    with pytest.raises(ValueError): seat.on((0, 0, 9), wall, out)
    p, n = seat.on((0, 1.2, 1.), wall, out); assert abs(math.hypot(p[0]+2, p[1])-2) < .02 and n[1] > .4


def test_islands_of_a_skin_go_and_the_body_stays():
    m = Mesh(); b = skin(block(0, 0, 0, 5, 5, 3)); i = skin(block(7, 0, 1, 7.4, .4, 1.4)); m.tris('clay', np.concatenate((b, i)), np.zeros((24, 3, 2))); assert seat.crumbs(m) == 1 and m.count == 12 and m.bounds()[1][0] == 5


def test_a_room_in_hand_is_looked_at_before_it_is_written():
    m = Mesh(); [m.box('stone', c, size) for c, size in (((6, 3, -.15), (12, 6, .3)),)]; m.solid((6, 3, -.15), (12, 6, .3)); d = dict(name='in', at=(0, 3, 0), arrival=(1.2, 3, 0)); got = lambda: [f['kind'] for f in layout.looked(layout.space('hall', [layout.piece('hall', m)], [d]))['found']]; assert got() == []
    m.box('stone', (1.0, 3, 1.), (.2, .2, 2.)); m.solid((1.0, 3, 1.), (.2, .2, 2.)); assert 'in the door' in got() or 'door shut in' in got()


def test_one_dives_under_a_ledge():
    """Two pools joined by a passage whose roof is under the water: the far bank is reached by swimming through."""
    bed = block(0, 0, -2.5, 12, 6, -2.2); near = block(0, 0, -2.2, 2, 6, .3); far = block(10, 0, -2.2, 12, 6, .3); ledge = block(5, 0, -.2, 7, 6, 2.5); steps = [block(a, 0, -2.2, b, 6, z) for a, b, z in ((2, 2.5, -.1), (2.5, 3., -.5), (3., 3.5, -.9), (9.5, 10, -.1), (9., 9.5, -.5), (8.5, 9., -.9))]
    def reach(ledge):
        s = place(row('bed', bed, near, far, ledge, *steps), start=(1, 2, .3)); s['water'] = lambda x, y: np.zeros(len(x)); w = layout.ways(s); P = w.W.P[w.main]; return bool(((P[:, 0] > 10.5) & (abs(P[:, 2]-.3) < .1)).any())
    assert reach(ledge) and not reach(block(5, 0, -2.0, 7, 6, 2.5))


def test_a_flight_is_no_shelf():
    """`Flight` holds the word `light`: a stair kept its wedge only once it was no longer taken for a lamp that goods lie on."""
    from lite import shelved
    assert not shelved.carries(dict(path='a/ARGXanFlightB1DA.nif')) and shelved.carries(dict(path='a/ARGThoLight01.nif')) and shelved.carries(dict(path='a/ARGXanSkylight.nif'))


def test_a_door_case_goes_straight_down_through_a_heap():
    wall = np.array([[(0, -2, 0), (0, 2, 0), (0, 2, 3)], [(0, -2, 0), (0, 2, 3), (0, -2, 3)], [(.4, -2, 0), (.4, 2, 0), (0, 2, .5)], [(.4, -2, 0), (0, 2, .5), (0, -2, .5)]], float); leg = Mesh(); leg.box('wood', (.05, 0, 0.), (.1, .2, 2.)); end = lambda **k: seat.frame(Mesh(), leg, wall, (1, 0, 0), **k).bounds()[1][0]
    assert end(foot=.7) < .1 and end() > .3


def test_a_dive_of_nine_metres_joins_two_halls():
    """A well in each hall goes down to a passage far under the water."""
    hall = lambda a, b: [block(a, 0, -9, b, 6, -1.0)]; rock = [*hall(0, 3), *hall(9, 12), block(3, 0, -9, 9, 2, .5), block(3, 4, -9, 9, 6, .5), block(4.5, 2, -7, 7.5, 4, .5)]; s = place(row('rock', block(0, 0, -9.3, 12, 6, -9), *rock), start=(1, 3, -1)); s['lo'][2] = -12; s['water'] = lambda x, y: np.zeros(len(x))
    w = layout.ways(s); assert (w.W.P[w.main][:, 0] > 10).any()


def test_the_stepped_back_of_a_wall_is_no_stair_and_a_stair_cut_off_at_both_ends_is_one():
    """Two runs of the same ledges three metres over the floor: one is the top of an archive's wall, one its maker calls a stair."""
    ledges = [block(4+.3*i, 2, 3, 4.3+.3*i, 3.2, 3.3+.2*i) for i in range(10)]; said = lambda name: kinds(place(row('floor', FLOOR), row(name, *ledges)))
    assert said('ArchiveLWall') == [] and said('ArchiveStair') == ['flight cut off']
    d = dict(name='up', also=['up'], partner=None, at=np.array([7.2, 2.6, 5.1]), arrival=None, key=None); assert kinds(place(row('floor', FLOOR), row('ArchiveLWall', *ledges), doors=[d])) == ['flight cut off']
