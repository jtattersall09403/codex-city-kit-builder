"""Native SSE readback and reproducible measured rigid-placement checks.
Actual field network draft grades are tested as transforms, no terrain installation.
"""
from collections import Counter
from pathlib import Path
from contextlib import chdir
from tempfile import TemporaryDirectory
from functools import partial
from math import pi,atan2
import argparse,hashlib,json,struct
import numpy as np
from uvpack import area2
from fabric import Fabric,frame
import finish,export,packcheck,site_export,roomkit,roomcheck
from headroom import RADIUS
from tools.navmesh.nif import Nif,SOLID_LAYERS
from cistern_probe import scene,hits
import field_culvert as stock
import field_culvert_review as check
UNIT=70.

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def aeq(a,b,atol=1e-7):return np.allclose(a,b,rtol=0,atol=atol)
def src_atlas(path,r):
    atlas=path/'atlas'
    assert all(sha(atlas/k)==v for k,v in r.items()),(atlas,r)
    return atlas

def dims(r):return (r['deckWidth'],r['waterWidth'],round(r['skew'],9))
def folder(C):return f'w{C.way:g}-c{C.water:g}-s{C.skew:.3f}'.replace('.','p')
def name(C):
    return f'FieldCrossW{int(round(C.way*100))}C{int(round(C.water*100))}S'+('N' if C.skew<0 else 'P')+str(abs(round(C.skew*1000000000)))
def build_plan():
    data=check.plan();cs=[stock.Crossing(*d) for d in sorted({dims(r) for r in data})]
    rows=[[name(stock.Crossing(*dims(r))),*r['xy'],r['waterZ'],r['yaw'],'Farm crossing',1,1,1] for r in data]
    return data,cs,rows

def alias_atlas(review,bykey,rows,tmp):
    """Stage exact reviewed physical stock with distinct base aliases.

    Fabric.key influences seeded metric relief. The canonical reviewed
    generator key is FieldCross for each dimensional coupon. Rename the
    *baked stock record* and concatenate its exact original grouped bytes.
    Never regenerate under a new name and silently inherit a prior review.
    """
    atlas=tmp/'atlas';atlas.mkdir()
    source={};model=dict(pieces={},layout=rows,surfaces={});counts=[]
    recreate=tmp/'recreate';recreate.mkdir()
    inputs={}
    for key,C in bykey.items():
        path=review/folder(C)
        p=json.loads((path/'proof.json').read_text())
        assert p['source']==sha(stock.__file__),(path,'review source changed')
        original=path/'build'/'atlas'
        if not original.exists():
            # Rebuild exact coupon when review archives omit temporary atlas.
            path=recreate/folder(C);check.coupon(path,C,False)
        old=src_atlas(path/'build',p['atlas']);old_model=json.loads((old/'city.json').read_text())
        info=old_model['pieces']['FieldCross']
        assert p['sockets']==info['sockets'],(path,'socket change')
        assert len(info['0']) and len(info['1'])
        F=[]
        for lod in (0,1):
            f=Fabric('FieldCross',lod,profile='game');stock.crossing(f,C);F.append(f.sockets)
        assert F[0]==F[1]==info['sockets']
        entry={k:v for k,v in info.items() if k not in ('0','1')}
        model['pieces'][key]=entry
        used={m for lod in (0,1) for m,start,n in info[str(lod)]}
        for m in sorted(used):
            assert model['surfaces'].setdefault(m,old_model['surfaces'][m])==old_model['surfaces'][m],(m,'material disagreement')
        inputs[key]=(old,info)
        source[key]=dict(canonicalFabricKey='FieldCross',alias=key,couponProof=sha(review/folder(C)/'proof.json'),atlasHashes=p['atlas'],partsDigest={},sourceStreams=p['streams'])
    for l in (0,1):
        with (atlas/f'city{l}.bin').open('wb') as out:
            for key,(old,info) in inputs.items():
                stamp=hashlib.sha256()
                entry=model['pieces'][key]
                entry[str(l)]=[]
                with (old/f'city{l}.bin').open('rb') as stream:
                    for m,offset,n in info[str(l)]:
                        stream.seek(offset);data=stream.read(n*32)
                        assert len(data)==n*32
                        entry[str(l)].append([m,out.tell(),n])
                        out.write(data);stamp.update(data)
                source[key]['partsDigest'][str(l)]=stamp.hexdigest()
        counts.append(sum(n//3 for key,*_ in rows for m,offset,n in model['pieces'][key][str(l)]))
    roomkit.write(atlas/'city.json',model)
    return model,counts,source

def meshcheck(path,key,info,geo,l,preset):
    n=Nif(path.read_bytes());data=path.read_bytes()
    parts,coll,layers=packcheck.decode(path) # independent decoder checks flags, opaque/cutout and texture names
    exp=Counter();errors={'positionUnits':0.,'normalComponent':0.,'uvRepeat':0.,'rgb':0,'tangentDotNormal':0.}
    for mat,offset,count in info[str(l)]:
        v=geo[l][offset//32:offset//32+count]
        q=parts[mat]
        assert len(q)==len(v)==count
        wanted=v[:,6:].copy();wanted[:,1]=1-wanted[:,1]
        actual=q['uv'].astype('f');diff=wanted-actual
        assert (area2(wanted.reshape(-1,3,2))*area2(actual.reshape(-1,3,2))>0).all(),(key,l,mat,'UV winding')
        painted='rgba' in q.dtype.names
        target=export.vertex_rgb(key,mat,v,preset)
        value=q['rgba'][:,:3] if painted else np.full((len(v),3),255,'u1')
        N=v[:,3:6]/np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
        values={'positionUnits':float(abs(v[:,:3]*UNIT-q['xyz']).max()),'normalComponent':float(abs(N-(q['normal']/127.5-1)).max()),'uvRepeat':float(abs(diff-np.rint(diff)).max()),'rgb':int(abs(target.astype(int)-value.astype(int)).max()),'tangentDotNormal':float(abs(np.sum((q['normal']/127.5-1)*(q['tangent']/127.5-1),axis=1)).max())}
        for k,e in values.items():errors[k]=max(errors[k],e)
        exp[mat]+=count//3
    assert set(exp)==set(parts)
    assert errors['positionUnits']<.002 and errors['normalComponent']<.009 and errors['uvRepeat']<.005 and errors['rgb']<=1 and errors['tangentDotNormal']<.015,(key,l,errors)
    assert len(coll)==(0 if l else 12*len(info['hulls']))
    assert set(layers)<=SOLID_LAYERS
    ce=site_export.error([] if l else info['hulls'],coll,np.ones(3))
    assert ce<=.05,(key,l,ce)
    shaders=[]
    for i,k in enumerate(n.types):
        if k!='BSTriShape':continue
        o=n.offsets[i];mat=n.strings[n.i32(o)].rstrip('0123456789')
        shader=n.offsets[n.i32(o+92)]
        flags=list(struct.unpack_from('<II',data,shader+16))
        gloss,*specular,strength=struct.unpack_from('<5f',data,shader+72)
        assert aeq([gloss,strength],finish.game(mat),1e-6)
        texture=n.offsets[n.i32(shader+40)]+4;tex=[]
        for _ in range(2):
            v=n.u32(texture);texture+=4;tex.append(data[texture:texture+v].decode());texture+=v
        shaders.append(dict(material=mat,flags=flags,gloss=gloss,specular=specular,strength=strength,textures=tex))
    return dict(filename=path.name,digest=sha(path),bytes=path.stat().st_size,triangles=sum(exp.values()),parts=dict(exp),collisionTriangles=len(coll),collisionLayers=sorted(map(int,set(layers))),collisionErrorUnits=ce,errors=errors,shaders=shaders),np.concatenate([q['xyz'].reshape(-1,3,3)/UNIT for q in parts.values()]),coll/UNIT

def socket_local(C):
    H,R=C.half,C.span
    return {
       'water-in': (C.pos(0,-H,0),(0,-1)),
       'water-out':(C.pos(0,H,0),(0,1)),
       'way-in':(C.pos(-R,0,.45),(-np.cos(C.skew),-np.sin(C.skew))),
       'way-out':(C.pos(R,0,.45),(np.cos(C.skew),np.sin(C.skew)))
    }

def sockets_check(C,S,ref,world):
    R=frame(-ref['yaw']);p=np.array(ref['position'])/UNIT
    expect=socket_local(C)
    assert len(S)==len(world)==len(expect)
    epos=eaxis=0.
    for row,W in zip(S,world,strict=True):
        kind,x,y,z,a=row
        P,A=expect[kind];axis=[np.sin(a),-np.cos(a),0]
        assert W['label']==kind and W['owner']==ref['id']
        assert aeq([x,y,z],P) and aeq(axis[:2],A),(kind,row,P,A)
        target=R@np.array(P)+p
        direction=R@[*A,0.]
        actual=np.array(W['position'])/UNIT
        ang=-W['yaw'];actual_axis=np.array([np.sin(ang),-np.cos(ang),0.])
        epos=max(epos,float(abs(actual-target).max()))
        eaxis=max(eaxis,float(abs(actual_axis-direction).max()))
    assert epos<1e-7 and eaxis<1e-7
    return dict(maxPositionError_m=epos,maxDirectionError=eaxis,count=len(S))

def network_check(d,sockets,network):
    """Reference network axes/centreline and grade at the actual socket XY.
    Planar mouth correspondence passes; vertical transition is explicitly open.
    """
    P=np.array(d['xy'])
    water=np.array(network['water'][d['water']]['xyz'],float)
    v=water[1,:2]-water[0,:2];v/=np.linalg.norm(v)
    path=np.array(next(r['xy'] for r in network['paths'] if r['id']==d['path']),float)
    starts,ends=path[:-1],path[1:]
    def foot(p,A,B):
        direction=B-A
        t=float(np.clip(np.dot(p-A,direction)/np.dot(direction,direction),0,1))
        return t,float(np.linalg.norm(p-(A+t*direction)))
    segment=min(zip(starts,ends),key=lambda ab:foot(P,*ab)[1])
    u=segment[1]-segment[0];u/=np.linalg.norm(u)
    if float(u@np.array([v[1],-v[0]]))<0:u=-u
    modes={}
    for q in sockets:
        role=q['label'];pos=np.array(q['position'])/UNIT
        isWater=role.startswith('water-'); sign=1 if role.endswith('-out') else -1
        actual=np.array([np.sin(-q['yaw']),-np.cos(-q['yaw'])]);expected=sign*(v if isWater else u)
        error=float(np.max(abs(actual-expected)))
        if isWater:
            T,xy=foot(pos[:2],water[0,:2],water[1,:2])
            level=float(water[0,2]+T*(water[1,2]-water[0,2]))
        else:
            xy=min(foot(pos[:2],a,b)[1] for a,b in zip(starts,ends));level=None
        assert error<1e-7 and xy<.001,(d['ordinal'],role,error,xy)
        row=dict(xyCentrelineDistance_m=xy,maxAxisError=error)
        if level is not None:
            row.update(draftWaterZ_m=level,stockWaterZ_m=float(pos[2]),draftMinusStockZ_m=float(level-pos[2]),requiresAuthoredJoin=True)
        modes[role]=row
    return modes

def samples(tri,C,label,R=np.eye(3),P=np.zeros(3)):
    # Test actual pose by rotating/translating both triangle corners and rays.
    # No terrain is in this isolated-stock scene.
    world=(tri@R.T)+P;S,holder=scene(world)
    H,w,B=C.half,C.water/2,C.span
    def cast(p,d):
        return hits(S,np.asarray(p)@R.T+P,np.asarray(d)@R.T)
    x,z=np.meshgrid(np.linspace(-w+.012,w-.012,31),np.linspace(-.18,.19,23))
    p=np.c_[x.ravel(),x.ravel()*C.k-H-.04,z.ravel()]
    bore=cast(p,[0,1,0]);blocked=int((bore<2*H+.06).sum())
    assert blocked==0,(name(C),label,'blockedBore',blocked)
    x,y=np.meshgrid(np.linspace(-B+.03,B-.03,73),np.linspace(-H+.022,H-.022,61))
    p=np.c_[x.ravel(),y.ravel()+C.k*x.ravel(),np.full(x.size,1.)]
    top=1-cast(p,[0,0,-1])
    assert np.isfinite(top).all() and .425<=top.min()<=top.max()<.46,(name(C),label,'deck',top.min(),top.max())
    q=np.array([C.pos(0,y,0) for y in np.linspace(-H+.03,H-.03,121)])
    d=cast(q,[0,0,-1]);u=cast(q,[0,0,1]);j1=cast(q,[-1,0,0]);j2=cast(q,[1,0,0])
    core=abs(np.linspace(-H+.03,H-.03,121))<H-abs(C.k)*w-.03
    jamb=max(float(np.max(np.abs(j[core]-w))) for j in (j1,j2))
    assert np.allclose(d,.22 if label=='collision' else .20,atol=.006)
    assert np.allclose(u,.22,atol=.006)
    assert jamb<.026,(name(C),label,jamb)
    # Finite walking prism tests across the deck plus two passing lanes where
    # nominal stock width accommodates both 0.457m-radius users. Sample support
    # well before the stock edge; terrain and approach joints are later work.
    paths={}
    for off in (0.,-.52,.52) if C.way>=2*(RADIUS+.52) else (0.,):
        local=np.array([C.pos(x,off/np.cos(C.skew),.45) for x in (-B+.08,B-.08)])
        path=local@R.T+P
        paths[f'passing{off:+.2f}']=path
    route=roomcheck.direct(world,paths)
    assert all(r['clear'] and r['supported'] and not r['missing'] and abs(r['floorError'])<.05 for r in route.values()),(name(C),label,route)
    return dict(bore=int(len(bore)),blocked=blocked,deck=int(len(top)),minHeight=float(top.min()),maxHeight=float(top.max()),soffitRange=[float(u.min()),float(u.max())],invertRange=[float(-d.max()),float(-d.min())],jambError=jamb,triangles=len(tri),route=route)

def compare(other,base):
    for k in ('bore','blocked','deck','triangles'):assert other[k]==base[k],(k,other[k],base[k])
    q=max(float(np.max(abs(np.asarray(other[k])-np.asarray(base[k])))) for k in ('minHeight','maxHeight','soffitRange','invertRange','jambError'))
    assert q<.002,(q,other,base)
    return q

def main(out,review,writer,root):
    data,cs,rows=build_plan()
    network=json.loads(check.NET.read_text())
    assert len(data)==40 and len(cs)==5
    assert json.loads((review/'plan.json').read_text())==data,'Network changed since visual checkpoint'
    bykey={name(C):C for C in cs}
    atlasmodel,counts,src=alias_atlas(review,bykey,rows,root)
    a=root/'atlas';geo=[np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8) for l in (0,1)]
    report=dict(scope='Exact canonical reviewed physical stock, aliased without triangle changes, and all measured draft-network rigid transforms. No installed terrain, native water, actual drainage continuity, NPC/player engine, or grade claim.',network=sha(check.NET),stock=sha(stock.__file__),reviewSource=sha(check.__file__),reviewPlan=sha(review/'plan.json'),writer=sha(writer),decoder=sha(__import__(Nif.__module__,fromlist=['__file__']).__file__),sources={k:sha(m.__file__) for k,m in [('packcheck',packcheck),('export',export),('site_export',site_export),('roomkit',roomkit),('roomcheck',roomcheck)]},atlas={k:sha(a/k) for k in ('city.json','city0.bin','city1.bin')},counts=counts,families={},instances=[])
    decoded={}
    with chdir(root):
        for f in (export.model_data,export.source,export.local_bounds,export.soil_recipe,packcheck.decode):f.cache_clear()
        export.writer=writer;export.out=root/'meshes'
        variants,refs=export.plan(True,model=atlasmodel)
        _,reg,sockets=site_export.placement_data(atlasmodel,'thorn-field-crossing-proof',np.zeros(3))
        assert len(variants)==5 and len(refs)==len(reg)==40 and len(sockets)==160
        order={v[0]:k for k,v in variants.items()}
        assert set(order)==set(bykey)
        for mesh,(key,scale,preset) in variants.items():
            assert np.all(scale==1)
            C=bykey[key];info=atlasmodel['pieces'][key]
            fs=[]
            for l in (0,1):
                f=Fabric('FieldCross',l,profile='game');stock.crossing(f,C);fs.append(f.sockets)
            assert fs[0]==fs[1]==info['sockets']
            decoded[key]={};rs={}
            for l,stream in enumerate(('near','mid')):
                r=export.bake(key,scale,l,preset);path=export.out/(r[0]+'.nif')
                q,vis,coll=meshcheck(path,key,info,geo,l,preset)
                assert (q['triangles'],q['collisionTriangles'])==(r[3],r[4])
                q.update(shapes=r[1],vertices=r[2],minHalfUVArea2=r[5]);rs[stream]=q
                decoded[key][stream]=vis
                if not l:decoded[key]['collision']=coll
            streams={s:samples(t,C,s) for s,t in decoded[key].items()}
            errors={s:compare(streams[s],src[key]['sourceStreams'][s]) for s in streams}
            report['families'][key]=dict(dimensions=[C.way,C.water,C.skew],instanceCount=sum(r['mesh']==mesh for r in refs),preset=preset,exported=rs,source=src[key],localStreams=streams,readbackVsSourceMax_m=errors,sockets=info['sockets'])
            print(key,rs['near']['triangles'],rs['mid']['triangles'],rs['near']['collisionTriangles'],'pass',flush=True)
        for n,(row,r,actual,d) in enumerate(zip(rows,refs,reg,data,strict=True)):
            key,x,y,z,yaw,*_=row;C=bykey[key]
            assert actual['ordinal']==n and actual['piece']==key==variants[r['mesh']][0]
            assert r['type']==actual['type']=='STAT'
            assert aeq(r['position'],actual['position']) and aeq(actual['position'],np.array([x,y,z])*UNIT)
            assert aeq(r['yaw'],actual['yaw']) and aeq(actual['yaw'],-yaw)
            selected=[s for s in sockets if s['owner']==actual['id']]
            receipt=sockets_check(C,report['families'][key]['sockets'],actual,selected)
            mouth=network_check(d,selected,network)
            R=frame(-actual['yaw']);P=np.array(actual['position'])/UNIT
            streams={s:samples(t,C,s,R,P) for s,t in decoded[key].items()}
            errors={s:compare(streams[s],report['families'][key]['localStreams'][s]) for s in streams}
            report['instances'].append(dict(ordinal=n,path=d['path'],water=d['water'],placement=actual,paintedMesh=r['mesh'],sockets=selected,socketProof=receipt,networkMouths=mouth,streams=streams,rigidTransformMaxDeviation_m=errors))
        report['summary']=dict(families=len(cs),instances=len(data),socketCount=len(sockets),socketMaxError=max(r['socketProof']['maxPositionError_m'] for r in report['instances']),socketAxisMaxError=max(r['socketProof']['maxDirectionError'] for r in report['instances']),streamCount=len(data)*3,boreRays=len(data)*3*713,deckRays=len(data)*3*4453,routeCount=sum(len(s['route']) for r in report['instances'] for s in r['streams'].values()),worstRigidError_m=max(max(r['rigidTransformMaxDeviation_m'].values()) for r in report['instances']),maxNetworkCentrelineError_m=max(v['xyCentrelineDistance_m'] for r in report['instances'] for v in r['networkMouths'].values()),maxDraftMouthGradeDifference_m=max(abs(v['draftMinusStockZ_m']) for r in report['instances'] for v in r['networkMouths'].values() if 'draftMinusStockZ_m' in v))
    out.write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    print('PASS:',report['summary'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--writer',type=Path,required=True)
    x=p.parse_args()
    with TemporaryDirectory() as d:main(x.out.resolve(),x.review.resolve(),x.writer.resolve(),Path(d))
