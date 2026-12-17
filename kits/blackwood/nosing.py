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

def bake(src,source_maps,dest):
    import trim_bake as tb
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
            for a in range(0,len(mask),24):
                grid=np.indices((min(24,len(mask)-a),x1-x0)).reshape(2,-1)
                f=1-(grid[0]+a+.5)/(y1-y0)
                x=(side-1+(grid[1]+.5)/(x1-x0))*HALF
                idx=np.searchsorted(LENGTH,f)-1
                yz=PITCH[idx]+(PITCH[idx+1]-PITCH[idx])*((f-LENGTH[idx])/(LENGTH[idx+1]-LENGTH[idx]))[:,None]
                tangent=np.tile([1.,0.,0.],(len(x),1))
                k=((f-LENGTH[idx])/(LENGTH[idx+1]-LENGTH[idx]))[:,None]
                normal=tb.unit(AXIS[idx]*(1-k)+AXIS[idx+1]*k)
                b=np.cross(normal,tangent)
                frame=np.stack([tangent,b,np.cross(tangent,b)],axis=1)
                good,pix=tb.project(model,np.column_stack([x,yz]),frame,.009)
                mask[a:a+24]=good.reshape(-1,x1-x0)
                values[a:a+24]=pix.reshape(-1,x1-x0,7)
            print(key,side,'miss rate',1-mask.mean(),flush=True)
            if mask.mean()<.97:raise ValueError('Check projection cage')
            out[y0-PAD:y1+PAD]=tb.dilate(values,mask,PAD)
    tb.save(out,dest,'steptile')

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
            # Correlated settlement of front and rear edges. Preserve top datum.
            t=x*2.79+phase
            q=PITCH.copy()
            q[:-1,0]+=.0013*np.sin(t)+.0009*np.sin(7.27*t)
            q[3:,1]+=.0015*np.sin(4.41*t)+.00088*np.cos(8.6*t)
            if not far and min(abs(x-joints))<1e-6:
                q[3:7,0]+=.0052
                q[5:,1]-=.0056
            cols[side,i]=np.column_stack([np.full(len(q),x),q,AXIS,np.full(len(q),(x0+(x1-x0)*fraction)/WIDTH),1-(y1-LENGTH*(y1-y0))/WIDTH])
        for i in range(n):
            left,right=cols[side,i],cols[side,i+1]
            indices=[0,4,5,7,8] if far else range(len(left))
            for a,b in zip(indices,indices[1:]):
                for p,q,r in [(left[a],right[a],right[b]),(left[a],right[b],left[b])]:
                    out.extend([p,q,r])
    return np.array(out,'f')

def compile_trial(site,output):
    """Derive a staging atlas and SSE meshes for every scale in a built site.

    This cut is open at the sides and back. Keep the source supports until
    the trial has been audited between the actual abutments and at both ends.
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
