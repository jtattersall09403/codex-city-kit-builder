"""Probe isolated game stock at the unstreamed atlas viewer switch."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image,ImageDraw

from finish_fit import batch,pack
import thorn_lens as lens

W=240
FULL=1920
FOCAL=28
CASES=[
    ('Tower street','Belvedere',[.54,-1],[0,0,15.7],1.65),
    ('Tower high','Belvedere',[.54,-1],[0,0,15.7],34),
    ('Deck','Causeway',[0,-1],[0,0,0],1.65),
    ('Deck high','Causeway',[.35,-1],[0,0,0],14),
    ('Issue','TmMothArmsJamb',[-.25,-1],[1.236,-.21,1.65],1.65),
]
TARGETS={'Belvedere':{'smoked','fired','clay','umber'},'Causeway':{'basalt','patina','damp'},'TmMothArmsJamb':{'bronze'}}


def sphere(a,b):
    """Replicate the viewer fallback using both geometry bounding spheres."""
    def bounds(p):
        c=(p.min(0)+p.max(0))/2
        return c,np.linalg.norm(p-c,axis=1).max()
    c,r=bounds(a.astype(float))
    d,s=bounds(b.astype(float))
    length=np.linalg.norm(c-d)
    if r>=length+s:
        return c,r
    if s>=length+r:
        return d,s
    radius=(length+r+s)*.5
    return c+(d-c)*((radius-r)/length),radius


def pose(bounds,axis,target,z,distance):
    c,r=bounds
    p=np.array(axis,dtype=float)
    p/=np.linalg.norm(p)
    reach=(distance+r)**2-(z-c[2])**2
    if reach<=0:
        raise ValueError('Unreachable plane')
    eye=[*(c[:2]+p*np.sqrt(reach)),z]
    return [eye,target,FOCAL*FULL/W]


def measure(near,far,a,b):
    common=a&b
    if not common.any():
        raise ValueError('Feature not visible on both cuts')
    delta=far[common].astype(float)-near[common]
    return dict(near=int(a.sum()),far=int(b.sum()),common=int(common.sum()),
                rgbShift=delta.mean(0).tolist(),mae=float(abs(delta).mean()),
                p95=float(np.percentile(abs(delta),95)))


def frame(folder,key,view,cut):
    img,receipt=lens.render(folder,view,W,cut,False,Path('materials'),4,1.)
    if receipt['missing']:
        raise ValueError(receipt['missing'])
    eye,target,f=view
    eye=np.array(eye,'f')
    target=np.array(target,'f')
    scene,handles,tags,_=lens.scene_at(folder,cut,eye,target,f,1.)
    rays=lens.camera(eye,target,f,W,W*3//4)
    hit=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    mask=np.isin(hit['geomID'],[i for i,t in enumerate(tags) if t[0] in TARGETS[key]])
    return np.asarray(img),mask.reshape(W*3//4,W),receipt


def tower_option(folder,source,repaired):
    from base_stock import lib
    from grainwall import belvedere
    from fabric import Fabric
    model=json.loads((folder/'city.json').read_bytes())
    key='Belvedere'
    f=Fabric(key,1,profile='game')
    (belvedere if repaired else lib[key])(f)
    parts=f.pack(json.loads(Path('materials/index.json').read_bytes()))
    if repaired==('umber' not in source):
        if set(parts)!=set(source) or any(not np.array_equal(p,source[k].reshape(-1,8))
                                          for k,p in parts.items()):
            raise ValueError('Tower differs from site')
    path=folder/'city1.bin'
    if path.is_symlink():
        path.unlink()
    groups=[]
    with path.open('wb') as out:
        for mat,p in parts.items():
            groups.append((mat,out.tell(),len(p)))
            p.astype('<f4').tofile(out)
    model['pieces'][key]['1']=groups
    (folder/'city.json').write_text(json.dumps(model))
    return sum(n//3 for _,_,n in groups)


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    atlas=Path('atlas')
    model,buffers=pack(atlas)
    sheet=Image.new('RGB',(4*W,5*(W*3//4+21)),'#16232a')
    draw=ImageDraw.Draw(sheet)
    report=dict(driver=lens.digest(Path(__file__)),index=lens.digest(atlas/'city.json'),
                width=FULL,lens=FOCAL,crop=W,views={})
    for i,(name,key,axis,aim,z) in enumerate(CASES):
        with TemporaryDirectory() as td:
            folder=Path(td)
            p=model['pieces'][key]
            local=dict(layout=[[key,0,0,0,0,key,1,1,1]],pieces={key:p})
            (folder/'city.json').write_text(json.dumps(local))
            cuts=[batch(p,c,buffers) for c in (0,1)]
            for c in (0,1):
                path=atlas/f'city{c}.bin'
                (folder/path.name).symlink_to(path.resolve())
            bounds=sphere(*(np.concatenate([t.reshape(-1,8)[:,:3] for t in cut.values()]) for cut in cuts))
            view=pose(bounds,axis,aim,z,43.)
            data=report['views'][name]=dict(view=view,centre=bounds[0].tolist(),radius=bounds[1])
            near,a,data['near']=frame(folder,key,view,0)
            if key=='Belvedere':
                data['siteRepaired']='umber' not in cuts[1]
                data['controlTriangles']=tower_option(folder,cuts[1],False)
            far,b,data['far']=frame(folder,key,view,1)
            data['change']=measure(near,far,a,b)
            delta=np.clip(abs(near.astype(int)-far)*3,0,255).astype('u1')
            frames=[('near',near),('far',far),('3x difference',delta)]
            if key=='Belvedere':
                data['optionTriangles']=tower_option(folder,cuts[1],True)
                alt,q,data['option']=frame(folder,key,view,1)
                data['optionChange']=measure(near,alt,a,q)
                frames.append(('fired / smoked repair',alt))
            else:
                mask=np.stack((a,a&b,b),axis=-1).astype('u1')*255
                frames.append(('red near / blue far',mask))
            for j,(label,pixels) in enumerate(frames):
                y=i*(W*3//4+21)
                draw.text((j*W+3,y+3),name+' / '+label)
                sheet.paste(Image.fromarray(pixels),(j*W,y+21))
            print(name,data['change'],data.get('optionChange'),flush=True)
    sheet.save(out/'switch.jpg',quality=96,subsampling=0)
    report['sheet']=lens.digest(out/'switch.jpg')
    (out/'switch.json').write_text(json.dumps(report,sort_keys=True,indent=1)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
