"""Seat inner floor reservations against the two baked geometry streams.

Immediately after roomset.bake and before socket checks, digest and export:

    import bearing
    record['bearing'] = bearing.fit(directory/'atlas', city, record)
    if record['bearing']['adjusted']:
        write(directory/'atlas/city.json', city)

fit modifies only in-memory placement declarations, corresponding socket
coordinates and actor markers. It never writes files. A 'review' entry has
been left at its authored position. Gates keep their sill and hinge datum.
An empty reservation is a space claim, not a detailed model of furniture feet.
The samples describe the floor under that claim. They cannot certify an
unselected game's mesh, feet, animation or route. Repeat roomcheck and
clearance on the baked output.

Read-only preview against the current live plans and baked geometry:

    python src/bearing.py atlas/rooms --plans --baseline Review/clearance68.json \
        --out ../scratch/rear/bearing.json --strict

With --plans the report flags reservation changes since the captured atlas.
The input hash must match the baseline. All edits in preview are made on
in-memory copies only. Only --out writes a report.
"""
from pathlib import Path
from copy import deepcopy
from itertools import combinations
import argparse, json, math
import numpy as np
import clearance as cl

BASE=.003             # same 3 mm allowance as clearance.py
LIMIT=.045            # top of a shallow finish or threshold at the design datum
DRIFT=.075            # maximum move of an actor marker beside a sill
EPS=cl.EPS

def grid(half):
    # Odd counts include a centre ray, plus feet close to the four corners.
    axes=[np.linspace(-.93,.93,min(49,max(13,2*math.ceil(d/.125)+1))) for d in half[:2]]
    return np.stack(np.meshgrid(*axes),axis=-1).reshape(-1,2)*half[:2]

def heights(t,xy):
    """Top upward-facing triangle at each local xy. Ignore walls and soffits."""
    result=np.full(len(xy),-np.inf)
    if not len(t):return result
    u=t[:,1]-t[:,0];v=t[:,2]-t[:,0]
    n=np.cross(u,v)
    mask=(n[:,2]>1.e-10)&(n[:,2]>.82*np.linalg.norm(n,axis=1))
    # Split the samples into bounded batches to avoid a mesh-sized ray array.
    idx=np.flatnonzero(mask)
    for j in range(0,len(idx),96):
        k=idx[j:j+96]
        a=t[k,0]
        dx=xy[None,:,0]-a[:,None,0];dy=xy[None,:,1]-a[:,None,1]
        U=u[k];V=v[k];nz=n[k,2,None]
        i=(dx*V[:,None,1]-dy*V[:,None,0])/nz
        b=(dy*U[:,None,0]-dx*U[:,None,1])/nz
        z=a[:,None,2]+i*U[:,None,2]+b*V[:,None,2]
        good=(i>=-1e-8)&(b>=-1e-8)&(i+b<=1.00000001)&(z<=.065)&(z>=-.085)
        result=np.maximum(result,np.max(np.where(good,z,-np.inf),axis=0))
    return result

def sample(t,xy):
    floor=t[(t.min(1)[:,2]<=.065)&(t.max(1)[:,2]>=-.085)]
    z=heights(floor,xy)
    ok=np.isfinite(z)
    q=[(xy[:,0]*i>0)&(xy[:,1]*j>0) for i in (-1,1) for j in (-1,1)]
    values=z[ok]
    out=dict(rays=len(z),hits=int(ok.sum()),fraction=round(float(ok.mean()),4),
             cornerFraction=round(min(float(ok[m].mean()) for m in q),4))
    if len(values):
        p10,p50,p90=np.percentile(values,[10,50,90])
        out.update(p10=round(float(p10),6),median=round(float(p50),6),p90=round(float(p90),6))
    return z,out

def intrusion(t,r):
    """Highest point inside the whole envelope, independent of grid pitch."""
    centre=np.array([0,0,r[2]])
    q=t-centre; half=r-EPS
    mask=cl.triangles(q,half)
    if not mask.any():return 0
    return cl.rise_mm(q[mask],half)

def nearby(tri,lo,hi,s):
    c,r,A=cl.box(s)
    d=np.abs(A)@r+np.array([DRIFT,DRIFT,.086])
    ids=np.flatnonzero(((lo<=c+d)&(hi>=c-d)).all(1))
    return (tri[ids]-s['position'][:3])@A

def evaluate(parts,s,offset):
    _,r,A=cl.box(s)
    delta=np.r_[offset,0.]@A
    t={m:q-delta for m,q in parts.items()}
    xy=grid(r)
    samples={mode:sample(q,xy) for mode,q in t.items()}
    rise={m:intrusion(q,r) for m,q in t.items()}
    peak=max(rise.values())
    # Use only the movement needed to clear the finish. Keep at most 2.9 mm
    # of bedding contact, with the final tenths tested again on the full mesh.
    dz=0. if peak<=BASE*1000 else round(.001*peak-BASE+EPS,6)
    report=dict(riseMm=rise,support={m:v for m,(_,v) in samples.items()})
    if peak>LIMIT*1000:return None,dict(report,reason='above finish band')
    for mode,(z,v) in samples.items():
        # Gaps between individual boards are normal. Reject a missing side,
        # a ledge or an isolated support even if the centre ray hits.
        if v['fraction']<.79 or v['cornerFraction']<.58:
            return None,dict(report,reason='incomplete '+mode+' support')
        if mode=='render':
            # A raised pin or decorative ridge may be a few millimetres
            # proud of the surrounding surface. A high sill cannot support
            # an actor whose feet are on the much lower floor beside it.
            gap=dz-v['median']
            v['medianGap']=round(gap,6)
            if gap>.016 or v['p90']-v['p10']>.024:
                return None,dict(report,reason='uneven or isolated finish')
            if any(np.mean(z[(xy[:,0]*i>0)&(xy[:,1]*j>0)]>=dz-.021)<.44
                   for i in (-1,1) for j in (-1,1)):
                return None,dict(report,reason='unseated corner')
        elif abs(dz-v['median'])>.042:
            return None,dict(report,reason='no collision bearing at floor')
    if dz and any(intrusion(q-[0,0,dz],r)>BASE*1000 for q in t.values()):
        return None,dict(report,reason='new overhead contact')
    return [*offset,dz],report

def actor_check(room,s):
    if s['kind']!='actor':return None
    for key,p in room.get('checks',{}).items():
        if np.allclose(p[:3],s['position'][:3],rtol=0,atol=.00001):return key
    return None

def apply(room,city,s,delta):
    """Update the native declaration, matching markers and local socket bounds."""
    role=s['role'];family,key=s['id'].split('/',1)
    tag='reserve-'+role.replace(' ','-')
    names={tag,role}
    actor=actor_check(room,s)
    # Some operator dictionaries reuse list entries from the plans. Copy on
    # write so a second bake in this Python process uses the same original data.
    room[family]=deepcopy(room[family])
    if family=='objects':
        owner=room[family];target=key
        names={'object-'+role,role+'-min',role+'-max'}
    else:
        owner=room[family][int(key)];target='centre' if family=='reserve' else 'position'
    def shift(p):
        return [round(float(a+b),7) for a,b in zip(p[:3],delta)]+list(p[3:])
    owner[target]=shift(owner[target])
    if actor is not None:
        room['checks']={**room['checks'],actor:shift(room['checks'][actor])}
        if room.get('routes'):
            room['routes']={label:[shift(p) if np.allclose(p[:3],s['position'][:3],rtol=0,atol=.00001)
                                    else p for p in route] for label,route in room['routes'].items()}
        names.add('station-'+actor)
    sockets=city['pieces'][room['shell']]['sockets']
    changed=[]
    for j,row in enumerate(sockets):
        if row[0] not in names:continue
        if family!='objects' and not np.allclose(row[1:4],s['position'][:3],rtol=0,atol=.00001):continue
        sockets[j]=[row[0],*shift(row[1:])]
        changed.append(row[0])
    return changed

def fit(atlas,city,room):
    """Fit shallow contacts at floor level. Return a per-volume audit trail."""
    slots=cl.reservations(room)
    report=dict(adjusted=0,review=[],entries={},baseMm=3)
    candidates=[]
    for s in slots:
        role=s['role']
        if s['advisory'] or s['sillLift'] or role.endswith((' gate',' wicket')):
            continue
        candidates.append(s)
    if not candidates:return report
    local={s['id']:{} for s in candidates}
    for mode in ['render','collision']:
        tri=cl.nav.geometry(Path(atlas),city,mode)
        lo,hi=tri.min(1),tri.max(1)
        for s in candidates:local[s['id']][mode]=nearby(tri,lo,hi,s)
        del tri,lo,hi
    for s in candidates:
        key=s['id'];parts=local[key]
        delta,test=evaluate(parts,s,(0.,0.))
        row=dict(role=s['role'],before=s['position'],**test)
        report['entries'][key]=row
        peak=max(test['riseMm'].values())
        if peak<=BASE*1000:
            # No incursion. Keep intentionally raised, suspended or plinth
            # reservations at their design level and record their support.
            row['status']='as drawn' if delta is not None else 'check bearing'
            continue
        offsets=[(0.,0.)]
        if actor_check(room,s) is not None and peak<=LIMIT*1000:
            offsets += [(d*x,d*y) for d in (.025,.05,DRIFT) for x,y in ((0,1),(0,-1),(1,0),(-1,0))]
        for dx,dy in offsets:
            if dx or dy:delta,test=evaluate(parts,s,(dx,dy))
            if delta is None:continue
            pose=[round(a+b,7) for a,b in zip(s['position'][:3],delta)]+s['position'][3:]
            updated=dict(s,position=pose)
            if any(cl.pair(updated,v)>EPS for v in slots if v is not s and not v['advisory']
                   and (s['kind']=='object' or v['kind']=='object')):
                row['reason']='overlap with another reservation'
                continue
            tags=apply(room,city,s,delta)
            s['position']=pose
            row.update(status='fitted',after=pose,sockets=tags,delta=delta)
            if dx or dy:row['shifted']=test
            report['adjusted']+=1
            break
        else:
            row['status']='review'
            report['review'].append(key)
    return report

def verify(atlas,city,room):
    """Re-evaluate the fitted copy, with clearance.py's kernels and tolerance."""
    slots=cl.reservations(room)
    if not slots:return dict(status='untested')
    blocked=set();advice=set();streams={}
    for a,b in combinations(slots,2):
        if a['kind']==b['kind']=='actor':continue
        if cl.pair(a,b)>EPS:
            (advice if a['advisory'] or b['advisory'] else blocked).update([a['id'],b['id']])
    for mode in ['collision','render']:
        tri=cl.nav.geometry(atlas,city,mode)
        hits=cl.contacts(tri,city,mode,slots,BASE)
        streams[mode]=hits
        for s in slots:
            if any(q['intersections'] or q.get('insideSolid') for q in hits.get(s['id'],[])):
                (advice if s['advisory'] else blocked).add(s['id'])
        del tri
    return dict(status='blocked' if blocked else 'review' if advice else 'clear',
                blocked=sorted(blocked),advisory=sorted(advice),streams=streams)

def preview(root,plans=False,baseline=None,only=None):
    cached=cl.nav.read(root/'index.json')
    if plans:
        import roomset
        source=roomset.rooms()
    prior=cl.nav.read(baseline)['rooms'] if baseline else None
    rows={}
    for name,old in cached.items():
        k=old['shell']
        if only and k not in only:continue
        folder=root/k
        atlas=folder/'atlas'
        if old!=cl.nav.read(folder/'room.json') or old['revision']!=cl.nav.digest([atlas/q for q in ('city.json','city0.bin','city1.bin')]):
            raise ValueError(k+' stale room')
        if prior is not None and prior[k]['revision']!=old['revision']:raise ValueError(k+' baseline mismatch')
        room=deepcopy(source[name] if plans else old)
        if room['shell']!=k or room['slot']!=old['slot']:raise ValueError(k+' changed destination')
        city=cl.nav.read(atlas/'city.json')
        changed=cl.reservations(old)!=cl.reservations(room)
        result=fit(atlas,city,room)
        checks=verify(atlas,city,room)
        rows[k]=dict(revision=old['revision'],changedPlan=changed,bearing=result,checks=checks)
        if prior is not None:rows[k]['baseline']=prior[k]['status']
        print(k,checks['status'],result['adjusted'],checks.get('blocked',[]),flush=True)
    if not rows or (only and set(only)-rows.keys()):raise ValueError('unknown or empty selection')
    return dict(rooms=rows,plans=plans,adjusted=sum(v['bearing']['adjusted'] for v in rows.values()))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('root',type=Path)
    cli.add_argument('--baseline',type=Path)
    cli.add_argument('--only',nargs='+',metavar='SHELL')
    cli.add_argument('--plans',action='store_true')
    cli.add_argument('--out',type=Path)
    cli.add_argument('--strict',action='store_true')
    a=cli.parse_args()
    result=preview(a.root,a.plans,a.baseline,a.only)
    if a.out:a.out.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print('adjusted',result['adjusted'])
    if a.strict and any(v['checks']['status']=='blocked' for v in result['rooms'].values()):raise SystemExit(1)
