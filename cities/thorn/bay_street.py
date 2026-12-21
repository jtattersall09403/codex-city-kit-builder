"""Use the mark trial's neighbourhood and keep the same sun through each switch."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

from bay_master import samples
from mark_trial import subset
from thorn_lens import digest,render,camera,scene_at


# Site, station on that site, camera in local bay coordinates.
STATIONS=[
    ('WestForge','Reed',(1.03,-.85,2.64),(1.47,0,2.897),51),
    ('WestForge','Reed',(2.31,-5.05,1.61),(.52,0,2.72),30),
    ('MothBarracks','Imperial',(1.78,-.93,1.52),(1.04,-.12,1.24),49),
    ('MothBarracks','Imperial',(3.5,-3.41,1.66),(.11,0,1.82),32),
    ('Vicecanons','Imperial',(-1.1,-4.1,1.62),(0,0,1.78),33),
    ('Riana','Dres',(.34,-1.1,1.39),(.85,-.12,1.24),55),
    ('Riana','Dres',(-3.4,-2.83,1.63),(0,0,1.75),30),
]


def survey(folder,level,pose,width):
    eye,aim,focal=pose
    eye=np.asarray(eye,'f')
    scene,objects,tags,_=scene_at(folder,level,eye,np.asarray(aim,'f'),focal,8.)
    rays=camera(eye,aim,focal,width,width*3//4)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    # Mark_trial puts the subject first. Attribute each first hit to its
    # actual batch, separating the neighbours and the thatch.
    model=json.loads((folder/'city.json').read_bytes())
    key=model['layout'][0][0]
    batches=[m for m,_,n in model['pieces'][key][str(level)] if n]
    if batches!=[t[0] for t in tags[:len(batches)]]:
        raise ValueError('Bay missing from camera')
    ids=hits['geomID']
    seen={m:int((ids==i).sum()) for i,m in enumerate(batches)}
    if not sum(seen.values()):
        raise ValueError(('Occluded bay',pose))
    rush=np.isin(ids,[i for i,t in enumerate(tags) if t[0]=='rush'])
    return np.where(ids>=0,hits['tfar'],np.inf),dict(subject=seen,rushPixels=int(rush.sum()),
        rushFaces=len(set(zip(ids[rush],hits['primID'][rush]))))


def run(old,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    worlds=[(s,json.loads((s/'city.json').read_bytes())) for s in (old,Path('atlas'))]
    step=width*3//4+22
    sheet=Image.new('RGB',(width*4,len(STATIONS)*step),'#162327')
    pen=ImageDraw.Draw(sheet)
    report=dict(script=digest(Path(__file__)),views=[])
    for i,(site,family,eye,aim,focal) in enumerate(STATIONS):
        key='Tm'+family+'Light'
        frames=[]
        depths=[]
        row=dict(site=site,key=key,frames={},differences={})
        for source,(src,model) in enumerate(worlds):
            subject=next(r for r in model['layout'] if r[0]==key and r[5]==site)
            row['placement']=subject
            front=dict(model,layout=[subject]+[r for r in model['layout'] if r is not subject])
            with TemporaryDirectory() as tmp:
                path=Path(tmp)
                pose,sun=subset(src,path,front,key,eye,aim,focal)
                for level in (0,1):
                    label=('prior','current')[source]+' '+('near','far')[level]
                    depth,metrics=survey(path,level,pose,width)
                    image,info=render(path,pose,width,level,False,Path('materials'),4,8.,sun_direction=sun)
                    if info['missing'] or info['covered']!=int(np.isfinite(depth).sum()):
                        raise ValueError('Material or depth failure')
                    row['frames'][label]=dict(**metrics,**info)
                    frames.append(image)
                    depths.append(depth)
        for a,b,name in [(0,2,'nearEdit'),(1,3,'farEdit'),(0,1,'priorSwitch'),(2,3,'currentSwitch')]:
            row['differences'][name]=samples(frames[a],frames[b],depths[a],depths[b])
        for j,k in enumerate((0,2,1,3)):
            pen.text((j*width+6,i*step+4),site+' / '+list(row['frames'])[k])
            sheet.paste(frames[k],(j*width,i*step+22))
        print(site,eye,row['differences']['nearEdit'],flush=True)
        report['views'].append(row)
    sheet.save(out/'installed.jpg',quality=94,subsampling=0)
    report['image']=digest(out/'installed.jpg')
    (out/'installed.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('old',type=Path)
    cmd.add_argument('out',type=Path)
    args=cmd.parse_args()
    run(args.old,args.out)
