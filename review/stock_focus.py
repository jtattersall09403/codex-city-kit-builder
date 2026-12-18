"""Sample isolated physical surfaces from local approaches.

From the prepared site, use the exact stock pack and its alpha overlay
    python src/stock_focus.py ../game.db ../focus.jsonl.gz --maps materials
    python src/stock_focus.py ../game.db ../focus.jsonl.gz --verify

A front pixel from inside a closed assembly is not visibility in the world.
Use with stock_sight to find missed and occluded surfaces. Every target has
a replayable lens. Never grant review from first hits or a local miss alone.
"""
import argparse, gzip, json, hashlib, sqlite3, tempfile, os, sys
from pathlib import Path
from collections import Counter
from contextlib import closing,redirect_stdout
from unittest.mock import patch
import numpy as np
import stock_sight as sight
from stock_sight import lens,require,encoded

FIELDS=['family','faces','samples','clear','triangle','diameterMM','eye','aim',
        'front','rear','sameTriangle','maskedFront','otherFront','otherRear','empty']
WEIGHTS=np.array([[1/3]*3]+[np.roll([.1,.1,.8],j) for j in range(3)]
                 +[np.roll([.45,.45,.1],j) for j in range(3)])
DESCRIPTION='Use triangle incentres first, then centroid, three corner and three edge approaches on missed families. Local probes at 0.21 m from individual face centres. Clear counts require the original front triangle. Selected frame uses a 54 mm lens. Counts include accepted opacity. Isolated geometry only.'

def hits(scene,origins,rays):
    o=np.ascontiguousarray(origins,dtype='f')
    r=np.ascontiguousarray(rays,dtype='f')
    if scene.marked is None:
        h=scene.scene.run(o,r,output=1)
    else:
        h=lens._through(scene.scene,o,r,scene.data,scene.d,scene.marked,scene.alpha,{})
    valid=h['geomID']>=0
    tri=np.where(valid,h['primID'],-1).astype('i')
    back=(scene.normal[tri]*r).sum(axis=1)>0
    return tri,back

def targets(scene,diam,count):
    # Include broad and narrow cuts and both ends of an ordered operation.
    # Use at most count candidates per family, without replacement.
    order=np.lexsort((-diam,scene.owners))
    ids=scene.owners[order]
    unique,first,n=np.unique(ids,return_index=True,return_counts=True)
    j=np.arange(count)[None,:]
    rank=np.where(j<count//2,j,count//2+np.floor(
        (j-count//2+1)*np.maximum(0,n[:,None]-count//2)/(count-count//2)).astype(int)-1)
    rank=np.where(n[:,None]<=count,j,rank)
    chosen=first[:,None]+rank
    selected=order[chosen[j<n[:,None]]]
    return unique,selected,n

def frame_height(width):
    # Odd dimensions put a real pixel on the lens axis.
    return width*3//4 | (width%2)

def sample(packed,ids,stats,width,cap,alpha):
    active=[i for i,s in enumerate(stats) if s[0]]
    if not active:return []
    scene=sight.Carrier(packed,len(ids),alpha)
    data=scene.data[:,:,:3]
    _,_,diam,_,_=lens.derivatives(scene.data)
    owners,selected,n=targets(scene,diam,cap)
    require(owners.tolist()==active and n.tolist()==[stats[i][0] for i in active],'face ownership')
    # A triangle incenter avoids grazing through an elongated sliver.
    corners=data[selected].astype(float)
    weights=np.linalg.norm(np.roll(corners,1,axis=1)-np.roll(corners,-1,axis=1),axis=2)
    aims=(corners*weights[:,:,None]).sum(axis=1)/np.maximum(weights.sum(axis=1)[:,None],1e-18)
    vectors=lens.unit(scene.normal[selected].astype(float))
    eyes=aims+.21*vectors
    tri,back=hits(scene,eyes,-vectors)
    same=(tri==selected)&~back
    groups=scene.owners[selected]
    # The incenter of a long taper often hides behind a seat. Try the same
    # distance along each face normal at other points on these cuts. Keep
    # a front hit on this exact triangle and evaluate the full frame there.
    missed=np.flatnonzero(~np.bincount(groups[same],minlength=len(ids))[groups].astype(bool))
    for part in range(0,len(missed),2048):
        take=missed[part:part+2048]
        candidates=WEIGHTS@corners[take]
        rays=np.repeat(vectors[take],len(WEIGHTS),axis=0)
        tri,back=hits(scene,candidates.reshape(-1,3)+.21*rays,-rays)
        good=(tri.reshape(len(take),-1)==selected[take,None])&~back.reshape(len(take),-1)
        rows=np.flatnonzero(good.any(axis=1))
        ix=take[rows]
        aims[ix]=candidates[rows,good[rows].argmax(axis=1)]
        eyes[ix]=aims[ix]+.21*vectors[ix]
        same[ix]=True
    score=np.where(same,2.,0.)+diam[selected]/(1+diam[selected])
    order=np.lexsort((-score,groups))
    chosen=order[np.r_[True,np.diff(groups[order])!=0]]
    require(np.array_equal(groups[chosen],owners),'probe order')
    clear=np.bincount(groups[same],minlength=len(ids))
    out=[]
    height=frame_height(width)
    for offset in range(0,len(chosen),128):
        take=chosen[offset:offset+128]
        dirs=np.stack([lens.camera(eyes[i],aims[i],54,width,height) for i in take])
        o=np.repeat(eyes[take],width*height,axis=0)
        tri,back=hits(scene,o,dirs.reshape(-1,3))
        tri=tri.reshape(len(take),-1)
        back=back.reshape(tri.shape)
        valid=tri>=0
        match=(scene.owners[tri]==groups[take,None])&valid
        mask=scene.marked[tri] if scene.marked is not None else False
        channels=[match&~back,match&back,(tri==selected[take,None])&~back,match&~back&mask,
                  valid&~match&~back,valid&~match&back,~valid]
        counts=np.stack([c.sum(axis=1)for c in channels],axis=1)
        for i,pixels in zip(take,counts):
            k=groups[i]
            out.append([ids[k],stats[k][0],min(cap,stats[k][0]),int(clear[k]),int(selected[i]),
                        round(float(diam[selected[i]])*1000,5),eyes[i].tolist(),aims[i].tolist(),
                        *pixels.tolist()])
    return out

def counts(result,row,header):
    result['variants']+=1
    seen=set()
    for values in row['probes']:
        uid,faces,num,clear,t,d,eye,aim,f,b,s,m,o,r,e=values
        require(uid not in seen and 0<=clear<=num==min(faces,header['cap']) and num>0,'bad probe')
        seen.add(uid)
        require(min(f,b,s,m,o,r,e,t,d)>=0 and max(s,m)<=f and
                f+b+o+r+e==header['width']*header['height'],'bad counts')
        require(abs(np.linalg.norm(np.subtract(eye,aim))-.21)<1.e-5,'bad focus')
        result['families']+=1
        result['faces']+=faces
        result['probedFaces']+=num
        result['clearFaces']+=clear
        result['clearCentre']+=int(clear>0)
        result['front']+=int(f>0)
        result['front64']+=int(f>=64)
        result['reverseOnly']+=int(b>0 and not f)
        result['noHit']+=int(f+b==0)
        result['masked']+=int(m>0)

def records(args):
    frames=sight.replay_frames(args)
    base=next(frames)
    header={k:base[k] for k in ('type','packReceipt','packSHA256','versions','alphaSHA256','width','height','jobs','variants','completeSelection')}
    header['height']=frame_height(header['width'])
    header.update(schema='local-1',scope=DESCRIPTION,cap=args.cap,fields=FIELDS,script=sight.sha(Path(__file__)))
    yield header
    total=Counter()
    for row,packed,ids,stats,alpha in frames:
        row['probes']=sample(packed,ids,stats,args.width,args.cap,alpha)
        counts(total,row,header)
        yield row
    require(header['script']==sight.sha(Path(__file__)),'probe script changed')
    yield dict(type='end',totals=total)

def verify(path,database):
    digest=hashlib.sha256()
    header=footer=None
    total=Counter()
    previous=0
    with gzip.open(path,'rb') as f:
        for raw in f:
            row=json.loads(raw)
            require(footer is None,'trailing data')
            if header is None:
                header=row
                require(row['schema']=='local-1' and row['fields']==FIELDS and
                        row['packSHA256']==sight.sha(database),'wrong report or pack')
            elif row['type']=='variant':
                require(row['variantIndex']>previous,'variant order')
                previous=row['variantIndex']
                counts(total,row,header)
            else:
                require(row['type']=='end' and row['payloadSHA256']==digest.hexdigest(),'payload digest')
                footer=row
            digest.update(raw)
    require(footer and footer['totals']==dict(total) and total['variants']==header['variants'],'incomplete')
    return footer

def save(args):
    with tempfile.NamedTemporaryFile(dir=args.output.parent,delete=False)as tmp:
        pending=Path(tmp.name)
    try:
        with pending.open('wb')as dst,gzip.GzipFile(filename='',fileobj=dst,mode='wb',mtime=0,compresslevel=5) as stream:
            sight.write(stream,records(args))
        receipt=verify(pending,args.database)
        os.link(pending,args.output)
        return receipt
    finally:
        pending.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('database',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--maps',type=Path,default=Path('materials'))
    p.add_argument('--width',type=int,choices=(16,20,24,25,32,33,48,49,64,97),default=25)
    p.add_argument('--cap',type=int,choices=(8,16,32,64,128),default=32)
    p.add_argument('--piece',action='append')
    p.add_argument('--zone',choices=('exterior','room'))
    p.add_argument('--lod',type=int,choices=(0,1))
    p.add_argument('--limit',type=int)
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    if args.verify:
        print(encoded(verify(args.output,args.database)))
        return
    require(not args.output.exists() and (args.limit is None or args.limit>0),'invalid limit or output')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.poses=1
    args.digest=sight.sha(args.database)
    with closing(sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True))as args.con:
        args.con.execute('BEGIN')
        row,=args.con.execute('SELECT stamp FROM receipt').fetchall()
        args.receipt=json.loads(row[0])
        require(args.receipt['schema']==2,'pack schema')
        args.leafcards=args.receipt['leafcards']
        with patch.object(sight.inv,'run',save),redirect_stdout(sys.stderr):
            result=sight.inv.with_foliage(args)
        print(encoded(result))

if __name__=='__main__':main()
