"""Offline independent furniture NIF and support tests. Read an existing roomkit atlas.
Run from the workshop with its prepared src and Argonia on PYTHONPATH.
"""
from contextlib import chdir
from pathlib import Path
from hashlib import sha256
from itertools import product
import argparse,json,os
import numpy as np
from scipy.spatial import cKDTree
from prism import obstruction
import prism
from uvpack import area2
import dres_fittings as counters
import dres_ledger_shelf as shelves
import export,packcheck

# Dimensions are acceptance references, independent of the mesh maker's tables.
COUNTERS={'DresLedgerCounter':(1.24,.70),'DresReadingCounter':(1.46,.76)}
SHELVES={'DresLedgerShelf':1.60,'DresLedgerShelfNarrow':1.32,'DresLedgerShelfCompact':1.08}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def span(a):
    a=np.asarray(a)
    a=a[np.isfinite(a)]
    return [float(a.min()),float(a.max())] if len(a) else None


def bounds(t):
    p=np.concatenate(t) if isinstance(t,list) else t
    return [p.min((0,1)).tolist(),p.max((0,1)).tolist()]


def expected(key,inset):
    if key in COUNTERS:
        w,d=COUNTERS[key]
        y=(d-.008)/3
        rows=[('writing-top',.99,(-w/2+.025,w/2-.025,(j-.5)*y+.012,(j+.5)*y-.012)) for j in (-1,0,1)]
        surfaces=[counters.surface(key)]
    else:
        x=SHELVES[key]/2-inset
        rows=[('ledger-'+name,z,(-x,x,-.17,.157)) for name,z in [('low',.34),('middle',.86),('high',1.40)]]
        surfaces=shelves.surfaces(key)
    polygons=[(s['id'],s['supportZ'],np.array(poly,float)) for s in surfaces for poly in s['polygons']]
    assert len(polygons)==len(rows)
    for (label,h,(x0,x1,y0,y1)),(n,z,p) in zip(rows,polygons):
        assert label==n and h==z
        assert np.allclose(p,[(x0,y0,h),(x1,y0,h),(x1,y1,h),(x0,y1,h)],rtol=0,atol=1e-9)
    return rows


def grid(rect,shelf):
    x0,x1,y0,y1=rect
    y=np.linspace(y0,y1,17)
    if shelf:
        y=np.unique(np.r_[y,[s+e for s in (-.0625,.0625) for e in (-.0002,0.,.0002)]])
    return np.array(list(product(np.linspace(x0,x1,25),y)))


def cast(t,xy,h):
    """All vertical triangle intersections above and below h in float64."""
    lo,hi=xy.min(0),xy.max(0)
    use=((t[:,:,:2].max(1)>=lo)&(t[:,:,:2].min(1)<=hi)).all(1)
    a,b,c=t[use].transpose(1,0,2)
    e,f=b-a,c-a
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    valid=abs(det)>1.e-14
    a,e,f,det=(x[valid] for x in (a,e,f,det))
    below=np.full(len(xy),-np.inf)
    above=np.full(len(xy),np.inf)
    for i in range(0,len(xy),64):
        select=slice(i,i+64)
        x=xy[select,0,None]-a[:,0]
        y=xy[select,1,None]-a[:,1]
        u=(x*f[:,1]-y*f[:,0])/det
        v=(y*e[:,0]-x*e[:,1])/det
        z=a[:,2]+u*e[:,2]+v*f[:,2]
        ok=(u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.00000001)
        below[select]=np.max(z,axis=1,where=ok&(z<=h),initial=-np.inf)
        above[select]=np.min(z,axis=1,where=ok&(z>h),initial=np.inf)
    return below,above


def hull_distance(info,collision):
    assert len(collision)==12*len(info['hulls'])
    if not len(collision):return None
    signs=np.array(list(product((-.5,.5),repeat=3)))
    controls=np.concatenate([np.array(h[:3])+(signs*h[3:6])@np.reshape(h[6:],(3,3)).T for h in info['hulls']])
    actual=collision.reshape(-1,3)
    a=cKDTree(actual).query(controls)[0].max()
    b=cKDTree(controls).query(actual)[0].max()
    return float(max(a,b)*1000)


def read_cut(key,lod,info,raw,meshes):
    result=export.bake(key,np.ones(3),lod,'interior')
    path=meshes/(result[0]+'.nif')
    contents,c,layers=packcheck.decode(path)
    assert set(contents)=={m for m,_,_ in info[str(lod)]}
    rows={}
    for m,i,n in info[str(lod)]:
        source=raw[i//32:i//32+n]
        native=contents[m]
        assert n==len(native)
        uv=source[:,6:].copy()
        uv[:,1]=1-uv[:,1]
        delta=uv-native['uv'].astype(float)
        xyz=abs(70*source[:,:3]-native['xyz']).max()
        normals=source[:,3:6]/np.linalg.norm(source[:,3:6],axis=1,keepdims=True)
        err=abs(normals-(native['normal']/127.5-1)).max()
        uv_error=abs(delta-np.rint(delta)).max()
        turns=area2(uv.reshape(-1,3,2))*area2(native['uv'].astype(float).reshape(-1,3,2))
        assert xyz<.002 and err<.009 and uv_error<.008 and np.all(turns>0)
        colour=export.vertex_rgb(key,m,source,'interior')
        assert np.array_equal(native['rgba'][:,:3],colour)
        rows[m]=dict(triangles=n//3,cornerErrorUnits=float(xyz),normalError=float(err),
                     uvRepeatError=float(uv_error),coloursEqual=True)
    t={m:v['xyz'].reshape(-1,3,3).astype(float)/70 for m,v in contents.items()}
    collision=c.astype(float)/70
    if lod:
        assert not len(collision)
        error=None
    else:
        error=hull_distance(info,collision)
        assert error is None or error<.01,(key,error)
    angles=sorted(set(map(int,layers)))
    assert all(layer==1 for layer in angles),(key,angles)
    record=dict(mesh=path.name,sha256=digest(path),bytes=path.stat().st_size,shapes=result[1],
                vertices=result[2],triangles=result[3],materials=rows,
                collisionTriangles=len(collision),layers=angles,hullCornerMaxErrorMM=error)
    return record,t,collision


def support_tests(key,info,geometry,parts,inset,proposal=None):
    rows=expected(key,inset)
    is_shelf=key in SHELVES
    records=[]
    for name,z,rect in rows:
        if proposal is not None and is_shelf:
            half=SHELVES[key]/2-proposal
            rect=(-half,half,*rect[2:])
        xy=grid(rect,is_shelf)
        data=dict(id=name,z=z,xyBounds=list(rect),samplesPerCut=len(xy),streams={})
        for mode,tri in geometry.items():
            below,above=cast(tri,xy,z+.002)
            delta=np.abs(below-z)
            good=np.isfinite(delta)&(delta<.0015)
            clear=np.isfinite(above)
            overlaps=obstruction(parts[mode],rect,z)
            ok=bool(not overlaps and np.all(good) and (np.all(clear)&np.all(above-z>.31) if is_shelf else not np.any(clear)))
            data['streams'][mode]=dict(misses=int(np.sum(~np.isfinite(delta))),
                outOfTolerance=int(np.sum(~good)),errorMM=span(delta*1000),
                overheadHits=int(clear.sum()),overheadMetres=span(above-z),
                firstFailXY=xy[~good][:1].tolist(),passed=ok,
                overheadBelow310MM=int(((above-z)<.31).sum()),
                nearestOverheadXY=xy[(above-z).argmin()].tolist() if clear.any() else None,
                clippedTriangles=overlaps)
        records.append(data)
    sockets=info['sockets']
    for name,z,_ in rows:
        assert sum(s[0]==('support-'+name if not is_shelf else name) and abs(s[3]-z)<1.e-6 for s in sockets)==1
    feet=[s[1:3] for s in sockets if s[0]=='stone-foot']
    assert len(feet)==2
    dx,dy=(.070,.17) if is_shelf else (.120,.2)
    offset=np.array(list(product(np.linspace(-dx,dx,13),np.linspace(-dy,dy,15))))
    xy=np.concatenate([offset+pos for pos in feet])
    standing,=[s[1:4] for s in sockets if s[0]=='standing-approach']
    bottom={}
    for mode,tri in geometry.items():
        _,z=cast(tri,xy,-.06)
        bottom[mode]=dict(samples=len(xy),zMM=span(z*1000),missing=int((~np.isfinite(z)).sum()),
                          aboveDatum=int((z>.00025).sum()))
    lo,hi=bounds(list(geometry.values()))
    clearance=float(lo[1]-(standing[1]+.458))
    ok=bool(all(item['passed'] for s in records for item in s['streams'].values())
            and not any(b['missing'] or b['aboveDatum'] for b in bottom.values()) and clearance>0)
    return dict(polygons=records,footSamples=bottom,fullBoundsMetres=[lo,hi],
                contract='analytical proposal only' if proposal is not None else 'declared maker polygons',
                rearPositiveYPlane=hi[1],wallToFrontDepth=hi[1]-lo[1],standing=standing,
                standingSquareSide=.916,standingToFrontGapMM=clearance*1000,passed=ok)


def wall_tests(key,by_cut):
    mounted=key=='DresTallyMat'
    summary={}
    for lod,render in by_cut.items():
        bounds_m=bounds(list(render.values()))
        behind={m:int((v[:,:,1]<0).any(1).sum()) for m,v in render.items() if v[:,:,1].min()<0}
        summary[lod]=dict(bounds=bounds_m,negativeYTriangles=behind)
        if mounted:
            for s in (-1,1):
                centre=np.array([s*.485,.630])
                xz=[centre]+[centre+r*np.array([np.cos(a),np.sin(a)]) for r in (.0125,.025)
                             for a in np.arange(32)*np.pi/16]
                front=render['bronze'][:,:,[0,2,1]]
                back,forward=cast(front,np.array(xz),0.)
                summary[lod][f'anchor{s}']=dict(samples=len(xz),backMM=span(back*1000),
                    frontMM=span(forward*1000),seated=int(((back<-.00025)&(forward>.00025)&
                    np.isfinite(back)&np.isfinite(forward)).sum()))
    return summary


def run(atlas,out,writer,inset=.200,proposal=.218):
    model=json.loads((atlas/'city.json').read_bytes())
    assert atlas.name=='atlas'
    meshes=out/'meshes'
    meshes.mkdir(parents=True,exist_ok=False)
    export.writer,export.out=writer,meshes
    receipt=dict(script=digest(__file__),prism=digest(prism.__file__),writer=digest(writer),declaredInsetM=inset,proposalInsetM=proposal,
                 atlas={k:digest(atlas/k) for k in ('city.json','city0.bin','city1.bin')},
                 sources={p.__name__:digest(p.__file__) for p in (counters,shelves,export,packcheck)},
                 soilPlan=digest(os.environ['SOIL_PLAN']),pieces={})
    raw=[np.memmap(atlas/f'city{i}.bin',mode='r',dtype='<f4').reshape(-1,8) for i in (0,1)]
    assert set(COUNTERS)|set(SHELVES)<=set(model['pieces'])
    with chdir(atlas.parent):
        for key,info in model['pieces'].items():
            r=receipt['pieces'][key]=dict(sockets=info['sockets'],hulls=len(info['hulls']),native={})
            geometry={}
            parts={}
            by_cut={}
            for lod in (0,1):
                rec,mats,col=read_cut(key,lod,info,raw[lod],meshes)
                r['native'][str(lod)]=rec
                by_cut[str(lod)]=mats
                parts['mid' if lod else 'near']=mats
                geometry['mid' if lod else 'near']=np.concatenate(list(mats.values()))
                if not lod and len(col):
                    geometry['collision']=col
                    parts['collision']={'hull':col}
            if key in COUNTERS or key in SHELVES:
                assert 'collision' in geometry
                r['support']=support_tests(key,info,geometry,parts,inset)
                if key in SHELVES and proposal>inset:
                    r['proposal']=support_tests(key,info,geometry,parts,inset,proposal)
            else:
                r['wall']=wall_tests(key,by_cut)
                r['fullBoundsMetres']=bounds(list(geometry.values()))
            print(key,[rec['triangles'] for rec in r['native'].values()],r.get('support',{}).get('passed'),flush=True)
            (out/'readback.json').write_text(json.dumps(receipt,allow_nan=False,indent=1)+'\n')
    return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('atlas','out','writer'):
        p.add_argument(name,type=Path)
    p.add_argument('--declared-inset',type=float,default=.200)
    p.add_argument('--proposal-inset',type=float,default=.218)
    a=p.parse_args()
    assert __debug__ and os.environ.get('SOIL_PLAN')
    result=run(*[getattr(a,k).resolve() for k in ('atlas','out','writer')],inset=a.declared_inset,proposal=a.proposal_inset)
    assert all(r.get('support',{}).get('passed',True) for r in result['pieces'].values())
