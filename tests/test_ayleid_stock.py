"""The same physical stock must survive different wear, colour and receiving widths."""
import sys
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture(scope="module")
def kit():
    # The show runs with its own stock, bays and works modules.
    location = Path(__file__).resolve().parents[1] / "kits" / "ayleid-white"
    paths = sys.path[:]
    names = ("spans_ay","lime_ay","stock", "bays", "works_ay", "verge_ay", "guard_ay", "reach_ay", "spring_ay","sets","halls","deposits_ay","senses_ay","arches_ay","underroad_ay","river_ay", "library_ay", "bloom_ay", "roots_ay", "processional_ay", "well_ay", "horn_ay", "knife_ay", "court_ay", "ward_ay", "atelier_ay","bath_ay","bathhall_ay","aisles_ay","fall_ay","gemin_ay","vaults_ay")
    old = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    try:
        sys.path.insert(0, str(location))
        import stock
        import works_ay
        yield stock, works_ay
    finally:
        sys.path[:] = paths
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(old)


@pytest.mark.parametrize("span,gap", [(7.32, 3.), (3.66, 1.96), (9., 4.5)])
def test_foreign_sill(kit, span, gap):
    stock, _ = kit
    part = stock.shoulder(span, gap)
    p = part.merged()[stock.WHITE][0]
    assert np.isclose(p[..., 2].max(), 0.)
    assert np.isclose(abs(p[..., 0]).max(), span/2)
    # No face or solid bridges the opening.
    assert np.all(np.abs(p[..., 0].mean(1)) >= gap/2 - 1e-6)
    for x, _, _, w, *_ in part.boxes:
        assert np.isclose(abs(x) - w/2, gap/2)


def test_palette_does_not_repaint_neighbours(kit):
    stock, works = kit
    part = works.column(6., .31, broken=3.4)
    before = part.merged()[stock.WHITE]
    tint = [.66, .92, .84]
    second = stock.finish(lambda: part, colours={stock.WHITE: tint})
    after = second.merged()[stock.WHITE]
    np.testing.assert_allclose(after[2], np.clip(before[2]*tint, 0., 1.), atol=1e-6)
    np.testing.assert_array_equal(part.merged()[stock.WHITE][2], before[2])
    np.testing.assert_allclose(after[0], before[0])
    np.testing.assert_allclose(after[1], before[1])
    np.testing.assert_allclose(part.boxes, second.boxes)
    with pytest.raises(ValueError):
        stock.finish(lambda: part, colours={stock.WHITE: [-1, 0, 1]})


def test_spent_keystones_share_the_socket(kit):
    _, works = kit
    live = works.keystone(True, oval=True)
    for chip in range(3):
        spent = works.keystone(False, oval=True, chip=chip)
        np.testing.assert_allclose(spent.bounds(), live.bounds())
        np.testing.assert_allclose(spent.boxes, live.boxes)
        assert works.QUARTZ in spent.parts
        assert works.QUARTZ not in live.parts
        assert works.WELK not in spent.parts
        assert works.WELK in live.parts


@pytest.mark.parametrize("state,seed,aisle", [("whole",1,False), ("broken",2,False), ("worn",0,True)])
def test_seat_drifts_follow_the_dished_stone(kit,state,seed,aisle):
    import roots_ay
    stock, works = kit
    m = works.seats(state=state,seed=seed,aisle=aisle)
    boxes = list(m.boxes)
    # Even the narrowest chips must retain the stone's diagonal under
    # the leaf cutout. A stretched quad cuts across the twisted channel.
    faces = {f.tobytes() for f in m.merged()[stock.FLOOD][0]+[0.,0.,.005]}
    roots_ay.patina(m,seed=seed)
    shed, uv, _, _ = m.merged()[stock.SHED]
    assert all(tri.tobytes() in faces for tri in shed)
    assert np.any(uv[...,0]>.5)
    if aisle:
        assert np.min(abs(shed[...,1]))>m.seat_aisle
    np.testing.assert_array_equal(m.boxes,boxes)
    assert m.count<=6000 and len(m.parts)<=9


def test_seat_runner_stays_in_broken_wedge(kit):
    _, works = kit
    for seed in range(3):
        runner = works.cascade(seed, rows=8, r0=9.1)
        points = np.concatenate([r[0].reshape(-1,3) for r in runner.merged().values()])
        assert np.max(np.abs(np.arctan2(points[:,1],points[:,0]))) < np.pi/24
        assert np.ptp(points, axis=0).max() < 7.
        assert not runner.boxes and not runner.hulls


def test_light_crowd_limits_spill(kit):
    from types import SimpleNamespace
    import reach_ay
    _, works = kit
    lamps = [dict(at=(3.*np.cos(a),3.*np.sin(a),2.), radius=6.5)
             for a in np.arange(7)*np.pi*2/7]
    hall = SimpleNamespace(lights=lamps, fires=[], refs=[("post",0.,0.,0.,0.)],
                           PIECES={"post":works.column(4.5,.35)})
    assert reach_ay.crowd(lamps)
    assert list(reach_ay.reaching(hall))
    reach_ay.fit(hall)
    assert not reach_ay.crowd(lamps)
    assert not list(reach_ay.reaching(hall))
    assert all(1. <= q["radius"] <= 6.5 for q in lamps)


def test_offering_apron_and_crystal_socket(kit):
    stock, _ = kit
    import spring_ay
    for rise, width in ((1.,6.),(.6,4.5)):
        apron = spring_ay.apron(width=width, rise=rise)
        np.testing.assert_allclose(apron.bounds()[1], (width/2,1.9,rise))
    for height,point in ((1.02,1.25),(.82,.9)):
        flower = spring_ay.flower(height=height,point=point)
        tip = flower.merged()[stock.WELK][0].reshape(-1,3)[:,2].max()
        assert tip == pytest.approx(height+.21+point)
        assert flower.bounds()[0][2] == pytest.approx(0.)


def test_loose_goods_fit_their_stated_bearing(kit):
    import json
    root = Path(__file__).resolve().parents[1]
    held = json.loads((root/"kits/core/furnish/held.json").read_text())["things"]
    import sets
    for name, group in sets.SETS.items():
        for key, items, _, _ in group:
            if not items:
                continue
            top = sets.PIECES[key][4]
            for item in items:
                x, y, z = held[item]["size"]
                assert all(a <= b for a,b in zip(sorted((x,y)),sorted(top[:2]))), (name,key,item)
                if key == "press":
                    assert z <= .385, (name,item)


def test_rotated_reading_floor(kit):
    import sets
    from halls import Place
    stock, works = kit
    floor = Place("two landings")
    for index in range(2):
        floor.add(sets.reading(f"bay{index}-"), (index*20,0,2), np.pi/4)
    assert len({t["id"] for t in floor.things}) == 8
    assert len({t["id"] for t in floor.lights}) == 2
    for zone in floor.zones:
        np.testing.assert_allclose(np.subtract(zone["hi"],zone["lo"]),
                                   [13.85/np.sqrt(2)]*2+[3])
    press = floor.PIECES["AyTomePress"]
    bound = press.merged()[stock.BOOK][0].reshape(-1,3)
    assert not np.any((bound[:,2] > 1.095) & (bound[:,2] < 1.51))
    assert len(bound) and press.count < works.bookcase(seed=9).count


@pytest.mark.parametrize("angle", [-.82, .82])
def test_closed_tread_joints_around_a_bend(kit, angle):
    import deposits_ay as D
    length = 4.2
    radius = length/angle
    run = D.run(length, bend=angle)
    stairs = [block for block in run.hulls if block[:,2].max() == 0]
    assert len(stairs) == 6
    for i, block in enumerate(stairs):
        for t in (angle*i/6, angle*(i+1)/6):
            for x in (-1.4, 1.4):
                edge = ((radius+x)*np.cos(t)-radius, (radius+x)*np.sin(t), 0.)
                assert np.min(np.linalg.norm(block-edge, axis=1)) < .0008


def test_orma_niches_leave_one_measured_pair(kit):
    import sets
    from halls import Halls
    room = Halls("test")
    for n in range(5):
        sets.furnish_orma(room, f"shelf-{n}", "niche" if n == 2 else "empty_niche", 0., 3.*n, -n)
    assert len(room.loose) == 1 and not room.lights and not room.fires
    shoes, = room.loose
    assert shoes["put"] == {"on": "shelf-2"}
    assert shoes["items"] == ["Skyrim.esm:0E80A8"]*2
    width, depth, height = room.things[2]["top"]
    assert width >= 2*.35 and depth >= .42
    assert np.isclose(room.PIECES["AyOrmaNiche"].bounds()[1][2], height)


def test_river_counter_and_court(kit):
    import river_ay as yard
    from halls import Place
    for width, depth in [(2.35,.82), (3.25,.92)]:
        counter=yard.weighing(width,depth)
        assert counter.bounds()[1][2] == pytest.approx(.93)
        assert counter.count < 6000
    p=yard.yard(Place("ford"),0.,0.,.5,shade=False,prefix="ford-")
    assert "AyRiverMat" not in [r[0] for r in p.refs]
    assert all(t["id"].startswith("ford-") for t in p.things+p.furn)
    assert {g["put"]["on"] for g in p.loose} == {"ford-drum-table","ford-weighing"}
    for piece in p.things:
        assert piece["at"][2] == pytest.approx(.545)
        if piece["top"]:
            assert p.PIECES[piece["key"]].bounds()[1][2] == pytest.approx(piece["top"][2])


def test_household_groups_recombine(kit):
    from halls import Place
    from underroad_ay import furnish
    from collections import Counter

    def kitchen(seed):
        return furnish(Place("inn"), "kitchen", 0, 0, seed=seed).loose

    first = kitchen(5)
    assert first == kitchen(5) and first != kitchen(7)
    assert [Counter(g["items"]) for g in first] == [Counter(g["items"]) for g in kitchen(None)]
    h = furnish(Place("inn"), "lodgers", 0, 0)
    assert all(t["put"]["in"] == "zone:lodgers" for t in h.furn)
    inn = furnish(Place("inn"), "landing", -3, 0)
    furnish(inn, "lodgers", 0, 0)
    assert next(t for t in inn.furn if t["id"] == "night")["put"]["in"] == "zone:landing"


def test_causeway_has_footing_beyond_the_road(kit):
    """A traveller can reach both the cornice and the exposed joist ends."""
    import arches_ay as road

    def supports(boxes, point):
        return any(angle == 0 and all(abs(v-c) <= size/2 + 1.e-6
                                     for v, c, size in zip(point, b[:3], b[3:]))
                   for *b, angle in boxes)

    span, loft = road.bridge(), road.loft()
    for sign in (-1, 1):
        for x in (-3., 0., 3.):
            assert supports(span.boxes, (x, sign*3., 5.53))
            assert not supports(span.boxes, (x, sign*3.10, 5.53))
        for x in np.arange(-road.LX+.3, road.LX, .98):
            assert supports(loft.boxes, (x, sign*3.17, -.04))
            assert not supports(loft.boxes, (x+.38, sign*3.17, -.04))


def test_bindings_keep_their_length_on_a_steep_bank(kit):
    import library_ay as library
    x, y = np.meshgrid(np.arange(-20.,21.),np.arange(-20.,21.),indexing="ij")
    # Both planes stay above the soil, giving the same random draws.
    def edges(gradient):
        grid = np.stack((x,y,100+gradient*x),axis=-1)
        pieces = library.bindings(grid, -1, count=20).parts[library.BOOK]
        result = []
        for top, *_ in pieces[::5]:
            a,b,c = top[0]
            assert abs((b-a)@(c-b)) < 1e-6
            result.append([np.linalg.norm(b-a), np.linalg.norm(c-b)])
        return np.array(result)
    assert edges(0).shape == (20,2)
    np.testing.assert_allclose(edges(0), edges(4), atol=1e-6)


def test_twisted_bank_uses_metric_soil_on_both_faces(kit):
    import library_ay as library
    m = library.Mesh()
    q = np.array([[6.,-8.,0.], [6.625,-8.,.25], [6.625,-7.375,2.], [6.,-7.375,.8]])
    library._tread(m, q, .7, np.random.default_rng(0))
    assert library.BOOK not in m.parts
    faces = m.parts[library.TRACK]
    assert len(faces) == 2
    for p, uv, *_ in faces:
        def lengths(points):
            return np.linalg.norm(points-np.roll(points,1,axis=1),axis=-1)
        np.testing.assert_allclose(lengths(p),4*lengths(uv),atol=1e-6)


def test_takeable_reading_stock_is_reachable_and_fits(kit):
    import json
    root = Path(__file__).resolve().parents[1]
    show = root / 'cities/show-ayleid'
    floor = show / 'draft/outdoors/ReadingFloor'
    core = root / 'kits/core/furnish'
    measured = {q['id']: np.subtract(q['hi'], q['lo'])
                for q in map(json.loads, (core/'measures.jsonl').read_text().splitlines())}
    measured.update({k: v['size'] for k,v in json.loads((core/'held.json').read_text())['things'].items()})
    titles = {r['id'] for r in map(json.loads, (core/'books.jsonl').read_text().splitlines())}
    for item in titles:
        measured.setdefault(item, (.26, .32, .06))  # Explorer's fallback for unmeasured editions
    shelves = {r['id']: r for r in json.loads((floor/'room.json').read_text())['reserves']
               if r['id'].startswith('shelf-slide-')}
    items = {r['put']['on']: r for r in json.loads((floor/'furnish.json').read_text())['things']
             if r['role'] == 'goods'}
    audit = json.loads((show/'takeable.json').read_text())
    assert len(shelves) == 3
    for key, top in shelves.items():
        row = items[key]
        item, = row['items']
        assert any(r.get('item') == item and r.get('goods') == row['id'] for r in audit)
        assert np.all(np.sort(measured[item][:2]) <= np.sort(top['extent'][:2]))
    below = json.loads((show/'draft/rooms/BookTunnels/furnish.json').read_text())['things']
    copies = [(row['id'], item) for row in [*items.values(), *below]
              for item in row.get('items', ()) if item in titles]
    assert len({item for _,item in copies}) >= 24
    audited = {(r.get('goods'),r.get('item')) for r in audit}
    assert set(copies) <= audited
    desk, = [r for r in below if r.get('put',{}).get('on')=='reading-stand']
    assert desk['items']==['Skyrim.esm:0A26E6']
    # A hand must reach the dry board past the guards above and below it.
    stock, works = kit
    m = works.bookcase(seed=9, clear=(2,))
    bars = np.concatenate([p for p,*_ in m.parts[stock.BRONZE.mat]])
    assert not np.any((bars[...,2] > 1.13) & (bars[...,2] < 1.50))


@pytest.mark.parametrize("width,height", [(3.,6.35),(3.3,6.75),(2.85,5.78)])
def test_theatre_threshold_takes_the_grille(kit,width,height):
    import bloom_ay as bloom
    blank = bloom.screen(width,height)
    way = bloom.screen(width,height,door=True)
    gate = bloom.tree(width,height)
    half = width*.362
    for x,_,z,w,_,h,*_ in way.boxes:
        if z+h/2>.01 and z-h/2<2.45:
            assert abs(x)-w/2 >= half-1e-6
    assert any(abs(x)<.01 and w>=width and h>=height for x,_,_,w,_,h,*_ in blank.boxes)
    pts = gate.merged()[kit[0].METAL][0]
    assert abs(pts[...,0]).max() < half+.08
    assert pts[...,2].max() < height
    assert not gate.boxes


def test_chasing_follows_the_flags(kit):
    stock,works = kit
    for course in range(3):
        band = works.chased(course)
        p,uv,c,n = band.merged()[stock.METAL]
        assert p[...,2].min() > 0 and p[...,2].max() < .012
        assert np.isfinite(uv).all() and np.isfinite(c).all()
        assert np.min(n[...,2]) > .5
        assert band.count <= 6000 and not band.boxes


def test_foliage_lives_on_its_own_course(kit):
    import bloom_ay as bloom
    stock,_ = kit
    # A distant model needs a structural skin. The two layers of vegetation
    # are small enough to disappear separately at the distant switch.
    for seed in range(5):
        for make in [bloom.parapet,bloom.overgrowth]:
            m=make(seed)
            assert set(m.parts)=={stock.COVER}
            low,high=m.bounds()
            assert max(np.subtract(high,low)) < 7
            assert m.count*2 <= 6000


@pytest.mark.parametrize("height", [4.38, 3.75])
def test_witness_carving(kit, height):
    """Both eyelids use the face grid even after the first arm has been built."""
    import bloom_ay
    stock, _ = kit
    pieces = bloom_ay.witness(height=height, upper=True).merged()
    assert sum(len(p[0]) for p in pieces.values()) <= 6000
    points, uv, tint, normals = pieces[stock.WHITE]
    assert all(np.isfinite(a).all() for a in (points, uv, tint, normals))
    vertices = points.reshape(-1, 3)
    eyes = vertices[(abs(vertices[:, 2]/height - .856) < .009) & (vertices[:, 1] > .14)]
    for q in (-1, 1):
        assert (q*eyes[:, 0] > .045).sum() > 40
    gem = pieces[stock.WELK][0].reshape(-1, 3)
    assert abs(gem[:, 0].mean()) < .01
    assert .64 < gem[:, 2].min()/height < .66


@pytest.mark.parametrize("w,d,h,seed", [(1.16,.82,1.68,7), (1.22,.88,1.74,8)])
def test_press_mortises(kit,w,d,h,seed):
    import bloom_ay
    stock, _ = kit
    frame = bloom_ay.press(w,d,h)
    bed = bloom_ay.press_wear(w,d,h,seed)
    assert frame.boxes and not bed.boxes
    # Both angled tenons are seated across their full width. Pick the
    # exposed diagonal's head by section and height, clear of the fibres.
    wood = frame.merged()[stock.WOOD][0].reshape(-1,3)
    for hand in (-1,1):
        head = wood[(hand*wood[:,0]>.11) & (hand*wood[:,0]<.27)
                    & (wood[:,2]>h-.25) & (wood[:,2]<h) & (abs(wood[:,1])<.07)]
        assert np.ptp(head[:,1]) > .12
        assert head[:,2].min() > h-.217
        assert head[:,2].max() < h-.111
    # The narrow edge strips on the split yoke must follow their rails
    # from end to end even when the width of the bevel changes.
    lo, hi = stock.W.v("edge",[1.,0.])
    strips = [uv for p,uv,*_ in bed.parts[stock.WOOD]
              if p[...,2].min()>h-.25 and np.ptp(p[...,0])>w
              and np.all((uv[...,1]>lo) & (uv[...,1]<hi))]
    assert len(strips)==8
    for uv in strips:
        assert len(np.unique(uv[...,1]))==2
    for part,limit in [(frame,4932),(bed,6000)]:
        assert sum(len(p[0]) for p in part.merged().values()) <= limit
        for points,uv,tint,n in part.merged().values():
            assert all(np.isfinite(a).all() for a in (points,uv,tint,n))
    timber = bed.merged()[stock.WOOD][0].reshape(-1,3)
    # Both uprights pass into a runner and through the head beam.
    for hand in (1,-1):
        x = hand*(w/2-.094)
        for section in [timber[timber[:,2]<.22], timber[timber[:,2]>h-.25]]:
            assert section[:,0].min() < x < section[:,0].max()
            assert section[:,1].min() < 0 < section[:,1].max()


def test_recess_preserves_retaining_cap(kit):
    _, works = kit
    original = works.backfill()
    inset = works.backfill(depth=1.98,ledge=1.02)
    for model, offset in [(original,0.),(inset,-.51)]:
        drawn = np.concatenate([p[0].reshape(-1,3) for p in model.merged().values()])
        top = drawn[np.isclose(drawn[:,2],0),1] + offset
        assert top.min() < -1.48 and top.max() > 1.48
        assert max(b[1]+b[4]/2 for b in model.boxes)+offset == pytest.approx(1.5)
    assert inset.boxes[0][4] == pytest.approx(1.98)


@pytest.mark.parametrize("sides", [5,6,7,8,9])
def test_tapered_root_meets_across_bark_seam(kit,sides):
    """The two sides of the grain seam must be coincident at each whorl."""
    import roots_ay
    import bays
    from lite.mesh import Mesh
    stock, _ = kit
    t = np.linspace(0,1,14)
    spine = np.stack([np.sin(2*t),t*.2,t**2],1)
    m = Mesh()
    roots_ay._bark(bays.m_cover(m),spine,.22-.21*t,sides,.52,.87)
    points,uv,tint,normals = m.merged()[stock.BARK]
    xyz = points.reshape(-1,3)
    _,ids = np.unique(np.round(xyz,6),axis=0,return_inverse=True)
    triangles = ids.reshape(-1,3)
    pairs = np.stack((triangles,np.roll(triangles,-1,axis=1)),axis=-1).reshape(-1,2)
    _,counts = np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
    assert (counts == 2).all()
    assert all(np.isfinite(a).all() for a in (uv,tint,normals))
    # The triangles along a root must all take the grain the same way.
    # End caps have their own projection and follow the side grid.
    tube = uv[:2*sides*(len(t)-1)]
    edges = tube[:,1:]-tube[:,:1]
    assert (np.linalg.det(edges) < 0).all()
    steps = tube[::2,1,1]-tube[::2,0,1]
    assert (steps > 0).all()
    assert np.allclose(steps.reshape(-1,sides).sum(1),1.)


@pytest.mark.parametrize("seed,hand,height", [(0,1,5.85),(1,-1,4.69)])
def test_seat_roots_carry_their_own_weight(kit,seed,hand,height):
    import roots_ay
    from scipy.spatial import ConvexHull
    part = roots_ay.runners(seed=seed,hand=hand,height=height)
    lo,hi = part.bounds()
    assert part.hulls
    for hull in part.hulls:
        assert ConvexHull(hull).volume > 0
        assert np.all(hull>=lo-.001) and np.all(hull<=hi+.001)
    # Collision follows the descent from the crown to the lowest tread.
    assert np.ptp(np.concatenate(part.hulls)[:,2]) > 8*.42


def test_theatre_wet_edges(kit):
    stock, works = kit
    import bloom_ay as bloom

    for key in (stock.WASH, stock.SHED, stock.LOCKS):
        assert stock.LOOKS[key]["cutout"] and stock.LOOKS[key]["two"]
    for part, limit, expected in (
        (bloom.feather(), 4932, {stock.LOCKS}),
        (bloom.throat(), 6000, {stock.WASH, stock.SHED, stock.LOCKS}),
        (bloom.apron(), 6000, {stock.WASH, stock.SHED, stock.LOCKS}),
        (works.disc(n=84, separate=True), 6000, {stock.WASH, stock.SHED}),
    ):
        faces = part.merged()
        assert expected <= faces.keys()
        assert len(faces) <= 9
        assert sum(len(rows[0]) * (2 if stock.LOOKS[k].get("two") else 1)
                   for k, rows in faces.items()) <= limit


def test_theatre_entrance_bases_and_runoff(kit):
    import bloom_ay as bloom
    stock, _ = kit
    base = bloom.threshold_foot()
    p = base.merged()[stock.FLOOD][0]
    assert p[..., 2].min() < 0 < .55 < p[..., 2].max()
    assert abs(p[..., 0]).max() < .9  # clearance in the three metre bay
    assert base.boxes
    for seed in range(3):
        p, _, _, n = bloom.apron(seed=seed).merged()[stock.FLOOD]
        lip = (p[..., 1] > 1.586).all(axis=1)
        assert lip.sum() >= 80
        assert (n[lip, :, 1] > .5).all()


def test_song_door_fits_the_existing_bay(kit):
    import bloom_ay as bloom

    m = bloom.song_door()
    lo, hi = m.bounds()
    assert max(-lo[0], hi[0]) < .85
    assert hi[1] < .3
    assert 2.92 < hi[2] < 3.
    assert m.count < 6000
    assert len(m.boxes) == 1
    assert not bloom.jamb_growth().boxes


@pytest.mark.parametrize("steps", [5, 6])
def test_spiral_walking_faces(kit, steps):
    import well_ay
    stock, works = kit
    # For both flights the nose, returns and underside must preserve every
    # corner of the original bearing plane and its collision.
    old = works.spiral_step(steps*.15, steps, 1.65)
    new = well_ay.spiral(steps)
    assert len(new.boxes) == len(old.boxes) == steps
    assert new.count < 6000
    assert np.allclose(old.merged()[stock.PAVE][0], new.merged()[stock.PAVE][0][:steps*2])


@pytest.mark.parametrize("span,height", [(5.52,9.25),(6.03,10.45)])
def test_sculptor_arch_contact(kit, span, height):
    import ward_ay
    horn = ward_ay.split_arch(span,height)
    leaves = ward_ay.arch_leaves(span)
    green = ward_ay.arch_growth(span,height)
    for part in (horn,leaves,green):
        assert part.count < 6000
        assert len(part.parts)<=9
        assert all(np.isfinite(array).all() for rows in part.merged().values() for array in rows)
    assert leaves.bounds()[0][2] < 0
    assert abs(horn.bounds()[1][2]-height)<.6
    assert abs(green.bounds()[1][2]-height)<.8
    assert len(horn.boxes)>=2 and not leaves.boxes and not green.boxes


def test_mount_positions_and_clear_drain(kit):
    import court_ay
    from lite import water
    up,open_,down=[court_ay.mount(state=s) for s in ("standing","empty","fallen")]
    stock,_=kit
    for part in (up,open_,down):
        parts=part.merged()
        cost=sum(len(data[0])*(2 if stock.LOOKS[mat].get("two") else 1)
                 for mat,data in parts.items())
        assert cost <= 4932 and len(parts)<=7
        assert stock.QUARTZ not in parts
        _,uv,tone,_=parts[stock.CHASED]
        assert np.ptp(uv[...,1])>.9 and np.ptp(tone[...,0])>.65
    for part in (up,down):
        _,uv,_,_=part.merged()[stock.METAL]
        assert np.all((uv[...,1]>0) & (uv[...,1]<.5))
        assert np.max(np.ptp(uv[...,0],axis=1))>.7
    assert np.isclose(up.bounds()[1][2],2.44)
    assert open_.bounds()[1][2]<.82
    assert down.bounds()[1][1]>1.94 and down.bounds()[1][2]<.94
    ring = court_ay.inlay()
    drain = court_ay.throat()
    assert min(np.linalg.norm(p[0][...,:2],axis=-1).min() for p in ring.merged().values())>.52
    assert drain.bounds()[0][2]<-.1
    drops=water.drip(5.74,wide=.026,slow=True)
    assert drops.hole["clear"]<.92 and not drops.say


@pytest.mark.parametrize("sign", [-1,1])
def test_split_horn_closes_at_the_break(kit, sign):
    """The fracture has no open edges above the bottom course."""
    import horn_ay
    stock,_=kit
    pieces=horn_ay._pieces(sign)
    assert all(m.count<=5600 and len(m.parts)<=9 for m in pieces.values())
    tess=np.concatenate([m.merged()[stock.WHITE][0] for name,m in pieces.items()
                         if name.startswith("Flute") or name=="Cleft"])
    _,nodes=np.unique(tess.reshape(-1,3),axis=0,return_inverse=True)
    ids=nodes.reshape(-1,3)
    edges=np.stack([ids,np.roll(ids,1,axis=1)],axis=2).reshape(-1,2)
    unique,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    points=np.unique(tess.reshape(-1,3),axis=0)
    assert np.max(points[unique[n==1],2])<.2
    assert len(pieces['Flute0'].boxes)==1


def test_calyx_course_and_heel(kit):
    import well_ay as w
    import ward_ay as a
    front=w.calyx(0,1)
    back=w.calyx(1,1)
    assert front.bounds()[1][2]<back.bounds()[1][2]
    for m in (front,back,w.plinth_ring(),a.heel(),a.heel(True)):
        assert m.count<5500
        assert max(np.subtract(*m.bounds()[::-1]))<3.
    assert w.plinth_ring().bounds()[1][2]>front.bounds()[0][2]


def test_court_inlets(kit):
    import well_ay as w
    for m in (w.rain_root(2.25), w.runnel()):
        assert m.count<6000
        assert m.bounds()[0][2]>-.64
        assert m.bounds()[1][1]>.75
        nodes=np.concatenate([layer[0].reshape(-1,3) for layer in m.merged().values()])
        assert np.linalg.norm(nodes,axis=1).min()<.075


def test_sculptors_knife_dimensions(kit):
    import json
    import knife_ay
    root=Path(knife_ay.__file__).parent
    item, = [r for r in json.loads((root/"items.json").read_text())
             if r["id"] == "sculptors-knife"]
    m=knife_ay.knife()
    lo,hi=m.bounds()
    assert np.allclose(hi-lo,item["size"],atol=.0005)
    assert np.isclose(lo[2],0.) and len(m.hulls)==1
    assert m.count<=2228 and len(m.parts)<=7
    assert lo[1]<-.10 and hi[1]>.4


def test_wet_court_quarters(kit):
    import court_ay
    for i in range(4):
        m=court_ay.inlay(quarter=i)
        assert m.count<5000 and m.bounds()[1][2]<.002
        for xyz,*_ in m.merged().values():
            assert np.linalg.norm(xyz[...,:2],axis=-1).min()>.52
    assert court_ay.order().count<5500


def test_ward_windings_and_stair_impost(kit):
    import ward_ay
    import well_ay
    for k,h in enumerate((2.32,2.15,1.83,2.42,1.65)):
        m=ward_ay.ward(h,k!=4,k)
        assert 0<m.count<5000
        assert m.bounds()[1][2]>=h-.01
    pier=well_ay.stair_pier()
    assert np.isclose(pier.bounds()[1][2],4.5)
    for xyz,*_ in pier.merged().values():
        assert np.all(xyz[...,1][xyz[...,2]>3.2]<.41)


def test_rim_turf_has_no_stretched_strips(kit):
    import well_ay
    stock, _ = kit
    for seed in range(4):
        mesh = well_ay.heath(seed)
        p, uv, *_ = mesh.parts[stock.COVER][0]
        assert mesh.count < 2000
        assert uv[..., 1].min() > .75 and uv[..., 1].max() < 1.
        # All the radial runs cross a substantial part of the turf row.
        assert np.ptp(uv[..., 1], axis=1).min() > .08


def test_ward_broken_plies(kit):
    import ward_ay
    stock, _ = kit
    for seed, turns in enumerate((4, 2, 5, 3, 2)):
        mesh = ward_ay.ward(2., seed != 4, seed)
        # Every turn has one broken fibre on each side, and each
        # hanging tail has three fine shoots. Check their actual rings.
        for p, uv, *_ in mesh.parts[stock.F.mat]:
            if len(p) == 100:  # five-sided short hitch
                tip = p[uv[..., 0] == uv[..., 0].max()]
                assert np.linalg.norm(np.ptp(tip, axis=0)) < .011
        ends = [(p, uv) for p, uv, *_ in mesh.parts[stock.F.mat] if len(p) == 18]
        assert len(ends) == 2*(turns+6)
        for path, uv in ends:
            along = uv[..., 0]
            first = path[along == along.min()]
            last = path[along == along.max()]
            assert last[:, 2].mean() < first[:, 2].mean()
            assert np.linalg.norm(np.ptp(last, axis=0)) < .002


def test_silt_stains_on_fracture(kit):
    stock, works = kit
    for lean in (.2, -.38):
        a = works.column(6.4, .42, 5.6, lean=lean)
        b = works.column(6.4, .42, 5.6, lean=lean, patina=.44)
        assert a.count == b.count
        old, _, tint, _ = a.merged()[stock.WHITE]
        new, _, damp, _ = b.merged()[stock.WHITE]
        assert np.array_equal(old, new)
        assert np.allclose(damp, tint*.44)


def test_silver_bed_and_fallen_carving(kit):
    import court_ay
    import well_ay
    for i in range(3):
        bed = court_ay.sill(i)
        lo, hi = bed.bounds()
        assert np.isclose(hi[2], .135) and lo[2] <= 0
        assert 1.84 < hi[0] - lo[0] <= 1.85
        assert len(bed.boxes) == 1
        assert well_ay.shiver(i).count < 6000
    for i in range(2):
        assert well_ay.scale_fragment(i).count < 6000
    for i in range(8):
        assert well_ay.drip_edge(i, 1.38, 1.61).count < 6000


def test_court_voussoirs_and_collar(kit):
    import court_ay
    import well_ay
    for radius,height in [(4.,1.7),(3.6,1.45)]:
        m=court_ay.archivolt(radius,height)
        assert m.count < 5000
        for xyz,*_ in m.merged().values():
            r=np.linalg.norm(xyz[...,:2],axis=-1)
            assert r.min() > radius-.53 and r.max() < radius
            assert xyz[...,2].min() > 0 and xyz[...,2].max() < height
    m=court_ay.sheaf()
    lo,hi=m.bounds()
    assert lo[2]<4.07 and hi[2]>4.47 and m.count<3000
    for k in range(4):
        m=well_ay.lace(k)
        assert m.count<5000 and m.bounds()[0][2]>-5.25


def test_wet_court_runoff_and_branches(kit):
    import court_ay
    for m in [court_ay.oculus(),court_ay.oculus(runoff=True)]:
        assert 0 < m.count < 6000
        for xyz,*_ in m.merged().values():
            assert np.isfinite(xyz).all()
    for i in range(4):
        branch=court_ay.sprig(i)
        assert 0<branch.count<2400
        for xyz,*_ in branch.merged().values():
            r=np.linalg.norm(xyz[...,:2],axis=-1)
            assert r.min()>1.64 and r.max()<3.57
            assert .0018 < xyz[...,2].min() < xyz[...,2].max() < .0022


def test_workshop_carving_and_grit(kit):
    import court_ay
    import well_ay
    import bays
    inner=court_ay.lined_arch()
    assert inner.count<4932
    base=bays.wall('door')
    assert len(inner.boxes)==len(base.boxes)==3
    for k in range(2):
        part=well_ay.grit(k)
        assert part.count<4000 and part.bounds()[1][2]<.12


def test_undercut_clear_of_shaft(kit):
    import court_ay
    import well_ay
    for r in (3.6,4.):
        m=court_ay.undercut(r)
        assert 0<m.count<4932
        for xyz,*_ in m.merged().values():
            assert np.linalg.norm(xyz[...,:2],axis=-1).min()>r-.24
            assert -.34<xyz[...,2].min()<xyz[...,2].max()<0
    for i in (0,1,3,4,5,7,8):
        crown=well_ay.crown(i)
        assert crown.count<4932
        assert crown.bounds()[0][2]<0<crown.bounds()[1][2]


def test_bath_ferns_follow_flag_joints(kit):
    import bath_ay as b
    stock,_=kit
    for seed,cost in enumerate((1014,1354,1694,1864,1354)):
        mat=b.rim_mat(seed)
        assert mat.count==cost
        # The seventeen small ferns follow the larger root clusters.
        blades=[p for p,*_ in mat.parts[stock.LEAF] if len(p)==6][-17*4:]
        assert len(blades)==17*4
        for p in blades:
            assert p[...,2].min()>1.002
            base=p.reshape(-1,3)
            x,y,_=np.unique(base[base[:,2]<1.004],axis=0).mean(0)
            assert np.isclose((np.arctan2(y,x)*60/np.pi)%1,.5)


@pytest.mark.parametrize("width,rise",[(3.,1.),(2.4,.95)])
def test_bath_screen_growth_clears_rake(kit,width,rise):
    import bath_ay as b
    stock,_=kit
    length=round(rise/.166)*.32
    for side in (-1,1):
        screen=b.stair_screen(side,width,rise)
        assert screen.count==4816
        for p,*_ in screen.parts[stock.LEAF]:
            x,y,z=p.reshape(-1,3).T
            reach=abs(x-side*(width/2+.181))
            if len(p)==6:  # Fern blades rest on the inclined cap.
                assert np.all(z>=rise*(1+y/length)+.873-1e-7)
            else:  # The ivy hangs beyond the roll and bows past the ribs.
                assert reach.min()>.22
                if len(p)==12:
                    assert reach[z<rise*(1+y/length)+.60].min()>.28


def test_basin_scales_hood_and_swept_columns(kit):
    import bath_ay as b
    for i in range(4):
        m=b.coping(seed=i,weed=i>0)
        assert m.count<4932 and len(m.boxes)==1
        assert m.bounds()[0][2]<-2.5
        assert b.rim_mat(i).count<4932
    for h,r,break_at,lean in [(7.45,.36,0,1.6),(6.3,.31,4.9,-1.4)]:
        m=b.lily(h,r,break_at,lean)
        assert m.count<4932 and len(m.hulls)==1
        assert abs(m.bounds()[1][2]-(break_at or h)) < 1.35
        assert m.bounds()[0][2]<=0
    for m in [b.porch_roof(),b.hood_return(1),b.stair_wall(-1),b.arcade_face()]:
        assert 0<m.count<4932
        for xyz,*_ in m.merged().values():
            assert np.isfinite(xyz).all()
    assert b.porch_roof().bounds()[1][2]>1.5
    for w,rise in [(2.4,.95),(3.,1.)]:
        m=b.flight(w,rise)
        assert np.isclose(m.bounds()[1][2],rise,atol=.004)
        assert len(m.boxes)==6


def test_bath_relief_and_hanging_eye(kit):
    import bath_ay as outer
    import bathhall_ay as inner
    from lite.cost import LIMITS
    for m in (inner.grille(), inner.stair_lip(), inner.water_base(), inner.dive_frame(),
              outer.intrados(1), outer.tangle(2), outer.parapet(0), outer.fallen(3),
              outer.water_collar(7.45,1.6,0,0), outer.water_collar(7.,.9,3.55,8)):
        assert 0 < m.count < LIMITS["model"]["triangles"]
        for xyz,uv,col,normals in m.merged().values():
            assert all(np.isfinite(a).all() for a in (xyz,uv,col,normals))
    m=inner.hook(projection=inner.EYE_PROJECTION)
    v=m.merged()[inner.SILVER.mat][0].reshape(-1,3)
    # The bottom edge of the eye must enter the top of the measured ring.
    rim=np.array([0.,inner.EYE_PROJECTION,-.16])
    assert np.min(np.linalg.norm(v-rim,axis=1))<.006


@pytest.mark.parametrize("seed", range(3))
def test_bath_arcade_has_no_open_joints(kit, seed):
    """Each interior edge of the exposed blocks meets its neighbour across material seams."""
    from collections import Counter
    import bath_ay as bath
    lining = bath.intrados(seed)
    edges = Counter()
    for parts in lining.parts.values():
        for triangles, *_ in parts:
            # The continuous backing sheet extends beyond both ends of the facing.
            if np.max(np.abs(triangles[..., 1])) > 2.11:
                continue
            for a, b, c in np.round(triangles, 6):
                for u, v in ((a, b), (b, c), (c, a)):
                    edges[tuple(sorted((tuple(u), tuple(v))))] += 1
    assert edges
    for (a, b), count in edges.items():
        if count == 1:
            assert (abs(a[1]) == 2.104 and a[1] == b[1]) or max(a[2], b[2]) < -1.
        else:
            assert count == 2


def test_bath_tarnish_is_local_and_follows_the_water(kit):
    import bathhall_ay as bath
    from types import SimpleNamespace
    from lite.mesh import Mesh
    wall = Mesh()
    wall.quad("stone", (0,0,0), (1,0,0), (1,0,4), (0,0,4))
    hall = SimpleNamespace(PIECES={"AyWallPlain": wall},
                           refs=[("AyWallPlain", 0, 30, z, 0) for z in (-3., 0.)])
    bath.mineral_line(hall, -3.35)
    wet, dry = [row[0] for row in hall.refs]
    assert wet != dry and dry == "AyWallPlain"
    assert np.allclose(wall.merged()["stone"][2], 1.)
    p, _, tint, _ = hall.PIECES[wet].merged()["stone"]
    assert tint[p[..., 2] == 0].mean() < tint[p[..., 2] == 4].mean()


@pytest.mark.parametrize("pattern", ["lily", "spiral", "flute"])
@pytest.mark.parametrize("scale", [.69, .92, 1.23])
def test_bath_oil_vessels_fit_their_measured_shelf(kit, scale, pattern):
    import bathhall_ay as bath
    jar = bath.oil_jar(scale, pattern)
    assert len(jar.parts) <= 2
    # The top of the rolled lip must not sample a single streak of metal.
    p, uv, *_ = jar.merged()[kit[0].METAL]
    top = np.isclose(p[..., 2], .8*scale).all(axis=1)
    assert top.any() and np.all(np.ptp(uv[top, :, 1], axis=1) > .01)
    lo, hi = jar.bounds()
    assert abs(lo[2]) < .001 and abs(hi[2] - .8*scale) < .001
    assert max(hi[:2] - lo[:2]) <= .86*scale
    assert jar.count < 4932


def test_bath_upper_and_lower_orders(kit):
    import bathhall_ay as bath
    from lite.cost import LIMITS
    for mesh in (bath.gallery_crown(), bath.tidal_colony(), bath.plunge_marker(),
                 bath.folded_scrolls(), bath.crust_band(), bath.cup(),
                 bath.reef(), bath.limpet_frieze(), bath.spring_crust(), bath.spring_crust(True),
                 bath.ledge_lily(), bath.scallops(), bath.warm_canopy()):
        assert 0 < mesh.count < LIMITS["model"]["triangles"]
        for arrays in mesh.merged().values():
            assert all(np.isfinite(a).all() for a in arrays)
    assert bath.gallery_crown().bounds()[1][2] <= 4.5


def test_bath_salt_uses_true_scale_on_risers(kit):
    import bathhall_ay as bath
    stock, _ = kit
    for part in (bath.stair_lip(), bath.landing(), bath.water_base(), bath.reef()):
        p, uv, _, _ = part.merged()[stock.TUFA]
        a = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1)
        u, v = uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0]
        area = np.abs(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0])
        assert (area >= .30*a).all()


def test_reading_slope_is_soil_and_stone(kit):
    import library_ay as library
    bank,_=library.slope(lambda x,y: max(0., min(5., (y+14.)*.4)))
    assert set(bank.parts)=={library.TRACK,library.PAVE}
    assert bank.hulls and bank.boxes


def test_gallery_seats_its_upper_shelves_and_leaves_a_clear_course(kit):
    import library_ay as library
    deck=library.gallery()
    assert len(deck.hulls)==6
    for hull in deck.hulls:
        assert abs(hull[:,2].max()-3.15)<.001
        assert abs(hull[:,2].min()-2.78)<.001
    for seed in (0,1,3,4):
        books=library.codices(3.28,2.78,5,seed,(2,))
        p=np.concatenate([q[0].reshape(-1,3) for q in books.merged().values()])
        h=.16+2*(2.78-.36)/5
        assert not np.any((p[:,2]>h-.001)&(p[:,2]<h+.43))
        assert max(abs(p[:,0]))<=1.51
        assert books.count<6000
    for part in (library.canopy(),deck,library.vault_rib(),library.bracket(),library.shadow(1)):
        assert 0<part.count<6000


@pytest.mark.parametrize("hand", [-1, 1])
def test_broken_arch_and_rooted_piers_clear_the_reading_floor(kit, hand):
    import library_ay as library
    from functools import partial
    roots = [partial(library.shell_roots,index=i) for i in range(3)]
    for make in (library.torn_arch, library.split_pier, *roots):
        piece = make(hand)
        assert 0 < piece.count <= 6000
        p = np.concatenate([q[0] for q in piece.merged().values()])
        faces = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
        assert (np.linalg.norm(faces, axis=1) > 1e-8).all()
        if make is library.torn_arch:
            assert p[..., 2].min() > 7.8
        else:
            # Above the gallery the crown curves in to meet the web.
            # Check the full standing height at the reading floor instead.
            low = p[p[..., 2] < 7.8]
            assert (low[:, 0]*hand > 6.6).all()
            assert np.linalg.norm(low[:, :2], axis=-1).min() > 7.6


@pytest.mark.parametrize("seed,length,drop",[(2,2.1,.9),(4,3.1,1.35),(5,3.1,1.35),(7,3.2,1.4)])
def test_archive_steps_retain_the_aisle_bearings(kit,seed,length,drop):
    import library_ay as library
    import aisles_ay as aisles
    worn = library.archive_steps(length,drop,seed)
    original = aisles.flight(length,drop,1.4,seed)
    assert np.allclose(original.boxes,worn.boxes)
    assert 0 < worn.count < 6000
    p = np.concatenate([q[0] for q in worn.merged().values()])
    assert np.isfinite(p).all()
    assert p[...,2].max() < -.10
    assert p[...,1].max() <= length+.015


@pytest.mark.parametrize("detailed",[False,True])
def test_gandranen_dressed_bindings_rest_on_their_board(kit,detailed):
    import aisles_ay as aisle
    for lean in (0., .26, np.pi/2):
        for pages in (True,False):
            m = aisle.Mesh()
            aisle.volume(m,np.random.default_rng(7),[0.,0.,.19],
                         lean=lean,pages=pages,close=True,detailed=detailed)
            p,uv,_,_ = m.merged()[aisle.CODEX]
            assert np.isfinite(uv).all()
            assert np.isclose(p[...,2].min(),.19)
            height = .31*np.cos(lean)+.078*np.sin(lean)
            assert np.isclose(p[...,2].max(),.19+height)
            assert np.max(np.abs(p[...,1])) <= .135


def test_archive_doorway_clears_press_and_all_its_contents(kit):
    import aisles_ay as aisle
    _, works = kit
    arch = works.tusk_arch(1.7,2.9,.42,.9,drop=False)
    reach = .5+max(p[...,1].max() for p,*_ in arch.merged().values())
    pieces = aisle.members(2.5,fullness=(.96,.94),setback=1.24)
    for name,part in pieces.items():
        if 'Sheets' in name or 'Press' in name:
            assert min(p[...,1].min() for p,*_ in part.merged().values()) > reach+.055
            assert part.count <= 5600


@pytest.mark.parametrize("i",[0,1])
def test_archive_freestanding_furniture_stays_under_furniture_cap(kit,i):
    import aisles_ay as aisle
    press = aisle.press(1.8,"rolls",15+i,.58 if i else .53,portable=True)
    for part in (press,aisle.cabinet(1.86,31+i)):
        assert 0 < part.count <= 4932
        assert len(part.boxes)==1


@pytest.mark.parametrize("sides", [12,20,28])
def test_cut_scroll_uses_only_the_paper_strip(kit,sides):
    import aisles_ay as aisle
    m = aisle.Mesh()
    aisle._roll(m,np.random.default_rng(16),0.,.082,.082,.46,sides)
    p,uv,_,_ = m.merged()[aisle.CODEX]
    assert len(p)==2*sides
    assert .275 < uv[...,0].min() < uv[...,0].max() < .475
    assert (p[...,1] > .24).all()


def test_bank_keeps_a_continuous_grain_on_the_winding_walk(kit):
    import library_ay as library
    mesh,_=library.slope(lambda x,y: np.clip(.32*(y+16)-.9*max(0,abs(x)-2.1),0,5))
    p,uv,*_ = mesh.merged()[library.TRACK]
    a,b=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    area = (a[:,0]*b[:,1]-a[:,1]*b[:,0])*16
    physical = np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    assert np.all(area>.42*physical)
    assert np.all(area<1.55*physical)


@pytest.mark.parametrize("hand", [-1,1])
def test_bank_runoff_sits_on_slope_and_leaves_centre(kit, hand):
    import library_ay as library
    _,grid=library.slope(lambda x,y: np.clip(.30*(y+16.75),0.,5.))
    mesh=library.washout(grid,hand)
    assert 0 < mesh.count < 5200
    assert not mesh.boxes and not mesh.hulls
    faces=mesh.merged()[library.SILT][0]
    points=faces.reshape(-1,3)
    depth=np.array([z-library.height_at(grid,x,y) for x,y,z in points])
    assert -.19 < depth.min() < 0. < depth.max() < .155
    assert min(hand*(x-library.trail(y)) for x,y,z in points)>.04


@pytest.mark.parametrize("sides", [12,20,28])
def test_scroll_shows_laminated_paper_around_open_core(kit, sides):
    import aisles_ay as aisle
    for seed in range(10):
        m=aisle.Mesh()
        aisle._roll(m,np.random.default_rng(seed),0.,.082,.082,.46,sides)
        x,y,z=m.merged()[aisle.CODEX][0].reshape(-1,3).T
        radius=np.hypot(x,z-.082)/.082
        assert .33 < radius.min() < .66
        assert radius.max()==pytest.approx(1.)


@pytest.mark.parametrize("hand", [-1,1])
def test_library_key_reaches_torn_rib_and_intact_shell(kit,hand):
    import library_ay as library
    m=library.pendant(hand)
    assert 0 < m.count <= 5200
    p=np.concatenate([p.reshape(-1,3) for p,*_ in m.merged().values()])
    for radius,angle,z in ((7.99*np.cos(.7193),hand*(.268-.152*.395),6.65+7.06*np.sin(.7193)),
                           (8.39*np.cos(.91),-hand*.328,6.65+7.431*np.sin(.91))):
        point=[radius*np.sin(angle),5.86-radius*np.cos(angle),z-8.15]
        assert np.linalg.norm(p-point,axis=1).min()<.29


@pytest.mark.parametrize("hand",[-1,1])
def test_arch_cheek_and_root_contact_keep_a_finite_surface(kit,hand):
    import library_ay as library
    for part in (library.haunch(hand),library.shell_roots(hand,index=2),
                 library.carved_web(1 if hand==1 else 18)):
        assert 0 < part.count <= 5600
        for p,uv,c,n in part.merged().values():
            assert all(np.isfinite(a).all() for a in (p,uv,c,n))
            assert np.min(c) >= 0.


def test_court_reveal_preserves_the_tomb_passage(kit):
    import aisles_ay as aisle
    m=aisle.court_reveal()
    assert 0 < m.count < 5300
    for p,uv,c,n in m.merged().values():
        assert all(np.isfinite(a).all() for a in (p,uv,c,n))
        q=p.reshape(-1,3)
        assert np.all(abs(q[q[:,2]<1.96,0])>.54)


@pytest.mark.parametrize("normal", [(0.,0.,1.),(.3,-.6,.74)])
def test_fallen_leaf_relief_faces_out_and_has_two_buried_edges(kit,normal):
    import fall_ay as fall
    n=fall.unit(np.array(normal))
    axis=fall.unit(np.cross(n,[0.,1.,0.]))
    m=fall.Mesh()
    fall._slab(m,fall.bays.rng("petal"),np.zeros(3),1.,axis,n,True)
    leaves=[row for row in m.parts[fall.FLOOD] if len(row[0])==48]
    assert len(leaves)==3
    for p,uv,c,normals in leaves:
        assert (normals[:,0]@n>0).all()
        assert np.linalg.norm(np.diff(uv,axis=1),axis=2).min()>0.
        profile=p.reshape(6,4,2,3,3)
        # First triangle in each longitudinal cut starts at its left edge.
        heights=profile[:,:,0,0]@n
        assert np.all(heights[:,0]<heights[:,2]-.05)


def test_tablet_base_sits_flat_below_rough_edge(kit):
    import aisles_ay as aisle
    for seed in range(14):
        m=aisle.Mesh()
        aisle._tablet(m,np.random.default_rng(seed),0.,.64,.245,.46)
        p,uv,c,n=m.merged()[aisle.WHITE]
        assert all(np.isfinite(a).all() for a in (p,uv,c,n))
        assert p[...,2].min()==pytest.approx(.64)
        assert np.max(abs(p[...,0]))<=.123


def test_broken_brow_stays_above_the_three_packs(kit):
    import aisles_ay as aisle
    m=aisle.drowned_brow()
    p=np.concatenate([p.reshape(-1,3) for p,*_ in m.merged().values()])
    assert abs(p[:,0]).max()<1.5
    assert p[:,2].min()>1.25
    assert p[:,2].max()<3.6
    # Low, trailing tips cannot reach more than half a metre into the room.
    assert p[p[:,2]<1.85,1].max()<.5
    assert 0<m.count<5400


def test_archive_reed_sprigs_bed_in_flared_stems(kit,monkeypatch):
    import aisles_ay as aisle
    import bloom_ay as bloom
    paths=[]
    bead=bloom.bead
    def trace(m,path,r,*args,**kwargs):
        paths.append((path,r))
        return bead(m,path,r,*args,**kwargs)
    monkeypatch.setattr(bloom,"bead",trace)
    assert aisle.reed_panel().count<=6000
    assert len(paths)==10
    for i in (0,5):
        stem,radius=paths[i]
        for branch,r in paths[i+1:i+5]:
            x,y,z=branch[0]
            centre=[np.interp(z,stem[:,2],a) for a in stem.T[:2]]
            # Entire root fits inside the hexagonal stem's inscribed circle.
            assert np.linalg.norm([x,y]-np.array(centre))+r < radius*np.cos(np.pi/6)


def test_archive_niche_inset_faces_reader(kit):
    import aisles_ay as aisle
    from stock import FLOOD
    p=aisle.wall().merged()[FLOOD][0]
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    assert np.all(normal[:,1]>0.)
    assert 0<p[...,1].min()<p[...,1].max()<.02


def test_path_toe_follows_the_actual_bank(kit):
    import library_ay as library
    # Both crossfall and a change of grade, with the mesh's actual diagonal.
    _,grid=library.slope(lambda x,y: np.clip(.19*(y+17)+.071*x+.19*np.sin(y+x),0,5))
    toe=library.outwash(grid)
    assert 0<toe.count<4200
    p=np.concatenate([p.reshape(-1,3) for p,*_ in toe.merged().values()])
    unique=np.unique(p,axis=0)
    height=[z-library.height_at(grid,x,y) for x,y,z in unique]
    assert -.04<min(height)<0<max(height)<.075
    assert not toe.boxes


def test_gandranen_sill_retains_door_datum(kit):
    import library_ay as library
    from stock import FLOOD
    m=library.Mesh()
    library._sill(m)
    assert len(m.boxes)==5
    for x,y,z,w,d,h,_ in m.boxes:
        assert z+h*.5==pytest.approx(.018)
        assert y-d*.5==pytest.approx(-.67)
        assert .84<y+d*.5<1.4
    p=m.merged()[FLOOD][0]
    # The five flags stay within a centimetre of the support. Their
    # eroded nosing falls away only after the door's walkable centre.
    deck=p[np.all(p[...,2]>.008,axis=1) & (np.ptp(p[...,0],axis=1)>0)]
    assert len(deck)>=5*9*2*3
    assert abs(deck[...,2]-.018).max()<.01
    assert np.all(np.cross(deck[:,1]-deck[:,0],deck[:,2]-deck[:,0])[:,2]>0.)


@pytest.mark.parametrize("bay",[0,1,2,3,4,15,16,17,18,19])
def test_raised_web_relief_fits_single_model(kit,bay):
    import library_ay as library
    m=library.carved_web(bay)
    assert 0<m.count<5600
    for p,uv,tint,_ in m.merged().values():
        assert all(np.isfinite(q).all() for q in (p,uv,tint))


def test_stair_hood_leaves_library_door_clear(kit):
    import library_ay as library
    hood=library.stair_hood()
    assert len(hood.hulls)==20
    assert 0<hood.count<5400
    assert 0<library.east_respond().count<5400
    for hull in hood.hulls:
        # A block at the gate spans the opening only over the arch.
        front=max(library.passage(x,y)[1] for x,y,z in hull)
        if front>-.9:
            assert min(hull[:,2])>3.3
    points=np.concatenate(hood.hulls)
    assert points[:,2].max()>9.
    assert points[:,1].max()>-.2


@pytest.mark.parametrize("sign", [-1,1])
def test_gemin_cleft_keeps_the_approach_open(kit,sign):
    import gemin_ay as g
    for band in range(3):
        for pits in (True,False):
            m=g.fold(sign,band,pits)
            assert 0 < m.count <= 5200
            assert not m.boxes and not m.hulls
            for p,uv,c,n in m.merged().values():
                assert all(np.isfinite(a).all() for a in (p,uv,c,n))
                q=p.reshape(-1,3)
                assert np.all(sign*q[q[:,2]<2.16,0]>.55)


@pytest.mark.parametrize("seed",range(5))
def test_gemin_worn_lip_retains_a_level_step(kit,seed):
    import gemin_ay as g
    m=g.roundstone(seed,.793,.637)
    assert len(m.hulls)==1
    p=m.merged()[g.ORT][0].reshape(-1,3)
    assert np.isclose(p[:,2].max(),.14)
    top=p[np.isclose(p[:,2],.14)]
    assert np.ptp(top[:,0])>.87 and np.ptp(top[:,1])>.78


def test_orma_floor_marks_have_rounded_walkable_crests(kit):
    import vaults_ay as v
    for m in (v.rings(),v.track([(0.,0.),(.47,1.3),(1.5,1.71)])):
        assert not m.boxes and not m.hulls
        assert 0 < m.count < 5200
        p,uv,c,n=m.merged()[v.WORN]
        assert p[...,2].min()<0. and .021<p[...,2].max()<.035
        assert c.min()>=0
        assert np.all(n[...,2][p[...,2]>.022]>0.)


@pytest.mark.parametrize("name",["bench","bars","feel"])
def test_orma_furniture_is_closed_and_within_budget(kit,name):
    import senses_ay as s
    m=getattr(s,name)()
    assert 0<m.count<=4932 and m.boxes
    p=np.concatenate([x for x,*_ in m.merged().values()])
    _,idx=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    edges=np.stack((idx,np.roll(idx,1,axis=1)),axis=2).reshape(-1,2)
    _,copies=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(copies==2)


@pytest.mark.parametrize("radius",[4.,5.])
def test_orma_turn_leaves_a_smooth_apron_between_ribs(kit,radius):
    import vaults_ay as v
    bend=v.bend()
    fork=v.fork(radius)
    assert 0<max(bend.count,fork.count)<5200
    def radial_limits(mesh,centre):
        p,_,_,n=mesh.merged()[v.WORN]
        assert np.isfinite(n).all()
        assert n[...,2][p[...,2]>.021].min() > 0.
        return np.linalg.norm(p[...,:2]-centre,axis=-1)
    assert radial_limits(fork,[0,radius]).min()-radial_limits(bend,[0,0]).max()>.04


@pytest.mark.parametrize("sign",[-1,1])
def test_gemin_ford_silt_stays_clear_of_the_crossing(kit,sign):
    import gemin_ay as g
    for m in (g._cord_silt(sign),*(g._ford_toe(lambda x,y:.12*x,sign,i,fine)
                                   for i in (0,1) for fine in (True,False))):
        assert m.count<=5100 and not m.hulls and not m.boxes
        for p,uv,tint,n in m.merged().values():
            assert all(np.isfinite(a).all() for a in (p,uv,tint,n))
            assert np.min(sign*p[...,0])>.84
            if sign>0:
                assert np.min(abs(p[...,1]-10.56))>.7


@pytest.mark.parametrize("sign", [-1,1])
def test_gemin_whole_splinters_keep_one_finish(kit,sign):
    import gemin_ay as g
    rock=g.fold(sign,0).merged()
    # Nested uprights have separate vertices. Sharing a position between
    # the two finishes would put a change of grain inside a single blade.
    def points(material):
        return set(map(tuple,rock[material][0].reshape(-1,3)))
    assert points(kit[0].SLATE).isdisjoint(points(g.ORT))


def test_gemin_inner_returns_keep_pores_round(kit):
    import gemin_ay as g
    # Area alone misses skew on the fractured returns beside the ford.
    for m in (g.fold(-1,0),g.fold(1,0),g.slab(-1,8.8),g.slab(),g.recess()):
        for mat,(p,uv,_,_) in m.merged().items():
            if mat not in (g.ORT,kit[0].SLATE):
                continue
            jac=np.linalg.pinv(p[:,1:]-p[:,:1])@(uv[:,1:]-uv[:,:1])*3.2
            scale=np.linalg.svd(jac,compute_uv=False)
            assert scale.min()>=.57 and scale.max()<=1.001


def test_gemin_stone_grain_keeps_scale_on_the_steepest_faces(kit):
    import gemin_ay as g
    from stock import FLOOD
    for m in [g.slab(),g.fold(-1,1),g.strata(5,3.,2.,1.4,-.54,lip="top"),
              g.outcrop(-1,True),g.outcrop(1),g.apron()]:
        assert m.count<=5200
        for mat,(p,uv,_,_) in m.merged().items():
            if mat not in (g.ORT,FLOOD):
                continue
            physical=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
            a,b=((uv[:,1:]-uv[:,:1])*3.2).transpose(1,0,2)
            projected=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
            assert np.all(projected>=physical*.57)
            assert np.all(projected<=physical*1.001)


@pytest.mark.parametrize("notes",[6,7,8,9])
def test_warden_stone_chimes_fit_the_measured_stand(kit,notes):
    _,works=kit
    m=works.ringing_stones(notes)
    assert 0<m.count<=4932 and len(m.boxes)==1
    lo,hi=m.bounds()
    assert np.allclose(lo,[-1.1,-.49,0.],atol=.004)
    assert np.allclose(hi,[1.1,.49,.7725],atol=.004)


@pytest.mark.parametrize("seed,w,d,h,slope",[(7,2.27,1.75,.53,-.08),(14,1.83,1.35,.41,-.064),
                                             (17,1.29,1.34,.44,-.052),(18,2.95,1.46,.39,-.047)])
def test_gemin_exposed_lips_have_a_stone_bearing(kit,seed,w,d,h,slope):
    import gemin_ay as g
    from scipy.spatial import cKDTree
    args=seed,w,d,h,slope
    bank=g.strata(*args)
    lip=g.strata(*args,lip="wash")
    assert 0<lip.count<5200 and not lip.hulls and not lip.boxes
    bed=cKDTree(bank.merged()[g.ORT][0].reshape(-1,3))
    for p,uv,col,n in lip.merged().values():
        assert all(np.isfinite(x).all() for x in (p,uv,col,n))
        # Reject the repeat of a broken plate stranded above the water.
        assert bed.query(p.reshape(-1,3))[0].max()<.78


@pytest.mark.parametrize("sign,band",[(-1,0),(-1,1),(1,0)])
def test_gemin_crowns_clear_the_cleft(kit,sign,band):
    import gemin_ay as g
    from stock import LEAF
    m=g.shade_ferns(lambda x,y:0.,sign,band)
    assert 0<m.count<3000 and not m.hulls and not m.boxes
    p,uv,col,n=m.merged()[LEAF]
    assert all(np.isfinite(a).all() for a in (p,uv,col,n))
    assert np.min(sign*p[...,0])>2. and p[...,2].min()>.35


@pytest.mark.parametrize("sign",[-1,1])
def test_gemin_guide_bands_keep_the_stone_grain(kit,sign):
    import gemin_ay as g
    for start in (2.5,9.5):
        m=g.ribs(sign,start,start+7.)
        assert 0<m.count<6000 and not m.hulls and not m.boxes
        p,uv,col,n=m.merged()[g.ORT]
        assert all(np.isfinite(a).all() for a in (p,uv,col,n))
        physical=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
        projected=np.abs(np.linalg.det(3.2*(uv[:,1:]-uv[:,:1])))
        assert np.all(projected>=physical*.57)
        assert np.all(projected<=physical*1.001)


def test_orma_grip_keeps_fine_grain_on_both_folds(kit):
    import vaults_ay as v
    p,uv,*_=v.face(5.12).merged()[v.ORT]
    fold=(p[...,2].min(1)>1.07)&(p[...,2].max(1)<1.7)
    # Largest distance traced on the stone per texture repeat.
    jac=np.linalg.solve(np.diff(uv[fold],axis=1),np.diff(p[fold],axis=1))
    assert np.percentile(np.linalg.svd(jac,compute_uv=False)[:,0],95)<2.


@pytest.mark.parametrize("seed",[0,1])
def test_orma_curtains_emerge_from_the_tooth(kit,seed):
    import vaults_ay as v
    strands=v.flowstone(seed).parts[v.WORN][2:]
    assert len(strands)==16
    for p,*_ in strands:
        # At each height the forward edge must clear the shoulder until
        # the root turns into the stone above the swimmer.
        rows=p.reshape(-1,3)
        for z in np.unique(rows[:,2]):
            ring=rows[rows[:,2]==z]
            x,y,_=ring[ring[:,1].argmax()]
            if z<2.2:
                assert y>v._tooth_limit(v._tooth_shoulder(x))
            if z==rows[:,2].max():
                assert y<0.


def test_wall_lamp_has_a_vertical_socket(kit):
    stock,w=kit
    m=w.lamp_wall()
    p=m.merged()[stock.TRIM][0].reshape(-1,3)
    assert p[:,1].min()<0<p[:,1].max()<.08
    assert np.ptp(p[:,2])>.34 and np.ptp(p[:,0])>.34
    assert m.count<1000


@pytest.mark.parametrize("seed", [0,1,2])
def test_broken_bays_keep_their_joints_and_chip_the_inner_edge(kit,seed):
    import bays
    stock,_ = kit
    for make,axis,budget in ((bays.wall,1,858),(bays.ceiling,2,458)):
        part = make("broken",seed)
        assert part.count <= budget
        stone = part.merged()[stock.WHITE][0]
        points = np.unique(stone.reshape(-1,3),axis=0)
        lip = points[(points[:,axis]==0) & (abs(points[:,0])<1.49)]
        assert len(lip)>=20
        # The split crosses the beds instead of tracing square steps.
        assert len(np.unique(lip[:,3-axis]))>=18
        assert np.isclose(abs(points[:,0]).max(),1.5)
        assert set(part.parts)=={stock.WHITE,stock.COVER,stock.TRIM if axis==1 else stock.SILT}


@pytest.mark.parametrize("pose",[0,1,2])
def test_carved_orbits_recede_into_the_niche(kit,pose):
    import well_ay
    stock,_ = kit
    part=well_ay.memory(pose)
    assert part.count < 5200
    np.testing.assert_allclose(part.bounds(),
        [[-.69833,-.12529,-.00168],[.69833,.17615,2.29833]],atol=.0001)
    surfaces=part.merged()
    assert all(np.isfinite(field).all() for fields in surfaces.values() for field in fields)
    # The dark stone stays on the back panel. Sample the visible
    # limestone, including any horn root projecting through the bowl.
    assert surfaces[stock.DARK][0][...,1].max() < -.1
    a,b,c=surfaces[stock.WHITE][0].transpose(1,0,2)
    def front(x,z):
        def area(i,j):
            return (j[:,0]-i[:,0])*(z-i[:,2])-(j[:,2]-i[:,2])*(x-i[:,0])
        u,v,w=area(b,c),area(c,a),area(a,b)
        hit=(u<=1e-10)&(v<=1e-10)&(w<=1e-10)&(u+v+w < -1e-9)
        y=u*a[:,1]+v*b[:,1]+w*c[:,1]
        return (y[hit]/(u+v+w)[hit]).max()
    for side in (-1,1):
        floor=max(front(side*x,z) for x in (.041,.051,.061)
                  for z in (1.710,1.715,1.720))
        assert floor+.030 < front(side*.05,1.740)  # brow
        assert floor+.015 < front(side*.05,1.680)  # cheek
        assert floor+.030 < front(0,1.715)         # bridge
        assert floor+.006 < front(side*.085,1.715) # temple


@pytest.mark.parametrize("pose",[0,1,2])
def test_carved_knees_have_continuous_stone(kit,pose):
    import well_ay
    stock,_ = kit
    p = well_ay.memory(pose).merged()[stock.WHITE][0][:,:,[0,2]]
    # Project along the niche normal. Every point through the middle of
    # the knee must have carved bone in front of the dark back panel.
    for side in (-1,1):
        x = side*(.143-.025*pose)
        a,b,c = p.transpose(1,0,2)
        for z in np.linspace(.45,.53,25):
            u,v,w = [np.linalg.det(np.stack((j-i,[x,z]-i),axis=1))
                     for i,j in ((a,b),(b,c),(c,a))]
            assert np.any((u>0)&(v>0)&(w>0) | (u<0)&(v<0)&(w<0))


@pytest.mark.parametrize("seed",[0,1,2])
def test_hanging_roots_taper_out_of_the_broken_bay(kit,seed,monkeypatch):
    import bays
    tube = bays.cliff.tube
    stems = []
    def collect(m,path,r,*args,**kw):
        stems.append((path,r))
        return tube(m,path,r,*args,**kw)
    monkeypatch.setattr(bays.cliff,"tube",collect)
    for make in (bays.wall,bays.ceiling):
        stems.clear()
        make("broken",seed)
        ends = []
        for path,r in stems:
            assert r[-1]<.002 and np.all(np.diff(r)<0)
            if r[0]>.04:
                ends.append(path[-1,2])
                if make==bays.wall:
                    assert path[0,1]<-.41 and path[-1,1]>0
                else:
                    assert path[0,2]>0 and path[-1,2]<0
        assert np.ptp(ends)>.4


@pytest.mark.parametrize("seed",range(3))
def test_cascade_bridges_the_seat_nosings(kit,seed):
    import roots_ay as roots
    _,works=kit
    m=works.cascade(seed,rows=8,r0=9.1)
    # Follow the heavy spine, excluding the small fingers bedded in the joints.
    p=max((p for p,*_ in m.parts[roots.BARK]),key=len)
    # Sample between rings as well as on them.
    q=np.concatenate([p,.5*(p+np.roll(p,1,axis=1))]).reshape(-1,3)
    r=np.linalg.norm(q[:,:2],axis=1)
    for i in range(8):
        lip=9.1+.8*i
        nose=q[(r>lip-.035)&(r<lip+.14)]
        assert len(nose) and nose[:,2].min()>(i+1)*.42-.035


@pytest.mark.parametrize("seed,hand",[(0,1),(1,-1)])
def test_wing_roots_taper_onto_paving(kit,seed,hand):
    import roots_ay as roots
    m=roots.fall(seed,hand)
    # The exposed limbs turn down beyond the coping's outer arris.
    for p,*_ in m.parts[roots.BARK]:
        if p[...,2].max()<4.64:
            continue
        far=p[p[...,0]>.75]
        assert len(far) and far[:,2].min()<4.45
        assert p[...,2].max()>4.85


@pytest.mark.parametrize("kind,depth", [("arch",.2),("niche",.42),("broken",.33)])
def test_lamp_reaches_the_back_of_an_inset_bay(kit,kind,depth):
    import halls
    room=halls.Halls("Seat")
    room.bays=[(0.,1.5,0.,np.pi,kind)]
    room.put("AyWelkWall",kit[1].lamp_wall,0.,1.5,2.35,np.pi)
    room._seat_lamps()
    key=room.refs[0][0]
    p=room.PIECES[key].merged()[kit[0].TRIM][0]
    assert -.5<p[...,1].min()<-depth
    assert p[...,1].max()>.04


@pytest.mark.parametrize("rise",[-3.,3.])
def test_orma_ramp_rail_returns_into_the_wall(kit,rise):
    import vaults_ay as v
    p=v.face(7.,rise=rise).merged()[v.WORN][0]
    for end in (-3.5,3.5):
        edge=p[np.isclose(p[...,0],end)]
        assert len(edge) and np.abs(edge[:,1]).max()<1e-6
    assert np.max(p[...,1])>.18


def test_orma_oval_rest_has_planar_grain_across_its_hollow(kit):
    import senses_ay as s
    p,uv,*_=s.bed().merged()[s.ORT]
    top=p[...,2].min(axis=1)>.24
    assert np.allclose(uv[top]*1.6,p[top,:,:2])


def test_orma_wall_and_vault_share_stone_at_the_spring(kit):
    import vaults_ay as v
    r=4.-v.R
    wall=v.face(r*np.pi/2,"echo",r)
    dome=v.drum()
    p,uv,*_=dome.parts[v.ORT][0]
    rim=np.isclose(p[...,2],v.HEAD)
    xyz=p[rim]
    quadrant=(xyz[:,0]>=v.R-1e-6)&(xyz[:,1]<=-v.R+1e-6)
    u=uv[rim][quadrant,0]%8
    assert np.isclose(u.min(),0.) and np.isclose(u.max(),1.25)
    p,uv,*_=wall.merged()[v.ORT]
    rim=np.isclose(p[...,2],v.HEAD)
    theta=np.arctan2(p[rim][:,0],r-p[rim][:,1])+np.pi/4
    assert np.allclose(uv[rim][:,0],theta*1.25/(np.pi/2))
    assert np.allclose(uv[rim][:,1],1.)


def test_home_fire_matches_its_brick_box(kit):
    import underroad_ay
    stock, _ = kit
    fires = []
    m = underroad_ay.hearth(fires)
    fire, = fires
    assert fire["fixture"] == "AyHomeHearth" and fire["own_logs"]
    p = m.merged()[stock.EMBER][0].reshape(-1, 3)
    assert np.all(p.min(0) >= [-.46, -.81, .319])
    assert np.all(p.max(0) <= [.46, -.06, .88])
    centre = np.array(fire["at"]) - [0, 2.55, 0]
    assert np.all(p.min(0) < centre) and np.all(centre < p.max(0))
    assert m.count <= 4932


@pytest.mark.parametrize("seed", range(3))
def test_weathering_keeps_theatre_collision(kit, seed):
    import verge_ay
    stock, works = kit
    height = (0., 1.7, 2.6)[seed]
    for model, prior in (
        (verge_ay.walk(seed), works.walk()),
        (verge_ay.column(height, seed), works.column(4.5, .30, height, 1)),
        (verge_ay.spill(seed+1), works.rubble(seed=seed+1, mat=stock.FLOOD)),
    ):
        np.testing.assert_allclose(model.boxes, prior.boxes)
        assert len(model.hulls) == len(prior.hulls)
        for hull, old in zip(model.hulls, prior.hulls):
            np.testing.assert_allclose(hull, old)
        assert model.count <= 6000
        assert all(np.isfinite(a).all() for part in model.merged().values() for a in part)


def test_rough_ceiling_runs_across_turned_bays(kit, monkeypatch):
    import halls
    stock, _ = kit
    monkeypatch.setattr(halls.Place, "PIECES", {})
    room = halls.Halls("check").room(-1, 4, 2, 3, ceil="raw")
    room.finish()
    raw = [r for r in room.refs if r[0].startswith("AyCeilRaw")]
    assert len(raw) == 6
    assert len({r[-1] for r in raw}) > 1
    for key, x, y, z, turn in raw:
        piece = room.PIECES[key]
        assert piece.count == 72 and piece.boxes == [[0, 0, .25, 3, 3, .5, 0]]
        p, uv, _, normals = piece.merged()[stock.DARK]
        c, t = np.cos(turn), np.sin(turn)
        world = p[..., :2] @ [[c, t], [-t, c]] + [x, y]
        offset = world/3.2 - uv
        np.testing.assert_allclose(offset, np.broadcast_to(offset[0, 0].round(), offset.shape), atol=1e-6)
        edge = (abs(p[..., :2]) == 1.5).any(axis=-1)
        np.testing.assert_allclose(normals[edge, 2], -1.)


def test_quarry_offcuts_keep_bearing_and_collision(kit):
    stock, works = kit
    for args in [(1.8, 20, 12, stock.WHITE, .7), (1.3, 12, 13, stock.DARK, .6)]:
        intact = works.rubble(*args)
        split = works.rubble(*args, offcuts=True)
        np.testing.assert_array_equal(split.hulls, intact.hulls)
        assert split.count < intact.count and set(split.parts) == {args[3]}
        assert len(split.parts[args[3]]) == args[1]
        for points, uv, _, normals in split.parts[args[3]]:
            assert points[..., 2].min() < 0 < points[..., 2].max()
            assert np.isfinite(uv).all()
            assert ((points - points.mean((0, 1)))*normals).sum(2).min() > 0


def test_spill_feet_and_peg_mounts(kit):
    """Every member reaches a bonded group on the receiving surface."""
    pytest.importorskip("embreex")
    import bathhall_ay
    import bays
    import verge_ay
    from lite import layout
    _, works = kit

    def joined(m, hosts):
        rows = [layout.piece("piece", m)] + [layout.piece("host", host, at) for host, at in hosts]
        fixed = layout.Fixed(layout.space("bearing", rows, start=(0, 0, 0)))
        a, b = fixed.touch()
        groups = fixed.groups([a], [b])
        assert set(groups[fixed.own == 0]) <= set(groups[fixed.own != 0])
        assert m.count <= 6000

    joined(verge_ay.spill(2), [(bays.floor("crack"), (-.1, -.66, 0.)),
                               (bays.floor("slab", 1), (-.1, 2.34, 0.))])
    joined(works.cave_mouth(), [(bays.floor(), (0., 1.5, 0.))])
    joined(works.rubble(1.8, 20, 12, big=.7),
           [(bays.floor(), (x-.4, y+.4, 0.)) for x in (-3, 0, 3) for y in (-3, 0, 3)])
    joined(bathhall_ay.hook(False, recess=.2), [(bathhall_ay.lily_wall(), (.17, 0., -1.69))])
    joined(bathhall_ay.hook(False), [(bays.wall(), (0., 0., -1.69))])


def test_funeral_carving_and_grain(kit):
    stock, works = kit
    import sets
    closed, broken, bearer = works.tomb(), works.tomb(True, 7), sets.bearer()
    for piece in (closed, broken, bearer):
        sheets = piece.merged()
        assert len(sheets) <= 7
        assert sum(len(p) for p,*_ in sheets.values()) <= 4932
        assert all(np.isfinite(arr).all() for data in sheets.values() for arr in data)
    np.testing.assert_allclose(closed.boxes[:-1], broken.boxes)
    np.testing.assert_allclose(closed.boxes[-1], [0,0,1.10,2.5,.805,.3,0])
    np.testing.assert_allclose(bearer.boxes, [[0,0,.17,1.04,.95,.34,0],[0,.04,1.4,.72,.56,2.2,0]])
    # White stone across the cambered lid. Measure the actual surface
    # area relative to the UV tile, omitting narrow raised mouldings.
    p, uv, _, _ = closed.merged()[stock.WHITE]
    mask = (p[...,2].min(1) > .98) & (np.ptp(p[...,0],axis=1) > .1)
    edges = np.diff(p[mask],axis=1)
    physical = np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    mapped = abs(np.linalg.det(np.diff(uv[mask],axis=1))) * works.TILE[stock.WHITE]**2
    assert physical.sum()/2 > 2.
    np.testing.assert_allclose(mapped,physical,rtol=.16)
    # Relief along both faces and individual stone fingertips curled
    # across the bottom of the shard.
    side = p.reshape(-1,3)
    side = side[(abs(side[:,0])<1.1)&(side[:,2]>.45)&(side[:,2]<.68)]
    assert side[:,1].min() < -.65 and side[:,1].max() > .65
    hands = bearer.merged()[stock.WHITE][0].reshape(-1,3)
    front = hands[(abs(hands[:,0])<.06)&(hands[:,1]>.445)&(hands[:,2]>1.2)]
    assert len(front) > 0 and np.ptp(front[:,2]) > .10


def test_carved_course_and_stair_keep_the_hall_clear(kit):
    import bays
    for m, base in ((bays.stair(worn=True), bays.stair()),
                    (bays.wall(carved=True), bays.wall())):
        assert m.boxes == base.boxes and m.count < 3000
        for p, uv, c, n in m.merged().values():
            assert all(np.isfinite(a).all() for a in (p, uv, c, n))
            area = np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=-1)
            assert min(area) > 1e-6


@pytest.mark.parametrize('seed', range(3))
def test_guard_facing_and_drums(kit,seed):
    import bays
    import guard_ay as guard
    stock,_ = kit
    for key,old in [('AyStripTop',bays.strip('top')),('AyStripMid',bays.strip()),
                    ('AyWallPlain1',bays.wall(seed=1)),('AyWallBraid',bays.wall(carved=True))]:
        m = guard.lining(key,seed)
        assert m.boxes==old.boxes and set(m.parts)==set(old.parts)
        p,_,c,_ = m.merged()[stock.WHITE]
        assert (p[...,1]>.015).any() and c.min()<.3
        assert m.count*2 < 6000
        assert all(np.isfinite(v).all() for row in m.merged().values() for v in row)
    for arc in ('in','out','half'):
        ext = guard.pier(arc,seed,upper=True)
        assert ext.count<300 and not ext.boxes
        assert set(ext.parts)=={stock.TRIM}
        np.testing.assert_allclose(ext.bounds(),bays.pier_up(arc).bounds(),atol=1e-8)
        m = guard.pier(arc,seed)
        assert m.boxes==bays.pier(arc).boxes and m.count*2<6000
        p,_,c,_ = m.merged()[stock.WHITE]
        assert np.isclose(p[...,2].min(),.46) and np.isclose(p[...,2].max(),3.75)
        assert np.ptp(np.linalg.norm(p[p[...,2]==.508][:,:2],axis=1))>.04
        assert all(np.isfinite(v).all() for row in m.merged().values() for v in row)
    m = guard.breach(seed)
    assert m.boxes==bays.wall("broken",seed).boxes
    earth = m.merged()[stock.SILT][0]
    assert earth[...,1].max()<-.67 and earth[...,1].min()<-1.1
    assert m.merged()[stock.BARK][0][...,1].min()<-.8


@pytest.mark.parametrize("seed",[1,2])
def test_guard_fall_and_rooted_bay_preserve_their_solids(kit,seed):
    import guard_ay as guard
    import bays
    stock,works = kit
    for old,new in [(works.drums(4,.34,seed),guard.drums(seed=seed)),
                    (bays.wall("broken",seed),guard.breach(seed))]:
        assert np.allclose(new.boxes,old.boxes)
        assert new.count<5500
        assert all(np.isfinite(v).all() for row in new.merged().values() for v in row)
    p = guard.breach(seed).merged()[stock.BARK][0]
    assert p[...,1].min()<-.29 and p[...,1].max()>.24


@pytest.mark.parametrize("hand",[-1,1])
def test_guard_drawer_fittings_keep_the_full_first_shelf_clear(kit,hand):
    import guard_ay as guard
    m = guard.fittings(hand=hand)
    assert not m.boxes
    for p,*_ in m.merged().values():
        # The registered usable board is 1.48 x .40 m and has .385 m headroom.
        lo,hi = np.array([-.74,.05,.595]),np.array([.74,.45,.98])
        clear = ((p.min(axis=1)>=hi)|(p.max(axis=1)<=lo)).any(axis=1)
        assert clear.all()


def test_far_fern_keeps_every_leaf(kit):
    import gemin_ay
    stock, _ = kit
    m = gemin_ay.shade_ferns(lambda x, y: 0., -1, 1)
    assert max(np.subtract(*m.bounds()[::-1])) > 7
    assert 0 < m.distant.count == m.count // 7
    for near, far in zip(m.parts[stock.LEAF], m.distant.parts[stock.LEAF], strict=True):
        assert len(near[0]) == 56 and len(far[0]) == 8
        for a, b in zip(near[:2], far[:2]):
            for corner in b.reshape(-1, a.shape[-1]):
                assert np.any((a == corner).all(axis=-1))


@pytest.mark.parametrize("seed", range(3))
@pytest.mark.parametrize("rows", (4,5,8))
def test_cascade_tips_follow_sunken_joints(kit, seed, monkeypatch, rows):
    import roots_ay
    _, works = kit
    seats = works.seats(state="broken", seed=seed)
    # Measure the last two rings actually emitted, after smoothing and
    # thinning the paths. A tip buried anywhere in a slab is insufficient.
    tips = []
    heels = []
    grid = works.Mesh.grid

    def measure(mesh, mat, p, *args, **kwargs):
        if mat == roots_ay.BARK:
            tips.append(p[-2:,:-1].mean(axis=1) + [0.,0.,(10-rows)*.42])
            if p.shape[1] == 6:  # five-sided bearing arms
                ring = p[len(p)//2,:-1]
                heels.append(np.linalg.norm(ring-ring.mean(axis=0),axis=1).mean())
        return grid(mesh, mat, p, *args, **kwargs)

    monkeypatch.setattr(works.Mesh, "grid", measure)
    runner = works.cascade(seed, rows=rows, r0=7.5+(10-rows)*.8, host=seats)
    assert len(tips) == rows+(rows-1)//2
    assert len(heels) == rows-1 and min(heels) > .04
    assert not runner.boxes and not runner.hulls
    assert runner.count <= 1458
    for neck, tip in tips:
        row = int(tip[2] / .42)
        edges = [stone[5:7,k] for stone in seats.seat_lips[row] for k in (0,-1)]
        a,b = min(edges, key=lambda e: abs(e[1,1]-tip[1]))
        fraction = (tip[0]-a[0])/(b[0]-a[0])
        assert 0 < fraction < 1
        seam = a + fraction*(b-a)
        assert tip[2] < seam[2]-.025 < seam[2] < neck[2]
        entry = tip + (neck-tip)*((seam[2]-tip[2])/(neck[2]-tip[2]))
        assert np.linalg.norm(entry-seam) < .009


@pytest.mark.parametrize("seed,hand,height", [(0,1,5.85),(1,-1,4.69)])
def test_storm_root_forks_and_cheek_grips(kit,seed,hand,height,monkeypatch):
    import roots_ay as roots
    paths = []
    grid = roots.Mesh.grid

    def measure(mesh, mat, p, *args, **kwargs):
        if mat == roots.BARK:
            paths.append(p[:,:-1].mean(axis=1))
        return grid(mesh, mat, p, *args, **kwargs)

    monkeypatch.setattr(roots.Mesh, "grid", measure)
    cords = roots.suckers(seed, hand, height)
    shoulders = [p for p in paths if len(p) > 10]
    assert len(shoulders) == 4
    for p in shoulders:
        # Even the shortest stock needs room to round the split.
        axes = roots.unit(np.diff(p, axis=0))
        assert np.min(np.sum(axes[1:] * axes[:-1], axis=1)) > .45

    paths.clear()
    skirt = roots.skirt(seed, hand, height)
    toes = np.array([p[-1] for p in paths if len(p)>20])
    assert len(toes) == 6 and np.max(toes[:,2]) < -3.36
    assert np.ptp(toes[:,1]) > .8
    assert skirt.count + cords.count <= 7880
    assert not (skirt.hulls or skirt.boxes or cords.hulls or cords.boxes)


@pytest.mark.parametrize("height,radius,broken,seed,lean", [
    (6.4, .42, 5.6, 2, .5), (6.4, .42, 5.6, 4, .6),
    (6.4, .42, 5.6, 6, .1), (4.5, .30, 2.8, 3, -.3)])
def test_torn_flutes(kit, height, radius, broken, seed, lean):
    stock, works = kit
    args = (height, radius, broken, seed, lean)
    old = works.column(*args)
    m = works.column(*args, patina=.44, torn=True)
    np.testing.assert_array_equal(m.boxes, old.boxes)
    assert set(m.parts) == set(old.parts)
    assert m.count <= old.count+144
    trim, uv, _, normal = m.merged()[stock.TRIM]
    raw = m.merged()[stock.WHITE][0]
    profile = works.shaft(height, radius)
    i = next(i for i, (_, z, _) in enumerate(profile) if z >= broken)
    r, base, _ = profile[i-1]
    R, top, _ = profile[i]
    # No intermediate ring or straight seam. Each flute reaches the fracture.
    above = trim[..., 2] > base
    edge = np.unique(trim[above], axis=0)
    assert len(edge) == 36 and np.ptp(edge[:, 2]) > .5*r
    xy = edge[:, :2] - edge[:, 2:] * [lean/height, 0.]
    np.testing.assert_allclose(np.linalg.norm(xy, axis=1),
                               r+(R-r)*(edge[:, 2]-base)/(top-base), atol=1e-6)
    radial = trim[above, :2]-trim[above, 2:]*[lean/height, 0.]
    assert np.all(np.sum(normal[above, :2]*radial, axis=1) > .99*r)
    assert np.ptp(uv[above, 1]) > .02
    # The jagged rim and stone face meet exactly, including the wrap.
    from collections import Counter
    faces = np.concatenate([trim[above.any(1)], raw])
    edges = Counter(tuple(sorted((tuple(a), tuple(b)))) for tri in faces
                    for a, b in zip(tri, np.roll(tri, 1, axis=0)) if max(a[2], b[2]) > base)
    assert set(edges.values()) == {2}


@pytest.mark.parametrize("w,d,h", [(1.15,.62,.62), (1.44,.81,.74)])
def test_coffer_carving_clears_straps(kit,w,d,h):
    stock,works = kit
    m = works.coffer(w,d,h)
    assert m.count <= 4932 and len(m.parts) <= 7
    np.testing.assert_allclose(m.boxes,[[0,0,h/2,w+.08,d+.08,h+.1,0]])
    # Every raised leaf and roll fits inside its own mortised frame.
    p = abs(m.merged()[stock.WHITE][0].reshape(-1,3))
    for i,span,depth in [(0,w,d),(1,d,w)]:
        relief = p[p[:,1-i] > depth/2+.001]
        assert relief[:,i].max() <= span/2-.05
        assert relief[:,1-i].max() > depth/2+.035
    uv = m.merged()[stock.TRIM][1]
    lo,hi = works.band("script")
    assert not np.any((uv[...,1] > lo) & (uv[...,1] < hi))


@pytest.mark.parametrize("opened", [True,False])
def test_tomb_carved_lid(kit,opened):
    stock,works = kit
    m = works.tomb(opened,1)
    assert m.count <= 4932 and len(m.parts) <= 7
    assert len(m.boxes) == (2 if opened else 3)
    if not opened:
        p = m.merged()[stock.WHITE][0].reshape(-1,3)
        # A worn arris still rises above the boat's 1.309 m crown.
        assert 1.34 < p[:,2].max() < 1.38


@pytest.mark.parametrize("live", [True,False])
def test_keystone_castings(kit,live):
    stock,works = kit
    m = works.keystone(live,oval=True)
    assert m.count <= 4932 and len(m.parts) <= 7
    p = m.merged()[stock.METAL][0].reshape(-1,3)
    for axis,at,r in [(1,(.48,0,1.49),.098),(2,(.15,.095,.79),.093)]:
        section = np.delete(p-at,axis,axis=1)
        edge = section[np.isclose(np.linalg.norm(section,axis=1),r)]
        assert len(np.unique(edge.round(5),axis=0)) >= 12


@pytest.mark.parametrize("w,d,h", [(1.16,.82,1.68), (1.22,.88,1.74)])
def test_press_thread_and_socket(kit,w,d,h):
    import bloom_ay
    stock,_=kit
    frame=bloom_ay.press(w,d,h)
    p,uv,c,n=frame.merged()[stock.BRONZE.mat]
    r=np.linalg.norm(p[...,:2],axis=2)
    # Both flanks turn outwards. Each turn should have under a millimetre
    # of chord error on the crest and leave darker roots inside the shaft.
    flank=np.isclose(r,.075).any(1)
    assert np.all(np.sum(p[flank,:,:2]*n[flank,:,:2],axis=2)>0)
    crest=flank[:,None] & (r>.08)
    heights=np.unique(p[crest,2])
    assert heights[0]==pytest.approx(.749)
    assert heights[-1]==pytest.approx(h-.234)
    assert .098*(1-np.cos(13*np.pi/(len(heights)-1)))<.001
    assert np.max(r[crest])==pytest.approx(.098)
    assert np.max(r[crest & np.isclose(p[...,2],h-.234)])<.087
    assert c[crest].min()>c[np.isclose(r,.075)].max()
    # The two socket lips get the rubbed bronze. The broad barrel takes
    # the edged strap between them, with a full repeat around its girth.
    for z,row in [(.119,"worn"),(.158,"strap"),(.322,"worn")]:
        lip=uv[np.isclose(p[...,2],h-.102+z) & (r<.10)]
        lo,hi=stock.BRONZE.v(row,[1.,0.])
        assert np.all((lip[:,1]>=lo-1e-6)&(lip[:,1]<=hi+1e-6))
        assert np.ptp(lip[:,0])>=1.


def test_court_tomb_replaces_the_chest_instead_of_layering_it(kit):
    import atelier_ay
    _, works = kit
    open_tomb = works.tomb(True, 1)
    base = works.tomb(True, 1, footing_only=True)
    carved = atelier_ay.sarcophagus(base)
    assert carved.boxes == open_tomb.boxes
    assert carved.count < 4600
    assert all(p[..., 2].max() < .6 for p, *_ in base.parts[works.WHITE])


def test_gallery_books_have_a_heel_and_a_stop(kit):
    import library_ay as library
    stock,_=kit
    hands=set()
    for seed in (0,1,3,4,5,6,7,8,9):
        w,h,clear=(3.28,2.78,(2,)) if seed<5 else (2.93,2.48,())
        books=library.codices(w,h,5,seed,clear)
        assert books.count<6000
        rows={}
        # One batch per binding, including its projecting spine and cords.
        for points,*_ in books.parts[stock.CODEX]:
            p=points.reshape(-1,3)
            z=p[:,2].min()
            j=round((z-.16)*5/(h-.36))
            assert j not in clear and np.isclose(z,.16+j*(h-.36)/5)
            assert p[:,2].max()<=z+(h-.36)/5-.05
            assert abs(p[:,0]).max()<w/2-.14
            assert .04<p[:,1].min()<p[:,1].max()<.47
            rows.setdefault(j,[]).append(p)
        for row in rows.values():
            row.sort(key=lambda p:p[:,0].min())
            for a,b in zip(row,row[1:]):
                assert a[:,0].max()<=b[:,0].min()+1e-7
            for i,p in enumerate(row):
                heel=p[np.isclose(p[:,2],p[:,2].min()),0]
                if np.ptp(heel)>.03:
                    continue
                hand=1 if p[p[:,2].argmax(),0]>heel.mean() else -1
                hands.add(hand)
                assert 0<=i+hand<len(row)
                neighbour=row[i+hand]
                x=(hand*p[:,0]).max()
                head=p[np.isclose(hand*p[:,0],x)]
                side=neighbour[np.isclose(hand*neighbour[:,0],x)]
                assert len(side) and side[:,2].max()>=head[:,2].max()
                assert np.ptp(side[:,2])>.2
                assert min(head[:,1].max(),side[:,1].max())-max(head[:,1].min(),side[:,1].min())>.14
    assert hands=={-1,1}


def test_laundry_follows_cord_between_posts(kit):
    import arches_ay as a
    rope=np.array(a.craft.sag((-.8,0,1.75),(5.2,0,1.75),.216,36))
    sheets=a.washing().parts[kit[0].CLOTH]
    assert len(sheets)==5
    for xyz,*_ in sheets:
        points=np.unique(xyz.reshape(-1,3),axis=0)
        x,y,z=points.T
        above=z-np.interp(x,rope[:,0],rope[:,2])
        # The cloth clears the twelve millimetre cord, turns over
        # it and hangs down again behind, rather than meeting a chord.
        crest=above>.0139
        assert crest.sum()==16
        np.testing.assert_allclose(above[crest],.014,atol=.0001)
        for side in (-1,1):
            assert np.min(above[side*y>.015])<-.23


@pytest.mark.parametrize("seed",(-1,1))
def test_occupied_road_masonry(kit,seed):
    import spans_ay as s
    import arches_ay as a
    for make in (s.breach,s.broken_ribs,s.mantle,s.retaining,s.stringer,s.wall_vine,s.soffit):
        m=make(seed)
        assert 0<m.count<=6000 and len(m.parts)<=9
        assert all(np.isfinite(x).all() for part in m.merged().values() for x in part)
    for m in (a.bend(seed),a.lane(2.1,5.69,77),a.apron(),a.stair()):
        assert kit[0].PAVE not in m.parts
        assert m.count<=6000


def test_porch_barrel_channels_run_downhill(kit):
    import arches_ay as a
    p,uv,_,n=a.porch().merged()[a.TILE]
    upper=(n[...,2]>.65).all(1)
    assert upper.sum()>=7*24*2
    # The ridges run in V, so at constant x a pan keeps the same U.
    np.testing.assert_allclose(uv[upper,:,0],p[upper,:,0]/(5.44/24*18),atol=1e-6)
    assert np.all(np.ptp(uv[upper,:,1],axis=1)>.08)


def test_occupied_road_fittings(kit):
    import arches_ay as a
    import dock_ay as d
    import porch_ay as p
    import underroad_ay as u
    for m in (a.arch(),p.shade(1),p.shade(-1),d.rack(),d.pot(),a.repairs(1),a.repairs(-1),p.threshold(),
              p.line(-1),p.line(1),u.cellar_portal(),u.flight(),u.baluster(3.74)):
        assert 0<m.count<=5200 and len(m.parts)<=7
        for rows in m.merged().values():
            assert all(np.isfinite(arr).all() for arr in rows)


@pytest.mark.parametrize("sign",[-1,1])
def test_rain_roots_clear_the_activation_walk(kit,sign):
    import gemin_ay as g
    beds=[g.fold(sign,i) for i in range(3)]
    m=g.seam_roots(beds,114+sign)
    assert 0<m.count<3600 and not m.hulls and not m.boxes
    for p,uv,c,n in m.merged().values():
        assert p[...,2].min()>2.8
        assert all(np.isfinite(v).all() for v in (p,uv,c,n))


def test_occupied_road_hearth_and_cushions(kit):
    import underroad_ay as u
    for m in (u.hearth(),u.settle(side=-1),u.settle(side=1)):
        assert 0<m.count<=5200
        for p,uv,c,n in m.merged().values():
            assert all(np.isfinite(v).all() for v in (p,uv,c,n))
            assert c.min()>=0.
