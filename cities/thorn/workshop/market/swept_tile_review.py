"""Game-mid ceramic roof profile regression. Run from workshop root.

Optional staged house.py is loaded without affecting stock in live builds.
The previous combined sample is independently rebaked and exact-hash checked.
Only local swept roofs may change at LOD 1.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from functools import partial
from hashlib import sha256
import argparse,json,importlib.util
from collections import Counter
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from fabric import frame
import roomkit,house,swept_tile,market_cistern
import widen_build as w
import sheltered_review as s
import link_cap_review as cap
import corner_cost

def digest(path):return sha256(Path(path).read_bytes()).hexdigest()

def candidate(source):
    spec=importlib.util.spec_from_file_location('house_mid_candidate',source)
    obj=importlib.util.module_from_spec(spec);spec.loader.exec_module(obj)
    return obj

def bake(root,func,depth,end,pose):
    row=['Roof',*pose,'Stock',1,1,1]
    city,counts=roomkit.bake(root,{'Roof':partial(func,depth=depth,reed=False,end=end)},[row],roomkit.read(w.MATS/'index.json'),interior=False)
    return city,counts,row

def raw(root,c,key,level,mat):
    k=next((i,n) for m,i,n in c['pieces'][key][str(level)] if m==mat)
    source=np.memmap(root/'atlas'/f'city{level}.bin',dtype='<f4',mode='r',offset=k[0],shape=(k[1],8))
    return np.asarray(source)

def piecebytes(root,c,key,level):
    return {m:digest_block(root,level,i,n) for m,i,n in c['pieces'][key][str(level)]}
def digest_block(root,level,i,n):
    with (root/'atlas'/f'city{level}.bin').open('rb') as f:
        f.seek(i);return sha256(f.read(n*32)).hexdigest()

def tops(root,city,row,level,xy):
    mesh,_=s.triangles(root,city,row,level,'render')
    ori=np.c_[xy,np.full(len(xy),30.)]@frame(row[4]).T+row[1:4]
    scene=EmbreeScene();hold=TriangleMesh(scene,np.ascontiguousarray(mesh,'f'))
    h=scene.run(np.ascontiguousarray(ori,'f'),np.tile([0,0,-1.],(len(xy),1)).astype('f'),output=1)
    return np.where(h['geomID']>=0,30.-h['tfar'],np.nan)

def stock(source,out):
    obj=candidate(source)
    result=[]
    for depth,end,pose in [(1,True,[0,0,0,0]),(2,False,[4.,-3.,2.,.91]),(3,True,[-4.,3.,1.,1.82])]:
        with TemporaryDirectory() as tmp:
            work=Path(tmp);old,new,base=(work/z for z in ('old','new','base'))
            a,ac,row=bake(old,house._roof,depth,end,pose)
            b,bc,row=bake(new,partial(obj._roof,mid_roll=True),depth,end,pose)
            assert a['pieces']['Roof']['hulls']==b['pieces']['Roof']['hulls']
            assert a['pieces']['Roof']['sockets']==b['pieces']['Roof']['sockets']
            assert piecebytes(old,a,'Roof',0)==piecebytes(new,b,'Roof',0)
            assert set(piecebytes(old,a,'Roof',1))==set(piecebytes(new,b,'Roof',1))
            calls=[]
            with patch.object(swept_tile,'roll',lambda f,st,w,**kw:calls.append((st,w,kw))):
                c,cc,_=bake(base,partial(obj._roof,mid_roll=True),depth,end,pose)
            xs=[];feet=[]
            for st,width,kw in calls:
                for point,nextpoint in zip(st,st[1:]):
                    for frac in (.25,.5,.75):
                        q=np.asarray(point)*(1-frac)+np.asarray(nextpoint)*frac
                        # Skip the raised ridge and end quarter ledges.
                        if abs(q[1])<.36:continue
                        xs.append(q[:2])
                        for dx in (-width/2,width/2):
                            feet.append([q[0]+dx,q[1],q[2]-kw['foot']])
            assert calls
            xy=np.asarray(xs);feet=np.asarray(feet)
            oldTop=tops(old,a,row,1,xy);near=tops(old,a,row,0,xy)
            mid=tops(new,b,row,1,xy);bed=tops(base,c,row,1,xy)
            footTop=tops(base,c,row,1,feet[:,:2])
            assert all(np.isfinite(q).all() for q in (oldTop,near,mid,bed,footTop))
            lift=mid-bed;embed=footTop-feet[:,2]
            previous=abs(near-oldTop);corrected=abs(near-mid)
            record=dict(depth=depth,end=end,pose=pose,countsBefore=ac,countsAfter=bc,
                        calls=len(calls),crestSamples=len(xy),exposedCrests=int((lift>.018).sum()),
                        minCrestLift_m=float(lift.min()),medianCrestLift_m=float(np.median(lift)),
                        footSamples=len(feet),seatedFeet=int((embed>=.005).sum()),
                        minimumFootEmbed_m=float(embed.min()),medianFootEmbed_m=float(np.median(embed)),
                        meanNearErrorBefore_m=float(previous.mean()),meanNearErrorAfter_m=float(corrected.mean()),
                        maximumNearErrorAfter_m=float(corrected.max()),materials=list(piecebytes(new,b,'Roof',1)),
                        nearByteIdentical=True,hullsIdentical=True,socketsIdentical=True)
            result.append(record);print(record,flush=True)
            assert np.all(lift>.018) and np.all(embed>=.005),(record)
            assert corrected.mean()<.025 and corrected.mean()<previous.mean()*.35 and corrected.max()<.04,record
    out.write_text(json.dumps(result,indent=1)+'\n')
    return result

def make(root,roof,link,*,new):
    factor=s.load(Path('kits/thornmarsh/dres_bay.py'))
    with patch.object(house,'_roof',roof):
        lib,rows,ends,recipe,_=cap.build(factor,cap.load_link(link),capped=True)
    lib['TsonacCistern']=market_cistern.cistern_carved
    city,counts=roomkit.bake(root,lib,rows,roomkit.read(w.MATS/'index.json'),interior=False)
    return city,counts,ends,recipe

def run(out,source,link,prior,*,export=True):
    obj=candidate(source);out.mkdir(exist_ok=True,parents=True)
    expected=json.loads((prior/'combined.json').read_text())
    before_file=Path(house.__file__);files=[before_file,source,Path(swept_tile.__file__),link,Path(__file__),Path(market_cistern.__file__)]
    hashes=lambda:{str(p):digest(p) for p in files}
    recorded=hashes()
    with TemporaryDirectory() as tmp:
        work=Path(tmp);old,new=work/'old',work/'new'
        a,ac,_,_=make(old,house._roof,link,new=False)
        baseline={k:digest(old/'atlas'/k) for k in ('city.json','city0.bin','city1.bin')}
        assert baseline==expected['atlasHashes'],(baseline,expected['atlasHashes'])
        b,bc,ends,recipe=make(new,partial(obj._roof,mid_roll=True),link,new=True)
        ah={k:digest(new/'atlas'/k) for k in baseline}
        assert ah['city0.bin']==baseline['city0.bin'] and a['layout']==b['layout']
        changes={}
        instances=Counter(row[0] for row in b['layout'])
        for key,piece in a['pieces'].items():
            p=b['pieces'][key]
            assert piece['hulls']==p['hulls'] and piece['sockets']==p['sockets']
            assert piecebytes(old,a,key,0)==piecebytes(new,b,key,0)
            oldmat,newmat=piecebytes(old,a,key,1),piecebytes(new,b,key,1)
            assert oldmat.keys()==newmat.keys()
            if oldmat!=newmat:
                assert key.startswith(('TmFold','ArchRun','ArchStop')),(key,oldmat,newmat)
                assert all(oldmat[k]==v for k,v in newmat.items() if k!='smoked'),key
                t=[sum(n//3 for _,_,n in piece['1']),sum(n//3 for _,_,n in p['1'])]
                changes[key]=dict(instances=instances[key],triangles=t,material='smoked',added=t[1]-t[0])
        assert changes and ac[0]==bc[0] and bc[1]-ac[1]==sum(v['instances']*v['added'] for v in changes.values())
        roof=cap.roof_contact(new,b)
        for q in roof.values():
            assert not q['forward'] and not q['reverse'] and q['min_m']>=.05,q
        contact=s.contacts(new,b)
        for k,v in contact.items():
            for mode in ('render','collision'):
                q=v[mode];assert not q['forward'] and not q['reverse'] and (q['min_m'] is None or q['min_m']>=.05),(k,mode,q)
        original=w.landing.fit_actual
        with patch.object(w.landing,'fit_actual',lambda a,b:s.fit_variants(a,b,original)):
            checks=w.checks(new,b,recipe)
        assert all(not any(q['blocked'] for q in val['finiteSight'].values()) and not any(val['userBoxHits'].values()) and val['unoccupied']['ok'] and val['occupied']['ok'] and all(q['clear'] and q['supported'] for q in val['entranceTwinTracks'].values()) for val in checks['streams'].values())
        r=dict(scope='Game mid swept clay roof with unchanged near, collision, sockets and materials. No district or engine approval.',baseline=baseline,atlasHashes=ah,countsBefore=ac,countsAfter=bc,changes=changes,roof=roof,contact=contact,checks=checks,sourceHashes=recorded)
        save=lambda:(out/'report.json').write_text(json.dumps(r,indent=1,allow_nan=False)+'\n')
        save()
        views=expected['views']['cameras'];views['held']=cap.views(ends)['reverse']
        r['views']=dict(cameras=views,files={})
        for name,view in views.items():
            # Reuse unchanged near at exact prior camera; render the candidate
            # held view and new mid grey/finish for every changed lens.
            import shutil
            for level,grey in [(0,False),(0,True),(1,False),(1,True)]:
                if level==1 and grey and name not in ('upper','held'):continue
                fname=name+('-mid' if level else '')+('-grey' if grey else '')+'.jpg'
                dst=out/fname
                if not level and name!='held':
                    meta=expected['views']['files'][fname].copy()
                    src=prior/fname
                    assert digest(src)==meta['image'] and meta['mesh']==ah['city0.bin']
                    shutil.copyfile(src,dst);meta['atlas']=ah['city.json']
                else:
                    pic,meta=w.thorn_lens.render(new/'atlas',view,1120,level,grey,w.MATS,6,26.,soiled=True,sun_direction=(.39,-.74,.88))
                    assert not meta['missing'];pic.save(dst,quality=89,optimize=True);meta=dict(meta,image=digest(dst))
                r['views']['files'][fname]=meta;print(fname,flush=True)
        save()
        if export:
            orig=corner_cost.fitted_rules
            def rules(raw):
                x=orig(raw);x['lights']['midCut']=sorted(set(x['lights']['midCut'])|{6});return x
            with patch.object(corner_cost,'fitted_rules',rules):
                packed=w.landing.pack_sample(new,b,views,r['views']['files'])
            (out/'packed.json').write_text(json.dumps(packed,indent=1,allow_nan=False)+'\n')
            assert 'error' not in packed,packed
            r['pack']=dict(hash=digest(out/'packed.json'),failure=packed.get('error'))
        r['sourceStable']=recorded==hashes();assert r['sourceStable']
        save()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--link',type=Path);p.add_argument('--prior',type=Path);p.add_argument('--stock',action='store_true');p.add_argument('--no-export',action='store_true');p.add_argument('--out',type=Path,required=True)
    q=p.parse_args()
    if q.stock:stock(q.source,q.out)
    else:run(q.out,q.source,q.link,q.prior,export=not q.no_export)
