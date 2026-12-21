"""Matched views of the two Thornmoth drill posts and the arms issue jamb."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

import deck_views
import hip_scene
from thorn_lens import digest,render

PELL = 'MothPell'
ISSUE = 'TmMothArmsJamb'
# Target index in order of increasing northing, camera, aim and focal length.
VIEWS = [
    ('Practice line',PELL,0,([-155.75,-60.25,1.65],[-152.54,-60.6,1.15],32)),
    ('Low rim',PELL,1,([-153.69,-59.46,.92],[-152.8,-60.03,1.31],39)),
    ('Ties from above',PELL,0,([-153.49,-62.13,2.64],[-152.65,-61.56,1.46],37)),
    ('Issue approach',ISSUE,0,([-156.09,-71.64,1.65],[-156.49,-74.68,1.61],33)),
    ('Upper pins',ISSUE,0,([-157.69,-73.79,1.34],[-157.24,-74.54,1.82],39)),
    ('Lower pins',ISSUE,0,([-156.77,-73.93,2.03],[-157.25,-74.55,1.49],33)),
]
SUN = {PELL:(-.83,.41,.31),ISSUE:(.63,.84,.34)}


def yard(model,sizes,key,index):
    subjects = sorted((r for r in model['layout'] if r[0]==key),key=lambda r:r[2])
    if len(subjects)!={PELL:2,ISSUE:1}[key]:
        raise ValueError('Unexpected installation count')
    target = subjects[index]
    # Keep the full yard, battlements and adjacent shadow casters.
    layout = [target]
    for row in model['layout']:
        if row is target:
            continue
        r = sizes[row[0]]*max(row[6:8])
        if abs(row[1]+166)<=28+r and abs(row[2]+66)<=28+r:
            layout.append(row)
    return layout


def capture(src,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    model = json.loads((src/'city.json').read_bytes())
    sizes = hip_scene.bounds(src,model)
    log = dict(model=digest(src/'city.json'),script=digest(Path(__file__)),views={},
               helpers={m.__name__:digest(Path(m.__file__)) for m in (hip_scene,deck_views)})
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        for level in (0,1):
            binary = f'city{level}.bin'
            (path/binary).symlink_to((src/binary).resolve())
        for title,key,index,pose in VIEWS:
            layout = yard(model,sizes,key,index)
            row = log['views'][title] = dict(placements=layout,frames=[])
            (path/'city.json').write_text(json.dumps(dict(model,layout=layout)))
            for level in (0,1):
                depth,stats = hip_scene.trace(path,pose,level,width)
                stats['targetPixels'] = stats.pop('roofPixels')
                if not stats['visible'].get('bronze') or not stats['visible'].get('iron'):
                    raise ValueError((title,'Shield occluded'))
                print(title,level,stats,flush=True)
                pics = {}
                for grey,mode in [(True,'grey'),(False,'rgb')]:
                    im,info = render(path,pose,width,level,grey,Path('materials'),4,8.,
                                     sun_direction=SUN[key])
                    if info['missing']:
                        raise ValueError(info['missing'])
                    pics[mode] = np.asarray(im)
                dest = out/f'{title}{level}.npz'
                np.savez(dest,depth=depth,**pics)
                row['frames'].append(dict(**info,**stats,samples=digest(dest)))
    (out/'index.json').write_text(json.dumps(log,allow_nan=False))


def pair(old,new,out):
    a,b = [json.loads((d/'index.json').read_bytes()) for d in (old,new)]
    if a['helpers']!=b['helpers'] or a['script']!=b['script'] or a['script']!=digest(Path(__file__)):
        raise ValueError('Capture script changed')
    report = dict(helpers=a['helpers'],script=a['script'],control=a['model'],current=b['model'],views={},images={})
    if list(a['views'])!=list(b['views']):
        raise ValueError('Camera list changed')
    sheets = {}
    out.mkdir(parents=True,exist_ok=True)
    for i,title in enumerate(a['views']):
        prior,now = a['views'][title],b['views'][title]
        if prior['placements']!=now['placements']:
            raise ValueError('Placement change')
        row = report['views'][title] = dict(target=prior['placements'][0],
                                            frames={},differences={})
        pictures = []
        for j,(name,root,log,k) in enumerate([
                ('Prior near',old,prior,0),('Current near',new,now,0),
                ('Prior far',old,prior,1),('Current far',new,now,1)]):
            frame = row['frames'][name] = log['frames'][k]
            if frame['level']!=k or any(frame[n]!=prior['frames'][0][n]
                    for n in ('view','sunDirection','renderer','width','height','ambientSamples')):
                raise ValueError('Camera or renderer changed')
            path = root/f'{title}{k}.npz'
            if digest(path)!=frame['samples']:
                raise ValueError('Sample file changed')
            with np.load(path) as data:
                pic = dict(data)
            pictures.append(pic)
            w,h = frame['width'],frame['height']
            for mode in ('grey','rgb'):
                if mode not in sheets:
                    sheets[mode] = Image.new('RGB',(4*w,len(a['views'])*(h+22)),'#172624')
                sheet = sheets[mode]
                ImageDraw.Draw(sheet).text((j*w+6,i*(h+22)+4),title+' / '+name)
                sheet.paste(Image.fromarray(pic[mode]),(j*w,i*(h+22)+22))
        for m,n,name in [(0,1,'nearEdit'),(2,3,'farEdit'),(0,2,'priorSwitch'),(1,3,'currentSwitch')]:
            row['differences'][name] = deck_views.compare(pictures[m],pictures[n])
    for mode,sheet in sheets.items():
        path = out/f'pell-{mode}.jpg'
        sheet.save(path,quality=92,subsampling=0)
        report['images'][path.name] = digest(path)
    (out/'pell.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    ops = parser.add_subparsers(required=True)
    for name,fn,names in [('capture',capture,['src','out']),('pair',pair,['old','new','out'])]:
        op = ops.add_parser(name)
        op.set_defaults(run=fn)
        for key in names:
            op.add_argument(key,type=Path)
    args = vars(parser.parse_args())
    args.pop('run')(**args)
