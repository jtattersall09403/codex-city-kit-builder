"""Independent packed wall, eave and entry study.

From work/Thorn, run python src/thorn_study.py --output Review/ShellStudy
--scales ../../kits/materials/scales.json. Keep the whole directory locally.
The two compact artefacts for the review archive are the sheet and receipt.
"""
import argparse
import json
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

import house
import roomkit
import thorn_lens as lens

EXAMPLES = [('dres',3,2,1), ('reed',3,2,1), ('temple',3,2,2),
            ('palace',5,3,2), ('imperial',3,2,2)]


def counts(model, folder):
    parts = {}
    for name,info in model['pieces'].items():
        entry = parts[name] = dict(hulls=len(info['hulls']), sockets=info['sockets'])
        for level in (0,1):
            buf = np.memmap(folder/f'city{level}.bin',dtype='<f4',mode='r').reshape(-1,8)
            data = np.concatenate([buf[start//32:start//32+n]
                                   for mat,start,n in info[str(level)]])
            if not np.isfinite(data).all() or len(data)%3:
                raise ValueError((name,'invalid packed vertices'))
            uv = data[:,6:].reshape(-1,3,2).astype(float)
            a,b = uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
            flat = np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1e-13
            entry[str(level)] = dict(triangles=len(uv),uvFlat=int(flat.sum()),
                                     boundsM=np.round([data[:,:3].min(0),data[:,:3].max(0)],5).tolist(),
                                     batches=len(info[str(level)]))
    return parts


def run(folder,scales,width):
    folder.mkdir(parents=True,exist_ok=False)
    os.environ['KIT_PROFILE']='game'
    lib,rows,views = {},[],{}
    for i,(style,w,d,n) in enumerate(EXAMPLES):
        x=i*60
        def put(k,u,v,z,a):
            rows.append([k,x+u,v,z,a,style,1,1,1])
        house.assemble(lib,put,style,w,d,n)
        views[style] = [[x+w*4.4,-7*w-2,5*n+.5],[x,0,2*n+1.14],38]
    (folder/'views.json').write_text(json.dumps(views,indent=2))
    model,total = roomkit.bake(folder,lib,rows,json.loads(scales.read_text()),interior=False)
    atlas=folder/'atlas'
    target=folder/'shells.jpg'
    h=width*3//4
    sheet=Image.new('RGB',(3*width,(h+22)*len(EXAMPLES)),(24,32,36))
    draw=ImageDraw.Draw(sheet)
    report=dict(cases=EXAMPLES,layoutTriangles=total,parts=counts(model,atlas),images={},
                scales=lens.digest(scales),house=lens.digest(Path(house.__file__)),
                study=lens.digest(Path(__file__)),profile='game')
    for i,(style,*_) in enumerate(EXAMPLES):
        for j,(level,grey,label) in enumerate(((0,False,'near'),(0,True,'near clay'),(1,False,'far'))):
            name=style+' '+label
            print(name,flush=True)
            photo,stats=lens.render(atlas,views[style],width,level,grey,Path('materials'),4,10.)
            report['images'][name]=stats
            x,y=width*j,(h+22)*i
            draw.text((x+7,y+3),name,fill='white')
            sheet.paste(photo,(x,y+22))
            photo.save(folder/(name.replace(' ','-')+'.png'))
    sheet.save(target,quality=94,subsampling=0)
    report['sheet']=lens.digest(target)
    (folder/'shells.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--scales',default=Path('materials/index.json'),type=Path)
    p.add_argument('--width',default=512,type=int)
    args=p.parse_args()
    run(args.output,args.scales,args.width)
