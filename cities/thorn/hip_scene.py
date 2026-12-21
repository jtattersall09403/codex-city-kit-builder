"""Measure installed hip switches in the staged Thorn workshop.

Run capture CONTROL_ATLAS CONTROL, capture atlas CURRENT and pair CONTROL CURRENT OUT.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from bay_master import samples
from thorn_lens import camera, digest, render, scene_at

VIEWS = [
    ('Vicecanons street','Vicecanons',([-57.8,-72.8,1.65],[-63,-69,6.57],30)),
    ('Vicecanons crown','Vicecanons',([-53,-77,20],[-68,-65,8.35],34)),
    ('Nine corner','Nine',([-78,-65,1.65],[-81,-61.6,3.56],29)),
    ('Barracks yard','MothBarracks',([-170,-65,1.65],[-175,-57,6.7],26)),
    ('Barracks return','MothBarracks',([-169.7,-59,1.65],[-171.5,-57,6.72],41)),
    ('Barracks crown','MothBarracks',([-166,-64,16],[-176,-54,7.94],33)),
]


def bounds(src, model):
    # Worst plan extent across both levels and all rotations.
    sizes = {}
    for level in ('0','1'):
        vertices = np.memmap(src/f'city{level}.bin','<f4','r').reshape(-1,8)
        for key,piece in model['pieces'].items():
            for _,offset,n in piece[level]:
                if n:
                    xy = vertices[offset//32:offset//32+n,:2]
                    sizes[key] = max(sizes.get(key,0),np.linalg.norm(xy,axis=1).max())
    return sizes


def neighbourhood(model,sizes,site,eye):
    """Include every possible occluder between eye and roof plus a 3 m margin."""
    roof, = (r for r in model['layout'] if r[5]==site and r[0].startswith('TmHip'))
    centre = np.array(roof[1:3])
    radius = sizes[roof[0]]*max(roof[6:8])
    lo = np.minimum(centre-radius,eye[:2])-3.
    hi = np.maximum(centre+radius,eye[:2])+3.
    layout = [roof]
    for row in model['layout']:
        if row is roof:
            continue
        r = sizes[row[0]]*max(row[6:8])
        pos = np.array(row[1:3])
        if np.all((pos>=lo-r)&(pos<=hi+r)):
            layout.append(row)
    return layout


def trace(path,view,level,width):
    """Depth to first visible roof pixel, excluding all other roofs and background."""
    eye,aim,focal = view
    eye = np.asarray(eye,'f')
    scene,handles,tags,_ = scene_at(path,level,eye,np.asarray(aim,'f'),focal,8.)
    rays = camera(eye,aim,focal,width,width*3//4)
    origin = np.tile(eye,(len(rays),1))
    hits = scene.run(origin,rays,output=1)
    model = json.loads((path/'city.json').read_bytes())
    key,x,y,z,*_ = model['layout'][0]
    front = EmbreeScene()
    parts = []
    counts = {}
    batches = [(m,n) for m,_,n in model['pieces'][key][str(level)] if n]
    for i,(material,n) in enumerate(batches):
        m,data,_,transform = tags[i]
        if m!=material or len(data)*3!=n:
            raise ValueError('Hip missing from camera')
        xyz = data[:,:,:3]@transform.T+np.array([x,y,z],'f')
        q = xyz.astype(float)
        normals = np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        facing = np.sum(normals*(eye-q[:,0]),axis=1)>0
        if facing.any():
            parts.append(TriangleMesh(front,np.ascontiguousarray(xyz[facing])))
        counts[m] = counts.get(m,0) + int((hits['geomID']==i).sum())
    roof = (hits['geomID']>=0)&(hits['geomID']<len(batches))
    if not roof.any() or not parts:
        raise ValueError('No visible hip')
    culled = front.run(origin[roof],rays[roof],output=1)
    missing = culled['geomID']<0
    deeper = ~missing&(culled['tfar']>hits['tfar'][roof]+.001)
    issues = {}
    for batch in np.unique(hits['geomID'][roof][missing|deeper]):
        mat = batches[batch][0]
        issues[mat] = int(((hits['geomID'][roof]==batch)&(missing|deeper)).sum())
    stats = dict(roofPixels=int(roof.sum()),visible=counts,lost=int(missing.sum()),
                 deeper1mm=int(deeper.sum()),issues=issues)
    return np.where(roof,hits['tfar'],np.inf),stats


def capture(src,out,width=320):
    out.mkdir(parents=True,exist_ok=True)
    model = json.loads((src/'city.json').read_bytes())
    sizes = bounds(src,model)
    log = dict(model=digest(src/'city.json'),script=digest(Path(__file__)),views={})
    for title,site,pose in VIEWS:
        layout = neighbourhood(model,sizes,site,pose[0])
        row = log['views'][title] = dict(site=site,placements=layout,frames=[])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/'city.json').write_text(json.dumps(dict(model,layout=layout)))
            for level in (0,1):
                binary = f'city{level}.bin'
                (path/binary).symlink_to((src/binary).resolve())
                depth,stats = trace(path,pose,level,width)
                print(title,level,stats,flush=True)
                pics = {}
                for grey,mode in [(True,'grey'),(False,'rgb')]:
                    im,info = render(path,pose,width,level,grey,Path('materials'),4,8.)
                    if info['missing']:
                        raise ValueError(info['missing'])
                    pics[mode] = np.asarray(im)
                dest = out/f'{title}{level}.npz'
                np.savez(dest,depth=depth,**pics)
                row['frames'].append(dict(**info,**stats,samples=digest(dest)))
    (out/'index.json').write_text(json.dumps(log,allow_nan=False))


def compare_images(a,b):
    """Use only the target roof's shared samples for depth and brightness."""
    return {mode:samples(a[mode],b[mode],a['depth'],b['depth']) for mode in ('grey','rgb')}


def pair(old,new,out):
    a,b = [json.loads((d/'index.json').read_bytes()) for d in (old,new)]
    if a['script']!=b['script'] or a['script']!=digest(Path(__file__)):
        raise ValueError('Capture script changed')
    report = dict(script=a['script'],control=a['model'],current=b['model'],views={},images={})
    if list(a['views'])!=list(b['views']):
        raise ValueError('Camera list changed')
    sheets = {}
    out.mkdir(parents=True,exist_ok=True)
    for i,title in enumerate(a['views']):
        prior,now = a['views'][title],b['views'][title]
        if prior['placements']!=now['placements'] or prior['site']!=now['site']:
            raise ValueError('Placement change')
        row = report['views'][title] = dict(site=prior['site'],roof=prior['placements'][0],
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
            row['differences'][name] = compare_images(pictures[m],pictures[n])
    for mode,sheet in sheets.items():
        path = out/f'hip-scene-{mode}.jpg'
        sheet.save(path,quality=92,subsampling=0)
        report['images'][path.name] = digest(path)
    (out/'hip-scene.json').write_text(json.dumps(report,sort_keys=True,allow_nan=False)+'\n')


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
