"""Registered dye and service marks on Thorn's market and Thornmoth.

From work/Thorn run python src/mark_trial.py Review/Marked. Neighbourhood
clipping keeps all pieces intersecting a cube around each camera. Only the
named stock contributes to the measured material masks.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from fabric import frame
import thorn_lens as lens


# Stock, eye, aim, lens, target. Cameras are in the first instance's frame.
CASES = {
    'Cardruhn': ('GrainSale', (2.3,-3.4,4.8), (0,0,2.52), 39, 'madder'),
    'Stall hem': ('GrainSale', (-1.1,-2.43,1.42), (0,-.33,2.42), 31, 'madder'),
    'Canopy': ('MothShade', (2.13,-5.52,5.75), (0,0,2.92), 33, 'madder'),
    'Toll underside': ('MothTollShade', (-.96,-2.4,1.56), (0,-.27,2.82), 30, 'madder'),
    'Rampart': ('MothReeds', (.14,-2.91,2.55), (.74,0,2.32), 49, 'madder'),
    'Behind': ('MothReeds', (1.41,2.9,2.32), (.74,0,2.32), 49, 'madder'),
    'Wherry': ('WatchWherry', (-.95,-2.84,5.19), (-1.49,.16,5.18), 44, 'madder'),
    'Captain': ('TmMothCaptainJamb', (.41,-3.38,2.39), (0,-.33,2.869), 39, 'madder'),
    'Issue': ('TmMothArmsJamb', (.75,-1.78,1.56), (1.236,-.21,1.65), 48, 'bronze'),
    'Lock': ('TmMothBondJamb', (1.57,-1.23,1.76), (1.236,-.25,1.65), 42, 'bronze'),
    'Wire seal': ('MothBonded', (.29,-1.518,.994), (0,-.51,.89), 53, 'madder'),
    'Toll arm': ('MothBar', (-6.94,-4.55,2.87), (0,-3.85,4.49), 26, 'madder'),
}


def compare(near, far):
    if near.shape!=far.shape or not near.any() or not far.any():
        raise ValueError('Missing witness or different cameras')
    return dict(near=int(near.sum()),far=int(far.sum()),both=int((near&far).sum()),
                overlap=round(float((near&far).sum()/(near|far).sum()),5))


def subset(src,tmp,model,key,offset,aim,focal):
    # The first item always owns the first batches in the visible render.
    row = next(r for r in model['layout'] if r[0]==key)
    _,x,y,z,a,_,sx,sy,sz = row
    assert (sx,sy,sz)==(1,1,1)
    R = frame(a)
    eye,target = [R@np.array(p)+[x,y,z] for p in (offset,aim)]
    if np.linalg.norm(eye-target)>8:
        raise ValueError('Move inspection camera inside neighbourhood')
    layout = [row]
    bounds = {}
    for level in range(2):
        path = src/f'city{level}.bin'
        (tmp/path.name).symlink_to(path.resolve())
        buf = np.memmap(path,'<f4','r').reshape(-1,8)
        for k,p in model['pieces'].items():
            batches = p[str(level)]
            bounds[k] = max(bounds.get(k,0),*(np.max(np.abs(buf[o//32:o//32+n,:3])) for _,o,n in batches if n))
    for other in model['layout']:
        k,u,v,w,_,_,*scale = other
        if other is not row and np.max(np.abs(eye-[u,v,w]))<=9+np.sqrt(3)*bounds[k]*max(scale):
            layout.append(other)
    local = dict(model,layout=layout,pieces={r[0]:model['pieces'][r[0]] for r in layout})
    (tmp/'city.json').write_text(json.dumps(local))
    return [eye.tolist(),target.tolist(),focal],(R@np.array([.965,-.241,.16])).tolist()


def mask(folder,level,view,width,mat):
    eye,target,focal = view
    eye,target = np.array(eye,'f'),np.array(target,'f')
    scene,objects,tags,_ = lens.scene_at(folder,level,eye,target,focal,9.)
    rays = lens.camera(eye,target,focal,width,width*3//4)
    origin = np.tile(eye,(len(rays),1))
    hits = scene.run(origin,rays,output=1)
    data = json.loads((folder/'city.json').read_bytes())
    key,x,y,z,a,*_ = data['layout'][0]
    indices = [i for i,(m,_,n) in enumerate(data['pieces'][key][str(level)]) if m==mat and n]
    rows = np.isin(hits['geomID'],indices)
    # Is the visible mark also rendered when the engine culls back faces?
    front = EmbreeScene()
    keep = []
    for i in indices:
        m,mesh,_,transform = tags[i]
        assert m==mat
        xyz = mesh[:,:,:3]@transform.T+np.array([x,y,z],'f')
        q = xyz.astype(float)
        n = np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        facing = np.sum(n*(eye-q[:,0]),axis=1)>0
        if facing.any():
            keep.append(TriangleMesh(front,np.ascontiguousarray(xyz[facing])))
    if not rows.any() or not keep:
        raise ValueError(('Hidden mark',key,level))
    culled = front.run(origin[rows],rays[rows],output=1)
    missing = (culled['geomID']<0)|(culled['tfar']>hits['tfar'][rows]+.001)
    return rows,int(missing.sum())


def run(src,out,width=320):
    out.mkdir(parents=True,exist_ok=False)
    model = json.loads((src/'city.json').read_bytes())
    report = dict(script=lens.digest(Path(__file__)),model=lens.digest(src/'city.json'),instances={})
    h = width*3//4
    sheet = Image.new('RGB',(width*3,(h+19)*len(CASES)),'#182127')
    draw = ImageDraw.Draw(sheet)
    for i,(title,(key,eye,aim,focal,mat)) in enumerate(CASES.items()):
        with TemporaryDirectory() as td:
            folder = Path(td)
            view,sun = subset(src,folder,model,key,eye,aim,focal)
            masks,frames,losses = [],{},[]
            for j,(cut,grey,name) in enumerate([(0,False,'near'),(0,True,'clay'),(1,False,'far')]):
                im,d = lens.render(folder,view,width,cut,grey,Path('materials'),4,9.,sun_direction=sun)
                if d['missing']:
                    raise ValueError(d['missing'])
                frames[name] = d
                if not grey:
                    pixels,lost = mask(folder,cut,view,width,mat)
                    masks.append(pixels)
                    losses.append(lost)
                draw.text((j*width+6,i*(h+19)+3),title+' / '+name,fill='white')
                sheet.paste(im,(j*width,i*(h+19)+19))
            comparison = compare(*masks)
            print(title,comparison,losses,flush=True)
            report['instances'][title] = dict(key=key,material=mat,placement=next(r for r in model['layout'] if r[0]==key),
                                               frames=frames,oneSidedLoss1mm=losses,coverage=comparison)
    sheet.save(out/'marks.jpg',quality=93,subsampling=0)
    report['sheet'] = lens.digest(out/'marks.jpg')
    (out/'marks.json').write_text(json.dumps(report,sort_keys=True)+'\n')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    args = cli.parse_args()
    run(Path('atlas'),args.out)
