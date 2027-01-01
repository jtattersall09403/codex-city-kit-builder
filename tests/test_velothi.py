"""Small mesh and placement checks independent of any game data."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "kits/velothi-stone"))
import vs_hall as hall
import vs_made as made
import vs_set as finish
import vs_stock as stock
import vs_tower as tower


def test_scaled_bridge_carries_its_collision():
    m = made.planks(4., rise=1.)
    n = finish.part(made.planks, 4., rise=1., scale=.8, colours={stock.PLANK: (.9, .8, .7)})
    np.testing.assert_allclose(n.bounds(), np.array(m.bounds())*.8)
    np.testing.assert_allclose(n.hulls, np.array(m.hulls)*.8, atol=.00051)
    np.testing.assert_allclose(n.merged()[stock.PLANK][2], m.merged()[stock.PLANK][2]*(.9,.8,.7))
    with pytest.raises(ValueError):
        finish.part(made.tablet, scale=0)


def test_tower_finish_preserves_snaps():
    original = tower.stack("A", 8., ["AAAD","SSSS"])
    parts, refs = finish.finish("Damp", original, {stock.WALL:(.7,.8,1.)})
    assert refs == [("Damp"+k, *pose) for k, *pose in original[1]]
    assert all(k in parts for k, *_ in refs)


@pytest.mark.parametrize("width", list(hall.SECTION))
def test_vault_has_continuous_stone_uv(width):
    m = hall.bay(width)
    p, uv, *_ = m.merged()[stock.WALL]
    roof = p[:,:,2].min(1) > hall.SPRING + .02
    assert roof.any()
    dist = lambda t: np.linalg.norm(t-np.roll(t,1,axis=1),axis=-1)
    np.testing.assert_allclose(dist(p[roof]), 4*dist(uv[roof]), atol=1e-6)


@pytest.mark.parametrize("drop", [4.7, 6.8, 10.3])
def test_silk_clears_taper(drop):
    m = made.banner(1.38, drop, torn=True)
    cloth = m.merged()[stock.CLOTH][0]
    assert (-cloth[..., 1]+.05*cloth[..., 2]).min() > .1
    assert cloth[..., 2].min() < -.9*drop
    assert m.bounds()[1][1] >= .35


def test_drift_grit_stays_at_the_floor():
    outline = [(-1.,-1.), (1.,-1.), (1.,1.), (-1.,1.)]
    depth = lambda x, y: .05*x
    bare = hall.drift(outline, depth, solid=False)
    wind = hall.drift(outline, depth, solid=False, grit=200)
    grains = wind.merged()[stock.ASH][0][bare.count:]
    assert len(grains) > 0
    assert grains[..., 2].min() >= -.015
    assert grains[..., 2].max() <= 0
    assert not wind.hulls


def test_well_reaches_the_bottom():
    m = hall.well_bay(depth=4.)
    p = m.merged()[stock.FLOOR][0]
    assert np.isclose(p[...,2].min(), -4.)
    flags = p[p[:,:,2].min(1) == 0.]
    assert len(flags) > 12
    assert np.linalg.norm(flags[:,:,:2] - [0,1.5],axis=2).min() > .999
    assert len(m.hulls) >= 48


def test_salt_keeps_tower_collision():
    make = lambda: tower.storey(8, "SPAS")
    a, b = make(), finish.tide(make, -.5, seed=7)()
    assert b.count > a.count
    for box, wet in zip(a.boxes, b.boxes, strict=True):
        for before, after in zip(box, wet):
            np.testing.assert_allclose(before, after)


def test_salt_cuts_large_faces_without_an_overlapping_skin():
    wall = stock.Mesh()
    wall.quad(stock.WALL, (0, 0, 0), (6, 0, 0), (6, 0, 4), (0, 0, 4))
    wet = stock.Mesh()
    finish._salt(wet, stock.WALL, *wall.merged()[stock.WALL], -2.4, 1.)
    area = 0.
    for mat, (p, uv, c, n) in wet.merged().items():
        assert np.all(p[..., 1] == 0)
        a = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
        assert (a[:, 1] < 0).all()
        area += -.5*a[:, 1].sum()
        assert np.all(abs(np.linalg.det(uv[:, 1:]-uv[:, :1])) > 1e-10)
    assert area == pytest.approx(24.)
    salt, _, rgb, _ = wet.merged()[stock.ASH]
    assert np.all(abs(salt[..., 2]-2.4-.465) < .44)
    assert np.ptp(rgb[..., 0]) > .3


@pytest.mark.parametrize("width", [6., 6.4, 7.2])
def test_tower_stair_lands_on_floor(width):
    lower = hall.tower_room(width, up=True)
    upper = hall.tower_room(width, down=True)
    a = width/2
    stair = next(np.asarray(h) for h in lower.hulls if np.ptp(np.asarray(h)[:, 2]) > 4)
    top = stair[np.isclose(stair[:, 2], 4)]
    landing = next(b for b in upper.boxes if np.allclose(b[1:3], [a-.64, -.12]) and b[0] > 0)
    np.testing.assert_allclose(top[:, 0], landing[0]-landing[3]/2, atol=.001)


@pytest.mark.parametrize("width,count", [(6.4, 3), (8., 5)])
def test_glow_at_each_pane(width, count):
    lights = list(tower.glass(width, "SSWA"))
    assert len(lights) == count
    for point, reach in lights:
        assert width/2 < np.max(abs(point[:2])) < width/2+.15
        assert 0. < reach < 1.5


def test_quay_edges_keep_the_scale_of_the_flags():
    import vs_wall as wall
    paved = wall.paving([(0, 0), (3.8, 0), (3.8, 12), (0, 12)], gone=0, thick=.31)
    p, uv, *_ = paved.merged()[stock.FLOOR]
    high = p[..., 2].min(axis=1) > .03
    assert len(paved.boxes) >= 12
    assert high.sum() >= 24
    world_edges = np.linalg.norm((p-np.roll(p, 1, axis=1))[high], axis=-1)
    sheet_edges = np.linalg.norm((uv-np.roll(uv, 1, axis=1))[high], axis=-1)
    np.testing.assert_allclose(world_edges, 4*sheet_edges, atol=.001)


def test_pier_carries_the_arch_below_the_walk():
    import vs_wall as wall
    p = wall.pier(4.55, 1.18, 5.4)
    assert abs(p.bounds()[1][2]-5.4) < .015
    with pytest.raises(ValueError):
        wall.pier(3, 1, .1)


def test_leaning_tomb_carries_lid_and_collision():
    import vs_tomb as tomb
    angle = -.27
    a = tomb.low(h=1.55)
    b = tomb.leaning(angle, h=1.55)
    assert len(b.hulls) == len(a.boxes) + len(a.hulls)
    assert not b.boxes
    c, s = np.cos(angle), np.sin(angle)
    rot = np.array([[1., 0, 0], [0, c, -s], [0, s, c]])
    for mat, (p, uv, _, n) in a.merged().items():
        q, st, _, normal = b.merged()[mat]
        np.testing.assert_allclose(p @ rot.T, q)
        np.testing.assert_allclose(uv, st)
        np.testing.assert_allclose(n @ rot.T, normal, atol=1.e-6)


def test_root_tracks_the_opening():
    import vs_root
    a = vs_root.crown(seed=17)
    b = vs_root.crown(seed=17, crack=np.pi/2)
    p, uv, *_ = a.merged()[stock.PANEL]
    q, st, *_ = b.merged()[stock.PANEL]
    np.testing.assert_allclose(q, p[..., [1,0,2]]*[-1,1,1], atol=.001)
    np.testing.assert_allclose(st, uv)
    assert np.isfinite(uv).all()


@pytest.mark.parametrize("angle,end", [(.29, -1), (-.2, 1)])
def test_leaning_lamp_follows_the_foot_of_the_grave(angle, end):
    import vs_tomb
    h = 1.81
    m = vs_tomb.leaning(angle, lantern=end, h=h, dressed=True)
    p = m.merged()[stock.LAMP][0].reshape(-1, 3)
    c, s = np.cos(angle), np.sin(angle)
    y, z = -.34, h*.72-.28
    centre = [end*1.43, c*y-s*z, s*y+c*z]
    assert np.max(np.linalg.norm(p-centre, axis=1)) < .19
    assert np.all((p.min(axis=0) < centre) & (centre < p.max(axis=0)))


def test_star_can_read_from_aisle_or_below():
    lo, hi = made.lamp("star", drop=2.4, upright=True).bounds()
    assert hi[0]-lo[0] > .88
    assert hi[1]-lo[1] < .48
    assert lo[2] < -2.76
    assert abs(hi[2]) < .025


def test_tower_foot_has_two_solid_courses_and_a_clear_door():
    m = tower.storey(9.6, "DAAA", foot=True)
    assert len(m.boxes) == 10
    for x, y, z, w, d, h, a in m.boxes:
        assert z+h/2 == pytest.approx(.42 if z < 0 else .80)
        if y < -4.8:
            assert abs(x)-w/2 >= tower.DOOR[0]/2


def test_broken_coping_has_a_bed_under_every_stone():
    import vs_wall
    profile = [(0., 4.), (1., 4.), (1., 2.2), (2.5, 2.2), (2.5, 1.), (4., 1.)]
    wall = vs_wall.run(4., 4., thick=1.2, top=profile, coping=True)
    assert len(wall.boxes) == 8
    for x, y, z, w, depth, height, a in wall.boxes[3:]:
        bed = next(h for (l,h), (r,_) in zip(profile[::2],profile[1::2]) if l < x < r)
        assert bed-.03 <= z-height/2 <= bed
        assert w < 1.5 and depth > 1.2
    p = wall.merged()[stock.FLOOR][0]
    # Nothing bridging the drop from the first to second course.
    assert not ((p[:,:,0] > 1.2) & (p[:,:,2] >= 4.)).any()


def test_breach_tips_and_throat_fit_the_ash_bank():
    import vs_root
    for seed in (1, 4, 13):
        root = vs_root.breach(seed=seed)
        lo, hi = root.bounds()
        assert lo[0] < -.9 and hi[0] > 1.
        assert lo[2] < -.31
        for p, uv, c, normal in root.merged().values():
            assert np.isfinite(uv).all()
            assert np.isfinite(normal).all()


def test_inland_flood_preserves_the_carved_stone():
    import vs_tomb
    make = lambda: vs_tomb.leaning(.19, dressed=True)
    dry = make().merged()
    wet = finish.tide(make, -.44, inland=True)().merged()
    assert dry.keys() == wet.keys()
    for mat in dry:
        for i in (0, 1, 3):
            np.testing.assert_allclose(dry[mat][i], wet[mat][i])
    assert np.any(wet[stock.WALL][2] < dry[stock.WALL][2])


@pytest.mark.parametrize("w,h,n", [(2.42,2.19,2), (1.25,2.09,1)])
def test_drying_rail_carries_the_lower_ties(w,h,n):
    m = made.hide_rack(w,h,n)
    low = next(box for box in m.boxes if np.isclose(box[2], .35))
    np.testing.assert_allclose(low[:6], [0., -.5, .35, w+.3, .075, .075])
    fibres = m.merged()[stock.FIBRE][0].reshape(-1, 3)
    for x in np.linspace(-w/2,w/2,n+1):
        for y,z in [(-.5,.35),(0,h)]:
            assert np.min(np.linalg.norm(fibres-(x,y,z), axis=1)) < .022


@pytest.mark.parametrize("r,h,full", [(.78,.89,.93), (.74,.98,.73), (.59,.78,.55)])
def test_surface_meets_inner_staves(r,h,full):
    vat = made.vat(r,h,full)
    pos,uv,_,normals = vat.merged()[stock.ASH]
    assert np.all(normals[...,2] > 0)
    assert np.isfinite(uv).all()
    assert pos[...,2].max() < h
    rim = np.linalg.norm(pos[...,:2],axis=-1).max()
    assert .94*r < rim < 1.02*r


def test_lighting_sections_keep_each_triangle_and_solid_once():
    import vs_wall
    from collections import Counter

    def make():
        return vs_wall.paving([(-2,-3),(2,-3),(2,3),(-2,3)], seed=3, gone=0.)

    def signatures(m):
        marks = Counter((mat, *(v.tobytes() for v in tri))
                        for mat, data in m.merged().items() for tri in zip(*data))
        marks.update(("hull", h.tobytes()) for h in m.hulls)
        marks.update(("box", tuple(b)) for b in m.boxes)
        return marks

    sections = [signatures(finish.section(make, .73, far=s)) for s in (False, True)]
    assert all(sections)
    assert signatures(make()) == sections[0] + sections[1]


def test_raw_hide_has_two_sides_and_a_cut_edge():
    rack = made.hide_rack(1.55, 2.46, 1, 21)
    empty = made.hide_rack(1.55, 2.46, 1, 21, empty=True)
    assert stock.ASH not in empty.merged()
    assert stock.FIBRE in empty.merged()
    triangles, uv, colour, normals = rack.merged()[stock.ASH]
    side = np.array([0., .35-2.46, .5])
    side /= np.linalg.norm(side)
    facing = normals @ side
    assert (facing > .85).any() and (facing < -.85).any()
    edges = np.diff(triangles[:, [0, 1, 2, 0]], axis=1)
    across = np.abs(edges @ side)
    assert np.count_nonzero(np.isclose(across, .036, atol=1e-5)) > 60
    assert np.isfinite(uv).all()
    assert np.ptp(colour) > .5


def test_vat_has_one_unbroken_liquid_surface():
    from collections import Counter

    m = made.vat(.74, .98, .73)
    tri = m.merged()[stock.ASH][0].round(5)
    edges = Counter(tuple(sorted((tuple(p), tuple(q)))) for t in tri for p,q in zip(t,np.roll(t,1,axis=0)))
    assert set(edges.values()) == {1, 2}
    # Every free edge lies on the inside of the tub, including the
    # straight parts of the fourteen-sided rim between its corners.
    rim = [p for edge,n in edges.items() if n == 1 for p in edge]
    assert len(rim) == 2*4*14
    assert np.linalg.norm(np.array(rim)[:,:2],axis=1).min() > .90*.74


def test_half_empty_vat_carries_feet_only_at_fill_height():
    from shapely.geometry import MultiPoint, Point
    m = made.vat(.59, .78, .55)
    assert not m.boxes
    centre = [p for p in m.hulls if MultiPoint(p[:,:2]).convex_hull.contains(Point(0.,0.))]
    assert len(centre) == 1
    assert np.isclose(centre[0][:,2].max(), .78*.55)
    assert np.isclose(max(p[:,2].max() for p in m.hulls), .78)


def test_burn_opens_the_sheet_without_moving_its_supports():
    corners = [(-3, 0, 5), (3, 0, 4), (3, 0, 1), (-3, 0, 1)]
    intact, charred = [made.silk(corners, burnt=b, n=24).merged() for b in (False, True)]
    np.testing.assert_array_equal(intact[stock.TRIM][0], charred[stock.TRIM][0])
    cloth = charred[stock.SILK]
    assert .75 < len(cloth[0])/len(intact[stock.SILK][0]) < .95
    assert cloth[2].min() < .2
    for p in corners:
        assert np.linalg.norm(cloth[0]-p, axis=-1).min() < 1e-5
    assert all(np.isfinite(x).all() for x in cloth)


def test_growth_clings_to_the_face_and_never_blocks_the_path():
    import vs_green
    for span, drop in ((.6, 1.), (1.4, 2.5), (2.5, 4.)):
        m = vs_green.fringe(span, drop, 24)
        lo, hi = m.bounds()
        assert lo[1] >= -.55 and hi[1] >= -.06
        assert lo[2] == pytest.approx(-drop)
        assert not m.boxes and not m.hulls
        assert set(m.parts) == {stock.FIBRE}


@pytest.mark.parametrize("radius", [5.7, 6.15, 7.6])
def test_pit_courses_continue_through_the_last_joint(radius):
    import vs_pit as pit
    corners = [pit.ray(i+.5)*radius/np.cos(pit.STEP/2) for i in range(16)]
    walls = [pit._Course(a, corners[i-1], 10., i) for i, a in enumerate(corners)]
    for i, wall in enumerate(walls):
        uv = wall.uv(np.array([wall.L]), np.array([2.]), stock.WALL)
        other = walls[i-1].uv(np.array([0.]), np.array([2.]), stock.WALL)
        np.testing.assert_allclose(uv-other, np.round(uv-other), atol=1e-6)


def test_web_hem_has_a_continuous_thread_at_each_crossing():
    corners = [(-3, 0, 5), (3, 0, 4), (3, 0, 2), (-3, 0, 2)]
    m = made.silk(corners, bound=True, n=10).merged()
    line = m[stock.TRIM][0].reshape(-1, 3)
    cloth = m[stock.SILK][0].reshape(-1, 3)
    for x in np.linspace(-3., 3., 11):
        pts = cloth[np.isclose(cloth[:, 0], x)]
        hem = pts[pts[:, 2].argmin()]
        assert np.linalg.norm(line-hem, axis=-1).min() < .016


def test_worn_treads_keep_the_flight_and_bear_on_both_sides():
    import vs_wall as wall

    straight = wall.stair(2.45, 27, .25, .30, seed=2)
    floor = wall.stair(2.45, 27, .25, .30, seed=2, worn=True)
    for before, after in zip(straight.hulls, floor.hulls, strict=True):
        np.testing.assert_allclose(before, after)
    p = floor.merged()[stock.FLOOR][0]
    n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    for sign in (-1, 1):
        rising = (n[:, 2] > 0) & (p[:, :, 0].mean(1)*sign > 0)
        # Project the worn tops to plan. Each covers almost half the flight.
        assert .5*n[rising, 2].sum() > 1.12*27*.30


def test_salt_colonies_face_out_of_the_host():
    import vs_tide

    m = stock.Mesh()
    vs_tide.bloom(m, np.array([[x, 0., .6] for x in range(12)]), [0., -1., 0.], 78)
    p = m.merged()[stock.ASH][0]
    n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    assert (n[:, 1] < 0).all()


def test_removable_shaft_keeps_the_same_collision():
    import vs_tide

    def vault():
        return vs_tide.bay(seed=15, floor=False, split=True)

    joined = hall.well_bay(lip=.78, seed=45, shell=vault())
    shaft = hall.well_bay(lip=.78, seed=45, shell=stock.Mesh())
    arcade = vault()
    assert max(shaft.count, arcade.count) < 40000
    assert joined.count == shaft.count + arcade.count
    for key in ("boxes", "hulls"):
        separate = getattr(arcade, key) + getattr(shaft, key)
        for before, after in zip(getattr(joined, key), separate, strict=True):
            np.testing.assert_allclose(before, after)


def test_crust_fits_the_cart_track():
    import vs_captain

    bed = vs_captain.silt(21)
    crust = vs_captain.silt(21, cracked=True)
    assert not crust.boxes and not crust.hulls
    for m in (bed, crust):
        assert 0 < m.count <= 40000
        p, uv, c, n = m.merged()[stock.ASH]
        assert all(np.isfinite(a).all() for a in (p, uv, c, n))
        assert p[:, :, 1].min() >= 0 and p[:, :, 1].max() <= 21
    assert p[:, :, 2].min() < 0 < p[:, :, 2].max() < .14


@pytest.mark.parametrize("r,h,full", [(.71,.94,.83), (.59,.78,.55), (.78,.89,.93), (.74,.98,.73)])
def test_walk_sees_all_of_the_vat_surface(r,h,full):
    from lite import walked
    t = made.vat(r,h,full).merged()[stock.ASH][0]
    assert len(walked.plain(t)) == len(t)


def test_fallen_slabs_keep_grain_along_the_arris():
    import vs_wall
    m = vs_wall.fall(.9, 9, 10, spalled=True)
    assert set(m.parts) == {stock.FLOOR}
    assert m.count < 6000
    assert m.hulls
    p, uv, _, _ = m.merged()[stock.FLOOR]
    lengths = np.linalg.norm(p-np.roll(p, 1, axis=1), axis=-1)
    grain = np.linalg.norm(uv-np.roll(uv, 1, axis=1), axis=-1)*4
    # The bevel narrows the top. The large flat surfaces still have a
    # four-metre repeat in both directions, even on tilted slabs.
    q = lengths > .35
    assert q.any()
    assert np.percentile(abs(grain[q]-lengths[q])/lengths[q], 90) < .20


@pytest.mark.parametrize("radius,count", [(1.6, 48), (1.81, 60)])
def test_dralas_inlay_clears_the_bronze_band(radius, count):
    import vs_dralas
    import vs_mound

    band = vs_mound.tide_ring(radius)
    border = vs_dralas.crossing_tiles(radius+.235, count)
    assert 0 < border.count <= 6000
    assert not border.boxes and not border.hulls
    outside = max(np.linalg.norm(p[..., :2], axis=-1).max()
                  for p, *_ in band.merged().values())
    p, uv, c, n = border.merged()[stock.FLOOR]
    assert all(np.isfinite(a).all() for a in (p, uv, c, n))
    assert np.linalg.norm(p[..., :2], axis=-1).min() > outside
    assert p[..., 2].min() < 0 < p[..., 2].max() < .016


@pytest.mark.parametrize("seed", range(3))
def test_pier_returns_stay_in_the_uncarved_field(seed):
    import vs_relief

    pier = vs_relief.chipped_pier(seed)
    assert set(pier.parts) == {stock.TRIM}
    assert 0 < pier.count <= 6000
    p, uv, c, n = pier.merged()[stock.TRIM]
    assert all(np.isfinite(a).all() for a in (p, uv, c, n))
    assert stock.row("plain", 1) < uv[..., 1].min()
    assert uv[..., 1].max() < stock.row("plain", 0)
    assert p[..., 1].min() < -.17
    assert p[..., 0].min() < -.28 and p[..., 0].max() > .28


def test_riders_lip_leaves_a_clear_door():
    import vs_rider

    lip = vs_rider.lip()
    assert lip.count <= 6000
    points = np.concatenate([p.reshape(-1, 3) for p, *_ in lip.merged().values()])
    assert points[:, 2].max() > 3.4
    assert not np.any(
        (points[:, 2] > .01) & (points[:, 2] < 2.2) & (abs(points[:, 0]) <= .75))
    for m in (vs_rider.broken_coping(), vs_rider.ruts(), vs_rider.landing(), vs_rider.stair()):
        assert 0 < m.count < 40000
        for arrays in m.merged().values():
            assert all(np.isfinite(arr).all() for arr in arrays)


def test_offering_carving_uses_the_recess_support():
    from lite import nif
    import vs_pilgrim
    import vs_tomb

    niche = vs_tomb.niche(3.5, 4.12)
    ledge = vs_pilgrim.sill()
    assert ledge.bounds()[1][2] < .82
    niche.add(ledge)
    for name, m in (("Fresh", niche), ("OfferingBowl", vs_pilgrim.brazier())):
        boxes, hulls = nif.standing(dict(path=name, parts=m.merged(), boxes=m.boxes, hulls=m.hulls))
        assert boxes or hulls
        assert m.count < 6000


def test_growth_fits_the_bank_joint():
    import vs_overgrowth
    import vs_root

    for m in [vs_overgrowth.foot(1.71, 1.54, 21), vs_overgrowth.cascade(1.24, 1.43, 33),
              vs_root.wedges()]:
        assert 0 < m.count < 6000
        assert not m.boxes and not m.hulls
        for p, uv, c, n in m.merged().values():
            assert all(np.isfinite(a).all() for a in (p, uv, c, n))
            np.testing.assert_allclose(np.linalg.norm(n, axis=-1), 1., atol=.001)


@pytest.mark.parametrize("reverse", [False, True])
def test_stepped_bank_keeps_its_local_origin(reverse):
    import vs_scarp

    m = vs_scarp.bank(91+reverse, reverse=reverse)
    low, high = m.bounds()
    assert high[0]-low[0] < 7.
    assert low[1] < 0. < high[1]
    assert not m.hulls and not m.boxes
    assert m.count < 6000


def test_tidal_band_tracks_height_around_the_well():
    shaft = hall.well_bay(lip=.78, seed=45, shell=stock.Mesh())
    p, uv, _, _ = shaft.merged()[stock.BRINE]
    exposed = np.linalg.norm(p[..., :2]-[0., 1.5], axis=2) > 1.22
    rim = exposed & (np.abs(p[..., 2]-.43) < .025)
    assert rim.sum() > 100
    np.testing.assert_allclose(uv[..., 1][rim], .25+.5*(p[..., 2][rim]-.43), atol=.006)


def test_wet_leaves_never_cross_atlas_boundaries():
    import vs_overgrowth

    leaves = vs_overgrowth.cascade(1.24, 1.43, 33)
    assert stock.LOOKS[stock.LEAF]["two"]
    _, uv, _, normals = leaves.merged()[stock.LEAF]
    tiles = np.floor(uv*4)
    assert ((tiles >= 0) & (tiles < 4)).all()
    assert (tiles == tiles[:, :1]).all()
    np.testing.assert_allclose(np.linalg.norm(normals, axis=2), 1., atol=.001)


@pytest.mark.parametrize("seed,reverse", [(103, False), (104, True)])
def test_bank_root_fits_ordinary_piece(seed, reverse):
    import vs_scarp

    m = vs_scarp.tangle(seed, reverse)
    roots = vs_scarp.tangle(seed, reverse, roots=True)
    assert roots.count < 6000
    assert stock.DARK.mat in roots.parts
    assert stock.LEAF in m.parts
    assert m.count <= 6000
    for p, uv, c, n in m.merged().values():
        assert all(np.isfinite(a).all() for a in (p, uv, c, n))


def test_fallen_tower_belt_supports_every_step_without_filling_the_centre():
    import vs_rider
    import vs_tower

    m = vs_rider.crown(8., 2, 2.2, .3, (0, 1, 3))
    half = (8.-2*vs_tower.STEP)/2
    for z, out in [(-.55, .21), (-.23, .25), (-.065, .33)]:
        def supported(x, y):
            return any(abs(x-a) <= w/2 and abs(y-b) <= d/2 and abs(c+h/2-z) < 1e-5
                       for a, b, c, w, d, h, _ in m.boxes)
        assert not supported(0., 0.)
        for angle in np.arange(4)*np.pi/2:
            for u in np.linspace(-half, half, 17):
                v = half+out-.001
                assert supported(u*np.cos(angle)-v*np.sin(angle), u*np.sin(angle)+v*np.cos(angle))


def test_chipped_well_keeps_grain_on_every_face():
    import vs_tide

    m = stock.Mesh()
    vs_tide.coping(m, np.array([0., 1.5, 0.]), 1., .78, vs_tide.rand("well45"))
    # The 24 top stones each use half a tile per metre. The largest
    # orthogonal projection retains at least 1/sqrt(3) of a face.
    for p, uv, _, _ in m.parts[stock.BRINE][-24:]:
        area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        mapped = np.abs(np.linalg.det(uv[:, 1:]-uv[:, :1]))
        assert np.all(mapped >= .144*area)


def test_farmhouse_pot_stands_on_grate_below_chain():
    """An overhead link used to catch the placement ray, lifting the pot off the fire."""
    import json
    kitchen = ROOT / "cities/show-velothi/draft/rooms/FarmHouse"
    pieces = json.loads((kitchen / "furnish.json").read_text())["things"]
    pot = next(p for p in pieces if p["id"] == "pot")
    np.testing.assert_allclose(pot["pose"][:3], [0., 0., .59], atol=.002)
    assert pot["put"]["on"] == "light-hearth"


def test_sea_courses_keep_their_returns_and_a_broken_tide_line():
    import vs_shore
    for i in range(3):
        width = 8.16+.8*i
        m = vs_shore.sea_courses(width,41+i).merged()
        p = m[stock.BRINE][0]
        cross = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        for side in (-1,1):
            end = np.isclose(p[...,0],side*(width/2-.01)).all(axis=1)
            assert end.any()
            assert (side*cross[end,0] > 0).all()
        salt = m[stock.ASH][0]
        assert salt[...,2].min() > 0
        assert salt[...,2].max() < .61
        for p,uv,_,_ in m.values():
            assert np.isfinite(p).all()
            assert (abs(np.linalg.det(uv[:,1:]-uv[:,:1]))>1e-10).all()


def test_causeway_wear_stays_close_to_the_supporting_slab():
    import vs_shore
    for i in range(5):
        flags = vs_shore.flags(471+i)
        stone = flags.merged()[stock.BRINE][0]
        assert -.05 < stone[...,2].min() < 0
        assert .02 < stone[...,2].max() < .06
        assert abs(stone[...,0]).max() < 1.9
        assert 0 <= stone[...,1].min() < stone[...,1].max() <= 4.8


@pytest.mark.parametrize("inside", [True, False])
def test_netch_hide_lacing_fits_three_detachable_courses(inside):
    import vs_hide
    from lite.cost import LIMITS
    radius, rise, wall = 4.85, 4.5, 1.1
    for course, (lo, hi) in enumerate(((0, 1), (1, 3), (3, 6))):
        seam = vs_hide.joins(radius, rise, wall, course, inside)
        assert 0 < seam.count <= LIMITS["model"]["triangles"]
        assert not seam.hulls
        parts = seam.merged()
        assert all(not stock.LOOKS[k].get("cutout") for k in parts)
        stitches = parts[stock.ASH][0]
        bottom, top = wall + rise*np.sin(np.array([lo, hi])*np.pi/18)
        assert bottom-.1 < stitches[..., 2].min() < bottom+.19
        assert top-.19 < stitches[..., 2].max() < top+.1
        if hi <= 3:
            assert not ((abs(stitches[..., 0]) < .75) & (stitches[..., 1] < 0)).any()


def test_loft_rope_at_both_ends_of_each_brace():
    import vs_farm
    xyz = vs_farm.landing_joints().merged()[stock.ASH][0].reshape(-1, 3)
    for x, side in ((-2.82, 1), (1.98, -1)):
        for y in (-.14, 2.76):
            foot = np.array([x, y, vs_farm.LEVEL-.8])
            axis = np.array([side*.64, 0., .61])
            for fraction in (.235, .754):
                distances = np.linalg.norm(xyz-foot-fraction*axis, axis=1)
                assert np.count_nonzero(distances < .15) > 1500


@pytest.mark.parametrize("span,height,seed", [(.76,6.8,6),(.86,9.4,3),(.83,4.7,5)])
def test_torn_pennon_stays_finite_through_last_course(span, height, seed):
    import vs_rider

    with np.errstate(invalid="raise", divide="raise"):
        m = vs_rider.pennon(span, height, seed)
    p, uv, col, normals = m.merged()[stock.CLOTH]
    assert all(np.isfinite(a).all() for a in (p, uv, col, normals))
    assert p[..., 2].min() < -.65*height
    assert not m.hulls and not m.boxes


def test_coastal_tide_follows_the_face_without_cutting_through_the_course():
    m = stock.Mesh()
    m.quad(stock.WALL, (0,0,-.5), (2,0,-.5), (2,0,1.1), (0,0,1.1))
    m.quad(stock.WALL, (0,0,1.1), (2,0,1.1), (2,1,1.1), (0,1,1.1))
    m.quad(stock.WALL, (0,0,3), (2,0,3), (2,0,4), (0,0,4))
    coated = stock.Mesh()
    finish._shore(coated, stock.WALL, *m.merged()[stock.WALL], 0., .3)
    surfaces = coated.merged()
    assert set(surfaces) == {stock.WALL, stock.LITTORAL, stock.BRINE}
    assert coated.count == m.count
    for p, uv, _, _ in surfaces.values():
        assert (abs(np.linalg.det(uv[:,1:]-uv[:,:1])) > 1e-8).all()
    assert np.allclose(surfaces[stock.LITTORAL][0][...,1], 0.)
    assert np.allclose(surfaces[stock.BRINE][0][...,2], 1.1)
    assert surfaces[stock.WALL][0][...,2].min() == 3.
