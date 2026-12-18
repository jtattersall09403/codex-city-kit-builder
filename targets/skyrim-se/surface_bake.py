"""Incremental BC1/BC3 texture export from the current prepared site.

    import surface_bake
    report = surface_bake.ensure(['oak', 'iron'], audit=True)
    python src/surface_bake.py oak iron > survey/finish-report.json

The default run checks native normals, polish and moving highlights against
decoded mip levels. --structure-only skips those measurements. Grade indicates
coverage, never an in-game quality verdict. Silt is a terrain macro tint.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import sys
import tempfile
from types import ModuleType

import numpy as np
import PIL
from PIL import Image

HERE=Path(__file__).resolve().parent
MATS=Path('materials')
CACHE=Path('survey/surface-bake')
SCHEMA=1
CUTOUT='leafcards'
THRESHOLD=128
NATIVE=(2048,4096)


def _digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
    return h.hexdigest()


def _encode(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def _hash(value):
    return hashlib.sha256(_encode(value)).hexdigest()


def _module(path):
    # Repeated calls in a long-running builder must execute the same bytes
    # they fingerprint, even after a same-length edit within a single second.
    body=path.read_bytes()
    m=ModuleType(path.stem)
    m.__file__=str(path)
    exec(compile(body,str(path),'exec'),m.__dict__)
    m.source_sha256=hashlib.sha256(body).hexdigest()
    return m


def _versions(encoder,finish):
    return dict(python=sys.version.split()[0],numpy=np.__version__,pillow=PIL.__version__,
                encoder=encoder,refiner=_digest(HERE/'normalblocks.cpp'),finish=finish)


def _tools(audit):
    library=HERE if (HERE/'finish.py').is_file() else HERE.parents[1]/'kits/materials'
    finish=_module(library/'finish.py')
    # dds.py imports finish at module scope. Keep the staging directory local
    # to this invocation without mutating an exporter's shared dds.out.
    sys.path.insert(0,str(library))
    try:
        dds=_module(HERE/'dds.py')
    finally:
        sys.path.pop(0)
    dds.finish=finish
    audit_path=HERE/'bc3_audit.py'
    if not audit_path.exists():
        audit_path=HERE.parents[1]/'tools/bc3_audit.py'
    bc=_module(audit_path) if audit else None
    versions=_versions(dds.source_sha256,finish.source_sha256)
    return dds,bc,versions


def _inputs(key):
    files=[key+'.png',key+'_n.png',key+'_r.png']
    alpha=MATS/(key+'_a.png')
    if key==CUTOUT:
        files.append(alpha.name)
    meta={}
    for name in files:
        path=MATS/name
        with Image.open(path) as im:
            if im.format!='PNG' or im.width!=im.height or im.width not in NATIVE:
                raise ValueError(f'{path} requires a square native 2048 or 4096 PNG')
            if meta and im.width!=meta[files[0]]['width']:
                raise ValueError(f'{path} dimensions disagree with {files[0]}')
            meta[name]=dict(width=im.width,mode=im.mode,sha256=_digest(path))
    return meta


def _cached(path):
    try:
        entry=json.loads(path.read_bytes())
        item=entry['item']
        if entry['schema']==SCHEMA and isinstance(item,dict) and _hash(item)==entry['sha256']:
            return item
    except (FileNotFoundError,KeyError,ValueError,TypeError):
        pass
    return {}


def _store(path,item):
    body=_encode(dict(schema=SCHEMA,item=item,sha256=_hash(item)))
    if path.exists() and path.read_bytes()==body:
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        stage=Path(tmp)/path.name
        stage.write_bytes(body)
        os.replace(stage,path)


def _chain(path,width,code,cutout,key):
    stride=8 if code=='DXT1' else 16
    widths=[width>>n for n in range(width.bit_length())]
    sizes=[stride*((w+3)//4)**2 for w in widths]
    with path.open('rb') as f:
        head=bytearray(f.read(128))
        if (len(head)!=128 or head[:8]!=b'DDS |\0\0\0' or head[84:88]!=code.encode()
                or struct.unpack_from('<I',head,8)[0]!=0xa1007
                or struct.unpack_from('<IIII',head,12)!=(width,width,sizes[0],0)
                or struct.unpack_from('<I',head,28)[0]!=len(widths)
                or struct.unpack_from('<II',head,76)!=(32,4)
                or struct.unpack_from('<II',head,108)!=(0x401008,0)
                or path.stat().st_size!=128+sum(sizes)):
            raise ValueError(f'{path} invalid {code} dimensions, caps or mip payload')
        coverage=[]
        if cutout:
            with Image.open(MATS/(key+'_a.png')) as image:
                src=image.convert('L')
                native=np.asarray(src)>=THRESHOLD
                visible=int(np.count_nonzero(native))
            for w,count in zip(widths,sizes):
                struct.pack_into('<III',head,12,w,w,count)
                struct.pack_into('<I',head,28,1)
                with Image.open(io.BytesIO(head+f.read(count))) as image:
                    alpha=np.asarray(image.convert('RGBA').getchannel('A'))
                    test=alpha>=THRESHOLD
                    coverage.append(int(np.count_nonzero(test)))
                    if w==width:
                        changed=int(np.count_nonzero(test!=native))
                        if 0<visible<width*width and coverage[0] in (0,width*width):
                            raise ValueError(f'{path.name} cutout lost in export')
                        # Equal counts can hide opposing changes to a stem and
                        # its background. Only the native level must match bitwise.
                        if changed:
                            raise ValueError(f'{path.name} cutout differs at {changed} base texels')
    out=dict(format='BC1' if code=='DXT1' else 'BC3',fourCC=code,
             fileBytes=128+sum(sizes),mipBytes=sum(sizes),levelBytes=sizes,
             levels=len(sizes),width=width)
    if cutout:
        out.update(alphaThreshold=THRESHOLD,coveredTexels=coverage,
                   nativeCoveredTexels=visible,changedAlphaTestTexels=changed)
    return out


def _cutout_proven(record):
    # Older receipts recorded flips without rejecting them. Do not transfer
    # or reuse that diffuse map until a fresh decode proves its coverage.
    return (record.get('alphaThreshold')==THRESHOLD
            and record.get('changedAlphaTestTexels')==0)


def _emit(dds,stage,key,normal):
    original=dds.out
    try:
        dds.out=stage
        with contextlib.redirect_stdout(sys.stderr):
            dds.emit(key,normal)
    finally:
        dds.out=original


def _stamp(key,normal,inputs,profile,polish,versions):
    name=key+('_n' if normal else '')+'.dds'
    code='DXT5' if normal or key==CUTOUT else 'DXT1'
    deps={n:v for n,v in inputs.items() if (n in (key+'_n.png',key+'_r.png'))==normal}
    recipe={k:v for k,v in versions.items() if k!='finish'}
    if normal:
        recipe.update(polish=polish,normal=profile.normal,gloss=profile.gloss)
    return name,code,deps,_hash([SCHEMA,name,code,deps,recipe])


def _read_tools():
    # Importing dds.py would create the destination even during a dry check.
    library=HERE if (HERE/'finish.py').is_file() else HERE.parents[1]/'kits/materials'
    finish=_module(library/'finish.py')
    if hasattr(finish,'optional_profiles'):
        for k,p in finish.optional_profiles().items():
            finish.profiles.setdefault(k,p)
    return finish,_versions(_digest(HERE/'dds.py'),finish.source_sha256)


def _verify_one(key,finish,versions,directory,staged):
    before=_cached(CACHE/(key+'.json'))
    if not before:
        return 'missing or damaged bake record'
    inputs=_inputs(key)
    if inputs!=before.get('inputs'):
        return 'native channels changed'
    profile=finish.profiles[key]
    with finish.game_mask(key) as mask:
        polish=hashlib.sha256(mask.tobytes()).hexdigest()
    for normal in (True,False):
        name,_,_,stamp=_stamp(key,normal,inputs,profile,polish,versions)
        record=before['maps'][name]
        if record['fingerprint']!=stamp:
            return name+' recipe changed'
        if key==CUTOUT and not normal and not _cutout_proven(record):
            return name+' cutout differs or lacks base-level evidence'
        if not (directory/name).is_file() or _digest(directory/name)!=record['sha256']:
            return name+' missing or changed'
        if any(copy.get(name)!=record['sha256'] for copy in staged):
            return name+' differs in staging'


def verify(keys,*,directory=Path('Data/textures/Argonia/Gideon'),staged=()):
    """Read-only transfer gate against the exact recipe and emitted DDS bytes.

    staged contains optional filename to SHA-256 tables from publish.py.
    A missing receipt cannot establish the age or quality of an older export.
    """
    names=sorted(set([keys] if isinstance(keys,str) else keys)-{'silt'})
    if any(not re.fullmatch(r'[A-Za-z0-9_-]+',key) for key in names):
        raise ValueError('Expected simple material stems')
    finish,versions=_read_tools()
    failed={}
    for key in names:
        try:
            reason=_verify_one(key,finish,versions,Path(directory),staged)
        except (KeyError,ValueError,OSError,TypeError) as err:
            reason=str(err)
        if reason is not None:
            failed[key]=reason
    if failed:
        details='\n'.join(f'{name} ({error})' for name,error in failed.items())
        raise ValueError(f'Game transfer blocked. {len(failed)} of {len(names)} materials have stale or unverified DDS files.\n'
                         +details+'\nRestore missing native channels if needed. In the prepared city run\n'
                         +'python src/surface_bake.py '+' '.join(failed)
                         +'\nThen rerun bash src/transfer.sh to stage fresh copies.')
    return dict(verified=len(names),dds=2*len(names))


def _one(key,dds,bc,versions):
    cache=CACHE/(key+'.json')
    before=_cached(cache)
    inputs=_inputs(key)
    width=inputs[key+'.png']['width']
    profile=dds.finish.profiles[key]
    # Fingerprint the actual game polish and requested finish. Changes to a
    # Blender-only node or a neighbouring profile leave this material reusable.
    with dds.finish.game_mask(key) as mask:
        if mask.mode!='L' or mask.size!=(width,width):
            raise ValueError(f'{key} requires a matching 8-bit polish mask')
        polish=hashlib.sha256(mask.tobytes()).hexdigest()
    maps={}
    pending=[]
    # The two maps stage together. Failed validation leaves published bytes intact.
    with tempfile.TemporaryDirectory(dir=dds.out) as tmp:
        for normal in (False,True):
            cutout=not normal and key==CUTOUT
            name,code,deps,stamp=_stamp(key,normal,inputs,profile,polish,versions)
            dest=dds.out/name
            previous=before.get('maps',{}).get(name,{})
            current=_digest(dest) if dest.is_file() else None
            path=dest
            if (not current or current!=previous.get('sha256') or stamp!=previous.get('fingerprint')
                    or (cutout and not _cutout_proven(previous))):
                _emit(dds,Path(tmp),key,normal)
                path=Path(tmp)/name
                candidate=_digest(path)
                if candidate!=current:
                    pending.append((path,dest))
                current=candidate
            entry=_chain(path,width,code,cutout,key)
            entry.update(sha256=current,fingerprint=stamp,
                         rgb='linear tangent normal, green inverted' if normal else 'sRGB diffuse',
                         alpha='linear specular mask' if normal else 'cutout' if cutout else 'none')
            maps[name]=entry

        # path now points to the normal DDS, whether staged or cached.
        old=before.get('audit',{})
        evidence=None
        if bc is not None:
            signature=_hash([stamp,current,profile._asdict(),bc.source_sha256,32])
            if old.get('fingerprint')==signature:
                evidence=old
            else:
                readback=bc.material(MATS,path.parent,key,profile,32)
                if readback['sha256']!={name:current,**{n:v['sha256'] for n,v in deps.items()}}:
                    raise RuntimeError(f'{key} inputs changed during normal audit')
                evidence=dict(fingerprint=signature,algorithm=bc.source_sha256,
                              motionBlocksPerAxis=32,mips=readback['mips'])
        elif before.get('maps',{}).get(name)==entry and before.get('profile')==profile._asdict():
            evidence=old or None

        item=dict(inputs=inputs,profile=profile._asdict(),maps=maps,polishSHA256=polish,
                  mipBytes=sum(v['mipBytes'] for v in maps.values()),
                  fileBytes=sum(v['fileBytes'] for v in maps.values()))
        if evidence:
            item['audit']=evidence
        if pending or before!=item:
            if _inputs(key)!=inputs:
                raise RuntimeError(f'{key} source changed during bake')
            for src,dest in pending:
                os.replace(src,dest)
            _store(cache,item)
    if bc is None:
        item.pop('audit',None)
    item['grade']='measured' if bc is not None else 'structure-only'
    return item


def ensure(keys, *, audit=True, profiles=None):
    """Return JSON-ready, deterministic texture evidence for unique material keys.

    profiles optionally supplies generated sheets as {stem: finish.Finish}.
    Overrides apply only to this isolated exporter.
    Cache records are independently reusable. Each call verifies the bytes of
    source and output files. BC3 measurements cover all normal mips when enabled.
    """
    if isinstance(keys,str):
        keys=[keys]
    names=sorted(set(keys))
    if any(not re.fullmatch(r'[A-Za-z0-9_-]+',k) for k in names):
        raise ValueError('Expected simple material stems')
    dds,bc,versions=_tools(audit)
    if hasattr(dds.finish,'optional_profiles'):
        for k,p in dds.finish.optional_profiles().items():
            dds.finish.profiles.setdefault(k,p)
    if profiles:
        dds.finish.profiles.update(profiles)
    skipped={}
    if 'silt' in names:
        names.remove('silt')
        skipped['silt']='terrain macro map excluded by dds.py'
    for key in names:
        if key not in dds.finish.profiles:
            raise KeyError(f'Unknown finish {key}')
    materials={k:_one(k,dds,bc,versions) for k in names}
    return dict(schema=SCHEMA,grade='measured' if audit else 'structure-only',
                directory=dds.out.as_posix(),versions=versions,materials=materials,skipped=skipped,
                mipBytes=sum(m['mipBytes'] for m in materials.values()),
                fileBytes=sum(m['fileBytes'] for m in materials.values()),
                notes=['Mip bytes count unique compressed levels without DDS headers, GPU padding or streaming.',
                       'Grade describes measurement coverage. BC3 angle errors are in degrees and alpha RMS uses byte codes.',
                       'Motion uses two orthogonal unoccluded 25-view Blinn sweeps. Game timing and appearance remain unmeasured.'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('keys',nargs='*',help='default uses materials/index.json')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--structure-only',action='store_true')
    mode.add_argument('--verify',action='store_true',help='Gate game transfer without writing files')
    args=parser.parse_args()
    keys=args.keys or json.loads((MATS/'index.json').read_bytes())
    if args.verify:
        if not args.keys:
            sys.path.insert(0,str(HERE if (HERE/'leaf_transfer.py').exists() else HERE.parents[1]/'kits/materials'))
            import leaf_transfer
            if leaf_transfer.installed():
                keys=sorted(set(keys)|{CUTOUT})
        try:
            print(_encode(verify(keys)).decode())
        except ValueError as error:
            raise SystemExit(str(error))
    else:
        print(_encode(ensure(keys,audit=not args.structure_only)).decode())
