"""Physical rice stock on the exact reviewed 2.8m crossing context, plus variant."""
from pathlib import Path
import argparse,hashlib,json,functools
from math import pi
from tempfile import TemporaryDirectory
import numpy as np
import shapely
import roomkit,roomcheck
from cistern_probe import triangles
from thorn_lens import render
from saltrice_stock import rice,Patch,CROWN,stools
import field_culvert_review as F
import field_culvert as C

MATS=F.MATS
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stocktris(a,city,key,l):
    g=np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8)
    return np.concatenate([g[i//32:i//32+n,:3].reshape(-1,3,3) for m,i,n in city['pieces'][key][str(l)]])
def verify_crop(a,city,key,p,canonical):
    expect=np.array([[x,y] for _,_,x,y,*_ in stools(p,canonical)])
    out={}
    K=city['pieces'][key]
    assert not K['hulls'] and not K['sockets']
    # For every authored root centre, both mesh cuts have geometry entering
    # the nominated substrate. No collision hull or loose-item duplicate.
    for lod in (0,1):
        t=stocktris(a,city,key,lod)
        v=t.reshape(-1,3)
        base=v[v[:,2]<-.012]
        penetration=[];peaks=[]
        for q in expect:
            d=np.linalg.norm(base[:,:2]-q,axis=1)
            if not len(d) or d.min()>.08:raise ValueError(('floating root',key,lod,q,d.min()))
            penetration.append(float(base[d<.08,2].min()))
            local=v[np.linalg.norm(v[:,:2]-q,axis=1)<CROWN]
            peaks.append(float(local[:,2].max()))
        assert v[:,2].max()<1.0 and v[:,2].min()>-.06,(key,lod,v[:,2].min(),v[:,2].max())
        assert (np.abs(v[:,:2])<=np.array(p.bounds)+.005).all()
        # Test actual triangle projections, including edges meeting reservations.
        polys=shapely.polygons(t[:,:,:2])
        actual=[]
        for x,y,r in p.reserves:
            d=float(shapely.distance(polys,shapely.Point(x,y)).min())
            assert d>=r-1e-6,(key,lod,x,y,r,d)
            actual.append([x,y,r,d])
        out[str(lod)]=dict(tris=len(t),bounds=[v.min(0).tolist(),v.max(0).tolist()],roots=len(expect),
                           rootMinMax_m=[min(penetration),max(penetration)],heightMinMax_m=[min(peaks),max(peaks)],
                           reserveClearance_m=actual)
    return out
def saveview(a,out,views,k,pose,l,g):
    fn=k+('-mid' if l else '')+('-grey' if g else '')+'.jpg'
    im,r=render(a,pose,1200,l,g,MATS,5,18.,soiled=True,sun_direction=(.39,-.74,.88))
    im.save(out/fn,quality=89,optimize=True);views[fn]=dict(r,image=sha(out/fn))
    print(fn,flush=True)
def run(out,control):
    c=C.Crossing(2.8,.85,0);p=Patch();out.mkdir(parents=True,exist_ok=True)
    lib={'FieldCross':functools.partial(C.crossing,c=c),'FieldContext':functools.partial(F.context,c=c),'Saltrice':functools.partial(rice,p=p,canonical='Saltrice')}
    old=control/'build'/'atlas';J=json.loads((old/'city.json').read_text())
    rows=J['layout']
    root=out/'primary';city,counts=roomkit.bake(root,lib,rows,roomkit.read(MATS/'index.json'),interior=False)
    proof={'scope':'Dry rice physical stock, no moving harvest objects or native water','counts':counts,'atlas':{k:sha(root/'atlas'/k) for k in ('city.json','city0.bin','city1.bin')},'source':sha(Path(__file__).parent/'saltrice_stock.py'),'stock':verify_crop(root/'atlas',city,'Saltrice',p,'Saltrice'),'views':{}}
    # Existing accepted crossing/approach context stays byte-identical.
    old=control/'build'/'atlas';J=json.loads((old/'city.json').read_text())
    assert J['layout']==city['layout']
    for key in ('FieldCross','FieldContext'):
        assert J['pieces'][key]['hulls']==city['pieces'][key]['hulls'] and J['pieces'][key]['sockets']==city['pieces'][key]['sockets']
        for l in (0,1):
            with (old/f'city{l}.bin').open('rb') as f,(root/'atlas'/f'city{l}.bin').open('rb') as g:
                for (m,i,n),(mm,j,nn) in zip(J['pieces'][key][str(l)],city['pieces'][key][str(l)],strict=True):
                    assert m==mm and n==nn
                    f.seek(i);g.seek(j);assert f.read(n*32)==g.read(n*32),(key,l,m)
    proof['otherStockByteIdentical']=['FieldCross','FieldContext']
    # Actual reserved path footprint and channel clearance. The four crop
    # patches have no actor collision; test projected rice triangles against
    # protected full deck lane and open ditch within the coupon.
    cropOnly=dict(city,layout=city['layout'][2:])
    for l in (0,1):
        t=triangles(root/'atlas',cropOnly,l)
        pts=t[:,:,:2]
        # central walkway spans whole x outside the channel; nearest crop
        # cannot be nearer than its measured y projection within the field.
        assert (abs(pts[:,:,1])>c.half+.15).all(),(l,'walk invasion')
        assert (abs(pts[:,:,0])>c.water/2+.17).all(),(l,'channel invasion')
    p2=Patch(nx=6,ny=5,reserves=((0.,0.,.48),(.82,-.54,.48)))
    var=out/'alternate';c2,_=roomkit.bake(var,{'ThornSaltrice':functools.partial(rice,p=p2)},[['ThornSaltrice',0,0,0,0,'Saltrice',1,1,1]],roomkit.read(MATS/'index.json'),interior=False)
    proof['alternate']=dict(patch=p2.__dict__,atlas={k:sha(var/'atlas'/k) for k in ('city.json','city0.bin','city1.bin')},stock=verify_crop(var/'atlas',c2,'ThornSaltrice',p2,'ThornSaltrice'))
    # Save exact measurement receipt before render.
    (out/'physical.json').write_text(json.dumps(proof,indent=1)+'\n')
    print('stock',proof['stock'],'alternate',proof['alternate']['stock'],flush=True)
    poses={'eye':json.loads((control/'proof.json').read_text())['views']['eye.jpg']['view'],
           'close':[[3.1,-6.25,1.12],[2.43,-4.6,.39],48.],
           'held':[[1.6,5.85,1.43],[2.6,4.1,.36],40.]}
    for k,pos in poses.items():
        for l,g in ([(0,False),(0,True),(1,False),(1,True)] if k=='eye' else [(0,False),(0,True)] if k=='close' else [(0,False)]):
            saveview(root/'atlas',out,proof['views'],k,pos,l,g)
    saveview(var/'atlas',out,proof['views'],'alternate',[[2.9,-3.1,1.65],[0,0,.32],42.],0,False)
    (out/'physical.json').write_text(json.dumps(proof,indent=1)+'\n')
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--out',type=Path,required=True);q.add_argument('--control',type=Path,required=True);z=q.parse_args();run(z.out,z.control)
