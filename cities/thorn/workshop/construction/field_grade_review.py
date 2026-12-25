"""Measured sloped crossing review. Uses exact previous network/native receipt."""
from pathlib import Path
from contextlib import chdir
from functools import partial
from math import cos,pi
import argparse,json,hashlib
import numpy as np
from fabric import Fabric,frame
from field_culvert import Crossing,prism,hull,crossing
from field_culvert_grade import Grade,graded_crossing,graded_prism
import field_culvert_review as old
from nif_crossings import meshcheck,network_check,aeq
from cistern_probe import scene,hits,triangles,digest
from thorn_lens import render
import roomkit,roomcheck,site_export,export,packcheck,thorn_water
from headroom import RADIUS
MATS=Path('work/Thorn/materials')
UNIT=70.
def gradefit(plan,native):
    data=old.plan()
    assert plan==data and len(data)==len(native['instances'])==40
    records=[]
    for d,r in zip(data,native['instances'],strict=True):
        assert d['ordinal']==r['ordinal'] and d['path']==r['path'] and d['water']==r['water']
        C=Crossing(d['deckWidth'],d['waterWidth'],round(d['skew'],9))
        m=r['networkMouths']
        I,O=[m[f'water-{s}']['draftMinusStockZ_m'] for s in ('in','out')]
        assert abs(I+O)<1e-7
        # Normalize only representational sub-nanometre differences; dimensions
        # and original identity stay explicit. Grade family rounded to 1 nm.
        I=round((I-O)/2,9)
        fit=Grade(C,I,-I)
        key='FieldCrossGradeW%dC%dS%s%dH%d'%(round(C.way*100),round(C.water*100),'N' if C.skew<0 else 'P',abs(round(C.skew*1e9)),round(I*1e9))
        records.append((d,r,key,fit))
    return records

def sample(t,fit,label,R=np.eye(3),P=np.zeros(3)):
    c=fit.crossing;H,w,B=c.half,c.water/2,c.span
    mesh=(t@R.T)+P;S,h=scene(mesh)
    def cast(p,d):
        return hits(S,np.asarray(p)@R.T+P,np.asarray(d)@R.T)
    # Water course rays along the inclined grade plane; air above the highest
    # surveyed water plane kept below the fixed slab underside.
    x,z=np.meshgrid(np.linspace(-w+.012,w-.012,31),np.linspace(-.18,min(.19,.22-fit.extreme-.015),23))
    y=x.ravel()*c.k-H-.04
    s=(1+fit.slope**2)**.5
    p=np.c_[x.ravel(),y,z.ravel()+fit.water(y)]
    bore=cast(p,[0,1/s,fit.slope/s]);blocked=int((bore<(2*H+.06)*s).sum())
    assert blocked==0,(label,'blockedBore',blocked)
    # Real clear horizontal upper throat, just below underside.
    xx,zz=np.meshgrid(np.linspace(-w+.016,w-.016,27),np.linspace(.17,.19,5))
    yy=xx.ravel()*c.k-H-.04
    air=cast(np.c_[xx.ravel(),yy,zz.ravel()],[0,1,0])
    assert np.all(air>=2*H+.06),(label,'airBore',fit)
    x,y=np.meshgrid(np.linspace(-B+.03,B-.03,73),np.linspace(-H+.022,H-.022,61))
    p=np.c_[x.ravel(),y.ravel()+c.k*x.ravel(),np.full(x.size,1.)]
    top=1-cast(p,[0,0,-1])
    assert np.isfinite(top).all() and .425<=top.min()<=top.max()<.46,(label,'deck',top.min(),top.max())
    # Independent cross-section through the real grade at centre and inner sides.
    x,y=np.meshgrid(np.linspace(-w+.025,w-.025,13),np.linspace(-H+.03,H-.03,121))
    physical=y.ravel()+c.k*x.ravel()
    q=np.c_[x.ravel(),physical,fit.water(physical)]
    d=cast(q,[0,0,-1]);u=cast(q,[0,0,1])
    assert np.allclose(d,.20,rtol=0,atol=.004),(label,'invert',float(d.min()),float(d.max()),fit)
    assert np.allclose(u,.22-q[:,2],rtol=0,atol=.004),(label,'soffit',u.min(),u.max(),fit)
    centre=np.array([c.pos(0,y,fit.water(y)) for y in np.linspace(-H+.04,H-.04,121)])
    l=cast(centre,[-1,0,0]);r=cast(centre,[1,0,0])
    core=abs(centre[:,1])<H-abs(c.k)*w-.04
    jamb=max(float(np.max(np.abs(j[core]-w))) for j in (l,r))
    assert jamb<.026,(label,'jamb',jamb,fit)
    # Water end/attachment/bearing using surface triangles sampled just inside
    # both measured sloping mouths over 21 points across their clear width.
    mouth=[]
    for sign in (-1,1):
        X=np.linspace(-w+.02,w-.02,21);Y=sign*(H-.006)+c.k*X
        base=fit.water(Y);q=np.c_[X,Y,base+.02]
        hit=cast(q,[0,0,-1])
        err=float(np.max(abs(hit-.22)));assert err<.004,(label,'mouth',err)
        mouth.append(err)
    # Jamb faces immediately beneath the slab and above the real invert at
    # each side. Hidden faces wholly embedded in the slab may be removed by
    # Fabric burial; the exposed vertical face must approach the slab/foot
    # without a new open joint. Sample independently by rays just inside the
    # skew's common cross-section and at both ends in its own frame.
    supports=[]
    ys=np.linspace(-H+abs(c.k)*w+.045,H-abs(c.k)*w-.045,121)
    for sign in (-1,1):
        localY=ys+c.k*sign*(w-.035)
        X=np.full(len(ys),sign*(w-.035))
        e=[]
        for band,Z in (('slab',np.full(len(ys),.215)),('foot',fit.water(localY)-.19)):
            D=cast(np.c_[X,localY,Z],[sign,0,0])
            assert np.isfinite(D).all() and D.max()<=.065,(label,'bearing',band,D.min(),D.max(),fit)
            e.append(dict(band=band,samples=len(D),distance=[float(D.min()),float(D.max())]))
        supports.append(e)
    paths={}
    for off in (0.,-.52,.52) if c.way>=2*(RADIUS+.52) else (0.,):
        p=np.array([c.pos(x,off/cos(c.skew),.45) for x in (-B+.08,B-.08)])
        paths[f'passing{off:+.2f}']=p@R.T+P
    route=roomcheck.direct(mesh,paths)
    assert all(r['clear'] and r['supported'] and not r['missing'] and abs(r['floorError'])<.05 for r in route.values()),(label,'route',route)
    return dict(bore=len(bore),airBore=len(air),blocked=blocked,deck=len(top),deckRange=[float(top.min()),float(top.max())],
                waterDepthSamples=len(d),minDepth=float(d.min()),maxDepth=float(d.max()),
                minFreeboard=float(u.min()),maxDepthError=float(abs(d-.20).max()),jambError=jamb,
                mouthError=max(mouth),support=supports,route=route,triangles=len(t))

def srcmesh(a,m,k,l):
    v=np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8)
    return np.concatenate([v[i//32:i//32+n,:3].reshape(-1,3,3) for _,i,n in m['pieces'][k][str(l)]])
def src_collision(a,m,k):
    return roomcheck.geometry(a,dict(m,layout=[[k,0,0,0,0,'Test',1,1,1]]),'collision')

def sockets_check(fit,S,ref,world,d,network):
    c=fit.crossing;H,R=c.half,c.span
    want={}
    for sign,s in ((-1,'in'),(1,'out')):
        v=fit.water(sign*H);want['water-'+s]=(c.pos(0,sign*H,v),[0,sign])
        want['invert-'+s]=(c.pos(0,sign*H,v-.20),[0,sign])
        want['way-'+s]=(c.pos(sign*R,0,.45),[sign*cos(c.skew),sign*np.sin(c.skew)])
    rot=frame(-ref['yaw']);P=np.array(ref['position'])/UNIT
    assert len(S)==len(world)==len(want)==6
    pos=axis=0.
    for r,W in zip(S,world,strict=True):
        role,x,y,z,a=r;t,v=want[role]
        assert W['label']==role and W['owner']==ref['id']
        assert aeq([x,y,z],t) and aeq([np.sin(a),-np.cos(a)],v)
        pos=max(pos,float(abs(rot@t+P-np.array(W['position'])/UNIT).max()))
        angle=-W['yaw']
        axis=max(axis,float(abs(rot@[*v,0.]-[np.sin(angle),-np.cos(angle),0.]).max()))
    assert pos<1e-7 and axis<1e-7
    mouth=network_check(d,[v for v in world if not v['label'].startswith('invert-')],network)
    err=max(abs(mouth[s]['draftMinusStockZ_m']) for s in ['water-in','water-out']);assert err<1e-7
    return dict(sockets=len(S),positionError=pos,axisError=axis,mouthError=err,network=mouth)

def main(out,plan,native,writer):
    out.mkdir(parents=True,exist_ok=True)
    data=gradefit(json.loads(plan.read_text()),json.loads(native.read_text()))
    bykey={k:g for _,_,k,g in data}
    rows=[[k,*d['xy'],d['waterZ'],d['yaw'],'Farm crossing',1,1,1] for d,r,k,g in data]
    net=json.loads(old.NET.read_text())
    root=out/'bake';m,counts=roomkit.bake(root,{k:partial(graded_crossing,g=g) for k,g in bykey.items()},rows,roomkit.read(MATS/'index.json'),interior=False)
    a=root/'atlas';geo=[np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8) for l in (0,1)]
    decoded={};report=dict(scope='Optional grade stock, exact old plan + native receipts; no LAND, native water or runtime.',source=digest(Path(__file__).with_name('field_culvert_grade.py')),olderNative=digest(native),plan=digest(plan),network=digest(old.NET),writer=digest(writer),families={},instances=[],counts=counts)
    with chdir(root):
        for f in (export.model_data,export.source,export.local_bounds,export.soil_recipe,packcheck.decode):f.cache_clear()
        export.writer=writer;export.out=root/'meshes';variants,refs=export.plan(True,model=m)
        _,reg,sockets=site_export.placement_data(m,'thorn-field-grade-proof',np.zeros(3))
        assert len(reg)==len(refs)==40 and len(sockets)==240
        for mesh,(key,scale,preset) in variants.items():
            g=bykey[key];entry=m['pieces'][key];r={};decoded[key]={}
            for l,stream in enumerate(('near','mid')):
                baked=export.bake(key,scale,l,preset);path=export.out/(baked[0]+'.nif')
                q,vis,coll=meshcheck(path,key,entry,geo,l,preset);r[stream]=q
                decoded[key][stream]=vis
                if l==0:decoded[key]['collision']=coll
            streams={s:sample(t,g,s) for s,t in decoded[key].items()}
            originals={s:sample(t,g,s) for s,t in [('near',srcmesh(a,m,key,0)),('mid',srcmesh(a,m,key,1)),('collision',src_collision(a,m,key))]}
            for s in streams:
                for field in ('minDepth','maxDepth','minFreeboard','maxDepthError','jambError','mouthError'):
                    assert abs(streams[s][field]-originals[s][field])<.001,(key,s,field)
            report['families'][key]=dict(dimensions=[g.crossing.way,g.crossing.water,g.crossing.skew],slope=g.slope,waterEnvelope=g.envelope(),exported=r,streams=streams,sourceStreams=originals,instanceCount=sum(k==key for _,_,k,_ in data),sockets=entry['sockets'])
            print(key,g.slope,r['near']['collisionTriangles'],flush=True)
        for (d,oldr,k,g),r in zip(data,reg,strict=True):
            S=[s for s in sockets if s['owner']==r['id']]
            p=sockets_check(g,m['pieces'][k]['sockets'],r,S,d,net)
            rot=frame(-r['yaw']);P=np.array(r['position'])/UNIT
            streams={s:sample(t,g,s,rot,P) for s,t in decoded[k].items()}
            report['instances'].append(dict(ordinal=d['ordinal'],key=k,pose=r,sockets=S,socketProof=p,streams=streams,waterEnvelope={**g.envelope(),'surfaceWorld':(np.array(g.envelope()['surface'])@rot.T+P).tolist(),'invertWorld':(np.array(g.envelope()['invert'])@rot.T+P).tolist()}))
    (out/'grade-native.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('PASS',len(bykey),len(report['instances']),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--plan',required=True,type=Path);p.add_argument('--native',required=True,type=Path);p.add_argument('--writer',required=True,type=Path)
    a=p.parse_args();main(a.out.resolve(),a.plan.resolve(),a.native.resolve(),a.writer.resolve())
