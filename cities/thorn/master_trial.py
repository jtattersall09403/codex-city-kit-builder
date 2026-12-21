"""Compare isolated source masters with both installed cuts in a prepared Thorn site."""
import argparse
from functools import partial
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

from fabric import Fabric
import thorn_lens as lens
from finish_fit import pack,batch


def recipes():
    import grainwall, house, moth_yard, moth_house
    result={'GrainSale':grainwall.sale,'MothPell':moth_yard._drill,
            'TmMothArmsJamb':partial(moth_house._facing,role='MothArms')}
    for depth in (2,3):
        for end,suffix in [(True,'Stop'),(False,'Run')]:
            result[f'TmSheaf{depth}{suffix}']=partial(house._roof,depth=depth,reed=True,end=end)
    return result


CAMERAS=[
    ('GrainSale',[3.4,-5.35,4.81],[0,0,1.75],43),
    ('GrainSale',[-1.1,-2.43,1.42],[0,-.33,2.42],31),
    ('TmSheaf2Stop',[6.6,-8.3,4.71],[0,0,1.34],36),
    ('TmSheaf2Run',[.85,-5.36,.64],[0,-3.46,.32],26),
    ('TmSheaf3Stop',[4.1,-6.63,-.16],[1.21,-4.03,.63],32),
    ('TmSheaf3Run',[1.76,-7.42,5.06],[0,-3.48,1.67],32),
    ('MothPell',[2.4,-3.33,1.88],[0,0,1.],45),
    ('TmMothArmsJamb',[.75,-1.78,1.56],[1.236,-.21,1.65],48),
]
CUTS={'master':('source',0),'near':('game',0),'far':('game',1)}


def verify(f,mesh,installed,packed):
    for name,values in [('hulls',f.hulls),('sockets',f.sockets)]:
        if values!=installed[name]:
            raise ValueError((f.key,name,'changed attachment'))
    if packed is not None:
        if set(mesh)!=set(packed):
            raise ValueError((f.key,'materials'))
        for k,v in mesh.items():
            if v.tobytes()!=packed[k].tobytes():
                raise ValueError((f.key,k,'installed batch mismatch'))


def generate(folder,key,fn,meta,installed,streams,cut):
    profile,level=CUTS[cut]
    f=Fabric(key,level,profile=profile)
    fn(f)
    master=cut=='master'
    mesh=f.pack(meta,detail='master' if master else 'site')
    verify(f,mesh,installed,None if master else batch(installed,level,streams))
    folder.mkdir()
    info=dict(hulls=f.hulls,sockets=f.sockets)
    blocks=info[str(level)]=[]
    with (folder/f'city{level}.bin').open('xb') as stream:
        for name,part in mesh.items():
            if not np.isfinite(part).all() or part.shape[1]!=8 or len(part)%3:
                raise ValueError((key,cut,name))
            blocks.append([name,stream.tell(),len(part)])
            stream.write(part.astype('<f4',copy=False).tobytes())
    model=dict(pieces={key:info},layout=[[key,0,0,0,0,key,1,1,1]])
    (folder/'city.json').write_text(json.dumps(model))
    p=np.vstack(list(mesh.values()))[:,:3]
    return dict(triangles=len(p)//3,byMaterial={k:len(v)//3 for k,v in mesh.items()},
                low=p.min(0).tolist(),high=p.max(0).tolist(),hulls=f.hulls,sockets=f.sockets)


def difference(a,b):
    x,y=np.isfinite(a),np.isfinite(b)
    both=x&y
    if not both.any():
        raise ValueError('No shared samples')
    depth=np.abs(a[both]-b[both])*1000.
    return dict(lost=int((x&~y).sum()),gained=int((y&~x).sum()),common=int(both.sum()),
                overlap=float(both.sum()/(x|y).sum()),
                depthMM=np.percentile(depth,[50,95,99,100]).tolist())


def trace(folder,cut,pose,width):
    eye,aim,focal=pose
    eye=np.asarray(eye,'f')
    scene,keep,_,_=lens.scene_at(folder,CUTS[cut][1],eye,np.asarray(aim,'f'),focal,8.)
    rays=lens.camera(eye,aim,focal,width,width*3//4)
    h=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    return np.where(h['geomID']>=0,h['tfar'],np.inf)


def run(out,width=320):
    out.mkdir(parents=True,exist_ok=False)
    src=Path('atlas')
    model,streams=pack(src)
    meta=json.loads(Path('materials/index.json').read_bytes())
    report=dict(index=lens.digest(src/'city.json'),script=lens.digest(Path(__file__)),
                streams=[lens.digest(src/f'city{k}.bin') for k in (0,1)],pieces={},views=[],images={})
    size=width*3//4+18
    sheets={grey:Image.new('RGB',(width*3,len(CAMERAS)*size),'#172328') for grey in (True,False)}
    funcs=recipes()
    with TemporaryDirectory() as tmp:
        for i,(key,eye,aim,focal) in enumerate(CAMERAS):
            view=dict(key=key,frames={},differences={})
            report['views'].append(view)
            pose=[eye,aim,focal]
            piece=model['pieces'][key]
            if key not in report['pieces']:
                print(key,flush=True)
                counts=report['pieces'][key]={}
                for cut in CUTS:
                    folder=Path(tmp)/(key+cut)
                    counts[cut]=generate(folder,key,funcs[key],meta,piece,streams,cut)
                    print(cut,counts[cut]['triangles'],flush=True)
            for j,cut in enumerate(CUTS):
                folder=Path(tmp)/(key+cut)
                for grey,sheet in sheets.items():
                    label=cut+(' grey' if grey else ' textured')
                    img,frame=lens.render(folder,pose,width,CUTS[cut][1],grey,Path('materials'),4,8.)
                    if frame['missing']:
                        raise ValueError(frame['missing'])
                    view['frames'][label]=frame
                    ImageDraw.Draw(sheet).text((j*width+4,i*size+3),key+' / '+label)
                    sheet.paste(img,(j*width,i*size+18))
            axis=lens.unit(np.array(eye)-aim)
            for d in (0,15,40):
                # Exact centre crop of a 1920-wide frame at 60 degrees horizontal.
                test=pose if d==0 else [(np.array(aim)+axis*d).tolist(),aim,18*np.sqrt(3)*1920/width]
                data={k:trace(Path(tmp)/(key+k),k,test,width) for k in CUTS}
                view['differences'][str(d)]=dict(pose=test,
                    masterNear=difference(data['master'],data['near']),
                    nearFar=difference(data['near'],data['far']))
    for grey,img in sheets.items():
        p=out/('master-grey.jpg' if grey else 'master-colour.jpg')
        img.save(p,quality=93,subsampling=0)
        report['images'][p.name]=lens.digest(p)
    (out/'master.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
