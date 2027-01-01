"""Write one complete selection of the show, including its rooms.

python cities/show-ayleid/export_ay.py theatre
python cities/show-ayleid/export_ay.py theatre sculptor bath library gemin arches

Run sheets_ay.py and record.py first. Pass --draft PATH to use a separate
draft containing the checked room records. The selection replaces the world
list, so include every finished scene on the command line.
"""
import argparse
import hashlib
import importlib
import json
import math
from pathlib import Path

import numpy as np

import ground
import record
import stock
from halls import Place, write
from lite import cliff, cost, dds, faces, fire, leaves, mesh, nif, plants, shade

U = nif.U
FOLDER = r'Argonia\Ayleid'
BOTH = {k for k, v in stock.LOOKS.items() if v.get('two') or v.get('cutout')}
MAPS = ground.KIT / 'draft/maps'


def world(p, origin=(0., 0.)):
    a = np.array(p, float)
    a[:2] += origin
    return (a * U).round(3).tolist()


def clockwise(a):
    return round(-a % math.tau, 7)


def lines(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(''.join(json.dumps(q, separators=(',', ':')) + '\n' for q in rows))


def land(draft, scenes):
    """Heights in units on the 128-unit grid. Leave a soft margin beyond each hill."""
    centres = np.array([ground.AT[s] for s in scenes])
    x, y = [np.arange(math.floor((a-160)*U/128), math.ceil((b+160)*U/128)+1)*128
            for a, b in zip(centres.min(0), centres.max(0))]
    X, Y = np.meshgrid(x/U, y/U)
    h = np.round(ground.ground(X, Y)*U/8)*8
    dist = np.minimum.reduce([np.hypot(X-a, Y-b) for a, b in centres])
    w = 1-ground.ease(60., 80., dist)
    step = max(float(np.abs(np.diff(h, axis=i)).max()) for i in (0, 1))
    if step > 1016:
        raise ValueError(f'Land rises {step} units in a step')
    np.savez_compressed(draft/'land.npz', x=x, y=y, z=h.astype('f4'), weight=w.astype('f4'))
    return dict(steepest_step=step, samples=int((w > 0).sum()), source='show ground')


def distant(m):
    """Reduce the structural skin as one surface so adjacent materials share edges.

    Thin applied ornament, foliage and emitting stones disappear first. The
    same tile size on the main masonry keeps blocks at their actual scale.
    """
    if hasattr(m, "distant"):
        if not 0 < m.distant.count <= m.count//7:
            raise ValueError(f'Far cut has {m.distant.count} triangles, needs 1 to {m.count//7}')
        return m.distant
    skin = {k: p for k, (p, *_) in m.merged().items()
            if k not in BOTH and not stock.LOOKS[k].get('glow')}
    if not skin:
        raise ValueError('No structural skin for the far cut')
    mat = max(skin, key=lambda k: np.linalg.norm(np.cross(
        skin[k][:, 1]-skin[k][:, 0], skin[k][:, 2]-skin[k][:, 0]), axis=1).sum())
    if mat == stock.TRIM:
        mat = stock.WHITE
    t = np.concatenate(list(skin.values()))
    goal = m.count//7
    v, f = cliff.simplify(t.reshape(-1, 3), np.arange(t.size//3).reshape(-1, 3), int(goal*.94))
    if not 0 < len(f) <= goal:
        raise ValueError(f'Far cut has {len(f)} triangles, needs 1 to {goal}')
    q = mesh.Mesh()
    q.tris(mat, v[f], [mesh.planar(p, mat) for p in v[f]])
    return q


def sightlines(name, place, views, exterior):
    """The leaf's face is +y, opposite to the convention in lite.leaves."""
    refs = [(k, (x, y, z), t, 1., name) for k, x, y, z, t in place.refs]
    doors = {d['base'] for d in place.doors}
    # Reverse the leaf's local axes and its placement together. Its world
    # triangles are unchanged, but the test now looks from the arrival.
    test = dict(Place.PIECES)
    for key in doors:
        test[key] = mesh.Mesh().add(test[key], yaw=math.pi)
    approached = [(k, at, a+math.pi if k in doors else a, s, label)
                  for k, at, a, s, label in refs]
    shut = leaves.hidden(test, approached, lambda r: r[0] in doors)
    if shut:
        raise ValueError(f'{name} doors obscured: {shut}')
    eyes = [v[0] for v in views.values()]
    for d in place.doors:
        a = d['turn']
        eyes.append(np.array(d['at'])+[-1.3*math.sin(a), 1.3*math.cos(a), 1.6])
    if exterior:
        a, b = ground.AT[name]
        for r in (24., 48.):
            for angle in np.arange(16)*math.pi/8:
                x, y = r*math.cos(angle), r*math.sin(angle)
                eyes.append([x, y, max(0., float(ground.ground(x+a, y+b)))+1.65])
    else:
        for z in place.zones:
            x, y, _ = (np.array(z['lo'])+z['hi'])/2
            eyes.append([x, y, z['lo'][2]+1.65])
    return refs, eyes


def finish(parts, groups):
    """Sample every space against the unchanged triangles, then close backs once.

    Inserting triangles between passes would move the sample sites of all
    later faces in lite.faces.backs. Instead, combine all observed backs
    by model and check the actual added triangles against those face ids.
    """
    refs = []
    masks = {}
    for key, m in parts.items():
        # Coalesce the many small strips before ray casting and shading.
        m.parts = {k: [v] for k, v in m.merged().items()}
        masks[key] = {k: np.zeros(len(row[0][0]), bool)
                      for k, row in m.parts.items() if k not in BOTH}
    for i, (tag, group, eyes) in enumerate(groups):
        t, _ = faces.world(parts, group, BOTH)
        # The ground occludes buried stone but is never a kit model.
        if tag.endswith('/outside'):
            land_tri = ground.patch(tag.split('/')[0]).merged()['land'][0]
            t = np.concatenate((t, land_tri[:, ::-1]))
        seen = np.zeros(len(t), bool)
        seen[list(faces.backs(t, eyes, reach=160., each=len(eyes)))] = True
        start = 0
        for key, *_ in group:
            for mask in masks[key].values():
                mask |= seen[start:start+len(mask)]
                start += len(mask)
        print(tag, int(seen[:start].sum()), 'visible backs to close', flush=True)
        # Separate spaces for the shadow rays, including rooms with a common origin.
        refs.extend((k, (x+i*500., y, z), t, size, label) for k, (x, y, z), t, size, label in group)
    for key, m in parts.items():
        for mat, mask in masks[key].items():
            if not mask.any():
                continue
            p, u, c, n = m.parts[mat][0]
            rev = p[mask, ::-1]
            m._put(mat, rev, u[mask, ::-1], c[mask, ::-1], -n[mask, ::-1])
            if not faces.twinned(np.concatenate((p[mask], rev))).all():
                raise ValueError(f'{key}: unpaired back on {mat}')
    shade.place(parts, refs, skip={k for k, v in stock.LOOKS.items() if v.get('glow')})


def models(draft, parts, outside, doors, furniture, tops):
    root = draft/'Data'
    folder = Path('meshes/Argonia/Ayleid')
    bases, rows, lod = {}, [], {}
    for name, m in sorted(parts.items()):
        key = 'ARG'+name
        lo, hi = m.bounds()
        bounds = [*(math.floor(v*U) for v in lo), *(math.ceil(v*U) for v in hi)]
        bases[key] = dict(edid=key, sig='DOOR' if name in doors else 'STAT',
                          model=f'{FOLDER}\\{key}.nif', obnd=bounds)
        row = dict(path=root/folder/f'{key}.nif', parts=m.merged(), boxes=m.boxes, hulls=m.hulls)
        if name in furniture:
            row['kind'] = 'furniture'
        if name in tops:
            row['goods'] = True
        rows.append(row)
        if name in outside and max(np.subtract(hi, lo)) > 7:
            try:
                cut = distant(m)
            except ValueError as exc:
                raise ValueError(f'{name}: {exc}') from exc
            rows.append(dict(path=root/'LOD'/folder/f'{key}_lod_0.nif', far=True, parts=cut.merged()))
            lod[key] = dict(full=m.count, far=cut.count, shapes=len(cut.parts))
    used = sorted({k for q in rows for k in q['parts']})
    need = {k+s for k in used for s in ('', '_n', '_g') if s != '_g' or stock.LOOKS[k].get('glow')}
    if missing := sorted(k for k in need if not (MAPS/f'{k}.png').is_file()):
        raise ValueError(f'Paint sheets_ay.py first, missing {missing}')
    # The writer uses part keys as shape names. Keep the kit's DDS path
    # but mark the actual leaf cards as foliage for lite.walked.parts.
    # Bark, earth, masonry and the mixed cover atlas stay in the walk.
    looks = dict(stock.LOOKS, leaf=stock.LOOKS[stock.LEAF])
    for row in rows:
        shapes = row["parts"]
        if row["path"].stem == "ARGAySculptorsKnife":
            # The bright silver uses the unlit reflective atlas. Only its
            # impact material differs from the chipped crystals.
            looks["silver"] = dict(stock.LOOKS[stock.QUARTZ], solid="metal")
            shapes["silver"] = shapes.pop(stock.QUARTZ)
        if stock.LEAF in shapes:
            assert "leaf" not in shapes
            shapes["leaf"] = shapes.pop(stock.LEAF)
    counts = nif.write(rows, 'Argonia', looks)
    tex = root/'textures/Argonia/Ayleid'
    packed = dds.pack(MAPS, tex, used, jobs=2)
    keep = {q['path'] for q in rows}
    for p in (root/folder, root/'LOD'/folder):
        for path in p.glob('ARGAy*.nif'):
            if path not in keep:
                path.unlink()
    for path in tex.glob('Ay*.dds'):
        if path.name not in packed:
            path.unlink()
    costs = json.loads((draft/'cost.json').read_text())
    write(draft/'cost.json', {k: costs[k] for k in bases})
    write(draft/'bases.json', {k: b for k, b in bases.items() if k[3:] in outside})
    write(draft/'rooms/bases.json', {k: b for k, b in bases.items() if k[3:] not in outside})
    write(draft/'lod.json', lod)
    return dict(bases=len(bases), far_models=len(lod), sheets=len(used),
                dds_bytes=sum(v[2] for v in packed.values()),
                solids=sum(n['solids'] for n in counts.values()))


def exterior(scene, place, rows):
    centre = ground.AT[scene]
    positions = {}
    for k, x, y, z, a in place.refs:
        pos = world((x, y, z), centre)
        angle = clockwise(a)
        tag = hashlib.sha256(str((scene, k, pos, angle)).encode()).hexdigest()[:16]
        row = dict(id='ay-'+tag, key='ARG'+k, pos=pos, turn=angle, scale=1.,
                   cell=[math.floor(v/4096) for v in pos[:2]], section=scene)
        rows['refs'].append(row)
        positions.setdefault(k, []).append(row)
    for door in place.doors:
        at, t = door['at'], door['turn']
        point = world(at, centre)
        row = min(positions[door['base']], key=lambda q: math.dist(q['pos'], point))
        if math.dist(row['pos'], point) > .1*U:
            raise ValueError(f"Missing leaf at {door['slot']}")
        arrival = door.get('arrival') or [at[0]-math.sin(t)*1.3, at[1]+math.cos(t)*1.3, at[2], t]
        spot = world(arrival[:3], centre)
        rows['interactions'].append(dict(row, slot=door['slot'], partner=door['slot']+'/in',
                                         kind='entry', building=scene, says=door['says'],
                                         arrival=spot, facing=clockwise(arrival[3])))
        rows['spots'].append(dict(id=door['slot']+'/arrival', kind='stand', at=spot,
                                  metres=[v/U for v in spot], turn=clockwise(arrival[3])))
    for name, local in getattr(place, 'stands', {}).items():
        spot = world(local, centre)
        rows['spots'].append(dict(id=f'ayleid/{scene}/{name}', kind='stand', at=spot,
                                  metres=[v/U for v in spot], turn=0.))
    for key in ('plants', 'fires', 'lights'):
        for r in getattr(place, key):
            q = dict(r, id=scene+'-'+r['id'], at=world(r['at'], centre))
            if r.get('light_at'):
                q['light_at'] = world(r['light_at'], centre)
            if key == 'lights':
                q.setdefault('kind', 'glow')
                q.setdefault('strength', round(min(1.6, q['watts']/110), 2))
            if q.get('shadow'):
                raise ValueError(f"{q['id']} casts a shadow outdoors")
            rows[key].append(q)
    for w in place.water:
        at = world(w['at'], centre)
        rows['water'].append(dict(w, at=at, level=at[2], outline=[world(p, centre) for p in w['outline']]))


def space(make):
    """Build independently so a name reused at another size cannot silently borrow the first mesh."""
    library = Place.PIECES
    Place.PIECES = {}
    try:
        place = make()
        for key, piece in Place.PIECES.items():
            if key in library:
                first = library[key]
                a, b = first.merged(), piece.merged()
                if (a.keys() != b.keys() or first.boxes != piece.boxes
                        or len(first.hulls) != len(piece.hulls)
                        or any(not np.array_equal(x,y) for x,y in zip(first.hulls,piece.hulls))
                        or any(not np.array_equal(x,y) for k in a for x,y in zip(a[k],b[k]))):
                    raise ValueError(f"{place.name}: {key} already names a different piece")
        library.update(Place.PIECES)
        return place
    finally:
        Place.PIECES = library


def outdoor_lights(rows):
    """Reject a close pair before the costly visibility and shade passes."""
    sources = [(q["id"], q["at"]) for q in rows["lights"]]
    sources.extend((q["fire"], world(q["at"])) for q in fire.lights(rows["fires"], U, True))
    for i, (name, point) in enumerate(sources):
        for other, at in sources[:i]:
            gap = math.dist(point, at)/U
            if round(gap, 1) < cost.LIMITS["lamp_gap"]:
                raise ValueError(f"{name} and {other} only {gap:.2f} m apart outdoors")
    return [at for _, at in sources]


def build(draft, scenes):
    Place.PIECES.clear()
    rows = {k: [] for k in ('refs', 'interactions', 'spots', 'lights', 'fires', 'plants', 'water')}
    outside, doors, furniture, tops, keys = set(), set(), set(), set(), set()
    groups, placements = [], []
    for scene in scenes:
        module = importlib.import_module(scene)
        room, front = space(module.inside), space(module.outside)
        name = record.ROOMS[scene]
        file = draft/'rooms'/name/'room.json'
        rec = json.loads(file.read_text())
        expected = [('ARG'+key, record.r4((U*x, U*y, U*z)), round(-yaw, 5))
                    for key, x, y, z, yaw in room.refs]
        if [(r['mesh'], r['position'], r['yaw']) for r in rec['refs']] != expected:
            raise ValueError(f'{name} placements changed, run record.py {scene}')
        if {d['partner'] for d in rec['doors']} != {d['slot'] for d in front.doors}:
            raise ValueError(f'{name} has unmatched doors')
        placements.extend(dict(r, section=name) for r in rec['refs'])
        exterior(scene, front, rows)
        outside.update(q[0] for q in front.refs)
        for side, p in [('outside', front), ('inside', room)]:
            keys.update(q[0] for q in p.refs)
            doors.update(d['base'] for d in p.doors)
            furniture.update(q['key'] for q in p.things)
            tops.update(q['key'] for q in p.things if q['top'])
            groups.append((scene+'/'+side, *sightlines(scene, p, module.VIEWS[side], side == 'outside')))
    parts = {k: Place.PIECES[k] for k in sorted(keys)}
    lit = outdoor_lights(rows)
    finish(parts, groups)
    n = models(draft, parts, outside, doors, furniture, tops)
    lines(draft/'rooms/placements.jsonl', placements)
    lines(draft/'refs.jsonl', rows.pop('refs'))
    for k, v in rows.items():
        write(draft/(k+'.json'), v)
    costs, refs, _, eyes, _ = cost.export(draft)
    view = cost.scene(costs, [(k, at, -a, s) for k, at, a, s in refs], lit, eyes)
    print(cost.report(view))
    n.update(anchor=[0, 0], units_per_metre=U, placements=len(refs), doors=len(rows['interactions']),
             rooms=len(scenes), room_placements=len(placements), lights=len(lit),
             plants=len(rows['plants']), land=land(draft, scenes), view=view['view'], square=view['square'])
    # Count the assembled shell apart from furniture and outdoor views.
    n["sections"] = {}
    for tag, group, _ in groups:
        shell = ware = 0
        for key, *_ in group:
            triangles = parts[key].count
            if key in furniture:
                ware += triangles
            else:
                shell += triangles
        n["sections"][tag] = dict(shell=shell, furniture=ware, references=len(group))
    write(draft/'counts.json', n)
    bad = cost.faults('show-ayleid', draft)+cost.over(view)
    for check in (fire.export, plants.export):
        bad.extend(f'{where}: {q}' for where, problems in check(draft) for q in problems)
    if bad:
        raise SystemExit('\n'.join(bad))
    print(json.dumps(n))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenes', nargs='+', choices=ground.AT)
    parser.add_argument('--draft', type=Path, default=ground.HERE/'draft')
    args = parser.parse_args()
    build(args.draft.resolve(), list(dict.fromkeys(args.scenes)))
