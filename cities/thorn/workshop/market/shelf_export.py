"""Native readback of each exact shelf stock and all three real support boards."""
import argparse,json
from pathlib import Path
from contextlib import chdir
import numpy as np
import export,packcheck,roomkit
from fixed_counter_trial import scene,down
from cistern_probe import digest,hits
from shelf_trial import surface_points
import dres_ledger_shelf as stock
from uvpack import area2

def verify_surface(tri,key):
    S,p=scene(tri);deltas={};heights={}
    for d in stock.surfaces(key):
        xy=surface_points(d);z=d['supportZ'];h=down(S,xy,z+.028);delta=float(abs(h-z).max())
        assert delta<.0015,(key,d['id'],delta)
        above=hits(S,np.c_[xy,np.full(len(xy),z+.006)],[0.,0.,1.])+.006
        assert above.min()>.31 and np.isfinite(above).all(),(key,d['id'],above.min())
        deltas[d['id']]=delta;heights[d['id']]=float(above.min())
    return dict(supportDeltasMetres=deltas,maxSupportDeltaMetres=max(deltas.values()),minClearHeightsMetres=heights)

def run(root,out,writer):
    out.mkdir(parents=True,exist_ok=True);meshes=out/'meshes';meshes.mkdir(exist_ok=True)
    result=dict(scope='Exact static furniture NIF geometry; no native records bound, runtime excluded',writerSHA256=digest(writer),fixtures={})
    for key in stock.SIZES:
        if key=='DresLedgerShelfCompact':
            r=root/'HomeThorn_Ulvarys-stock'
            other=root/'HomeThorn_Riana-stock'
            for n in ('city0.bin','city1.bin'):assert digest(r/'atlas'/n)==digest(other/'atlas'/n)
        else:
            r=out/(key+'-stock');roomkit.bake(r,stock.makers(),[[key,0,0,0,0,'trial',1,1,1]],roomkit.read(Path('work/Thorn/materials/index.json')))
        a=r/'atlas';m=roomkit.read(a/'city.json');info=m['pieces'][key]
        geo=[np.memmap(a/f'city{i}.bin','<f4','r').reshape(-1,8) for i in (0,1)];record={}
        with chdir(r):
            export.model_data.cache_clear();export.source.cache_clear();export.local_bounds.cache_clear()
            export.out=meshes;export.writer=writer
            for lod in (0,1):
                b=export.bake(key,np.ones(3),lod,'interior')
                path=meshes/(b[0]+'.nif');parts,coll,layers=packcheck.decode(path)
                ep=en=eu=0.;shapes=[]
                for mat,i,n in info[str(lod)]:
                    q=geo[lod][i//32:i//32+n];v=parts[mat];assert len(q)==len(v)
                    u=q[:,6:].copy();u[:,1]=1-u[:,1];du=u-v['uv'].astype('f')
                    P=float(abs(q[:,:3]*70-v['xyz']).max())
                    N=float(abs(q[:,3:6]/np.linalg.norm(q[:,3:6],axis=1,keepdims=True)-(v['normal']/127.5-1)).max())
                    U=float(abs(du-np.rint(du)).max())
                    assert P<.002 and N<.009 and U<.008,(key,lod,mat,P,N,U)
                    assert (area2(u.reshape(-1,3,2))*area2(v['uv'].astype('f').reshape(-1,3,2))>0).all()
                    ep=max(ep,P);en=max(en,N);eu=max(eu,U);shapes.append(mat)
                assert len(coll)==(0 if lod else 12*len(info['hulls']))
                render=np.concatenate([v['xyz'].reshape(-1,3,3)/70 for v in parts.values()])
                test=verify_surface(render,key)
                if len(coll):test['collision']=verify_surface(coll/70,key)
                record[str(lod)]=dict(mesh=path.name,sha256=digest(path),triangles=len(render),collisionTriangles=len(coll),shapes=b[1],bytes=path.stat().st_size,cornerErrorGameUnits=ep,normalComponentError=en,uvRepeatError=eu,**test)
        result['fixtures'][key]=dict(atlas={p.name:digest(p) for p in a.iterdir() if p.is_file()},sockets=info['sockets'],native=record)
    # Readback after export, exact reviewed source stock.
    roomkit.write(out/'native.json',result)
    print(json.dumps({k:{l:[row['triangles'],row['collisionTriangles'],row['maxSupportDeltaMetres']] for l,row in v['native'].items()} for k,v in result['fixtures'].items()}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);p.add_argument('writer',type=Path);q=p.parse_args()
    run(q.root.resolve(),q.out.resolve(),q.writer.resolve())
