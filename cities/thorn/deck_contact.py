"""Sample the installed Grain bridge across both approaches, drains and all seat lines."""
import argparse
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np

from PIL import Image,ImageDraw

import roomcheck
from thorn_lens import digest


def region(atlas,city,mode):
    """Select by transformed triangle, including Land and the throat of the gate."""
    groups=[]
    vertices=np.memmap(atlas/'city1.bin','<f4','r').reshape(-1,8)
    for key,x,y,z,a,group,u,t,w in city['layout']:
        if mode=='far':
            rot=(np.diag([u,t,w])@roomcheck.frame(a).T).astype('f')
            pos=np.array([x,y,z],'f')
            batches=[(vertices[i//32:i//32+n,:3]@rot+pos).reshape(-1,3,3)
                     for _,i,n in city['pieces'][key]['1'] if n]
        else:
            row=[key,x,y,z,a,group,u,t,w]
            batches=[roomcheck.geometry(atlas,dict(city,layout=[row]),mode)]
        for tri in batches:
            if not len(tri):continue
            if tri[:,:,0].max()<-15 or tri[:,:,0].min()>46:continue
            lo,hi=tri.min(1),tri.max(1)
            use=((lo<=[46,-72,2.6])&(hi>=[-15,-80,-.6])).all(1)
            if use.any():groups.append(tri[use])
    return np.concatenate(groups)


def cast(tri,x,y):
    scene=EmbreeScene()
    obj=TriangleMesh(scene,np.ascontiguousarray(tri,'f'))
    out=np.empty((len(x),len(y)),'f')
    for i in range(0,len(x),256):
        part=out[i:i+256]
        eye=np.empty(part.shape+(3,),'f')
        eye[:,:,0]=x[i:i+256,None]
        eye[:,:,1]=y-76
        eye[:,:,2]=.45
        eye=eye.reshape(-1,3)
        hit=scene.run(eye,np.tile(np.array([0,0,-1],'f'),(len(eye),1)),output=1)
        supported=(hit['geomID']>=0)&(hit['tfar']<=1.05)
        part[:]=np.where(supported,.45-hit['tfar'],np.nan).reshape(part.shape)
    return out


def stats(data):
    valid=np.isfinite(data)
    result=dict(samples=data.size,missing=int((~valid).sum()))
    if valid.any():
        mm=data[valid].astype(float)*1000
        result.update(minMM=round(float(mm.min()),3),maxMM=round(float(mm.max()),3),
                      absMM=np.round(np.percentile(abs(mm),[50,95,99,100]),3).tolist(),
                      over50=int((abs(mm)>50).sum()),over100=int((abs(mm)>100).sum()))
    return result


def report(z):
    return {**{k:stats(v) for k,v in z.items()},
            **{a+'-'+b:stats(z[a]-z[b]) for a,b in
               [('render','collision'),('far','collision'),('far','render')]}}


def margins(tri,seams):
    """Probe the outer stones at 0.25 mm along and 2 mm across both sides."""
    levels=np.arange(2820,3161,2)/1000.
    y=np.r_[-levels[::-1],levels]
    offsets=np.arange(-24,25)/4000.
    x=(seams[:,None]+offsets).ravel()
    section=cast(tri,x,y)
    details={}
    for side,mask in [('south',y<0),('north',y>0)]:
        z=section[:,mask].reshape(len(seams),len(offsets),-1)
        def missing(values):
            return int((~np.isfinite(values)|(values<-.25)).sum())
        def end(row,mask):
            # Include the exact end seam in the bridge, not in its approach.
            return dict(samples=row[mask].size,below250OrAbsent=missing(row[mask]),
                        onLine=missing(row[offsets==0]),outside=missing(row[~mask]))
        details[side]=dict(samples=z[1:-1].size,below250OrAbsent=missing(z[1:-1]),
                           byJoint={str(k):missing(v) for k,v in zip(seams[1:-1],z[1:-1])},
                           west=end(z[0],offsets>=0),east=end(z[-1],offsets<=0))
    return details


def picture(tri):
    """Plan strips over the south margin, north up. Dimensions stay in metres."""
    deck=cast(tri,np.arange(8005,12000,10)/1000.,np.arange(-2415,2420,10)/1000.)
    drain=cast(tri,np.arange(8801,9600,2)/1000.,np.arange(-2810,-2409)/1000.)
    stone=cast(tri,np.arange(120000-200,120000+200)/10000.,np.arange(-3190,-2789)/1000.)
    return deck,drain,stone


def colour(z):
    """White coping, orange crown, grey datum, blue recess, black below range."""
    colours=[(40,111,160),(168,187,190),(241,141,53),(253,238,198)]
    limits=[-.05,0.,.03,.21]
    rgb=np.stack([np.interp(z,limits,c) for c in zip(*colours)],axis=-1)
    rgb[~np.isfinite(z)|(z<-.25)]=[8,11,23]
    return Image.fromarray(rgb[::-1].astype('uint8'))


def draw(rows,path):
    img=Image.new('RGB',(1280,738),'#14252d')
    d=ImageDraw.Draw(img)
    d.text((20,12),'Grain bridge   /   installed first surface above -250 mm     |     blue -50 mm     grey 0     orange +30 mm     ivory +210 mm     black below range or missed',fill='white',font_size=16)
    for i,(label,parts) in enumerate(rows.items()):
        for j,z in enumerate(parts):
            x=20+420*i
            y=80+214*j
            caption=['Tread, x 8 to 12 m','South grate, x 8.80 to 9.60 m','South coping, x 11.98 to 12.02 m'][j]
            d.text((x,y-22),label.title()+'   /   '+caption,fill='white',font_size=15)
            img.paste(colour(z.T).resize((400,180),Image.Resampling.NEAREST),(x,y))
    img.save(path)


def check(atlas,image):
    city=roomcheck.read(atlas/'city.json')
    seats=sorted(row[1] for row in city['layout'] if row[5]=='Grain bridge' and row[0]=='Causeway')
    if seats!=list(range(-6,40,4)):raise ValueError('Unexpected deck intervals')
    seams=np.arange(-8,41,4)
    x=np.unique(np.r_[np.arange(-13995,45000,10),seams*1000,seams*1000-1,seams*1000+1])/1000
    y=np.arange(-158,159)/50
    deck=(x>=-8)&(x<=40)
    centre=abs(y)<=1.7
    bands=dict(tread=(deck,abs(y)<=2.42),drain=(deck,(abs(y)>=2.44)&(abs(y)<=2.76)),
               coping=(deck,abs(y)>=2.82),west=(x<-8,centre),east=(x>40,centre))
    lines={str(offset):[[-14,-76+offset,0],[45,-76+offset,0]] for offset in (-1.4,0,1.4)}
    data,walk,edges,pics={},{},{},{}
    for mode in ('render','far','collision'):
        tri=region(atlas,city,mode)
        data[mode]=cast(tri,x,y)
        walk[mode]=roomcheck.direct(tri,lines)
        edges[mode]=margins(tri,seams)
        pics[mode]=picture(tri)
    draw(pics,image)
    def crop(i,j):
        return {k:v[np.ix_(i,j)] for k,v in data.items()}
    joins={}
    for seat in seams:
        ids=np.searchsorted(x,[seat-.001,seat,seat+.001])
        row=crop(ids,centre if seat in (-8,40) else abs(y)<=2.42)
        joins[str(seat)]=dict(levels=report(row),
            across2mm={k:stats(v[-1]-v[0]) for k,v in row.items()})
    return dict(edges=edges,image=digest(image),script=digest(Path(__file__)),atlas=[digest(atlas/p) for p in
                ('city.json','city0.bin','city1.bin')],walk=walk,joins=joins,
                bands={k:report(crop(i,j)) for k,(i,j) in bands.items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.write_text(json.dumps(check(args.atlas,args.out.with_suffix('.png')),indent=1,allow_nan=False)+'\n')
