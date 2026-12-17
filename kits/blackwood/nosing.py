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

def tread(phase,far=False):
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
                q[3:,1]+=.0015*np.sin(4.41*t)+.00088*np.cos(8.6*t)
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
