"""Actual crop roots retained with independent native material and real old Ivy.
Mature physical stock proof only; no placement of a live site or runtime claim.
"""
import argparse,hashlib,json,os
from pathlib import Path
from contextlib import chdir
from tempfile import TemporaryDirectory
from unittest.mock import patch
from functools import partial
import numpy as np
from saltrice_stock import mature,Patch
from civic import planted
from cistern_probe import triangles
from rice_review_geom import verify_crop
from rice_native import measured
from nif_crossings import meshcheck
import roomkit,field_culvert_review as F,field_culvert as C,leaf_transfer
import surface_bake,export,packcheck
from ricesheet import bake as bake_sheet
from tools.navmesh.nif import Nif
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text())
def digest(q):return hashlib.sha256(q).hexdigest()
def packed(a,key,l):
    city=load(a/'city.json');info=city['pieces'][key]
    with (a/f'city{l}.bin').open('rb') as f:
        p={}
        for m,i,n in info[str(l)]:
            f.seek(i);q=f.read(n*32);assert len(q)==n*32 and m not in p;p[m]=q
    return p
def same(a,b,key,rename={}):
    a,b=Path(a),Path(b)
    x,y=[load(k/'city.json')['pieces'][key] for k in (a,b)]
    assert x['hulls']==y['hulls'] and x['sockets']==y['sockets']
    out={}
    for l in (0,1):
        data=packed(a,key,l);other=packed(b,key,l)
        data={rename.get(k,k):v for k,v in data.items()}
        assert data==other,(key,l,{k:digest(v) for k,v in data.items()},{k:digest(v) for k,v in other.items()})
        out[str(l)]={k:digest(v) for k,v in data.items()}
    return out
def native(root,model,keys,writer,dest):
    atlas=root/'atlas';geo=[np.memmap(atlas/f'city{l}.bin','<f4','r').reshape(-1,8) for l in (0,1)]
    out={}
    with chdir(root),leaf_transfer.bindings(leaf_transfer.active(model)):
        for f in (export.model_data,export.source,export.local_bounds,export.soil_recipe,packcheck.decode):f.cache_clear()
        export.writer=writer;export.out=dest
        variants,refs=export.plan(True,model=model)
        for key,p in keys:
            m,s,preset=next(v for v in variants.values() if v[0]==key)
            assert np.array_equal(s,np.ones(3))
            info=model['pieces'][key]
            assert not info['hulls'] and not info['sockets']
            out[key]={'refs':[r for r in refs if r['mesh']==export.slug(m,s,preset)],'streams':{}}
            assert all(r['type']=='STAT' for r in out[key]['refs'])
            for l,tag in enumerate(('near','mid')):
                r=export.bake(m,s,l,preset)
                fn=dest/(r[0]+'.nif')
                q,t,coll=meshcheck(fn,m,info,geo,l,preset)
                assert len(coll)==0
                q.update(shapes=r[1],vertices=r[2],minHalfUVArea2=r[5])
                d=dict(nif=q)
                if p is not None:d['physical']=measured(t,p,key)
                d['materials']={k:v for k,v in q['parts'].items() if k in leaf_transfer.KEYS}
                assert set(d['materials'])==({'ricecards'} if p is not None else {'leafcards'})
                out[key]['streams'][tag]=d
    return out
def run(args):
    dest=args.out;dest.mkdir(parents=True,exist_ok=True)
    p,q=Patch(),Patch(nx=6,ny=5,reserves=((0.,0.,.48),(.82,-.54,.48)))
    base=args.previous/'results/first';J=load(base/'physical.json')
    oldmain,oldalt=[base/k/'atlas' for k in ('primary','alternate')]
    for a,keys in ((oldmain,J['atlas']),(oldalt,J['alternate']['atlas'])):
        assert all(sha(a/k)==v for k,v in keys.items())
    old=load(oldmain/'city.json');rows=old['layout'];meta=roomkit.read(F.MATS/'index.json')
    c=C.Crossing(2.8,.85,0)
    lib={'FieldCross':partial(C.crossing,c=c),'FieldContext':partial(F.context,c=c),
         'Saltrice':partial(mature,p=p,canonical='Saltrice'),
         'ThornSaltrice':partial(mature,p=q,canonical='ThornSaltrice'),'Ivy':planted}
    # Append isolated material comparison stocks outside field bounds. No changed field rows.
    newrows=rows+[['ThornSaltrice',12,0,0,0,'Saltrice',1,1,1],['Ivy',15,0,2,0,'Farm test ivy',1,1,1]]
    root=dest/'mixed';ctrl=dest/'ivy-only';atlas=root/'atlas'
    with patch.dict(os.environ,KIT_LEAFCARDS='1',KIT_RICECARDS='1',KIT_PROFILE='game'):
        mixed,counts=roomkit.bake(root,lib,newrows,meta,interior=False)
    with patch.dict(os.environ,KIT_LEAFCARDS='1',KIT_RICECARDS='0',KIT_PROFILE='game'):
        ivy,_=roomkit.bake(ctrl,{'Ivy':planted},[newrows[-1]],meta,interior=False)
    assert mixed['layout'][:len(rows)]==rows
    assert leaf_transfer.active(mixed)=={'leafcards','ricecards'} and leaf_transfer.active(ivy)=={'leafcards'}
    ren={'leafcards':'ricecards'}
    identical={k:same(oldmain,atlas,k,ren if k=='Saltrice' else {}) for k in ('FieldCross','FieldContext','Saltrice')}
    identical['ThornSaltrice']=same(oldalt,atlas,'ThornSaltrice',ren)
    identical['Ivy']=same(ctrl/'atlas',atlas,'Ivy')
    main=verify_crop(atlas,mixed,'Saltrice',p,'Saltrice');alt=verify_crop(atlas,mixed,'ThornSaltrice',q,'ThornSaltrice')
    assert main==J['stock'] and alt==J['alternate']['stock']
    # All four exact transformed crop patches preserve the crossing and ditch.
    cropOnly=dict(mixed,layout=rows[2:])
    for l in (0,1):
        pts=triangles(atlas,cropOnly,l)[:,:,:2]
        assert (abs(pts[:,:,1])>c.half+.15).all()
        assert (abs(pts[:,:,0])>c.water/2+.17).all()
    # Exact regenerated rice source textures roundtrip to the frozen isolated recipe.
    mats=dest/'materials';stamp=bake_sheet(mats)
    frozen=load(args.previous/'materials/rice-atlas.json')
    for k,v in frozen.items():
        nk=k.replace('leafcards','ricecards')
        assert stamp[nk]==v
    for stem in ('leafcards','ricecards'):
        for suffix in ('.png','_a.png','_n.png','_r.png'):
            path=stem+suffix
            src=args.paired/'materials'/path
            target=mats/path
            if not target.exists():target.symlink_to(src)
            assert sha(target)==sha(src)
    # Reuse real frozen DDSs from prior mixed native material proof, verify every
    # byte and independently decode each full mip chain in this actual crop run.
    dd=dest/'Data/textures/Argonia/Gideon';dd.mkdir(parents=True,exist_ok=True)
    receipts=load(args.paired/'stock.json')['textures']['materials']
    audit={}
    with chdir(dest),leaf_transfer.bindings(leaf_transfer.KEYS):
        for key in leaf_transfer.KEYS:
            files={}
            for s in ('.dds','_n.dds'):
                name=key+s;source=args.paired/'Data/textures/Argonia/Gideon'/name
                target=dd/name;target.symlink_to(source) if not target.exists() else None
                h=sha(target);record=receipts[key]['maps'][name]
                assert h==record['sha256']
                files[name]={'hash':h,'bytes':target.stat().st_size}
                if key=='ricecards':
                    oldname=name.replace(key,'leafcards')
                    oldpath=args.previous/'Data/textures/Argonia/Gideon'/oldname
                    oldRaw,newRaw=oldpath.read_bytes(),target.read_bytes()
                    widths=[2048>>i for i in range(12)];offset=128;differences={}
                    for w in widths:
                        count=16*((w+3)//4)**2
                        a=oldRaw[offset:offset+count];b=newRaw[offset:offset+count]
                        if a!=b:differences[w]=sum(x!=y for x,y in zip(a,b))
                        offset+=count
                    assert len(oldRaw)==len(newRaw)==offset and oldRaw[:128]==newRaw[:128]
                    # Rice-specific mip protection made a small correction to
                    # the four low diffuse mips, leaving base and normal exact.
                    assert (not differences if s=='_n.dds' else set(differences)=={128,64,32,16})
                    files[name]['isolatedPrevious']=dict(hash=sha(oldpath),changedBytesByMip=differences)
            fresh=leaf_transfer.validate_dds(dd,key)
            assert fresh['changedAlphaTestTexels']==0
            audit[key]=dict(files=files,mask=sha(mats/(key+'_a.png')),decode=fresh)
    N=native(root,mixed,[('Saltrice',p),('ThornSaltrice',q),('Ivy',None)],args.writer,dest/'native')
    # Both old native rice and now mixed native rice share precise readback
    # shape/count/error/physical metrics. Paths/shader names intentionally differ.
    oldN=load(args.previous/'results/native.json')['variants']
    for key,oldkey in (('Saltrice','primary'),('ThornSaltrice','alternate')):
        for tag in ('near','mid'):
            x,y=N[key]['streams'][tag],oldN[oldkey]['streams'][tag]
            assert x['physical']==y['physical'],(key,tag)
            for prop in ('triangles','collisionTriangles','errors','shapes','vertices','minHalfUVArea2'):
                assert x['nif'][prop]==y['nif'][prop],(key,tag,prop)
    # Original ivy NIF writer stays unchanged when rice is absent vs present.
    ivyN=native(ctrl,ivy,[('Ivy',None)],args.writer,dest/'native-ivy-only')
    for tag in ('near','mid'):
        assert N['Ivy']['streams'][tag]==ivyN['Ivy']['streams'][tag]
    sources={m.__name__:sha(Path(m.__file__)) for m in (roomkit,leaf_transfer,surface_bake,export,packcheck)}
    sources.update({k:sha(Path(__file__).with_name(k)) for k in ('saltrice_stock.py','ricesheet.py','mixed_proof.py')})
    report=dict(scope='Actual mature crop and existing Ivy in same native atlas; test placement outside city only. Neither stock nor material visual quality rescored.',sources=sources,
        writer=sha(args.writer),decoder=sha(__import__(Nif.__module__,fromlist=['__file__']).__file__),
        atlas={k:sha(atlas/k) for k in ('city.json','city0.bin','city1.bin')},
        previousPhysical=sha(base/'physical.json'),previousNative=sha(args.previous/'results/native.json'),
        previousMixedMaterials=sha(args.paired/'stock.json'),actualCounts=counts,preservedFieldRows=rows,
        exactGeometryHashes=identical,rootClearance=dict(primary=main,alternate=alt),rgbaSheetProof=stamp,
        native=N,compressedSheets=audit,unchangedIvyNative=True)
    (dest/'proof.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    print("Native crop + ordinary ivy: all checks passed",flush=True)
if __name__=='__main__':
    q=argparse.ArgumentParser()
    for key in ('out','previous','paired','writer'):q.add_argument('--'+key,type=Path,required=True)
    run(q.parse_args())
