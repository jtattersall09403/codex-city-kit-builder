"""Compare a proposed tread strip with a packed city, retaining its abutments.

Run python src/check_nosing.py atlas --out /tmp/flight.json. Optionally
pass --trial path/to/staged/atlas to inspect actual exported trial streams.
Positions and ranges are in metres, and all step poses include model scales.
"""
from pathlib import Path
from collections import Counter
import json,argparse
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame
from screenray import rays,first
import nosing as n

class Atlas:
    def __init__(self,path,lod):
        d=json.loads((path/'city.json').read_bytes())
        self.refs=d['layout']
        self.groups={k:r[str(lod)] for k,r in d['pieces'].items()}
        self.buf=np.memmap(path/f'city{lod}.bin','<f4','r').reshape(-1,8)
    def vertices(self,key):
        for _,i,c in self.groups[key]:
            if c:yield self.buf[i//32:i//32+c,:3]

class Cloud:
    def __init__(self,atlas,lod,trial=None,context=False,replace=True):
        self.scene=EmbreeScene()
        tris=[];tags=[];boxes={}
        self.refs=[r for r in atlas.refs if r[0] in n.KEYS]
        if not self.refs:raise ValueError('No steps')
        poses=np.array([r[1:4] for r in self.refs])
        center=(poses.max(0)+poses.min(0))/2
        span=np.ptp(poses,0)/2+[5,4,3]
        if trial and self.refs!=trial.refs:raise ValueError('Different tread placements')
        keys=[r[0] for r in atlas.refs]
        self.keys=np.array(keys+['sky'],object)
        self.isstep=np.isin(self.keys,n.KEYS)
        for rid,(k,x,y,z,a,_,*s) in enumerate(atlas.refs):
            if not context and not k.startswith('Procession'):continue
            R=frame(a)
            if k in n.KEYS and replace:
                parts=trial.vertices(k) if trial else [n.tread(n.KEYS.index(k),lod)[:,:3]]
            else:parts=atlas.vertices(k)
            for j,v in enumerate(parts):
                if not k.startswith('Procession'):
                    if (k,j) not in boxes:boxes[k,j]=np.stack([v.min(0),v.max(0)])
                    lo,hi=boxes[k,j]
                    delta=(lo+hi)*.5*s@R.T+[x,y,z]-center
                    if (abs(delta)>span+abs(R)@((hi-lo)*.5*s)).any():continue
                poly=(v*s@R.T+[x,y,z]).reshape(-1,3,3)
                if not k.startswith('Procession'):
                    poly=poly[(abs(poly.mean(1)-center)<np.ptp(poly,axis=1)+span).all(1)]
                if not len(poly):continue
                tris.append(poly.astype('f'))
                tags.append(np.full(len(poly),rid,'i'))
        self.tags=np.r_[np.concatenate(tags),-1]
        self.tri=np.concatenate(tris)
        self.mesh=TriangleMesh(self.scene,self.tri)

    def cast(self,o,d,faces=False):
        h=self.scene.run(np.ascontiguousarray(o,'f'),np.ascontiguousarray(d,'f'),output=1)
        i=h['primID']
        tag=self.tags[i]
        if not faces:return tag,h['tfar']
        e=self.tri[i,1:]-self.tri[i,:1]
        back=((np.cross(e[:,0],e[:,1])*d).sum(1)>0)&(tag>=0)
        return tag,h['tfar'],back

def contacts(model):
    high=Counter();ct=Counter()
    for i,(k,x,y,z,a,_,*s) in enumerate(model.refs):
        R=frame(a)
        def shoot(p,dir):
            o=(p*s)@R.T+[x,y,z]
            d=np.broadcast_to(R@dir,o.shape)
            return model.cast(o,d)
        u,v=np.meshgrid(np.arange(-2.439,2.44,.005),np.arange(-.186,.192,.002))
        u=u.ravel();v=v.ravel()
        tag,dist=shoot(np.stack([u,v,u*0+1.8],1),[0,0,-1])
        h=1.8*s[2]-dist
        valid=(abs(u*s[0])<1.93)&(abs(v)<.137)
        tall=valid&(h>.012)
        if tall.any():
            high.update(model.keys[tag[tall]].tolist())
            m=abs(u[tall]*s[0]).min()
            ct['minimum_clear_half']=min(ct.get('minimum_clear_half',10.),float(m))
        ct['down']+=len(h)
        ct['drops']+=int((h<-.175).sum())
        ct['low']+=int((valid&(h<-.012)).sum())
        yy,zz=np.meshgrid(np.arange(-.205,.184,.002),np.arange(-.186,.005,.002))
        for sign in (-1,1):
            source=np.stack([yy*0+sign*3.15,yy,zz],2).reshape(-1,3)
            tag,d=shoot(source,[-sign,0,0])
            margin=(3.15-n.HALF)*s[0]-d
            ct['side']+=len(d)
            ct['exposed']+=int((margin<0).sum())
            ct['least_side_cover']=min(ct.get('least_side_cover',10.),float(margin.min()))
            if np.any(margin<0):
                q=source[margin<0]
                print('uncovered',i,sign,len(q),q.min(0),q.max(0),Counter(model.keys[tag[margin<0]]))
    return dict(ct,raised=dict(high))

def flights(refs):
    # Ordered by the same local +Y, counting changes of bearing/landing.
    starts=[0]
    for i,(p,q) in enumerate(zip(refs,refs[1:]),1):
        step=np.subtract(q[1:4],p[1:4])@frame(p[4])
        if abs(step[0])>.005 or not .302<step[1]<.460 or not .12<step[2]<.18:
            starts.append(i)
    return list(zip(starts,starts[1:]+[len(refs)]))

def back(model):
    """Aim through the rear edge of each last step at four gradients.

    Screen out origins beneath the upper walk. The steep rays should meet
    the landing, coping return or tread itself. On shallow rays a legitimate
    hit can be well behind the crest so check for back faces separately.
    """
    ct=Counter()
    for _,end in flights(model.refs):
        k,x,y,z,a,_,*s=model.refs[end-1]
        u,v=np.meshgrid(np.arange(-1.8,1.8,.003),np.arange(-.028,.009,.0004))
        cross=np.stack([u,u*0+.183,v],2).reshape(-1,3)*s
        R=frame(a)
        for slope in (.08,.45,1.,4.):
            D=np.array([0.,-1.,-slope])
            origin=cross-.049*D
            p=origin[origin[:,2]>.0032]@R.T+[x,y,z]
            tag,d,b=model.cast(p,np.broadcast_to(R@D,p.shape),True)
            ct['rays']+=len(d)
            ct['sky']+=int((tag==-1).sum())
            ct['backface']+=int((b&model.isstep[tag]).sum())
            if slope>=1:ct['passed_bed']+=int((d>.090).sum())
    return dict(ct)

def exact(model,o,d):
    # On a shared arris single precision can select the hidden face first.
    # Retry only ambiguous hits and keep the frontmost float64 intersection.
    best=None
    for i in range(0,len(model.tri),65536):
        hit=first(model.tri[i:i+65536].astype(float),o,d,near=0.)
        if hit and (not best or hit[0]<best[0]):best=hit[0],model.tags[i+hit[1]],hit[2]
    if best is None:return 1.e37,-1,False
    return best

def views(src,trial):
    """Compare five matching views through each end, flare and middle."""
    from scipy.ndimage import maximum_filter
    indices=[]
    for j,(start,stop) in enumerate(flights(src.refs)):
        offsets=(0,4,14,stop-start-7) if j else (0,1,4,10,20)
        indices+=sorted(set([start+q for q in offsets if 0<=q<stop-start]+[stop-1]))
    w,h=426,250
    y,x=np.indices((h,w))
    xy=np.column_stack([x.ravel(),y.ravel()])
    angles=[([0,-1.1,1.1],[0,.5,0]),([0,.96,1.95],[0,-.5,0]),
            ([1.76,-1,.13],[1.69,.3,0]),([-1.76,.8,.48],[-1.65,-.3,-.15]),
            ([0,0,4],[0,0,0])]
    ct=Counter()
    for i in indices:
        k,x,y,z,a,_,*s=src.refs[i]
        def at(p):return np.array(p)@frame(a).T+[x,y,z]
        for j,(eye,t) in enumerate(angles):
            o,d=rays([at(eye),at(t),22 if j!=4 else -6.4],xy,(w,h))
            left,u=src.cast(o,d)
            right,v,b=trial.cast(o,d,True)
            for index in np.flatnonzero(b&trial.isstep[right])[:8]:
                v[index],right[index],b[index]=exact(trial,o[index],d[index])
                ct['retraced']+=1
            was=src.isstep[left];isnow=trial.isstep[right]
            misses=was&(right<0)
            ct['views']+=1
            ct['pixel_hits']+=int(was.sum())
            ct['changes_40mm']+=int(((was|isnow)&(abs(v-u)>.04)).sum())
            ct['losses_180mm']+=int((was&(v-u>.18)).sum())
            ct['sky']+=int(misses.sum())
            ct['backface']+=int((b&isnow).sum())
            if misses.any():
                crest=maximum_filter((left<0).reshape(h,w),5).ravel()
                ct['inside_sky']+=int((misses&~crest).sum())
                print('Sky on step',i,'view',j,int(misses.sum()),'interior',int((misses&~crest).sum()))
    return dict(ct)

def projection(atlas):
    """Trace both stages of the cage without loading maps. Report where
    the nearest-texel fallback acts in the exposed span of each chart."""
    import trim_bake
    from scipy.ndimage import distance_transform_edt
    report=[]
    for j,key in enumerate(n.KEYS):
        model=trim_bake.Model(n.master(atlas,key),{})
        for side in range(2):
            x0,x1,y0,y1=n.chart(j,side)
            mask=np.zeros((y1-y0,x1-x0),bool)
            counts=Counter()
            joints=np.zeros_like(mask)
            for a in range(0,len(mask),24):
                p,F=n.strip_samples(j,side,a,min(len(mask)-a,24))
                N=F[:,2]
                def misses(p,v,r):
                    h=model.scene.run(np.ascontiguousarray(p+v*r,'f'),np.ascontiguousarray(-v,'f'),output=1)
                    return (h['geomID']<0)|(h['tfar']>=2.8*r)
                ids=np.flatnonzero(misses(p,N,.009))
                failed=ids[misses(p[ids],N[ids],.057)]
                x,y,z=p[failed].T
                ends=abs(x)>n.HALF-.020
                heel=(~ends)&(y>.168)
                exterior=(~ends)&(y<=.168)
                offset=abs((x/.805-.5*j)-np.round(x/.805-.5*j))*.805
                joints[a:a+24].reshape(-1)[failed[exterior]]=True
                counts['away_from_joints']+=int((exterior&(offset>.012)).sum())
                counts.update(dict(primary=len(ids),residual=len(failed),side=int(ends.sum()),
                                   rear=int(heel.sum()),exposed=int(exterior.sum())))
                mask[a:a+24].reshape(-1)[failed]=True
            sizes=distance_transform_edt(mask)
            report.append(dict(key=key,chart=side,texels=mask.size,max_fallback_px=float(sizes.max()),max_exposed_px=float(sizes[joints].max(initial=0.)),**counts))
    return report

def check(atlaspath,trialpath=None):
    result=[]
    for lod in (0,1):
        atlas=Atlas(atlaspath,lod)
        trial=Atlas(trialpath,lod) if trialpath else None
        m=Cloud(atlas,lod,trial)
        row=dict(lod=lod,steps=len(m.refs),contact=contacts(m),rear=back(m))
        print(row,flush=True)
        row['angles']=views(Cloud(atlas,lod,context=True,replace=False),
                            Cloud(atlas,lod,trial,context=True))
        print(row['angles'],flush=True)
        result.append(row)
    return result

def passed(r):
    c,b,v=r['contact'],r['rear'],r['angles']
    return (not (c['drops'] or c['low'] or c['exposed'] or b['sky'] or
                 b['backface'] or b['passed_bed'] or v['sky'] or v['backface'])
            and c.get('minimum_clear_half',2.)>1.8 and v['pixel_hits']>0)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('atlas',type=Path)
    a.add_argument('--trial',type=Path)
    a.add_argument('--out',type=Path)
    args=a.parse_args()
    cage=projection(args.atlas)
    print(cage,flush=True)
    report=check(args.atlas,args.trial)
    if args.out:args.out.write_text(json.dumps(dict(cage=cage,geometry=report),indent=2)+'\n')
    if not all(map(passed,report)):raise SystemExit('Tread exposure or clearance failure')
    if any(r['away_from_joints'] or r['max_exposed_px']>3. or
           r['residual']>.003*r['texels'] for r in cage):
        raise SystemExit('Unexplained gaps in tread projection')
