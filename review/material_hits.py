"""Locate physical register details with centre rays through a real camera.

Run from a built site or pass --atlas and --register explicitly.
python src/material_hits.py --camera Review/131/FishBed.json --output FishBed-hits.json
python src/material_hits.py --camera survey/views.json --view Street --width 640
python src/material_hits.py --atlas atlas/rooms/Home21/atlas --scope Home21 --camera path/to/pass.json --view Loft

The image is never used as a visibility mask. Trace the current packed mesh.
First opaque triangle at each pixel centre only. Exact coplanar ties may return
either primitive. No antialiasing, materials, light transport or review decisions.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

HERE=Path(__file__).resolve().parent
for path in (HERE.parent/'review', HERE.parent/'kits/core', Path.cwd()/'src'):
    if path.is_dir():
        sys.path.append(str(path))
import material_review as review
import scene_dependencies as deps

CHUNK=250000
TILE=65536


def read(path):
    return json.loads(Path(path).read_bytes())


def camera(path, view=None, width=None, level=None):
    config=read(path)
    if isinstance(config,dict) and 'captures' in config:
        if view is None and len(config['captures'])==1:
            view=next(iter(config['captures']))
        capture=config['captures'][view]
        image=path.with_name(view+'.png')
    elif isinstance(config,dict) and 'pose' in config:
        capture=config
        view=view or config.get('view') or path.stem
        image=path.with_suffix('.png')
    else:
        capture={'pose':config if isinstance(config,list) else config[view]}
        image=None
        view=view or path.stem
    recipe=capture.get('dependencies',{})
    settings=recipe.get('settings',{})
    if level is None:
        level=capture.get('level',settings.get('level',0))
    expected=capture.get('sha256') or capture.get('image')
    checksum='unverified'
    native=None
    if image and image.is_file():
        with Image.open(image) as im:
            native=im.size
        if expected:
            checksum='matching' if deps.file_hash(image)==expected else 'different'
    aspect=settings.get('aspect') or (native[0]/native[1] if native else 4/3)
    width=width if width is not None else (native[0] if native else 800)
    if width<=0 or aspect<=0 or level not in (0,1):
        raise ValueError('Invalid camera size or mesh level')
    return dict(view=view,pose=capture['pose'],level=level,aspect=aspect,
                size=[width,max(1,round(width/aspect))],imageSize=native,imageChecksum=checksum,
                receipt=recipe)


def axes(pose):
    eye,aim,lens=pose
    eye=np.asarray(eye,dtype=float)
    direction=np.asarray(aim,dtype=float)-eye
    norm=np.linalg.norm(direction)
    if not np.isfinite([*eye,*direction,lens]).all() or not norm or not lens:
        raise ValueError('Invalid camera pose or lens')
    direction/=norm
    # Blender -Z tracking with local Y up, camera roll fixed by world Z.
    right=np.cross(direction,[0.,0.,1.])
    if np.linalg.norm(right)>1e-7:
        right/=np.linalg.norm(right)
    else:
        right=np.array([1. if direction[2]<0 else -1.,0.,0.])
    return eye,direction,right,np.cross(right,direction)


def rays(cam,start,stop,near):
    w,h=cam['size']
    eye,forward,right,up=axes(cam['pose'])
    lens=cam['pose'][2]
    aspect=cam['aspect']
    span=(36/lens if lens>0 else -lens)*min(1.,aspect)
    y,x=np.divmod(np.arange(start,stop),w)
    off=(((x+.5)/w-.5)*span)[:,None]*right+((.5-(y+.5)/h)*span/aspect)[:,None]*up
    # Unnormalised directions have unit axial depth. The clip distances and
    # Embree hit parameter are therefore directly comparable in metres.
    d=forward+off if lens>0 else np.broadcast_to(forward,off.shape)
    origins=eye+near*d
    if lens<0:
        origins+=off
    return np.ascontiguousarray(origins,'f'),np.ascontiguousarray(d,'f')


def receipts(scene,cam):
    receipt=cam.get('receipt') or {}
    if receipt.get('method')!=deps.METHOD or not receipt.get('geometry'):
        return 'unverified'
    settings=receipt['settings']
    if receipt.get('pose')!=deps.digest(cam['pose']) or settings.get('level',0)!=cam['level']:
        return 'different'
    chosen,_=scene.selected(cam['pose'],settings)
    h=deps.digest(sorted(item[3] for item in chosen))
    return 'matching' if h==receipt['geometry'] else 'different'


def candidates(scene,cam,far):
    eye,forward,_,_=axes(cam['pose'])
    pose=list(cam['pose'])
    if cam['aspect']<1:
        pose[2]*=(1/cam['aspect'] if pose[2]>0 else cam['aspect'])
    sees=deps.frustum(pose,cam['aspect'],far)
    # Scene.groups uses exactly the serialized layout order, then material order.
    packed=iter(scene.groups(cam['level']))
    groups=[]
    for ordinal,row in enumerate(scene.city['layout']):
        key=row[0]
        for mat,offset,n in scene.city['pieces'][key][str(cam['level'])]:
            box,k,m,_,section=next(packed)
            if (k,m,section)!=(key,mat,row[5]):
                raise ValueError('Scene index does not match the packed layout')
            if not sees(box):
                continue
            low=np.where(forward>=0,box[0],box[1])
            depth=float((low-eye)@forward)
            groups.append((depth,ordinal,mat,offset,n))
    if next(packed,None) is not None:
        raise ValueError('Surplus packed groups')
    return sorted(groups)


def trace(stream,layout,groups,cam,near,far):
    total=math.prod(cam['size'])
    owners=np.full(total,-1,'i')
    depth=np.full(total,far-near,'f')
    def chunks():
        for i,(_,ordinal,_,offset,n) in enumerate(groups):
            for start in range(0,n,CHUNK*3):
                yield i,ordinal,offset+32*start,min(CHUNK*3,n-start)
    # Bound peak memory independently of the city size and number of copies.
    # A group behind the farthest first hit cannot contribute any pixels.
    seq=iter(chunks())
    last=next(seq,None)
    while last is not None and groups[last[0]][0] <= float(depth.max())+near+.003:
        scene=EmbreeScene()
        refs=[]
        owner=[]
        size=0
        while last is not None and size+last[3]<=CHUNK*3:
            i,ordinal,offset,n=last
            _,x,y,z,angle,_,sx,sy,sz=layout[ordinal]
            c,s=math.cos(angle),math.sin(angle)
            mat=np.array([[sx*c,sx*s,0],[-sy*s,sy*c,0],[0,0,sz]])
            stream.seek(offset)
            local=np.fromfile(stream,dtype='<f4',count=n*8).reshape(n,8)
            xyz=np.ascontiguousarray((local[:,:3]@mat+[x,y,z]).reshape(-1,3,3),'f')
            refs.append(TriangleMesh(scene,xyz))
            owner.append(i)
            size+=n
            last=next(seq,None)
        ids=np.array(owner,dtype='i')
        for start in range(0,total,TILE):
            end=min(start+TILE,total)
            origins,directions=rays(cam,start,end,near)
            hit=scene.run(origins,directions,output=1)
            valid=(hit['geomID']>=0)&(hit['tfar']<depth[start:end])
            depth[start:end][valid]=hit['tfar'][valid]
            owners[start:end][valid]=ids[hit['geomID'][valid]]
        del refs,scene
    return owners


def mapped(stream,layout,groups,owners,registry,cam,scope):
    if registry.get('schema')!=review.SCHEMA:
        raise ValueError('Expected a material_review.py physical register')
    level=review.LEVELS[cam['level']]
    lookup={}
    for d in registry['details']:
        if d['level']!=level:
            continue
        for use in d['uses']:
            if use['scope']==scope:
                key=(use['piece'],tuple(d['scale']),d['material'])
                if key in lookup:
                    raise ValueError(('Ambiguous binding',key))
                lookup[key]=d
    visible={}
    checked=set()
    for i in np.unique(owners):
        if i<0:
            continue
        _,ordinal,mat,off,n=groups[i]
        piece,*_,section,sx,sy,sz=layout[ordinal]
        scale=tuple(map(float,(sx,sy,sz)))
        binding=(piece,scale,mat)
        d=lookup.get(binding)
        if not d:
            raise ValueError(('Visible binding absent from current register',scope,level,binding))
        if binding not in checked:
            # Check scaled positions, normals and UVs against this material group.
            # A changed neighbouring material does not invalidate this mapping.
            _,group=review.groups(stream,[(mat,off,n)],scale)
            if group[mat]!=(d['geometry'],d['uv'],d['triangles']):
                raise ValueError(('Register geometry or UVs differ',scope,level,binding))
            line=[review.SCHEMA,level,d['kind'],d['family'],review.role(piece),mat,scale]
            physical=deps.digest([line,d['geometry']])
            if deps.digest([physical,d['uv'],d['surface']])!=d['id']:
                raise ValueError(('Invalid register ID',binding))
            checked.add(binding)
        row=visible.setdefault(d['id'],dict(id=d['id'],material=mat,role=d['role'],level=level,
                                           scale=scale,placements=[]))
        row['placements'].append(dict(index=int(i),ordinal=ordinal,piece=piece,section=section))
    return visible


def pixels(indices,width):
    y,x=np.divmod(indices,width)
    # The centre of a bounding box can fall through a grate or between copies.
    # Return an actual hit closest to this set's centre of mass.
    i=np.argmin((x-x.mean())**2+(y-y.mean())**2)
    return dict(pixels=len(indices),bounds=[int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1],
                witness=[int(x[i]),int(y[i])])


def analyse(atlas,registry,cam,scope='Exterior'):
    room=scope!='Exterior'
    folder=atlas.parent/'room.json'
    meta=read(folder) if room and folder.exists() else None
    if meta and meta['shell']!=scope:
        raise ValueError('Room shell does not match the requested scope')
    near,far=(.025,300.) if room else (.035,4300.)
    scene=deps.Scene(atlas,None,room=meta)
    groups=candidates(scene,cam,far)
    comparison='unverified' if room and not meta else receipts(scene,cam)
    with (atlas/f"city{cam['level']}.bin").open('rb') as stream:
        owners=trace(stream,scene.city['layout'],groups,cam,near,far)
        hits=mapped(stream,scene.city['layout'],groups,owners,registry,cam,scope)
    order=np.argsort(owners,kind='stable')
    counts=np.bincount(owners+1,minlength=len(groups)+1)
    offsets=counts.cumsum()
    # Hash the material at every sample independently of the local group
    # numbering, placement order, or differing camera subset ordinals.
    codes=np.zeros(len(groups)+1,dtype='<u4')
    label_ids=sorted(hits)
    for code,key in enumerate(label_ids,1):
        entry=hits[key]
        sets=[]
        for placement in entry['placements']:
            i=placement.pop('index')
            codes[i+1]=code
            sample=order[offsets[i]:offsets[i+1]]
            sets.append(sample)
            placement.update(pixels(sample,cam['size'][0]))
        entry.update(pixels(np.concatenate(sets),cam['size'][0]))
        entry['placements'].sort(key=lambda a:(-a['pixels'],a['ordinal']))
    result=sorted(hits.values(),key=lambda d:(-d['pixels'],d['id']))
    assert int(counts[0])+sum(h['pixels'] for h in result)==len(owners)
    digest=hashlib.sha256(deps.digest([cam['size'],label_ids]).encode())
    digest.update(codes[owners+1])
    return dict(schema=1,scope=scope,detailRasterSHA256=digest.hexdigest(),view=cam['view'],pose=cam['pose'],size=cam['size'],
                imageSize=cam.get('imageSize'),imageChecksum=cam.get('imageChecksum','unverified'),
                captureGeometry=comparison,level=review.LEVELS[cam['level']],clip=[near,far],
                sample='One first opaque triangle per pixel centre in the current atlas. No review credit.',
                coordinates='Top left origin. Bounds [left, top, right, bottom) exclude right and bottom. Zero-based ordinals.',
                binding='Registered detail ID with matching packed geometry and UVs. Finish files are not rechecked.',
                background=int(counts[0]),hits=result)


def main():
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('--atlas',type=Path,default=Path('atlas'))
    cli.add_argument('--register',type=Path,default=Path('Review/material-review/register.json'))
    cli.add_argument('--camera',type=Path,required=True)
    cli.add_argument('--view')
    cli.add_argument('--level',type=int,choices=(0,1))
    cli.add_argument('--width',type=int)
    cli.add_argument('--scope',default='Exterior')
    cli.add_argument('--output',type=Path)
    args=cli.parse_args()
    cam=camera(args.camera,args.view,args.width,args.level)
    result=analyse(args.atlas,read(args.register),cam,args.scope)
    payload=json.dumps(result,indent=1,allow_nan=False)+'\n'
    if args.output:
        with args.output.open('x') as f:
            f.write(payload)
    else:
        print(payload,end='')


if __name__=='__main__':
    main()
