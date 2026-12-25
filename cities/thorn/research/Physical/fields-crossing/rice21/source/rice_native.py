"""Independent native output and existing masked-leaf option, no native FLOR."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import chdir
from unittest.mock import patch
from functools import partial
import argparse,json,os,hashlib
import numpy as np
import shapely
import roomkit,export,packcheck,leaf_transfer,leafsheet
from tools.navmesh.nif import Nif
from nif_crossings import meshcheck
from saltrice_stock import Patch,rice,stools,CROWN
import rice_review as rev
import stock_lens

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def measured(t,p,key):
    X=np.array([[x,y] for _,_,x,y,*_ in stools(p,key)])
    v=t.reshape(-1,3);B=v[v[:,2]<-.012]
    roots=[]
    for q in X:
        d=np.linalg.norm(B[:,:2]-q,axis=1)
        assert len(d) and d.min()<.08
        roots.append(float(B[d<.08,2].min()))
    assert (abs(v[:,:2])<=np.array(p.bounds)+.005).all() and v[:,2].max()<1.
    polys=shapely.polygons(t[:,:,:2])
    R=[]
    for x,y,r in p.reserves:
        d=float(shapely.distance(polys,shapely.Point(x,y)).min());assert d>=r-1e-6
        R.append([x,y,r,d])
    return dict(roots=len(roots),rootMinMax_m=[min(roots),max(roots)],bounds=[v.min(0).tolist(),v.max(0).tolist()],reserveClearance_m=R,triangles=len(t))

def proof(root,target,p,canonical,writer,dest,cards):
    a=root/'atlas';model=json.loads((a/'city.json').read_text());info=model['pieces'][target]
    assert not info['hulls'] and not info['sockets']
    geo=[np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8) for l in (0,1)]
    out=dict(atlas={k:sha(a/k) for k in ('city.json','city0.bin','city1.bin')},stock=target,canonical=canonical,
             patch=p.__dict__,nativeStaticOnly=True,maskedLeaves=cards,streams={})
    with chdir(root),leaf_transfer.bindings(cards):
        for f in (export.model_data,export.source,export.local_bounds,export.soil_recipe,packcheck.decode):f.cache_clear()
        export.writer=writer;export.out=dest
        variants,refs=export.plan(True,model=model)
        m,s,preset=next(v for v in variants.values() if v[0]==target)
        assert all(v['type']=='STAT' for v in refs)
        for l,stream in enumerate(('near','mid')):
            r=export.bake(m,s,l,preset)
            fn=dest/(r[0]+'.nif')
            q,t,collision=meshcheck(fn,target,info,geo,l,preset)
            assert len(collision)==0 and q['collisionTriangles']==0
            q.update(shapes=r[1],vertices=r[2],minHalfUVArea2=r[5])
            out['streams'][stream]=dict(nif=q,physical=measured(t,p,canonical))
            if cards:
                assert q['parts']['leafcards']>0
                assert all(v['flags']==[0x80000301,0x8031] for v in q['shaders'] if v['material']=='leafcards')
    return out

def view(root,target,materials,out,tag,cards):
    a=root/'atlas';j=json.loads((a/'city.json').read_text());K=j['pieces'][target]
    result={}
    for l in (0,1):
        data=np.memmap(a/f'city{l}.bin','<f4','r').reshape(-1,8)
        packed={m:(data[i//32:i//32+n],np.zeros(n//3,int)) for m,i,n in K[str(l)]}
        with leaf_transfer.bindings(cards):
            im,n=stock_lens.snapshot(packed,[{'id':target,'operator':'curved blades and grain panicles'}],materials,
                  (1.25,-2.4,1.2),(0,0,.38),46,800,(.39,-.74,.88),ambient_samples=4,masked=cards)
        fn=tag+('-mid' if l else '')+'.jpg';im.save(out/fn,quality=90,optimize=True)
        result[fn]=dict(n,image=sha(out/fn))
    return result
def run(out,review,writer):
    p=Patch();native=Patch(nx=6,ny=5,reserves=((0.,0.,.48),(.82,-.54,.48)))
    j=json.loads((review/'physical.json').read_text())
    assert j['source']==sha(Path(__file__).with_name('saltrice_stock.py'))
    assert all(sha(review/'primary'/'atlas'/k)==v for k,v in j['atlas'].items())
    assert all(sha(review/'alternate'/'atlas'/k)==v for k,v in j['alternate']['atlas'].items())
    report=dict(scope='Dry noninteractive static crop, exact real NIFs from reviewed opaque mesh and opt-in existing masked leaf atlas. No native harvest refs or engine verification.',
        writer=sha(writer),decoder=sha(__import__(Nif.__module__,fromlist=['__file__']).__file__),
        source=j['source'],review=sha(review/'physical.json'),variants={})
    mats=rev.MATS.resolve()
    with TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for tag,key,P,root in [('primary','Saltrice',p,review/'primary'),('alternate','ThornSaltrice',native,review/'alternate')]:
            report['variants'][tag]=proof(root,key,P,key,writer,tmp/tag,False)
        cardroot=tmp/'masked'
        with patch.dict(os.environ,{'KIT_LEAFCARDS':'1'}):
            city,_=roomkit.bake(cardroot,{'ThornSaltrice':partial(rice,p=native)},[['ThornSaltrice',0,0,0,0,'Saltrice',1,1,1]],roomkit.read(mats/'index.json'),interior=False)
        report['variants']['maskedAlternate']=proof(cardroot,'ThornSaltrice',native,'ThornSaltrice',writer,tmp/'card-export',True)
        leafsheet.bake(tmp)
        cardmats=tmp/'materials'
        for file in mats.iterdir():
            if not (cardmats/file.name).exists():(cardmats/file.name).symlink_to(file)
        maskref=Path('cities/thorn/research/Physical/L1-03/finish/mask.json')
        historical=json.loads(maskref.read_text())
        _,maskhash=stock_lens._mask(cardmats)
        assert maskhash==historical['alpha'] and sha(leafsheet.__file__)==historical['sheet']
        report['existingMaskReceipt']=dict(receipt=sha(maskref),alpha=maskhash,sheet=sha(leafsheet.__file__),compressedDDS=historical['dds'],
                 identicalAtlas=True,existingBC3MipDecisionChecks=historical['decisions'],
                 note='Atlas unchanged. Existing per-mip alpha threshold encoding proof reused. No new ultra-low-mip or runtime coverage award.')
        report['views']={**view(review/'alternate','ThornSaltrice',mats,out,'opaque',False),
                    **view(cardroot,'ThornSaltrice',cardmats,out,'masked',True)}
    (out/'native.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n');print('Native proof done',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--review',type=Path,required=True);p.add_argument('--writer',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);run(a.out.resolve(),a.review.resolve(),a.writer.resolve())
