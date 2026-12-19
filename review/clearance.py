"""Inspect reserved volumes in one or more baked room sets. Run from the work folder (work/Gideon or work/<Site>).

    python src/clearance.py atlas/rooms --out Review/clearance.json
    python src/clearance.py atlas/rooms --only Custody BathInn --strict
    python src/clearance.py atlas/rooms /path/to/newer-roomset --strict

The last index containing a shell wins. Each selected index entry must match
room.json and the hash of that atlas. Input is read-only. Uses the same Python
dependencies as roomcheck.py, without the Recast executable. Output uses metres
in the cell's frame, yaw in radians and full sizes. Every record is identified by
its source index or key, so e.g. the two BathInn chairs remain independent.

The three native declarations are
  reserves = [{role,position:[x,y,baseZ,yaw],extent:[width,depth,height]}]
  reserve  = [{use,centre:[x,y,baseZ],size:[width,depth,height]}] for boats
  objects  = {name:[x,y,baseZ,width,depth,height]} for civic rooms.
sillLift raises a closed gate without shortening it. Explicit access and idle
boxes use their authored dimensions. A point in 'access' produces a separate
advisory square enclosing the standard actor cylinder. Ordinary waypoints and
seated poses make no claim about volume and belong to roomcheck.py.

Both physical objects and explicit actor spaces are checked against placed
LOD0 triangles, placed collision boxes and one another. Actor/actor overlap is
allowed for alternate uses of one spot. All contacts entering the inner box
by 0.1 mm are recorded. Base contacts confined to --base-mm above the nominal
floor (3 mm by default) are counted separately to allow for uneven surfaces.
Each contact reports riseMm, the highest intersected point above the base
within the yawed footprint, rounded up to the next millimetre. This is a
vertical extent of intrusion, independent of lateral penetration depth.
Use --base-mm 0 for the stricter test. --strict fails on invalid data or any
non-advisory conflict. A room without reservations is reported as untested.
No claim is made about game mesh bounds, door swings, animation or pathing.
"""
import argparse
from collections import Counter
from itertools import combinations
import json
import math
from pathlib import Path
import numpy as np
import roomcheck as nav
from headroom import RADIUS, HEIGHT, frame

EPS=.0001
ACTORS={'wake','company mage','client','guard','herbalist vendor','buyer','alchemist',
        'observer','prisoner','release','sentence','privateprayer','needlework'}

def reservations(room):
    result=[]
    def add(key,name,p,size,lift=0,advisory=False):
        if not isinstance(name,str) or not name.strip():raise ValueError(f'{key} missing role')
        if len(p) not in (3,4) or len(size)!=3:raise ValueError(f'{key} invalid dimensions')
        x,y,z,*angle=map(float,p)
        pose=[x,y,z+float(lift),angle[0] if angle else 0.]
        dims=list(map(float,size))
        if not all(map(math.isfinite,pose+dims)) or min(dims)<=2*EPS:raise ValueError(f'{key} invalid volume')
        n=name.casefold()
        actor=advisory or n in ACTORS or n.endswith(('access','idle','idles','marker','markers'))
        result.append(dict(id=key,role=name,position=pose,extent=dims,kind='actor' if actor else 'object',
                           advisory=advisory,sillLift=lift))
    for i,item in enumerate(room.get('reserves',[])):
        k=f'reserves/{i}'
        add(k,item['role'],item['position'],item['extent'],item.get('sillLift',0))
        if 'access' in item:
            add(k+'/access',item['role']+' access',item['access'],[2*RADIUS,2*RADIUS,HEIGHT],advisory=True)
    for i,item in enumerate(room.get('reserve',[])):
        add(f'reserve/{i}',item['use'],item['centre'],item['size'])
    for name,box in room.get('objects',{}).items():
        add('objects/'+name,name,box[:3],box[3:])
    return result

def box(s):
    x,y,z,a=s['position']
    r=np.asarray(s['extent'])*.5
    return np.array([x,y,z+r[2]]),r,frame(a)

def triangles(t,r):
    """Boolean triangle/box SAT in the box frame. Accepts both windings."""
    mask=((t.min(1)<=r)&(t.max(1)>=-r)).all(1)
    if mask.any():
        v=t[mask]
        # Three box normals are done. Nine edge pairs and the triangle
        # normal remain. Parallel edges give a zero axis and cannot reject.
        e=np.roll(v,1,axis=1)-v
        axes=np.concatenate((np.cross(e[:,:,None,:],np.eye(3)[None,None,:,:]).reshape(len(v),9,3),
                             np.cross(e[:,0],e[:,1])[:,None,:]),axis=1)
        span=np.abs(axes)@r
        q=v@axes.transpose(0,2,1)
        mask[mask]=((q.min(1)<=span)&(q.max(1)>=-span)).all(1)
    return mask

def rise_mm(t,r):
    """Highest local triangle contact in the box, with millimetre precision."""
    height=int(math.ceil((r[2]+EPS)*2000))
    # Vertices within the horizontal rectangle give a lower bound, and
    # clipping to the sides can only decrease the largest vertex z.
    inside=(np.abs(t[:,:,:2])<=r[:2]).all(2)
    bottom=-(r[2]+EPS)
    lo=0
    if inside.any():
        values=t[:,:,2][inside]
        clipped=values[values<=r[2]]
        if len(clipped):lo=max(0,int(math.floor((clipped.max()-bottom)*1000)))
    hi=min(height,int(math.ceil((t[:,:,2].max()-bottom)*1000)))
    while hi-lo>1:
        mid=(lo+hi)//2
        delta=np.array([0.,0.,.5*(mid*.001-EPS)])
        if delta[2]<r[2] and triangles(t-delta,r-delta).any():lo=mid
        else:hi=mid
    return int(hi)

def pair(a,b):
    """Upright boxes. Horizontal normals cover both rectangles, z is common."""
    x,r,R=box(a)
    y,s,S=box(b)
    axes=np.vstack((R.T,S.T[:2]))
    depth=np.abs(axes@R)@r+np.abs(axes@S)@s-np.abs(axes@(x-y))
    return float(min(depth))

def parts(city,mode):
    # Triangle order matches roomcheck.geometry. Keep original material names
    # or the exact hull ordinal for a reproducible repair location.
    offset=0
    for i,(name,x,y,z,a,_,u,v,w) in enumerate(city['layout']):
        info=city['pieces'][name]
        if mode=='render':
            for mat,_,n in info['0']:
                yield offset,offset+n//3,f'{i}/{name}/{mat}',None
                offset+=n//3
        else:
            M=frame(a)@np.diag([u,v,w])
            for j,h in enumerate(info['hulls']):
                basis=M@np.reshape(h[6:],(3,3))@np.diag(h[3:6])
                yield offset,offset+12,f'{i}/{name}/hull-{j}',(M@h[:3]+[x,y,z],basis)
                offset+=12

def contacts(tri,city,mode,slots,base):
    lo,hi=tri.min(axis=1),tri.max(axis=1)
    chunks=list(parts(city,mode))
    if (chunks[-1][1] if chunks else 0)!=len(tri):raise ValueError('geometry stream order mismatch')
    result={}
    for s in slots:
        c,r,R=box(s)
        r-=EPS
        bounds=np.abs(R)@r
        ids=np.flatnonzero(((lo<=c+bounds)&(hi>=c-bounds)).all(axis=1))
        floor=min(base,2*r[2])
        delta=np.array([0,0,.5*floor])
        local=(tri[ids]-c)@R
        hit=triangles(local,r)
        deep=triangles(local-delta,r-delta) if floor else hit
        if floor>=2*r[2]:deep=np.zeros_like(hit)
        bad=ids[deep]; bottom=ids[hit&~deep]
        records=[]
        for first,last,label,hull in chunks:
            a,b=np.searchsorted(bad,[first,last])
            n,m=np.searchsorted(bottom,[first,last])
            # A box fully inside a solid hull can miss all twelve faces.
            inside=False
            if a==b and hull is not None:
                p,B=hull
                if np.all(np.abs(c+delta-p)<np.abs(B).sum(1)*.5):
                    inside=bool((np.abs(np.linalg.solve(B,c+delta-p))<.5).all())
            if a==b and m==n and not inside:continue
            row=dict(part=label,intersections=int(b-a),baseContacts=int(m-n))
            if a!=b or m!=n:
                chosen=hit & (ids>=first) & (ids<last)
                row['riseMm']=rise_mm(local[chosen],r)
            if inside:row['insideSolid']=True
            if b>a:row['firstTriangle']=int(bad[a])
            records.append(row)
        if records:result[s['id']]=records
    return result

def inspect(root,room,base):
    shell=room['shell']
    folder=root/shell
    atlas=folder/'atlas'
    if nav.read(folder/'room.json')!=room:raise ValueError('room.json differs from index')
    if nav.digest([atlas/k for k in ('city.json','city0.bin','city1.bin')])!=room['revision']:
        raise ValueError('stale geometry revision')
    slots=reservations(room)
    row=dict(root=str(root),revision=room['revision'],name=room['name'],slots=slots,pairs=[],streams={})
    if not slots:return dict(row,status='untested')
    blocked=set(); advisory=set()
    for a,b in combinations(slots,2):
        if a['kind']==b['kind']=='actor':continue
        depth=pair(a,b)
        if depth>EPS:
            ids=[a['id'],b['id']]
            hint=a['advisory'] or b['advisory']
            row['pairs'].append(dict(ids=ids,overlap=round(depth,6),advisory=hint))
            (advisory if hint else blocked).update(ids)
    city=nav.read(atlas/'city.json')
    for mode in ('collision','render'):
        tri=nav.geometry(atlas,city,mode)
        if not len(tri):raise ValueError('empty '+mode+' geometry')
        hits=contacts(tri,city,mode,slots,base)
        row['streams'][mode]=hits
        for s in slots:
            if any(h['intersections'] or h.get('insideSolid') for h in hits.get(s['id'],[])):
                (advisory if s['advisory'] else blocked).add(s['id'])
        del tri
    return dict(row,status='blocked' if blocked else 'review' if advisory else 'clear',
                blocked=sorted(blocked),advisory=sorted(advisory))

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('roots',nargs='*',type=Path,default=[Path('atlas/rooms')])
    p.add_argument('--only',nargs='+',metavar='SHELL')
    p.add_argument('--out',type=Path)
    p.add_argument('--base-mm',type=float,default=3)
    p.add_argument('--strict',action='store_true')
    args=p.parse_args()
    if not math.isfinite(args.base_mm) or args.base_mm<0:p.error('invalid --base-mm')
    selected={}
    for root in args.roots:
        batch=set()
        for room in nav.read(root/'index.json').values():
            shell=room['shell']
            if Path(shell).name!=shell or shell in ('','.','..') or shell in batch:p.error('invalid or duplicate shell '+shell)
            batch.add(shell)
            if not args.only or shell in args.only:selected[shell]=(root,room)
    if not selected:p.error('no rooms selected')
    if args.only and set(args.only)-selected.keys():p.error('unknown shell '+str(set(args.only)-selected.keys()))
    rows={}
    for shell,(root,room) in selected.items():
        try:row=inspect(root,room,args.base_mm*.001)
        except (OSError,ValueError,KeyError,TypeError,np.linalg.LinAlgError) as e:
            row=dict(status='invalid',root=str(root),error=str(e))
        rows[shell]=row
        issues=set(row.get('blocked',[])+row.get('advisory',[]))
        labels=[s['role'] for s in row.get('slots',[]) if s['id'] in issues]
        print(shell,row['status'],len(row.get('slots',[])),row.get('error',', '.join(labels)),flush=True)
    counts=dict(Counter(r['status'] for r in rows.values()))
    totals=dict(rooms=len(rows),volumes=sum(len(r.get('slots',[])) for r in rows.values()),counts=counts)
    print(totals)
    if args.out:
        args.out.parent.mkdir(exist_ok=True,parents=True)
        args.out.write_text(json.dumps(dict(baseMillimetres=args.base_mm,epsilonMetres=EPS,totals=totals,rooms=rows),
                                       indent=1,allow_nan=False)+'\n')
    return int('invalid' in counts or (args.strict and 'blocked' in counts))

if __name__=='__main__':raise SystemExit(main())
