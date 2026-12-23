"""Reopen both game cuts of the registered physical stock and all repeated instances."""
import argparse
from contextlib import chdir
from importlib.util import module_from_spec,spec_from_file_location
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path[:0]=[str(HERE),str(ROOT/'kits/arnesian'),str(ROOT/'cities/thorn/workshop/export')]
import stock_arnesian as stock
from palette import digest,inputs,read
import finish
import locale_bindings
from fabric import frame
import pack
import sse_readback

LOCAL=('freestone','patina')
LEVELS=('near','mid')


def verify_registry(model,registry):
    expected=set(registry)
    names=set(model['pieces'])
    if (not names or names!=expected or {r[0] for r in model['layout']}!=expected or
            len({k.casefold() for k in names})!=len(names)):
        raise ValueError('Registry, placement and atlas stock differ')
    for key,info in model['pieces'].items():
        if (not re.fullmatch('Tso[A-Za-z0-9]+',key) or
                re.search('Gauge|Proxy|StandIn|Dummy|Placeholder',key,re.I)):
            raise ValueError('Test object in stock '+key)
        for level in ('0','1'):
            if not info.get(level):
                raise ValueError(('Missing game cut',key,level))


def inventory(src):
    report=json.loads((src/'report.json').read_bytes())
    if report['profile']!='game' or report['units']!='metres' or not report['mapsLinked']:
        raise ValueError('Expected physical game stock with material sources')
    files={'soil':'soil.json','projectors':'soil-sources.json','materialIndex':'materials/index.json'}
    for name,path in files.items():
        if digest(src/path)!=report[name]:
            raise ValueError('Changed stock input '+path)
    model=json.loads((src/'atlas/city.json').read_bytes())
    lib=stock.register({})
    verify_registry(model,lib)
    if model['layout']!=stock.layout(lib):
        raise ValueError('Unexpected display layout')
    totals=[sum(n//3 for key,*_ in model['layout'] for m,i,n in model['pieces'][key][cut])
            for cut in ('0','1')]
    fresh=stock.audit(src,model,totals)
    if any(report[k]!=v for k,v in fresh.items()):
        raise ValueError('Rebuild the full stock receipt')
    used={finish.substrate(m) for info in model['pieces'].values() for d in ('0','1')
          for m,offset,n in info[d]}
    if used!=set(json.loads((src/'materials/index.json').read_bytes())):
        raise ValueError('Missing or unused texture sets')
    return model,report


def plan(model):
    import export
    variants,refs=export.plan(soiled=True,model=model)
    if set(model['pieces'])!={key for key,_,_ in variants.values()} or len(variants)!=len(model['pieces']):
        raise ValueError('Missing or repeated writer variant')
    if any(preset!='tsonac' or not np.all(scale==1) for _,scale,preset in variants.values()):
        raise ValueError('Expected unit game stock with the Tsonac soil recipe')
    for ref,row in zip(refs,model['layout'],strict=True):
        name,x,y,z,yaw,group,*scale=row
        if (variants[ref['mesh']][0]!=name or ref['section']!=group or
                not np.allclose(ref['position'],70*np.array([x,y,z])) or ref['yaw']!=-yaw or
                ref['scale']!=1 or ref['type']!='STAT'):
            raise ValueError('Changed placement '+name)
    return variants,refs


def emit(model,path):
    import export,packcheck,mesh_audit,site_export
    for f in (export.local_bounds,export.source,export.model_data):
        f.cache_clear()
    export.writer=export.writer.resolve()
    export.out=path
    variants,refs=plan(model)
    result={}
    streams={k:{} for k in (*LEVELS,'collision')}
    for stem,(name,scale,preset) in variants.items():
        info=model['pieces'][name]
        item=result[name]={}
        for index,label in enumerate(LEVELS):
            cut=export.bake(name,scale,index,preset)
            if cut[0]!=stem+('_lod_0' if index else ''):
                raise ValueError('Wrong cut '+name)
            nif=path/(cut[0]+'.nif')
            parts,body,layers=packcheck.decode(nif)
            expected=info[str(index)]
            shapes=list(sse_readback.shapes(nif.read_bytes()))
            if (set(parts)!={m for m,i,n in expected} or
                    not all(s['painted'] for s in shapes) or
                    [len(shapes),sum(s['vertices'] for s in shapes),sum(s['tris'] for s in shapes),
                     len(body)]!=cut[1:5]):
                raise ValueError(('Changed shapes',name,label))
            hulls=[] if index else info['hulls']
            error=site_export.error(hulls,body,scale)
            if error>.002 or set(layers)!=({1} if hulls else set()):
                raise ValueError(('Collision',name,label,error))
            maxima={}
            for material,offset,n in expected:
                rows=export.source(index)[offset//32:offset//32+n]
                actual=parts[material]
                rgb=export.vertex_rgb(name,material,rows,preset)
                np.testing.assert_array_equal(actual['rgba'][:,:3],rgb)
                delta=mesh_audit.compare(rows,actual,scale)
                for k,v in delta.items():
                    maxima[k]=max(maxima.get(k,0.),v)
            mesh=np.concatenate([v['xyz'] for v in parts.values()]).reshape(-1,3,3)/70
            streams[label][name]=mesh
            if not index:
                streams['collision'][name]=body/70
            lo=np.floor(1000*mesh.min((0,1))).astype(int)
            hi=np.ceil(1000*mesh.max((0,1))).astype(int)
            item[label]=dict(triangles=cut[3],vertices=cut[2],shapes=cut[1],boxes=len(hulls),
                boundsMM=[lo.tolist(),hi.tolist()],collisionMaxMM=round(error*1000/70,7),
                maxError={k:round(v,9) for k,v in maxima.items()})
    return result,streams,refs


def contacts(model,streams):
    # Reassemble at the exact local display transforms. Test the released
    # Arnesian stock before per-placement stone losses.
    spec=spec_from_file_location('gate_trial',HERE.parent/'high-gate/trial.py')
    gate=module_from_spec(spec)
    spec.loader.exec_module(gate)
    result={}
    for level,source in streams.items():
        result[level]=dict(buried=gate.stock.passage(source['TsoAyleidRib']))
        for group in ('Gate','Market','Privacy'):
            pieces={name[3:]:source[name]@frame(a).T+np.subtract([x,y,z],stock.ORIGINS[group])
                    for name,x,y,z,a,tag,*scale in model['layout'] if tag==group}
            if group=='Gate':
                result[level]['gate']=gate.measure(stock.GATE,pieces)
                continue
            # These two displays share the returns and differ at the blind.
            parts={k:v for k,v in pieces.items() if not k.startswith('Flank')}
            parts['ArnesianFront']=np.concatenate([parts.pop('Market'+k) for k in
                                                     ('PierLeft','PierRight','Head')])
            parts['MarketShade']=parts.pop('SalesBlind' if group=='Market' else 'PrivacyBlind')
            route=gate.contact.route(parts,level=='collision')
            out=result[level][group]=dict(clear=route['sweeps'],controls=route['controls'],
                    headroomMm=route['headroomMm'][0],riseMm=route['maximumRiseMm'])
            if group=='Market':
                beds=gate.contact.contacts(parts,level=='collision')
                out['minimumBedMm']=min(beds[k]['overlapMm'][0] for k in
                                        ('pierReturns','lintelBack','footings'))
    return result


def lights(model):
    policy=pack.DEFAULT['lights']
    site=SimpleNamespace(rows=model['layout'],lib=model['pieces'])
    return [dict(id=str(i),pos=((frame(r[4])@xyz+r[1:4])*70).tolist(),radius=policy['radius'])
            for i,r,xyz in pack.lamp_sockets(site,policy)]


def verify_placed(model,readback):
    result={}
    for index,section in enumerate(('near','far')):
        row=readback['levels'][section]
        total=row['totals']
        pieces=[model['pieces'][r[0]] for r in model['layout']]
        expected=dict(references=len(pieces),uniqueMeshes=len(model['pieces']),
                      collisionTris=0 if index else sum(12*len(p['hulls']) for p in pieces),
                      renderTris=sum(n//3 for p in pieces for m,i,n in p[str(index)]),
                      shapeBatches=sum(len(p[str(index)]) for p in pieces))
        if row['noFile'] or any(total[k]!=n for k,n in expected.items()):
            raise ValueError(('Placement totals',section,total,expected))
        result[LEVELS[index]]=dict(**total,signature=row['sha256PlacementsAndNifDigests'],
                                    lightOverlap=row['lightOverlap'])
    return result


def stage(root,model,refs,cache,pairs,shared,items):
    borrowed=root/'shared'
    borrowed.mkdir()
    for name,row in pairs.items():
        if name in LOCAL:
            continue
        if inputs(shared,name)!=row['source']:
            raise ValueError('Borrowed source differs from the shared stock '+name)
        for suffix in ('.dds','_n.dds'):
            leaf=name+suffix
            (borrowed/leaf).symlink_to(cache/leaf)
    data=root/'Data'
    meshes=sorted((root/'writer').glob('*.nif'))
    if len(meshes)!=2*len(items):
        raise ValueError('Unexpected writer file count')
    bindings=locale_bindings.stage(meshes,'tsonac',LOCAL,cache,borrowed,data)
    # The independent reader has a fixed mesh search path. Point that path
    # at this temporary overlay. Only borrowed maps occupy the shared tree.
    models=data/'meshes/Argonia/Tsonac'
    (models.parent/'Gideon').symlink_to(models,target_is_directory=True)
    (data/'textures/Argonia/Gideon').symlink_to(borrowed,target_is_directory=True)
    (root/'placements.json').write_text(json.dumps(refs))
    lamps=lights(model)
    opened=sse_readback.scan(root,lights=lamps)
    expected={p for k in pairs for p in locale_bindings.pair('Tsonac' if k in LOCAL else 'Gideon',k)}
    if expected!=set(bindings) or expected!=set(opened['textureIndex']):
        raise ValueError('Texture path coverage')
    for name,entry in bindings.items():
        if digest(data/name)!=entry['sha256']:
            raise ValueError('Changed staged texture '+name)
    for ref,row in zip(refs,model['layout'],strict=True):
        for label,suffix in zip(LEVELS,('','_lod_0')):
            path=models/(ref['mesh']+suffix+'.nif')
            items[row[0]][label]['boundSHA256']=digest(path)
    return verify_placed(model,opened),lamps


def run(src,cache,shared,root):
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the writer')
    sys.path[:]=[str(Path(p).resolve()) for p in sys.path]
    model,receipt=inventory(src)
    os.environ.update(SOIL_PLAN=str(src/'soil.json'),SOIL_STRENGTH='1',KIT_PROFILE='game')
    (root/'atlas').symlink_to(src/'atlas',target_is_directory=True)
    with chdir(root):
        items,streams,refs=emit(model,root/'writer')
    print('Reopened',2*len(items),'NIFs',flush=True)
    checks=contacts(model,streams)
    pairs=read(src,cache)
    placed,lamps=stage(root,model,refs,cache,pairs,shared,items)
    if inventory(src)[1]!=receipt:
        raise ValueError('Input changed during transfer')
    import export,packcheck,mesh_audit,site_export
    sources=[Path(p.__file__) for p in (stock,export,packcheck,mesh_audit,site_export,locale_bindings,
             sse_readback,finish)]
    sources.extend([Path(__file__),HERE/'palette.py',export.writer,src/'report.json',
                    ROOT/'targets/skyrim-se/dds.py',ROOT/'targets/skyrim-se/normalblocks.cpp',ROOT/'targets/skyrim-se/writer.cpp'])
    return dict(soil=receipt['soil'],projectors=receipt['projectors'],strength=1,
                inputs={p.name:digest(p) for p in sources},atlas=receipt['atlas'],
                items=items,placed=placed,checks=checks,lights=lamps,
                local=LOCAL,pairs=pairs)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('stock',type=Path)
    cli.add_argument('palette',type=Path)
    cli.add_argument('shared',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        result=run(args.stock.resolve(),args.palette.resolve(),args.shared.resolve(),Path(tmp).resolve())
    args.output.write_text(json.dumps(result,indent=1)+'\n')
