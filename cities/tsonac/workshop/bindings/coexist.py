"""Export two Thorn controls and mount a separate Tsonac site layer in a temporary directory."""
import argparse
from contextlib import chdir
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT/folder) for folder in ('targets/skyrim-se','tools','kits/core',
                                             'kits/materials','kits/blackwood','review')]
sys.path[:] = [str(Path(p).resolve()) for p in sys.path]
from bc3_audit import digest
import export
import locale_bindings as local
import packcheck
import sse_readback

KEYS = ('freestone','patina')
THORN = ('TmFortBay','TmFortReturn')


def check(ok,message):
    if not ok:
        raise ValueError(message)


def controls(thorn, original, data):
    """Stock detached clean writer and matching Thorn material inputs."""
    mats = thorn/'materials'
    (data.parent/'materials').symlink_to(mats,target_is_directory=True)
    with chdir(data.parent):
        import dds
        for normal in (False,True):
            dds.emit('ashlar',normal)
    shared = data/'textures/Argonia/Gideon'
    audit = json.loads((original/'audit.json').read_bytes())
    for row in audit['textures'].values():
        for name, expected in row['sha256'].items():
            if name.endswith('.png'):
                check(digest(mats/name)==expected,'Changed Thorn material '+name)
            else:
                source = original/'Data/textures/Argonia/Gideon'/name
                check(digest(source)==expected,'Changed control DDS '+name)
                (shared/name).symlink_to(source)
    atlas = thorn/'atlas'
    model = json.loads((atlas/'city.json').read_bytes())
    rows = [np.memmap(atlas/f'city{d}.bin','<f4','r').reshape(-1,8) for d in (0,1)]
    folder = data/'meshes/Argonia/Thorn'
    for key in THORN:
        for d in (0,1):
            result = export.bake(key,np.ones(3),d,bundle=(model,rows.__getitem__,folder,export.writer))
            packcheck.decode(folder/(result[0]+'.nif'))
    return shared


def inspect(data):
    meshes, textures = {}, {}
    for file in sorted((data/'meshes').rglob('*.nif')):
        rows = list(sse_readback.shapes(file.read_bytes()))
        shapes = {}
        for row in rows:
            diffuse, normal = row['paths']
            key = Path(diffuse).stem
            scope = 'Tsonac' if file.parent.name=='Tsonac' and key in KEYS else local.SHARED
            check(row['paths']==local.pair(scope,key),'Pair at wrong location')
            shapes[row['mat']] = f'{scope}/{key}'
            for path in (diffuse,normal):
                if path not in textures:
                    meta = sse_readback.texture(data/path)
                    check(len(meta['mipBytes'])==12, 'Expected a full 2K chain')
                    textures[path] = digest(data/path)
        meshes[file.name] = dict(sha256=digest(file),bindings=shapes,
                                 triangles=sum(r['tris'] for r in rows))
    return dict(meshes=meshes,textures=textures)


def run(original, weathered, thorn, work):
    if not __debug__:
        raise RuntimeError('Enable exporter assertions')
    root = work/'Data'
    shared = controls(thorn,original,root)
    shared_before = {p.name:digest(p) for p in shared.glob('*.dds')}
    before = inspect(root)
    check(len(before['meshes'])==4,'Missing Thorn controls')
    evidence = json.loads((weathered/'weathered.json').read_bytes())
    nifs = sorted((weathered/'Data/meshes/Argonia/Gideon').glob('*.nif'))
    check(len(nifs)==2,'Expected the two damp game cuts')
    palette = weathered/'Data/textures/Argonia/Gideon'
    for p,cut in zip(nifs,('near','mid'),strict=True):
        check(digest(p)==evidence['cuts'][cut]['sha256'],'Unreviewed NIF')
    for row in evidence['textures'].values():
        for name,sha in row['sha256'].items():
            if name.endswith('.dds'):
                check(digest(palette/name)==sha,'Unreviewed DDS')
    layer = work/'overlay'
    bindings = local.stage(nifs,'tsonac',KEYS,palette,shared,layer)
    for k in ('meshes','textures'):
        (layer/k/'Argonia/Tsonac').rename(root/k/'Argonia/Tsonac')
    after = inspect(root)
    check(shared_before=={p.name:digest(p) for p in shared.glob('*.dds')}, 'Changed shared DDS')
    for kind,rows in before.items():
        check(all(after[kind][name]==record for name,record in rows.items()), 'Thorn control changed')
    for stem in KEYS:
        for a,b in zip(local.pair('Gideon',stem),local.pair('Tsonac',stem)):
            check(after['textures'][a]!=after['textures'][b],'Missing site-specific difference')
    for f in nifs:
        check(after['meshes'][f.name]['bindings']=={
            'patina':'Tsonac/patina','malachite':'Tsonac/freestone','ironred':'Tsonac/freestone',
            'freestone':'Tsonac/freestone','basalt':'Gideon/basalt'},'Incorrect pigment binding')
    after.update(unchangedThornMeshes=len(before['meshes']),unchangedSharedDDS=len(shared_before),
                 newMipBytes=sum(r['bytes'] for r in bindings.values() if r['local']),
                 inputs={f.name:digest(f) for f in (Path(__file__), Path(local.__file__), export.writer,
                          original/'audit.json',weathered/'weathered.json')})
    return after


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('original','weathered','thorn','report'):
        cli.add_argument(name,type=Path)
    args = cli.parse_args()
    with TemporaryDirectory(dir=args.report.parent) as td:
        result = run(args.original.resolve(),args.weathered.resolve(),args.thorn.resolve(),Path(td).resolve())
    with args.report.open('x') as f:
        json.dump(result,f,indent=1)
        f.write('\n')
