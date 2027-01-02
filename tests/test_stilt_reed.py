"""The stilt and reed kit: its furnishing set names only what is held, gives rooms that differ, and its snap rule holds."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"kits/argonian-stilt-reed"), str(ROOT/"kits/core")]


def test_the_set_names_what_is_held_and_differs():
    import room
    import sets
    T = json.loads((ROOT/"kits/core/furnish/table.json").read_text())["pieces"]
    words = set(T) if isinstance(T, dict) else {p["word"] for p in T}
    flat = lambda v: [x for q in v.values() for x in q] if isinstance(v, dict) else v
    for name, g in sets.SET["groups"].items():
        for t in g["things"]:
            assert not set(flat(t["piece"]))-words, (name, t["id"], set(flat(t["piece"]))-words)
        for q in g.get("goods", []):
            for w in set(flat(q["items"])):
                room.item(w)
    for g in sets.SET["groups"]:
        for who in sets.SET["peoples"]:
            assert sets.fresh(g, who) > 20, (g, who)
    import gear
    for p in sets.SET["peoples"].values():
        assert all(hasattr(gear, f) for use in p["makes"].values() for f, _ in use)


def test_two_walks_meet_on_the_grid():
    import frame
    for l in (2.4, 4.8):
        lo, hi = frame.walk(l).bounds()
        assert lo[0] > -.12 and hi[0] < l+.12
    lo, hi = frame.deck(4.8, 4.8).bounds()
    assert np.allclose(hi[:2], 2.4, atol=.09)


def test_a_house_and_its_room_agree():
    from importlib import import_module
    house = import_module("kits.argonian-stilt-reed.house")  # Thorn also imports a module named house.
    from stock import COAST
    h = house.House(COAST, house.square(4.8, 7.2), [house.Door(0, 2.4), house.Win(1, 2.)])
    a, b = house.outside(h).bounds(), house.inside(h).bounds()
    assert b[1][2] <= a[1][2]+.02 and (np.abs(b[0][:2]) <= np.abs(a[0][:2])+.02).all()


def test_a_roof_seen_from_below_is_round_bundles_that_lie_along_it():
    """An unseen roof, steeper than any in the show and in five courses: relief under it, nothing gone through it, no fringe that hangs free and is seen on edge."""
    from stock import WATTLE, Mesh, cover
    S = lambda u, t: np.array([3.7*u, 2.9*t, 2.2+3.3*t])
    up = np.cross([3.7, 0, 0], [0, 2.9, 3.3])
    up /= np.linalg.norm(up)
    m = Mesh()
    cover.soffit(m, S, lambda u, t: up, WATTLE, [0, .19, .41, .6, .83, 1.], seed=23)
    P = np.concatenate([np.asarray(r[0], float).reshape(-1, 3) for rows in m.parts.values() for r in rows])
    deep = -(P-S(0, 0)) @ up
    assert deep.min() > -.02 and .04 < deep.max() < .20
    assert m.count < 125*3.7*np.hypot(2.9, 3.3)


def test_a_woven_wall_closes_at_every_height():
    """The last course of a withy wall reaches the top: a wall a finger higher than the row once stopped short."""
    from stock import WATTLE, Mesh, cover
    for high in (.31, .99, 1.0, 1.01, 1.7, 2.05, 3.1):
        m = Mesh()
        cover.withy(m, (.3, -1.1), (2.9, .4), .2, .2+high, WATTLE, 3)
        lo, hi = m.bounds()
        assert abs(hi[2]-.2-high) < .12 and lo[2] < .25, (high, lo, hi)


def test_a_fringe_is_solid_at_its_root_and_ragged_at_its_end():
    from sheets import strand
    a = strand.wattle(n=512)[-1]
    v0 = strand.ROWS["withy"]+strand.ROWS["under"]
    n = a.shape[0]
    row = a[int((v0+.02)*n/strand.METRES):int((v0+strand.ROWS["tuft"]-.02)*n/strand.METRES)]
    q = n//4
    for k in range(4):
        assert row[:, k*q+3:k*q+int(.05*n/strand.METRES)].mean() > .97
        assert .02 < row[:, k*q+int(.75*q):k*q+q-3].mean() < .6


def test_a_laden_boat_is_dry():
    import water
    from stock import DARK
    a, b = (water.boat(5.4, 1.3, .55, DARK, "lapped", seats=3, seed=4, deep=d) for d in (0., .13))
    assert abs(a.bounds()[1][2]-b.bounds()[1][2]-.13) < .03          # she is let down
    P = np.concatenate([np.asarray(r[0], float).reshape(-1, 3) for rows in b.parts.values() for r in rows])
    mid = P[(np.abs(P[:, 0]) < 1.) & (np.abs(P[:, 1]) < .3)]
    assert ((mid[:, 2] > .02) & (mid[:, 2] < .16)).any()          # and has boards over the water inside her


def test_the_riverside_things_stay_small():
    import riverside
    for f, a in ((riverside.creel, ()), (riverside.firering, ()), (riverside.tub, ()), (riverside.tray, ()), (riverside.driftwood, (1.3, 77)), (riverside.growth, (.11, 41, .3))):
        lo, hi = f(*a).bounds()
        assert (hi-lo).max() < 3, f.__name__


def _points(m): return np.concatenate([np.asarray(r[0], float).reshape(-1, 3) for rows in m.parts.values() for r in rows])


def test_a_lashing_goes_round_both_poles():
    """Two poles that cross at an angle no roof of the show has: rope on the near side, the far side and between, and none of it far off."""
    from importlib import import_module
    house = import_module("kits.argonian-stilt-reed.house")  # Thorn also imports a module named house.
    from stock import REED, Mesh
    a, b = np.array([1., .35, .2]), np.array([-.3, 1., .5])
    see = np.cross(a, b)
    see /= np.linalg.norm(see)
    for fine in ("near", True, False, None):
        m = Mesh()
        house.cross(m, (4.1, -2.3, 1.7), a, b, see, .045, REED, 9, fine=fine)
        P = (_points(m)-(4.1, -2.3, 1.7)) @ see
        assert P.max() > .03 and P.min() < -.05, (fine, P.min(), P.max())
        assert np.abs(P).max() < .25 and m.count <= 200, fine


def test_a_goods_shelf_says_where_its_boards_are():
    """The boards are where `store_levels` says, so that goods rows laid by it neither hang nor sink."""
    import riverside
    for h, n in ((1.31, 3), (2.07, 5)):
        P = _points(riverside.store(1.43, .33, h, n, seed=11))
        on = P[(np.abs(P[:, 0]) > .70) & (np.abs(P[:, 1]+.165) < .12)]          # clear of the poles: only boards reach there
        for z in riverside.store_levels(h, n):
            assert np.abs(on[:, 2]-z).min() < .02, (h, n, z)


def test_a_row_of_pales_stands_in_the_ground_and_follows_its_line():
    import burnt
    P = _points(burnt.pales([(0, 0), (2.7, 1.1), (3.0, 4.6)], high=1.45, seed=61))
    assert P[:, 2].min() < -.05 and 1.1 < P[:, 2].max() < 2.1
    assert P[:, 0].min() > -.7 and P[:, 0].max() < 3.8 and P[:, 1].min() > -.7 and P[:, 1].max() < 5.3
    for a, b in (((0, 0), (2.7, 1.1)), ((2.7, 1.1), (3.0, 4.6))):
        for t in (.2, .5, .8):
            q = np.array(a)*(1-t)+np.array(b)*t
            assert np.linalg.norm(P[:, :2]-q, axis=1).min() < .3


def test_cold_painter_registers_every_exported_sheet():
    """A scene import can hide omissions in the standalone painter."""
    import subprocess
    code = """
import json
import paint
costs = json.loads((paint.OUT.parent / 'cost.json').read_text())
required = {sheet for row in costs.values() for sheet in row['sheets']}
missing = required - paint.PAINT.keys()
assert not missing, missing
assert 'SrAmber' in paint.LIT
"""
    subprocess.run([sys.executable, "-c", code], cwd=ROOT/"cities/show-stilt-reed", check=True)


def test_stair_to_flush_deck_has_no_missing_top_tread():
    import frame
    for rise, run in ((1.2, 1.4), (2.4, 2.4), (1.68, 2.1)):
        stair = frame.stair(rise, run, nosing=True)
        steps = np.asarray(stair.boxes)
        ends = steps[:, 0]+steps[:, 3]/2
        starts = steps[:, 0]-steps[:, 3]/2
        assert np.isclose(ends[-1], run)
        assert np.all(starts[1:] <= ends[:-1]+1e-6)
        assert np.isclose(steps[-1, 2]+steps[-1, 5]/2, rise)
        assert np.max(np.diff(steps[:, 2])) <= .34


def test_quick_writer_detects_collision_only_changes(tmp_path):
    """Build once, reuse the file, shift a solid, then remove the file."""
    import subprocess
    code = """
import sys
from pathlib import Path
import place as p
from base import frame
p.D = Path(sys.argv[1])
(p.D/'maps').mkdir()
p.rooms.ALL = p.yards.ALL = {}
m = frame.stair(1.2, 1.4, nosing=True)
p.gather = lambda: ({}, {}, {'Stair':m}, {'Stair':None}, {})
p.records = lambda *args: []
p.shaded = p.sheets = p.cost.before_export = lambda *args: None
writes = []
def write(rows, *args):
    for row in rows:
        f = row['path']
        f.parent.mkdir(parents=True, exist_ok=True)
        f.touch()
        writes.append(f)
    return rows
p.nif.write = write
p.main(['--quick'])
p.main(['--quick'])
assert len(writes) == 1
m.boxes[0][0] += .2
p.main(['--quick'])
assert len(writes) == 2
writes[-1].unlink()
p.main(['--quick'])
assert len(writes) == 3
"""
    subprocess.run([sys.executable, "-c", code, str(tmp_path)], cwd=ROOT/"cities/show-stilt-reed", check=True)


def test_lake_piles_damage_and_collision():
    import lake
    from stock import BARK
    sound, wormed, fallen = (lake.trunk(4.2, -2.5, .47, kind, seed=8)
                             for kind in ("sound", "wormed", "fallen"))
    for m in (sound, wormed, fallen):
        assert all(h.ndim == 2 and h.shape[1] == 3 for h in m.hulls)
        assert all(np.isfinite(a).all() for arrays in m.merged().values() for a in arrays)
    assert np.allclose(np.ptp(sound.hulls[0][:, 2]), 6.7)
    assert np.ptp(fallen.hulls[0][:, 0]) > 6
    assert not np.allclose(sound.merged()[BARK.mat][0], wormed.merged()[BARK.mat][0])


def test_lake_bay_leaves_the_lift_clear():
    import lake
    import shapely
    import pytest
    hole = (-.74, -.92, .74, .92)
    m = lake.bay(7.2, 4.8, hole, seed=19)
    supports = shapely.union_all([shapely.MultiPoint(h[:, :2]).convex_hull for h in m.hulls])
    assert supports.intersection(shapely.box(*hole)).area < .001
    assert abs(supports.area - (7.2*4.8 - 1.48*1.84)) < .01
    with pytest.raises(ValueError):
        lake.bay(opening=(-1., -2.4, 1., 1.))


def test_lake_row_distinct_and_fits_another_plan():
    import lake
    import house
    fronts = [lake.narrow(i, 4.6, 6.2) for i in range(5)]
    assert len({tuple(h.openings) for h in fronts}) == 5
    for h in fronts:
        assert house.under(h, 0, 0) > house.under(h, 2.2, 0) > 2*h.high-.2
        assert h.up[2] < 2.3
        assert len(h.doors()) == 1


def test_lake_hoist_and_drinking_house_expand_without_changing_entry_side():
    import lake
    import pytest
    for w,d in ((4.2,4.2),(5.4,7.2)):
        h = lake.crane_house(w,d)
        assert h.doors()[0][1][:2] == pytest.approx((0., -d/2))
        assert h.hatch[1]+d/2 > 1.7
        tap = lake.taproom(w+3,d+1.2)
        assert tap.doors()[0][1][:2] == pytest.approx(((w+3)/2,0.))
    with pytest.raises(ValueError):
        lake.crane_house(hatch=(-1.,-1.,1.,1.))


def test_shop_tie_beams_clear_the_stair_even_when_they_have_no_collision():
    import lake
    for w, d in ((4.2,5.4), (4.6,6.2)):
        h = lake.narrow(2,w,d)
        x,y,X,Y = h.up
        low = np.array([x,y+.05,h.high-.96])
        high = np.array([X-.09,Y-.05,h.high+.16])
        for triangles,*_ in lake.lintels(h).merged().values():
            overlap = (triangles.max(axis=1)>low) & (triangles.min(axis=1)<high)
            assert not overlap.all(axis=1).any()


def test_distant_post_binding_round_at_game_detail():
    import lake
    import weave
    from stock import REED
    with weave.seen(False):
        tree = lake.trunk(top=5.45)
        rail = lake.shop_stair()
    cord = tree.merged()[REED.mat][0]
    # A chord across the bark disappears from the water approach.
    midpoints = cord.mean(axis=1)
    assert np.linalg.norm(midpoints[:,:2],axis=1).min() > .52*.93-.012
    assert rail.count < 6000


def test_stair_well_has_inward_brick_faces_on_both_returns():
    import old
    hatch = (-2.10, -1.10, -.45, 2.65)
    vault = old.vault(hatch=hatch)
    points, uv, _, normals = vault.merged()[old.BRICK]
    for y, sign in ((hatch[1], 1), (hatch[3], -1)):
        side = (np.isclose(points[:, :, 1], y).all(axis=1)
                & (points[:, :, 2].max(axis=1) <= 0)
                & (points[:, :, 0].max(axis=1) <= hatch[2]+.001))
        assert side.any()
        assert (normals[side, :, 1]*sign > .99).all()
        np.testing.assert_allclose(uv[side], points[side][:, :, (0, 2)]/4)


def test_slip_collision_supports_both_paths_and_leaves_keel_open():
    import shore
    slip = shore.rungs(7.4, 2.1, 1.85, 3)
    assert len(slip.hulls) == 2
    for sign, hull in zip((-1, 1), slip.hulls):
        assert (hull[:, 1]*sign > .45).all()
        assert np.isclose((hull[:, 2]-hull[:, 0]*.25).max(), .165)


def test_fine_eaves_use_more_bundles_on_the_same_plan():
    from dataclasses import replace
    from house import House, square, outside
    from stock import COAST
    h = House(COAST, square(4.2, 5.4), [], roof="flare")
    coarse, fine = outside(h), outside(replace(h, fine_eaves=True))
    assert coarse.count < fine.count < 40000
    for a,b in zip(coarse.hulls, fine.hulls, strict=True):
        np.testing.assert_allclose(a,b)


def test_guard_quilts_stay_between_the_rails_and_short_of_the_pillow():
    import gear
    for length, seed in ((.94, 7), (1.31, 13)):
        quilt = gear.sling_cover(length, seed)
        low, high = quilt.bounds()
        assert min(low[1], -high[1]) > -.36
        assert -.94 < low[0] < high[0] < .63
        assert low[2] < .44 and high[2] < .60
        assert quilt.count <= 6000


def test_bank_roots_keep_the_same_dressed_bearing():
    import lake
    from stock import BARK
    def vertices(bank):
        m = lake.trunk(seed=2, buttressed=bank)
        assert m.count < 2500
        return m.merged()[BARK.mat][0].reshape(-1,3)
    front, rear = vertices(False), vertices(True)
    np.testing.assert_allclose(front[front[:,2]>2.5], rear[rear[:,2]>2.5])
    assert not np.array_equal(front[front[:,2]<.5], rear[rear[:,2]<.5])
