"""Stream placed stock through the real packer, retain measurements only.

python src/stock_pack.py Review/pack-game.db --profile game --leafcards
python src/stock_pack.py Review/pack-game.db --summary --family ID
python src/stock_pack.py Review/next.db --leafcards --reuse Review/pack-game.db

A database is specific to one profile, kit recipe, foliage setting and placement
snapshot. One transaction covers one unique registry/key/level including all
placed scales. The stored hashes compare a replay to the supplied planning
atlas. They do not assert that the packed game object is installed or visible.
"""
import argparse
from collections import Counter,defaultdict
import hashlib,json,math,os,sqlite3,struct,subprocess,sys,tempfile,time,zlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
import grain
import stock_inventory as inv
from stock_trace import TracedFabric,identity,encoded,ROOM_ALIASES

# This matches the 60,000 corner limit in export.py. A shared shape touch
# must never be summed across all its families to estimate draw calls.
CHUNK=20000
KEYS=('faces','features','longEdges','flatDiscs','facetCandidates','degenerateFaces','nonManifoldEdges')
COLUMNS=[grain.KEYS.index(k) for k in KEYS]
PEAKS=['longest','diameter']
MAXCOL=[grain.KEYS.index(k) for k in PEAKS]


class Origin(Counter):
    """Follow the tracer's retained counters, even for interrupted panels."""
    def update(self,other=None,**kw):
        if isinstance(other,Origin):
            other.owner=self
        super().update(other,**kw)


class Tagged(TracedFabric):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.tags=defaultdict(list)

    def _capture(self,frame,method,signature,args,kwargs,delta):
        event=Origin(delta)
        super()._capture(frame,method,signature,args,kwargs,event)
        target=getattr(event,'owner',event)
        for m,n in delta.items():
            self.tags[m].extend([target]*n)

    def finish(self):
        report=super().finish()
        self.parts=report['rows'].copy()
        lookup={r['id']:i for i,r in enumerate(self.parts)}
        self.owners=[]
        for fields,origin,source,length,delta in self._events:
            surfaces=sorted({self._aliases.get(m,m) for m in delta})
            token=identity(dict(fields,materials=surfaces))
            delta.index=len(self.owners)
            self.owners.append(lookup[token])
        self.raw_ids={}
        for m in self.raw:
            src=report.get('rawSources',{}).get(m)
            definition=dict(kind='raw' if src else 'unknownRaw',
                operator=src['operator'] if src else 'unassigned raw',materials=[m],lod=self.lod,
                join='unspecified',exposure=self._environment,profile={'generator':src['generator'] if src else self.key})
            self.raw_ids[m]=len(self.owners)
            self.owners.append(len(self.parts))
            self.parts.append(dict(definition,id=identity(definition),occurrences=0))
        self.owners=np.asarray(self.owners,dtype=np.int32)
        if self._environment=='room':
            for old,new in ROOM_ALIASES.items():
                if old in self.tags:self.tags[new].extend(self.tags.pop(old))
        return report

    def order(self):
        """Reproduce the packer's stable grouping and pre-relief fan mask.
        Each ID denotes a physical invocation or one named raw writer.
        """
        result={m:[np.full(len(v)//3,self.raw_ids[m],dtype=np.int32)] for m,v in self.raw.items()}
        pavers=getattr(self,'paver_faces',())
        for m,faces in self.faces.items():
            if len(self.tags[m])!=len(faces):raise ValueError(('face count changed',m))
            groups=defaultdict(list)
            for (p,q,s),tag in zip(faces,self.tags[m]):
                kind=1+int(id(p) in self.paver_crowns) if id(p) in pavers else 0
                groups[len(p),kind].append((p,tag.index))
            # Pavers append after ordinary groups, shoulders before crowns.
            for (size,kind),rows in sorted(groups.items(),key=lambda item:item[0][1]):
                pts,ids=zip(*rows)
                p=np.asarray(pts)
                fan=np.array([[0,i-1,i] for i in range(2,size)])
                p=p[:,fan].reshape(-1,3,3)
                keep=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-9
                repeated=np.repeat(np.asarray(ids,dtype=np.int32),size-2)
                result.setdefault(m,[]).append(repeated[keep])
        return {m:np.concatenate(rows) for m,rows in result.items()}

    def shadow(self,fn,inputs,owners,*args,**kw):
        """Replay a resampler on a private copy with two owner markers in
        normal channels. Both samplers use XYZ and UV only for their cuts.
        Compare every XYZ and UV with the untouched real output. A triangle
        crossing an ownership seam stays unassigned.
        """
        result=fn(inputs,*args,**kw)
        n=result.size//24
        if len(owners)*24!=inputs.size:
            raise ValueError('Unexpected source span')
        if not len(owners):return result,owners
        if owners.min()==owners.max():
            return result,np.full(n,owners[0],np.int32)
        if len(self.owners)>=2**24:raise ValueError('Too many stock occurrences')
        tagged=inputs.copy()
        def codes(a):
            return np.stack([a,((a.astype(np.int64)+17)*2654435761)%8388593],axis=-1)
        tagged.reshape(-1,3,8)[:,:,3:5]=codes(owners)[:,None,:]
        trial=fn(tagged,*args,**kw)
        if (trial.shape!=result.shape or not np.array_equal(trial[...,:3],result[...,:3])
             or not np.array_equal(trial[...,6:],result[...,6:])):
            raise ValueError('Resampling ownership changed the cut')
        labels=trial.reshape(-1,3,8)[:,:,3:5]
        idx=labels[:,0,0].astype(np.int32)
        mixed=np.any(labels!=codes(idx)[:,None,:],axis=(1,2))
        if mixed.any():
            if self.ambiguous is None:
                self.ambiguous=len(self.owners)
                self.owners=np.append(self.owners,np.int32(len(self.parts)))
                desc=dict(kind='mixed',operator='mixed resampling seam',profile={},materials=[],
                          join='unspecified',lod=self.lod,exposure=self._environment)
                self.parts.append(dict(desc,id=identity(desc),occurrences=0))
            idx[mixed]=self.ambiguous
        return result,idx

    def pack(self,*args,**kwargs):
        import solids,tooling,weathering
        ids=self.order()
        self.ambiguous=None
        self.buried=Counter()
        cover,exterior=solids.cover,solids.exterior
        profiles,refine=tooling.profiles,weathering.refine
        splits=[]
        def resample(v,*a,**kw):
            # relief.form separates material groups and, for mixed timber,
            # reorders end cuts into two complete arrays before sampling.
            frame=sys._getframe(1).f_locals
            main,m=frame['v'],frame['mat']
            if v is main:
                n=len(v)//3
                result,labels=self.shadow(profiles,v,ids[m][:n],*a,**kw)
                ids[m]=np.concatenate([labels,ids[m][n:]])
            else:
                if m!='endgrain' or len(splits)>=2:raise ValueError('Unexpected resampling split')
                cut=frame['drift_cut']
                mask=cut if splits else ~cut
                if not np.array_equal(main[np.repeat(mask,3)],v):
                    raise ValueError('Unexpected mixed timber order')
                result,labels=self.shadow(profiles,v,ids[m][mask],*a,**kw)
                splits.append(labels)
                if len(splits)==2:ids[m]=np.concatenate(splits)
            return result
        def weather(tri,c,limit):
            result,ids[c.material]=self.shadow(refine,tri,ids[c.material],c,limit)
            return result
        def bury(mesh,*a,**kw):
            masks=[]
            def record(*a,**kw):
                result=cover(*a,**kw)
                masks.append(result[0]>=0)
                return result
            with patch.object(solids,'cover',record):
                result=exterior(mesh,*a,**kw)
            if not mesh:return result
            if len(masks)!=1:raise ValueError('Unexpected burial mask')
            offset=0
            for m,v in mesh.items():
                tags=ids[m]
                if len(tags)*3!=len(v):raise ValueError(('pre-burial count changed',m))
                mask=masks[0][offset:offset+len(tags)]
                offset+=len(tags)
                if mask.sum()!=self.reduction['perMaterial'][m]:
                    raise ValueError(('burial order mismatch',m))
                self.buried.update(map(int,self.owners[tags[mask]]))
                ids[m]=tags[~mask]
            if offset!=len(masks[0]):raise ValueError('Incomplete mask')
            return result
        with patch.object(solids,'exterior',bury),patch.object(tooling,'profiles',resample),patch.object(weathering,'refine',weather):
            mesh=super().pack(*args,**kwargs)
        if len(splits)==1:raise ValueError('Incomplete end cuts')
        active=np.zeros(len(self.owners),dtype=bool)
        self.packed={}
        for m,v in mesh.items():
            if len(ids[m])*3!=len(v):raise ValueError(('post-pack length changed',m))
            tags=ids.pop(m)
            active[tags]=True
            self.packed[self._aliases.get(m,m)]=(v,self.owners[tags])
        if any(map(len,ids.values())):raise ValueError('Owner omitted')
        self.active=np.bincount(self.owners[active],minlength=len(self.parts))
        return mesh


def replay(fn,zone,key,lod,profile,meta,finishes):
    made=[]
    def fabric(*a,**kw):
        made.append(Tagged(*a,**kw))
        return made[-1]
    with patch.object(inv,'TracedFabric',fabric):
        report,digest,total=inv.emit(fn,zone,key,lod,profile,meta,finishes,True)
    f,=made
    if digest!=inv.hash_mesh([(m,len(v),inv.sha(np.ascontiguousarray(v,dtype='<f4')))
                              for m,(v,ids) in f.packed.items()]):
        raise ValueError('Tag and packed material order differ')
    return f,digest,total


def scale_mesh(packed,scale):
    scale=tuple(scale)
    if not all(math.isfinite(s) and s>0 for s in scale):
        raise ValueError('Invalid scale')
    h=hashlib.sha256(struct.pack('<3d',*scale))
    result={}
    for m,(v,ids) in packed.items():
        if scale!=(1.,1.,1.):
            v=v.copy()
            v[:,:3]*=scale
            v[:,3:6]/=scale
            v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1,keepdims=True)
        if not np.isfinite(v).all():raise ValueError(('invalid scaled group',m))
        h.update(m.encode()+b'\0'+struct.pack('<Q',len(v)))
        h.update(v)
        result[m]=(v,ids)
    return result,h.hexdigest()


def runs(groups,split=True):
    """Preserve exact triangle order and therefore weld and first-edge order.
    Only use grain fields independent of same-material adjacency. Splitting
    does change seam counts, planar regions and straight runs. Do not report
    these here. One entire carrier always enters the kernel together.
    """
    for m,(v,ids) in groups.items():
        if not len(ids):continue
        if len(ids)*3!=len(v):raise ValueError('Missing packed owner')
        stops=np.flatnonzero(ids[1:]!=ids[:-1])+1 if split else []
        first=0
        for stop in [*stops,len(ids)]:
            yield m,first,int(ids[first]) if split else 0,v[3*first:3*stop]
            first=stop


def metrics(groups,nfamilies,split=True):
    counts=np.zeros((nfamilies,len(KEYS)),dtype=np.int64)
    peaks=np.zeros((nfamilies,len(PEAKS)))
    shapes=0
    chunks=Counter()
    for m,(_,ids) in groups.items():
        for start in range(0,len(ids),CHUNK):
            shapes+=1
            chunks.update(map(int,np.unique(ids[start:start+CHUNK])))
    packets=list(runs(groups,split))
    if packets:
        with tempfile.TemporaryFile() as output:
            with subprocess.Popen([grain.binary()],stdin=subprocess.PIPE,stdout=output) as proc:
                proc.stdin.write(struct.pack('i',len(packets)))
                for _,_,_,v in packets:
                    proc.stdin.write(struct.pack('i',len(v)//3))
                    proc.stdin.write(memoryview(v).cast('B'))
                proc.stdin.close()
                if proc.wait():raise RuntimeError('grain failed')
            output.seek(0)
            for m,first,i,v in packets:
                fields=output.readline().split()
                if len(fields)!=len(grain.KEYS) or int(fields[0])*3!=len(v):
                    raise ValueError(('grain stream out of sync',m,first))
                for k,index in enumerate(COLUMNS):counts[i,k]+=int(fields[index])
                for k,index in enumerate(MAXCOL):peaks[i,k]=max(peaks[i,k],float(fields[index]))
            if output.read():raise ValueError('extra grain output')
    return counts,peaks,chunks,shapes

def snapshot(paths):
    """Bind the supplied atlas index and binary streams independently of the kit."""
    h=hashlib.sha256()
    folders={scope:path.parent for values in paths.values() for scope,path,parts in values}
    for scope,folder in sorted(folders.items()):
        h.update(scope.encode()+b'\0')
        for filename in ('city.json','city0.bin','city1.bin'):
            with (folder/filename).open('rb') as stream:
                h.update(hashlib.file_digest(stream,'sha256').digest())
    return h.hexdigest()


def placement_map(invdb):
    index=defaultdict(lambda:defaultdict(Counter))
    for scope,ordinal,zone,piece,scale in invdb.execute(
            'SELECT scope,ordinal,zone,piece,scale FROM placements ORDER BY scope,ordinal'):
        index[zone,piece][tuple(json.loads(scale))][scope]+=1
    return index


def owner_digest(f):
    """Order matters on a weld and in export chunks. Equal mesh bytes alone
    cannot attest the ownership of two triangles within a mixed group.
    """
    h=hashlib.sha256(encoded([p['id'] for p in f.parts]).encode())
    for m,(v,ids) in f.packed.items():
        h.update(m.encode()+b'\0'+struct.pack('<Q',len(ids)))
        h.update(np.asarray(ids,dtype='<i4'))
    return h.hexdigest()


def donor(path,stamp):
    if not path:return None
    conn=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    header=json.loads(conn.execute('SELECT stamp FROM receipt').fetchone()[0])
    if not header or any(header.get(field)!=stamp[field] for field in
                         ('schema','kernel','chunkTriangles','columns')):
        raise ValueError('Earlier DB lacks compatible owner or kernel receipts')
    def get(job):
        row=conn.execute('SELECT data FROM scoped_job WHERE zone=? AND piece=? AND lod=? AND data IS NOT NULL',job).fetchone()
        return json.loads(zlib.decompress(row[0])) if row else None
    return get


def check_one(fn,job,profile,meta,finishes,atlas,uses,prior=None):
    zone,piece,lod=job
    f,digest,total=replay(fn,zone,piece,lod,profile,meta,finishes)
    record=dict(mesh=digest,owners=owner_digest(f),faces=total,variants=[],families=[])
    installed={scope:inv.installed(path,parts) for scope,path,parts in atlas}
    record['installed']=installed
    for i,row in enumerate(f.parts):
        record['families'].append([row['id'],row['kind'],row['operator'],row['occurrences'],
                                 int(f.active[i]),f.buried[i],row['materials'],row['join'],
                                 row['exposure'],row['profile']])
    eligible=bool(prior and prior['mesh']==digest and prior['owners']==record['owners'])
    cached={v['sha']:v for v in prior['variants']} if eligible else {}
    for scale,locations in sorted(uses.items()):
        packed,h=scale_mesh(f.packed,scale)
        if h in cached:
            prior_variant=cached[h]
            rows=prior_variant['stats']
            if (tuple(prior_variant['scale'])!=scale or len(rows)!=len(f.parts)
                or sum(r[0] for r in rows)!=total):
                raise ValueError('Inconsistent previous measurement')
            record['variants'].append(dict(scale=scale,scope=locations,sha=h,reused=True,
                shapes=prior_variant['shapes'],stats=rows))
            continue
        stats,peaks,chunks,shapes=metrics(packed,len(f.parts))
        if int(stats[:,0].sum())!=total:raise ValueError('triangle attribution mismatch')
        # Preserve first material and local triangle of every retained family
        # as a reproducible inspection locator. A locator is not a visibility test.
        samples=[None]*len(f.parts)
        for m,(v,ids) in packed.items():
            for i,j in zip(*np.unique(ids,return_index=True)):
                if samples[i] is None:samples[i]=[m,int(j)]
        record['variants'].append(dict(scale=scale,scope=locations,sha=h,shapes=shapes,reused=False,
            stats=[[*c,*p,chunks[i],samples[i]] for i,(c,p) in enumerate(zip(stats.tolist(),peaks.tolist()))]))
    return record


def recipe(root):
    grainpath=Path(grain.__file__).resolve()
    files=(Path(__file__),grainpath,grainpath.with_suffix('.cpp'))
    kernel=inv.sha(encoded([inv.sha(p.read_bytes()) for p in files]).encode())
    return inv.sha(encoded([inv.recipe(root),kernel]).encode()),kernel


def sweep(args):
    root=Path.cwd()
    kit,kernel=recipe(root)
    invdb=inv.database(':memory:')
    paths=inv.scan(invdb,args.atlas,kit,args.profile)
    uses=placement_map(invdb)
    queue=list(inv.queue(invdb,args.profile,None,None,True))
    stamp=dict(schema=2,kernel=kernel,recipe=kit,profile=args.profile,leafcards=args.leafcards,
               atlas=snapshot(paths),jobs=len(queue),chunkTriangles=CHUNK,
               columns=[*KEYS,*PEAKS,'shapeTouches','firstTriangle'])
    previous=getattr(args,'reuse',None)
    if previous and previous.resolve()==args.db.resolve():
        raise ValueError('Keep the donor separate from the working snapshot')
    prior=donor(previous,stamp)
    args.db.parent.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(args.db)
    db.executescript("""
      CREATE TABLE IF NOT EXISTS receipt(stamp TEXT NOT NULL);
      CREATE TABLE IF NOT EXISTS scoped_job(zone TEXT,piece TEXT,lod INTEGER,copies INTEGER,
          elapsed REAL,error TEXT,data BLOB,PRIMARY KEY(zone,piece,lod)) WITHOUT ROWID;
    """)
    with db:
        old=db.execute('SELECT stamp FROM receipt').fetchone()
        if old and json.loads(old[0])!=stamp:
            raise ValueError('Different kit, profile or atlas. Choose a fresh output database.')
        if not old:
            db.execute('INSERT INTO receipt VALUES (?)',(encoded(stamp),))
            db.executemany('INSERT INTO scoped_job(zone,piece,lod,copies) VALUES(?,?,?,?)',
                        ((*job,sum(sum(v.values()) for v in uses[job[:2]].values())) for job in queue))
    done={tuple(r) for r in db.execute('SELECT zone,piece,lod FROM scoped_job WHERE data IS NOT NULL')}
    unknown=set(args.piece or [])-{j[1] for j in queue}
    if unknown:raise ValueError(('Unknown pieces',sorted(unknown)))
    todo=[j for j in queue if j not in done and (not args.piece or j[1] in args.piece)
          and (args.lod is None or j[2]==args.lod)][:args.limit]
    print('snapshot',stamp,'cached',len(done),'new',len(todo),flush=True)
    materials=json.loads((root/'materials/index.json').read_bytes())
    if args.leafcards:materials.setdefault('leafcards',[1.])
    opts=root/'plans/finishes.json'
    finishes=json.loads(opts.read_bytes()) if opts.exists() else {}
    libs={}
    start=time.monotonic()
    failed=0
    for i,job in enumerate(todo):
        zone,piece,lod=job
        if zone not in libs:
            # District setup writes diagnostic files into its own temporary
            # directory. The sampled grid used by constructors stays in memory.
            from PIL.Image import Image
            with patch.object(np,'save',lambda *args,**kw:None),patch.object(Image,'save',lambda *args,**kw:None):
                libs[zone]=inv.registry(root,args.db.resolve().parent,zone)
        t=time.monotonic()
        data=error=None
        try:
            doc=check_one(libs[zone][piece],job,args.profile,materials,finishes,
                          paths[job],uses[job[:2]],prior(job) if prior else None)
            data=zlib.compress(encoded(doc).encode(),4)
        except Exception as exc:
            import traceback
            error=type(exc).__name__+' '+str(exc)
            failed+=1
            print('error',job,error,file=sys.stderr,flush=True)
            if failed<=4:traceback.print_exc()
        with db:
            db.execute('UPDATE scoped_job SET elapsed=?,error=?,data=? WHERE zone=? AND piece=? AND lod=?',
                       (time.monotonic()-t,error,data,*job))
        if i%25==0 or i+1==len(todo):
            print(i+1,'/',len(todo),piece,lod,round(time.monotonic()-start,2),'s',flush=True)
        if failed>20:break
    if recipe(root)!=(kit,kernel) or snapshot(paths)!=stamp['atlas']:
        with db:db.execute("UPDATE receipt SET stamp='null'")
        raise ValueError('Inputs changed during measurement, discard this snapshot')
    db.close()
    return int(bool(failed))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('db',type=Path)
    parser.add_argument('--profile',choices=('game','source'),default='game')
    parser.add_argument('--leafcards',action='store_true')
    parser.add_argument('--atlas',type=Path,default=Path('atlas'))
    parser.add_argument('--lod',type=int,choices=(0,1))
    parser.add_argument('--piece',action='append')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--reuse',type=Path,help='Read matching grain results from an older DB')
    parser.add_argument('--summary',action='store_true')
    parser.add_argument('--family')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.summary or args.family:
        from stock_pack_report import report
        return report(args)
    if args.limit is not None and args.limit<1:parser.error('Choose a positive limit')
    if args.profile=='source' and args.leafcards:
        parser.error('--leafcards requires --profile game')
    with patch.object(inv,'run',sweep):
        return inv.with_foliage(args)


if __name__=='__main__':
    raise SystemExit(main())
