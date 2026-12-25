"""Check Thorn plot and public contacts in metres against district and massing."""
import sys, json, hashlib, itertools, math, argparse
from collections import defaultdict
from pathlib import Path
import numpy as np
import shapely as sh
from shapely.geometry import shape
sys.dont_write_bytecode=True
TOL=1e-7
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rr(x):
    return round(float(x),6)

def lengths(rows):
    return rr(sum(r['m'] for r in rows))

def segs(g):
    for p in sh.get_parts(g):
        if p.area<1e-10: continue
        for ring in (p.exterior,*p.interiors):
            v=np.asarray(ring.coords)
            for a,b in zip(v,v[1:]):
                if math.dist(a,b)>TOL: yield a,b

def edges(g):
    q=np.array(list(segs(g)))
    return q[:,0],q[:,1]

def matching(g,h):
    """Project near-collinear subdivision vertices. Never snap nearby corners."""
    a,b=edges(g)
    c,d=edges(h)
    e=b-a
    length=np.linalg.norm(e,axis=1)
    e/=length[:,None]
    n=e[:,::-1]*[-1,1]
    root=(a*n).sum(1)[:,None]
    mask=(abs(n@c.T-root)<TOL)&(abs(n@d.T-root)<TOL)
    i,j=np.where(mask)
    x=((c[j]-a[i])*e[i]).sum(1)
    y=((d[j]-a[i])*e[i]).sum(1)
    lo=np.maximum(0,np.minimum(x,y))
    hi=np.minimum(length[i],np.maximum(x,y))
    for k in np.where(hi-lo>TOL)[0]:
        q=i[k]
        yield a[q]+lo[k]*e[q],a[q]+hi[k]*e[q]

def measure_massing(blocks,d):
    # Recover the actual occupied bulk arguments, retaining generated sides.
    sys.path.insert(0,str(blocks))
    import massing as M
    assert Path(M.__file__).resolve()==blocks/'massing.py'
    old=M.bulk
    oldrect=M.rect
    bodies=defaultdict(list)
    slabs=defaultdict(list)
    annex={k:shape(v['footprint']) for k,v in d['waterfront']['dwellings'].items()}
    def bulk(p,z,t,c,inset=0):
        caller=sys._getframe(1)
        context=caller.f_code.co_name
        loc=caller.f_locals
        key=loc.get('key')
        owner=None
        if context=='house':
            base=loc['row']['z']
            if key in d['composition']['merchantTrial']['setbackRectangles']:
                if p is loc.get('lo') or p is loc.get('hi'):owner=key
            elif abs(z-base)<TOL and p is loc.get('p'):owner=key
        if context=='build':
            if key in d['spaces'] and (z==1.47 or key=='Bridge') and p.area>0:
                slabs[key].append((p,t))
            if c=='a58b65':
                role,=[k for k,g in annex.items() if g.equals(p)]
                owner='Deck'+role[5:]
            if c=='947052':slabs['DeckWalk'].append((shape(d['waterfront']['walk']),t))
        start=len(M.faces)
        old(p,z,t,c,inset)
        if owner:bodies[owner].append((p,z,t,inset,np.array(M.faces[start:])))
    def rect(x,y,z,w,l,h,c,*args,**kwargs):
        f=sys._getframe(1)
        if f.f_code.co_name=='build' and z in (1.46,1.5) and w==8:
            slabs['ClaimsStair'].append((sh.box(x-w/2,y-l/2,x+w/2,y+l/2),z+h))
        oldrect(x,y,z,w,l,h,c,*args,**kwargs)
    M.bulk,M.rect=bulk,rect
    try:M.build(d)
    finally:M.bulk,M.rect=old,oldrect
    assert len(slabs['ClaimsStair'])==101
    assert set(slabs)==set(d['spaces'])|{'DeckWalk'},set(d['spaces'])-set(slabs)
    return bodies,slabs

def party(a,b,A,B,rows,bodies):
    s=np.array(a); L=math.dist(a,b); u=(b-a)/L; n=np.array([-u[1],u[0]])
    p,q=rows[A],rows[B]
    dz=q['z']-p['z']
    dzTop=q['z']+q['height']-p['z']-p['height']
    wallH=min(r['z']+r['height'] for r in [p,q])-max(p['z'],q['z'])
    def witness(key):
        profiles=[]; traces=[]; band=[]
        for g,lo,hi,taper,T in bodies[key]:
            dist=(T[:,:,:2]-s)@n
            side=T[(abs(dist).max(1)<TOL)&(np.ptp(T[:,:,2],axis=1)>TOL)]
            for face in side:
                profiles.append(sh.Polygon(np.stack(((face[:,:2]-s)@u,face[:,2]),axis=1)))
            # Use endpoints rather than a parcel intersection if split.
            if g.equals(shape(rows[key]['footprint'])):
                step=taper*((np.array(g.centroid.coords[0])-s)@n)
                measured=np.abs(dist[abs(T[:,:,2]-hi)<TOL]-step).min()
                assert measured<TOL
                traces.append((lo,hi,step))
            band.append(dict(bottom=rr(lo),top=rr(hi),taper=taper,triangles=len(T),
                             setbackM=rr(g.distance(sh.LineString([a,b])))))
        return sh.union_all(profiles),traces,band
    w,v,c=witness(A); x,y,d=witness(B)
    section=sh.box(0,min(p['z'],q['z']),L,max(p['z']+p['height'],q['z']+q['height']))
    area=w.intersection(x).intersection(section).area
    gap=None
    if v and y:
        top=min(v[0][1],y[0][1])
        def offset(trace):
            low,high,slope=trace[0]
            return slope*(top-low)/(high-low)
        gap=rr(abs(offset(v)-offset(y)))
    return dict(a=A,b=B,line=np.array([a,b]).round(7).tolist(),style=p['style'],m=rr(L),
                floorDeltaM=rr(dz),topDeltaM=rr(dzTop),wallH=rr(wallH),
                nominalAreaM2=rr(L*wallH),proxyAreaM2=rr(area),
                normalSeparationAtLowerTopM=gap,occupied=[c,d],
                kind='setback' if gap is None else 'taper' if gap>TOL else 'flush')

def bands(key,spaces,slabs):
    if key not in spaces:return []
    return sorted({y for rect,z in slabs[key] for y in rect.bounds[1::2]})

def split(a,b,levels):
    f={0.,1.}
    if abs(b[1]-a[1])>TOL:
        for z in levels:
            k=(z-a[1])/(b[1]-a[1])
            if TOL<k<1-TOL:f.add(k)
    f=sorted(f)
    for e,r in zip(f,f[1:]):
        yield a+e*(b-a),a+r*(b-a)

def add_terrain(blocks,out,g):
    sys.path.insert(0,str(blocks.parent))
    from terrain.revision.relief import solve
    site=solve()
    out['terrain']={'pinned':site.info['pinned'],'raw':site.info['sha256'],
                    'revisedSampleSha256':hashlib.sha256(site.z.astype('<f8').tobytes()).hexdigest()}
    for key in ('parties','fronts','publicJunctions'):
        for item in out[key]:
            a,b=item['line']
            xy=np.linspace(a,b,1+math.ceil(item['m']/.25))
            z=site(*xy.T)
            orig=site(*xy.T,before=True)
            item['substrateM']=[rr(np.min(z)),rr(np.max(z))]
            item['sourceM']=[rr(np.min(orig)),rr(np.max(orig))]
            item['samples']=len(z)
    for name,row in out['plots'].items():
        edges=[s for s in out['fronts'] if s['a']==name]
        low=min(s['substrateM'][0] for s in edges)
        high=max(s['substrateM'][1] for s in edges)
        row['floorAboveFrontSubstrateM']=[rr(row['floor']-high),rr(row['floor']-low)]

def main(blocks):
    d=json.loads((blocks/'district.json').read_text())
    assert digest(blocks/'district.json')==digest(blocks/'blueprint.json')
    assert digest(blocks.parent/'concepts/overview.png')==d['composition']['reference']['sha256']
    bodies,slabs=measure_massing(blocks,d)
    rows={**d['plots'],**{'Deck'+k[5:]:dict(r,style='reed',block='deck') for k,r in d['waterfront']['dwellings'].items()}}
    spaces={**d['spaces'],'DeckWalk':dict(footprint=d['waterfront']['walk'],z=2.4,paving='deck')}
    g={k:shape(v['footprint']) for k,v in {**rows,**spaces}.items()}
    g['Curtain']=shape(d['wall'])
    assert set(bodies)==set(rows)-{'ThornPalace','StoneMarket'},set(rows)-set(bodies)
    def grade(k,p):
        if k in rows: return rows[k]['z']
        if k=='Curtain':return None
        candidates=[z for h,z in slabs[k] if h.distance(sh.Point(p))<TOL]
        if len(set(map(rr,candidates)))>1:
            # A horizontal street edge may coincide with a shelf break.
            candidates=[z for h,z in slabs[k] if h.distance(sh.Point(p))<TOL
                        and h.intersection(sh.Point(p).buffer(.00001)).area>1e-12]
        if len(set(map(rr,candidates)))!=1:return None
        return candidates[0]
    parties=[]; streets=[]; fronts=[]; accounted=defaultdict(float)
    bandsByKey={k:bands(k,spaces,slabs) for k in g}
    curtain=defaultdict(float)
    direct=defaultdict(float)
    tree=sh.STRtree(list(g.values()))
    names=list(g)
    i,j=tree.query(list(g.values()),predicate='dwithin',distance=TOL)
    for l,r in sorted(zip(i[i<j],j[i<j])):
        A,B=names[l],names[r]
        p,q=g[A],g[B]
        if p.distance(q)>TOL:continue
        assert p.intersection(q).area<1e-6,(A,B)
        if A in rows and B in spaces:direct[A]+=p.boundary.intersection(q.boundary).length
        for a,b in matching(p,q):
            for k in [A,B]:accounted[k]+=math.dist(a,b)
            if B in rows:
                parties.append(party(a,b,A,B,rows,bodies))
                continue
            if B=='Curtain':
                curtain[A]+=math.dist(a,b)
                continue
            for c,e in split(a,b,bandsByKey[A]+bandsByKey[B]):
                if math.dist(c,e)<.0000005:continue
                m=(c+e)/2
                t,u=grade(A,m),grade(B,m)
                rec=dict(a=A,b=B,line=np.array([c,e]).round(7).tolist(),m=rr(math.dist(c,e)),
                         zA=rr(t) if t!=None else None,zB=rr(u) if u!=None else None,
                         dz=rr(t-u) if t!=None and u!=None else None)
                (fronts if A in rows else streets).append(rec)
    from district import CITY,ISLAND
    shore=sh.union_all([CITY,ISLAND])
    plots={}
    for A,p in rows.items():
        adj=[i for i in parties if A in (i['a'],i['b'])]
        neighbours=sorted(j['b'] if j['a']==A else j['a'] for j in adj)
        if 'joins' in p:assert neighbours==sorted(p['joins']),(A,neighbours,p['joins'])
        f=[i for i in fronts if i['a']==A]
        residual=g[A].length-accounted[A]
        waterfront=sum(math.dist(x,y) for x,y in matching(g[A],shore))
        assert abs(residual-waterfront)<1.e-5,(A,residual,waterfront)
        plots[A]=dict(block=p['block'],style=p['style'],role=p['role'],floor=p['z'],nominalHeight=p['height'],
                      partyM=lengths(adj),adjacent=neighbours,perimeterM=rr(g[A].length),
                      curtainM=rr(curtain[A]),openBoundaryM=rr(residual),frontageM=lengths(f),listedFrontageM=p.get('frontage'),
                      geosNamedM=rr(direct[A]),levelFrontageM=lengths([t for t in f if t['dz']==0]))
    index={str(i):[k for k,v in rows.items() if v['block']==i] for i in dict.fromkeys(v['block'] for v in rows.values())}
    assert len(rows)==68 and len(spaces)==52 and len(parties)==22
    files=['district.json','blueprint.json','district.py','massing.py','../concepts/overview.png','../terrain/coast.json','../fields/network.json',
           '../terrain/trial.json','../terrain/trial.py','../terrain/source.json','../terrain/grading.py','../terrain/revision/relief.py']
    return dict(inputs={k:digest(blocks/k) for k in files},plots=plots,runs=index,parties=parties,
                fronts=fronts,publicJunctions=streets),g

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('blocks',type=Path)
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    data,g=main(args.blocks.resolve())
    add_terrain(args.blocks.resolve(),data,g)
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'measure.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
