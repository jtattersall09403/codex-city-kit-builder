"""Real native writer/independent decoder proof of conditional dry overflow stock.
Run from workshop root under game profile, no project installation.
"""
import argparse,os,json,hashlib,struct,functools
from contextlib import chdir
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import roomkit,roomcheck,market_overflow as o
import packcheck,export,site_export,finish
from tools.navmesh.nif import Nif,SOLID_LAYERS
from uvpack import area2
from fabric import Fabric,frame
from probe_overflow import factory,measure,scene,hits,seg,MATS

UNIT=70.
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def error(checks):
    return any(checks[k] for k in ('entryBlocked','shaftBlocked','tailBlocked')) or any(p['blocked'] for p in checks['pipeRoutes'])
def shader_info(path):
    data=path.read_bytes();n=Nif(data);out=[]
    for i,k in enumerate(n.types):
        if k!='BSTriShape':continue
        offset=n.offsets[i];label=n.strings[n.i32(offset)];m=label.rstrip('0123456789')
        sp=n.offsets[n.i32(offset+92)]
        flags=list(struct.unpack_from('<II',data,sp+16));shine,*spec,strength=struct.unpack_from('<5f',data,sp+72)
        assert np.allclose([shine,strength],finish.game(m),atol=1e-6)
        tex=n.offsets[n.i32(sp+40)]+4;names=[]
        for _ in range(2):
            length=n.u32(tex);tex+=4;names.append(data[tex:tex+length].decode());tex+=length
        out.append(dict(mat=m,flags=flags,gloss=shine,specular=spec,strength=strength,textures=names))
    return out
def meshcheck(path,info,lod,geo,key,preset):
    parts,coll,layers=packcheck.decode(path)
    exp=Counter()
    peak={'positionUnits':0.,'normalComponent':0.,'uvRepeat':0.,'rgb':0,'tangentDotNormalMax':0.}
    for m,start,n in info[str(lod)]:
        src=geo[lod][start//32:start//32+n]
        q=parts[m]
        assert len(src)==len(q),(key,m,lod,len(src),len(q))
        wanted=src[:,6:].copy();wanted[:,1]=1-wanted[:,1]
        actual=q['uv'].astype('f');diff=wanted-actual
        assert (area2(wanted.reshape(-1,3,2))*area2(actual.reshape(-1,3,2))>0).all(),(key,m,lod)
        vals={'positionUnits':float(abs(src[:,:3]*UNIT-q['xyz']).max()),
            'normalComponent':float(abs(src[:,3:6]/np.linalg.norm(src[:,3:6],axis=1,keepdims=True)-(q['normal']/127.5-1)).max()),
            'uvRepeat':float(abs(diff-np.rint(diff)).max()),
            'rgb':int(abs(export.vertex_rgb(key,m,src,preset).astype(int)-q['rgba'][:,:3].astype(int)).max()),
            'tangentDotNormalMax':float(abs(np.sum((q['normal']/127.5-1)*(q['tangent']/127.5-1),axis=1)).max())}
        for k,v in vals.items():peak[k]=max(peak[k],v)
        exp[m]+=n//3
    assert set(exp)==set(parts)
    assert peak['positionUnits']<.002 and peak['normalComponent']<.009 and peak['uvRepeat']<.005 and peak['rgb']<=1,(key,lod,peak)
    assert len(coll)==(0 if lod else 12*len(info['hulls']))
    assert set(layers)<=SOLID_LAYERS
    ce=site_export.error([] if lod else info['hulls'],coll,np.ones(3))
    assert ce<=.05,(key,lod,ce)
    return dict(sha256=sha(path),filename=path.name,bytes=path.stat().st_size,renderTriangles=sum(exp.values()),parts=dict(exp),collisionTriangles=len(coll),collisionLayers=sorted(map(int,set(layers))),collisionErrorUnits=ce,errors=peak,shaders=shader_info(path)),np.concatenate([v['xyz'].reshape(-1,3,3)/UNIT for v in parts.values()]),coll/UNIT
def sample_line(scene,points):
    return seg(scene,points)
def jointfit(tri,p):
    S,m=scene(tri)
    dist,D,N=o._align(p.route)
    # Bore rectangle samples, closer to its actual boundaries than earlier
    # coarse ray grid; portions near slab interfaces are measured separately.
    seams={}
    # Shaft collar, straight conduit and mitred elbow, inlet through pit wall
    # to inside the cavity. The 16mm nominal side margin and 20mm height margin
    # allow collision triangle and joint tolerances without falsely claiming
    # full fluid volume or structural load.
    u=(p.target-p.route[-2]);u/=np.linalg.norm(u)
    paths={
       'shaftExit':np.array([p.route[0]-D[0]*.040,p.route[0],p.route[0]+D[0]*.060]),
       'elbow':np.array([p.route[1]-D[0]*.065,p.route[1],p.route[1]+D[1]*.065]),
       'pitEntry':np.array([p.route[-1]-D[1]*.075,p.route[-1]-D[1]*.018,p.route[-1]+u*.028])
    }
    sd={'shaftExit':np.array([-.04,0,.06]), 'elbow':np.array([dist[1]-.065,dist[1],dist[1]+.065]), 'pitEntry':np.array([dist[-1]-.075,dist[-1]-.018,dist[-1]+.028])}
    ns={'shaftExit':np.tile(N[0],(3,1)), 'elbow':N, 'pitEntry':np.tile(N[-1],(3,1))}
    for key,path in paths.items():
        d=sd[key];v=ns[key];fail=[]
        for x in np.linspace(-.064,.064,9):
            for z in np.linspace(.02,.10,9):
                q=np.column_stack((path+v*x,o.START_INVERT-o.GRADE*d+z))
                b=seg(S,q)
                if b:fail.append(dict(transverse=float(x),height=float(z),blocked=b))
        seams[key]={'paths':81,'segments':162,'failures':fail}
    # Continuous lined conduit enclosure, sampled ± across and vertically
    # at twelve sections per segment, avoiding the intentional open drop and pit.
    sampler=[]
    for i,(A,B) in enumerate(zip(p.route,p.route[1:])):
        u=D[i];normal=np.array([-u[1],u[0]])
        for t in np.linspace(.055,.945,12):
            xy=A+(B-A)*t;s=dist[i]+t*(dist[i+1]-dist[i])
            P=np.array([*xy,o.START_INVERT-o.GRADE*s+.06])
            dv=np.array([[*normal,0],[-normal[0],-normal[1],0],[0,0,-1],[0,0,1]])
            q=hits(S,np.tile(P,(4,1)),dv)
            sampler.append(dict(seg=i,t=t,distances_m=np.minimum(q,2).tolist()))
    return dict(seams=seams,sections=sampler)
def all_clear(geometry):
    return all(not s['failures'] for s in geometry['seams'].values()) and all(
        all(.067<a<.10 for a in s['distances_m'][:2]) and all(.047<a<.073 for a in s['distances_m'][2:]) for s in geometry['sections'])
def run(out,p,writer,reference,root):
    lib,rows,_=factory(p,integrated=False)
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    atlas=root/'atlas';hashes={k:sha(atlas/k) for k in ['city.json','city0.bin','city1.bin']}
    assert hashes==reference['atlas'],(hashes,reference['atlas'])
    geo=[np.memmap(atlas/f'city{level}.bin','<f4','r').reshape(-1,8) for level in (0,1)]
    exportDir=root/'meshes';exportDir.mkdir()
    report=dict(scope='Real SSE NIF writer and independent project decoder; local dry coupon. No game installation, fluid, terrain/final placement, native bindings or structural verification.',pose=[p.x,p.y,p.a],
          atlas=hashes,counts=counts,writer=sha(writer),decoder=sha(Path(Nif.__module__.replace('.','/')) if False else __import__(Nif.__module__,fromlist=['__file__']).__file__),sources={name:sha(Path(mod.__file__)) for name,mod in [('market_overflow',o),('market_cistern',__import__('market_cistern')),('cistern_court',__import__('cistern_court')),('packcheck',packcheck),('export',export),('site_export',site_export)]},keys={},streams={})
    with chdir(root):
        export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear();export.soil_recipe.cache_clear()
        export.writer=writer;export.out=exportDir
        variants,refs=export.plan(True,model=city)
        _,logical,sockets=site_export.placement_data(city,'thorn-overflow-proof',np.zeros(3))
        report['refs']=refs;report['registration']={'refs':logical,'sockets':sockets,'NIFSocketsEmbedded':False}
        decoded={'near':[],'mid':[],'collision':[]}
        for name,(key,scale,preset) in variants.items():
            r=[r for r in refs if r['mesh']==name];assert len(r)==1
            r=r[0];assert r['type']=='STAT'
            k=city['pieces'][key]
            fs=[]
            for lod in (0,1):
                f=Fabric(key,lod,profile='game');lib[key](f);fs.append(f.sockets)
            assert fs[0]==fs[1]==k['sockets']
            result={}
            for lod,label in enumerate(('near','mid')):
                output=export.bake(key,scale,lod,preset)
                path=exportDir/(output[0]+'.nif')
                proof,vis,coll=meshcheck(path,k,lod,geo,key,preset)
                assert (proof['renderTriangles'],proof['collisionTriangles'])==(output[3],output[4])
                proof.update(preset=preset,shapes=output[1],vertices=output[2],minHalfUVArea2=output[5])
                R=frame(-r['yaw']);point=np.array(r['position'])/UNIT
                decoded[label].append((vis@R.T)*r['scale']+point)
                if lod==0:
                    decoded['collision'].append((coll@R.T)*r['scale']+point)
                result[label]=proof
            report['keys'][key]=dict(localSockets=k['sockets'],nearMidSocketsMatch=True,**result)
        # Independently compare every logical transfer position and axis to
        # source atlas metadata; exact order/roles match, duplicate jet kept.
        expect=reference['sockets'];maxerr=0.
        assert len(expect)==len(sockets)
        for e,s in zip(expect,sockets):
            # site_export.placement_data uses same layout then same ordered sockets.
            assert e[0]==s['label'],(e,s)
            err=np.max(abs(np.array(s['position'])/UNIT-np.array(e[1:4])))
            maxerr=max(err,maxerr)
            assert err<1e-7
            assert abs(np.arctan2(np.sin(s['yaw']+e[4]),np.cos(s['yaw']+e[4])))<1e-7
        report['registration']['maxPositionError_m']=maxerr
        for mode,r in decoded.items():
            tri=np.concatenate(r)
            proof=measure(tri,p,mode);j=jointfit(tri,p)
            report['streams'][mode]=dict(hydraulic=proof,jointFit=j,hydraulicPass=not error(proof),jointFitPass=all_clear(j))
        report['pass']=all(r['hydraulicPass'] and r['jointFitPass'] for r in report['streams'].values())
    out.write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    print(out,report['pass'],[(k,r['near']['renderTriangles'],r['mid']['renderTriangles'],r['near']['collisionTriangles']) for k,r in report['keys'].items()], flush=True)
    if not report['pass']:raise RuntimeError('Decoded path/joint-fit failure; see receipt')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',type=Path,required=True);a.add_argument('--writer',type=Path,required=True);a.add_argument('--alternate',action='store_true');args=a.parse_args()
    R=Path('cities/thorn/research/Physical/merchant/overflow/results');p=o.Plan(9.4,-10.6) if args.alternate else o.Plan()
    receipt=json.loads((R/('alternate.json' if args.alternate else 'coupon.json')).read_text())
    with TemporaryDirectory() as d:run(args.out.resolve(),p,args.writer.resolve(),receipt,Path(d))
