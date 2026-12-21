"""Look back toward four load doors from just behind the arrival marks.

Run from the staged Thorn site. Uses workshop ambient light and packed
geometry for both cuts, including the original shell as an occluder.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

import deck_views
import hip_scene
import roomkit
from fabric import frame
from thorn_lens import digest,render

ROOMS=['HomeThorn_MothArms','HomeThorn_ThornPalace','HomeThorn_Canal05','QueenCabin']


def setup(record,model):
    leaf,=[r for r in model['layout'] if r[0]=='Leaf']
    if record['door']!='Leaf' or leaf[1:5]!=record['transform']:
        raise ValueError('Check interior entry transform')
    rotation=frame(leaf[4])
    start=np.array(record['arrival'][:3])
    if (rotation.T@(start-leaf[1:4]))[1]>=0:
        raise ValueError('Arrival behind door')
    eye=start+rotation@[.23,-.86,1.62]
    aim=np.array(leaf[1:4])+rotation@[0,-.036,1.24]
    return [leaf]+[r for r in model['layout'] if r is not leaf],[eye.tolist(),aim.tolist(),19.]


def capture(rooms,out,width=320):
    out.mkdir(exist_ok=True,parents=True)
    height=width*3//4
    sheet=Image.new('RGB',(4*width,len(ROOMS)*(height+22)),'#15272a')
    draw=ImageDraw.Draw(sheet)
    report=dict(script=digest(Path(__file__)),rooms={},images={},
                helpers={m.__name__:digest(Path(m.__file__)) for m in (deck_views,hip_scene,roomkit)})
    for i,name in enumerate(ROOMS):
        src=rooms/name/'atlas'
        room=src.parent/'room.json'
        record=roomkit.read(room)
        model=roomkit.read(src/'city.json')
        layout,view=setup(record,model)
        if not any(mat=='bronze' and n for mat,_,n in model['pieces']['Leaf']['1']):
            raise ValueError(('Missing distant bronze',name))
        row=report['rooms'][name]=dict(record=digest(room),slot=record['slot'],
            atlas=[digest(src/t) for t in ('city.json','city0.bin','city1.bin')],
            door=layout[0],arrival=record['arrival'],frames={})
        with TemporaryDirectory() as td:
            tmp=Path(td)
            # hip_scene.trace masks the first instance in the supplied layout.
            # Move the leaf to the front while retaining every placement.
            (tmp/'city.json').write_text(json.dumps(dict(model,layout=layout)))
            frames=[]
            for level,cut in enumerate(('near','far')):
                binary=f'city{level}.bin'
                (tmp/binary).symlink_to((src/binary).resolve())
                depth,stats=hip_scene.trace(tmp,view,level,width)
                stats['leafPixels']=stats.pop('roofPixels')
                if not stats['visible'].get('bronze'):
                    raise ValueError((name,cut,'Hardware occluded'))
                print(name,cut,stats,flush=True)
                frame_data=row['frames'][cut]=dict(**stats)
                pics=dict(depth=depth)
                for grey,mode in ((False,'rgb'),(True,'grey')):
                    im,info=render(tmp,view,width,level,grey,Path('materials'),4,8.)
                    if info['missing']:
                        raise ValueError(info['missing'])
                    frame_data[mode]=info
                    pics[mode]=np.asarray(im)
                    x,y=(2*int(grey)+level)*width,i*(height+22)
                    draw.text((x+5,y+4),name.removeprefix('HomeThorn_')+' / '+cut+' '+mode)
                    sheet.paste(im,(x,y+22))
                frames.append(pics)
            row['difference']=deck_views.compare(*frames)
    photo=out/'inside.jpg'
    sheet.save(photo,quality=94,subsampling=0)
    report['images'][photo.name]=digest(photo)
    (out/'inside.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('rooms',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    capture(args.rooms,args.output)
