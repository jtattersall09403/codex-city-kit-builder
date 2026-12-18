"""Index interior evidence without editing the exterior ledger or granting passes.

Run from the city workspace after building rooms or rendering a new set of cameras.
python src/room_review.py
python src/room_review.py --source OlderRooms --comparison Shopfloor Review/CompareSales

--source takes a roomset root containing SHELL/Review/LABEL/pass.json.
--comparison takes a shell and a verified correspondence directory. Both repeat.
Only actual captures and matching actual crops are shown in the public register.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
from functools import lru_cache

if __package__:
    from . import dependencies, scene_dependencies as provenance
else:
    import dependencies
    import scene_dependencies as provenance

SRC=Path(__file__).resolve().parent
ROOMS=Path('atlas/rooms')
ARCHIVE=Path('Review/RoomEvidence')
SAFE=re.compile(r'[A-Za-z0-9_-]+')

def load(file):
    return json.loads(file.read_text(encoding='utf8'))

def write(file,data):
    file.parent.mkdir(parents=True,exist_ok=True)
    tmp=file.with_suffix(f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    os.replace(tmp,file)

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

@lru_cache(maxsize=None)
def surface(name):
    return dependencies.surface_input(name,None,{},Path('materials'))

def look(directory,room,clay,raw,renderer=None,*,force=None):
    # This function also runs in Blender. Keep image processing imports local.
    key=[renderer or dependencies.hashit(dependencies.render_bytes(provenance.script_path(SRC,'roomview.py'))),room['operator'],clay,raw]
    if not raw:key.append(sha(provenance.script_path(SRC,'film.py')))
    if not clay:
        common,profiles=dependencies.finish_inputs(provenance.script_path(SRC,'finish.py'),stable=True)
        key.append(common)
        city=load(directory/'atlas/city.json')
        for name in sorted(city['surfaces']):
            key.append((name,profiles.get(name),surface(dependencies.source_name(name,profiles))))
        # Legacy captures lack selected groups. Limit their fallback to this
        # room and its used stock, preserving the previous clean signature.
        if force is None:force=os.getenv('SOIL_FORCE','').strip()
        if force!='clean':
            recipe=dependencies.Soil(SRC)
            coats=[recipe.placement(r,city['pieces'][r[0]],room['shell'],force)[0] for r in city.get('layout',())]
            if any(coats):key.append(sorted(c for c in coats if c))
    return dependencies.key(key)

def revision(directory):
    digest=hashlib.sha256()
    for file in ('city.json','city0.bin','city1.bin'):
        with (directory/'atlas'/file).open('rb') as f:
            for data in iter(lambda:f.read(1<<20),b''):digest.update(data)
    return digest.hexdigest()

def archive(root):
    for file in sorted(root.glob('*/Review/*/pass.json')):
        shell,label=file.parents[2].name,file.parent.name
        if not SAFE.fullmatch(shell) or not SAFE.fullmatch(label):continue
        log=load(file)
        for camera in log['views']:
            if not SAFE.fullmatch(camera):raise ValueError('Unsafe camera name')
            frame=file.with_name(camera+'.png')
            if not frame.is_file():continue
            checksum=sha(frame)
            original=log.get('captures',{}).get(camera,{})
            if original.get('sha256') and original['sha256']!=checksum:
                print('Ignoring changed capture',frame)
                continue
            # Avoid repeating every other view's dependency table in each receipt.
            saved=log
            if 'dependencies' in original:
                saved=dict(log,views=[camera],captures={camera:original})
                saved['graze']={k:v for k,v in log.get('graze',{}).items() if k==camera}
            receipt=dict(label=label,shell=shell,camera=camera,image=checksum,log=saved)
            record=ARCHIVE/'records'/(dependencies.key(receipt)+'.json')
            image=ARCHIVE/'frames'/(checksum+'.png')
            image.parent.mkdir(parents=True,exist_ok=True)
            if not image.exists():shutil.copyfile(frame,image)
            if sha(image)!=checksum:raise ValueError('Corrupt archived render '+str(image))
            if not record.exists():
                receipt['time']=datetime.fromtimestamp(frame.stat().st_mtime,timezone.utc).isoformat()
                write(record,receipt)

def preview(file,checksum):
    from PIL import Image
    rel='previews/'+checksum+'.jpg'
    path=Path('atlas')/rel
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix(f'.{os.getpid()}.tmp')
        with Image.open(file) as img:
            img.thumbnail((720,540))
            img.convert('RGB').save(tmp,'JPEG',quality=88)
        os.replace(tmp,path)
    return rel

def classify(record,room,pose,geometry,looks):
    log=record['log']
    entry=log.get('captures',{}).get(record['camera'],{})
    if not geometry:return 'unverified','Room files do not match the room index'
    if entry.get('pose') and entry['pose']!=pose:return 'stale','Camera changed'
    if 'dependencies' in entry:
        if entry.get('sha256')!=record['image']:return 'unverified','Original image proof missing'
        if 'scene' not in looks:
            shared=looks['shared']
            if 'inputs' not in shared:shared['inputs']=provenance.Inputs(SRC,Path('materials'))
            looks['scene']=provenance.Scene(ROOMS/room['shell']/'atlas',shared['inputs'],room)
        state,reason=provenance.compare(looks['scene'],pose,entry['dependencies'])
        return ('stale' if state=='changed' else state),reason
    if log.get('revision') and log['revision']!=room['revision']:return 'stale','Room assembly digest changed'
    for field in ('lights','exposure'):
        if field in log and log[field]!=room[field]:return 'stale','Room lighting changed'
    if not (log.get('revision') and entry.get('pose') and entry.get('sha256') and log.get('look') and 'lights' in log and 'exposure' in log):
        return 'unverified','Original pose, checksum or lighting and material inputs incomplete'
    try:amount=dependencies.soil_strength(log)
    except ValueError:return 'unverified','Invalid soil strength'
    if amount!=1:return 'unverified','Nondefault soil requires a camera receipt'
    force=(log.get('soil') or {}).get('force') or ''
    mode=(log['clay'],log['raw'],force)
    if mode not in looks:looks[mode]=look(ROOMS/room['shell'],room,*mode[:2],force=force)
    if log['look']!=looks[mode]:
        script=dependencies.hashit(dependencies.render_bytes(provenance.script_path(SRC,'roomview.py')))
        old=provenance.prior_renderer(script,dict(inspection=log.get('graze',{}).get(record['camera'],{})))
        if not old:return 'stale','Materials or renderer changed'
        key=(*mode,old)
        if key not in looks:looks[key]=look(ROOMS/room['shell'],room,*mode[:2],renderer=old,force=force)
        if log['look']!=looks[key]:return 'stale','Materials or renderer changed'
    return 'captured','Room, camera, lighting, materials and image match'

def records():
    for file in sorted((ARCHIVE/'records').glob('*.json')):
        r=load(file)
        if dependencies.key({k:v for k,v in r.items() if k!='time'})!=file.stem:
            raise ValueError('Corrupt room receipt '+str(file))
        frame=ARCHIVE/'frames'/(r['image']+'.png')
        if not frame.is_file() or sha(frame)!=r['image']:
            raise ValueError('Missing or corrupt room render '+str(frame))
        r['preview']=preview(frame,r['image'])
        yield r

def shorten(record,room,pose,geometry,looks):
    status,reason=classify(record,room,pose,geometry,looks)
    log=record['log']
    settings=dict(spp=log['spp'],resolution=log['width'],textureLimit=log.get('textureLimit'),clay=log.get('clay',False),
                  graze=log.get('graze',{}).get(record['camera'],{}).get('side'),raw=log.get('raw'))
    if log.get('soil'):settings['soil']=log['soil']
    retained=status=='captured' and log.get('revision')!=room['revision']
    return dict(status=status,retained=retained,reason=reason,label=record['label'],captureTime=record['time'],settings=settings,
                image=record['image'],preview=record['preview'],revision=log.get('revision'))

def save_comparison(shell,directory,by_image):
    import correspondence
    result=correspondence.verify(directory)
    if not SAFE.fullmatch(shell) or shell not in by_image:raise ValueError('No archived captures for '+shell)
    tiles={}
    for name in correspondence.CELLS:
        cell=result['cells'][name]
        tile={k:cell[k] for k in ('status','feature','note','defects','measurements')}
        if cell['status']!='unavailable':
            source=cell['source']['sha256']
            cameras=by_image[shell].get(source,[])
            if len(cameras)>1:cameras=[c for c in cameras if c==Path(cell['image']).stem]
            if len(cameras)!=1:raise ValueError(name+' needs one archived camera from '+shell+' with matching SHA-256')
            tile.update(image=source,camera=next(iter(cameras)),bounds=cell['actualBox'])
            # Regenerate from archived render pixels. Never copy a supplied reference tile to the viewer.
            from PIL import Image
            from io import BytesIO
            with Image.open(ARCHIVE/'frames'/(source+'.png')) as frame:
                crop=frame.convert('RGB').crop(tile['bounds'])
                buf=BytesIO()
                crop.save(buf,format='PNG')
            checksum=hashlib.sha256(buf.getvalue()).hexdigest()
            if checksum!=cell['actualTile']['sha256']:raise ValueError('Incorrect crop pixels for '+name)
            path=ARCHIVE/'tiles'/(checksum+'.png')
            path.parent.mkdir(parents=True,exist_ok=True)
            if not path.exists():path.write_bytes(buf.getvalue())
            tile['sha256']=checksum
        tiles[name]=tile
    record=dict(shell=shell,study=result['study']['sha256'],manifest=sha(directory/'manifest.json'),
                label=directory.name,tiles=tiles)
    path=ARCHIVE/'comparisons'/(dependencies.key(record)+'.json')
    if not path.exists():write(path,record)

def comparisons():
    output=defaultdict(list)
    for p in sorted((ARCHIVE/'comparisons').glob('*.json')):
        record=load(p)
        if dependencies.key(record)!=p.stem:raise ValueError('Corrupt comparison receipt '+str(p))
        for tile in record['tiles'].values():
            if 'sha256' not in tile:continue
            checksum=tile['sha256']
            file=ARCHIVE/'tiles'/(checksum+'.png')
            if sha(file)!=checksum:raise ValueError('Corrupt room crop '+str(file))
            rel='room-tiles/'+file.name
            dest=Path('atlas')/rel
            dest.parent.mkdir(exist_ok=True)
            if not dest.exists() or sha(dest)!=checksum:shutil.copyfile(file,dest)
            tile['path']=rel
        output[record['shell']].append(record)
    return output

def eligible(event,item):
    import scrutiny
    if not scrutiny.sufficient(event):return False
    if not any(f['status']=='captured' and f['image']==event['image'] and f['label']==event['label']
               and f['settings']['textureLimit']==0 for row in item['views'] if row['view']==event['view'] for f in row['frames']):
        return False
    matches=next((c for c in item['comparisons'] if c['manifest']==event.get('manifest')),None)
    if not matches:return False
    if event['proof']['reference']!=matches['study'] or event['proof']['comparison']!=matches['manifest']:return False
    tiles=matches['tiles'].values()
    return (any(t.get('image')==event['image'] for t in tiles)
            and all(t['current'] and t['status']=='matched' and not t['defects'] and t.get('textureLimit')==0 for t in tiles))

def decisions(items,notes):
    import scrutiny
    views={v['view']:(item,v) for item in items.values() for v in item['views']}
    log=ARCHIVE/'reviews.jsonl'
    if notes:
        event=load(notes)
        if event.get('view') not in views:raise ValueError('Use a current Room/Shell/Camera key')
        item,row=views[event['view']]
        if event.get('decision') not in ('pass','inspected','rework'):raise ValueError('Invalid decision')
        if any(not isinstance(event.get(k),str) or not event[k].strip() for k in ('reviewer','findings')):
            raise ValueError('Reviewer and findings required')
        if not isinstance(event.get('open'),list):raise ValueError('Supply open issues as a list')
        if not all(isinstance(event.get(k,{}),dict) for k in ('grid','checks','evidence')):raise ValueError('Expected review dictionaries')
        frame=next((f for f in row['frames'] if f['image']==event.get('image') and f['label']==event.get('label')),None)
        if not frame:raise ValueError('Supply the exact archived image SHA-256 and pass label')
        event.update(revision=frame['revision'],path='RoomEvidence/frames/'+frame['image']+'.png',
                     loggedUTC=datetime.now(timezone.utc).isoformat())
        event['proof']={key:sha(Path(path)) for key,path in event.get('evidence',{}).items()}
        if event['decision']=='pass':
            event['manifest']=event['proof'].get('comparison')
            if frame['status']!='captured' or not eligible(event,item):raise ValueError('Current camera, comparison and full proof required')
        log.parent.mkdir(exist_ok=True,parents=True)
        with log.open('a',encoding='utf8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
    entries=defaultdict(list)
    if log.exists():
        for line in log.read_text(encoding='utf8').splitlines():
            e=json.loads(line)
            entries[e['view']].append(e)
    for key,events in entries.items():
        if key not in views:continue
        item,row=views[key]
        history=[scrutiny.observation(e,False) for e in events]
        for h in history:
            if any(frame['image']==h['image'] for frame in row['frames']):
                h['preview']='previews/'+h['image']+'.jpg'
        last=events[-1]
        row.update(history=history,inspections=len(events),reviewTime=last['loggedUTC'],priorGrid=history[-1]['cells'],
                   retests=sum(bool(e.get('retest')) for e in events),issues=last['open'],
                   bestGrid=max(h['cells'] for h in history),bestChecks=max(len(h['checks']) for h in history))
        if (row['status']=='captured' and last['image']==row['image'] and last['revision']==row['revision']
                and last['label']==row['label']):
            row.update(grid=history[-1]['cells'],checks=len(history[-1]['checks']),
                       status='pass' if eligible(last,item) else 'rework' if last['open'] else 'inspected')

def report(sources=(),matches=(),notes=None):
    surface.cache_clear()
    brief=load(Path('survey/interiors.json'))
    index=load(ROOMS/'index.json') if (ROOMS/'index.json').is_file() else {}
    rooms={}
    for room in index.values():
        if room['brief'] in rooms or brief['loadDestinations'].get(room['brief'])!=room['slot']:
            raise ValueError('Ambiguous or incorrect room destination '+room['brief'])
        rooms[room['brief']]=room
    for root in [ROOMS,*sources]:archive(root)
    captures=defaultdict(list)
    by_image=defaultdict(lambda:defaultdict(set))
    for record in records():
        shell=record['shell']
        captures[shell,record['camera']].append(record)
        by_image[shell][record['image']].add(record['camera'])
    for shell,path in matches:save_comparison(shell,Path(path),by_image)
    studies=comparisons()
    items={}
    shared={}
    rendered=tiles=missing=unavailable=active_tiles=0
    for destination,slot in brief['loadDestinations'].items():
        plan=brief['briefs'][destination]
        room=rooms.get(destination)
        item=items['Interior/'+destination]=dict(subject=destination,kind='interior',views=[],
                programme=dict(slot=slot,**{k:plan[k] for k in ('use','zonesByLevel','construction','test') if k in plan}))
        if not room:continue
        shell=room['shell']
        if not SAFE.fullmatch(shell):raise ValueError('Unsafe shell name')
        item.update(shell=shell,room=room['name'],comparisons=studies[shell])
        geometry=revision(ROOMS/shell)==room['revision']
        looks={'shared':shared}
        for camera,pose in room['views'].items():
            history=sorted((shorten(r,room,pose,geometry,looks) for r in captures[shell,camera]),key=lambda h:h['captureTime'])
            row=dict(view='Room/'+shell+'/'+camera,camera=camera,pose=pose,grid=0,priorGrid=0,checks=0,inspections=0,
                     retests=0,renders=len(history),status='unseen',frames=history)
            if history:
                latest=next((h for h in reversed(history) if h['status']=='captured'),history[-1])
                row.update(latest,lastAttempt=shell+' / '+latest['label']+' / '+camera)
                rendered+=1
            item['views'].append(row)
        frames={(v['camera'],h['image']):h for v in item['views'] for h in v['frames']}
        for study in studies[shell]:
            for tile in study['tiles'].values():
                frame=frames.get((tile.get('camera'),tile.get('image')))
                tile['current']=bool(frame and frame['status']=='captured')
                if frame:tile['textureLimit']=frame['settings']['textureLimit']
                tiles+=tile['status']=='matched'
                active_tiles+=tile['status']=='matched' and tile['current']
                missing+=tile['status']=='missing'
                unavailable+=tile['status']=='unavailable'
    # Gallery entries are optional. Only expose a deep link after publication.
    gallery=Path('atlas/stills/catalogue.json')
    if gallery.is_file() and Path('atlas/stills.html').is_file():
        keys={g['id']:g['key'] for g in load(gallery) if g['kind']!='study' and g['lane']=='City'
              and (gallery.parent/(g['id']+'.jpg')).is_file()}
        for item in items.values():
            for row in item['views']:
                for h in row['frames']:
                    key=keys.get(h['image'][:24])
                    if key:h['gallery']=key
            for study in item.get('comparisons',[]):
                for tile in study['tiles'].values():
                    key=keys.get(tile.get('image','')[:24])
                    if key:tile['gallery']=key
    decisions(items,notes)
    rows=[row for item in items.values() for row in item['views']]
    states=Counter(row['status'] for row in rows)
    for item in items.values():
        item['approved']=bool(item['views']) and all(v['status']=='pass' for v in item['views'])
    totals=dict(inspections=sum(v['inspections'] for v in rows),approved=sum(item['approved'] for item in items.values()),
                destinations=len(items),built=len(rooms),planned=len(items)-len(rooms),views=sum(states.values()),
                rendered=rendered,retained=sum(bool(v.get('retained')) for v in rows),states=dict(states),currentMatches=active_tiles,matched=tiles,missing=missing,unavailable=unavailable)
    write(Path('atlas/room-reviews.json'),dict(schema=1,totals=totals,items=items))
    return totals

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source',type=Path,action='append',default=[])
    cli.add_argument('--comparison',nargs=2,action='append',metavar=('SHELL','DIRECTORY'),default=[])
    cli.add_argument('--record',type=Path,metavar='NOTES.json')
    args=cli.parse_args()
    print(report(args.source,args.comparison,args.record))
