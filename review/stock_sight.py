"""Isolated first-hit geometry sampling on stock_pack jobs.

From the site root with kit modules on PYTHONPATH
    python src/stock_sight.py PATH/game.db sight.jsonl.gz --maps MAPS --poses 12 --width 192
    python src/stock_sight.py PATH/game.db sample.jsonl.gz --piece Pan2 --lod 0
    python src/stock_sight.py --verify sample.jsonl.gz

The fresh output contains a manifest, one compact line per scaled variant and
a digest footer. Camera indexes are local to the variant. Family rows include
all surviving groups, with an empty hit list if no accepted first hits.
Use read() to check the footer. Pass the database to read() to bind its hash.
This measures isolated geometry. No material, placement or review credit.
"""
import argparse
from collections import Counter
from contextlib import closing,redirect_stdout
import gzip
import hashlib
import importlib.metadata
import itertools
import json
import math
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
from unittest.mock import patch
import zlib

import numpy as np
from PIL.Image import Image
import stock_lens as lens
import stock_pack as pack
from stock_pack import inv,encoded

SCHEMA=1
CHANNELS=['front','reverse','maskedFront','maskedReverse']
# The masked columns are subsets of front and reverse respectively.


def require(ok,why):
    if not ok:raise ValueError(why)


def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()


def versions():
    return dict(sources={Path(path).name:sha(Path(path)) for path in
                         (__file__,lens.__file__,pack.__file__,inv.__file__)},
                libraries={k:importlib.metadata.version(k)for k in ('numpy','embreex','pillow')})


def orbits(count):
    """Two polar views plus alternating obliques, including low grazes."""
    require(8<=count<=14,'Choose 8 to 14 poses')
    for j in range(count-2):
        az=2*math.pi*j/(count-2)
        z=(.26,.58,.58,.26)[j%4]*(-1 if j%2 else 1)
        r=math.sqrt(1-z*z)
        yield np.array([math.cos(az)*r,math.sin(az)*r,z])
    yield np.array([0.,0.,1.])
    yield np.array([0.,0.,-1.])


def cameras(data,poses,width):
    vertices=data[:,:,:3].reshape(-1,3)
    lo=vertices.min(axis=0).astype(float)
    hi=vertices.max(axis=0).astype(float)
    aim=(lo+hi)/2
    delta=np.array(list(itertools.product(*zip(lo-aim,hi-aim))))
    height=width*3//4
    focal=36
    for direction in orbits(poses):
        up0=[0.,0.,1.]if abs(direction[2])<.999 else [0.,1.,0.]
        right=lens.unit(np.cross(-direction,up0))
        up=np.cross(right,-direction)
        # Fit all eight corners in perspective with 6% breathing room.
        span=np.maximum(abs(delta@right),abs(delta@up)*width/height)
        dist=np.max(delta@direction+span*(2*focal/36)*1.06)
        eye=aim+direction*(dist+max(.001,np.linalg.norm(hi-lo)*.01))
        yield [eye.tolist(),aim.tolist(),focal]


class Carrier:
    """Reuse one acceleration structure across every view of a scaled mesh."""
    def __init__(self,packed,n,alpha):
        self.n=n
        self.data=np.concatenate([v.reshape(-1,3,8)for v,_ in packed.values()])
        self.owners=np.concatenate([ids for _,ids in packed.values()])
        require(len(self.data)==len(self.owners)>0 and self.owners.min()>=0
                and self.owners.max()<n,'bad packed owner range')
        self.marked=None
        self.alpha=alpha
        d=self.data[:,1:]-self.data[:,:1]
        self.normal=lens.unit(np.cross(d[:,0,:3],d[:,1,:3]))
        if 'leafcards' in packed:
            require(alpha is not None,'Missing native alpha mask')
            self.d=d
            self.marked=np.repeat([k=='leafcards'for k in packed],[len(o)for _,o in packed.values()])
        self.scene=lens.EmbreeScene()
        self.mesh=lens.TriangleMesh(self.scene,np.ascontiguousarray(self.data[:,:,:3]))

    def frame(self,pose,width):
        eye,aim,focal=pose
        rays=lens.camera(eye,aim,focal,width,width*3//4)
        origins=np.tile(np.asarray(eye,dtype='f'),(len(rays),1))
        stats={}
        if self.marked is not None:
            hit=lens._through(self.scene,origins,rays,self.data,self.d,self.marked,self.alpha,stats)
        else:
            hit=self.scene.run(origins,rays,output=1)
        keep=hit['geomID']>=0
        tri=hit['primID'][keep]
        reverse=np.sum(-rays[keep]*self.normal[tri],axis=1)<0
        owners=self.owners[tri]
        # First two columns include covered portions of masked stock.
        front=~reverse
        rows=np.zeros((self.n,4),dtype=np.int32)
        rows[:,0]=np.bincount(owners[front],minlength=self.n)
        rows[:,1]=np.bincount(owners[reverse],minlength=self.n)
        if self.marked is not None:
            marked=self.marked[tri]
            rows[:,2]=np.bincount(owners[marked&front],minlength=self.n)
            rows[:,3]=np.bincount(owners[marked&reverse],minlength=self.n)
        require(int(rows[:,:2].sum())==len(tri),'lost first hits')
        return rows,stats


def sample(packed,families,stats,poses,width,mask):
    """Return a sparse matrix of per-camera family counts in camera order."""
    counts=np.zeros(len(families),np.int64)
    for _,ids in packed.values():
        counts+=np.bincount(ids,minlength=len(counts))
    require(counts.tolist()==[s[0]for s in stats],'measured face ownership changed')
    require(len(set(families))==len(families),'duplicate family')
    keep=np.flatnonzero(counts)
    rows=[[]for _ in range(len(families))]
    result=dict(cameras=[],families=[])
    if not len(keep):return result
    scene=Carrier(packed,len(families),mask)
    if scene.marked is not None:result['maskStats']=[]
    for cam,pose in enumerate(cameras(scene.data,poses,width)):
        result['cameras'].append(pose)
        values,cutout=scene.frame(pose,width)
        if cutout:result['maskStats'].append(cutout)
        for i in np.flatnonzero(values[:,0]+values[:,1]):
            rows[i].append([cam,*values[i].tolist()])
    result['families']=[[families[i],rows[i]]for i in keep]
    return result


def check_pack(f,mesh,faces,job):
    require(mesh==job['mesh'] and faces==job['faces'],'packed vertices or faces changed')
    require(pack.owner_digest(f)==job['owners'],'packed owner order changed')
    rows=[[d['id'],d['kind'],d['operator'],d['occurrences'],int(f.active[i]),f.buried[i],
           d['materials'],d['join'],d['exposure'],d['profile']]for i,d in enumerate(f.parts)]
    require(encoded(rows)==encoded(job['families']),'construction descriptors changed')


def add_counts(t,row):
    t['variants']+=1
    t['poses']+=len(row['cameras'])
    t['copies']+=row['copies']
    for _,hits in row['families']:
        t['familyVariantPairs']+=1
        front=max((r[1]for r in hits),default=0)
        t['front']+=int(front>0)
        t['front64']+=int(front>=64)
        t['front256']+=int(front>=256)
        t['reverse']+=int(any(r[2]for r in hits))
        t['reverseOnly']+=int(bool(hits)and not front)
        t['masked']+=int(any(r[3]or r[4]for r in hits))
        t['noHit']+=int(not hits)


def plan(con,args,receipt):
    keys=set(args.piece or ())
    jobs=con.execute('SELECT zone,piece,lod,copies,error,data FROM scoped_job ORDER BY zone,piece,lod')
    selected=[]
    ordinal=0
    total=0
    for zone,key,lod,copies,error,blob in jobs:
        total+=1
        require(blob and not error,('incomplete pack',zone,key,lod))
        doc=json.loads(zlib.decompress(blob))
        variants=doc['variants']
        require(copies==sum(sum(v['scope'].values())for v in variants)
                and len({tuple(v['scale'])for v in variants})==len(variants)>0,('bad placements',key))
        if ((not args.zone or args.zone==zone)and (not keys or key in keys)
                and (args.lod is None or lod==args.lod)):
            selected.append((zone,key,lod,ordinal+1,len(variants)))
        ordinal+=len(variants)
    require(total==receipt['jobs'],'incomplete job list')
    require(not keys-{a[1]for a in selected},'one or more requested pieces missing')
    require(selected,'no matching jobs')
    return selected[:args.limit]


def replay_frames(args):
    """Yield a manifest then verified meshes, one scaled variant at a time."""
    root=Path.cwd()
    receipt=args.receipt
    jobs=plan(args.con,args,receipt)
    meta=json.loads((root/'materials/index.json').read_bytes())
    if args.leafcards:meta.setdefault('leafcards',[1.])
    opts=root/'plans/finishes.json'
    finishes=json.loads(opts.read_bytes())if opts.exists()else {}
    # Only the native cutout is consulted. Opaque materials need no texture files.
    maskfile=args.maps/'leafcards_a.png'
    alpha=None
    maskhash=None
    if args.leafcards and maskfile.is_file():
        alpha,maskhash=lens._mask(args.maps)
    header=dict(type='manifest',schema=SCHEMA,packReceipt=receipt,packSHA256=args.digest,
                versions=versions(),alphaSHA256=maskhash,
                width=args.width,height=args.width*3//4,poses=args.poses,jobs=len(jobs),
                variants=sum(j[-1] for j in jobs),completeSelection=len(jobs)==receipt['jobs'],
                camera=['eye','aim','lensMM'],family=['family','hits'],
                hit=['cameraIndex',*CHANNELS],
                scope='Isolated geometry only. No rendered observations or approval. Camera IDs are [variantIndex, zero-based cameraIndex]. Masked counts are included in front and reverse. Front64 and front256 require that many pixels in one frame.')
    total=0
    libraries={}
    yield header
    for i,(zone,key,lod,ordinal,size)in enumerate(jobs):
        if zone not in libraries:
            with patch.object(np,'save',lambda *a,**k:None),patch.object(Image,'save',lambda *a,**k:None):
                libraries[zone]=inv.registry(root,args.output.parent.resolve(),zone)
        blob,=args.con.execute('SELECT data FROM scoped_job WHERE zone=? AND piece=? AND lod=?',
                               (zone,key,lod)).fetchone()
        job=json.loads(zlib.decompress(blob))
        try:
            f,mesh,faces=pack.replay(libraries[zone][key],zone,key,lod,receipt['profile'],meta,finishes)
            check_pack(f,mesh,faces,job)
            ids=[r[0]for r in job['families']]
            for j,v in enumerate(job['variants']):
                packed,digest=pack.scale_mesh(f.packed,v['scale'])
                require(digest==v['sha'],'scaled geometry changed')
                row=dict(type='variant',variantIndex=ordinal+j,zone=zone,piece=key,lod=lod,
                         scale=v['scale'],copies=sum(v['scope'].values()),scopes=v['scope'],
                         geometry=digest,mesh=mesh,owners=job['owners'])
                total+=1
                yield row,packed,ids,v["stats"],alpha
                del packed,row
            del f
        except Exception as exc:
            raise ValueError((zone,key,lod,str(exc))) from exc
        if (i+1)%25==0:print(i+1,'/',len(jobs),'jobs complete',file=sys.stderr,flush=True)
    require(total==header['variants'],'variant count changed')
    require(header['versions']==versions() and args.digest==sha(args.database),'pack or sight inputs changed')
    if maskhash:require(maskhash==sha(maskfile),'alpha changed during run')

def run(args):
    frames=replay_frames(args)
    yield next(frames)
    total=Counter()
    for row,packed,ids,stats,alpha in frames:
        row.update(sample(packed,ids,stats,args.poses,args.width,alpha))
        add_counts(total,row)
        yield row
    yield dict(type='end',totals=total)


def write(stream,records):
    digest=hashlib.sha256()
    done=False
    for item in records:
        require(not done,'unexpected data after footer')
        if item['type']=='end':
            done=True
            item=dict(item,payloadSHA256=digest.hexdigest())
        line=encoded(item).encode()+b'\n'
        stream.write(line)
        digest.update(line)
    require(done,'missing footer')
    return item


def check_row(header,row):
    count=len(row['cameras'])
    expected=header['poses']if row['families']else 0
    require(count==expected,'wrong pose count')
    require(all(len(p)==3 and len(p[0])==len(p[1])==3 and p[2]>0 and
                all(math.isfinite(x)for x in (*p[0],*p[1],p[2]))for p in row['cameras']),
            'invalid camera')
    require(len(row['scale'])==3 and all(x>0 and math.isfinite(x)for x in row['scale']),'invalid scale')
    require(sum(row['scopes'].values())==row['copies']>0
            and all(type(x)is int and x>0 for x in row['scopes'].values()),'invalid scope')
    samples=header['width']*header['height']
    used=[0]*count
    seen=set()
    masked='maskStats' in row
    if masked:
        require(header['alphaSHA256'] and len(row['maskStats'])==count and
                all(s['rays']==samples for s in row['maskStats']),'mask receipt')
    for uid,hits in row['families']:
        require(uid and uid not in seen,'duplicate family')
        seen.add(uid)
        previous=-1
        for hit in hits:
            require(all(type(x)is int for x in hit),'noninteger count')
            i,f,b,cf,cb=hit
            require(previous<i<count and f+b>0 and 0<=cf<=f and 0<=cb<=b,'invalid hit')
            require(masked or not(cf or cb),'mask missing')
            previous=i
            used[i]+=f+b
    require(all(n<=samples for n in used),'more hits than pixels')


def read(path,database=None):
    """Validate the complete gzip, digest and totals before returning a report."""
    digest=hashlib.sha256()
    total=Counter()
    header=footer=None
    previous=0
    with gzip.open(path,'rb')as src:
        for raw in src:
            row=json.loads(raw)
            require(footer is None,'data after footer')
            if header is None:
                require(row['type']=='manifest' and row['schema']==SCHEMA,'invalid manifest')
                header=row
            elif row['type']=='variant':
                require(row['variantIndex']>previous,'variant order')
                check_row(header,row)
                previous=row['variantIndex']
                add_counts(total,row)
            else:
                require(row['type']=='end'and row['payloadSHA256']==digest.hexdigest(),'payload digest')
                footer=row
            digest.update(raw)
    require(footer and dict(total)==footer['totals'] and total['variants']==header['variants'],'incomplete sight report')
    if database is not None:require(header['packSHA256']==sha(database),'different pack digest')
    return header,footer


def sweep(args):
    with patch.object(inv,'run',save),redirect_stdout(sys.stderr):
        return inv.with_foliage(args)


def save(args):
    with tempfile.NamedTemporaryFile(dir=args.output.parent,prefix='.sight-',delete=False)as tmp:
        pending=Path(tmp.name)
    try:
        with pending.open('wb')as dst,gzip.GzipFile(filename='',fileobj=dst,mode='wb',mtime=0,compresslevel=5) as stream:
            footer=write(stream,run(args))
        read(pending)
        os.link(pending,args.output)
        return footer
    finally:
        pending.unlink(missing_ok=True)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('database',type=Path)
    p.add_argument('output',nargs='?',type=Path)
    p.add_argument('--verify',action='store_true',help='The sole positional argument is the completed gzip')
    p.add_argument('--against',type=Path,help='Also check digest of this DB with --verify')
    p.add_argument('--maps',type=Path,default=Path('materials'))
    p.add_argument('--poses',type=int,choices=range(8,15),default=12)
    p.add_argument('--width',type=int,default=192)
    p.add_argument('--piece',action='append')
    p.add_argument('--zone',choices=('exterior','room'))
    p.add_argument('--lod',type=int,choices=(0,1))
    p.add_argument('--limit',type=int)
    args=p.parse_args(argv)
    try:
        if args.verify:
            require(args.output is None,'supply only the gzip for verification')
            print(encoded(read(args.database,args.against)[1]))
            return
        require(args.against is None,'use --against with --verify only')
        require(args.output and not args.output.exists(),'a fresh output path is required')
        require((args.limit is None or args.limit>0)and 32<=args.width<=1024,'invalid limit or width')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.digest=sha(args.database)
        with closing(sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True))as args.con:
            args.con.execute('PRAGMA query_only=ON')
            args.con.execute('BEGIN')
            row,=args.con.execute('SELECT stamp FROM receipt').fetchall()
            args.receipt=json.loads(row[0])
            require(args.receipt['schema']==2 and args.receipt['columns'][0]=='faces'
                    and args.receipt['profile']in ('game','source'),'unsupported pack')
            args.leafcards=args.receipt['leafcards']
            print(encoded(sweep(args)))
    except (OSError,ValueError,TypeError,KeyError,IndexError,EOFError,zlib.error,sqlite3.Error)as exc:
        p.error(str(exc))


if __name__=='__main__':
    main()
