"""Matched low-sun probes of the twelve laid beds at the Grain bridge."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

from hip_scene import bounds,compare_images
from thorn_lens import camera,digest,render,scene_at
from thorn_water import WATER

SUN = (.56,-.82,.19)
MARGIN = 60.
VIEWS = [
    ('West approach',([-10.6,-76.42,1.62],[-3.,-75.8,.05],29)),
    ('East approach',([42.6,-75.6,1.62],[35.,-76.2,.05],29)),
    ('Wheel tracks',([13.,-76.86,.85],[14.8,-76.65,.02],35)),
    ('North gutter',([20.1,-74.9,1.36],[21.27,-73.54,.05],43)),
    ('South gutter',([6.22,-77.1,1.27],[5.2,-78.41,.021],36)),
    ('Bed joints',([15.,-79.,6.3],[16.1,-76.,0.],37)),
]


def corridor(model,sizes):
    beds = [r for r in model['layout'] if r[5]=='Grain bridge' and r[0]=='Causeway']
    if len(beds)!=12:
        raise ValueError('Expected 12 causeways')
    # A local view with both landings and room for the southern shadow casters.
    lo,hi = np.array([-23.,-105.]), np.array([55.,-64.])
    layout = list(beds)
    for row in model['layout']:
        if row in beds:
            continue
        r = sizes[row[0]]*max(row[6:8])
        if np.all(row[1:3]>=lo-r) and np.all(row[1:3]<=hi+r):
            layout.append(row)
    return layout


def trace(path,view,level,width,bed_count=12):
    """Observe only first hits on the selected beds. Include occluders."""
    eye,aim,focal = view
    eye = np.asarray(eye,'f')
    scene,handles,tags,_ = scene_at(path,level,eye,np.asarray(aim,'f'),focal,MARGIN)
    rays = camera(eye,aim,focal,width,width*3//4)
    hit = scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    model = json.loads((path/'city.json').read_bytes())
    batches = [(m,n) for m,_,n in model['pieces']['Causeway'][str(level)] if n]
    counts = {}
    for i,(material,n) in enumerate(batches*bed_count):
        m,data,_,transform = tags[i]
        if m!=material or len(data)*3!=n:
            raise ValueError('Causeway outside the review frustum')
        counts[m] = counts.get(m,0)+int((hit['geomID']==i).sum())
    mask = (hit['geomID']>=0)&(hit['geomID']<len(batches)*bed_count)
    if not mask.any():
        raise ValueError('No visible deck')
    return np.where(mask,hit['tfar'],np.inf),counts


def capture(src,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    model = json.loads((src/'city.json').read_bytes())
    layout = corridor(model,bounds(src,model))
    log = dict(model=digest(src/'city.json'),script=digest(Path(__file__)),layout=layout,views={})
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path/'city.json').write_text(json.dumps(dict(model,layout=layout)))
        for level in (0,1):
            binary = f'city{level}.bin'
            (path/binary).symlink_to((src/binary).resolve())
        for title,pose in VIEWS:
            frames = log['views'][title] = []
            for level in (0,1):
                depth,counts = trace(path,pose,level,width)
                print(title,level,counts,flush=True)
                pics = {}
                for grey,mode in [(True,'grey'),(False,'rgb')]:
                    im,info = render(path,pose,width,level,grey,Path('materials'),4,MARGIN,
                                     sea=WATER,sun_direction=SUN)
                    if info['missing']:
                        raise ValueError(info['missing'])
                    pics[mode] = np.asarray(im)
                dest = out/f'{title}{level}.npz'
                np.savez(dest,depth=depth,**pics)
                frames.append(dict(**info,visible=counts,samples=digest(dest)))
    (out/'index.json').write_text(json.dumps(log,allow_nan=False))


def compare(a,b):
    row = compare_images(a,b)
    common = np.isfinite(a['depth'])&np.isfinite(b['depth'])
    for mode in ('grey','rgb'):
        light = [p[mode].reshape(-1,3)[common] @ [.2126,.7152,.0722] for p in (a,b)]
        row[mode]['meanLuma'] = [float(v.mean()) for v in light]
        row[mode]['rmsContrast'] = [float(v.std()) for v in light]
    return row


def pair(old,new,out):
    a,b = [json.loads((d/'index.json').read_bytes()) for d in (old,new)]
    if a['script']!=b['script'] or a['script']!=digest(Path(__file__)):
        raise ValueError('Capture script changed')
    if a['layout']!=b['layout'] or list(a['views'])!=list(b['views']):
        raise ValueError('Placement or camera change')
    report = dict(script=a['script'],control=a['model'],current=b['model'],beds=a['layout'][:12],
                  views={},images={})
    sheets = {}
    out.mkdir(parents=True,exist_ok=True)
    for i,title in enumerate(a['views']):
        row = report['views'][title] = dict(frames={},differences={})
        pictures = []
        for j,(name,root,log,k) in enumerate([
                ('Prior near',old,a,0),('Current near',new,b,0),
                ('Prior far',old,a,1),('Current far',new,b,1)]):
            frame = row['frames'][name] = log['views'][title][k]
            if frame['level']!=k or any(frame[n]!=a['views'][title][0][n]
                    for n in ('view','sunDirection','renderer','width','height','ambientSamples',
                              'diagnosticSeaLevel','frustumPaddingMetres')):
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
            row['differences'][name] = compare(pictures[m],pictures[n])
    for mode,sheet in sheets.items():
        path = out/f'deck-{mode}.jpg'
        sheet.save(path,quality=92,subsampling=0)
        report['images'][path.name] = digest(path)
    (out/'deck.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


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
