"""Review one portable assembly placement. No site, atlas or stock database.

With the kit on PYTHONPATH, a native materials directory and g++ for grain:
  python stock_trial.py reed_set:design Huddle.json ReedVent --host Middle \
      --maps materials --out Trial --replace ReedSide

The trusted factory returns (layout, constructor_dict, ...). Host defaults to
the first matching placement. --use selects the 1-based match after filtering.
Include all rows in that exact section as context, plus --include NAME, or
use --all. The frame is centred on the selected placement, in scaled local
metres before its yaw. Camera rays start outside the piece. Host geometry can
surround a camera. For a specific approach pass --eye X Y Z --aim X Y Z.

Only the selected key and optional replacement are traced. The replacement
gets exactly the selected placement's scale and pivot. It may be a callable
with the original key via the Python API (e.g. an earlier constructor).
Occlusion counts are ray samples across views, not areas or unique pixels.
An unobserved surface is not proven buried. No approval or inventory edits.
"""
import argparse, hashlib, importlib, json, math, os
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw
from fabric import Fabric, frame
import finish, leaf_transfer, stock_pack as pack, stock_sight as sight
from stock_sight import lens, require

TOL=.001

def digest(data):
    return hashlib.sha256(data).hexdigest()

def signature(groups):
    return pack.inv.hash_mesh([(m,len(v),digest(np.ascontiguousarray(v,dtype='<f4'))) for m,v in groups.items()])

def construct(key,make,lod,profile,meta,room,trace):
    # Same as the portable roomset.bake, without district defence or finish remapping.
    if trace:
        f=pack.Tagged(key,lod,environment='room' if room else 'exterior',
                      aliases=pack.ROOM_ALIASES if room else {})
        f.profile=profile
    else:
        f=Fabric(key,lod,profile=profile)
    make(f)
    if trace:f.finish()
    if room:
        for a,b in pack.ROOM_ALIASES.items():
            if a in f.faces:f.faces[b].extend(f.faces.pop(a))
    groups=f.pack(meta,seal=room and key.startswith('Home'))
    for m,v in groups.items():
        require(v.shape[1]==8 and len(v)%3==0 and np.isfinite(v).all(),('invalid group',key,m))
    return f,groups

def merge(*groups):
    by=defaultdict(list)
    for g in groups:
        for m,part in g.items():by[m].append(part)
    return {m:tuple(np.concatenate(p) for p in zip(*pieces)) for m,pieces in by.items()}

def neighbours(rows,base,lib,lod,profile,meta,room):
    _,x,y,z,a,_,*_=base
    parts=[];manifest=[];cache={}
    for ordinal,row in rows:
        key,u,v,w,b,_,*scale=row
        require(len(scale)==3 and min(scale)>0 and np.isfinite([u,v,w,b,*scale]).all(),'invalid host transform')
        if key not in cache:
            _,g=construct(key,lib[key],lod,profile,meta,room,False)
            cache[key]=g,signature(g)
        g,sha=cache[key]
        manifest.append(dict(ordinal=ordinal,row=row,mesh=sha))
        relative=frame(b-a)
        moved={}
        for m,data in g.items():
            pts=data.copy()
            pts[:,:3]=pts[:,:3]*scale@relative.T+frame(a).T@[u-x,v-y,w-z]
            pts[:,3:6]=lens.unit(pts[:,3:6]/scale@relative.T)
            moved[m]=pts,np.zeros(len(pts)//3,np.int32)
        parts.append(moved)
    return merge(*parts),manifest

def channel(groups):
    # Estimate half-precision UV damage independently of writer chunking.
    out={}
    def det(uv):
        a,b=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    for m,(v,ids) in groups.items():
        uv=v[:,6:].reshape(-1,3,2).astype(float)
        with np.errstate(over='ignore'):
            half=uv.astype('<f2').astype(float)
        require(np.isfinite(half).all(),('UV range exceeds half precision',m))
        before,after=det(uv),det(half)
        signs=before*after<0
        out[m]=dict(triangles=len(ids),substrate=finish.substrate(m),
                    chunks=math.ceil(len(ids)/pack.CHUNK),
                    flatUV=int((before==0).sum()),halfCollapse=int(((before!=0)&(after==0)).sum()),
                    halfReversal=int(signs.sum()))
    return out

def inspect(key,make,scale,lod,profile,meta,room,budget):
    f,mesh=construct(key,make,lod,profile,meta,room,True)
    simple,g=construct(key,make,lod,profile,meta,room,False)
    stamp=signature(g)
    require(stamp==signature(mesh)==signature({m:v for m,(v,_) in f.packed.items()}),'trace changed packed stock')
    require((f.hulls,f.sockets)==(simple.hulls,simple.sockets),'trace changed fittings')
    packed,geometry=pack.scale_mesh(f.packed,scale)
    stats,peaks,chunks,shapes=pack.metrics(packed,len(f.parts))
    faces=sum(len(ids)for _,ids in packed.values())
    require(faces==int(stats[:,0].sum()),'incomplete family accounting')
    materials=channel(packed)
    alerts=[]
    if any(p['kind'] in ('facet','unknownRaw') for p in f.parts):alerts.append('review unclassified construction')
    if not faces:alerts.append('no surviving faces')
    if faces>budget:alerts.append('triangle budget exceeded')
    if shapes>6:alerts.append('more than six material chunks')
    for m,data in materials.items():
        for k in ('flatUV','halfCollapse','halfReversal'):
            if data[k]:alerts.append(f'{m} {k} {data[k]}')
    groups=[]
    for i,part in enumerate(f.parts):
        warning={k:int(n) for k,n in zip(pack.KEYS[2:],stats[i,2:]) if n}
        entry={k:part[k] for k in ('id','kind','operator','join','materials')}
        groups.append(dict(**entry,triangles=int(stats[i,0]),warnings=warning,
            longestMM=round(float(peaks[i,0])*1000,3),discMM=round(float(peaks[i,1])*1000,3),
            survivingCalls=int(f.active[i]),removedFaces=f.buried[i]))
    result=dict(key=key,mesh=stamp,geometry=geometry,owners=pack.owner_digest(f),
                localSockets=f.sockets,localHulls=f.hulls,triangles=faces,
                chunks=shapes,materials=materials,alerts=alerts,families=groups)
    return result,packed

def carrier(packed,count,alpha):
    if not any(len(ids) for _,ids in packed.values()):return None
    return sight.Carrier(packed,count,alpha)

def rays(scene,pose,width):
    eye,aim,focal=pose
    direction=lens.camera(eye,aim,focal,width,width*3//4)
    origin=np.tile(np.asarray(eye,dtype='f'),(len(direction),1))
    if scene is None:return np.full(len(origin),np.inf),None,None,None,None
    masked=scene.marked is not None
    if masked:hit=lens._through(scene.scene,origin,direction,scene.data,scene.d,scene.marked,scene.alpha,{})
    else:hit=scene.scene.run(origin,direction,output=1)
    index=hit['geomID']>=0
    face=hit['primID'][index]
    back=np.sum(-direction[index]*scene.normal[face],axis=1)<0
    return np.where(index,hit['tfar'],np.inf),scene.owners[face],back,scene.marked[face] if masked else None,face

def coverage(scene,backing,pose,width):
    d,ids,reverse,cards,face=rays(scene,pose,width)
    active=np.isfinite(d)
    seen=np.zeros_like(active)
    if scene is None:return seen,d,None
    t=d[active];bed=backing[active]
    visible=t+TOL<bed
    hidden=bed+TOL<t
    tied=~(visible|hidden)
    seen[active]=visible
    # A visible sliver is enough to expose a triangle, so keep the
    # supporting disc size apart from measured pixel coverage.
    scene.trialVisible[face[visible]]=True
    scene.trialHidden[face[hidden]]=True
    filtered=reverse if cards is None else reverse & ~cards
    table=np.stack([np.bincount(ids[mask],minlength=scene.n) for mask in (
        ~reverse,reverse,visible&~reverse,visible&filtered,visible&reverse&~filtered,
        hidden,tied,visible&~np.isfinite(bed),visible&np.isfinite(bed))],axis=1)
    require(table[:,:2].sum()==table[:,2:7].sum(),'inconsistent sample counts')
    return seen,d,table

FIELDS=['isolatedFront','isolatedReverse','front','opaqueBack','cardBack','occluded','contact','lossToEmpty','lossToHost']

def counts(table):
    return dict(zip(FIELDS,table.tolist()))

def compare(groups,host,info,poses,width,alpha):
    scenes=[carrier(g,len(r['families']),alpha)for g,r in zip(groups,info)]
    for scene in scenes:
        if scene is None:continue
        scene.trialVisible=np.zeros(len(scene.owners),bool)
        scene.trialHidden=np.zeros(len(scene.owners),bool)
    context=carrier(host,1,alpha)
    totals=[np.zeros((len(r['families']),len(FIELDS)),np.int64)for r in info]
    differences=Counter();per_pose=[];changes=[]
    for pose in poses:
        bed=rays(context,pose,width)[0]
        pair=[];samples=[]
        for result,scene,total in zip(info,scenes,totals):
            seen,d,table=coverage(scene,bed,pose,width)
            if table is not None:total+=table
            pair.append((seen,d))
            samples.append(counts(np.zeros(len(FIELDS),np.int64) if table is None else table.sum(0)))
        per_pose.append(samples)
        if len(pair)==2:
            (a,u),(b,v)=pair
            diff=dict(lost=int((a&~b).sum()),gained=int((b&~a).sum()),
                shifted=int((a&b&((u+TOL<v)|(v+TOL<u))).sum()),shared=int((a&b).sum()))
            differences.update(diff)
            changes.append(diff)
    for result,total,scene,g in zip(info,totals,scenes,groups):
        if scene is not None:
            disc=lens.derivatives(scene.data)[2]
            visible=scene.trialVisible
            blocked=scene.trialHidden & ~visible
            result['visibleTriangles']=int(visible.sum())
            result['occludedOnlyTriangles']=int(blocked.sum())
            result['unresolvedTriangles']=int((~(visible|blocked)).sum())
            offsets=np.cumsum([0,*[len(ids) for _,ids in g.values()]])
            for j,(label,(v,ids)) in enumerate(g.items()):
                keep=visible[offsets[j]:offsets[j+1]]
                result['materials'][label]['visibleTriangles']=int(keep.sum())
            owner=scene.owners
            for k,mask in [('visible',visible),('occludedOnly',blocked)]:
                n=np.bincount(owner[mask],minlength=len(result['families']))
                peaks=np.zeros(len(n))
                np.maximum.at(peaks,owner[mask],disc[mask])
                for j,r in enumerate(result['families']):
                    r[k+'Triangles']=int(n[j])
                    r[k+'DiscMM']=round(float(peaks[j])*1000,3)
        summary=Counter()
        for r,t in zip(result['families'],total):
            r['samples']=counts(t)
            state=('removed' if not r['triangles'] else 'front observed' if t[2] else
                   'back only' if t[3]+t[4] else 'contact ambiguity' if t[6] else
                   'occluded in sampled views' if t[5] else 'unobserved')
            r['status']=state
            summary[state]+=1
        result.update(samples=counts(total.sum(0)),statuses=summary)
        if any(p.get('visibleDiscMM',0)>=320 for p in result['families']):
            result['alerts'].append('review visible supporting discs >=320 mm')
        if not result['samples']['front']:result['alerts'].append('no contextual front evidence')
        if result['samples']['opaqueBack']:result['alerts'].append('review opaque reverse pixels')
    return per_pose,differences,changes

def removed(old,new):
    more=Counter(map(tuple,new))
    result=[]
    for row in old:
        if more[tuple(row)]:more[tuple(row)]-=1
        else:result.append(row)
    return result

def pictures(folder,lod,groups,host,info,pose,maps,width):
    # Keep the full material digests, including non-target meshes casting shadows.
    reports=[];images=[]
    others=dict(id='host',operator='context')
    for label,group in [('isolated',groups[0]),('placed',merge(groups[0],host)),('removed',host),
                        *([('substitute',merge(groups[1],host))] if len(groups)==2 else [])]:
        if not group:continue
        try:
            img,shot=lens.snapshot(group,[others],maps,*pose,width,[.47,-.81,.46],6,masked=True)
        except ValueError as err:
            if str(err)!='Empty framing':raise
            reports.append(dict(view=label,empty=True))
            continue
        shot.pop('exposed')
        reports.append(dict(view=label,**shot))
        images.append((label,img))
    if not images:return dict(shots=reports)
    step=images[0][1].height+22
    sheet=Image.new('RGB',(width*2,len(images)*step),'#1a2027')
    text=ImageDraw.Draw(sheet)
    for j,(name,img) in enumerate(images):
        text.text((9,j*step+5),f'LOD {lod}   /   {info[0]["key"]}   /   {name}',fill='white')
        sheet.paste(img,(0,j*step+22))
        img.close()
    path=folder/f'lod{lod}.jpg'
    sheet.save(path,quality=94,subsampling=0)
    return dict(file=path.name,sha256=digest(path.read_bytes()),shots=reports)

def trial(rows,lib,key,maps,out,*,host=None,use=1,include=(),all_rows=False,replace=None,
          room=False,profile='game',leafcards=False,width=160,pixels=384,views=10,budget=5000,pose=None):
    """Return the report and write report.json plus native-map proof sheets.

    rows are [key,x,y,z,yawRadians,section,sx,sy,sz]. Replacement is a second
    registry key or (key, constructor). A single extra camera uses the
    selected key's axes in metres, after scale. Set pixels=0 for rays only.
    """
    maps=Path(maps);out=Path(out)
    require(profile in ('game','source') and (not leafcards or profile=='game'),'invalid profile')
    require(32<=width<=1024 and 8<=views<=14 and (pixels==0 or 96<=pixels<=1024) and budget>0,'invalid limits')
    choices=[i for i,r in enumerate(rows) if r[0]==key and (host is None or r[5]==host)]
    require(1<=use<=len(choices),'unknown key, host or occurrence')
    i=choices[use-1];r=rows[i]
    require(len(r)==9 and min(r[6:])>0 and np.isfinite(r[1:5]+r[6:]).all(),'invalid target placement')
    require(set(include)<={q[5] for q in rows},'unknown context name')
    near=[(j,q)for j,q in enumerate(rows) if i!=j and (all_rows or q[5]==r[5] or q[5] in include)]
    tests=[(key,lib[key])]
    if replace is not None:tests.append((replace,lib[replace]) if isinstance(replace,str) else replace)
    out.mkdir(parents=True,exist_ok=False)
    report=dict(schema=1,ordinal=i,row=r,matches=choices,mode='room' if room else 'exterior',
        profile=profile,leafcards=leafcards,budget=budget,width=width,toleranceM=TOL,
        note='Both LODs, scaled local metres. Counts add rays from identical cameras placed about the near piece. Contact within 1 mm is ambiguous. Loss counts compare first hits after removal. UV half conversion is diagnostic. Native source maps only. Geometry warnings include covered triangles. A sampled triangle disc is measured over the entire supporting face. Unresolved includes misses and tied-only hits. Budget and six-chunk flags are inspection cues. No site overrides, game export, traversal or approval.',
        versions=sight.versions(),levels=[])
    for path in (Path(__file__),Path(pack.grain.__file__),Path(pack.grain.__file__).with_suffix('.cpp')):
        report['versions']['sources'][path.name]=digest(path.read_bytes())
    meta=json.loads((maps/'index.json').read_bytes())
    report['rules']=dict(chunkFaces=pack.CHUNK,maxChunks=6,visibleDiscMM=320)
    poses=None
    lens.maps.cache_clear()
    with patch.dict(os.environ,KIT_PROFILE=profile,KIT_LEAFCARDS=str(int(leafcards))),leaf_transfer.construction(meta) as materials:
        for lod in range(2):
            backing,context=neighbours(near,r,lib,lod,profile,materials,room)
            results,packed=zip(*(inspect(k,fn,r[6:],lod,profile,materials,room,budget) for k,fn in tests))
            if poses is None:
                require(results[0]['triangles']>0,'empty near piece')
                data=np.concatenate([v.reshape(-1,3,8)for v,_ in packed[0].values()])
                poses=list(sight.cameras(data,views,width))
                if pose is not None:
                    require(len(pose[0])==len(pose[1])==3 and pose[2]>0 and np.isfinite([*pose[0],*pose[1],pose[2]]).all(),'bad camera')
                    poses.append(pose)
                report['poses']=poses
            if any('leafcards' in g for g in [backing,*packed]):
                alpha,report['maskSHA256']=lens._mask(maps)
            else:alpha=None
            samples,delta,changes=compare(packed,backing,results,poses,width,alpha)
            level=dict(lod=lod,context=context,results=results,byCamera=samples)
            if replace is not None:
                old,new=results
                level['substitution']=dict(depthSamples=delta,perCamera=changes,
                    meshEqual=old['mesh']==new['mesh'],ownerEqual=old['owners']==new['owners'],
                    triangles=new['triangles']-old['triangles'],
                    chunks=new['chunks']-old['chunks'],lostSockets=removed(old['localSockets'],new['localSockets']),
                    extraSockets=removed(new['localSockets'],old['localSockets']),
                    collisionEqual=not removed(old['localHulls'],new['localHulls']) and not removed(new['localHulls'],old['localHulls']))
            if not lod:
                def merit(j):
                    front=samples[j][0]['front']
                    if changes:front+=4*sum(changes[j][k] for k in ('lost','shifted'))
                    return front
                shot=len(poses)-1 if pose is not None else max(range(len(poses)),key=merit)
                report['proofCamera']=shot
            if pixels:
                # Collapse IDs for the contact sheet only. The ray records keep every owner.
                def flat(group):return {m:(v,np.zeros(len(ids),'i')) for m,(v,ids)in group.items()}
                level['proof']=pictures(out,lod,[flat(g) for g in packed],backing,results,poses[shot],maps,pixels)
            report['levels'].append(level)
            del backing,packed
    lens.maps.cache_clear()
    for a,b in zip(*(q['results'] for q in report['levels'])):
        b['nearFitEqual']=all(b[k]==a[k] for k in ('localSockets','localHulls'))
        if not b['nearFitEqual']:b['alerts'].append('socket or hull changed from LOD 0')
        if b['triangles']>=a['triangles']:b['alerts'].append('no triangle saving in LOD 1')
    (out/'report.json').write_text(json.dumps(report,allow_nan=False,separators=(',',':'))+'\n')
    return report

def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('factory');a.add_argument('plan',type=Path);a.add_argument('key')
    for k in ('out','maps'):a.add_argument('--'+k,required=True,type=Path)
    a.add_argument('--include',action='append',default=[])
    for k in ('all','leafcards','room'):a.add_argument('--'+k,action='store_true')
    a.add_argument('--profile',choices=('game','source'),default='game')
    for k in ('host','replace'):a.add_argument('--'+k)
    for k,v in (('width',160),('pixels',384),('views',10),('use',1),('budget',5000)):
        a.add_argument('--'+k,type=int,default=v)
    for k in ('eye','aim'):a.add_argument('--'+k,nargs=3,type=float)
    a.add_argument('--lens',type=float,default=35.)
    kw=vars(a.parse_args())
    module,fn=kw.pop('factory').split(':')
    eye,aim,focal=[kw.pop(k) for k in ('eye','aim','lens')]
    if bool(eye)!=bool(aim):a.error('Provide eye and aim together')
    if eye:kw['pose']=[eye,aim,focal]
    kw['all_rows']=kw.pop('all')
    factory=getattr(importlib.import_module(module),fn)
    rows,lib,*_=factory(json.loads(kw.pop('plan').read_text()))
    report=trial(rows,lib,**kw)
    for level in report['levels']:
        for r in level['results']:print(level['lod'],r['key'],r['triangles'],r['samples'],r['alerts'])

if __name__=='__main__':main()
