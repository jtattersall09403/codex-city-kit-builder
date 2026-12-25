"""Audit local socket landmarks and passage rays on decoded stock NIFs."""
from read import *
from collections import Counter

def nearest(p,t):
    # Closest point is on a side or the normal projection into the triangle.
    a,b,c=t.transpose(1,0,2)
    dist=np.inf
    for u,v in [(a,b),(b,c),(c,a)]:
        e=v-u
        q=u+e*np.clip(((p-u)*e).sum(1)/(e*e).sum(1).clip(1e-27),0,1)[:,None]
        dist=min(dist,np.linalg.norm(p-q,axis=1).min())
    u,v=b-a,c-a
    n=np.cross(u,v)
    d=(n*n).sum(1)
    x=(np.cross(p-a,v)*n).sum(1)
    y=(np.cross(u,p-a)*n).sum(1)
    good=(d>1e-22)&(x>=0)&(y>=0)&(x+y<=d)
    if good.any():dist=min(dist,(np.abs(((p-a)*n).sum(1)[good])/np.sqrt(d[good])).min())
    return float(1000*dist)

def rays(t,end=.345):
    rays=np.array(list(product(np.linspace(-32/70,32/70,17),np.linspace(.045,end,9))))
    _,above=cast(t,rays,1.)
    test=t[:,:,[1,2,0]]
    yz=np.array(list(product(np.linspace(.045,end,9),np.linspace(.1,2.09,15))))
    left,right=cast(test,yz,0)
    return dict(missedOverheadY=np.unique(rays[~np.isfinite(above),1]).tolist(),missedWidthY=np.unique(yz[~np.isfinite(right-left),0]).tolist(),minClearanceM=float(above.min()),minWidthM=float((right-left).min()),overheadRays=len(rays),widthRays=len(yz),misses=int((~np.isfinite(above)).sum()+(~np.isfinite(right-left)).sum()))

def stats(r):
    pieces=list(r['pieces'].values())
    out={'sockets':dict(Counter(row[0] for p in pieces for row in p['sockets']))}
    for lod in '01':
        cuts=[p['native'][lod] for p in pieces]
        mats=[m for c in cuts for m in c['materials'].values()]
        out[lod]={k:sum(c[k] for c in cuts) for k in ('triangles','shapes','vertices','collisionTriangles','bytes')}
        out[lod].update({k:max(m[k] for m in mats) for k in ('cornerErrorUnits','uvRepeatError','normalError')})
        out[lod]['maxPieceTriangles']=max(c['triangles'] for c in cuts)
        out[lod]['maxMaterialTriangles']=max(m['triangles'] for m in mats)
        out[lod]['maxHullErrorMM']=max(c['hullCornerMaxErrorMM'] or 0 for c in cuts)
    return out

dest=Path(sys.argv[1])
doc=json.loads((dest/'readback.json').read_text())
out=dict(script=digest(__file__),readback=digest(dest/'readback.json'),summary={},pieces={})
for rig,r in doc['rigs'].items():
    out['summary'][rig]=stats(r)
    for key,p in r['pieces'].items():
        details=out['pieces'][key]={}
        for lod,n in p['native'].items():
            path=dest/rig/n['mesh']
            assert digest(path)==n['sha256']
            parts,collision,_=packcheck.decode(path)
            tri={m:a['xyz'].astype(float).reshape(-1,3,3)/70 for m,a in parts.items()}
            T=np.concatenate(list(tri.values()))
            rows=details[lod]=[]
            for tag,x,y,z,angle in p['sockets']:
                s=dict(name=tag,xyz=[x,y,z],yaw=angle,surfaceDistanceMM=nearest([x,y,z],T))
                if tag=='wall-pin':
                    circles=np.arange(12)*np.pi/6
                    pts=np.array([[x,z]]+[[x+.009*np.cos(u),z+.009*np.sin(u)] for u in circles])
                    a,b=cast(tri['bronze'][:,:,[0,2,1]],pts,0)
                    s.update(rays=len(a),crossing=int(((a<0)&(b>0)&np.isfinite(a+b)).sum()),seatMM=span(b*1000))
                if tag in ('load','passage'):
                    s['arch']=rays(T)
                    if len(collision):
                        s['hulls']=rays(collision.astype(float)/70)
                        s['throat']=rays(collision.astype(float)/70,.29)
                        assert s['throat']['misses']==0 and s['throat']['minWidthM']>1.49 and s['throat']['minClearanceM']>2.10
                    assert s['arch']['misses']==0 and s['arch']['minWidthM']>1.49 and s['arch']['minClearanceM']>2.10
                if tag=='wall-pin': assert s['crossing']==13
                if tag in ('peg-tip','belt-hook'): assert s['surfaceDistanceMM']<=3.
                if tag=='bar-centre': assert 45<s['surfaceDistanceMM']<60
                if tag in ('left','right','pool_end'): assert s['surfaceDistanceMM']<.01
                rows.append(s)
            print(key,lod,[(s['name'],round(s['surfaceDistanceMM'],3),s.get('arch',{}).get('minWidthM')) for s in rows if s.get('crossing')!=13])
(dest/'sockets.json').write_text(json.dumps(out,allow_nan=False,indent=1)+'\n')
print(json.dumps(out['summary']))
