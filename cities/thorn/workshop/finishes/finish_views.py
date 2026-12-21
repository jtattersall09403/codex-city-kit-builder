"""Trace the game atlas once per camera and cut. Compare exact mip references
with the independently decoded BC1/BC3 pairs under the same sweep of light.
Run from a prepared Thorn site after finish_trial.py.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image,ImageDraw

import bc3_audit as bc
import colour_audit
import finish
from joint_study import VIEWS,isolate
import thorn_lens as lens

WIDTH=304
HEIGHT=WIDTH*3//4
GROUPS={
    'houses':['valleys:0','timber:0','timber:1','landing:0','beds:1'],
    'inside':['inside:2','inside:3','inside:4','QueenHold','HomeThorn_MothArms'],
    'garrison':['beds:2','garrison:1','Drill','Postern','RiverWatch'],
    'quays':['Quay','Shipping','GrainBridge','Foundry','Market'],
}


def shot(folder,pose,cut):
    eye,aim,focal=pose
    eye,aim=np.asarray(eye,'f'),np.asarray(aim,'f')
    scene,handles,tags,report=lens.scene_at(folder,cut,eye,aim,focal,8.)
    rays=lens.camera(eye,aim,focal,WIDTH,HEIGHT)
    hits=scene.run(np.tile(eye,(len(rays),1)),rays,output=1)
    keep=hits['geomID']>=0
    groups,uv,density,face,N,T,B,reverse=lens.pixels(tags,hits,keep,rays)
    idx=np.flatnonzero(keep)
    dist=hits['tfar'][keep]
    footprint=dist*density*36/(focal*WIDTH)
    pigment=np.ones_like(N)
    report.update(pose=pose,level=cut,reverse=reverse,materials={})
    for mat,rows in groups.items():
        report['materials'][mat]=sum(map(len,rows))
        if mat in finish.STAINS:
            # Export writes pigment per vertex, before UV packing.
            for ix in rows:
                h=idx[ix]
                data=tags[hits['geomID'][h[0]]][1][hits['primID'][h]]
                rgb=finish.pigment(mat,data[:,:,6:].reshape(-1,2)).reshape(-1,3,3)
                u,v=hits['u'][h,None],hits['v'][h,None]
                pigment[ix]=rgb[:,0]*(1-u-v)+rgb[:,1]*u+rgb[:,2]*v
    return report,{k:np.concatenate(v) for k,v in groups.items()},dict(
        idx=idx,uv=uv,N=N,T=T,B=B,V=-rays[keep],foot=footprint,pigment=pigment)


def trace(out):
    atlas=Path('atlas')
    poses=json.loads(Path('survey/views.json').read_bytes())
    buildings={b['id']:b for b in json.loads(Path('survey/plan.json').read_bytes())['buildings']}
    receipt={}
    for group,names in GROUPS.items():
        for i,key in enumerate(names):
            with tempfile.TemporaryDirectory() as td:
                folder=atlas
                if ':' in key:
                    part,row=key.split(':')
                    host,*pose=VIEWS[part][int(row)]
                    if host.startswith('HomeThorn_'):
                        folder=atlas/'rooms'/host/'atlas'
                    else:
                        folder=Path(td)
                        isolate(atlas,folder,host,buildings)
                elif key in poses:
                    host,pose=key,poses[key]
                else:
                    host=key
                    folder=atlas/'rooms'/host/'atlas'
                    pose=next(iter(json.loads((folder/'views.json').read_bytes()).values()))
                for cut in (0,1):
                    tag=f'{group}-{i}-{cut}'
                    receipt[tag],rows,data=shot(folder,pose,cut)
                    receipt[tag]['host']=host
                    np.savez(out/(tag+'.npz'),**data,**{'mat_'+k:v for k,v in rows.items()})
                    print(tag,host,sorted(receipt[tag]['materials'].items(),key=lambda p:-p[1])[:3],flush=True)
    (out/'views.json').write_text(json.dumps(receipt,sort_keys=True)+'\n')


def accumulate(target,field,uv,lod,level):
    weight=1-np.abs(lod-level)
    use=weight>0
    if use.any():
        target[use]+=lens.sample(field,uv[use])*weight[use,None]


def sample_chain(key,dds,uv,foot):
    """Filter colour in linear space. Undo the exported V sign for kit TBN."""
    p=finish.profiles[key]
    def source(suffix):
        with Image.open(Path('materials')/(key+suffix+'.png')) as image:
            return np.asarray(image.convert('RGB'))
    lut=np.arange(256,dtype='f')/255
    lut=np.where(lut<=.04045,lut/12.92,((lut+.055)/1.055)**2.4)
    a=lut[source('')]
    w=len(a)
    lod=np.clip(np.log2(foot*w),0,w.bit_length()-1)
    reference,actual=np.zeros((2,len(uv),7),'f')
    for i,encoded in enumerate(bc.unpack(dds/(key+'.dds'),w,b'DXT1')):
        accumulate(reference[:,:3],a,uv,lod,i)
        accumulate(actual[:,:3],lut[encoded[:,:,:3]],uv,lod,i)
        if len(a)>1:
            a=bc.halve(a)
    n=source('_n').astype('f')/127.5-1
    n[:,:,:2]*=p.normal
    n=bc.unit(n)
    mask=np.asarray(finish.game_mask(key),dtype='f')
    for i,encoded in enumerate(bc.unpack(dds/(key+'_n.dds'),w)):
        length=np.linalg.norm(n,axis=2).clip(.0001,1)
        amp=np.rint(mask*length/(length+(1-length)*p.gloss))/255
        accumulate(reference[:,3:6],n/length[:,:,None],uv,lod,i)
        accumulate(reference[:,6:],amp[:,:,None],uv,lod,i)
        decoded=encoded.astype('f')/255
        decoded[:,:,:3]=decoded[:,:,:3]*2-1
        decoded[:,:,1]*=-1
        accumulate(actual[:,3:],decoded,uv,lod,i)
        del decoded,length,amp
        if len(n)>1:
            n,mask=bc.halve(n),bc.halve(mask)
    return reference,actual,lod


def shade(data,rows,q,lights,p):
    v=data['V'][rows]
    rgb=q[:,:3]*data['pigment'][rows]
    normal=lens.unit(sum(data[k][rows]*q[:,i:i+1] for i,k in enumerate('TBN',3)))
    for light in lights:
        diffuse=(normal@light).clip(0,1)
        h=lens.unit(v+light)
        spec=(np.sum(normal*h,1).clip(0,1)**p.gloss)*q[:,6]*p.strength
        radiance=rgb*(.28+diffuse[:,None])+spec[:,None]*diffuse[:,None]
        yield np.rint(colour_audit.srgb(radiance.clip(0,1))).astype('u1')


def load(out):
    views=json.loads((out/'views.json').read_bytes())
    arrays=defaultdict(list)
    groups=defaultdict(list)
    start=0
    for tag,report in views.items():
        with np.load(out/(tag+'.npz')) as data:
            for k in data.files:
                if k.startswith('mat_'):
                    groups[finish.substrate(k[4:])].append(data[k]+start)
                else:
                    arrays[k].append(data[k])
            end=start+len(data['idx'])
            report['range']=[start,end]
            start=end
    return views,{k:np.concatenate(v) for k,v in arrays.items()},groups


def paint(out,dds,part):
    views,data,groups=load(out)
    # A broad sweep about the vertical. Two endpoints and a mid shot
    # are retained at each cut, with the per-step errors measured separately.
    az=np.linspace(-2.65,.49,9,dtype='f')
    lights=lens.unit(np.stack([np.cos(az),np.sin(az),np.full_like(az,.34)],axis=1))
    for k in sorted(groups)[part[0]::part[1]]:
        rows=np.concatenate(groups[k])
        a,b,lod=sample_chain(k,dds,data['uv'][rows],data['foot'][rows])
        profile=finish.profiles[k]
        x,y=[np.stack(list(shade(data,rows,q,lights,profile))) for q in (a,b)]
        diff=x.astype('f')-y
        stats=dict(samples=len(rows),rms=float(np.sqrt(np.mean(diff**2))),
                   p95=float(np.percentile(abs(diff),95)),stepRMS=float(np.sqrt(np.mean(np.diff(diff,axis=0)**2))),
                   mipRange=np.percentile(lod,[5,50,95]).tolist(),lights=lights.tolist())
        np.savez(out/(k+'.npz'),x=x[[0,4,8]],y=y[[0,4,8]],stats=json.dumps(stats))
        print(k,len(rows),round(stats['rms'],2),flush=True)


def assemble(out,scratch):
    views,data,groups=load(out)
    size=len(data['idx'])
    result={'width':WIDTH,'height':HEIGHT,'views':views,'response':{},'sheets':{},
            'script':lens.digest(Path(__file__)),'lens':lens.digest(Path(lens.__file__))}
    reference,decoded=np.empty((2,3,size,3),'u1')
    counts=np.zeros(size,'i4')
    for k,runs in groups.items():
        rows=np.concatenate(runs)
        with np.load(out/(k+'.npz')) as d:
            reference[:,rows]=d['x']
            decoded[:,rows]=d['y']
            result['response'][k]=json.loads(str(d['stats']))
        np.add.at(counts,rows,1)
    if not (counts==1).all():
        raise ValueError('Incomplete or duplicate coverage')
    audit={}
    for file in sorted((scratch/'results').glob('*.json')):
        entry=json.loads(file.read_bytes())
        for name,digest in entry['files'].items():
            folder=scratch/'Data/textures/Argonia/Gideon' if name.endswith('.dds') else Path('materials')
            if lens.digest(folder/name)!=digest:
                raise ValueError(('Stale input',name))
        audit[file.stem]=entry
    if set(groups)-audit.keys():
        raise ValueError('Missing audit')
    labels=['width','colour','normalP95Degrees','maskRMS','sourceMeanAmplitude','decodedMeanAmplitude',
            'maxAxisRMS','maxAxisStepRMS','motionSampleCount']
    (out/'chains.json').write_text(json.dumps(dict(fields=labels,materials=audit),sort_keys=True)+'\n')
    result['chains']=lens.digest(out/'chains.json')
    for group,names in GROUPS.items():
        for mode in ['compare','sweep']:
            h=HEIGHT+22
            sheet=Image.new('RGB',(4*WIDTH,len(names)*h),'#172124')
            draw=ImageDraw.Draw(sheet)
            for j,name in enumerate(names):
                choices=[(0,reference,1,'source'),(0,decoded,1,'decoded'),(1,reference,1,'source'),(1,decoded,1,'decoded')]
                if mode=='sweep':
                    choices=[(cut,decoded,f,l) for cut in (0,1) for f,l in [(0,'left'),(2,'right')]]
                for i,(cut,buf,k,label) in enumerate(choices):
                    info=views[f'{group}-{j}-{cut}']
                    a,b=info['range']
                    rgb=np.full((WIDTH*HEIGHT,3),[151,177,187],'u1')
                    rgb[data['idx'][a:b]]=buf[k,a:b]
                    draw.text((i*WIDTH+4,j*h+3),info['host']+' / '+('far ' if cut else 'near ')+label)
                    sheet.paste(Image.fromarray(rgb.reshape(HEIGHT,WIDTH,3)),(i*WIDTH,j*h+22))
            path=out/(group+'-'+mode+'.jpg')
            sheet.save(path,quality=92,subsampling=0)
            result['sheets'][path.name]=lens.digest(path)
    (out/'sweep.json').write_text(json.dumps(result,sort_keys=True)+'\n')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('scratch',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('task',choices=['trace','paint','assemble'])
    cli.add_argument('--part',type=int,nargs=2,default=(0,1))
    args=cli.parse_args()
    if args.task=='trace':
        args.out.mkdir(parents=True,exist_ok=False)
        trace(args.out)
    elif args.task=='paint':
        if not 0<=args.part[0]<args.part[1]:
            raise ValueError('Bad partition')
        paint(args.out,args.scratch/'Data/textures/Argonia/Gideon',args.part)
    else:
        assemble(args.out,args.scratch)
