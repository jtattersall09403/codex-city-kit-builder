"""Frozen predecessor controls. Run from an isolated site, see dres-section/baseline."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import cos, sin
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path.cwd() / 'src'))

CAMERA = [[2.45, .12, 1.60], [-1.45, -3.05, 1.52], 19]
ROOMS = ('HomeThorn_Canal25', 'HomeThorn_Riana', 'Home17', 'Home20')


def read(p):
    return json.loads(Path(p).read_bytes())


def write(p, data):
    Path(p).write_text(json.dumps(data, indent=1, allow_nan=False) + '\n')


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def exterior(b):
    """Run the real exterior kit locally. Only the layout is needed for survey."""
    import house
    rows = []
    a = b['a']

    def put(key, u, v, h=0, yaw=0, section=None):
        rows.append([key, b['x'] + cos(a)*u - sin(a)*v,
                     b['y'] + sin(a)*u + cos(a)*v, b['z'] + h,
                     a + yaw, section or b['id'], 1, 1, 1])

    house.assemble({}, put, b['style'], b['w'], b['d'], b['levels'])
    return {'layout': rows}


def bake(root):
    import homestead, roomkit, thorn_rooms
    meta = read('scales.json')
    thorn = {b['id']: b for b in read('plan.json')['buildings']}
    gideon = read('homestead.json')
    for key in ROOMS:
        folder = root / key
        if key.startswith('HomeThorn_'):
            b = thorn[key.split('_')[1]]
            thorn_rooms.bake_one(root, b, exterior(b), meta)
        else:
            # Same generator, separate placements and seating as Gideon roomset.
            k = key[4:]
            house = homestead.House(k, gideon[k])
            record = dict(house.room(), operator='homestead')
            parts = [[key, 0, 0, 0, 0], ['Leaf', *record['transform']], *record['parts']]
            layout = [[*p, house.name, 1, 1, 1] for p in parts]
            lib = {key: house.build, 'Leaf': roomkit.leaf, 'Casement': roomkit.casement}
            model, counts = roomkit.bake(folder, lib, layout, meta)
            roomkit.seat(folder, model, record)
            record.update(lights=roomkit.lights('homestead', model), triangles=counts)
            write(folder / 'room.json', record)
            print(key, counts, flush=True)



def probe(folder, level, camera=CAMERA):
    """Inspect first-hit groups, reverse faces, and actual paired section depths."""
    import numpy as np
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    from fabric import frame
    from screenray import rays
    import roomcheck

    atlas = folder / 'atlas'
    model = read(atlas / 'city.json')
    scene = EmbreeScene()
    meshes = []
    groups = []
    if level == 'collision':
        tri = roomcheck.geometry(atlas, model, 'collision')
        meshes.append(TriangleMesh(scene, np.ascontiguousarray(tri, dtype='f')))
    else:
        data = np.memmap(atlas / f'city{level}.bin', mode='r', dtype='<f4').reshape(-1, 8)
        for key, x, y, z, a, _, *scale in model['layout']:
            for mat, off, n in model['pieces'][str(key)][str(level)]:
                v = data[off//32:off//32+n, :3] @ (np.diag(scale) @ frame(a).T) + [x,y,z]
                meshes.append(TriangleMesh(scene, np.ascontiguousarray(v.reshape(-1,3,3), dtype='f')))
                groups.append(f'{key}/{mat}')

    def cast(p, d):
        return scene.run(np.array(p, dtype='f', order='C'), np.array(d, dtype='f', order='C'), output=1)

    result = {}
    if level != 'collision':
        for w, h in ((16, 12), (40, 30)):
            xy = [[x, y] for x in range(w) for y in range(h)]
            p, d = rays(camera, xy, [w, h])
            hit = cast(p, d)
            good = hit['geomID'] >= 0
            dist = hit['tfar'][good]
            reverse = np.sum(hit['Ng'][good] * d[good], axis=-1) > 0
            result[f'{w}x{h}'] = dict(
                hits=Counter(groups[i] for i in hit['geomID'][good]),
                escaped=int((~good).sum()), nearest_m=float(min(dist)),
                within_400mm=int((dist < .4).sum()), reverse=int(reverse.sum()))
            if (dist < .4).mean() > .14 or reverse.mean() > .28 or not good.all():
                raise ValueError('inspect view', folder, level, result)
    eye = camera[0]
    # Cross section 1 m in from the room centre towards the front wall.
    points = [eye] + [[x, -1., 1.60] for x in (-1.6, 0, 1.6)]
    for name, direction in (('floor', -1), ('ceiling', 1)):
        hit = cast(points, [[0, 0, direction]] * len(points))
        result[name + '_z_m'] = [round(z + float(d)*direction, 5) if i >= 0 else None
                                 for (_, _, z), d, i in zip(points, hit['tfar'], hit['geomID'])]
    return result


def audit(folder, out):
    atlas = folder / 'atlas'
    model = read(atlas / 'city.json')
    room = read(folder / 'room.json')
    result = dict(shell=room['shell'], transform=room['transform'], arrival=room['arrival'],
                  triangles=room['triangles'], lights=room['lights'],
                  atlas={f.name: digest(f) for f in sorted(atlas.glob('city*'))},
                  room=digest(folder / 'room.json'), camera=CAMERA,
                  measures={mode: probe(folder, mode) for mode in ('0','1','collision')},
                  layout=model['layout'])
    write(out / (folder.name + '.json'), result)


def diagnostic(folder, out, level, grey, materials):
    """Workshop diffuse diagnostic with the exact sensor, mesh and projection."""
    import thorn_lens

    atlas = folder / 'atlas'
    info = read(out / (folder.name + '.json'))
    if info['atlas'] != {p.name: digest(p) for p in sorted(atlas.glob('city*'))} or \
            info['room'] != digest(folder / 'room.json') or info['camera'] != CAMERA:
        raise ValueError('stale room or camera')
    dest = folder.name + ('-mid' if level else '') + ('-grey' if grey else '')
    image_path = out / (dest + '.jpg')
    if image_path.exists():
        raise FileExistsError(image_path)
    image, report = thorn_lens.render(atlas, CAMERA, 960, level, grey, materials, 6, 20.)
    if report['missing']:
        raise FileNotFoundError(report['missing'])
    image.save(image_path, quality=95, subsampling=0)
    report['image'] = digest(image_path)
    write(out / (dest + '-lens.json'), report)
    print('finished', image_path, report['image'], flush=True)


def render(folder, out, level, grey, camera=CAMERA):
    import tempfile
    import bpy
    from mathutils import Vector
    import roomview

    atlas = folder / 'atlas'
    info = read(out / (folder.name + '.json'))
    if info['atlas'] != {p.name: digest(p) for p in sorted(atlas.glob('city*'))} or \
            info['room'] != digest(folder / 'room.json') or info['camera'] != camera:
        raise ValueError('stale room or camera')
    room = read(folder / 'room.json')
    room['exposure'] = .31
    pose = camera
    opts = SimpleNamespace(spp=16, res=960, clay=grey, graze=None, raw=True)
    with tempfile.TemporaryDirectory() as tmp:
        view = Path(tmp)
        target = view / 'atlas'
        target.mkdir()
        model = read(atlas / 'city.json')
        for p in model['pieces'].values():
            p['0'] = p[str(level)]
        write(target / 'city.json', model)
        (target / 'city0.bin').symlink_to((atlas / f'city{level}.bin').resolve())
        s = roomview.scene_for(view, room, opts)
        cam = s.camera
        eye, aim, lens = pose
        cam.location = eye
        cam.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens = lens
        cam.data.sensor_fit = 'HORIZONTAL'
        cam.data.sensor_width = 36.
        f = out / (folder.name + ('-mid' if level else '') + ('-grey' if grey else '') + '.jpg')
        if f.exists():
            raise FileExistsError(f)
        s.render.image_settings.file_format = 'JPEG'
        s.render.image_settings.quality = 94
        s.render.filepath = str(f.resolve())
        bpy.ops.render.render(write_still=True)
        print('finished', f, digest(f), bpy.app.version_string, flush=True)


def main():
    argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=('bake', 'audit', 'render', 'diagnostic'))
    cli.add_argument('root', type=Path, nargs='?', default=Path('rooms'))
    cli.add_argument('out', type=Path, nargs='?', default=Path('views'))
    cli.add_argument('--only', nargs='+', default=ROOMS)
    cli.add_argument('--materials', type=Path, default=Path('materials'))
    cli.add_argument('--mid', action='store_true')
    cli.add_argument('--grey', action='store_true')
    args = cli.parse_args(argv)
    if args.mode == 'bake':
        bake(args.root)
        return
    args.out.mkdir(exist_ok=True, parents=True)
    for key in args.only:
        if args.mode == 'audit':
            audit(args.root / key, args.out)
        elif args.mode == 'diagnostic':
            diagnostic(args.root / key, args.out, int(args.mid), args.grey, args.materials)
        else:
            if len(args.only) != 1:
                cli.error('use one --only per Blender process')
            render(args.root / key, args.out, int(args.mid), args.grey)


if __name__ == '__main__':
    main()
