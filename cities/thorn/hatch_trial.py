"""Inspect return sightlines and ladder collision inside the two decoded cargo holds."""
import argparse
from copy import copy
import json
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from bay_change import exports
from grille_trial import digest
import mesh_audit
import mesh_lens
import packcheck

HOLDS=('QueenHold','PacketHold')


def poses(record):
    x,y,h,_=record['transform']
    a,b,_,_=record['arrival']
    side=np.sign(y-b)
    if not side:
        raise ValueError('Need a sightline from the arrival to the hatch')
    return {
        'Approach':([a,b-side*.66,1.14],[x,y+side*.35,1.03],20),
        'Foot':([a-.52,b,.54],[x,y+side*.59,1.38],18),
        'Head':([a+.48,b,1.67],[x,y+side*.39,.52],19)
    }


def partition(site):
    parts={}
    for idx,ref in site.refs.items():
        view=copy(site)
        view.refs={idx:ref}
        kind=ref['type']
        if kind in parts:
            raise ValueError('Expected one shell and one hatch')
        parts[kind]=view
    if parts.keys()!={'STAT','DOOR'}:
        raise ValueError('Missing return')
    return parts


def sight(site,record):
    """Count first hits on the actual cover from three eye heights at the arrival."""
    x,y,h,_=record['transform']
    a,b,z,_=record['arrival']
    u,v=np.meshgrid(np.linspace(-.30,.30,31),np.linspace(-.24,.24,25))
    targets=np.stack([x+u,y+v,h+0*u],axis=-1).reshape(-1,3)
    result=dict(samples=len(targets),streams={})
    views=partition(site)
    for mode in ('render','collision'):
        parts={k:mesh_audit.placed(v,mode) for k,v in views.items()}
        rows=result['streams'][mode]=[]
        for height in (1.20,1.50,1.67):
            eye=np.array([a,b,z+height],'f')
            rays=np.ascontiguousarray(mesh_lens.unit(targets-eye),'f')
            d={k:mesh_lens.shoot(t,eye,rays)[1] for k,t in parts.items()}
            seen=d['DOOR']<d['STAT']
            mid=len(targets)//2
            rows.append(dict(eye=eye.tolist(),first=int(seen.sum()),centre=bool(seen[mid]),
                             centreMetres=float(d['DOOR'][mid])))
    return result


def compare(old,new,data,out):
    out.mkdir(parents=True,exist_ok=True)
    report=dict(script=digest(Path(__file__)),exports=exports([old,new]),rooms={})
    changes=report['exports']['changed']
    if set(changes)!={f'{key}/Data/meshes/Argonia/Gideon/ARGGid{key}.nif' for key in HOLDS}:
        raise ValueError(('Unexpected changes',list(changes)))
    w,h=mesh_lens.W,mesh_lens.H
    sheet=Image.new('RGB',(w*5,(h+22)*6),'#13232a')
    pen=ImageDraw.Draw(sheet)
    for i,key in enumerate(HOLDS):
        # Previous export atlas links may have been rebound during rebuild.
        # Read the room programme from this build. Check placement equality
        # and compare the actual streams in both NIF directories.
        dirs=[root/key for root in (old,new)]
        sites=[packcheck.Site(p) for p in dirs]
        record=json.loads(((dirs[1]/'atlas').resolve().parent/'room.json').read_bytes())
        if digest(dirs[0]/'survey/placements.json')!=digest(dirs[1]/'survey/placements.json'):
            raise ValueError('Placement change')
        if not np.array_equal(*[mesh_audit.placed(s,'render') for s in sites]):
            raise ValueError('Visible stock changed')
        r=report['rooms'][key]=dict(slot=record['slot'],interaction=record.get('interaction'),
            programme=digest((dirs[1]/'atlas').resolve().parent/'room.json'),
            bytes=[(s.root/('ARGGid'+key+'.nif')).stat().st_size for s in sites],
            collision=[len(mesh_audit.placed(s,'collision')) for s in sites],
            returnSight=[sight(s,record) for s in sites],views={})
        for j,(title,pose) in enumerate(poses(record).items()):
            tiles,receipts=zip(*(mesh_lens.render(s,pose,data/'textures/Argonia/Gideon') for s in sites))
            r['views'][title]=receipts
            for k,(frame,label) in enumerate([(tiles[1][0],'Diffuse'),(tiles[1][1],'Grey'),
                    (tiles[0][2],'Prior solid'),(tiles[1][2],'New solid'),(tiles[1][3],'New error')]):
                x,y=k*w,(3*i+j)*(h+22)
                pen.text((x+5,y+4),key+' / '+title+' / '+label)
                sheet.paste(Image.fromarray(frame.reshape(h,w,3)),(x,y+22))
    photo=out/'hatch.jpg'
    sheet.save(photo,quality=92,subsampling=0)
    report['image']=digest(photo)
    (out/'hatch.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    for arg in ('old','new','data','out'):
        cli.add_argument(arg,type=Path)
    compare(**vars(cli.parse_args()))
