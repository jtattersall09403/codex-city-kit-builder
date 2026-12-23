"""Audit the Arnesian front in isolation. Run from the repository root."""
import argparse
from contextlib import chdir
import json
import os
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
STONE = HERE.parent / 'stone'
sys.path[:0] = [str(STONE), str(ROOT / 'cities/thorn/workshop/export')]
import trial
# Preserve paths to the Argonia modules while running the shared exporters.
sys.path[:] = [str(Path(p).resolve()) for p in sys.path]
import bc3_audit
import colour_audit
import consolidate
import export
import finish
import mesh_audit
import mesh_lens
import pack
import packcheck
import site_export
import sse_readback
from tools.navmesh import nif

digest = bc3_audit.digest
PITCH = 3.6
COUNT = 12


def check(ok, message):
    if not ok:
        raise ValueError(message)


def probe(t):
    extent = np.array([1.8, 1.6, 2.33])
    centre = np.array([0, 0, 1.166])
    offsets = ((0, 0, 0), (.38, 0, 0), (0, 0, .25))
    hits = [int(trial.triangles(t - (centre + d), extent/2).sum()) for d in offsets]
    check(not hits[0] and min(hits[1:]) > 0, f'Opening controls {hits}')
    return dict(clearanceAndControls=hits, bearingRays=trial.bearing_rays(t))


def first_hits(meshes, pose):
    eye, aim, lens = pose
    rays = mesh_lens.camera(eye, aim, lens, 880, 660)
    depths = {k: mesh_lens.shoot(t, np.asarray(eye, 'f'), rays)[1] for k,t in meshes.items()}
    base = depths['near']
    report = {}
    for k,d in depths.items():
        common = np.isfinite(base) & np.isfinite(d)
        mm = (d[common] - base[common])*1000
        report[k] = dict(covered=int(np.isfinite(d).sum()),
                         onlyNear=int((np.isfinite(base) & ~common).sum()),
                         onlyOther=int((np.isfinite(d) & ~common).sum()),
                         common=int(common.sum()), ahead100mm=int((mm < -100).sum()),
                         behind100mm=int((mm > 100).sum()),
                         absoluteP95mm=round(float(np.percentile(abs(mm),95)),3))
    return report


def textures(folder, names):
    import dds
    for name in names:
        for normal in (False, True):
            dds.emit(name, normal)
    audits = colour_audit.audit(folder, only=names, with_spec=True)['materials']
    report = {}
    for k, colour in audits.items():
        normal = colour['normalSpec']
        chain = []
        for a,b in zip(colour['mips'],normal['mips'],strict=True):
            check(a['width'] == b['width'], 'Mismatched maps')
            chain.append([a['width'],a['overall']['srgbRMS'],a['overall']['p95Byte'],
                          b['overall']['p95'],b['overall']['maskRMS']])
        check(chain[-1][0] == 1, 'Missing mip tail')
        report[k] = dict(sha256={**colour['sha256'], **normal['sha256']}, mips=chain,
                         motion=normal['mips'][0]['motion'])
    return report


def read_mesh(folder, report, piece):
    measured = {}
    meshes = {}
    for level,key in enumerate(('near', 'mid')):
        original = report['SSE'][level]
        path = folder / (original['stem']+'.nif')
        parts, body, layers = packcheck.decode(path)
        shapes = list(sse_readback.shapes(path.read_bytes()))
        fields = dict(shapes=len(shapes), vertices=sum(s['vertices'] for s in shapes),
                      triangles=sum(s['tris'] for s in shapes), collision=len(body),
                      bytes=path.stat().st_size)
        check(all(original[k] == v for k,v in fields.items()), f'Changed NIF counts {key}')
        check(not set(layers)-nif.SOLID_LAYERS, 'Unexpected collision layer')
        if not level:
            meshes['collision'] = np.asarray(body)/70
            err = site_export.error(piece['hulls'],body,np.ones(3))
            check(err <= .05, 'Collision corner drift')
            measured['collision'] = dict(layers=sorted(set(map(int,layers))),
                                         maxCornerMM=round(err*1000/70,6))
        meshes[key] = np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)/70
        errors = {}
        for m,start,count in piece[str(level)]:
            src = export.source(level)[start//32:start//32+count]
            delta = mesh_audit.compare(src,parts[m],np.ones(3))
            for name,value in delta.items():
                errors[name] = max(errors.get(name,0.),value)
        measured[key] = dict(**fields, sha256=digest(path), decodedError=errors)
    for key,t in meshes.items():
        measured[key].update(probe(t))
    return dict(cuts=measured, depth={v:first_hits(meshes,trial.VIEWS[v])
                                    for v in ('main','detail','reverse','underside','top')})


def repeat(folder, piece, stem):
    # No project coordinates, installation edits, or resolved game lights.
    rows = [[trial.KEY,i*PITCH,0,0,0,'Bench',1,1,1] for i in range(COUNT)]
    try:
        consolidate.repeated_stock(rows,{trial.KEY:piece},(0,0),trial.KEY,(PITCH,0,0))
    except ValueError as reason:
        check('socket' in str(reason), str(reason))
    else:
        raise ValueError('Review aggregation policy for this revision')
    placements = [dict(mesh=stem, position=[70*x,0,0], scale=1, yaw=0) for _,x,*_ in rows]
    (folder/'placements.json').write_text(json.dumps(placements))
    report = {}
    for key in ('radius','floor'):
        radius = pack.DEFAULT['lights'][key]
        lamps = [dict(id=str(i),pos=[p['position'][0],-56,147],radius=radius)
                 for i,p in enumerate(placements)]
        read = sse_readback.scan(folder,lights=lamps)
        for level,cut in zip(('near','far'),('near','mid')):
            r = read['levels'][level]
            check(not r['noFile'] and r['totals']['references']==COUNT,'Missing NIF')
            out = report.setdefault(cut,dict(totals=r['totals'],
                                              signature=r['sha256PlacementsAndNifDigests']))
            out[key] = dict(radiusUnits=radius,**r['lightOverlap'])
    files = read['textureIndex']
    names = sorted(Path(k).stem for k in files if not k.endswith('_n.dds'))
    check(len(files)==2*len(names), 'Unpaired DDS')
    return report, names


def run(materials, out, baseline):
    if not __debug__:
        raise RuntimeError('Enable assertions for shared exporter checks')
    os.environ.update(KIT_PROFILE='game',SOIL_PLAN=str(ROOT/'cities/thorn/soil.json'),
                      SOIL_FORCE='tsonac',SOIL_STRENGTH='1')
    export.writer = export.writer.resolve()
    original = json.loads(baseline.read_bytes())
    sources = [Path(m.__file__) for m in (trial,trial.stone,trial.roomkit,nif,mesh_lens,mesh_audit,
        pack,packcheck,export,finish,bc3_audit,colour_audit,sse_readback,consolidate,site_export)]
    sources.extend([Path(__file__),baseline,export.writer,materials/'index.json',
                    Path(os.environ['SOIL_PLAN']), ROOT/'targets/skyrim-se/writer.cpp',
                    ROOT/'targets/skyrim-se/dds.py',ROOT/'targets/skyrim-se/normalblocks.cpp'])
    inputs = {p.name:digest(p) for p in sources}
    out.mkdir(parents=True,exist_ok=False)
    (out/'materials').symlink_to(materials, target_is_directory=True)
    meta = trial.roomkit.read(materials/'index.json')
    model,_ = trial.roomkit.bake(out,{trial.KEY:trial.fixture},
                                 [[trial.KEY,0,0,0,0,'Tsonac',1,1,1]],meta,interior=False)
    for level,key in enumerate(('near','mid')):
        check(digest(out/f'atlas/city{level}.bin') == original['renders'][key]['mesh'],
              'Refresh stone/revised before this check')
    check(trial.transfer(out,model)==original['SSE'],'SSE differs from trial')
    piece = model['pieces'][trial.KEY]
    result = read_mesh(out,original,piece)
    target = out/'Data/meshes/Argonia/Gideon'
    target.mkdir(parents=True)
    for path in out.glob('*.nif'):
        path.rename(target/path.name)
    names = sorted({finish.substrate(m) for d in ('0','1') for m,_,_ in piece[d]})
    with chdir(out):
        result['textures'] = textures(out,names)
    result['repeated'], actual = repeat(out,piece,original['SSE'][0]['stem'])
    check(names==actual,'Substrate mismatch')
    for key in names:
        for suffix,kind in (('', 'colour'),('_n','normal')):
            check(result['textures'][key]['sha256'][key+suffix+'.png'] ==
                  original['renders']['near']['materials'][key][kind], 'Map changed '+key)
    check(all(digest(p)==inputs[p.name] for p in sources),'Inputs changed during audit')
    result.update(inputs=inputs,pitchMetres=PITCH,
                  nearAdvisory=pack.DEFAULT['near']['pieceTriangles'],
                  mipFields=['width','srgbRMS','p95Byte','p95Degrees','maskRMS'])
    (out/'audit.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('materials',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--report',type=Path,default=STONE/'revised/report.json')
    args = cli.parse_args()
    run(args.materials.resolve(),args.out.resolve(),args.report.resolve())
