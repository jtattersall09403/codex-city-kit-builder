"""Oblique diffuse response on the actual Two Lanterns lining.

From the prepared site run python src/wicker_trial.py Review/Weave.
Both versions share geometry, light, footprints and trilinear sampler.
"""
from contextlib import chdir
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

import bc3_audit
import finish
import thorn_lens as lens


def chains(materials):
    with TemporaryDirectory() as folder, chdir(folder):
        Path('materials').symlink_to(materials,target_is_directory=True)
        import dds
        colour = 'wicker'
        for normal in (False,True):
            dds.emit(colour,normal)
        files = [dds.out/name for name in ('wicker.dds','wicker_n.dds')]
        source = [materials/name for name in ('wicker.png','wicker_n.png')]
        def read(path):
            with Image.open(path) as image:
                return np.asarray(image.convert('RGB'))
        a = dds.linear[read(source[0])]
        n = read(source[1]).astype('f')/127.5-1
        n[:,:,:2] *= finish.profiles[colour].normal
        n = bc3_audit.unit(n)
        # Normalise only for sampling. Average the original unit vectors
        # before each mip normalisation, as in the actual encoder.
        raw,packed = [],[]
        w = len(a)
        for rgb,norm in zip(bc3_audit.unpack(files[0],w,b'DXT1'),bc3_audit.unpack(files[1],w),strict=True):
            raw.append(np.dstack((a,bc3_audit.unit(n))))
            vector = norm[:,:,:3].astype('f')/127.5-1
            vector[:,:,1] *= -1
            packed.append(np.dstack((dds.linear[rgb[:,:,:3]],vector)))
            if len(a)>1:
                a,n = dds.reduce2(a),dds.reduce2(n)
        return raw,packed,{f.name:lens.digest(f) for f in source+files}


def trilinear(chain,uv,lod):
    result = np.zeros((len(uv),6),'f')
    for k,field in enumerate(chain):
        weight = 1-np.abs(k-lod)
        rows = weight>0
        if rows.any():
            result[rows] += lens.sample(field,uv[rows])*weight[rows,None]
    return result[:,:3],lens.unit(result[:,3:])


def view(atlas,cut,pose,width,raw,packed):
    eye,aim,focal = pose
    eye,aim = np.array(eye,'f'),np.array(aim,'f')
    h = width*3//4
    scene,objects,tags,receipt = lens.scene_at(atlas,cut,eye,aim,focal,8.)
    rays = lens.camera(eye,aim,focal,width,h)
    hits = scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    keep = hits['geomID']>=0
    groups,uv,density,face,N,T,B,_ = lens.pixels(tags,hits,keep,rays)
    rows = np.concatenate(groups['wicker'])
    index = np.flatnonzero(keep)[rows]
    cos = -np.sum(face[rows]*rays[index],1)
    angle = np.degrees(np.arccos(np.clip(cos,0.,1.)))
    footprint = hits['tfar'][index]*density[rows]*36/(focal*width)
    lod = np.clip(np.log2(footprint*len(raw[0])),0,len(raw)-1)
    sun = lens.unit(np.array([.94,-.24,.22]))
    def project(chain):
        colour,normal = trilinear(chain,uv[rows],lod)
        world = T[rows]*normal[:,:1]+B[rows]*normal[:,1:2]+N[rows]*normal[:,2:]
        linear = colour*(.23+1.35*np.maximum(0,world@sun)[:,None])
        rgb = np.rint(255*np.clip(linear,0,1)**(1/2.2)).astype('uint8')
        return rgb,normal
    a,n = project(raw)
    b,m = project(packed)
    error = np.degrees(np.arccos(np.clip((m*n).sum(1),-1,1)))
    delta = np.abs(a.astype(int)-b)
    def frame(rgb):
        data = np.full((h*width,3),[38,46,52],'uint8')
        data[index] = rgb
        return Image.fromarray(data.reshape(h,width,3))
    def stats(q):
        return np.round(np.percentile(q,[5,50,95,99]),4).tolist()
    receipt.update(view=pose,level=cut,width=width,pixels=len(index),sun=sun.tolist(),
                   incidenceDegrees=stats(angle),mips=stats(lod),normalErrorDegrees=stats(error),
                   channelDelta=stats(delta),grazingPixels=int(sum(angle>=60)),
                   rgbRMS=float(np.sqrt((delta**2).mean())))
    return [frame(a),frame(b),frame(np.minimum(255,delta*5))],receipt


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    atlas = Path('atlas/rooms/HomeThorn_TwoLanterns/atlas')
    raw,packed,files = chains(Path('materials').resolve())
    poses = [('front',[[-1.42,2.26,.74],[-1.42,3.1,.72],41]),
             ('oblique',[[.21,2.56,.71],[-1.53,3.09,.72],44]),
             ('long',[[3.48,1.47,1.01],[-2.44,3.09,1.12],39])]
    docs = dict(script=lens.digest(Path(__file__)),files=files,
                percentiles=[5,50,95,99],frames={})
    width = 352
    step = width*3//4+21
    sheet = Image.new('RGB',(width*3,step*6),'#171d21')
    pen = ImageDraw.Draw(sheet)
    for i,(name,pose) in enumerate(poses):
        for cut in (0,1):
            row = (2*i+cut)*step
            key = name+(' far' if cut else ' near')
            images,receipt = view(atlas,cut,pose,width,raw,packed)
            docs['frames'][key] = receipt
            print(key,receipt['pixels'],receipt['incidenceDegrees'],receipt['channelDelta'])
            for j,(im,label) in enumerate(zip(images,['source','decoded','5x absolute difference'])):
                pen.text((j*width+6,row+4),key+' / '+label)
                sheet.paste(im,(j*width,row+21))
    sheet.save(out/'weave.png')
    docs['sheet'] = lens.digest(out/'weave.png')
    (out/'weave.json').write_text(json.dumps(docs,indent=1)+'\n')


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
