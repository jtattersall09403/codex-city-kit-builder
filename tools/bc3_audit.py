"""Check exported Skyrim SE BC3 normal and specular textures against their sources.

    python tools/bc3_audit.py work/Gideon --only setts wash --out wet.json
    python src/bc3_audit.py . --out all.json
    python src/bc3_audit.py . --dds Data/textures/MyKit --blocks 16

Every texel contributes to angular and mask statistics. Movement uses two
reproducible directional sweeps over stratified complete blocks. Outputs are
diagnostics for comparison. They cannot establish game performance or appearance.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import sys

if __name__ == '__main__':
    for env in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
        os.environ[env]='1'

import numpy as np
from PIL import Image


def profiles():
    # The prepared city has sibling modules. In the source tree the material
    # profiles live under kits/materials. Avoid importing dds.py, which writes
    # a Data directory at import time.
    folder=Path(__file__).resolve().parents[1]/'kits/materials'
    if (folder/'finish.py').is_file():
        sys.path.insert(0,str(folder))
    import finish
    extra=finish.optional_profiles() if hasattr(finish,'optional_profiles') else {}
    return {**extra,**finish.profiles}


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):
            h.update(chunk)
    return h.hexdigest()


def unpack(path,width,code=b'DXT5'):
    if code not in (b'DXT1',b'DXT5'):
        raise ValueError('Expected DXT1 or DXT5')
    stride=8 if code==b'DXT1' else 16
    if width<=0 or width&(width-1):
        raise ValueError(f'{path} requires square power-of-two sources')
    with path.open('rb') as f:
        head=bytearray(f.read(128))
        if (len(head)!=128 or head[:8]!=b'DDS |\0\0\0' or head[84:88]!=code
                or struct.unpack_from('<II8xI',head,12)!=(width,width,width.bit_length())):
            raise ValueError(f'{path} requires matching dimensions and a complete {code.decode()} mip chain')
        for level in range(width.bit_length()):
            w=width>>level
            size=stride*((w+3)//4)**2
            data=f.read(size)
            if len(data)!=size:
                raise ValueError(f'{path} truncated {code.decode()} block at mip {level}')
            struct.pack_into('<III',head,12,w,w,size)
            struct.pack_into('<I',head,28,1)
            with Image.open(io.BytesIO(head+data)) as image:
                yield np.asarray(image.convert('RGBA'))
        if f.read(1):
            raise ValueError(f'{path} unexpected trailing payload')


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)


def halve(v):
    h,w=v.shape[:2]
    return v.reshape(h//2,2,w//2,2,*v.shape[2:]).mean(axis=(1,3))


def source_tile(image,rough,p,lut,rect):
    normals=np.asarray(image.crop(rect).convert('RGB'),dtype='f')/127.5-1
    normals[...,:2]*=[p.normal,-p.normal]  # SE export flips V once.
    mask=lut[np.asarray(rough.crop(rect).convert('L'))]
    return unit(normals),mask


def mask_lut(p):
    return np.array([round(p.dark+(p.bright-p.dark)*min(1,max(0,
                     (p.rough-i/255)/(p.rough-p.smooth)))) for i in range(256)],'f')


def sample_axis(width,blocks,seed):
    """One randomly offset block in each axis interval. Never subsample a block."""
    if blocks<1:
        raise ValueError('Need at least one block per axis')
    if width<=4*blocks:
        return np.arange(width)
    bound=np.arange(blocks+1)*(width//4)//blocks
    ids=np.random.default_rng(seed).integers(bound[:-1],bound[1:])
    return (ids[:,None]*4+np.arange(4)).ravel()


def rounded(x):
    return round(float(x),7)


def rms(v):
    return rounded(np.sqrt(np.mean(v*v,dtype='d')))


def movement(samples,p):
    """Compare the same unoccluded glossy lobe on source and decoded data."""
    view=unit(np.column_stack((np.linspace(-2.4,2.4,25),np.full(25,-2.8),
                              np.full(25,1.65))).astype('f'))
    half=unit(view+unit(np.array([.35,2.8,1.95],dtype='f')))
    reference,output,target,actual=samples
    result={'texels':len(reference)}
    for key,directions in (('alongX',half),('alongY',half[:,[1,0,2]])):
        def response(normal,amp):
            return np.clip(normal@directions.T,0,1)**p.gloss*(amp[:,None]*p.strength/255)
        base=response(reference,target)
        test=response(output,actual)
        result[key]=dict(nativeMean=rounded(base.mean()),bc3Mean=rounded(test.mean()),
                         signalRMS=rms(base),differenceRMS=rms(test-base),
                         nativeStepRMS=rms(np.diff(base,axis=1)),
                         stepDifferenceRMS=rms(np.diff(test-base,axis=1)))
    return result


def summary(errors,delta):
    # Exact counts, including partial 1x1 and 2x2 tail blocks.
    if not errors.size:
        return {'texels':0}
    p50,p95,p99=np.percentile(errors,[50,95,99])
    return dict(texels=errors.size,median=rounded(p50),p95=rounded(p95),p99=rounded(p99),
                angleRMS=rms(errors),maskRMS=rms(delta.astype('f')))


def measure(image,rough,p,mips,blocks=32):
    """Stream sources in bands, retaining only the next mip's unnormalized vectors."""
    lut=mask_lut(p)
    for level,encoded in enumerate(mips):
        w=len(encoded)
        if image.size!=rough.size or (image.width>>level)!=w or image.height!=image.width:
            raise ValueError('Mismatched source normal, roughness or mip dimensions')
        if w>1:
            next_field=np.empty((w//2,w//2,3),'f')
            next_mask=np.empty((w//2,w//2),'f')
        y=sample_axis(w,blocks,53)
        x=sample_axis(w,blocks,47)
        sample=[]
        angle=np.empty((w,w),'f')
        delta=np.empty((w,w),'i2')
        tilt=np.empty((w,w),'u1')
        tilt_edges=np.cos(np.radians([15,30,50]))
        for i in range(0,w,128):
            j=min(i+128,w)
            if level==0:
                n,a=source_tile(image,rough,p,lut,(0,i,w,j))
            else:
                n,a=field[i:j],mask[i:j]
            if w>1:
                next_field[i//2:j//2]=halve(n)
                next_mask[i//2:j//2]=halve(a)
            # Reproduce dds.py's mip gloss attenuation before each encoding.
            raw_length=np.linalg.norm(n,axis=-1)
            length=raw_length.clip(.0001,1)
            expected=np.rint(a*length/(length+(1-length)*p.gloss))
            decoded=encoded[i:j]
            delta[i:j]=decoded[...,3].astype('i2')-expected.astype('i2')
            ideal=n/np.maximum(raw_length[...,None],1.e-9)
            actual=unit(decoded[...,:3].astype('f')/127.5-1)
            dot=np.einsum('ijk,ijk->ij',ideal,actual)
            angle[i:j]=np.degrees(np.arccos(dot.clip(-1,1)))
            tilt[i:j]=np.digitize(ideal[:,:,2],tilt_edges)
            sub=y[(y>=i)&(y<j)]-i
            if sub.size:
                take=np.ix_(sub,x)
                sample.append((ideal[take],actual[take],expected[take],
                               decoded[...,3][take].astype('f')))
        if w>1:
            field,mask=next_field,next_mask
        movement_samples=[np.concatenate(a).reshape(-1,3) if i<2 else np.concatenate(a).ravel()
                          for i,a in enumerate(zip(*sample))]
        observed=encoded[...,3].mean()
        phases=[[summary(angle[v::4,u::4],delta[v::4,u::4]) for u in range(4)] for v in range(4)]
        bins={}
        for idx,label in enumerate(('0-15','15-30','30-50','50+')):
            pick=tilt==idx
            bins[label]=summary(angle[pick],delta[pick])
        yield dict(level=level,width=w,overall=summary(angle,delta),
                   phase=phases,tilt=bins,
                   expectedMeanAmplitude=rounded((observed-delta.mean())*p.strength/255),
                   decodedMeanAmplitude=rounded(observed*p.strength/255),
                   motion=movement(movement_samples,p))


def material(folder,dds,key,profile,blocks):
    if Path(key).name!=key or key in ('','.','..'):
        raise ValueError('Expected material name')
    src=folder/(key+'_n.png')
    rough=folder/(key+'_r.png')
    path=dds/(key+'_n.dds')
    with Image.open(src) as image,Image.open(rough) as coat:
        mips=list(measure(image,coat,profile,unpack(path,image.width),blocks))
    return dict(profile=profile._asdict(),sha256={p.name:digest(p) for p in (src,rough,path)},mips=mips)


def audit(root,dds=None,only=None,blocks=32):
    folder=root/'materials'
    dds=dds or root/'Data/textures/Argonia/Gideon'
    names=json.loads((folder/'index.json').read_bytes())
    table=profiles()
    data={}
    skipped=[]
    for key in sorted(set(only or names)):
        if key=='silt' and not (dds/'silt_n.dds').exists() and not only:
            skipped.append('silt is not emitted by dds.py')
            continue
        data[key]=material(folder,dds,key,table[key],blocks)
        top=data[key]['mips'][0]['overall']
        print(f"{key} p95 {top['p95']:.3f} degrees, alpha RMS {top['maskRMS']:.3f}",file=sys.stderr,flush=True)
    return dict(schema=1,source=str(folder.resolve()),dds=str(dds.resolve()),skipped=skipped,
                notes=[
                    'All mip texels measured. Angles in degrees, alpha in byte codes. Phase rows are y modulo 4 and columns x modulo 4. Tilt is source inclination from tangent-space +Z.',
                    'Source includes finish normal gain, game green inversion and mip gloss attenuation. Comparison includes source quantization. DDS is decoded by Pillow.',
                    f'Motion uses at most {blocks} stratified complete BC3 blocks per axis with PCG64 seeds X=47 Y=53. All visible texels of 1x1 and 2x2 tails are included.',
                    'Two 25-point orthogonal sweeps evaluate an unoccluded Blinn lobe. View travels X from -2.4 to 2.4 m at Y -2.8 m and Z 1.65 m. Light is at (0.35,2.8,1.95) m. The second sweep exchanges X and Y.',
                    'Signal is strength times mask/255 times max(N dot H,0) raised to gloss. Step error compares consecutive directional differences at fixed texels. No spatial filtering, shadows, weather, camera integration or engine timing is implied.'
                ],materials=data)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path,nargs='?',default=Path('.'))
    cli.add_argument('--dds',type=Path,help='directory containing material_n.dds files')
    cli.add_argument('--only',nargs='+',help='material stems to inspect')
    cli.add_argument('--blocks',type=int,default=32,help='movement block samples per axis, 1 to 128')
    cli.add_argument('--out',type=Path,help='new JSON file, default stdout')
    args=cli.parse_args()
    if not 1<=args.blocks<=128:
        cli.error('--blocks must be between 1 and 128')
    if args.out and args.out.exists():
        cli.error('Output file already exists')
    result=audit(args.root,args.dds,args.only,args.blocks)
    if args.out:
        with args.out.open('x') as stream:
            json.dump(result,stream,separators=(',',':'),allow_nan=False)
    else:
        print(json.dumps(result,separators=(',',':'),allow_nan=False))


if __name__=='__main__':
    main()
