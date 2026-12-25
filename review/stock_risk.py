"""Measure which generator warnings can be approached in isolated stock.

Run python src/stock_risk.py OUTPUT.db --leafcards on a prepared site.
The DB records the exact triangle owners and limits evidence to each scaled
buffer. Use python src/stock_risk.py OUTPUT.db --summary for a review list.
"""
import argparse,hashlib,json,sqlite3,subprocess,struct,zlib
from pathlib import Path
from unittest.mock import patch
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL.Image import Image
import stock_pack as pack,stock_inventory as inv,grain
from stock_lens import unit
NAMES=['disc','edge','facet','multi','collapsed']

def warnings(groups):
    packets=[v for v,_ in groups.values() if len(v)]
    blocks=[struct.pack('i',len(packets))]
    for v in packets:
        blocks.extend([struct.pack('i',len(v)//3),v.tobytes()])
    out=subprocess.run([grain.binary(),'--risks'],input=b''.join(blocks),stdout=subprocess.PIPE,check=True)
    return np.frombuffer(out.stdout,'i').reshape(-1,4)

def trace(groups,count):
    """Shoot from inset witnesses on each side of a feature into its front
    hemisphere. Two-sided opaque triangles obstruct. Masked cards never block
    a ray. A 150 mm segment is a proxy for close inspection in a recess.
    """
    marks=warnings(groups)
    n=len(marks)
    if not n:return []
    names=list(groups)
    first=np.cumsum([0]+[len(ids) for v,ids in groups.values()])
    owner=np.concatenate([ids for v,ids in groups.values()])
    mesh=np.concatenate([v.reshape(-1,3,8)[:,:,:3] for v,_ in groups.values()])
    opaque=np.ones(len(mesh),bool)
    for i,name in enumerate(names):
        if name in ('leafcards','ricecards'):opaque[first[i]:first[i+1]]=False
    scene=EmbreeScene()
    shape=TriangleMesh(scene,np.ascontiguousarray(mesh[opaque])) if opaque.any() else None
    code,index,side,adj=marks.T
    t=mesh[index]
    area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
    extent=2*area/np.maximum(1e-10,np.linalg.norm(t-np.roll(t,1,axis=1),axis=2).sum(axis=1))
    a=np.arange(n)
    p,q=t[a,side],t[a,(side+1)%3]
    edge=side>=0
    extent[edge]=np.linalg.norm(q[edge]-p[edge],axis=1)
    mid=np.where(edge[:,None],(p+q)*.5,t.mean(axis=1))
    seen=np.zeros(n,bool)
    origins=np.zeros_like(mid)
    for ids in (index,adj):
        active=np.flatnonzero((ids>=0)&~seen&(code!=4))
        if not len(active):continue
        face=mesh[ids[active]]
        centre=face.mean(axis=1)
        N=unit(np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0]))
        U=unit(face[:,1]-face[:,0])
        V=np.cross(N,U)
        start=mid[active]*.96+centre*.04+N*.00004
        for ray in (N,unit(N+.96*U),unit(N-.96*U),unit(N+.96*V),unit(N-.96*V)):
            here=~seen[active]
            if not here.any():break
            j=active[here]
            if shape is not None:
                hits=scene.run(np.ascontiguousarray(start[here]),np.ascontiguousarray(ray[here]),output=1)
                ok=(hits['geomID']<0)|(hits['tfar']>.15)
            else:ok=np.ones(len(j),bool)
            seen[j[ok]]=True
            origins[j[ok]]=(start[here]+ray[here]*.149)[ok]
    # Masked primitives need the independent texture-aware front/back proof.
    categories=np.where(code==4,3,np.where(~opaque[index],2,seen.astype(int)))
    bucket=(owner[index]*5+code)*4+categories
    totals=np.bincount(bucket,minlength=count*20)
    order=np.argsort(extent)
    maximum=np.zeros(len(totals),int)
    np.maximum.at(maximum,bucket[order],a)
    out=[]
    for b in np.flatnonzero(totals):
        j=order[maximum[b]]
        m=int(np.searchsorted(first,index[j],side='right')-1)
        def xyz(p):return np.round(p.astype(float),6).tolist()
        out.append([int(b//20),int(b//4%5),int(b%4),int(totals[b]),round(float(extent[j])*1000,3),
                    names[m],int(index[j]-first[m]),int(side[j]),xyz(mid[j]),xyz(origins[j]) if b%4==1 else None])
    return out

def run(args):
    root=Path.cwd()
    db=sqlite3.connect(args.db)
    db.execute('CREATE TABLE IF NOT EXISTS jobs(zone,piece,lod,sha,owner,policy,data,PRIMARY KEY(zone,piece,lod))')
    policy=inv.sha(Path(__file__).read_bytes()+Path(grain.__file__).with_suffix('.cpp').read_bytes())
    registry=inv.database(':memory:')
    inv.scan(registry,args.atlas,inv.recipe(root),args.profile)
    uses=pack.placement_map(registry)
    queue=list(inv.queue(registry,args.profile,None,None,True))
    meta=json.loads((root/'materials/index.json').read_bytes())
    if args.leafcards:meta.setdefault('leafcards',[1.])
    finishes=json.loads((root/'plans/finishes.json').read_bytes())
    libs={}
    for k,job in enumerate(queue):
        zone,key,lod=job
        if args.piece and key not in args.piece:continue
        if args.lod is not None and lod!=args.lod:continue
        if zone not in libs:
            with patch.object(np,'save',lambda *a,**kw:None),patch.object(Image,'save',lambda *a,**kw:None):
                libs[zone]=inv.registry(root,args.db.resolve().parent,zone)
        f,h,total=pack.replay(libs[zone][key],zone,key,lod,args.profile,meta,finishes)
        ownership=pack.owner_digest(f)
        old=db.execute('SELECT sha,owner,policy,data FROM jobs WHERE zone=? AND piece=? AND lod=?',job).fetchone()
        cached={}
        if old and old[:3]==(h,ownership,policy):
            cached={v['sha']:v['measure'] for v in json.loads(zlib.decompress(old[-1]))['variants']}
        data=dict(families=[r['id'] for r in f.parts],profile=args.profile,cards=args.leafcards,variants=[])
        for scale,scope in sorted(uses[zone,key].items()):
            groups,sha=pack.scale_mesh(f.packed,scale)
            results=cached[sha] if sha in cached else trace(groups,len(f.parts))
            data['variants'].append(dict(scale=scale,sha=sha,copies=sum(scope.values()),measure=results))
        with db:db.execute('INSERT OR REPLACE INTO jobs VALUES (?,?,?,?,?,?,?)',
                         (*job,h,ownership,policy,zlib.compress(json.dumps(data).encode(),4)))
        if k%25==0 or args.piece:print(k+1,len(queue),job,flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('db',type=Path)
    cli.add_argument('--piece',action='append')
    cli.add_argument('--lod',type=int,choices=(0,1))
    cli.add_argument('--atlas',type=Path,default=Path('atlas'))
    cli.add_argument('--profile',choices=('game','source'),default='game')
    cli.add_argument('--leafcards',action='store_true')
    cli.add_argument('--summary',action='store_true')
    args=cli.parse_args()
    if args.summary:
        from stock_disposition import report
        print(json.dumps(report(args.db),indent=1))
    else:
        if args.profile=='source' and args.leafcards:cli.error('Cards require the game profile')
        with patch.object(inv,'run',run):inv.with_foliage(args)
