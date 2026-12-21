"""Compare each repeated window bay with its source master in a prepared site."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

import house
import master_trial as trial
from finish_fit import pack
from thorn_lens import digest, render

FAMILIES=('reed','imperial','dres')
# Facing the street, low along the reveal, and looking out from the back.
EYES={
    'front':([0,-5.2,1.71],[0,.06,1.71],35),
    'raking':([5.6,-1.85,.80],[.34,.08,1.71],29),
    'rear':([-1.75,5.80,2.55],[0,.08,1.71],32),
}


def constructions():
    lib={}
    for family in FAMILIES:
        house.assemble(lib,lambda *args:None,family,3,2,1)
    return {key:lib[key] for key in ('Tm'+family.title()+'Light' for family in FAMILIES)}


def samples(a,b,depth_a,depth_b):
    row=trial.difference(depth_a,depth_b)
    common=np.isfinite(depth_a)&np.isfinite(depth_b)
    def rgb(image):
        return np.asarray(image,dtype='f').reshape(-1,3)[common]
    delta=np.abs(rgb(a)-rgb(b))
    row.update(meanAbsolute=float(delta.mean()),p95Absolute=float(np.percentile(delta,95)))
    return row


def run(out,width=320):
    out.mkdir(parents=True,exist_ok=False)
    atlas=Path('atlas')
    model,streams=pack(atlas)
    meta=json.loads(Path('materials/index.json').read_bytes())
    report=dict(index=digest(atlas/'city.json'),streams=[digest(atlas/f'city{k}.bin') for k in (0,1)],
                script=digest(Path(__file__)),method=digest(Path(trial.__file__)),
                constructor=digest(Path(house.__file__)),pieces={},images={},views=[])
    recipes=constructions()
    step=width*3//4+20
    sheets={grey:Image.new('RGB',(width*3,len(recipes)*len(EYES)*step),'#15272a')
            for grey in (True,False)}
    with TemporaryDirectory() as directory:
        for key,fn in recipes.items():
            rows=[r for r in model['layout'] if r[0]==key]
            if not rows or any(r[6:]!=[1,1,1] for r in rows):
                raise ValueError(('Expected unit placements',key))
            piece=report['pieces'][key]=dict(placements=len(rows))
            for cut in trial.CUTS:
                piece[cut]=trial.generate(Path(directory)/(key+cut),key,fn,meta,
                                          model['pieces'][key],streams,cut)
            print(key,len(rows),[piece[k]['triangles'] for k in trial.CUTS],flush=True)
        for key in recipes:
            for angle,pose in EYES.items():
                top=len(report['views'])*step
                row=dict(key=key,angle=angle,frames={},measurements={})
                report['views'].append(row)
                sun=(.62,.48,.58) if angle=='rear' else (.68,-.53,.49)
                depths={}
                for j,cut in enumerate(trial.CUTS):
                    folder=Path(directory)/(key+cut)
                    depths[cut]=trial.trace(folder,cut,pose,width)
                    for grey,sheet in sheets.items():
                        image,frame=render(folder,pose,width,trial.CUTS[cut][1],grey,Path('materials'),
                                           4,8.,sun_direction=sun)
                        if frame['missing'] or frame['covered']!=np.isfinite(depths[cut]).sum():
                            raise ValueError((key,angle,cut,'coverage or texture'))
                        row['frames'][cut+('Grey' if grey else 'Colour')]=frame
                        ImageDraw.Draw(sheet).text((j*width+5,top+4),f'{key} / {angle} / {cut}')
                        sheet.paste(image,(j*width,top+20))
                for grey,sheet in sheets.items():
                    frames=[sheet.crop((j*width,top+20,(j+1)*width,top+step)) for j in range(3)]
                    row['measurements']['grey' if grey else 'colour']=dict(
                        masterNear=samples(*frames[:2],depths['master'],depths['near']),
                        nearFar=samples(*frames[1:],depths['near'],depths['far']))
                print(key,angle,flush=True)
    for grey,sheet in sheets.items():
        p=out/('bays-grey.jpg' if grey else 'bays-colour.jpg')
        sheet.save(p,quality=93,subsampling=0)
        report['images'][p.name]=digest(p)
    (out/'bays.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('out',type=Path)
    run(cmd.parse_args().out)
