"""Stone trim for enclosed stair flights. Use only between continuous side cheeks."""
import numpy as np
from pathlib import Path
import json

PITCH=np.array([[-.184,-.187],[-.184,-.074],[-.184,-.062],[-.195,-.059],
                [-.202,-.051],[-.202,-.009],[-.195,-.0008],[-.183,0],[.183,0]])
def normals():
    d=np.diff(PITCH,axis=0)
    a=np.arctan2(d[:,1],d[:,0])
    angle=np.r_[a[0],.5*(a[:-1]+a[1:]),a[-1]]
    return np.column_stack([angle*0,-np.sin(angle),np.cos(angle)])
AXIS=normals()
LENGTH=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PITCH,axis=0),axis=1))]
LENGTH/=LENGTH[-1]
PAD=16
WIDTH=2048
HEIGHT=512
HALF=2.415
KEYS=['ProcessionTread','ProcessionBond']
def chart(j,side):
    return PAD,WIDTH-PAD,HEIGHT*(j*2+side)+PAD,HEIGHT*(j*2+side+1)-PAD

def master(src,key):
    p=json.loads((src/'city.json').read_text())['pieces'][key]
    return {m:np.memmap(src/'city0.bin','f','r',offset=o,shape=(n,8)) for m,o,n in p['0']}

def strip_samples(phase,side,start,count):
    """UV-centred ray origins and tangent frames for scanlines of one chart."""
    import trim_bake as tb
    x0,x1,y0,y1=chart(phase,side)
    row,col=np.indices((count,x1-x0)).reshape(2,-1)
    f=1-(row+start+.5)/(y1-y0)
    x=(side-1+(col+.5)/(x1-x0))*HALF
    idx=np.searchsorted(LENGTH,f)-1
    k=((f-LENGTH[idx])/(LENGTH[idx+1]-LENGTH[idx]))[:,None]
    yz=PITCH[idx]+(PITCH[idx+1]-PITCH[idx])*k
    tangent=np.tile([1.,0.,0.],(len(x),1))
    normal=tb.unit(AXIS[idx]*(1-k)+AXIS[idx+1]*k)
    return np.column_stack([x,yz]),np.stack([tangent,np.cross(normal,tangent),normal],axis=1)

def transfer(model,points,frame):
    """Keep the shallow cast. Retry misses through the open joints to the bed."""
    import trim_bake as tb
    good,pix=tb.project(model,points,frame,.009)
    missing=np.flatnonzero(~good)
    if len(missing):
        # The nominal paving slab is 92 mm thick. Only the first visible
        # surface underneath it may darken and fill a joint in this chart.
        ok,recess=tb.project(model,points[missing],frame[missing],.057)
        ids=missing[ok]
        good[ids]=True
        pix[ids]=recess[ok]
    return good,pix,len(missing)

def bake(src,source_maps,dest):
    import trim_bake as tb
    charts=[]
    out=np.empty((WIDTH,WIDTH,7),'f')
    images={}
    for j,key in enumerate(KEYS):
        groups=master(Path(src),key)
        for m in groups:
            if m not in images:images[m]=tb.maps(Path(source_maps),m)
        model=tb.Model(groups,images)
        for side in (0,1):
            x0,x1,y0,y1=chart(j,side)
            mask=np.zeros((y1-y0,x1-x0),bool)
            values=np.zeros((*mask.shape,7),'f')
            primary=0
            for a in range(0,len(mask),24):
                points,frame=strip_samples(j,side,a,min(len(mask)-a,24))
                good,pix,n=transfer(model,points,frame)
                primary+=n
                mask[a:a+24]=good.reshape(-1,x1-x0)
                values[a:a+24]=pix.reshape(-1,x1-x0,7)
            charts.append(dict(key=key,side=side,texels=int(mask.size),
                               primaryMisses=int(primary),residualMisses=int((~mask).sum())))
            print(key,side,'primary misses',primary,'residual',int((~mask).sum()),flush=True)
            if primary>.03*mask.size or mask.mean()<.997:raise ValueError('Check projection cage')
            out[y0-PAD:y1+PAD]=tb.dilate(values,mask,PAD)
    tb.save(out,dest,'steptile')
    return charts

def tread(phase,far=False,*,bearing=False):
    out=[]
    joints=.805*(np.arange(-3,3)+.5) if phase else .805*np.arange(-2,3)
    cols={}
    for side in (0,1):
        x0,x1,y0,y1=chart(phase,side)
        start,stop=HALF*(side-1),HALF*side
        stations={start,stop}
        if not far:
            for centre in joints:
                stations.update(t for t in (centre-.010,centre,centre+.010) if start<t<stop)
        n=len(stations)-1
        for i,x in enumerate(sorted(stations)):
            fraction=(x-start)/HALF
            q=PITCH.copy()
            if far:
                # Match the square far master. A bevel across a single long
                # panel loses the crest by 7–11 mm when looking up the flight.
                q[4]=(-.205,-.059)
                q[5]=(-.205,0.)
            else:
                t=x*2.79+phase
                q[:-1,0]+=.0013*np.sin(t)+.0009*np.sin(7.27*t)
                # Keep the load-bearing crest on datum under grazing views.
                rise=.0015*np.sin(4.41*t)+.00088*np.cos(8.6*t)
                q[3:,1]+=max(0.,rise) if bearing else rise
                if min(abs(x-joints))<1e-6:
                    q[3:7,0]+=.0052
                    q[5:,1]-=.0056
            cols[side,i]=np.column_stack([np.full(len(q),x),q,AXIS,np.full(len(q),(x0+(x1-x0)*fraction)/WIDTH),1-(y1-LENGTH*(y1-y0))/WIDTH])
        # Carry the rear arris below the landing's deepest mortar bed.
        # Use the bottom 33 mm of the vertical riser chart on the return.
        # Splitting its normals keeps the walking plane level. Recover
        # those two triangles by collapsing a short hidden lower bevel.
        def panels(col):
            if far:
                top=col[[5,8]].copy()
                top[0,3:]=col[7,3:]
                yield col[[0,4,5]]
                yield top
            else:
                yield col[[0,1,2,4,5,6,7,8]]
            turn=col[[8,8]].copy()
            turn[1,2]-=.033
            turn[:,3:6]=[0.,1.,0.]
            turn[:,7]=col[0,7]+np.array([0.,.033/.113])*(col[1,7]-col[0,7])
            yield turn
        for i in range(n):
            for left,right in zip(panels(cols[side,i]),panels(cols[side,i+1])):
                for a in range(len(left)-1):
                    out.extend([left[a],right[a],right[a+1],left[a],right[a+1],left[a+1]])
    return np.array(out,'f')

def _edges(faces):
    from collections import Counter
    return Counter((tuple(a),tuple(b)) for f in faces.reshape(-1,3,3) for a,b in zip(f,f[[1,2,0]]))

def bedded(phase,far=False,scale=4.):
    """Closed variant for a separately verified ground-bearing assembly.

    Both alternating profiles retain the game web below the projected finish.
    The new faces use the original oldstone scale in metres. Still require
    the cheeks, seats, hinge and pose tests of the complete installation.
    """
    from collections import Counter
    if phase not in (0,1) or not np.isfinite(scale) or scale<=0:
        raise ValueError('Expected a registered tread and positive stone scale')
    strip=tread(phase,far,bearing=True)
    points=strip[:,:3]
    # Extract seams after welding positions, ignoring UV and normal splits.
    sides=_edges(points)
    border=sides-Counter({(j,i):v for (i,j),v in sides.items()})
    xs=np.unique(points[:,0])
    lim=max(xs)
    bedding=[]
    for a,b in border:
        if a[0]==b[0]:
            if abs(a[0])!=lim:raise ValueError('open chart seam')
            centre=[a[0],0.,-.075]
            bedding.append([b,a,centre])
    foot=[]
    for x in xs:
        col=points[points[:,0]==x]
        front=col[np.argmin(col[:,2])]
        rearset=col[col[:,1]>.18]
        rear=rearset[np.argmin(rearset[:,2])]
        # Keep the original oldstone depth. Recess the lower return,
        # slightly inside the upper arrises and between the cheeks.
        toe=[x,-.174,-1.2155]
        heel=[x,.183,-1.2155]
        foot.append([front,toe,heel,rear])
        if abs(x)==lim:
            for u,v in zip(foot[-1],foot[-1][1:]):
                bedding.append([u,v,[x,0.,-.075]][::-1 if x<0 else 1])
    for l,r in zip(foot,foot[1:]):
        for a,b,c,d in zip(l,l[1:],r,r[1:]):
            bedding.extend([[a,b,c],[c,b,d]])
    f=np.asarray(bedding,'f')
    directed=_edges(np.vstack([points,f.reshape(-1,3)]))
    if any(v!=1 or directed[j,i]!=1 for (i,j),v in directed.items()):
        raise ValueError('open or nonmanifold step')
    normal=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    if not np.isfinite(normal).all():raise ValueError('collapsed support triangle')
    axis=abs(normal).argmax(axis=1)
    if np.any(normal[axis==0,0]*f[axis==0,0,0]<=0):raise ValueError('folded ear')
    uv=np.empty_like(f[:,:,:2])
    for idx,cols in enumerate([[1,2],[0,2],[0,1]]):
        uv[axis==idx]=f[axis==idx][:,:,cols]/scale
    body=np.concatenate([f,np.broadcast_to(normal[:,None,:],f.shape),uv],axis=2)
    return {'steptile':strip,'oldstone':body.reshape(-1,8)}

def compile_trial(site,output):
    """Derive a staging atlas and SSE meshes for every scale in a built site.

    The rear returns into the landing bed. The sides and underside still
    require the enclosing assembly. Audit with check_nosing.py before use.
    """
    import os
    import finish,soiling
    site=Path(site).resolve();output=Path(output).resolve()
    source=site/'atlas'
    d=json.loads((source/'city.json').read_text())
    refs=[r for r in d['layout'] if r[0] in KEYS]
    if not refs:raise ValueError('No bound treads')
    if 'MESH_OUT' in os.environ:raise ValueError('Unset MESH_OUT for the isolated trial')
    out=output/'atlas'
    out.mkdir(parents=True,exist_ok=False)
    if (output/'Data').exists():raise FileExistsError('Use an empty staging directory')
    finish.profiles['steptile']=finish.Finish(.94,.45,1,.37,13,.43,12,124)
    soiling.MATERIALS['steptile']=soiling.MATERIALS['patina']
    bake(source,site/'materials',output/'materials')
    pieces={k:{'hulls':d['pieces'][k]['hulls'],'sockets':d['pieces'][k]['sockets']} for k in KEYS}
    for lod in (0,1):
        with (out/f'city{lod}.bin').open('wb') as stream:
            for phase,k in enumerate(KEYS):
                v=tread(phase,lod)
                pieces[k][str(lod)]=[['steptile',stream.tell(),len(v)]]
                stream.write(v.astype('<f4').tobytes())
    (out/'city.json').write_text(json.dumps(dict(pieces=pieces,layout=refs,surfaces={'steptile':[1]})))
    prior=Path.cwd()
    try:
        os.chdir(output)
        import dds,export
        export.model_data.cache_clear()
        export.source.cache_clear()
        for normal in (False,True):dds.emit('steptile',normal)
        result=[]
        for key,scale in sorted({(r[0],tuple(r[6:]) or (1.,1.,1.)) for r in refs}):
            for lod in (0,1):
                row=export.bake(key,np.array(scale,float),lod)
                if row[1]!=1 or row[4]!=(0 if lod else 12):raise ValueError(row)
                result.append(row)
        original=sum(sum(n//3 for m,i,n in d['pieces'][r[0]]['0']) for r in refs)
        reduced=sum(pieces[r[0]]['0'][0][-1]//3 for r in refs)
        report=dict(references=len(refs),before=original,after=reduced,readback=result)
        Path('trial.json').write_text(json.dumps(report,indent=2))
        print(len(refs),original,reduced,len(result),'near and distant meshes read back')
    finally:
        os.chdir(prior)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('site',type=Path)
    ap.add_argument('out',type=Path)
    args=ap.parse_args()
    compile_trial(args.site,args.out)
