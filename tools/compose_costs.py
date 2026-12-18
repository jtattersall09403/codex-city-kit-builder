"""One stock key at a time, two physical game levels, uninstalled NIFs.

PYTHONPATH=/path/to/argonia python -B tools/compose_costs.py examples/court-market.json \
  --writer /path/to/nifwrite --data /path/to/Data --views poses.json > costs.json

Optional poses.json maps names to [eye_m, target_m, focal_mm]. Exterior compose
inputs only. The near and distant profiles are separate. No engine culling,
world LOD, plugin authoring or texture freshness check is implied.
"""
import argparse
from collections import Counter,defaultdict
import hashlib,json,math,os,sys,tempfile
from pathlib import Path
import numpy as np


def sha(data):
    return hashlib.sha256(data).hexdigest()


def batches(args,rows,lib,meta):
    """Stage only requested clean pieces, then feed the measured assemblies to the same reader."""
    import contextlib,io
    import consolidate,roomkit
    keys=set(args.batch_stock)
    selected=[i for i,r in enumerate(rows) if r[0] in keys]
    if keys!={rows[i][0] for i in selected}:
        raise ValueError('Choose only placed keys')
    with tempfile.TemporaryDirectory() as scratch:
        root=Path(scratch).resolve()
        parent=Path('plans/motifs.json')
        motifs=json.loads(parent.read_bytes()) if parent.exists() else None
        roomkit.bake(root,lib,[rows[i] for i in selected],meta,interior=False)
        child=root/'batched'
        with contextlib.chdir(root), contextlib.redirect_stdout(io.StringIO()):
            consolidate.run(child,args.origin[:2],args.limit,args.span,batch_stock=keys,motifs=motifs)
        groups=json.loads((child/'survey/groups.json').read_bytes())
        report=json.loads((child/'Review/packing.json').read_bytes())
        staged=json.loads((child/'atlas/city.json').read_bytes())
        buffers=[np.frombuffer((child/f'atlas/city{level}.bin').read_bytes(),'<f4').reshape(-1,8) for level in (0,1)]
        ready={}
        new=dict(enumerate(rows))
        for row,g in zip(staged['layout'],groups,strict=True):
            if len(g)==1:
                continue
            key=row[0]
            if key in lib:
                raise ValueError('Assembly name already in use')
            new[selected[g[0]]]=row
            for i in g[1:]:
                del new[selected[i]]
            info=staged['pieces'][key]
            if key not in ready:
                ready[key]=(info,[{m:buf[p//32:p//32+n] for m,p,n in info[str(level)]}
                                  for level,buf in enumerate(buffers)])
        report['membership']=[[selected[i] for i in g] for g in groups if len(g)>1]
        return list(new.values()),ready,report


def measure(args):
    import compose,settlement,export,site_export,packcheck,leaf_transfer
    from fabric import Fabric
    from sse_readback import shapes,texture
    from tools.navmesh.nif import collision,SOLID_LAYERS
    raw=args.source.read_bytes()
    source=json.loads(raw)
    if set(source)-{'site','walk','definitions'} or 'site' not in source:
        raise ValueError('Expected an exterior compose design with unmodified stock finishes')
    rows=compose.compile_plan(source)
    lib=settlement.registry(rows)
    if args.fired_roofs:
        import roofing
        lib=roofing.fired_distant(lib,roofing.fired_roof_keys(rows))
    scale=args.root/'kits/materials/scales.json'
    if not scale.is_file():
        scale=args.root/'materials/index.json'
    meta=json.loads(scale.read_bytes())
    ready,report={},None
    if args.batch_stock:
        rows,ready,report=batches(args,rows,lib,meta)
    city={'layout':rows,'pieces':{k:{'sockets':[]} for k,*_ in rows},'surfaces':meta}
    variants,refs,_=site_export.placement_data(city,'Inspect',np.asarray(args.origin))
    by_stem=defaultdict(list)
    by_key=defaultdict(list)
    for r in refs:
        by_stem[r['mesh']].append(r)
    for stem in by_stem:
        by_key[variants[stem][0]].append(stem)
    result=dict(source=sha(raw),scales=sha(scale.read_bytes()),writer=sha(args.writer.read_bytes()),
                origin=args.origin,layout=len(rows),physical=len(refs),keys=len(by_key),
                variants=len(by_stem),cards=leaf_transfer.requested(),firedRoofs=args.fired_roofs,references=sha(json.dumps(refs,sort_keys=True).encode()),
                notes=['Game assembly profile. All close and all distant stock are two independent inventories.',
                       'Cells count reference pivots. Geometry also crossing a cell boundary retains one owner.',
                       'Geometry bytes are vertex and index streams. DDS costs count unique full mip blocks excluding headers.',
                       'Legacy DDS headers, when supplied, do not establish matching recipe hashes or current transfer readiness.',
                       'Cameras rasterize opaque double-sided NIF triangles including masked cards. Full shape costs are upper scenarios.',
                       'No terrain, actors, lights, shadows, occlusion portals, world LOD, shader evaluation or engine sampling.'])
    if report:
        result['batching']=report
    cameras=[{},{}]
    if args.views:
        from sse_visibility import renderer,Camera
        poses=json.loads(args.views.read_bytes())
        paint=renderer()
        for d in cameras:
            for name,pose in poses.items():
                d[name]=Camera(pose,*args.resolution)
    models=[{},{}]
    owner=[{},{}]
    levels=('near','far')
    with tempfile.TemporaryDirectory() as tmp, leaf_transfer.construction(meta) as materials:
        for k,stems in by_key.items():
            info=city['pieces'][k]
            for lod in (0,1):
                if k in ready:
                    info.update(sockets=ready[k][0]['sockets'],hulls=ready[k][0]['hulls'],mergedStatic=True)
                    data=ready[k][1][lod]
                else:
                    f=Fabric(k,lod,profile='game')
                    lib[k](f)
                    if not lod:
                        info.update(sockets=f.sockets,hulls=f.hulls)
                    data=f.pack(materials)
                info[str(lod)]=spans=[]
                offset=0
                for m,v in data.items():
                    if v.shape[1]!=8 or len(v)%3 or not np.isfinite(v).all():
                        raise ValueError((k,m,'invalid geometry'))
                    spans.append([m,offset,len(v)])
                    offset+=32*len(v)
                if not spans:
                    if lod and k in ('Ivy','Creeper'):
                        continue
                    raise ValueError((k,'missing level',lod))
                buf=np.concatenate(list(data.values())).astype('<f4',copy=False)
                for stem in stems:
                    _,factor,preset=variants[stem]
                    row=export.bake(k,factor,lod,preset,bundle=(city,lambda _:buf,Path(tmp),args.writer.resolve()))
                    path=Path(tmp)/(row[0]+'.nif')
                    payload=path.read_bytes()
                    packcheck.decode(path)
                    packcheck.decode.cache_clear()
                    path.unlink()
                    col=collision(payload)
                    if col.skipped or set(col.layers)-SOLID_LAYERS:
                        raise ValueError((k,'collision coverage'))
                    drift=site_export.error([] if lod else info['hulls'],col.tris,factor)
                    drift*=max(r['scale'] for r in by_stem[stem])
                    if drift>.05:
                        raise ValueError((k,'collision drift',drift))
                    parts=list(shapes(payload))
                    triangles=sum(p['tris'] for p in parts)
                    if len(parts)!=row[1] or triangles!=row[3] or triangles!=len(buf)//3:
                        raise ValueError((k,'mesh readback discrepancy'))
                    models[lod][stem]=dict(key=k,nif=sha(payload),nifBytes=len(payload),cornerUnits=drift,
                        shapes=len(parts),triangles=triangles,collision=len(col.tris),
                        vertices=sum(p['vertices'] for p in parts),geometry=sum(p['geometryBytes'] for p in parts),
                        paths=sorted(set(a for p in parts for a in p['paths'])))
                    for r in by_stem[stem]:
                        a=r['yaw']
                        c,s=math.cos(a),math.sin(a)
                        rot=np.array([[c,s,0],[-s,c,0],[0,0,1]])
                        for p in parts if cameras[lod] else ():
                            xyz=p['verticesLocal']@(rot.T*r['scale'])+r['position']-args.origin
                            ident=len(owner[lod])+1
                            owner[lod][ident]=(k,p['tris'])
                            for camera in cameras[lod].values():
                                camera.add(ident,xyz,p,paint)
    _,actual_refs,sockets=site_export.placement_data(city,'Inspect',np.asarray(args.origin))
    if refs!=actual_refs or len(set(r['id'] for r in refs))!=len(refs):
        raise ValueError('unstable transform or reference identity')
    result['sockets']=len(sockets)
    result['maxCornerDriftUnits']=max(d['cornerUnits'] for d in models[0].values())
    def paths(lod,stems):
        return set(p for s in stems if s in models[lod] for p in models[lod][s]['paths'])
    all_paths=set.union(*(paths(i,models[i]) for i in (0,1)))
    sizes={}
    if args.data:
        for name in sorted(all_paths):
            file=args.data/name
            if file.exists():
                sizes[name]=texture(file)['mipBytes']
    result['dds']=dict(paths=len(all_paths),unmeasured=sorted(all_paths-set(sizes)),
                       measuredMipBytes=sum(sum(q) for q in sizes.values()),
                       topMipBytes=sum(q[0] for q in sizes.values()),
                       pathsByBytes={k:sum(sizes[k]) for k in sorted(sizes)})
    def costs(lod,group):
        lookup=models[lod]
        n=Counter(r['mesh'] for r in group)
        present=n.keys()&lookup.keys()
        tex=paths(lod,present)
        def total(field,placed):
            return sum(lookup[s][field]*(n[s] if placed else 1) for s in present)
        def peak(field,placed=True):
            q=Counter()
            for s in present:
                q[lookup[s]['key']]+=lookup[s][field]*(n[s] if placed else 1)
            return sorted(q.items(),key=lambda t:(-t[1],t[0]))[:6]
        return dict(refs=len(group),missing={s:n[s] for s in n if s not in present},models=len(present),
            placed={f:total(f,True) for f in ('triangles','shapes','collision')},
            unique={f:total(f,False) for f in ('triangles','shapes','collision','vertices','geometry','nifBytes')},
            largestTriangles=peak('triangles'),largestShapes=peak('shapes'),largestUniqueBytes=peak('nifBytes',False),
            texturePaths=len(tex),missingHeaders=len(tex-set(sizes)),
            measuredMipBytes=sum(sum(sizes[k]) for k in tex&sizes.keys()))
    def levels_for(group):
        return {levels[i]:costs(i,group) for i in (0,1)}
    def groups(fn):
        groups=defaultdict(list)
        for r in refs:
            groups[fn(r)].append(r)
        return {k:levels_for(v) for k,v in sorted(groups.items())}
    result['total']=levels_for(refs)
    result['cells']=groups(lambda r:','.join(map(str,r['cell'])))
    result['sections']=groups(lambda r:r['section'].split('/')[0])
    result['models']=dict(zip(levels,models))
    result['distantOnlyDDS']=sorted(paths(1,models[1])-paths(0,models[0]))
    result['views']={}
    for name in cameras[0]:
        views=[c[name] for c in cameras]
        record={}
        for i,camera in enumerate(views):
            data=camera.report(owner[i])
            for label in ('projected','nearest','hidden'):
                data[label]['stock']=dict(list(data[label]['stock'].items())[:6])
            record[levels[i]]=data
        a,b=[c.depth for c in views]
        common=(a>0)&(b>0)
        err=abs(1/a[common]-1/b[common])/70
        record['depth']=dict(shared=int(common.sum()),nearOnly=int(((a>0)&(b==0)).sum()),
                 farOnly=int(((a==0)&(b>0)).sum()),percentilesMetres={str(p):float(np.percentile(err,p)) for p in (50,90,99)} if err.size else {})
        result['views'][name]=record
    if args.image:
        plate(cameras,args.image)
    return result


def plate(cameras,dest):
    from PIL import Image,ImageDraw
    if not cameras[0]:
        raise ValueError('Need --views for --image')
    h,w=next(iter(cameras[0].values())).depth.shape
    image=Image.new('RGB',(w*3,(h+26)*len(cameras[0])),(19,25,32))
    draw=ImageDraw.Draw(image)
    for j,name in enumerate(cameras[0]):
        a,b=[c[name].depth for c in cameras]
        for i,q in enumerate((a,b)):
            y=(h+26)*j
            draw.text((i*w+6,y+6),name+'    '+('Near' if i==0 else 'Distant'),fill='white')
            z=np.zeros_like(q)
            np.divide(1,q*70,out=z,where=q>0)
            shade=np.clip(215-39*np.log(np.maximum(1,z)),20,225)
            p,r=np.gradient(z)
            shade*=np.clip(1-.8*p+.6*r,.44,1.65)
            rgb=np.zeros((h,w,3),dtype=np.uint8)
            rgb[:]=np.clip(shade[:,:,None]*np.array([1.03,1,.94]),0,255)
            rgb[q==0]=[34,54,74]
            image.paste(Image.fromarray(rgb),(w*i,y+26))
        draw.text((2*w+6,y+6),'Depth change   amber 1m   red near only   blue far only',fill='white')
        z=np.zeros_like(a)
        np.divide(abs(a-b),70*a*b,out=z,where=(a*b)>0)
        rgb=np.zeros((h,w,3),dtype=np.uint8)
        rgb[:]=[19,25,32]+np.minimum(z,1)[:,:,None]*[236,155,39]
        rgb[(a>0)&(b==0)]=[244,80,64]
        rgb[(b>0)&(a==0)]=[68,175,241]
        image.paste(Image.fromarray(rgb),(2*w,y+26))
    image.save(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('--writer',required=True,type=Path)
    cli.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    cli.add_argument('--data',type=Path)
    cli.add_argument('--views',type=Path)
    cli.add_argument('--image',type=Path)
    cli.add_argument('--resolution',nargs=2,type=int,default=[640,360])
    cli.add_argument('--origin',type=float,nargs=3,default=[0.,0.,0.],help='world origin in game units')
    cli.add_argument("--fired-roofs",action="store_true",help="Reuse near fired stock on supported distant roofs")
    cli.add_argument('--batch-stock',action='append',help='Reviewed clean static for bounded material grouping. Repeat for more.')
    cli.add_argument('--limit',type=float,default=800)
    cli.add_argument('--span',type=float,default=10)
    cli.add_argument('--cards',action='store_true')
    args=cli.parse_args()
    for folder in ('kits/core','kits/blackwood','kits/materials','review','targets/skyrim-se','tools'):
        sys.path.append(str(args.root/folder))
    os.environ.update(KIT_PROFILE='game',SURFACE_DETAIL='assembly',KIT_LEAFCARDS=str(int(args.cards)))
    print(json.dumps(measure(args),indent=1,allow_nan=False))
