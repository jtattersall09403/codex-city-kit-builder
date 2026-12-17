"""Stage a local viewer from one independent site without importing another city's scene."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_ASSETS=ROOT/'work/Gideon/atlas'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def require(ok,message):
    if not ok:
        raise ValueError(message)


def numbers(values,n):
    return isinstance(values,list) and len(values)==n and all(type(v) in (float,int) and math.isfinite(v) for v in values)


def validate(scene,views,folder):
    require(isinstance(views,dict) and views,'Supply named survey cameras')
    for key,pose in views.items():
        require(isinstance(key,str) and key and isinstance(pose,list) and len(pose)==3 and
                numbers(pose[0],3) and numbers(pose[1],3) and pose[0]!=pose[1] and
                numbers([pose[2]],1) and pose[2]!=0, 'Invalid camera '+str(key))
    require(scene.get('layout') and scene.get('pieces'),'Empty site layout')
    for row in scene['layout']:
        require(isinstance(row,list) and len(row)==9 and row[0] in scene['pieces'] and numbers(row[1:5]+row[6:],7),
                'Invalid instance transform')
    lengths=[(folder/f'city{i}.bin').stat().st_size for i in (0,1)]
    names=set()
    for key in {r[0] for r in scene['layout']}:
        piece=scene['pieces'][key]
        require(piece.get('0'),'Missing near geometry for '+key)
        for level in (0,1):
            for name,offset,count in piece.get(str(level),[]):
                require(isinstance(name,str) and re.fullmatch('[A-Za-z0-9_-]+',name) and name in scene['surfaces'],
                        'Invalid material on '+key)
                require(type(offset) is int and type(count) is int and offset>=0 and not offset%32 and count>0
                        and not count%3 and offset+count*32<=lengths[level], 'Invalid vertex range on '+key)
                names.add(name)
    return sorted(names)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def signature(site):
    paths=['atlas/city.json','atlas/city0.bin','atlas/city1.bin','survey/views.json','survey/site.json']
    return hashlib.sha256(''.join(sha(site/p) for p in paths).encode()).hexdigest()


def captures(site,views,output,assets):
    root=site/'Review'
    revision='external-'+sha(site/'atlas/city.json')
    history={}
    local=None
    for path in sorted(root.glob('*/*.json')):
        if path.stem not in views or path.parent.name.lower()=='studies' or path.is_symlink() or path.parent.is_symlink():
            continue
        file=path.with_suffix('.png')
        try:
            record=read(path)
        except (ValueError,UnicodeError):
            if file.is_file():
                history.setdefault(path.stem,[]).append(dict(label=path.parent.name,state='unverified',
                    reason='Unreadable capture receipt',date=path.stat().st_mtime_ns//1000000))
            continue
        if not isinstance(record,dict) or record.get('view')!=path.stem:
            continue
        row=dict(label=path.parent.name,date=path.stat().st_mtime_ns//1000000,
                 samples=record.get('samples'),grey=record.get('grey'),level=record.get('level'),
                 image=record.get('image'),revision=record.get('revision'))
        if file.is_symlink() or not file.is_file() or not isinstance(row['image'],str):
            row.update(state='unverified',reason='Original PNG or checksum missing')
        else:
            raw=file.read_bytes()
            actual=hashlib.sha256(raw).hexdigest()
            if actual!=row['image']:
                row.update(state='changed',reason='Image checksum changed')
            elif (not raw.startswith(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR') or
                  not raw.endswith(b'\0\0\0\0IEND\xaeB\x60\x82')):
                row.update(state='unverified',reason='Expected a PNG capture')
            else:
                name='captures/'+actual+'.png'
                dest=output/name
                require(not dest.parent.is_symlink() and not dest.is_symlink(),'Unexpected link in capture output')
                dest.parent.mkdir(exist_ok=True)
                if not dest.exists():
                    with dest.open('xb') as f:
                        f.write(raw)
                require(sha(dest)==actual,'Staged image checksum changed')
                row['file']=name
                if record.get('pose') is not None and record['pose']!=views[path.stem]:
                    row.update(state='changed',reason='Camera pose changed')
                elif 'dependencies' in record:
                    import sys
                    if local is None:
                        sys.path.insert(0,str(ROOT/'review'))
                        try:
                            import scene_dependencies as provenance
                        finally:
                            sys.path.pop(0)
                        inputs=provenance.Inputs(assets.parent/'src',assets.parent/'materials')
                        local=provenance.Scene(site/'atlas',inputs)
                    state,reason=provenance.compare(local,views[path.stem],record['dependencies'])
                    row.update(state=state,reason=reason,retained=state=='captured' and row['revision']!=revision)
                elif not record.get('pose') or not re.fullmatch(r'external-[0-9a-f]{64}',str(row['revision'])):
                    row.update(state='unverified',reason='Missing original pose or scene metadata digest')
                elif row['revision']!=revision:
                    row.update(state='unverified',reason='Earlier scene metadata differs without local input proof')
                else:
                    row.update(state='unverified',reason='Legacy image and camera match. Local input proof unavailable')
        history.setdefault(path.stem,[]).append(row)
    for frames in history.values():
        frames.sort(key=lambda x:(x['date'],x['label']),reverse=True)
    return history


def review(site,output,scene,survey,views,assets):
    folder=site/'Review'
    pending=folder/'pending.json'
    inventory=read(pending) if pending.is_file() else []
    require(isinstance(inventory,list),'Expected an inventory list')
    history=captures(site,views,output,assets)
    hosts={}
    def related(host):
        key=host.replace('/','__')
        return [v for v in (key,key+'Sill',key+'Return') if v in views]
    for n,row in enumerate(scene['layout']):
        piece,host=row[0],row[5]
        hosts.setdefault(('piece',piece),set()).add(host)
        hosts.setdefault(('placement',str(n)),set()).add(host)
        for level in ('0','1'):
            for material,*_ in scene['pieces'][piece].get(level,[]):
                hosts.setdefault(('material',material),set()).add(host)
    route_tests={}
    for mode in ('render','collision'):
        path=folder/(mode+'.json')
        if path.is_file():
            report=read(path)
            route_tests[mode]=dict(ok=report.get('ok'),issues=report.get('issues',[]))
    rows=[]
    keys=set()
    for raw in inventory:
        require(isinstance(raw,dict) and isinstance(raw.get('kind'),str) and isinstance(raw.get('id'),(str,int)),
                'Invalid inventory record')
        kind,key=raw['kind'],str(raw['id'])
        require((kind,key) not in keys,'Duplicate inventory row '+kind+' '+key)
        keys.add((kind,key))
        links=sorted(hosts.get((kind,key),[]))
        if kind=='view':
            cameras=[key] if key in views else []
        elif kind in ('street','building'):
            cameras=related(key)
        else:
            cameras=sorted({v for host in links for v in related(host)})
        frames=[frame for camera in cameras for frame in history.get(camera,[])]
        accepted=raw.get('accepted') is True
        state='pending'
        if kind=='view' and frames:
            state='captured' if any(f['state']=='captured' for f in frames) else frames[0]['state']
        elif frames:
            state='related'
        row=dict(kind=kind,id=key,cameras=cameras,hosts=links,accepted=accepted,
                 state=state,count=len(frames),activity=max((f['date'] for f in frames),default=0))
        if kind=='placement' and key.isdecimal() and int(key)<len(scene['layout']):
            p=scene['layout'][int(key)]
            row.update(piece=p[0],position=p[1:4])
        if kind=='building':
            house=survey.get('houses',{}).get(key,{})
            row.update(service=house.get('service'),street=house.get('street'))
        rows.append(row)
    details=dict(name=survey.get('name',site.name),rows=rows,captures=history,walk=route_tests,
                 sourceSHA256=survey.get('sourceSHA256'),revision=sha(site/'atlas/city.json'),
                 inventory=sha(pending) if pending.exists() else None)
    path=output/'register.json'
    tmp=path.with_suffix(f'.{os.getpid()}.tmp')
    with tmp.open('x',encoding='utf8') as f:
        json.dump(details,f,ensure_ascii=False,allow_nan=False)
    os.replace(tmp,path)
    return dict(records=len(rows),cameras=len(views),captureRecords=sum(map(len,history.values())),
                markedAccepted=sum(row['accepted'] for row in rows))


def refresh(site,output=None,assets=DEFAULT_ASSETS,**_):
    site=Path(site).resolve()
    dest=Path(output).resolve() if output else site/'viewer'
    require(read(dest/'site.json').get('signature')==signature(site),'Site inputs changed. Stage a fresh viewer.')
    return review(site,dest,read(site/'atlas/city.json'),read(site/'survey/site.json'),read(site/'survey/views.json'),Path(assets).resolve())


def prepare(site,assets=DEFAULT_ASSETS,output=None,copy=False,clay=False):
    site=Path(site).resolve()
    assets=Path(assets).resolve()
    target=Path(output).absolute() if output else site/'viewer'
    require(not target.exists() and not target.is_symlink(),'Choose a fresh viewer output')
    folder=site/'atlas'
    scene=read(folder/'city.json')
    survey=read(site/'survey/site.json')
    views=read(site/'survey/views.json')
    materials=validate(scene,views,folder)
    # Only the selected files can leave the site or shared resource cache.
    files={name:folder/name for name in ('city.json','city0.bin','city1.bin')}
    files['views.json']=site/'survey/views.json'
    for name in ('three.module.min.js','three.core.min.js','OrbitControls.js'):
        files[name]=assets/name
    profiles={}
    if not clay:
        for name in ('RGBELoader.js','sky.hdr'):
            files[name]=assets/name
        table=read(assets/'response.json')
        for material in materials:
            require(material in table,'Missing response profile for '+material)
            profiles[material]=table[material]
            for suffix in ('','_n','_r'):
                filename=material+suffix+'.webp'
                files[filename]=assets/filename
    for path in files.values():
        require(path.is_file() and (path.stat().st_size or path.name=='city1.bin'),'Missing required asset '+str(path))
    info=dict(name=survey.get('name') or survey.get('title') or site.name,
              houses=len(survey.get('houses',[])),paths=len(survey.get('paths',[])),views=len(views),
              placements=len(scene['layout']),profiles=profiles,clay=clay,signature=signature(site))
    target.parent.mkdir(parents=True,exist_ok=True)
    linked=0
    with TemporaryDirectory(dir=target.parent) as temp:
        stage=Path(temp)
        for name,source in files.items():
            if not copy:
                try:
                    (stage/name).symlink_to(os.path.relpath(source.resolve(),target))
                    linked+=1
                    continue
                except (OSError,ValueError):
                    pass
            shutil.copyfile(source,stage/name)
        for name in ('index.html','site.js','register.html','register.js'):
            shutil.copyfile(ROOT/'viewer/standalone'/name,stage/name)
        for name in ('THREE-LICENSE.txt','texture-stream.js'):
            shutil.copyfile(ROOT/'viewer/web'/name,stage/name)
        (stage/'site.json').write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
        totals=review(site,stage,scene,survey,views,assets)
        target.mkdir()
        for file in stage.iterdir():
            file.rename(target/file.name)
    return dict(site=info['name'],output=str(target),views=len(views),materials=len(materials),clay=clay,links=linked,review=totals)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--site',required=True,type=Path)
    cli.add_argument('--assets',type=Path,default=DEFAULT_ASSETS,help='shared atlas of dependencies and textures')
    cli.add_argument('--output',type=Path,help='fresh folder, default SITE/viewer')
    cli.add_argument('--copy',action='store_true',help='copy resources for a portable viewer')
    cli.add_argument('--clay',action='store_true',help='neutral shape study requiring only Three.js and OrbitControls')
    cli.add_argument('--refresh-review',action='store_true',help='update the register in an existing unchanged viewer')
    args=cli.parse_args()
    operation=refresh if args.refresh_review else prepare
    del args.refresh_review
    try:
        print(json.dumps(operation(**vars(args)),indent=2,ensure_ascii=False))
    except (ValueError,OSError,KeyError,TypeError) as error:
        cli.error(str(error))


if __name__=='__main__':
    main()
