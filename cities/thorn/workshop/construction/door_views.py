"""Installed Thorn and Thornmoth door studies, targeting either a leaf or the fanlight bay."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import deck_views
import hip_scene
import pell_views
from fabric import frame
from thorn_lens import digest,render


# Local X along the threshold, negative Y outside. Place the camera relative
# to the chosen installation so the same probe works on all four bearings.
LEAF = 'Leaf'
BAY = 'TmImperialEntry'
VIEWS = [
    ('Armoury',LEAF,'MothArms',([.09,-3.26,1.65],[.12,0,1.51],29)),
    ('Fanlight',BAY,'MothArms',([-.42,-1.72,1.65],[0,-.06,2.53],33)),
    ('Palace',LEAF,'ThornPalace',([.51,-3.35,1.65],[0,0,1.57],28)),
    ('Dres',LEAF,'Riana',([-.64,-2.85,1.5],[0,0,1.32],29)),
    ('Reed',LEAF,'Canal05',([.28,-2.88,1.61],[0,0,1.31],30)),
    ('Pulls from below',LEAF,'MothArms',([.32,-.69,.85],[0,-.077,1.068],41)),
    ('Lower strap',LEAF,'ThornPalace',([-.04,-.78,.83],[.407,-.052,.32],34)),
    ('Upper strap',LEAF,'Riana',([.05,-.79,1.43],[-.421,-.052,1.808],34)),
]


def setting(model,sizes,key,site,pose):
    targets=[r for r in model['layout'] if r[0]==key and r[5]==site]
    if len(targets)!=1:
        raise ValueError(('Expected one installation',key,site))
    target=targets[0]
    if target[6:9]!=[1,1,1]:
        raise ValueError('Changed target scale')
    turn=frame(target[4])
    origin=np.array(target[1:4])
    world=[(origin+turn@v).tolist() for v in pose[:2]]+[pose[2]]
    sun=(turn@[.55,-.84,.41]).tolist()
    # Retain neighbours over the camera's full approach plus a buffer for shade.
    layout=[target]
    for row in model['layout']:
        if row is target:
            continue
        radius=sizes[row[0]]*max(row[6:8])
        if np.max(abs(origin[:2]-row[1:3]))<=16+radius:
            layout.append(row)
    return layout,world,sun


def capture(src,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    model=json.loads((src/'city.json').read_bytes())
    sizes=hip_scene.bounds(src,model)
    # Retain both the pairing driver's fingerprint and the camera driver.
    log=dict(model=digest(src/'city.json'),script=digest(Path(pell_views.__file__)),views={},
             helpers=dict(door_views=digest(Path(__file__)),hip_scene=digest(Path(hip_scene.__file__)),
                          deck_views=digest(Path(deck_views.__file__))))
    with TemporaryDirectory() as tmp:
        path=Path(tmp)
        for level in (0,1):
            binary=f'city{level}.bin'
            (path/binary).symlink_to((src/binary).resolve())
        for title,key,site,local in VIEWS:
            layout,pose,sun=setting(model,sizes,key,site,local)
            row=log['views'][title]=dict(placements=layout,frames=[])
            (path/'city.json').write_text(json.dumps(dict(model,layout=layout)))
            for level in (0,1):
                depth,stats=hip_scene.trace(path,pose,level,width)
                stats['targetPixels']=stats.pop('roofPixels')
                required='quarry' if key==BAY else 'iron'
                if not stats['visible'].get(required):
                    raise ValueError((title,required,'occluded'))
                print(title,level,stats,flush=True)
                pics={}
                for grey,mode in [(True,'grey'),(False,'rgb')]:
                    im,info=render(path,pose,width,level,grey,Path('materials'),4,8.,
                                   sun_direction=sun)
                    if info['missing']:
                        raise ValueError(info['missing'])
                    pics[mode]=np.asarray(im)
                dest=out/f'{title}{level}.npz'
                np.savez(dest,depth=depth,**pics)
                row['frames'].append(dict(**info,**stats,samples=digest(dest)))
    (out/'index.json').write_text(json.dumps(log,allow_nan=False))


def pair(old,new,out):
    for folder in (old,new):
        info=json.loads((folder/'index.json').read_bytes())
        if info['helpers']['door_views']!=digest(Path(__file__)):
            raise ValueError('Camera driver changed')
    pell_views.pair(old,new,out)
    manifest=out/'pell.json'
    data=json.loads(manifest.read_bytes())
    data['helpers']['pell_views']=data['script']
    data['script']=data['helpers'].pop('door_views')
    for name in list(data['images']):
        newname=name.replace('pell-','door-')
        (out/name).replace(out/newname)
        data['images'][newname]=data['images'].pop(name)
    (out/'door.json').write_text(json.dumps(data,sort_keys=True,allow_nan=False)+'\n')
    manifest.unlink()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    ops=parser.add_subparsers(required=True)
    for name,fn,names in [('capture',capture,['src','out']),('pair',pair,['old','new','out'])]:
        op=ops.add_parser(name)
        op.set_defaults(run=fn)
        for key in names:
            op.add_argument(key,type=Path)
    args=vars(parser.parse_args())
    args.pop('run')(**args)
