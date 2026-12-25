"""Build local stock and Skyrim SE meshes outside the prepared site.

    python src/stock_build.py ../Bell SessionBell --writer ../scratch/nifwrite
    python src/stock_build.py ../Flight ProcessionBond --protected-stair ProcessionBond
    python src/stock_build.py ../Green Ivy --leafcards

Use a fresh process for site registry discovery. Pass registry={key: constructor}
to generate() to run an existing registry without setting up a district.
"""
import argparse
from collections.abc import Callable
from contextlib import chdir,redirect_stdout
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


@dataclass(frozen=True)
class Projection:
    """A projection consumes the master keys once and supplies both game levels.

    prepare(master_atlas, native_maps, output_materials) returns (sheets, evidence).
    sheets maps material names to (atlas metadata, finish.Finish), and evidence
    is JSON-ready. geometry(key, lod) returns packed material groups. Hulls
    and sockets come from the master. Required contacts are declared per key
    by the caller. This stage has no placement geometry to validate an abutment.
    """
    name: str
    keys: tuple
    prepare: Callable
    geometry: Callable
    restriction: str
    contacts: tuple=()


STAIR_CONTACTS=('left-cheek','right-cheek','bed','back')


def nosing_recipe():
    import finish,nosing
    def prepare(master,maps,out):
        charts=nosing.bake(master,maps,out)
        if not charts:
            raise ValueError('Expected per-chart transfer counts from nosing.bake')
        return {'steptile':([1.],finish.optional_profiles()['steptile'])},dict(charts=charts)
    def geometry(key,lod):
        return {'steptile':nosing.tread(nosing.KEYS.index(key),far=bool(lod))}
    return Projection('nosing',tuple(nosing.KEYS),prepare,geometry,
                      'Open back, underside and ends require continuous support. Check every placement.',
                      STAIR_CONTACTS)


def select(keys,recipes,contacts,*,automatic):
    """Select a single compatible recipe per key before invoking any operators."""
    chosen={}
    decisions={}
    active=[]
    unknown=set(contacts)-set(keys)
    if unknown:
        raise ValueError('Contacts supplied for unrequested keys '+str(sorted(unknown)))
    for recipe in recipes:
        requested=set(keys).intersection(recipe.keys)
        if not requested and not automatic:
            raise ValueError(f'{recipe.name} requires a stock key in {recipe.keys}')
        matched=False
        for key in sorted(requested):
            if key in decisions:
                raise ValueError(f'Multiple projections for {key}')
            supplied=sorted(set(contacts.get(key,())))
            missing=sorted(set(recipe.contacts)-set(supplied))
            if missing and not automatic:
                raise ValueError(f'{key} {recipe.name} missing contacts {missing}')
            decisions[key]=dict(recipe=recipe.name,restriction=recipe.restriction,
                required=list(recipe.contacts),declared=supplied,missing=missing,
                placementChecked=False,applied=not missing)
            if not missing:
                chosen[key]=recipe
                matched=True
        if matched:
            active.append(recipe)
    if len({p.name for p in active})!=len(active):
        raise ValueError('Use unique projection recipe names')
    return chosen,active,decisions


def _json(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def _write(path,value):
    with path.open('x') as stream:
        stream.write(_json(value)+'\n')


def _read(path):
    return json.loads(path.read_bytes())


def _part(fn,key,lod,master,meta,zone,finishes):
    from fabric import Fabric
    from stock_inventory import ROOM_ALIASES
    import build,finish_choice
    f=Fabric(key,lod,profile='source' if master else 'game')
    fn(f)
    if zone=='room':
        for old,new in ROOM_ALIASES.items():
            if old in f.faces:
                f.faces[new].extend(f.faces.pop(old))
    else:
        build.fit_defences(key,f)
    mesh=f.pack(meta,detail='master' if master else 'site',
                seal=zone=='room' and key.startswith('Home'))
    if zone=='exterior':
        mesh=finish_choice.apply(key,mesh,finishes)
    return mesh,dict(hulls=f.hulls,sockets=f.sockets)


def _atlas(root,keys,lib,meta,zone,finishes,source=None,chosen=None,decisions=None):
    import stock_inventory as stock,finish
    master=source is None
    root.mkdir(parents=True)
    pieces={}
    used=set()
    summary={}
    for level in ((0,) if master else (0,1)):
        with (root/f'city{level}.bin').open('xb') as stream:
            for key in keys:
                if chosen and key in chosen:
                    mesh=chosen[key].geometry(key,level)
                    info={k:source['pieces'][key][k] for k in ('hulls','sockets')}
                else:
                    mesh,info=_part(lib[key],key,level,master,meta,zone,finishes)
                info=pieces.setdefault(key,dict(info,**{'1':[]}))
                if decisions and key in decisions:
                    info['contactContract']=decisions[key]
                groups=info[str(level)]=[]
                hashes=[]
                for name,v in mesh.items():
                    a=np.ascontiguousarray(v,dtype='<f4')
                    if a.ndim!=2 or a.shape[1]!=8 or not len(a) or len(a)%3 or not np.isfinite(a).all():
                        raise ValueError((key,name,level,'invalid triangle buffer'))
                    if not re.fullmatch(r'[A-Za-z0-9_-]+',name) or finish.substrate(name) not in meta:
                        raise ValueError((key,name,'missing material metadata'))
                    used.add(name)
                    groups.append([name,stream.tell(),len(a)])
                    stream.write(a)
                    hashes.append((name,len(a),stock.sha(a)))
                if not level and not groups:
                    raise ValueError(f'{key} has no near stock')
                summary.setdefault(key,{})['near' if not level else 'far']=dict(
                    triangles=sum(n//3 for _,_,n in groups),
                    byMaterial={m:n//3 for m,_,n in groups},
                    sockets=len(info['sockets']),collisionBoxes=len(info['hulls']) if not level else 0,
                    carrier=stock.hash_mesh(hashes))
    if master:
        (root/'city1.bin').touch(exist_ok=False)
    model=dict(pieces=pieces,layout=[[k,0,0,0,0,'Stock',1,1,1] for k in keys],
               surfaces=finish.surfaces(meta,sorted(used)))
    _write(root/'city.json',model)
    return model,summary


def _verify_uv_folds(raw,offset,nt,nv,label):
    """One tangent frame per output vertex. Never weld opposite chart sides."""
    from uvpack import area2
    desc=struct.unpack_from('<Q',raw,offset+100)[0]
    stride={0x1b00000650407:28,0x3b00007650408:32}.get(desc)
    if not stride or struct.unpack_from('<I',raw,offset+112)[0]!=nv*stride+nt*6:
        raise ValueError((label,'unexpected SSE vertex layout'))
    start=offset+116
    uv=np.ndarray((nv,2),dtype='<f2',buffer=raw,offset=start+16,strides=(stride,2))
    faces=np.frombuffer(raw,'<u2',nt*3,start+stride*nv).reshape(nt,3)
    if faces.max()>=nv:
        raise ValueError((label,'invalid SSE index'))
    area=area2(uv[faces])
    if not np.isfinite(area).all() or (area==0).any():
        raise ValueError((label,'degenerate packed UV triangle'))
    # Index sharing is the invariant. Smoothed normals and sharp corners
    # can make a dot-product threshold reject unrelated geometry.
    if area.min()<0<area.max():
        side=np.zeros(nv,dtype=bool)
        side[faces[area<0]]=True
        if side[faces[area>0]].any():
            raise ValueError((label,'vertex shared across opposite UV windings'))


def _readback(path,expected):
    from tools.navmesh.nif import Nif
    raw=path.read_bytes()
    nif=Nif(raw)
    by_material={}
    parts=[]
    for i,kind in enumerate(nif.types):
        if kind!='BSTriShape':
            continue
        offset=nif.offsets[i]
        label=nif.strings[nif.i32(offset)]
        number=str(len(parts))
        if not label.endswith(number):
            raise ValueError((path,label,'unexpected shape label'))
        m=label[:-len(number)]
        nt,nv=struct.unpack_from('<HH',raw,offset+108)
        if not nt or not nv:
            raise ValueError((path,label,'empty SSE shape'))
        _verify_uv_folds(raw,offset,nt,nv,label)
        shader=nif.i32(offset+92)
        flags=struct.unpack_from('<I',raw,nif.offsets[shader]+20)[0]
        alpha=nif.i32(offset+96)
        card=m in ('leafcards','ricecards')
        if bool(flags&16)!=card or (alpha>=0)!=card:
            raise ValueError((path,m,'unexpected two-sided or cutout flags'))
        if card and (nif.types[alpha]!='NiAlphaProperty' or
                     struct.unpack_from('<HB',raw,nif.offsets[alpha]+12)!=(4844,127)):
            raise ValueError((path,m,'wrong cutout threshold or flags'))
        by_material[m]=by_material.get(m,0)+nt
        parts.append(dict(material=m,triangles=nt,vertices=nv,cutout=card))
    if by_material!=expected:
        raise ValueError((path,by_material,expected))
    return parts


def _meshes(game,summary,writer):
    import export,surface_bake
    data=Path('Data/meshes/Argonia/Gideon')
    report={}
    for fn in (export.model_data,export.source,export.local_bounds):
        fn.cache_clear()
    try:
        with patch.object(export,'writer',writer),patch.object(export,'out',data):
            for key in game['pieces']:
                result=report[key]={}
                for level,label in enumerate(('near','far')):
                    expected=summary[key][label]
                    if not expected['triangles']:
                        result[label]=dict(omitted='No distant geometry authored',shapes=0,
                                           triangles=0,collisionTriangles=0,fileBytes=0)
                        continue
                    name,count,verts,tris,collision,area,size=export.bake(key,np.ones(3),level)
                    path=data/(name+'.nif')
                    shapes=_readback(path,expected['byMaterial'])
                    if (len(shapes)!=count or sum(x['vertices'] for x in shapes)!=verts
                            or tris!=expected['triangles'] or collision!=12*expected['collisionBoxes']
                            or not area>0 or path.stat().st_size!=size):
                        raise ValueError((path,'writer readback disagrees'))
                    result[label]=dict(path=str(path),sha256=surface_bake._digest(path),
                        shapes=count,parts=shapes,vertices=verts,triangles=tris,
                        collisionTriangles=collision,minHalfUVArea2=area,fileBytes=size)
    finally:
        for fn in (export.model_data,export.source,export.local_bounds):
            fn.cache_clear()
    return report


def _registry(site,zone):
    if zone=='room':
        # Local master and game stock do not require a door or an exterior
        # atlas. Placed-site validation stays in roomset.rooms().
        import roomset
        lib={}
        roomset.register(lib)
        return lib
    import build,stock_inventory
    with patch.object(build,'lib',build.lib.copy()),patch.object(build,'scene',[]):
        return stock_inventory.registry(site,Path.cwd(),zone)


def _run(site,keys,registry,zone,writer,leafcards,selected,ricecards=False):
    import finish,surface_bake
    chosen,recipes,decisions=selected
    masters=sorted(set(keys).union(*(set(p.keys) for p in recipes)))
    mats=Path('materials')
    mats.mkdir()
    Path('survey').mkdir()
    plan=site/'survey/plan.json'
    if plan.is_file():
        shutil.copyfile(plan,'survey/plan.json')
    meta=_read(site/'materials/index.json')
    _write(mats/'index.json',meta)
    lib=registry if registry is not None else _registry(site,zone)
    missing=set(masters)-set(lib)
    if missing:
        raise KeyError('Missing stock or projection dependencies '+str(sorted(missing)))
    plan=site/'plans/finishes.json'
    finishes=_read(plan) if plan.exists() else {}
    if ricecards:
        # The source constructor may author a full-detail rice card.
        meta['ricecards']=[1.]
        finish.profiles['ricecards']=finish.profiles['leaf']
        import relief,soiling
        relief.lookup['ricecards']='fibre'
        soiling.MATERIALS['ricecards']=soiling.MATERIALS['leaf']
    source,master_report=_atlas(Path('master/atlas'),masters,lib,meta,zone,finishes)
    profiles={}
    evidence={}
    if leafcards:
        import leafsheet
        leafsheet.enable()
        meta['leafcards']=[1.]
        profiles['leafcards']=finish.profiles['leafcards']
    for recipe in recipes:
        sheets,proof=recipe.prepare(Path('master/atlas'),site/'materials',mats)
        evidence[recipe.name]=proof
        for name,(definition,p) in sheets.items():
            if name in meta:
                raise ValueError('Duplicate projected material '+name)
            meta[name]=definition
            profiles[name]=p
    finish.profiles.update(profiles)
    game,game_report=_atlas(Path('atlas'),keys,lib,meta,zone,finishes,source,chosen,decisions)
    used=game['surfaces']
    if 'leafcards' in used and not leafcards:
        raise ValueError('Stock requested a cutout without --leafcards')
    if leafcards:
        if 'leafcards' in used:
            meta.update(leafsheet.bake(Path.cwd()))
        else:
            profiles.pop('leafcards')
    if 'ricecards' in used and not ricecards:
        raise ValueError('Stock requested ricecards without explicit ricecards selection')
    if 'silt' in used:
        raise ValueError('Terrain tint has no standalone Skyrim mesh texture')
    links=[]
    textures_used=sorted({finish.substrate(m) for m in used})
    for m in textures_used:
        if m in profiles:
            continue
        for suffix in ('.png','_n.png','_r.png','_a.png') if m=='ricecards' else ('.png','_n.png','_r.png'):
            target=mats/(m+suffix)
            if m=='ricecards':
                shutil.copyfile(site/target,target)
            else:
                target.symlink_to((site/target).resolve(strict=True))
                links.append(target)
    textures=surface_bake.ensure(textures_used,profiles=profiles)
    for link in links:
        link.unlink()
    (mats/'index.json').unlink()
    _write(mats/'index.json',{k:meta[k] for k in (*profiles, *(['ricecards'] if 'ricecards' in used else []))})
    meshes=_meshes(game,game_report,writer)
    totals={level:{field:sum(m[level][field] for m in meshes.values())
                   for field in ('shapes','triangles','collisionTriangles','fileBytes')}
            for level in ('near','far')}
    return dict(schema=1,keys=keys,zone=zone,master=master_report,game=game_report,
                meshes=meshes,totals=totals,textures=textures,writerSHA256=surface_bake._digest(writer),
                projection=decisions,projectionEvidence=evidence,
                leafcards=dict(requested=leafcards,used='leafcards' in used),
                notes=['One local unit-scale kit piece per key. Layout rows identify local frames only.',
                       'Master uses source detail and game uses the registry near and far profiles.',
                       'Shape counts are read from NIFs. In-game visibility, frame times and plugin setup remain untested.',
                       'Native PNG inputs remain in the source site. Newly projected sheets accompany this output.'])


def generate(site,keys,output,*,registry=None,zone='exterior',writer=None,leafcards=True,
             projections=None,contacts=None,catalogue=(),ricecards=False):
    """Build an isolated clean kit into a new directory outside the source site.

    catalogue adds Projection instances to the automatic recipes. Missing
    contact declarations leave the normal stock in place. To force recipes
    pass projections=['nosing'] or a list of Projection objects. The explicit
    path fails on missing contacts. An empty list disables all projection.
    """
    import export,finish,reservations,relief,soiling
    if not __debug__:
        raise RuntimeError('Run Python without -O for NIF readback checks')
    site=Path(site).resolve(strict=True)
    output=Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if output.parent.resolve().is_relative_to(site):
        raise ValueError('Choose a sibling of the prepared site or a separate output root')
    if zone not in ('exterior','room'):
        raise ValueError(zone)
    keys=sorted(set([keys] if isinstance(keys,str) else keys))
    if not keys or any(not re.fullmatch('[A-Za-z0-9_-]+',k) or k in reservations.NO_MESH for k in keys):
        raise ValueError('Name at least one physical stock key')
    aliases=[(k+s).casefold() for k in keys for s in ('','_lod_0')]
    if len(aliases)!=len(set(aliases)):
        raise ValueError('Case or LOD filename collision')
    writer=Path(writer or export.writer).resolve(strict=True)
    if not writer.is_file() or not os.access(writer,os.X_OK):
        raise ValueError(f'Compile the Skyrim NIF writer first, expected {writer}')
    if projections is None:
        recipes=[nosing_recipe(),*catalogue]
    else:
        recipes=[nosing_recipe() if p=='nosing' else p for p in projections]
    selected=select(keys,recipes,contacts or {},automatic=projections is None)
    output.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        staging=Path(tmp)
        with (chdir(staging),redirect_stdout(sys.stderr),patch.dict(finish.profiles),
              patch.dict(relief.lookup),patch.dict(soiling.MATERIALS)):
            finish.profiles.pop('leafcards',None)
            finish.profiles.pop('ricecards',None)
            if (site/'plans').is_dir():
                shutil.copytree(site/'plans','plans')
            else:
                Path('plans').mkdir()
            report=_run(site,keys,registry,zone,writer,leafcards,selected,ricecards)
            Path('survey/plan.json').unlink(missing_ok=True)
            shutil.rmtree('plans')
            _write(Path('stock.json'),report)
        output.mkdir()
        os.replace(staging,output)
    return report


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output',type=Path)
    cli.add_argument('keys',nargs='+')
    cli.add_argument('--site',type=Path,default=Path('.'))
    cli.add_argument('--zone',choices=('exterior','room'),default='exterior')
    cli.add_argument('--writer',type=Path)
    cli.add_argument('--leafcards',action=argparse.BooleanOptionalAction,default=True,help='Use masked sprigs for foliage by default. Disable to compare opaque geometry.')
    cli.add_argument('--ricecards',action='store_true',help='Use prepared saltrice-only maps in this pack')
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument('--projection',action='append',choices=('nosing',))
    mode.add_argument('--no-projection',dest='projection',action='store_const',const=[])
    cli.add_argument('--protected-stair',action='append',metavar='KEY',default=[],
                     help='Declare continuous cheeks, bed and back at all intended locations for this stock key')
    arg=cli.parse_args()
    r=generate(arg.site,arg.keys,arg.output,zone=arg.zone,writer=arg.writer,
               leafcards=arg.leafcards,projections=arg.projection,ricecards=arg.ricecards,
               contacts={key:STAIR_CONTACTS for key in arg.protected_stair})
    print(_json(dict(path=str(arg.output/'stock.json'),totals=r['totals'],mipBytes=r['textures']['mipBytes'])))
