"""Measure the patinated variant from the same camera rays with its own DDS set."""
import argparse
import json
import os
from pathlib import Path
import sys

import readback as audit

sys.path.insert(0, str(audit.HERE.parent/'patina'))
import probe


def groove(path):
    """Cast vertical rays into decoded material groups at the two lands and the central score."""
    import numpy as np
    parts, _, _ = audit.packcheck.decode(path)
    xyz = np.concatenate([a['xyz'] for a in parts.values()]).reshape(-1,3,3)/70
    labels = np.concatenate([np.repeat(k,len(a)//3) for k,a in parts.items()])
    x,y = np.meshgrid(np.linspace(-.62,.62,125),[-.084,0,.084])
    origin = np.column_stack((x.ravel(),y.ravel(),np.full(x.size,2))).astype('f')
    direction = np.zeros_like(origin)
    direction[:,2] = 1
    scene = probe.trial.EmbreeScene()
    retain = probe.trial.TriangleMesh(scene,np.ascontiguousarray(xyz,'f'))
    hits = scene.run(origin,direction,output=1)
    audit.check(np.all(hits['geomID']>=0),'Missing score or land')
    z = hits['tfar'].reshape(x.shape)
    material = labels[hits['primID']].reshape(x.shape)
    depth = 1000*(z[1]-.5*(z[0]+z[2]))
    audit.check((material[1]=='basalt').all() and (material[[0,2]]=='patina').all(),
                'Changed score or flank binding')
    audit.check(np.median(depth)>=18,'Shallow score')
    return dict(samples=len(depth),floor='basalt',flanks='patina',
                minMedianMaxMM=np.percentile(depth,[0,50,100]).round(3).tolist())


def run(materials, out, report):
    if not __debug__:
        raise RuntimeError('Enable exporter assertions')
    review = audit.HERE/'audit.json'
    earlier = json.loads(review.read_bytes())
    out.mkdir(parents=True,exist_ok=False)
    probe.soil(out)
    files = [Path(__file__),review,Path(probe.__file__),Path(probe.surface.__file__),
             Path(probe.stone.__file__),Path(probe.trial.__file__),Path(audit.__file__),
             out/'soil-sources.json',out/'soil.json',audit.export.writer,materials/'index.json',
             audit.ROOT/'targets/skyrim-se/dds.py',audit.ROOT/'targets/skyrim-se/normalblocks.cpp']
    if report:
        files.append(report)
    inputs = {p.name:audit.digest(p) for p in files}
    for name in ('readback.py','trial.py','soil.json','dds.py','normalblocks.cpp'):
        audit.check(inputs[name]==earlier['inputs'][name], 'Changed trial input '+name)
    (out/'materials').symlink_to(materials,target_is_directory=True)
    model,_ = probe.roomkit.bake(out,{probe.KEY:probe.fixture},
        [[probe.KEY,0,0,0,0,'Tsonac',1,1,1]],probe.roomkit.read(materials/'index.json'),interior=False)
    piece = model['pieces'][probe.KEY]
    os.environ['SOIL_STRENGTH'] = '1.42'
    sse = probe.trial.transfer(out, model)
    if report:
        source = json.loads(report.read_bytes())
        audit.check(source['SSE']['damp']==sse, 'Changed weathered export')
        for level, label in enumerate(('near','mid')):
            audit.check(source['renders']['front-'+label]['mesh']==audit.digest(out/f'atlas/city{level}.bin'),
                        'Changed weathered atlas')
    result = audit.read_mesh(out,dict(SSE=sse),piece)
    for i, cut in enumerate(('near','mid')):
        result['cuts'][cut]['groove'] = groove(out/(sse[i]['stem']+'.nif'))
    dest = out/'Data/meshes/Argonia/Gideon'
    dest.mkdir(parents=True)
    for file in out.glob('*.nif'):
        file.rename(dest/file.name)
    with audit.chdir(out):
        result['textures'] = audit.textures(out, sorted(earlier['textures']))
    if report:
        for key, pair in result['textures'].items():
            for suffix,kind in (('','colour'),('_n','normal')):
                audit.check(pair['sha256'][key+suffix+'.png'] ==
                            source['renders']['front-near']['materials'][key][kind], 'Map changed '+key)
    result['repeated'],names = audit.repeat(out,piece,sse[0]['stem'])
    audit.check(names==sorted(earlier['textures']),'Substrate set differs')
    audit.check(all(inputs[p.name]==audit.digest(p) for p in files),'Inputs changed during audit')
    result.update(inputs=inputs, strength=1.42, cameras='stone/trial.py', relativeTo='budget/audit.json')
    (out/'weathered.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('materials',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--report',type=Path)
    args = cli.parse_args()
    run(args.materials.resolve(),args.out.resolve(),args.report)
