"""Which of a city's outdoor lamps cast a light, when only so many may (docs/cost.md: 35 in a view, never nearer than 8.4 m).

    python tools/lamps.py <a full export's folder> cities/<city>/lamps.json [--most 35] [--not PIECE*,...]

Every lamp keeps its lantern and its glowing glass. Of each closest pair, the one with more light left round it loses its own,
until no square of 25 map squares holds more than --most. What is left is spread as evenly as the streets allow.
Written: one row a lamp, {piece, section, at (kit metres), lit}."""
import argparse,fnmatch,json
import numpy as np
SQUARE=5*58.51                                              # five map squares

def spread(P,most,gap=8.4,side=SQUARE):
    """True for each lamp that keeps its light."""
    P=np.asarray(P,float);on=np.ones(len(P),bool)
    while on.sum()>1:
        Q=P[on];k=np.flatnonzero(on);d=np.linalg.norm(Q[:,None]-Q[None],axis=2);np.fill_diagonal(d,np.inf)
        inside=[(np.abs(Q[:,:2]-c[:2])<=side/2).all(1) for c in Q];full=max(int(m.sum()) for m in inside)
        if d.min()>=gap and full<=most:break
        may=np.ones(len(Q),bool) if d.min()<gap else inside[int(np.argmax([m.sum() for m in inside]))]
        e=np.where(may[:,None]&may[None],d,np.inf);i,j=np.unravel_index(np.argmin(e),e.shape)
        second=lambda a,b:np.sort(np.delete(d[a],b))[0]
        on[k[i if second(i,j)<=second(j,i) else j]]=False
    return on

def lamps(city,skip=()):
    rows=[]
    for r in city['layout']:
        if any(fnmatch.fnmatchcase(r[0],p) for p in skip):continue
        c,s=np.cos(r[4]),np.sin(r[4])
        for q in city['pieces'].get(r[0],{}).get('sockets') or []:
            if q[0]!='light':continue
            x,y,z=q[1]*r[6],q[2]*r[7],q[3]*r[8];rows.append(dict(piece=r[0],section=r[5],at=[round(float(v),2) for v in (r[1]+c*x-s*y,r[2]+s*x+c*y,r[3]+z)]))
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('export');p.add_argument('out');p.add_argument('--most',type=int,default=35);p.add_argument('--not',dest='none',default='[!P]*light,[!P]*light[A-Z]*,Grille*,WardLights,WardScreen',help='pieces whose light is a window, not a lamp')
    a=p.parse_args();rows=lamps(json.load(open(a.export+'/atlas/city.json')),a.none.split(','));on=spread([r['at'] for r in rows],a.most)
    for r,l in zip(rows,on):r['lit']=bool(l)
    open(a.out,'w').write('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n');print(len(rows),'lamps,',int(on.sum()),'lit')
