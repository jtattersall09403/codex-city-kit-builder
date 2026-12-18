"""Build a custom sill without a placed settlement. Requires the City Kit Builder.

python custom_stock.py --src . --bake --out work/ClothSill
python custom_stock.py --src . --bake --out work/ClothSill --verify

Use --src /path/to/checkout for split kit sources, or --src /path/to/prepared/src.
Use --bake for a temporary native set. Alternatively --site needs index.json, freestone.png and freestone_n.png under
materials/. By default the game writer call is checked by signature only. No NIF is emitted.

For optional Skyrim SE export, use a prepared site with freestone_r.png too,
a compiled SSE writer and the project containing tools.navmesh on PYTHONPATH.
Supply two fresh separate output directories outside the prepared site.

python custom_stock.py --site work/Gideon --out work/ClothSill --writer bin/write --game-out work/SillGame

Repeat the same command with --verify to rebuild both outputs temporarily and
check proof files, stock.json and every recorded NIF and DDS. Only views use
--scale. The two meshes in the game output use the local unit-scale model.
"""
import argparse
from contextlib import chdir, ExitStack
import hashlib
import inspect
import json
from math import sin, cos
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KEY = 'ClothSill'
SIZE = (1.44, .38, .16)
CASES = [('source', 0), ('game', 0), ('source', 1), ('game', 1)]


# Two simple hit boxes on the bed and projecting lip approximate the section.
HULLS = [(0, .07, .08, SIZE[0], .24, .16), (0, -.12, .05, SIZE[0], .14, .10)]


def sill(f):
    """Dress a single stone along X. The weathered nose faces local -Y."""
    width, depth, h = SIZE
    half, back = width/2, depth/2
    cuts = 2 if f.lod else (16 if f.profile == 'game' else 48)
    rings = []
    # Inset the end beds, retain the flared corners, keep a level wall seat.
    stations = [-half, *np.linspace(-half+.012, half-.012, cuts+1), half]
    for x in stations:
        end = abs(x)==half
        w = .5 + .3*sin(26*x) + .2*cos(51*x)
        nose = -back + .006*w
        drop = .108 - .011*w
        # Y,Z around the cut. Start the UV seam beneath the wall. The
        # 6 mm throat stops water tracking under the projecting stone.
        section = [(.16, 0), (back, .015), (back, h-.015), (back-.005, h-.005),
                   (back-.016, h), (.15, h), (-.012, h),
                   (-.032, h), (-.057, h-.006), (nose+.033, drop+.005), (nose+.023, drop),
                   (nose+.007, drop-.010), (nose, drop-.023), (nose, drop-.032), (nose, .030), (nose, .019),
                   (nose+.007, .007), (nose+.022, 0),
                   (-.132, .006), (-.103, 0)]
        if end:
            section = [(y*.94, .010+z*(h-.020)/h) for y,z in section]
        rings.append([(x,y,z) for y,z in section])
    # Loft develops a continuous metre chart. The undercut needs a fan
    # from inside the end section instead of a fan from the first corner.
    f.loft('freestone', rings, cap=False, wrap=True)
    for ring, sign in [(rings[0], -1), (rings[-1], 1)]:
        centre = (ring[0][0], 0., h/2)
        for i, p in enumerate(ring):
            f.face('freestone', (centre, ring[i-1], p)[::sign])
    for hull in HULLS:
        f.hit(*hull)
    f.socket('bed', 0, .07, h)


def check_section(packed):
    """Cast vertical probes on the packed local stone before placement scale."""
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene = EmbreeScene()
    v = packed['freestone'][0].reshape(-1,3,8)
    mesh = TriangleMesh(scene, np.ascontiguousarray(v[:,:,:3]))
    # Down onto seat and lip, up under the throat and adjoining flat.
    heights = []
    for x in (-.52, 0., .52):
        xyz = np.array([[x,.07,1], [x,-.154,1], [x,-.132,-1], [x,-.095,-1]], 'f')
        rays = np.zeros_like(xyz)
        rays[:,2] = -xyz[:,2]
        hits = scene.run(xyz, rays, output=1)
        require((hits['geomID']>=0).all(), 'Section probe missed the sill')
        bed, lip, throat, flat = xyz[:,2] + rays[:,2]*hits['tfar']
        require(abs(bed-SIZE[2]) < .004, 'Bed drifted by more than 4 mm')
        require(bed-lip > .03 and throat-flat > .003, 'Missing slope or throat')
        heights.append(dict(x=x, seat=float(bed), fall=float(bed-lip), drip=float(throat-flat)))
    return heights


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, why):
    if not condition:
        raise ValueError(why)


def load_kit(root):
    folders = [root]
    if (root/'kits').is_dir():
        folders = [root/n for n in ('review', 'kits/core', 'kits/materials',
                                     'kits/blackwood', 'cities/gideon',
                                     'targets/skyrim-se', 'targets/skyrim-argonia')]
    require((folders[0]/'stock_pack.py').is_file(), 'Supply the prepared src or checkout with --src')
    sys.path[:0] = list(map(str, folders))
    import stock_pack, stock_lens, stock_build
    return stock_pack, stock_lens, stock_build


def run(site, src, out, scale, width, *, writer=None, game=None):
    pack, lens, builder = load_kit(src)
    mats = site/'materials'
    meta = {'freestone': json.loads((mats/'index.json').read_text())['freestone']}
    require(0 < meta['freestone'][0], 'The repeat must be positive')
    # This dry binding checks the custom registry API, without entering the
    # writer. An actual local export needs a full prepared site and toolchain.
    inspect.signature(builder.generate).bind(site, [KEY], site.parent/(KEY+'NIF'),
                                            registry={KEY: sill}, leafcards=False)
    extent = np.asarray(SIZE)*scale
    aim = [0., 0., extent[2]/2]
    eye = (aim + np.array([1., -1.75, .69])*np.linalg.norm(extent)/1.71).tolist()
    sun = [.62, -.83, .22]
    records, frames = [], []
    for profile, lod in CASES:
        f, mesh, count = pack.replay(sill, 'exterior', KEY, lod, profile, meta, {})
        packed, geometry = pack.scale_mesh(f.packed, scale)
        require(f.sockets==[['bed', 0, .07, SIZE[2], 0]], 'Missing bearing')
        require([tuple(row[:6]) for row in f.hulls]==HULLS, 'Unexpected collision')
        require(count>100 and set(packed)=={'freestone'}, 'Missing or unexpected material')
        image, shot = lens.snapshot(packed, f.parts, mats, eye, aim, 38, width, sun, 8)
        require(shot['covered']>0 and shot['reverse']==0, 'Empty or back-facing view')
        require(sum(p['pixels'] for p in shot['exposed'])==shot['covered'], 'Unassigned hits')
        name = f'{profile}-lod{lod}.jpg'
        image.save(out/name, quality=94, subsampling=0)
        frames.append(image)
        records.append(dict(profile=profile, lod=lod, triangles=count, mesh=mesh,
                            geometry=geometry, owners=pack.owner_digest(f),
                            hulls=f.hulls, sockets=f.sockets, section=check_section(f.packed), image=name,
                            imageSHA256=digest(out/name), **shot))
    require(all((r['hulls'], r['sockets'])==(records[0]['hulls'], records[0]['sockets'])
                for r in records), 'LOD changed the fitting')
    # The sheet centres the same crop on each row. Keep full frames for review.
    visible = np.any([np.asarray(im)!=np.asarray(im)[0,0] for im in frames],axis=(0,2,3))
    top, bottom = np.flatnonzero(visible)[[0,-1]]
    top, bottom = max(0,int(top)-14), min(frames[0].height,int(bottom)+15)
    h = bottom-top
    sheet = Image.new('RGB', (width*2, 4*(h+30)), '#1c2023')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=15)
    for i, (image, record) in enumerate(zip(frames, records)):
        y = i*(h+30)
        title = f"{KEY}   /   {record['profile']}   /   LOD {record['lod']}   /   {record['triangles']:,} triangles"
        draw.text((10,y+6), title, fill='#f7e6c7', font=font)
        draw.text((width+10,y+6), 'Freestone   /   native colour and tangent normals', font=font)
        sheet.paste(image.crop((0,top,2*width,bottom)), (0,y+30))
    sheet.save(out/'proof.jpg', quality=93, subsampling=0)
    report = dict(key=KEY, sourceMetres=SIZE, scale=scale, metadata=meta, views=records,
                  sheetSHA256=digest(out/'proof.jpg'), nifSignatureChecked=True, nifWritten=False,
                  scope='Isolated stock. Section measurements, hulls and sockets are unscaled local coordinates. Views use scaled geometry. Native PNG, no compressed map, host or engine test.')
    if game is not None:
        report['sse'] = export_game(builder, site, writer, game, records)
        report['nifWritten'] = True
    (out/'proof.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')


def export_game(builder, site, writer, game, records):
    """Bind stock_build's NIF and DDS readbacks to the same local game meshes."""
    stock = builder.generate(site, [KEY], game, registry={KEY:sill},
                             writer=writer, leafcards=False)
    require(stock['writerSHA256']==digest(writer), 'SSE writer changed')
    targets = {'stock.json':digest(game/'stock.json')}
    views = {r['lod']:r for r in records if r['profile']=='game'}
    for lod, level in enumerate(('near','far')):
        view = views[lod]
        model = stock['game'][KEY][level]
        data = stock['meshes'][KEY][level]
        # generate() decodes NIF shapes, UVs and collisions. Check its actual
        # counts against the independent traced pack, before --scale.
        require(model['carrier']==view['mesh'], f'{level} mesh differs from proof')
        totals = dict(shapes=len(data['parts']), triangles=view['triangles'],
                      collisionTriangles=0 if lod else 12*len(view['hulls']),
                      fileBytes=(game/data['path']).stat().st_size)
        require(stock['totals'][level]==totals and all(data[k]==v for k,v in totals.items())
                and totals['shapes']==1 and sum(p['triangles'] for p in data['parts'])==view['triangles'],
                f'{level} readback differs from proof')
        targets[data['path']] = data['sha256']
    textures = stock['textures']
    maps = textures['materials']['freestone']['maps']
    require(set(maps)=={'freestone.dds','freestone_n.dds'}, 'Missing compressed maps')
    for name, info in maps.items():
        targets[str(Path(textures['directory'])/name)] = info['sha256']
    check_targets(game, targets)
    return dict(key=KEY, scale=[1,1,1], writerSHA256=stock['writerSHA256'],
                totals=stock['totals'], meshes=stock['meshes'][KEY],
                targets=targets, scope='Skyrim SE local stock and readback. No placement or engine test.')


def check_targets(game, targets):
    for name, sha in targets.items():
        require(digest(game/name)==sha, f'Game target differs for {name}')


def example_materials(site, src):
    """Bake the same freestone as the kit in an empty temporary directory."""
    load_kit(src)
    with chdir(site):
        Path('materials').mkdir()
        Path('atlas').mkdir()
        import surface_core, material_cuts
        h, value, cast = material_cuts.recipe('freestone',surface_core.N)
        surface_core.out('freestone',(160,147,128),h,value,2,24,cast)
        Path('materials/index.json').write_text(json.dumps(surface_core.meta))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path)
    parser.add_argument('--writer', type=Path, help='Compiled SSE writer, requires --site and --game-out')
    parser.add_argument('--game-out', type=Path, help='Separate directory for SSE stock, requires --site and --writer')
    parser.add_argument('--src', type=Path)
    parser.add_argument('--bake', action='store_true', help='Generate native freestone in temporary storage')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--width', type=int, choices=range(320,1281), metavar='PIXELS', default=640)
    parser.add_argument('--scale', type=float, nargs=3, default=[1.15,1.,1.])
    parser.add_argument('--verify', action='store_true', help='Rebuild temporarily and compare all recorded results')
    args = parser.parse_args()
    if args.writer or args.game_out:
        if not (args.site and args.writer and args.game_out) or args.bake:
            parser.error('SSE export requires --site, --writer and --game-out together without --bake')
    site = (args.site or Path.cwd()).resolve()
    src = (args.src or site/'src').resolve()
    out = args.out.absolute()
    destinations = [out]
    if args.game_out:
        target = args.game_out.absolute()
        if (target.resolve().is_relative_to(out.resolve()) or out.resolve().is_relative_to(target.resolve())
                or any(p.resolve().is_relative_to(site) for p in (out,target))):
            parser.error('Use separate output directories outside the prepared site')
        destinations.append(target)
    for path in destinations:
        if not args.verify and (path.exists() or path.is_symlink()):
            parser.error('Use a fresh output or --verify')
        if args.verify and not path.is_dir():
            parser.error(f'Missing output directory {path}')
    for path in destinations:
        path.parent.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        temp = stack.enter_context(tempfile.TemporaryDirectory(dir=out.parent))
        game = None
        if args.game_out:
            stage = stack.enter_context(tempfile.TemporaryDirectory(dir=target.parent))
            game = Path(stage)/'stock'
        fresh = Path(temp)/'proof'
        fresh.mkdir()
        if args.bake:
            site = Path(temp).resolve()
            example_materials(site, src)
        run(site, src, fresh, args.scale, args.width, writer=args.writer, game=game)
        if args.verify:
            for path in fresh.iterdir():
                require(digest(path)==digest(out/path.name), f'Replay differs for {path.name}')
            if game:
                check_targets(target, json.loads((fresh/'proof.json').read_text())['sse']['targets'])
        else:
            if game:
                game.rename(target)
            fresh.rename(out)
    print('Verified' if args.verify else 'Created', out/'proof.json')


if __name__=='__main__':
    main()
